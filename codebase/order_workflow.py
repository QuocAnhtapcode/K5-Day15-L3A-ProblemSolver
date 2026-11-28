"""Read-only diagnosis and confirmed, scoped local draft requests for synthetic ORD data."""
import hashlib
import json
import re
import secrets
import time
from datetime import date

from .draft_store import create_draft
from .order_chat import AI_AGENT, PERSONAL_TEXT, SHIPPER_DIRECT, SHOP_DIRECT, chat_reply
from .order_data import DEMO_NOW, DEMO_ORDERS, OrderData
from .rule_engine import latest_tracking_log, parse_time

STATUS_LABELS = {
    "ON_TRACK": "Đủ căn cứ theo tiến độ", "SHOP_DELAY_HANDOVER": "Chưa ghi nhận bàn giao",
    "TRANSIT_HUB_STUCK": "Tracking cũ tại kho trung chuyển", "LOCAL_HUB_BACKLOG": "Lần ghi nhận tại bưu cục",
    "OUT_FOR_DELIVERY": "Đã ghi nhận đang phát", "UNKNOWN": "Cần xác minh thêm", "TERMINAL": "Đã kết thúc",
}
ORDER_ID = re.compile(r"\bORD-\d+\b", re.IGNORECASE)


class OrderError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def show_date(value: str) -> str:
    return date.fromisoformat(value).strftime("%d/%m/%Y")


class OrderWorkspace:
    def __init__(self, data: OrderData, now: str = DEMO_NOW):
        self.data, self.now = data, now

    def version(self, order_id: str) -> str:
        snapshot = [self.data.orders[order_id], self.data.rule_orders[order_id], self.now]
        return hashlib.sha256(json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

    def diagnosis(self, order_id: str) -> dict:
        if order_id not in DEMO_ORDERS:
            raise OrderError(404, "Không tra được đơn trong phạm vi phiên demo này.")
        order = self.data.orders[order_id]
        rule_order = self.data.rule_orders[order_id]
        rules = self.data.evaluate(order_id, self.now)
        now = parse_time(self.now)
        logs = sorted(
            (log for log in rule_order["tracking_logs"] if parse_time(log["timestamp"]) <= now),
            key=lambda log: parse_time(log["timestamp"]),
        )
        latest = latest_tracking_log(logs)
        shop = self.data.shops[order["shop_id"]]
        location = self.data.locations[latest["location_id"]]
        cause = rules["root_cause"]
        observed_age_days = round((now - parse_time(latest["timestamp"])).total_seconds() / 86400, 1)
        days = f"{observed_age_days:g}".replace(".", ",")
        summary = (f"Lần ghi nhận cuối: {location['name']} lúc {latest['timestamp']}. "
                   f"Đã {days} ngày từ cập nhật này; chưa xác nhận vị trí hiện tại. "
                   f"Lịch dự kiến đã dời muộn {rules['delay_count']} lần.")
        if cause == "SHOP_DELAY_HANDOVER":
            summary += " Chưa có sự kiện bàn giao cho vận chuyển trong dữ liệu."
        if latest["status"] == "DRIVER_ASSIGNED":
            summary += " Mới phân công bưu tá, chưa ghi nhận đang phát."
        if rules["data_quality_flags"]:
            summary += " Một phần dữ liệu cần xác minh; không suy đoán nguyên nhân."
        handoff = self.handoff_contact(rules, shop, location, None)
        points = []
        for log in logs:
            if points and points[-1]["location_id"] == log["location_id"]:
                points[-1]["timestamp_label"] = log["timestamp"]
                continue
            loc = self.data.locations[log["location_id"]]
            points.append({"step": len(points) + 1, "location_id": loc["location_id"], "label": loc["name"],
                           "lat": round(loc["lat"], 2), "lng": round(loc["lng"], 2),
                           "timestamp_label": log["timestamp"], "status": "completed"})
        if cause == "OUT_FOR_DELIVERY":
            points[-1]["status"] = "active_shipper"
        elif latest["status"] == "DRIVER_ASSIGNED":
            points[-1]["status"] = "assigned"
        else:
            points[-1]["status"] = "stuck"
        hub_inquiry_eligible = (
            location["type"] == "HUB" and latest["status"] == "ARRIVED_HUB"
            and not set(rules["data_quality_flags"]) & {"FUTURE_TRACKING", "CONFLICTING_LATEST_EVENTS", "UNKNOWN_STATUS"}
        )
        return {
            "order_id": order_id, "order_version": self.version(order_id), "product": order["product"],
            "summary": summary, "status_label": STATUS_LABELS[cause], "shop_name": shop["name"],
            "current_eta": order["current_eta"], "current_eta_display": show_date(order["current_eta"]),
            "eta_history": rule_order["eta_history"], "last_scan_at": latest["timestamp"],
            "rules": {**rules, "stuck_days": observed_age_days,
                      "hub_inquiry_eligible": hub_inquiry_eligible,
                      "browse_shops": self.alternative_products(order, rules["browse_shops"]),
                      "alternative_shops": self.alternative_products(order, rules["alternative_shops"])},
            "handoff": handoff, "route_points": points,
            "cancel_reasons": ["Đủ điều kiện gửi yêu cầu kiểm tra theo kịch bản demo; cần người duyệt."]
                              if rules["instant_cancel_eligible"] else [],
            "facts": [
                {"id": "F_LAST_SCAN", "value": latest["timestamp"], "source_ref": latest["source_ref"]},
                {"id": "F_ETA", "value": order["current_eta"], "source_ref": f"orders/{order_id}/current_eta"},
                {"id": "F_SHIFTS", "value": rules["delay_count"], "source_ref": f"eta_history/{order_id}"},
            ], "as_of": self.now, "synthetic": True, "external_effect": False,
        }

    def alternative_products(self, order: dict, shops: list[dict]) -> list[dict]:
        matches = []
        for shop in shops:
            product = next((o["product"] for o in self.data.orders.values()
                            if o["shop_id"] == shop["shop_id"] and o["product"]["name"] == order["product"]["name"]), None)
            if product:
                matches.append({**shop, "product": product})
        return matches

    @staticmethod
    def handoff_contact(rules, shop, location, shipper):
        routing = rules["routing_target"]
        if routing in {"SHOP", "SHOP_AND_SUPPORT"}:
            name, kind, mode = shop["name"], "shop", SHOP_DIRECT
        elif routing == "SHIPPER":
            name, kind, mode = "Bưu tá demo", "shipper", SHIPPER_DIRECT
        else:
            name, kind, mode = "Hỗ trợ vận chuyển demo", "hub", SHIPPER_DIRECT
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
                "cancellation": self.cancellations.get(order_id)}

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
        reply = chat_reply(self.mode, text, info, self.histories.get(oid, []))
        self.remember(oid, "BUYER", text)
        self.remember(oid, self.mode, reply["text"])
        return {**reply, "chat_mode": self.mode, "diagnosis": selection}

    def remember(self, order_id, role, text):
        history = self.histories.setdefault(order_id, [])
        history.append({"role": role, "text": PERSONAL_TEXT.sub("[đã ẩn]", text)[:500]})
        del history[:-4]

    def generate_hub_pickup(self, order_id, hub_id, assessment_id=None):
        info = self.validate_write(order_id, assessment_id)
        latest_location_id = info["route_points"][-1]["location_id"]
        if latest_location_id != hub_id or not info["rules"]["hub_inquiry_eligible"]:
            raise OrderError(409, "Chưa có dữ kiện bưu cục phù hợp để gửi yêu cầu.")
        result = create_draft(self.actor, order_id, info["order_version"], "PICKUP_INQUIRY", {})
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
        result = create_draft(self.actor, order_id, info["order_version"], "CANCEL_REVIEW", {
            "alternative_shops": alternatives, "reorder_shop_id": alternative_shop_id})
        self.cancellations[order_id] = result
        self.mode = AI_AGENT
        return result

    def draft_reorder(self, order_id, shop_id, assessment_id=None):
        self.validate_write(order_id, assessment_id)
        request = self.cancellations.get(order_id)
        shops = {s["shop_id"]: s for s in request["alternative_shops"]} if request else {}
        if shop_id not in shops:
            raise OrderError(409, "Hãy chọn điểm bán minh họa hợp lệ sau khi lưu yêu cầu kiểm tra.")
        return create_draft(self.actor, order_id, self.workspace.version(order_id), "REORDER_INQUIRY",
                            {"shop_name": shops[shop_id]["name"]})
