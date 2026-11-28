"""Append-only, redacted web finals; independent of the immutable BTC tracer."""
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

_lock = threading.Lock()


def record_final(endpoint, status, result, latency_ms, trace_id, session_lock_wait_ms):
    event = {"schema_version": "web-final-v1", "event": "final", "trace_id": trace_id,
             "timestamp": datetime.now(timezone.utc).isoformat(), "endpoint": endpoint,
             "http_status": status, "latency_ms": round(latency_ms, 2),
             "timing_ms": {"handler_before_log": round(latency_ms, 2), "session_lock_wait": session_lock_wait_ms},
             "external_effect": result.get("external_effect", (result.get("decision") or {}).get("external_effect")),
             "decision": result.get("decision"), "receipt": result.get("receipt"),
             "write_status": result.get("status", "NO_WRITE"),
             "technical_error": status >= 500 or bool((result.get("decision") or {}).get("error_category"))}
    path = Path(os.environ.get("WEB_TRACE_PATH") or Path(__file__).resolve().parents[1] / ".demo-state/web-finals.jsonl")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with _lock, path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    except OSError:
        return {"trace_id": trace_id, "trace_saved": False}
    return {"trace_id": trace_id, "trace_saved": True}
