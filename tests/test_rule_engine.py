"""Nghiệm thu §8 và so sánh toàn bộ JSON của bốn đơn demo."""

import json
import math
import unittest
from datetime import datetime, timedelta

from codebase.order_data import DEMO_ORDERS, OrderData
from codebase.rule_engine import TIME_FORMAT, evaluate_order_rules


class RuleEngineTests(unittest.TestCase):
    buyer = (21.0, 105.85)

    def evaluate(self, status, location, age, etas=1, *, lat=21.009, pickup=False, hour=10, shipper=None, shops=()):
        now = datetime(2026, 11, 28, hour)
        order = {
            "order_id": "TEST", "shop_id": "original", "category": "Mẹ & Bé", "shipper_id": shipper,
            "eta_history": ["ETA"] * etas,
            "tracking_logs": [{
                "timestamp": (now - timedelta(hours=age)).strftime(TIME_FORMAT),
                "status": status, "location_type": location, "lat": lat, "lng": 105.85,
                "pickup_supported": pickup,
            }] if status else [],
        }
        return evaluate_order_rules(order, shops, self.buyer, now.strftime(TIME_FORMAT))

    def test_section_eight(self):
        def shop(shop_id, latitude, category="Mẹ & Bé", fast=True):
            return {"shop_id": shop_id, "category": category, "fast_delivery_2h": fast,
                    "lat": latitude, "lng": 105.85}

        shops = [shop("far", 21.09), shop("third", 21.036), shop("second", 21.027), shop("first", 21.009),
                 shop("wrong-category", 21.001, "Gia dụng"), shop("slow", 21.002, fast=False)]
        cases = [
            (("PICKED_UP", "SORTING_HUB", 2), {}, ("ON_TRACK", "NONE", False, False, [])),
            (("PACKING", "SHOP", 96), {"shops": shops}, ("SHOP_DELAY_HANDOVER", "SHOP", True, False, ["first", "second"])),
            (("CREATED", "SHOP", 48, 2), {}, ("SHOP_DELAY_HANDOVER", "SHOP", False, False, [])),
            (("PACKING", "SHOP", 24, 4), {}, ("SHOP_DELAY_HANDOVER", "SHOP", True, False, [])),
            (("ARRIVED_HUB", "SORTING_HUB", 48), {}, ("TRANSIT_HUB_STUCK", "SHOP_AND_SUPPORT", False, False, [])),
            (("ARRIVED_HUB", "SORTING_HUB", 120), {}, ("TRANSIT_HUB_STUCK", "SHOP_AND_SUPPORT", True, False, [])),
            (("ARRIVED_HUB", "SORTING_HUB", 119), {}, ("TRANSIT_HUB_STUCK", "SHOP_AND_SUPPORT", False, False, [])),
            (("ARRIVED_HUB", "DELIVERY_HUB", 24), {"pickup": True}, ("LOCAL_HUB_BACKLOG", "HUB_OR_SHIPPER", False, True, [])),
            (("ARRIVED_HUB", "DELIVERY_HUB", 24), {"pickup": True, "lat": 21.036}, ("LOCAL_HUB_BACKLOG", "HUB_OR_SHIPPER", False, False, [])),
            (("ARRIVED_HUB", "DELIVERY_HUB", 24), {"pickup": True, "hour": 21}, ("LOCAL_HUB_BACKLOG", "HUB_OR_SHIPPER", False, False, [])),
            (("ARRIVED_HUB", "DELIVERY_HUB", 144, 5), {}, ("LOCAL_HUB_BACKLOG", "HUB_OR_SHIPPER", False, False, [])),
            (("OUT_FOR_DELIVERY", "DELIVERY_HUB", 2, 6), {"shipper": "X"}, ("OUT_FOR_DELIVERY", "SHIPPER", False, False, [])),
        ]
        for number, (args, kwargs, expected) in enumerate(cases, start=1):
            with self.subTest(number=number):
                actual = self.evaluate(*args, **kwargs)
                self.assertEqual((actual["root_cause"], actual["routing_target"], actual["instant_cancel_eligible"],
                                  actual["hub_pickup_eligible"], [s["shop_id"] for s in actual["alternative_shops"]]), expected)
        with self.subTest(number=13), self.assertRaisesRegex(ValueError, "tracking_logs is empty"):
            self.evaluate(None, None, 0)

    def test_distance_guard_uses_unrounded_value(self):
        latitude = self.buyer[0] + math.degrees(2.999 / 6371)
        actual = self.evaluate("ARRIVED_HUB", "DELIVERY_HUB", 24, lat=latitude, pickup=True)
        self.assertEqual(actual["hub_distance_km"], 3.0)
        self.assertTrue(actual["hub_pickup_eligible"])
        latitude = self.buyer[0] + math.degrees(5.001 / 6371)
        shop = {"shop_id": "out", "category": "Mẹ & Bé", "fast_delivery_2h": True, "lat": latitude, "lng": 105.85}
        self.assertEqual(self.evaluate("PACKING", "SHOP", 96, shops=[shop])["alternative_shops"], [])

    def test_four_seed_orders_against_complete_json(self):
        data = OrderData()
        shop_chips = ["Yêu cầu xuất kho trong 24h", "Hỏi lý do chưa giao ĐVVC", "Xác nhận tình trạng tồn kho"]
        expected_rows = {
            "ORD-01": ("SHOP_DELAY_HANDOVER", 4, 4.0, "SHOP", shop_chips, False, None, True,
                       [{**data.shops["SHOP-BABYKID"], "distance_km": 3.9}]),
            "ORD-02": ("LOCAL_HUB_BACKLOG", 2, 3.3, "HUB_OR_SHIPPER",
                       ["Giữ hàng tại bưu cục để tôi ra lấy", "Ưu tiên phát giúp tôi hôm nay"], True, 1.3, False, []),
            "ORD-03": ("OUT_FOR_DELIVERY", 1, 0.3, "SHIPPER",
                       ["Hẹn khung giờ nhận (sau 17h)", "Gửi lễ tân / bảo vệ", "Gửi ghim vị trí chính xác"], False, None, False, []),
            "ORD-04": ("SHOP_DELAY_HANDOVER", 1, 1.0, "SHOP", shop_chips, False, None, False, []),
        }
        fields = ("root_cause", "delay_count", "stuck_days", "routing_target", "quick_chips", "hub_pickup_eligible",
                  "hub_distance_km", "instant_cancel_eligible", "alternative_shops")
        for order_id in DEMO_ORDERS:
            with self.subTest(order_id=order_id):
                expected = {"order_id": order_id, "show_phone": True, **dict(zip(fields, expected_rows[order_id]))}
                self.assertEqual(json.dumps(data.evaluate(order_id), sort_keys=True), json.dumps(expected, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
