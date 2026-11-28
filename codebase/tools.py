"""Tools restricted to synthetic records and an internal SQLite draft store."""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

if __package__:
    from .tracing import tool
else:
    from tracing import tool

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DEMO_OWNER = "demo-buyer"


@tool
def lookup_order(order_id: str) -> dict | None:
    """Tra đơn: mã demo -> snapshot thuộc người mua demo, hoặc None. Chỉ đọc."""
    orders = json.loads((DATA / "demo_orders.json").read_text(encoding="utf-8"))
    return next((order for order in orders if order["id"] == order_id and order["owner"] == DEMO_OWNER), None)


@tool
def calculate_facts(order: dict) -> dict:
    """Tính tình trạng: snapshot đơn -> giờ trễ, ETA, độ mới và quyền lợi demo. Chỉ đọc."""
    policy = json.loads((DATA / "delay_policy.json").read_text(encoding="utf-8"))
    now = datetime.fromisoformat(policy["clock"])

    def age(timestamp):
        return int((now - datetime.fromisoformat(timestamp)).total_seconds() // 3600)

    delay = max(0, age(order["promised_at"])) if order["promised_at"] else None
    tracking = order["tracking"]
    history = order["eta_history"]
    benefit = 0
    if delay is not None and order["status"] in {"IN_TRANSIT", "DELIVERY_FAILED"} and not order["benefit_used"]:
        benefit = next((amount for minimum, amount in policy["bands"] if delay >= minimum), 0)
    return {
        "status": order["status"], "delay": delay, "eta": history[-1] if history else None,
        "shifts": sum(new > old for old, new in zip([order["promised_at"], *history], history) if old),
        "stale": age(tracking["at"]) > policy["stale_hours"],
        "stuck": age(order["last_movement_at"]) > policy["stuck_hours"],
        "scan": tracking, "benefit": benefit, "benefit_used": order["benefit_used"],
        "review_limit": policy["review_limit_vnd"], "policy": policy["version"],
    }


@tool
def save_draft(order_id: str, action: str, facts: dict) -> dict:
    """Lưu nháp: mã đơn, hướng và facts -> mã nháp PENDING_REVIEW. Chỉ ghi SQLite cục bộ."""
    db_path = Path(os.environ.get("DRAFT_DB") or ROOT / ".demo-state" / "drafts.sqlite")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    receipt = f"NHAP-{order_id.removeprefix('DEMO-')}-{action}"
    amount = facts["benefit"] if action == "COMPENSATION" else None
    payload = json.dumps({"order_id": order_id, "action": action, "amount_vnd": amount,
                          "facts": facts, "external_effect": False}, ensure_ascii=False)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS drafts (
            receipt TEXT PRIMARY KEY, payload TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING_REVIEW')""")
        db.execute("INSERT INTO drafts(receipt, payload) VALUES (?, ?) ON CONFLICT(receipt) DO NOTHING",
                   (receipt, payload))
        status = db.execute("SELECT status FROM drafts WHERE receipt=?", (receipt,)).fetchone()[0]
    return {"receipt": receipt, "status": status}
