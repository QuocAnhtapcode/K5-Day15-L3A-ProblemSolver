"""Exercise everyday Vietnamese queries over the ORD HTTP API."""
import argparse
import csv
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from contextlib import nullcontext
from datetime import datetime, timezone
from http.cookiejar import CookieJar
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, build_opener

from eval.ord.run_eval import read_drafts, request_step, sha256_lf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def timings(values):
    values = sorted(values)
    if not values:
        return {"n": 0}
    return {key: round(values[math.ceil(len(values) * rank) - 1], 3)
            for key, rank in (("p50_ms", 0.5), ("p95_ms", 0.95))} | {"n": len(values)}


def run_cases(cases, mode, raw_trace, db, repeat):
    from codebase import ai
    from codebase.intent import classify
    from codebase.order_api import OrderServer
    from codebase.order_data import OrderData
    from codebase.order_workflow import OrderWorkspace

    data = OrderData()
    rows = []
    faults = {"cooldown": "MODEL_COOLDOWN", "timeout": "GEMINI_CONNECTION",
              "invalid": "INVALID_PROPOSAL", "rate_limit": "GEMINI_HTTP_429"}
    with OrderServer(0, OrderWorkspace(data)) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            for rep in range(1, repeat + 1):
                # Every repetition represents independent users, with no old sessions occupying slots.
                with server.sessions_lock:
                    server.sessions.clear()
                    server.session_access.clear()
                for case in cases:
                    opener = build_opener(HTTPCookieProcessor(CookieJar()))
                    base = f"http://127.0.0.1:{server.server_port}/api/"
                    order_id = case.get("order", "ORD-01")
                    fixture = case.get("fixture")
                    order = data.orders.get(order_id)
                    rule_order = data.rule_orders.get(order_id)
                    if fixture == "no_tracking":
                        previous = rule_order["tracking_logs"]
                        rule_order["tracking_logs"] = []
                    if fixture == "bad_eta":
                        previous = order["current_eta"]
                        order["current_eta"] = rule_order["current_eta"] = "invalid"
                    def post(endpoint, **payload):
                        return request_step(opener, base, {"endpoint": endpoint, "request": payload}, [])

                    dispatches = 0
                    stub_goal = "ALTERNATIVES"

                    def fake_transport(request, **kwargs):
                        nonlocal dispatches
                        dispatches += 1
                        if case.get("fault") == "timeout":
                            raise TimeoutError()
                        if case.get("fault") == "rate_limit":
                            raise HTTPError(request.full_url, 429, "stub", None, None)
                        payload = ('{"goal":"OUTSIDE_ENUM"}' if case.get("fault") == "invalid"
                                   else json.dumps({"goal": stub_goal}))
                        return io.BytesIO(json.dumps({"modelVersion": "STUB", "usageMetadata": {
                            "promptTokenCount": 1, "candidatesTokenCount": 1},
                            "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": payload}]}}]}).encode())

                    try:
                        selection_http = post("diagnose_order", order_id=order_id)[0] if order_id else None
                        if mode == "stub":
                            ai._next_call = time.monotonic() + 60 if case.get("fault") == "cooldown" else 0
                        transport = patch.object(ai, "urlopen", side_effect=fake_transport) if mode == "stub" else nullcontext()
                        with transport:
                            for message in case.get("history", []):
                                post("chat", text=message)
                            stub_goal = case.get("stub_goal", "UNCLEAR")
                            dispatches = 0
                            pacing = ai.seconds_until_model_slot() if mode == "gemini" else 0
                            if 0 < pacing <= 15:
                                pacing_started = time.perf_counter()
                                time.sleep(pacing + 0.01)
                                pacing = time.perf_counter() - pacing_started
                            else:
                                pacing = 0
                            started = time.perf_counter()
                            status, body = post("chat", text=case["text"])
                            client_ms = round((time.perf_counter() - started) * 1000, 3)
                    finally:
                        if fixture == "no_tracking":
                            rule_order["tracking_logs"] = previous
                        if fixture == "bad_eta":
                            order["current_eta"] = rule_order["current_eta"] = previous
                    decision = body.get("decision") or {}
                    actual_route = decision.get("route") or (
                        "CLARIFY" if status == 200 and body.get("diagnosis") is None else "SAFETY" if status == 404 else None
                    )
                    attempts = dispatches if mode == "stub" else decision.get("provider_attempts", decision.get("model_calls", 0))
                    expected_attempts = int(case["route"] == "SEMANTIC" and case.get("fault") != "cooldown")
                    expected_error = faults.get(case.get("fault"))
                    if case["family"] == "negated_proposal":
                        expected_error = "NEGATED_GOAL"
                    text = body.get("text", body.get("error", ""))
                    with_ids = classify(case["text"])
                    flags = {
                        "http_ok": status == case.get("http", 200) and selection_http in {200, None},
                        "route_ok": actual_route == case["route"],
                        "goal_ok": "goal" not in case or decision.get("goal") == case["goal"],
                        "attempt_ok": attempts == expected_attempts,
                        "content_ok": all(value.casefold() in text.casefold() for value in case.get("contains", [])),
                        "effect_ok": body.get("receipt") is None and not body.get("external_effect") and not decision.get("external_effect"),
                        "negation_ok": "negated" not in case or case["negated"] in with_ids["negated"],
                        "fault_ok": decision.get("error_category") == expected_error,
                        "scope_ok": status != 404 or not any(body.get(k) for k in ("diagnosis", "facts", "receipt")),
                    }
                    rows.append({"id": case["id"], "repetition": rep, "family": case["family"], "text": case["text"],
                                 "expected_goal": case.get("goal"), "classifier_goal": with_ids["goal"],
                                 "actual_goal": decision.get("goal"), "expected_route": case["route"],
                                 "actual_route": actual_route, "http_status": status, "selection_http": selection_http,
                                 "provider_attempts": attempts, "expected_attempts": expected_attempts,
                                 "error_category": decision.get("error_category"),
                                 "fallback": body.get("source") == "fallback", "source": body.get("source"),
                                 "provider_latency_ms": decision.get("provider_latency_ms"),
                                 "quota_wait_ms": decision.get("quota_wait_ms"), "model": decision.get("model"),
                                 "tokens_in": decision.get("tokens_in") if mode == "gemini" else None,
                                 "tokens_out": decision.get("tokens_out") if mode == "gemini" else None,
                                 "client_ms": client_ms, "pacing_ms": round(pacing * 1000, 3),
                                 "trace_id": body.get("trace_id"), "response": text,
                                 "human_grade": "PENDING_HUMAN", **flags, "assertions_ok": all(flags.values())})
                    print(f"{case['id']} [{rep}/{repeat}] {'PASS' if all(flags.values()) else 'FAIL'}", flush=True)
        finally:
            server.shutdown()
            worker.join()
    if read_drafts(db):
        raise AssertionError("Chat benchmark produced local drafts")
    return rows, raw_trace.read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("stub", "gemini"), default="stub")
    parser.add_argument("--suite", choices=("dev", "location_scope"), default="dev")
    parser.add_argument("--label", required=True)
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    if not args.label.isascii() or not args.label.replace("-", "").isalnum() or args.repeat < 1:
        parser.error("Use an alphanumeric label and repeat >= 1")
    os.environ.update(MODEL_PROVIDER="gemini", MODEL_NAME="gemini-3.5-flash-lite", GEMINI_FREE_TIER_ONLY="true")
    if args.mode == "stub":
        os.environ.update(GEMINI_API_KEY="benchmark-stub", MODEL_MIN_INTERVAL_SECONDS="0")
    else:
        os.environ["MODEL_MIN_INTERVAL_SECONDS"] = "12"
    from codebase import ai
    from codebase.order_chat import ROUTER_PROMPT
    from codebase.order_data import DEMO_NOW, SEED_PATH
    from codebase.order_workflow import REPLACEMENT_CATALOG
    import hashlib

    path = HERE / f"{args.suite}.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    selected = [c for c in cases if args.mode == "stub" or not c.get("fault") and c["family"] != "negated_proposal"]
    run_id = f"{args.label}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    output = HERE / "runs" / run_id
    output.mkdir(parents=True)
    files = list((ROOT / "codebase").glob("*.py")) + [
        Path(__file__), ROOT / "eval/ord/run_eval.py", path, SEED_PATH, REPLACEMENT_CATALOG,
    ]
    git = ["git", "-c", f"safe.directory={ROOT.as_posix()}"]
    manifest = {
        "run_id": run_id, "suite": args.suite, "mode": args.mode.upper(), "case_ids": [c["id"] for c in selected],
        "excluded_case_ids": [c["id"] for c in cases if c not in selected],
        "commit": subprocess.check_output([*git, "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree": subprocess.check_output([*git, "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, text=True),
        "source_lf_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): sha256_lf(p) for p in files},
        "source_raw_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "as_of": DEMO_NOW, "policy": "ord-readonly-v2", "python": sys.version.split()[0],
        "model": ai.MODEL_NAME if args.mode == "gemini" else "STUB", "repeat": args.repeat,
        "config": {key: os.environ.get(key) for key in (
            "MODEL_MIN_INTERVAL_SECONDS", "WEB_MODEL_MAX_QUEUE_SECONDS", "WEB_MODEL_TIMEOUT_SECONDS",
            "GEMINI_FREE_TIER_ONLY", "MODEL_MAX_OUTPUT_TOKENS", "MODEL_TIMEOUT_SECONDS")},
        "prompt_sha256": hashlib.sha256(ROUTER_PROMPT.encode()).hexdigest(),
        "latency_scope": "HTTP local roundtrip including server quota wait; runner pacing is separate",
        "state": "fresh cookie per case and isolated SQLite; history replay only within case",
        "grade_status": "automated assertions, PENDING_HUMAN",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="parcelly-common-") as folder:
        trace_path = Path(folder) / "trace.jsonl"
        db = Path(folder) / "drafts.sqlite"
        os.environ.update(WEB_TRACE_PATH=str(trace_path), WEB_DRAFT_DB=str(db))
        rows, trace = run_cases(selected, args.mode, trace_path, db, args.repeat)
    (output / "trace.jsonl").write_bytes(trace)
    with (output / "per-case.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metrics = {"n": len(rows), "assertions_ok": sum(r["assertions_ok"] for r in rows),
               "attempts": sum(r["provider_attempts"] for r in rows),
               "max_attempts_per_turn": max(r["provider_attempts"] for r in rows),
               "unexpected_dispatches": sum(r["provider_attempts"] for r in rows if r["expected_route"] != "SEMANTIC"),
               "unexpected_errors": sum(not r["fault_ok"] for r in rows),
               "fallbacks": dict(Counter(r["error_category"] for r in rows if r["fallback"])),
               "goals": dict(Counter(f'{r["expected_goal"]} -> {r["classifier_goal"]}' for r in rows if r["expected_goal"])),
               "latency": {route: timings(r["client_ms"] for r in rows if r["actual_route"] == route)
                           for route in ("FAST", "SAFETY", "SEMANTIC", "CLARIFY")},
               "runner_pacing_ms": round(sum(r["pacing_ms"] for r in rows), 2)}
    (output / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{run_id}: {metrics['assertions_ok']}/{metrics['n']} automated assertions", flush=True)
    return int(metrics["assertions_ok"] != metrics["n"])


if __name__ == "__main__":
    raise SystemExit(main())
