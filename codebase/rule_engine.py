"""Quyết định nghiệp vụ theo spec/RULE_ENGINE_SPEC.md."""

import math
from datetime import datetime

from .tracing import tool


TIME_FORMAT = "%Y-%m-%d %H:%M"

# TODO(OQ-04): Dùng nhãn của Rule Engine thay cho nhãn cũ trong FSD.
# TODO(OQ-08): Giữ nội dung quick chips và đầu mối theo bảng định tuyến.
ROUTING_MAP = {
    "ON_TRACK": ("NONE", False, ()),
    "SHOP_DELAY_HANDOVER": ("SHOP", True, (
        "Yêu cầu xuất kho trong 24h",
        "Hỏi lý do chưa giao ĐVVC",
        "Xác nhận tình trạng tồn kho",
    )),
    "TRANSIT_HUB_STUCK": ("SHOP_AND_SUPPORT", True, (
        "Nhờ Shop giục ĐVVC tra soát",
        "Báo cáo đơn kẹt kho lâu ngày",
    )),
    "LOCAL_HUB_BACKLOG": ("HUB_OR_SHIPPER", True, (
        "Giữ hàng tại bưu cục để tôi ra lấy",
        "Ưu tiên phát giúp tôi hôm nay",
    )),
    "OUT_FOR_DELIVERY": ("SHIPPER", True, (
        "Hẹn khung giờ nhận (sau 17h)",
        "Gửi lễ tân / bảo vệ",
        "Gửi ghim vị trí chính xác",
    )),
}


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = phi2 - phi1
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(min(1.0, a)))


def latest_tracking_log(logs: list[dict]) -> dict:
    if not logs:
        raise ValueError("tracking_logs is empty")
    return max(reversed(logs), key=lambda log: datetime.strptime(log["timestamp"], TIME_FORMAT))


@tool
def evaluate_order_rules(order: dict, all_shops: list[dict], buyer_coords: tuple[float, float], now_str: str) -> dict:
    """Đánh giá luật: đơn, shop, tọa độ người mua, giờ -> quyết định định tuyến và hành động. Chỉ đọc."""
    logs = order["tracking_logs"]
    last_log = latest_tracking_log(logs)
    now = datetime.strptime(now_str, TIME_FORMAT)
    last_time = datetime.strptime(last_log["timestamp"], TIME_FORMAT)
    delay_count = max(0, len(order["eta_history"]) - 1)
    stuck_days = (now - last_time).total_seconds() / 86400

    status = last_log["status"]
    location_type = last_log["location_type"]
    picked_up = any(log["status"] == "PICKED_UP" for log in logs)
    if status in {"CREATED", "PACKING"} and not picked_up and (stuck_days >= 1 or delay_count >= 1):
        root_cause = "SHOP_DELAY_HANDOVER"
    elif location_type == "SORTING_HUB" and stuck_days >= 2:
        root_cause = "TRANSIT_HUB_STUCK"
    elif location_type == "DELIVERY_HUB" and status == "ARRIVED_HUB" and stuck_days >= 1:
        root_cause = "LOCAL_HUB_BACKLOG"
    elif status == "OUT_FOR_DELIVERY" and order.get("shipper_id"):
        root_cause = "OUT_FOR_DELIVERY"
    else:
        root_cause = "ON_TRACK"  # TODO(OQ-01): Giữ fallback khi chưa có luật cho các ca còn lại.

    routing_target, show_phone, quick_chips = ROUTING_MAP[root_cause]

    hub_pickup_eligible = False
    hub_distance = None
    # TODO(OQ-06): Yêu cầu hỗ trợ nhận tại kho và kiểm tra giờ mở cửa theo bộ luật.
    if root_cause == "LOCAL_HUB_BACKLOG" and last_log.get("pickup_supported") is True:
        hub_distance = haversine_km(*buyer_coords, last_log["lat"], last_log["lng"])
        is_open = 7 <= now.hour < 20  # TODO(OQ-02): Dùng khung giờ chung 07:00–20:00.
        hub_pickup_eligible = hub_distance < 3.0 and is_open

    # TODO(OQ-05): Hủy chỉ theo hai nhánh đã đặc tả.
    instant_cancel_eligible = (
        (root_cause == "SHOP_DELAY_HANDOVER" and (delay_count >= 3 or stuck_days >= 3))
        or (root_cause == "TRANSIT_HUB_STUCK" and stuck_days >= 5)
    )
    if status == "OUT_FOR_DELIVERY" or root_cause == "LOCAL_HUB_BACKLOG":  # TODO(OQ-03): Luôn khóa.
        instant_cancel_eligible = False

    alternatives = []
    if instant_cancel_eligible and root_cause == "SHOP_DELAY_HANDOVER":
        for shop in all_shops:
            if (shop["shop_id"] == order["shop_id"] or shop["category"] != order["category"]
                    or shop.get("fast_delivery_2h") is not True):
                continue
            distance = haversine_km(*buyer_coords, shop["lat"], shop["lng"])
            if distance <= 5.0:
                alternatives.append((distance, shop))
        alternatives.sort(key=lambda entry: entry[0])

    # TODO(OQ-07): Chỉ xuất các cờ có trong hợp đồng Rule Engine.
    return {
        "order_id": order["order_id"],
        "root_cause": root_cause,
        "delay_count": delay_count,
        "stuck_days": round(stuck_days, 1),
        "routing_target": routing_target,
        "show_phone": show_phone,
        "quick_chips": list(quick_chips),
        "hub_pickup_eligible": hub_pickup_eligible,
        "hub_distance_km": round(hub_distance, 2) if hub_distance is not None else None,
        "instant_cancel_eligible": instant_cancel_eligible,
        "alternative_shops": [{**shop, "distance_km": round(distance, 2)} for distance, shop in alternatives[:2]],
    }
