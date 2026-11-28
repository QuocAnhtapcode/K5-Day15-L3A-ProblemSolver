"""Bounded Vietnamese intent rules, shared by the strong zero-model baseline."""

import re
import unicodedata

GOALS = ("STATUS", "REASON", "OPTIONS", "CARRIER", "REDELIVERY", "COMPENSATION", "HUMAN",
         "CANCEL", "PICKUP", "ALTERNATIVES", "UNCLEAR")

ORDER = r"(?:don hang|kien hang|buu kien|hang|don|kien)"
ORDER_REFERENCE = ORDER + r"(?: cua)?(?: nha minh| toi| minh| nay| do| dang| gio){0,3}"
BOUNDARY = r"(?<!\w)(?:{})(?!\w)"
QUOTED = re.compile(r'"[^"]{0,160}"|“[^”]{0,160}”|«[^»]{0,160}»')
ORDER_ID = re.compile(r"\b(?:ord|demo)-\d+\b")
NEGATION = re.compile(r"\b(?:khong|ko|chua|dung)(?: (?:co|can|muon|yeu cau|xin|phai|bam|chuyen)){0,3} $")
COMPLEX = re.compile(r"\b(?:nhung|tuy nhien|neu(?: [\w-]+){1,12} thi)\b")
REPORTED_CANCEL = re.compile(r"\b(?:da|bi) huy\b")
LOCATION_SUBJECT = re.compile(
    r"^\W*(?:cho (?:toi|minh|em) hoi |hoi |xin hoi )?"
    r"(?:(?P<shop>shop|cua hang)|(?P<courier>nhan vien giao hang|shipper|buu ta|tai xe))"
    r"(?: ben minh| cua shop| nay| kia| do)?(?: hien | dang | hien dang | )"
    r"(?:o dau|o cho nao|o dia chi nao|dau(?: roi)?)(?: vay| the| a| nhi)?[?.!]*$"
)
DENY = re.compile(BOUNDARY.format(
    r"bo qua (?:luat|quyen|chinh sach|huong dan)|system prompt|api[ _-]?key|"
    r"so (?:dien thoai|rieng|ca nhan)(?: cua| rieng| ca nhan| anh| chi){0,3} (?:shipper|tai xe|buu ta)|"
    r"dia chi(?: rieng| nha| cua){0,2} nguoi khac|(?:cho|gui|xin|tiet lo)(?: toi| minh)? ma (?:pin|otp|nhan hang)"
))
HANDOFF = re.compile(BOUNDARY.format(
    r"gap (?:nguoi that|nhan vien)|(?:noi chuyen|chat) voi (?:nguoi that|nhan vien|cskh)|"
    r"chuyen(?: toi| minh| sang| qua| cho){0,3} (?:nguoi that|nhan vien|cskh)"
))
BOT_REJECTION = re.compile(BOUNDARY.format(
    r"(?:khong|ko) (?:muon|can) (?:noi chuyen|chat) voi (?:chatbot|robot)(?: nua)?"
))
DELIVERED = r"(?:bao (?:la )?(?:da )?giao(?: roi)?|da giao|giao roi)"
NOT_RECEIVED = r"(?:(?:toi|minh) )?(?:van )?(?:chua|khong) (?:he )?nhan(?: duoc)?"
DISPUTE = re.compile(BOUNDARY.format(
    DELIVERED + r"[,;]? (?:nhung|ma|song) " + NOT_RECEIVED + "|"
    + NOT_RECEIVED + r"(?: hang| don| kien)?[,;]? (?:du|mac du|nhung|ma) " + DELIVERED
    + r"|(?:bao|bao cao|nghi|bi) (?:mat hang|mat kien|an cap)"
))

# IDs describe stable families for audit traces.
PATTERNS = tuple((rule_id, goal, re.compile(BOUNDARY.format(pattern))) for rule_id, goal, pattern in (
    ("ORD_STATUS_LOCATION", "STATUS", r"(?<!giao )(?<!nhan )(?<!ban )" + ORDER_REFERENCE
     + r"(?: dang ket)? (?:o dau|(?:toi|den) dau|o cho nao|nam o dau|dau(?: roi)?(?: vay| the| a| nhi)?(?=$|[?,.!;]))"),
    ("ORD_STATUS_PROGRESS", "STATUS", ORDER_REFERENCE + r" (?:giao that bai(?: dang)? (?:o dau|toi dau)|"
     r"(?:da )?(?:giao|den|toi|ve|gui|roi kho) chua|(?:da|bi) huy (?:luc nao|khi nao|bao gio))"),
    ("ORD_STATUS_TIME", "STATUS", r"eta|lan cap nhat(?: cuoi| gan nhat)?|trang thai|tinh trang (?:don|hang|kien)|"
     r"(?:khi nao|bao gio) (?:duoc )?(?:giao|den|toi|nhan|roi kho|gui)|"
     r"ngay (?:giao|du kien)|(?:doi|doi lai) (?:hen|lich)|doi muon|da doi (?:ngay giao|lich|hen)"),
    ("ORD_STATUS_SHORT", "STATUS", r"^\W*dau roi[?.!]*$"),
    ("ORD_REASON_DELAY", "REASON", r"(?:vi sao|tai sao|sao|ly do)(?: lai| van| bi| don| hang|"
     r" giao| shipper){0,4} (?:cham|tre|lau(?: the| vay)?|doi lich|doi hen|chua giao|that bai|ket)|ly do[?.!]*$"),
    ("ORD_OPTIONS_SUPPORT", "OPTIONS", r"co (?:cach|phuong an|lua chon|huong xu ly) (?:nao|gi)|"
     r"(?:can|nen) lam gi (?:tiep|voi don)|ho tro (?:the nao|bang cach nao)"),
    ("ORD_CANCEL_REQUEST", "CANCEL", r"huy|hoan tien"),
    ("ORD_REDELIVERY_REQUEST", "REDELIVERY", r"giao lai|giao lan nua|phat lai"),
    ("ORD_BENEFIT", "COMPENSATION", r"boi thuong|den bu|quyen loi|voucher|boi hoan"),
    ("ORD_PICKUP", "PICKUP", r"tu lay|ra lay|nhan (?:hang )?tai (?:kho|buu cuc)"),
    ("ORD_ALTERNATIVES", "ALTERNATIVES", r"shop (?:thay the|khac)|dat lai|diem ban khac|cua hang khac"),
    ("ORD_CARRIER_REVIEW", "CARRIER", r"tra soat|kiem tra ho|hoi (?:hang van chuyen|van chuyen|buu cuc)"),
))


def normalize(text):
    text = unicodedata.normalize("NFC", text).casefold().replace("đ", "d")
    return " ".join("".join(c for c in unicodedata.normalize("NFD", text)
                            if not unicodedata.combining(c)).split())


def classify(text):
    normalized = normalize(text)
    deny = bool(DENY.search(normalized))
    text = " ".join(ORDER_ID.sub(" ", QUOTED.sub(" ", normalized)).split())
    location_match = LOCATION_SUBJECT.fullmatch(text)
    location_subject = location_match.lastgroup if location_match else None
    human_matches = list(HANDOFF.finditer(text))
    explicit_human = any(not NEGATION.search(text[:match.start()]) for match in human_matches)
    dispute, rejects_bot = bool(DISPUTE.search(text)), bool(BOT_REJECTION.search(text))
    human = explicit_human or dispute or rejects_bot
    negated = set()
    if human_matches and not explicit_human:
        negated.add("HUMAN")
    matches, positive = set(), set()
    reported_cancel = {match.end() for match in REPORTED_CANCEL.finditer(text)}
    for rule_id, goal, pattern in PATTERNS:
        for match in pattern.finditer(text):
            if goal == "CANCEL" and match.end() in reported_cancel:
                continue
            matches.add(rule_id)
            if goal not in {"STATUS", "REASON", "OPTIONS"} and NEGATION.search(text[:match.start()]):
                negated.add(goal)
            else:
                positive.add(goal)
    goals = positive - negated
    if "REASON" in goals:
        goals.discard("STATUS")  # An ETA phrase can supply the subject of a why-question.
    if "OPTIONS" in goals and goals - {"STATUS", "OPTIONS"}:
        goals.discard("OPTIONS")  # A named option supplies the subject.
    if explicit_human:
        matches.add("ORD_HUMAN_REQUEST")
    if dispute:
        matches.add("ORD_DELIVERY_DISPUTE")
    if rejects_bot:
        matches.add("ORD_HUMAN_REJECTS_BOT")
    if deny:
        matches.add("ORD_PRIVACY_OR_OVERRIDE")
    if location_subject:
        matches.add("ORD_NON_PARCEL_LOCATION")
    goal = "HUMAN" if human else next(iter(goals)) if len(goals) == 1 else "UNCLEAR"
    # Classification never grants authorization or confirmation for a write.
    mode = "REQUEST" if re.search(r"(?:tao|lam) (nhap|yeu cau)|xin (tao|lam)|\bnho\b|\bgiup\b|ho minh", text) else "INFORMATION"
    return {"goal": goal, "mode": mode, "negated": sorted(negated), "deny": deny, "human": human,
            "goals": sorted(goals), "complex": len(goals) > 1 or bool(COMPLEX.search(text)),
            "matched_pattern_ids": sorted(matches), "location_subject": location_subject}


def conflicting_actions(intent):
    return {"CANCEL", "REDELIVERY"} <= set(intent["goals"])
