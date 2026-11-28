"""Quyết định nghiệp vụ theo spec/RULE_ENGINE_SPEC.md."""

import math
from datetime import date, datetime, timedelta, timezone

from .tracing import tool


TIME_FORMAT = "%Y-%m-%d %H:%M"
ZONE = timezone(timedelta(hours=7))
POLICY_VERSION = "ord-readonly-v2"
KNOWN_STATUSES = {"CREATED", "PACKING", "PRE_HANDOVER", "PICKED_UP", "ARRIVED_HUB", "IN_TRANSIT",
                  "SORTED", "DRIVER_ASSIGNED", "OUT_FOR_DELIVERY", "CARRIER_EXCEPTION", "DELIVERED", "CANCELLED"}


def parse_time(value: str) -> datetime:
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        # Compatibility with the reference Rule SPEC's explicit local-time contract.
        if "T" in value:
            raise ValueError("Timestamp ISO must include timezone")
        stamp = stamp.replace(tzinfo=ZONE)
    return stamp.astimezone(ZONE)


def parse_eta(value):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value) if len(value) == 10 else parse_time(value)
    except ValueError:
        return None


def ordered_eta_revisions(rows: list[dict]) -> list[tuple[datetime, dict]]:
    revisions = {}
    for row in rows:
        updated_at = parse_time(row["updated_at"])
        key = (row["old_eta"], row["new_eta"], updated_at)
        revisions.setdefault(key, (updated_at, row))
    return sorted(revisions.values(), key=lambda revision: revision[0])


def eta_shifts(order: dict, now: datetime) -> tuple[int, list[str]]:
    flags, shifts = [], 0
    if "eta_revisions" in order:
        previous = order.get("initial_eta")
        for updated_at, row in ordered_eta_revisions(order["eta_revisions"]):
            if updated_at > now or row["old_eta"] != previous:
                flags.append("ETA_REVISION_CONFLICT")
                continue
            old, new = date.fromisoformat(row["old_eta"]), date.fromisoformat(row["new_eta"])
            shifts += new > old
            previous = row["new_eta"]
        if previous != order.get("current_eta"):
            flags.append("ETA_CURRENT_CONFLICT")
    else:
        history = [date.fromisoformat(value) for value in order["eta_history"]]
        shifts = sum(new > old for old, new in zip(history, history[1:]))
    return shifts, flags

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


def tracking_facts(logs, now):
    by_time, flags = {}, set()
    for log in logs:
        try:
            raw_time = log["timestamp"]
            if len(raw_time) <= 10:
                raise ValueError("Tracking requires a time of day")
            timestamp = parse_time(raw_time)
            if timestamp > now:
                flags.add("FUTURE_TRACKING")
            elif log["status"] not in KNOWN_STATUSES:
                flags.add("UNKNOWN_STATUS")
                by_time.setdefault(timestamp, []).append(log)
            else:
                by_time.setdefault(timestamp, []).append(log)
        except (KeyError, TypeError, ValueError):
            flags.add("TRACKING_INVALID")
    usable = []
    newest = max(by_time, default=None)
    for timestamp, events in sorted(by_time.items()):
        facts = {(e["status"], e.get("location_id") or e.get("location_type")) for e in events}
        if len(facts) > 1:
            flags.add("CONFLICTING_LATEST_EVENTS" if timestamp == newest else "CONFLICTING_TRACKING_EVENTS")
        elif events[0]["status"] in KNOWN_STATUSES:
            usable.append((timestamp, events[0]))
    if not usable:
        flags.add("TRACKING_MISSING")
    latest_is_unambiguous = bool(usable and usable[-1][0] == newest)
    return usable, latest_is_unambiguous, flags


def evaluate_order_rules(order: dict, all_shops: list[dict], buyer_coords: tuple[float, float], now_str: str) -> dict:
    """Pure evaluation; precise coordinates never enter the BTC tool decorator."""
    now = parse_time(now_str)
    scans, latest_is_unambiguous, flags = tracking_facts(order["tracking_logs"], now)
    last_time, last_log = scans[-1] if scans else (None, {})
    current_eta = parse_eta(order.get("current_eta"))
    try:
        delay_count, eta_flags = eta_shifts(order, now)
        flags.update(eta_flags)
        if eta_flags:
            delay_count = None
    except (ValueError, KeyError, TypeError):
        delay_count = None
        flags.add("ETA_INVALID")
    if current_eta is None:
        flags.add("ETA_MISSING" if not order.get("current_eta") else "ETA_INVALID")
        delay_count = None
    age_seconds = (now - last_time).total_seconds() if last_time else None
    stuck_days = age_seconds / 86400 if age_seconds is not None else None
    status = last_log["status"] if latest_is_unambiguous else "UNKNOWN"
    location_type = last_log.get("location_type", "UNKNOWN")
    picked_up = any(log["status"] in {"PICKED_UP", "ARRIVED_HUB", "IN_TRANSIT", "OUT_FOR_DELIVERY"} for _, log in scans)
    matched = []
    if status in {"DELIVERED", "CANCELLED"}:
        root_cause = "TERMINAL"
        matched.append("TERMINAL_FIRST")
    elif status == "OUT_FOR_DELIVERY":
        root_cause = "OUT_FOR_DELIVERY"
        matched.append("R1.5")
    elif status == "CARRIER_EXCEPTION":
        root_cause = "CARRIER_EXCEPTION"
        matched.append("STATE_RECORDED_EXCEPTION")
    elif flags:
        root_cause = "UNKNOWN"
        matched.append("DATA_FAIL_CLOSED")
    elif status in {"CREATED", "PACKING", "PRE_HANDOVER"} and not picked_up and (stuck_days >= 1 or delay_count >= 1):
        root_cause = "SHOP_DELAY_HANDOVER"
        matched.append("R1.2")
    elif location_type == "SORTING_HUB" and stuck_days >= 2:
        root_cause = "TRANSIT_HUB_STUCK"
        matched.append("R1.3")
    elif location_type == "DELIVERY_HUB" and status == "ARRIVED_HUB" and stuck_days >= 1:
        root_cause = "LOCAL_HUB_BACKLOG"
        matched.append("R1.4")
    else:
        # A missing deadline or hub role is not evidence of being on time.
        if (isinstance(current_eta, datetime) and current_eta >= now and stuck_days < 1 and not delay_count
                and location_type != "UNKNOWN" and status not in {"DRIVER_ASSIGNED", "CARRIER_EXCEPTION"}):
            root_cause = "ON_TRACK"
            matched.append("R1.1_CONFIRMED")
        else:
            root_cause = "UNKNOWN"
            matched.append("NO_CONFIRMED_RULE")
    if location_type == "UNKNOWN":
        flags.add("HUB_ROLE_UNKNOWN")

    routing_target, show_phone, quick_chips = ROUTING_MAP.get(root_cause, ("NONE", False, ()))
    if root_cause == "OUT_FOR_DELIVERY" and not order.get("shipper_id"):
        routing_target, quick_chips = "NONE", ()
    show_phone = False  # No verified public contact/permission in the ORD source.
    original_eta = parse_eta(order.get("initial_eta"))
    if status in {"DELIVERED", "CANCELLED"}:
        sla_state = "NOT_APPLICABLE"
    elif isinstance(original_eta, datetime):
        sla_state = "OVERDUE" if original_eta < now else "DEADLINE_PENDING"
    elif original_eta is not None:
        sla_state = "DATE_PASSED" if original_eta < now.date() else "DATE_PENDING"
    else:
        sla_state = "UNKNOWN"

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

    browse_shops = []
    for shop in all_shops:
        if (shop["shop_id"] == order["shop_id"] or shop["category"] != order["category"]
                or shop.get("fast_delivery_2h") is not True):
            continue
        distance = haversine_km(*buyer_coords, shop["lat"], shop["lng"])
        if distance <= 5.0:
            browse_shops.append((distance, shop))
    browse_shops.sort(key=lambda entry: (entry[0], entry[1]["shop_id"]))
    browse_shops = [{**shop, "distance_km": round(distance, 2)} for distance, shop in browse_shops[:2]]
    alternatives = browse_shops if instant_cancel_eligible and root_cause == "SHOP_DELAY_HANDOVER" else []

    # TODO(OQ-07): Chỉ xuất các cờ có trong hợp đồng Rule Engine.
    return {
        "order_id": order["order_id"],
        "root_cause": root_cause,
        "delay_count": delay_count,
        "stuck_days": round(stuck_days, 1) if stuck_days is not None else None,
        "routing_target": routing_target,
        "show_phone": show_phone,
        "quick_chips": list(quick_chips),
        "hub_pickup_eligible": hub_pickup_eligible,
        "hub_distance_km": round(hub_distance, 2) if hub_distance is not None else None,
        "instant_cancel_eligible": instant_cancel_eligible,
        "alternative_shops": alternatives, "browse_shops": browse_shops,
        "data_quality_flags": sorted(flags), "matched_rule_ids": matched,
        "observed_state": status, "sla_state": sla_state,
        "verified_exception": "CARRIER_EXCEPTION_RECORDED" if status == "CARRIER_EXCEPTION" else None,
        "signals": [signal for signal, active in (
            ("STALE_SCAN", age_seconds is not None and age_seconds >= 86400),
            ("ETA_POSTPONED", bool(delay_count))) if active],
        "policy_version": POLICY_VERSION, "external_effect": False,
        "tracking_age_hours": round(age_seconds / 3600, 2) if age_seconds is not None else None,
        "cancel_mode": "LOCAL_DRAFT_ONLY", "pickup_mode": "LOCAL_DRAFT_ONLY",
    }


@tool
def record_rule_assessment(summary: dict) -> dict:
    """Audit luật: decision đã giảm dữ liệu -> version, rule IDs và quality flags. Chỉ đọc; không tọa độ/PII."""
    return {key: summary[key] for key in ("root_cause", "policy_version", "matched_rule_ids", "data_quality_flags")}
