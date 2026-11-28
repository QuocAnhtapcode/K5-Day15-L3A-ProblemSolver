"""Model adapters; secrets stay in headers, usage comes from the provider."""
import json
import os
import re
import threading
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __package__:
    from .tracing import model_call
else:
    from tracing import model_call

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    path = ROOT / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, separator, value = line.partition("=")
        if separator and key.strip() and not key.lstrip().startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()
MODEL_PROVIDER = (os.environ.get("MODEL_PROVIDER") or "fake").strip().lower()
MODEL_NAME = (os.environ.get("MODEL_NAME") or "qwen2.5:3b").strip()
FREE_TIER_MODELS = {"gemini-3.5-flash-lite"}
_rate_lock = threading.Lock()
_next_call = 0.0


class ModelError(RuntimeError):
    """Sanitized provider error: safe to expose in logs, never includes response body."""


class NoProviderRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


urlopen = build_opener(NoProviderRedirect()).open


class TurnBudget:
    """Records actual dispatches on a single web turn, including failed I/O."""

    def __init__(self):
        self.attempts = 0
        self.quota_wait_ms = 0.0
        self.provider_latency_ms = None
        self.failure_kind = None

    def reserve(self):
        if self.attempts:
            raise ModelError("ONE_ATTEMPT_LIMIT: turn already dispatched.")
        self.attempts += 1


def request_json(request, timeout, budget):
    if budget:
        budget.reserve()
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except (URLError, OSError) as error:
        cause = error.reason if isinstance(error, URLError) else error
        if budget and isinstance(cause, TimeoutError):
            budget.failure_kind = "TIMEOUT"
        raise
    finally:
        if budget:
            budget.provider_latency_ms = round((time.perf_counter() - started) * 1000, 2)


def seconds_until_model_slot():
    with _rate_lock:
        return max(0.0, _next_call - time.monotonic())


def wait_for_budget(max_wait_seconds=30.0):
    global _next_call
    interval = max(0, min(60, float(os.environ.get("MODEL_MIN_INTERVAL_SECONDS", "12"))))
    started = time.monotonic()
    while True:
        with _rate_lock:
            now = time.monotonic()
            delay = _next_call - now
            if delay <= 0:
                _next_call = now + interval
                return round((now - started) * 1000, 2)
            if delay > max_wait_seconds - (now - started):
                raise ModelError("MODEL_COOLDOWN: chưa có slot Gemini trong thời gian chờ cho phép.")
        time.sleep(delay)


@model_call
def call_model(system: str, user: str, *, json_reply: bool = False, response_schema: dict | None = None,
               max_queue_seconds: float = 30.0, request_timeout_seconds: float | None = None,
               turn_budget: TurnBudget | None = None) -> dict:
    provider = MODEL_PROVIDER if not json_reply or os.environ.get("MODEL_PROVIDER") else "ollama"
    if provider == "fake" and json_reply:
        raise NotImplementedError("Chat Agent cần model thật: gemini, ollama hoặc anthropic.")
    if provider == "fake":
        return {"text": "1", "model": "fake", "tokens_in": 0, "tokens_out": 0}
    if provider == "anthropic":
        return call_claude(system, user, json_reply, response_schema,
                           request_timeout_seconds=request_timeout_seconds, turn_budget=turn_budget)
    if provider == "gemini":
        return call_gemini(system, user, json_reply, response_schema,
                           max_queue_seconds=max_queue_seconds, request_timeout_seconds=request_timeout_seconds,
                           turn_budget=turn_budget)
    if provider != "ollama":
        raise NotImplementedError("Đặt MODEL_PROVIDER=gemini, anthropic, ollama hoặc fake.")
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "keep_alive": "20m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": 40400 if json_reply else 2048,
                    "num_predict": 400 if json_reply else 5},
    }
    if json_reply:
        payload["format"] = response_schema or "json"
    request = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"})
    result = request_json(request, min(90, max(1, request_timeout_seconds)) if request_timeout_seconds else 90, turn_budget)
    return {"text": result["message"]["content"], "model": result["model"],
            "tokens_in": result["prompt_eval_count"], "tokens_out": result.get("eval_count", 0)}

def call_claude(system: str, user: str, json_reply: bool, response_schema: dict | None = None, *,
                request_timeout_seconds: float | None = None, turn_budget: TurnBudget | None = None) -> dict:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise NotImplementedError("Cần cấu hình ANTHROPIC_API_KEY.")
    payload = {
        "model": os.environ.get("ANTHROPIC_MODEL") or "claude-haiku-5-5",
        "max_tokens": 1024 if json_reply else 16,
        "thinking": {"type": "disabled"},
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    if json_reply:
        payload["output_config"] = {"format": {"type": "json_schema", "schema": response_schema or {
            "type": "object", "properties": {"text": {"type": "string"}, "show_alternatives": {"type": "boolean"}},
            "required": ["text", "show_alternatives"], "additionalProperties": False,
        }}}
    request = Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"},
    )
    result = request_json(request, min(60, max(1, request_timeout_seconds)) if request_timeout_seconds else 60, turn_budget)
    return {
        "text": "".join(block["text"] for block in result["content"] if block["type"] == "text"),
        "model": result["model"], "tokens_in": result["usage"]["input_tokens"],
        "tokens_out": result["usage"]["output_tokens"],
    }


def call_gemini(system: str, user: str, json_reply: bool, response_schema: dict | None = None, *,
                max_queue_seconds: float = 30.0, request_timeout_seconds: float | None = None,
                turn_budget: TurnBudget | None = None) -> dict:
    global _next_call
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise ModelError("MODEL_CONFIG: thiếu GEMINI_API_KEY trong .env.")
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", MODEL_NAME):
        raise ModelError("MODEL_CONFIG: model ID không hợp lệ.")
    if os.environ.get("GEMINI_FREE_TIER_ONLY", "true").lower() != "false" and MODEL_NAME not in FREE_TIER_MODELS:
        raise ModelError("MODEL_CONFIG: model chưa nằm trong allowlist có free tier; không fallback trả phí.")
    config = {"maxOutputTokens": max(16, min(1024, int(os.environ.get("MODEL_MAX_OUTPUT_TOKENS", "256"))))}
    if MODEL_NAME == "gemini-3.5-flash-lite":
        config["thinkingConfig"] = {"thinkingLevel": "MINIMAL"}
    if json_reply:
        config["responseMimeType"] = "application/json"
        if response_schema:
            config["responseJsonSchema"] = response_schema
    payload = {"systemInstruction": {"parts": [{"text": system}]},
               "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": config}
    request = Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent",
                      data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json", "x-goog-api-key": key})
    timeout = max(1, min(60, float(os.environ.get("MODEL_TIMEOUT_SECONDS", "30"))))
    if request_timeout_seconds is not None:
        timeout = min(timeout, max(1, request_timeout_seconds))
    queued = time.perf_counter()
    try:
        quota_wait_ms = wait_for_budget(max_queue_seconds)
    finally:
        if turn_budget:
            turn_budget.quota_wait_ms = round((time.perf_counter() - queued) * 1000, 2)
    started = time.perf_counter()
    try:
        result = request_json(request, timeout, turn_budget)
    except HTTPError as error:
        if error.code == 429:
            with _rate_lock:
                _next_call = max(_next_call, time.monotonic() + 60)
        # Never log provider body: it can contain request data or key-related details.
        raise ModelError(f"GEMINI_HTTP_{error.code}: gọi model thất bại; không retry/fallback trả phí.") from None
    except (URLError, TimeoutError, ValueError, OSError):
        raise ModelError("GEMINI_CONNECTION: chưa nhận được phản hồi hợp lệ.") from None
    candidates = result.get("candidates", [])
    if not candidates or candidates[0].get("finishReason") != "STOP":
        raise ModelError("GEMINI_INCOMPLETE: phản hồi bị chặn hoặc chưa hoàn tất.")
    content = "".join(part.get("text", "") for part in candidates[0].get("content", {}).get("parts", [])
                      if not part.get("thought"))
    usage = result.get("usageMetadata", {})
    if not content or not all(type(usage.get(k)) is int and usage[k] >= 0
                              for k in ("promptTokenCount", "candidatesTokenCount")):
        raise ModelError("GEMINI_USAGE: thiếu nội dung hoặc usage thật; không ước lượng token.")
    return {"text": content, "model": result.get("modelVersion") or MODEL_NAME,
            "tokens_in": usage["promptTokenCount"],
            "tokens_out": usage["candidatesTokenCount"] + usage.get("thoughtsTokenCount", 0),
            "quota_wait_ms": quota_wait_ms, "provider_latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "tokens_thinking": usage.get("thoughtsTokenCount", 0),
            "tokens_cached": usage.get("cachedContentTokenCount", 0)}
