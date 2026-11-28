"""Facts-only adapter for the separate ORD showcase; no legacy decisions or contacts."""

import hashlib
import json
from collections import defaultdict
from datetime import timedelta, timezone
from pathlib import Path

from .rule_engine import evaluate_order_rules, ordered_eta_revisions, record_rule_assessment

SEED_PATH = Path(__file__).resolve().parents[1] / "spec" / "database_ps.json"
LAZADA_SEED_PATH = Path(__file__).resolve().parents[1] / "data" / "database_ps_lazada.json"
DEMO_NOW = "2026-11-27T15:30:00+07:00"
# Explicit server-owned synthetic showcase scope, NOT real buyer authentication.
DEMO_ORDERS = ("ORD-01", "ORD-02", "ORD-03", "ORD-04")
DEMO_ZONE = timezone(timedelta(hours=7))
SEED_STATUSES = {
    "ORDER_PLACED": "CREATED", "PAYMENT_CONFIRMED": "CREATED", "WAYBILL_CREATED": "PRE_HANDOVER",
    "STOCK_CHECKED": "PACKING", "INVENTORY_RESERVED": "PACKING",
    "SHOP_HANDOVER_PENDING": "PRE_HANDOVER", "SHOP_PREPARATION_DELAY": "PACKING",
    "HUB_ARRIVED": "ARRIVED_HUB", "ASSIGNED_DRIVER": "DRIVER_ASSIGNED",
    "CARRIER_EXCEPTION_LOST": "CARRIER_EXCEPTION",
}


class OrderData:
    def __init__(self, path: Path = SEED_PATH):
        raw = path.read_bytes()
        seed = json.loads(raw.decode("utf-8-sig"))
        for table, identifier in (("orders", "order_id"), ("shops", "shop_id"), ("locations", "location_id"),
                                  ("shippers", "shipper_id"), ("tracking_logs", "log_id"), ("eta_history", "id")):
            if len({row[identifier] for row in seed[table]}) != len(seed[table]):
                raise ValueError("ORD_DATA_INVALID: duplicate primary key")
        self.source_sha256 = hashlib.sha256(raw).hexdigest()
        self.metadata = {"schema_version": "ord-facts-v2", "synthetic": True, "as_of": DEMO_NOW,
                         "source_sha256": self.source_sha256, "policy_version": "ord-readonly-v2"}
        self.orders = {o["order_id"]: {k: o[k] for k in (
            "order_id", "shop_id", "user_id", "buyer_location_id", "placed_at", "initial_eta", "current_eta", "shipper_id"
        )} | {"product": {k: o["product"][k] for k in ("name", "price", "category")}} for o in seed["orders"]}
        self.order_product_types = {o["order_id"]: o["product"].get("product_type") for o in seed["orders"]}
        self.products = [{key: row[key] for key in ("product_id", "product_type", "shop_id", "name",
                                                    "price_vnd", "in_stock")}
                         for row in seed.get("products", [])]
        self.shops = {s["shop_id"]: {k: s[k] for k in (
            "shop_id", "name", "category", "lat", "lng", "rating", "fast_delivery_2h", "location_id"
        )} | {"address": "Điểm bán minh họa · Hà Nội"} for s in seed["shops"]}
        if any(product["shop_id"] not in self.shops for product in self.products):
            raise ValueError("ORD_DATA_INVALID: orphan catalog product")
        self.locations = {loc["location_id"]: {k: loc[k] for k in (
            "location_id", "name", "type", "lat", "lng", "pickup_supported"
        )} | {"address": "Khu vực minh họa · Hà Nội", "open_hours": loc.get("open_hours"),
              "hub_role": loc.get("hub_role", "UNKNOWN")} for loc in seed["locations"]}
        self.shippers = {s["shipper_id"]: {"shipper_id": s["shipper_id"], "name": "Bưu tá demo"}
                         for s in seed["shippers"]}
        etas, logs = defaultdict(list), defaultdict(list)
        for record in seed["eta_history"]:
            if record["order_id"] not in self.orders:
                raise ValueError("ORD_DATA_INVALID: orphan ETA revision")
            etas[record["order_id"]].append({k: record[k] for k in ("id", "old_eta", "new_eta", "updated_at")})
        for log in seed["tracking_logs"]:
            if log["order_id"] not in self.orders:
                raise ValueError("ORD_DATA_INVALID: orphan tracking event")
            location = self.locations[log["location_id"]]
            kind = location["type"] if location["type"] != "HUB" else location["hub_role"]
            logs[log["order_id"]].append({
                "event_id": log["log_id"], "timestamp": log["timestamp"],
                "status": SEED_STATUSES.get(log["status"], log["status"]), "raw_status": log["status"],
                "location_id": location["location_id"], "location_type": kind,
                "lat": location["lat"], "lng": location["lng"],
                "pickup_supported": location["pickup_supported"], "source_ref": f"tracking_logs/{log['log_id']}",
            })
        self.rule_orders = {}
        for oid, order in self.orders.items():
            if (order["shop_id"] not in self.shops or order["buyer_location_id"] not in self.locations
                    or (order.get("shipper_id") and order["shipper_id"] not in self.shippers)):
                raise ValueError("ORD_DATA_INVALID: orphan foreign key")
            try:
                chronology = [row for _, row in ordered_eta_revisions(etas[oid])]
            except (TypeError, ValueError):
                chronology = etas[oid]  # The evaluator reports invalid ETA timestamps separately.
            rule_order = {
                "order_id": oid, "shop_id": order["shop_id"], "category": order["product"]["category"],
                "shipper_id": order.get("shipper_id"), "current_eta": order["current_eta"],
                "initial_eta": order["initial_eta"], "eta_precision": "DATE", "eta_revisions": etas[oid],
                "tracking_logs": logs[oid],
                "eta_history": [order["initial_eta"], *(row["new_eta"] for row in chronology)],
            }
            self.rule_orders[oid] = rule_order
            canonical = json.dumps(rule_order, sort_keys=True, ensure_ascii=False)
            order["version"] = hashlib.sha256(canonical.encode()).hexdigest()[:16]
        self.migration_report = {**self.metadata,
            "counts": {k: len(seed[k]) for k in seed}, "normalized_orders": len(self.orders),
            "tracking_logs": sum(map(len, logs.values())), "eta_revisions": sum(map(len, etas.values())),
            "dropped_decision_fields": ["diagnosis", "routing_actions", "map_pins", "route_points", "sla_breached", "delay_count"],
            "dropped_private_fields": ["phone", "plate", "internal_note", "driver_note", "pickup_pin"],
            "unresolved": ["Hub roles not supplied", "ETA date-only; no invented deadline hour",
                           "ORD financial/pickup execution policy unapproved; drafts only"],
        }

    def evaluate(self, order_id: str, now: str = DEMO_NOW) -> dict:
        buyer = self.locations[self.orders[order_id]["buyer_location_id"]]
        result = evaluate_order_rules(self.rule_orders[order_id], list(self.shops.values()), (buyer["lat"], buyer["lng"]), now)
        record_rule_assessment({key: result[key] for key in (
            "root_cause", "policy_version", "matched_rule_ids", "data_quality_flags")})
        return result
