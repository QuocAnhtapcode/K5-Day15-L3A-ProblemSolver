"""Nạp fixture và chuyển schema dữ liệu demo sang hợp đồng Rule Engine."""

import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .rule_engine import TIME_FORMAT, evaluate_order_rules


SEED_PATH = Path(__file__).resolve().parents[1] / "spec" / "database_ps.json"
DEMO_NOW = "2026-11-27 15:30"
DEMO_ORDERS = ("ORD-01", "ORD-02", "ORD-03", "ORD-04")
DEMO_ZONE = timezone(timedelta(hours=7))

SEED_STATUSES = {
    "ORDER_PLACED": "CREATED",
    "PAYMENT_CONFIRMED": "CREATED",
    "WAYBILL_CREATED": "CREATED",
    "STOCK_CHECKED": "PACKING",
    "INVENTORY_RESERVED": "PACKING",
    "SHOP_HANDOVER_PENDING": "PACKING",
    "SHOP_PREPARATION_DELAY": "PACKING",
    "HUB_ARRIVED": "ARRIVED_HUB",
}
SORTING_HUBS = {"LOC-HUB-LONG-BIEN", "LOC-HUB-LANG-HA"}


class OrderData:
    def __init__(self, path: Path = SEED_PATH):
        seed = json.loads(path.read_text(encoding="utf-8-sig"))
        self.orders = {order["order_id"]: order for order in seed["orders"]}
        self.shops = {shop["shop_id"]: shop for shop in seed["shops"]}
        self.locations = {location["location_id"]: location for location in seed["locations"]}
        self.shippers = {shipper["shipper_id"]: shipper for shipper in seed["shippers"]}
        etas = defaultdict(list)
        logs = defaultdict(list)
        for record in sorted(seed["eta_history"], key=lambda entry: entry["updated_at"]):
            etas[record["order_id"]].append(record["new_eta"])
        for log in seed["tracking_logs"]:
            location = self.locations[log["location_id"]]
            location_type = location["type"]
            if location_type == "HUB":
                location_type = "SORTING_HUB" if location["location_id"] in SORTING_HUBS else "DELIVERY_HUB"
            logs[log["order_id"]].append({
                "timestamp": datetime.fromisoformat(log["timestamp"]).astimezone(DEMO_ZONE).strftime(TIME_FORMAT),
                "status": SEED_STATUSES.get(log["status"], log["status"]),
                "location_id": location["location_id"],
                "location_type": location_type,
                "lat": location["lat"],
                "lng": location["lng"],
                "pickup_supported": location.get("pickup_supported", False),
            })
        self.rule_orders = {
            order_id: {
                "order_id": order_id,
                "shop_id": order["shop_id"],
                "category": order["product"]["category"],
                "shipper_id": order.get("shipper_id"),
                "eta_history": [order["initial_eta"], *etas[order_id]],
                "tracking_logs": logs[order_id],
            }
            for order_id, order in self.orders.items()
        }

    def evaluate(self, order_id: str, now: str = DEMO_NOW) -> dict:
        buyer = self.locations[self.orders[order_id]["buyer_location_id"]]
        return evaluate_order_rules(self.rule_orders[order_id], list(self.shops.values()), (buyer["lat"], buyer["lng"]), now)
