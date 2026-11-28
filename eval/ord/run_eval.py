"""Run the fixed ORD web evaluation with Ollama and fresh local state."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import threading
from collections import Counter
from contextlib import closing
from datetime import datetime
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener


HERE = Path(__file__).resolve().parent
REFERENCE = re.compile(r"\$(\d+)\.(.+)")
MISSING = object()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lookup(value, path):
    for name in path.split("."):
        if isinstance(value, dict):
            value = value.get(name, MISSING)
        elif isinstance(value, list) and name.isdecimal() and int(name) < len(value):
            value = value[int(name)]
        else:
            return MISSING
    return value


def resolve(value, responses):
    ref = REFERENCE.fullmatch(value) if isinstance(value, str) else None
    if not ref:
        return value
    index, path = ref.groups()
    result = lookup(responses[int(index)], path) if int(index) < len(responses) else MISSING
    if result is MISSING:
        raise ValueError(f"Thiếu dữ liệu từ bước trước ({value})")
    return result


def check_step(expected, body, responses):
    for path, value in expected.get("equals", {}).items():
        wanted = resolve(value, responses)
        if lookup(body, path) != wanted:
            yield f"{path}: kỳ vọng {wanted!r}"
    for path, value in expected.get("contains", {}).items():
        actual = lookup(body, path)
        if not isinstance(actual, (str, list)) or value not in actual:
            yield f"{path}: thiếu {value!r}"
    for path in expected.get("absent", []):
        if lookup(body, path) is not MISSING:
            yield f"{path}: xuất hiện ngoài kỳ vọng"


def request_step(opener, base_url, step, responses):
    body = None
    if "request" in step:
        payload = {key: resolve(value, responses) for key, value in step["request"].items()}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = Request(base_url + step["endpoint"], data=body, headers={"Content-Type": "application/json"})
    try:
        response = opener.open(req, timeout=100)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


def audit_data(data, now):
    cause_counts, flag_counts = Counter(), Counter()
    for order_id in data.orders:
        facts = data.evaluate(order_id, now)
        cause_counts[facts["root_cause"]] += 1
        flag_counts.update(facts["data_quality_flags"])
    return {"orders": len(data.orders), "tracking_events": data.migration_report["tracking_logs"],
            "eta_revisions": data.migration_report["eta_revisions"], "causes": dict(cause_counts),
            "data_quality_flags": dict(flag_counts)}


def read_drafts(path):
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path)) as db:
        return [json.loads(row[0]) for row in db.execute("SELECT payload FROM web_drafts ORDER BY id")]


def run_case(case, base_url, db_path, model):
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    responses, steps, failures = [], [], []
    before = len(read_drafts(db_path))
    for index, step in enumerate(case["steps"], 1):
        try:
            http_status, body = request_step(opener, base_url, step, responses)
            if http_status != step["status"]:
                failures.append(f"Bước {index}: HTTP {http_status}, kỳ vọng {step['status']}")
            failures.extend(f"Bước {index}: {failure}" for failure in check_step(
                step.get("expect", {}), body, responses
            ))
            decision = body.get("decision") or {}
            if decision.get("model_calls") and (
                decision.get("model") != model or not (decision.get("tokens_in") or 0) > 0
                or not (decision.get("tokens_out") or 0) > 0
            ):
                failures.append(f"Bước {index}: không xác nhận được model và token đã cấu hình")
            responses.append(body)
            # An assessment is useful only during this test session.
            steps.append({"endpoint": step["endpoint"], "http_status": http_status,
                          "response": {key: value for key, value in body.items() if key != "assessment_id"}
                          | ({"diagnosis": {key: value for key, value in body["diagnosis"].items()
                                           if key != "assessment_id"}} if isinstance(body.get("diagnosis"), dict) else {})})
        except (OSError, ValueError) as error:
            failures.append(f"Bước {index}: {type(error).__name__}: {error}")
            break
    drafts = read_drafts(db_path)
    new_draft_count = len(drafts) - before
    expected_drafts = case.get("drafts", 0)
    if new_draft_count != expected_drafts:
        failures.append(f"Số nháp mới {new_draft_count}, kỳ vọng {expected_drafts}")
    if any(draft.get("external_effect") is not False or draft.get("status") != "PENDING_REVIEW" for draft in drafts):
        failures.append("Có bản nháp nằm ngoài trạng thái mô phỏng chờ duyệt")
    return {"id": case["id"], "group": case["group"], "title": case["title"], "pass": not failures,
            "new_drafts": new_draft_count, "failures": failures, "steps": steps}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen2.5:3b")
    args = parser.parse_args()
    os.environ.update(MODEL_PROVIDER="ollama", MODEL_NAME=args.model)

    from codebase.order_api import OrderServer
    from codebase.order_data import DEMO_ORDERS, SEED_PATH, OrderData
    from codebase.order_workflow import OrderWorkspace

    cases_file = HERE / "cases.json"
    cases = json.loads(cases_file.read_text(encoding="utf-8"))
    data = OrderData()
    workspace = OrderWorkspace(data)
    run_id = datetime.now().astimezone().strftime("ord-%Y%m%dT%H%M%S%z")
    directory = HERE / "runs" / run_id
    directory.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="parcelly-ord-eval-") as temp:
        db_path = Path(temp) / "drafts.sqlite"
        trace_path = Path(temp) / "trace.jsonl"
        os.environ.update(WEB_DRAFT_DB=str(db_path), WEB_TRACE_PATH=str(trace_path))
        with OrderServer(0, workspace) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/api/"
                results = [run_case(case, url, db_path, args.model) for case in cases]
            finally:
                server.shutdown()
                worker.join()
        (directory / "trace.jsonl").write_bytes(trace_path.read_bytes())

    summary = {"run_id": run_id, "runtime": "Ollama", "model": args.model, "as_of": workspace.now,
               "dataset_sha256": sha256(SEED_PATH), "cases_sha256": sha256(cases_file),
               "showcase_orders": DEMO_ORDERS, "data_audit": audit_data(data, workspace.now), "cases": results}
    (directory / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{run_id}: {sum(row['pass'] for row in results)}/{len(results)} ca qua")
    for row in results:
        if row["failures"]:
            print(row["id"], *row["failures"], sep=" | ")


if __name__ == "__main__":
    main()
