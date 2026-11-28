"""Luồng demo cục bộ cho chẩn đoán, bàn giao, tự lấy hàng và hủy đơn."""

import re
import secrets
from datetime import date, datetime, timedelta

from .order_chat import AI_AGENT, PERSONAL_TEXT, SHIPPER_DIRECT, SHOP_DIRECT, chat_reply
from .order_data import DEMO_NOW, DEMO_ORDERS, OrderData
from .rule_engine import TIME_FORMAT, haversine_km, latest_tracking_log


STATUS_LABELS = {
    "ON_TRACK": "Theo tiến độ", "SHOP_DELAY_HANDOVER": "Chưa bàn giao",
    "TRANSIT_HUB_STUCK": "Kẹt kho trung chuyển", "LOCAL_HUB_BACKLOG": "Chờ phát tại bưu cục",
    "OUT_FOR_DELIVERY": "Bưu tá đang giao",
}
ORDER_ID = re.compile(r"\bORD-\d+\b", re.IGNORECASE)
REFUND_MINUTES = 5  # Mốc minh họa trong UI_WIREFRAME_SPEC.md.


class OrderError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def show_date(value: str) -> str:
    return date.fromisoformat(value).strftime("%d/%m/%Y")


class OrderWorkspace:
    def __init__(self, data: OrderData, now: str = DEMO_NOW):
        self.data = data
        self.now = now

    def diagnosis(self, order_id: str) -> dict:
        if order_id not in DEMO_ORDERS:
            raise OrderError(404, "Mã đơn này chưa có trong phiên demo. Vui lòng chọn một đơn trong danh sách.")
        order = self.data.orders[order_id]
        rule_order = self.data.rule_orders[order_id]
        rules = self.data.evaluate(order_id, self.now)
        latest = latest_tracking_log(rule_order["tracking_logs"])
        shop = self.data.shops[order["shop_id"]]
        location = self.data.locations[latest["location_id"]]
        shipper = self.data.shippers.get(order.get("shipper_id"))
        cause = rules["root_cause"]
        handoff = self.handoff_contact(rules, shop, location, shipper)
        status = STATUS_LABELS[cause]
        days = f"{rules['stuck_days']:g}".replace(".", ",")
        shift = f"Ngày giao dự kiến đã dời {rules['delay_count']} lần."
        summaries = {
            "ON_TRACK": f"Lần cập nhật gần nhất ghi nhận đơn tại {location['name']}.",
            "SHOP_DELAY_HANDOVER": f"{shop['name']} chưa bàn giao kiện cho đơn vị vận chuyển. Điểm ghi nhận gần nhất là {shop['address']}, cách đây {days} ngày.",
            "TRANSIT_HUB_STUCK": f"Đơn đang đứng yên tại {location['name']} {days} ngày. Shop là đầu mối hỗ trợ tra soát với đơn vị vận chuyển.",
            "LOCAL_HUB_BACKLOG": f"Đơn đang chờ phát tại {location['name']} {days} ngày. Bưu cục đang phụ trách kiện hàng.",
            "OUT_FOR_DELIVERY": f"{shipper['name'] if shipper else 'Bưu tá'} đã nhận kiện và đang đi giao.",
        }
        product = order["product"]
        timestamp = datetime.strptime(latest["timestamp"], TIME_FORMAT)
        return {
            "order_id": order_id, "product": {key: product[key] for key in ("name", "price", "category")},
            "summary": f"{summaries[cause]} {shift}", "status_label": status, "shop_name": shop["name"],
            "current_eta": order["current_eta"], "current_eta_display": show_date(order["current_eta"]),
            "eta_history": rule_order["eta_history"], "last_scan_at": latest["timestamp"], "rules": {
                **rules, "alternative_shops": self.alternative_products(order, rules["alternative_shops"]),
            },
            "handoff": handoff,
            "route_points": [{**point, "status": "active_shipper" if point["status"] == "out_for_delivery" else point["status"]}
                             for point in order["route_points"]],
            "cancel_reasons": self.cancel_reasons(rules, datetime.strptime(self.now, TIME_FORMAT) - timestamp),
            "refund_minutes": REFUND_MINUTES,
        }

    def alternative_products(self, order: dict, shops: list[dict]) -> list[dict]:
        if self.data.products:
            catalog = self.data.replacement_products(order["order_id"], fast_only=True)
            return [self.catalog_suggestion(shop, catalog[shop["shop_id"]], order["product"]["category"],
                                            shop["distance_km"], fast_delivery=True) for shop in shops]
        matches = []
        for shop in shops:
            product = next((item["product"] for item in self.data.orders.values()
                            if item["shop_id"] == shop["shop_id"]
                            and item["product"]["name"] == order["product"]["name"]), None)
            if product:
                fields = ("shop_id", "name", "address", "lat", "lng", "rating", "distance_km")
                matches.append({**{key: shop[key] for key in fields},
                                "product": {key: product[key] for key in ("name", "price", "category")}})
        return matches

    @staticmethod
    def catalog_suggestion(shop: dict, product: dict, category: str, distance: float, *, fast_delivery: bool) -> dict:
        return {**{key: shop[key] for key in ("shop_id", "name", "address", "lat", "lng", "rating")},
                "distance_km": round(distance, 2), "fast_delivery_2h": fast_delivery,
                "product": {"name": product["name"], "price": product["price_vnd"], "category": category}}

    def reorder_suggestions(self, order_id: str) -> list[dict]:
        order = self.data.orders[order_id]
        buyer = self.data.locations[order["buyer_location_id"]]
        candidates = []
        for shop_id, product in self.data.replacement_products(order_id).items():
            shop = self.data.shops[shop_id]
            distance = haversine_km(buyer["lat"], buyer["lng"], shop["lat"], shop["lng"])
            candidates.append((distance, shop, product))
        candidates.sort(key=lambda entry: entry[0])
        return [self.catalog_suggestion(shop, product, order["product"]["category"], distance, fast_delivery=False)
                for distance, shop, product in candidates[:2]]

    @staticmethod
    def handoff_contact(rules: dict, shop: dict, location: dict, shipper: dict | None) -> dict | None:
        routing = rules["routing_target"]
        if routing in {"SHOP", "SHOP_AND_SUPPORT"}:
            name, phone, kind, mode = shop["name"], "000.000.0301", "shop", SHOP_DIRECT
            label = f"Chat trực tiếp với {name.split(' - ')[0]}"
        elif routing == "HUB_OR_SHIPPER":
            name, phone, kind, mode = location["name"], location.get("hub_manager_phone"), "hub", SHIPPER_DIRECT
            label = "Chuyển trò chuyện sang bưu cục"
        elif routing == "SHIPPER" and shipper:
            phone = shipper["phone"] if shipper["phone"].startswith("000") else "000.000.0101"
            name, kind, mode = shipper["name"], "shipper", SHIPPER_DIRECT
            label = "Chuyển trò chuyện sang Shipper"
        else:
            return None
        return {"name": name, "label": label, "kind": kind, "mode": mode,
                "phone": phone if rules["show_phone"] and phone and phone.startswith("000") else None}

    @staticmethod
    def cancel_reasons(rules: dict, elapsed: timedelta) -> list[str]:
        if not rules["instant_cancel_eligible"]:
            return []
        days = f"{rules['stuck_days']:g}".replace(".", ",")
        if rules["root_cause"] == "TRANSIT_HUB_STUCK":
            return [f"Kiện hàng đã đứng yên tại kho trung chuyển {days} ngày."]
        reasons = []
        if elapsed >= timedelta(days=3):
            reasons.append(f"Shop chưa bàn giao kiện cho đơn vị vận chuyển sau {days} ngày.")
        if rules["delay_count"] >= 3:
            reasons.append(f"Ngày giao dự kiến đã dời {rules['delay_count']} lần.")
        return reasons


class OrderSession:
    def __init__(self, workspace: OrderWorkspace):
        self.workspace = workspace
        self.selected = None
        self.mode = AI_AGENT
        self.histories: dict[str, list[dict]] = {}
        self.pickups: dict[str, dict] = {}
        self.cancellations: dict[str, dict] = {}

    def list_orders(self) -> dict:
        items = []
        for order_id in DEMO_ORDERS:
            info = self.workspace.diagnosis(order_id)
            rules = info["rules"]
            items.append({key: info[key] for key in ("order_id", "product", "shop_name", "status_label")} | {
                key: rules[key] for key in ("root_cause", "delay_count", "stuck_days", "instant_cancel_eligible")
            } | {"cancelled": order_id in self.cancellations})
        return {"orders": items, "demo_now": self.workspace.now, "active_order_id": self.selected}

    def diagnose_order(self, order_id: str) -> dict:
        info = self.workspace.diagnosis(order_id)
        self.selected = order_id
        self.mode = AI_AGENT
        return {**info, "chat_mode": self.mode, "cancellation": self.cancellations.get(order_id)}

    def initiate_handoff(self, order_id: str, target_type: str) -> dict:
        info = self.active_order(order_id)
        contact = info["handoff"]
        expected = "SHOP" if contact and contact["mode"] == SHOP_DIRECT else "SHIPPER"
        if contact and contact["kind"] == "hub":
            expected = "HUB"
        if not contact or target_type != expected:
            raise OrderError(409, "Đầu mối này chưa được mở cho đơn đang chọn.")
        self.mode = contact["mode"]
        ticket = {key: info[key] for key in ("order_id", "product", "status_label", "summary", "eta_history")}
        topic = {"shop": "trao đổi về việc bàn giao kiện hàng", "hub": "hỏi về phát hàng hoặc nhận tại bưu cục",
                 "shipper": "trao đổi về giờ giao hoặc điểm nhận"}[contact["kind"]]
        greeting = f"Chào bạn, tôi đã nhận hồ sơ #{order_id} trong phiên mô phỏng. Bạn có thể {topic} tại đây."
        self.remember(order_id, self.mode, greeting)
        return {"chat_mode": self.mode, "contact": contact, "context_ticket": ticket,
                "quick_chips": info["rules"]["quick_chips"], "greeting": greeting}

    def return_to_ai(self, order_id: str) -> dict:
        self.active_order(order_id)
        self.mode = AI_AGENT
        return {"chat_mode": self.mode}

    def chat(self, text: str) -> dict:
        if not isinstance(text, str) or not text.strip() or len(text) > 1000:
            raise OrderError(400, "Vui lòng nhập tin nhắn từ 1 đến 1.000 ký tự.")
        text = text.strip()
        selection = None
        order_id = self.selected
        if self.mode == AI_AGENT:
            ids = {order_id.upper() for order_id in ORDER_ID.findall(text)}
            if len(ids) > 1 or (self.selected is None and not ids):
                choices = sorted(self.list_orders()["orders"], key=lambda item: (
                    item["cancelled"], not item["instant_cancel_eligible"], -item["stuck_days"],
                ))
                ids_for_prompt = ", ".join(item["order_id"] for item in choices if not item["cancelled"])
                prompt = (f"Bạn muốn kiểm tra đơn nào? Chọn một đơn trong danh sách: {ids_for_prompt}."
                          if ids_for_prompt else "Các đơn demo trong phiên này đã hủy. Bạn có thể chọn một đơn để xem lại.")
                return {"chat_mode": AI_AGENT, "text": prompt, "source": "system", "diagnosis": None}
            order_id = next(iter(ids), order_id)
            if self.selected != order_id:
                selection = {**self.workspace.diagnosis(order_id), "chat_mode": AI_AGENT,
                             "cancellation": self.cancellations.get(order_id)}
        cancellation = self.cancellations.get(order_id)
        if cancellation:
            tagged_shop = next((shop for shop in cancellation["alternative_shops"]
                                if shop["shop_id"] == cancellation.get("tagged_shop_id")), None)
            if tagged_shop is None:
                self.selected = order_id
                return {"chat_mode": self.mode, "text": "Đơn đã hủy. Bạn có thể gắn một sản phẩm gợi ý để hỏi thêm.",
                        "source": "system", "diagnosis": selection}
            info = selection or self.workspace.diagnosis(order_id)
            reply = chat_reply(AI_AGENT, text, info, self.histories.get(order_id, []), tagged_shop=tagged_shop)
        else:
            info = selection or self.active_order(order_id)
            reply = chat_reply(self.mode, text, info, self.histories.get(order_id, []))
        self.selected = order_id
        self.remember(order_id, "BUYER", text)
        self.remember(order_id, self.mode, reply["text"])
        return {**reply, "chat_mode": self.mode, "diagnosis": selection}

    def remember(self, order_id: str, role: str, text: str):
        history = self.histories.setdefault(order_id, [])
        history.append({"role": role, "text": PERSONAL_TEXT.sub("[đã ẩn]", text)[:500]})
        del history[:-4]

    def active_order(self, order_id: str) -> dict:
        info = self.workspace.diagnosis(order_id)
        if self.selected != order_id:
            raise OrderError(409, "Hãy chọn lại đơn này trước khi thực hiện thao tác.")
        if order_id in self.cancellations:
            raise OrderError(409, "Đơn này đã hủy trong phiên mô phỏng.")
        return info

    def generate_hub_pickup(self, order_id: str, hub_id: str) -> dict:
        info = self.active_order(order_id)
        hub_log = latest_tracking_log(self.workspace.data.rule_orders[order_id]["tracking_logs"])
        if not info["rules"]["hub_pickup_eligible"] or hub_log["location_id"] != hub_id:
            raise OrderError(409, "Đơn này chưa mở lựa chọn nhận tại bưu cục đã chọn.")
        if order_id not in self.pickups:
            source = self.workspace.data.orders[order_id]
            seed = source["routing_actions"]["hub_pickup_info"] or {}
            if seed.get("hub_id") != hub_id:
                seed = {}
            hub = self.workspace.data.locations[hub_id]
            buyer = self.workspace.data.locations[source["buyer_location_id"]]
            route = seed.get("route")
            if not route:
                route = {"source": "STRAIGHT_LINE", "distance_km": info["rules"]["hub_distance_km"],
                         "geometry": {"coordinates": [[buyer["lng"], buyer["lat"]], [hub["lng"], hub["lat"]]]}}
            self.pickups[order_id] = {
                "pickup_pin": seed.get("pickup_pin") or f"{secrets.randbelow(10000):04d}",
                "hub_name": hub["name"], "hub_address": hub["address"], "open_hours": hub.get("open_hours"),
                "hub_coords": [hub["lat"], hub["lng"]], "buyer_coords": [buyer["lat"], buyer["lng"]], "route": route,
            }
        return self.pickups[order_id]

    def execute_instant_cancel(self, order_id: str, confirmed: bool, reason_code: str, alternative_shop_id: str | None) -> dict:
        if confirmed is not True or reason_code != "SLA_BREACHED":
            raise OrderError(400, "Cần xác nhận lý do hủy trước khi tiếp tục.")
        if order_id == self.selected and order_id in self.cancellations:
            return self.cancellations[order_id]
        info = self.active_order(order_id)  # Tính lại từ dữ kiện ở thời điểm thực thi.
        if not info["rules"]["instant_cancel_eligible"]:
            raise OrderError(409, "Đơn này chưa đủ điều kiện hủy tức thì.")
        alternatives = info["rules"]["alternative_shops"]
        if alternative_shop_id is not None and alternative_shop_id not in {shop["shop_id"] for shop in alternatives}:
            raise OrderError(409, "Shop thay thế đã chọn không còn trong danh sách phù hợp.")
        if not alternatives:
            alternatives = self.workspace.reorder_suggestions(order_id)
        result = {"order_id": order_id, "status": "CANCELLED_BY_SLA", "refund_amount": info["product"]["price"],
                  "refund_minutes": REFUND_MINUTES, "simulated": True, "alternative_shops": alternatives,
                  "reorder_shop_id": alternative_shop_id}
        self.cancellations[order_id] = result
        self.mode = AI_AGENT
        return result

    def replacement_choice(self, order_id: str, shop_id: str) -> tuple[dict, dict]:
        cancellation = self.cancellations.get(order_id)
        if self.selected != order_id or cancellation is None:
            raise OrderError(409, "Hãy xác nhận hủy đơn mô phỏng và chọn Shop thay thế có sẵn.")
        shop = next((item for item in cancellation["alternative_shops"] if item["shop_id"] == shop_id), None)
        if shop is None:
            raise OrderError(409, "Sản phẩm này không còn trong danh sách gợi ý của đơn.")
        return cancellation, shop

    def tag_replacement(self, order_id: str, shop_id: str) -> dict:
        cancellation, _ = self.replacement_choice(order_id, shop_id)
        cancellation["tagged_shop_id"] = shop_id
        return cancellation

    def draft_reorder(self, order_id: str, shop_id: str) -> dict:
        cancellation, shop = self.replacement_choice(order_id, shop_id)
        if "reorder_draft" not in cancellation:
            cancellation["reorder_draft"] = {"status": "PENDING_REVIEW", "shop_id": shop_id,
                                              "shop_name": shop["name"]}
        cancellation["tagged_shop_id"] = cancellation["reorder_draft"]["shop_id"]
        return cancellation["reorder_draft"]

    def reset_demo_order(self, order_id: str) -> dict:
        if self.selected != order_id:
            raise OrderError(409, "Hãy chọn đơn demo đã hủy để thử lại.")
        if self.cancellations.pop(order_id, None) is not None:
            self.histories.pop(order_id, None)
            self.pickups.pop(order_id, None)
        return self.diagnose_order(order_id)
