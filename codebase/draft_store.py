"""Atomic local-only draft receipts. No shipping/payment integration."""

import hashlib
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DraftConflict(Exception):
    """The same local draft identity already has a different payload."""


def create_draft(actor: str, order_id: str, incident: str, action: str, payload: dict) -> dict:
    path = Path(os.environ.get("WEB_DRAFT_DB") or ROOT / ".demo-state" / "web-drafts.sqlite")
    path.parent.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(json.dumps([actor, order_id, incident, action]).encode()).hexdigest()
    receipt = {**payload, "receipt": f"DRAFT-{key[:16].upper()}", "status": "PENDING_REVIEW",
               "action": action, "order_id": order_id, "external_effect": False, "simulated": True}
    encoded = json.dumps(receipt, ensure_ascii=False, sort_keys=True)
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS web_drafts (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("INSERT INTO web_drafts VALUES (?, ?) ON CONFLICT(id) DO NOTHING", (key, encoded))
        stored = db.execute("SELECT payload FROM web_drafts WHERE id=?", (key,)).fetchone()[0]
        if stored != encoded:
            raise DraftConflict()
        return json.loads(stored)
