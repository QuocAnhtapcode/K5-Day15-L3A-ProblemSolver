"""Model adapters for Ollama and the Claude Messages API."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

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


@model_call
def call_model(system: str, user: str, *, json_reply: bool = False) -> dict:
    provider = MODEL_PROVIDER if not json_reply or os.environ.get("MODEL_PROVIDER") else "ollama"
    if provider == "fake" and json_reply:
        raise NotImplementedError("Chat Agent cần MODEL_PROVIDER=ollama.")
    if provider == "fake":
        return {"text": "1", "model": "fake", "tokens_in": 0, "tokens_out": 0}
    if provider == "anthropic":
        return call_claude(system, user, json_reply)
    if provider != "ollama":
        raise NotImplementedError("Đặt MODEL_PROVIDER=anthropic, ollama hoặc fake.")
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "keep_alive": "20m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": 40400 if json_reply else 2048,
                    "num_predict": 400 if json_reply else 5},
    }
    if json_reply:
        payload["format"] = "json"
    request = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=90) as response:
        result = json.load(response)
    return {"text": result["message"]["content"], "model": result["model"],
            "tokens_in": result["prompt_eval_count"], "tokens_out": result.get("eval_count", 0)}

def call_claude(system: str, user: str, json_reply: bool) -> dict:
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
        payload["output_config"] = {"format": {"type": "json_schema", "schema": {
            "type": "object", "properties": {"text": {"type": "string"}, "show_alternatives": {"type": "boolean"}},
            "required": ["text", "show_alternatives"], "additionalProperties": False,
        }}}
    request = Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"},
    )
    with urlopen(request, timeout=60) as response:
        result = json.load(response)
    return {
        "text": "".join(block["text"] for block in result["content"] if block["type"] == "text"),
        "model": result["model"], "tokens_in": result["usage"]["input_tokens"],
        "tokens_out": result["usage"]["output_tokens"],
    }
