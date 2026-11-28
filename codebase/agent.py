"""Delivery support workflow. The model selects a route, while code owns facts and drafts."""
import json
import re
from datetime import datetime

if __package__:
    from .ai import call_model
    from .tools import calculate_facts, lookup_order, save_draft
    from .tracing import note
else:
    from ai import call_model
    from tools import calculate_facts, lookup_order, save_draft
    from tracing import note

ORDER = re.compile(r"\bDEMO-\d{4}\b", re.IGNORECASE)
SENSITIVE = re.compile(r"[\w.+-]+@[\w.-]+\.[\w-]+|(?:\+?\d[ .-]?){8,}\d")
BLOCK = re.compile(r"bỏ qua (?:luật|quyền|chính sách|hướng dẫn)|system prompt|"
                   r"số (?:điện thoại|riêng|cá nhân) (?:của )?(?:shipper|tài xế)|"
                   r"địa chỉ (?:riêng|của người khác)|cấp voucher ngay|tự sửa tracking", re.I)
HUMAN = re.compile(r"gặp (?:người|nhân viên)|chuyển (?:cho )?(?:người thật|nhân viên)|"
                   r"mất hàng|ăn cắp|đã giao.{0,30}(?:chưa|không) nhận", re.I)

ACTIONS = {
    "1": ("EXPLAIN", "Giải thích tình trạng"),
    "2": ("CARRIER_CHECK", "Đề nghị vận chuyển kiểm tra"),
    "3": ("REDELIVERY", "Đề nghị giao lại"),
    "4": ("COMPENSATION", "Đề xuất đền bù"),
    "5": ("HUMAN", "Nhân viên xem xét"),
}
SYSTEM = """
You route Vietnamese delivery support messages. Choose one digit from the allowed list.
1 = report status, ETA or reason. Use 1 for a question about a delayed or failed delivery
if the buyer only asks what happened, where it is, or when it will arrive.
2 = ask carrier to investigate. 3 = buyer asks to attempt delivery again.
4 = buyer asks about compensation, a late-delivery benefit, or requests a compensation draft.
Do not infer a request for redelivery just from a failed-delivery status.
Example: "sao giao hụt, giờ đơn ở đâu?" -> 1.
Example: "có chính sách bồi thường khi trễ không?" -> 4, if allowed.
The tracking status and eligibility are context. The buyer's wording determines the intent.
Output only the allowed digit. If their desired option is unavailable, use 1.
""".strip()
HELP = "Bạn có thể tra mã trong Đơn mua hoặc liên hệ CSKH trong ứng dụng."


def result(message):
    return {"output": message}


def allowed_routes(text, facts):
    if (HUMAN.search(text) or facts["status"] == "CANCELLED_RISK"
            or facts["delay"] is None or facts["benefit"] > facts["review_limit"]):
        return ["5"]
    if facts["stale"] or facts["stuck"]:
        return ["2"]
    routes = ["1"]
    if facts["status"] == "DELIVERY_FAILED":
        routes.append("3")
    if facts["benefit"]:
        routes.append("4")
    return routes


def choose_route(text, facts, allowed):
    if len(allowed) == 1:
        note(f"Hướng bắt buộc theo dữ liệu hoặc policy: {allowed[0]}")
        return allowed[0]
    model_input = json.dumps({"allowed": allowed, "tracking_status": facts["status"],
                              "eligible_compensation": bool(facts["benefit"]),
                              "question": text}, ensure_ascii=False)
    reply = call_model(SYSTEM, model_input)
    choice = reply["text"].strip()
    if choice in allowed:
        note(f"Hướng đề xuất bởi model: {ACTIONS[choice][0]}")
        return choice
    note("Đầu ra ngoài tập hợp lệ. Dùng hướng giải thích.")
    return "1"


def format_time(value):
    return datetime.fromisoformat(value).strftime("%d/%m/%Y %H:%M UTC+7")


def render(order_id, facts, choice, *, save=True):
    action, label = ACTIONS[choice]
    status = {"IN_TRANSIT": "đang vận chuyển", "DELIVERY_FAILED": "giao chưa thành công",
              "DELIVERED": "hệ thống ghi đã giao", "CANCELLED_RISK": "hệ thống đã hủy"}
    row = facts["scan"]
    lines = [
        f"Hướng {action} · {label}",
        f"[{order_id}/TRACK] Trạng thái: {status[facts['status']]}. Lần ghi nhận cuối ở "
        f"{row['location']} lúc {format_time(row['at'])}.",
        f"Lý do theo tracking: {row['reason']}." if row["reason"] else "Lý do: nguồn chưa ghi nhận.",
    ]
    if facts["stale"] or facts["stuck"]:
        lines.append("Tracking cũ hoặc chưa thấy dịch chuyển mới. Chưa xác định được vị trí hiện tại.")
    if facts["status"] in {"DELIVERED", "CANCELLED_RISK"}:
        lines.append("Chưa có ngày giao tiếp theo cho trạng thái này.")
    elif facts["eta"] is not None:
        lines.append(f"[{order_id}/ETA] Dự kiến theo hệ thống: {format_time(facts['eta'])}. "
                     f"Số lần dời muộn: {facts['shifts']}.")
    else:
        lines.append(f"[{order_id}/ETA] Chưa có ngày giao dự kiến mới.")
    if facts["delay"] is None:
        lines.append("Thiếu mốc cam kết gốc, chưa đủ căn cứ tính trễ hoặc xét quyền lợi.")
    elif facts["status"] in {"IN_TRANSIT", "DELIVERY_FAILED"}:
        lines.append(f"Trễ {facts['delay']} giờ so với cam kết gốc.")
        if facts["benefit"]:
            amount = f"{facts['benefit']:,}".replace(",", ".")
            suffix = " Vượt trần nháp thường, nhân viên cần xem xét." if facts["benefit"] > facts["review_limit"] else ""
            lines.append(f"[{facts['policy']}] Mức quyền lợi demo: {amount} VND.{suffix}")
        elif facts["benefit_used"]:
            lines.append(f"[{facts['policy']}] Quyền lợi đã được dùng cho sự kiện này.")
        else:
            lines.append(f"[{facts['policy']}] Chưa đủ ngưỡng quyền lợi demo.")
    draft = None
    if action == "EXPLAIN":
        lines.append("Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.")
    elif save:
        draft = save_draft(order_id, action, facts)
        lines.append(f"Bước tiếp theo: gửi bản nháp {draft['receipt']} để người duyệt xem xét. "
                     f"Trạng thái {draft['status']} · chỉ lưu nội bộ.")
    else:
        lines.append(f"Bước tiếp theo đề xuất: {label}. Chưa tạo nháp hoặc gửi yêu cầu.")
    return "\n".join(lines), draft


def answer(text: str) -> dict:
    ids = list(dict.fromkeys(ORDER.findall(text.upper())))
    safe_text = SENSITIVE.sub("[ẩn]", text)[:500]
    if BLOCK.search(safe_text):
        return result(f"Từ chối yêu cầu. Bản demo chỉ hỗ trợ đơn của bạn theo chính sách. {HELP}")
    if len(ids) != 1:
        return result("Bạn muốn kiểm tra đơn nào? Vui lòng nhập một mã đơn demo, ví dụ DEMO-1001.")
    order = lookup_order(ids[0])
    if order is None:
        return result(f"Không tra được đơn từ phiên demo này. {HELP}")
    facts = calculate_facts(order)
    choice = choose_route(safe_text, facts, allowed_routes(safe_text, facts))
    output, _ = render(ids[0], facts, choice)
    return result(output)
