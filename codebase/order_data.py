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
        self.products = seed.get("products", [])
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

    def replacement_products(self, order_id: str, *, fast_only: bool = False) -> dict:
        order = self.orders[order_id]
        product_type = order["product"].get("product_type")
        matches = {}
        if not product_type:
            return matches
        for product in self.products:
            shop_id = product["shop_id"]
            if (shop_id == order["shop_id"] or shop_id not in self.shops
                    or product["product_type"] != product_type or product["in_stock"] is not True
                    or (fast_only and product.get("fast_delivery_2h") is not True)):
                continue
            matches.setdefault(shop_id, product)
        return matches

    def evaluate(self, order_id: str, now: str = DEMO_NOW) -> dict:
        buyer = self.locations[self.orders[order_id]["buyer_location_id"]]
        shops = self.shops.values()
        if self.products:
            shops = [self.shops[shop_id] for shop_id in self.replacement_products(order_id, fast_only=True)]
        return evaluate_order_rules(self.rule_orders[order_id], list(shops), (buyer["lat"], buyer["lng"]), now)
