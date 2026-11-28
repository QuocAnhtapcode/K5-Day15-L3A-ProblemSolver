"""Read-only diagnosis and confirmed, scoped local draft requests for synthetic ORD data."""
import hashlib
import json
import re
import secrets
import time
from datetime import datetime
from pathlib import Path

from .draft_store import DraftConflict, create_draft
from .order_chat import AI_AGENT, PERSONAL_TEXT, SHIPPER_DIRECT, SHOP_DIRECT, chat_reply
from .order_data import DEMO_NOW, DEMO_ORDERS, OrderData
from .rule_engine import POLICY_VERSION, haversine_km, parse_eta, parse_time, tracking_facts

STATUS_LABELS = {
    "ON_TRACK": "Đủ căn cứ theo tiến độ", "SHOP_DELAY_HANDOVER": "Chưa ghi nhận bàn giao",
    "TRANSIT_HUB_STUCK": "Tracking cũ tại kho trung chuyển", "LOCAL_HUB_BACKLOG": "Lần ghi nhận tại bưu cục",
    "OUT_FOR_DELIVERY": "Đã ghi nhận đang phát", "UNKNOWN": "Cần xác minh thêm", "TERMINAL": "Đã kết thúc",
    "CARRIER_EXCEPTION": "Có ghi nhận ngoại lệ vận chuyển",
}
ORDER_ID = re.compile(r"\bORD-\d+\b", re.IGNORECASE)
REPLACEMENT_CATALOG = Path(__file__).resolve().parents[1] / "data" / "ord-replacement-catalog.json"


class OrderError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


class OrderWorkspace:
    def __init__(self, data: OrderData, now: str = DEMO_NOW):
        self.data, self.now = data, now
        self.replacement_catalog = json.loads(REPLACEMENT_CATALOG.read_text(encoding="utf-8"))["products"]

    def version(self, order_id: str) -> str:
        snapshot = [self.data.orders[order_id], self.data.rule_orders[order_id], self.now, POLICY_VERSION]
        return hashlib.sha256(json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

    def diagnosis(self, order_id: str) -> dict:
        if order_id not in DEMO_ORDERS:
            raise OrderError(404, "Không tra được đơn trong phạm vi phiên demo này.")
        order = self.data.orders[order_id]
        rule_order = self.data.rule_orders[order_id]
        rules = self.data.evaluate(order_id, self.now)
        now = parse_time(self.now)
        scans, latest_is_unambiguous, _ = tracking_facts(rule_order["tracking_logs"], now)
        latest = scans[-1][1] if scans else None
        shop = self.data.shops[order["shop_id"]]
        location = self.data.locations[latest["location_id"]] if latest else None
        cause = rules["root_cause"]
        shift_count = rules["delay_count"]
        eta = parse_eta(order.get("current_eta"))
        eta_precision = "DATETIME" if isinstance(eta, datetime) else "DATE" if eta is not None else None
        eta_display = eta.strftime("%d/%m/%Y %H:%M" if eta_precision == "DATETIME" else "%d/%m/%Y") if eta else None
        if latest:
            days = f"{rules['stuck_days']:g}".replace(".", ",")
            summary = (f"Lần ghi nhận cuối: {location['name']} lúc {latest['timestamp']}. "
                       f"Đã {days} ngày từ cập nhật này; chưa xác nhận vị trí hiện tại.")
        else:
            summary = "Chưa có lần ghi nhận tracking đáng tin cậy để xác định vị trí kiện."
        if shift_count is None:
            summary += " Chưa xác định được số lần dời lịch."
        else:
            summary += f" Lịch dự kiến đã dời muộn {shift_count} lần."
        if cause == "SHOP_DELAY_HANDOVER":
            summary += " Chưa có sự kiện bàn giao cho vận chuyển trong dữ liệu."
        if rules["observed_state"] == "DRIVER_ASSIGNED":
            summary += " Mới phân công bưu tá, chưa ghi nhận đang phát."
        if rules["observed_state"] == "OUT_FOR_DELIVERY":
            summary += " Tracking đã ghi nhận đang phát."
        if cause == "TERMINAL":
            summary += " Tracking ghi nhận đã giao." if rules["observed_state"] == "DELIVERED" else " Tracking ghi nhận đơn đã hủy."
        if cause == "CARRIER_EXCEPTION":
            summary += " Tracking ghi nhận ngoại lệ vận chuyển; chưa có xác nhận nguyên nhân hay kết quả xử lý."
        if rules["data_quality_flags"]:
            summary += " Một phần dữ liệu cần xác minh; không suy đoán nguyên nhân."
        handoff = self.handoff_contact(rules, shop)
        points = []
        for _, log in scans:
            if points and points[-1]["location_id"] == log["location_id"]:
                points[-1]["timestamp_label"] = log["timestamp"]
                continue
            loc = self.data.locations[log["location_id"]]
            points.append({"step": len(points) + 1, "location_id": loc["location_id"], "label": loc["name"],
                           "lat": round(loc["lat"], 2), "lng": round(loc["lng"], 2),
                           "timestamp_label": log["timestamp"], "status": "completed"})
        if points and latest_is_unambiguous and cause == "OUT_FOR_DELIVERY":
            points[-1]["status"] = "active_shipper"
        elif points and latest_is_unambiguous and rules["observed_state"] == "DRIVER_ASSIGNED":
            points[-1]["status"] = "assigned"
        elif points and latest_is_unambiguous and cause in {"SHOP_DELAY_HANDOVER", "TRANSIT_HUB_STUCK", "LOCAL_HUB_BACKLOG"}:
            points[-1]["status"] = "stuck"
        hub_inquiry_eligible = (
            latest_is_unambiguous and location["type"] == "HUB" and latest["status"] == "ARRIVED_HUB"
            and not set(rules["data_quality_flags"]) & {
                "FUTURE_TRACKING", "TRACKING_INVALID", "CONFLICTING_LATEST_EVENTS", "UNKNOWN_STATUS"}
        )
        facts = [{"id": "F_SHIFTS", "value": shift_count, "source_ref": f"eta_history/{order_id}"}]
        if eta is not None:
            facts.insert(0, {"id": "F_ETA", "value": order["current_eta"], "source_ref": f"orders/{order_id}/current_eta"})
        if latest:
            facts.insert(0, {"id": "F_LAST_SCAN", "value": latest["timestamp"], "source_ref": latest["source_ref"]})
        if self.data.products:
            browse_shops, alternative_shops = self.catalog_suggestions(order_id), []
        else:
            browse_shops = self.alternative_products(order, rules["browse_shops"])
            alternative_shops = self.alternative_products(order, rules["alternative_shops"])
        return {
            "order_id": order_id, "order_version": self.version(order_id), "product": order["product"],
            "dataset": "lazada" if self.data.products else "ord",
            "summary": summary, "status_label": STATUS_LABELS[cause], "shop_name": shop["name"],
            "current_eta": order["current_eta"] if eta else None, "current_eta_display": eta_display,
            "eta_precision": eta_precision,
            "eta_history": [value for value in rule_order["eta_history"] if parse_eta(value) is not None] if shift_count is not None else [],
            "last_scan_at": latest["timestamp"] if latest else None,
            "rules": {**rules,
                      "hub_inquiry_eligible": hub_inquiry_eligible,
                      "browse_shops": browse_shops, "alternative_shops": alternative_shops},
            "handoff": handoff, "route_points": points,
            "cancel_reasons": ["Đủ điều kiện gửi yêu cầu kiểm tra theo kịch bản demo; cần người duyệt."]
                              if rules["instant_cancel_eligible"] else [],
            "facts": facts, "as_of": self.now, "synthetic": True, "external_effect": False,
        }

    def alternative_products(self, order: dict, shops: list[dict]) -> list[dict]:
        matches = []
        for shop in shops:
            product = next((o["product"] for o in self.data.orders.values()
                            if o["shop_id"] == shop["shop_id"] and o["product"]["name"] == order["product"]["name"]), None)
            if product:
                matches.append({**shop, "product": product})
        return matches

    def catalog_suggestions(self, order_id: str) -> list[dict]:
        order = self.data.orders[order_id]
        product = order["product"]
        if self.data.products:
            buyer = self.data.locations[order["buyer_location_id"]]
            candidates = {}
            for entry in self.data.products:
                shop_id = entry["shop_id"]
                if (shop_id == order["shop_id"] or entry["in_stock"] is not True
                        or entry["product_type"] != self.data.order_product_types[order_id]):
                    continue
                shop = self.data.shops[shop_id]
                candidates.setdefault(shop_id, (entry, shop))
            ranked = sorted(candidates.values(), key=lambda item: (
                haversine_km(buyer["lat"], buyer["lng"], item[1]["lat"], item[1]["lng"]), item[1]["shop_id"]))
            return [
                {"shop_id": shop["shop_id"], "name": shop["name"], "catalog_reference": True,
                 "address": shop["address"], "lat": round(shop["lat"], 2), "lng": round(shop["lng"], 2),
                 "source_ref": f"database_ps_lazada/products/{entry['product_id']}",
                 "product": {"name": entry["name"], "price": entry["price_vnd"], "category": product["category"]}}
                for entry, shop in ranked[:2]
            ]
        return [
            {"shop_id": entry["shop_id"], "name": entry["shop_name"], "catalog_reference": True,
             "source_ref": f"ord-replacement-catalog/{entry['product_id']}",
             "product": {"name": entry["name"], "price": entry["price_vnd"], "category": product["category"]}}
            for entry in self.replacement_catalog
            if entry["in_stock"] is True and entry["shop_id"] != order["shop_id"]
            and product["name"].casefold().startswith(entry["product_type"])
        ]

    @staticmethod
    def handoff_contact(rules, shop):
        routing = rules["routing_target"]
        if routing in {"SHOP", "SHOP_AND_SUPPORT"}:
            name, kind, mode = shop["name"], "shop", SHOP_DIRECT
        elif routing == "SHIPPER":
            name, kind, mode = "Bưu tá demo", "shipper", SHIPPER_DIRECT
        elif routing == "HUB_OR_SHIPPER":
            name, kind, mode = "Hỗ trợ vận chuyển demo", "hub", SHIPPER_DIRECT
        else:
            return None
        return {"name": name, "kind": kind, "mode": mode, "phone": None,
                "label": f"Mở hội thoại mô phỏng · {name}"}


class OrderSession:
    def __init__(self, workspace: OrderWorkspace):
        self.workspace = workspace
        self.actor = secrets.token_urlsafe(24)
        self.selected = None
        self.mode = AI_AGENT
        self.histories = {}
        self.pickups, self.cancellations, self.reorders, self.assessments = {}, {}, {}, {}
        self.replacement_tags = {}
        self.demo_rounds = {}

    def list_orders(self):
        items = []
        for oid in DEMO_ORDERS:
            info = self.workspace.diagnosis(oid)
            items.append({k: info[k] for k in ("order_id", "product", "shop_name", "status_label")} | {
                k: info["rules"][k] for k in ("root_cause", "delay_count", "stuck_days", "instant_cancel_eligible")
            } | {"cancelled": oid in self.cancellations})
        return {"orders": items, "demo_now": self.workspace.now, "active_order_id": self.selected,
                "access_mode": "SYNTHETIC_SHOWCASE_SCOPE"}

    def diagnose_order(self, order_id):
        info = self.workspace.diagnosis(order_id)
        self.selected, self.mode = order_id, AI_AGENT
        assessment = secrets.token_urlsafe(18)
        self.assessments[order_id] = (assessment, info["order_version"], time.monotonic() + 900)
        return {**info, "assessment_id": assessment, "chat_mode": self.mode,
                "cancellation": self.cancellation_view(order_id)}

    def cancellation_view(self, order_id):
        receipt = self.cancellations.get(order_id)
        if receipt is None:
            return None
        return {**receipt, "tagged_shop_id": self.replacement_tags.get(order_id),
                "reorder_draft": self.reorders.get(order_id)}

    def active_order(self, order_id):
        info = self.workspace.diagnosis(order_id)
        if self.selected != order_id:
            raise OrderError(409, "Hãy chọn lại đơn trước khi thực hiện thao tác.")
        return info

    def validate_write(self, order_id, assessment_id):
        info = self.active_order(order_id)
        stored = self.assessments.get(order_id)
        if not stored or stored[0] != assessment_id or stored[1] != info["order_version"] or time.monotonic() > stored[2]:
            raise OrderError(409, "Dữ liệu hoặc phiên xác nhận đã thay đổi/hết hạn. Hãy chọn lại đơn để kiểm tra.")
        return info

    def initiate_handoff(self, order_id, target_type):
        info = self.active_order(order_id)
        contact = info["handoff"]
        if not contact or target_type != contact["kind"].upper():
            raise OrderError(409, "Đầu mối này chưa được mở cho đơn đang chọn.")
        self.mode = contact["mode"]
        greeting = "Đây là hội thoại mô phỏng. Chưa có Shop hay bưu tá thật tham gia; tôi có thể giải thích dữ liệu đã ghi nhận."
        self.remember(order_id, self.mode, greeting)
        return {"chat_mode": self.mode, "contact": contact,
                "context_ticket": {k: info[k] for k in ("order_id", "product", "status_label", "summary", "eta_history")},
                "quick_chips": info["rules"]["quick_chips"], "greeting": greeting}

    def return_to_ai(self, order_id):
        self.active_order(order_id)
        self.mode = AI_AGENT
        return {"chat_mode": self.mode}

    def chat(self, text):
        if not isinstance(text, str) or not text.strip() or len(text) > 1000:
            raise OrderError(400, "Vui lòng nhập tin nhắn từ 1 đến 1.000 ký tự.")
        text = PERSONAL_TEXT.sub("[đã ẩn]", text.strip())
        ids = {value.upper() for value in ORDER_ID.findall(text)}
        if len(ids) > 1 or (not self.selected and not ids):
            return {"chat_mode": self.mode, "text": "Bạn muốn kiểm tra đơn nào? Chọn một mã trong danh sách demo.",
                    "source": "system", "diagnosis": None}
        oid = next(iter(ids), self.selected)
        if oid not in DEMO_ORDERS:
            raise OrderError(404, "Không tra được đơn trong phạm vi phiên demo này.")
        selection = self.diagnose_order(oid) if oid != self.selected else None
        info = selection or self.active_order(oid)
        tagged_shop = self.replacement_shops(oid).get(self.replacement_tags.get(oid)) if not ids and self.mode == AI_AGENT else None
        reply = chat_reply(self.mode, text, info, self.histories.get(oid, []), tagged_shop=tagged_shop)
        if reply["decision"]["route_reason"] != "TAGGED_PRODUCT_FACTS":
            self.remember(oid, "BUYER", text)
            self.remember(oid, self.mode, reply["text"])
        return {**reply, "chat_mode": self.mode, "diagnosis": selection}

    def remember(self, order_id, role, text):
        history = self.histories.setdefault(order_id, [])
        history.append({"role": role, "text": PERSONAL_TEXT.sub("[đã ẩn]", text)[:500]})
        del history[:-4]

    def draft_incident(self, order_id, order_version):
        round_id = self.demo_rounds.get(order_id)
        return f"{order_version}:{round_id}" if round_id else order_version

    def generate_hub_pickup(self, order_id, hub_id, assessment_id=None):
        info = self.validate_write(order_id, assessment_id)
        if not info["rules"]["hub_inquiry_eligible"] or info["route_points"][-1]["location_id"] != hub_id:
            raise OrderError(409, "Chưa có dữ kiện bưu cục phù hợp để gửi yêu cầu.")
        result = create_draft(self.actor, order_id, self.draft_incident(order_id, info["order_version"]),
                              "PICKUP_INQUIRY", {})
        return {**result, "message": "Đã lưu nháp hỏi bưu cục. Chưa xác nhận cho tự lấy, chưa có mã nhận hàng."}

    def execute_instant_cancel(self, order_id, confirmed, reason_code, alternative_shop_id, assessment_id=None):
        if confirmed is not True or reason_code != "SLA_BREACHED":
            raise OrderError(400, "Cần xác nhận gửi yêu cầu kiểm tra hủy.")
        info = self.validate_write(order_id, assessment_id)
        if not info["rules"]["instant_cancel_eligible"]:
            raise OrderError(409, "Chưa đủ điều kiện gửi loại yêu cầu này theo kịch bản demo.")
        alternatives = info["rules"]["alternative_shops"]
        if alternative_shop_id is not None and alternative_shop_id not in {s["shop_id"] for s in alternatives}:
            raise OrderError(409, "Điểm bán đã chọn không còn phù hợp.")
        existing_shops = {shop["shop_id"] for shop in alternatives}
        alternatives = alternatives + [shop for shop in self.workspace.catalog_suggestions(order_id)
                                       if shop["shop_id"] not in existing_shops]
        try:
            result = create_draft(self.actor, order_id, self.draft_incident(order_id, info["order_version"]), "CANCEL_REVIEW", {
                "alternative_shops": alternatives, "reorder_shop_id": alternative_shop_id})
        except DraftConflict:
            raise OrderError(409, "Đã có nháp kiểm tra hủy với lựa chọn khác. Hãy kiểm tra nháp đang chờ duyệt.") from None
        self.cancellations[order_id] = result
        self.mode = AI_AGENT
        return self.cancellation_view(order_id)

    def reset_demo_order(self, order_id, assessment_id=None):
        self.validate_write(order_id, assessment_id)
        if order_id not in self.cancellations:
            raise OrderError(409, "Đơn này chưa có nháp để bắt đầu lượt demo mới.")
        for state in (self.cancellations, self.reorders, self.replacement_tags, self.histories, self.pickups):
            state.pop(order_id, None)
        # Start a separate simulated incident; prior receipts remain in the audit store.
        self.demo_rounds[order_id] = secrets.token_urlsafe(12)
        return self.diagnose_order(order_id)

    def replacement_shops(self, order_id):
        receipt = self.cancellations.get(order_id)
        return {shop["shop_id"]: shop for shop in receipt["alternative_shops"]} if receipt else {}

    def tag_replacement(self, order_id, shop_id, assessment_id=None):
        self.validate_write(order_id, assessment_id)
        if order_id not in self.cancellations or (shop_id is not None and shop_id not in self.replacement_shops(order_id)):
            raise OrderError(409, "Hãy chọn sản phẩm trong gợi ý của nháp kiểm tra hủy.")
        if shop_id is None:
            self.replacement_tags.pop(order_id, None)
        else:
            self.replacement_tags[order_id] = shop_id
        self.mode = AI_AGENT
        return {"tagged_shop_id": shop_id, "external_effect": False}

    def draft_reorder(self, order_id, shop_id, assessment_id=None):
        info = self.validate_write(order_id, assessment_id)
        shops = self.replacement_shops(order_id)
        if shop_id not in shops:
            raise OrderError(409, "Hãy chọn điểm bán minh họa hợp lệ sau khi lưu yêu cầu kiểm tra.")
        try:
            result = create_draft(self.actor, order_id, self.draft_incident(order_id, info["order_version"]), "REORDER_INQUIRY",
                                  {"shop_id": shop_id, "shop_name": shops[shop_id]["name"]})
        except DraftConflict:
            raise OrderError(409, "Đã có nháp hỏi điểm bán khác cho đơn này. Hãy kiểm tra nháp đang chờ duyệt.") from None
        self.reorders[order_id] = result
        return result
