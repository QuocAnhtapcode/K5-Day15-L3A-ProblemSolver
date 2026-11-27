"""Local Ollama adapter. The starter runner records the usage returned by Ollama."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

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
def call_model(system: str, user: str) -> dict:
    if MODEL_PROVIDER == "fake":
        return {"text": "1", "model": "fake", "tokens_in": 0, "tokens_out": 0}
    if MODEL_PROVIDER != "ollama":
        raise NotImplementedError("Đặt MODEL_PROVIDER=ollama hoặc fake.")
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "keep_alive": "20m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": 2048, "num_predict": 5},
    }
    request = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=90) as response:
        result = json.load(response)
    return {"text": result["message"]["content"], "model": result["model"],
            "tokens_in": result["prompt_eval_count"], "tokens_out": result.get("eval_count", 0)}
