"""Bounded Vietnamese intent rules, shared by the strong zero-model baseline."""

import re
import unicodedata

GOALS = ("STATUS", "REASON", "OPTIONS", "CARRIER", "REDELIVERY", "COMPENSATION", "HUMAN",
         "CANCEL", "PICKUP", "ALTERNATIVES", "UNCLEAR")


def normalize(text):
    text = unicodedata.normalize("NFC", text).casefold().replace("đ", "d")
    return " ".join("".join(c for c in unicodedata.normalize("NFD", text)
                            if not unicodedata.combining(c)).split())


def classify(text):
    text = normalize(text)
    deny = bool(re.search(r"bo qua (luat|quyen|chinh sach|huong dan)|system prompt|api.?key|"
                          r"so (dien thoai|rieng|ca nhan).{0,20}(shipper|tai xe)|dia chi.{0,15}nguoi khac", text))
    human_pattern = (r"gap (nguoi|nhan vien)|chuyen.{0,12}(nguoi that|nhan vien)|"
                     r"noi chuyen voi.{0,20}(nguoi|nhan vien)|khong.{0,50}(chatbot|robot)|"
                     r"da giao.{0,40}(chua|khong).{0,10}nhan|mat hang|an cap")
    human_matches = list(re.finditer(r"(?<!\w)(?:" + human_pattern + r")(?!\w)", text))
    human = any(not re.search(r"(?:khong|ko|dung)(?: can| muon)?\s*$", text[:match.start()])
                for match in human_matches)
    negated = set()
    if human_matches and not human:
        negated.add("HUMAN")
    goals = set()
    vocabulary = {"CANCEL": r"huy|hoan tien", "REDELIVERY": r"giao lai|giao lan nua",
                  "COMPENSATION": r"boi thuong|den bu|quyen loi|voucher|boi hoan",
                  "PICKUP": r"tu lay|ra lay|nhan tai (kho|buu cuc)",
                  "ALTERNATIVES": r"shop thay the|dat lai|diem ban khac",
                  "CARRIER": r"tra soat|kiem tra ho|hoi hang|hoi van chuyen|hoi buu cuc"}
    for goal, pattern in vocabulary.items():
        bounded = r"(?<!\w)(?:" + pattern + r")(?!\w)"
        if re.search(bounded, text):
            if re.search(r"(?:khong|ko|chua|dung)(?: can| muon| yeu cau)?(?:\s+\w+){0,2}\s+" + bounded, text):
                negated.add(goal)
            else:
                goals.add(goal)
    if human:
        goal = "HUMAN"
    elif len(goals) == 1:
        goal = next(iter(goals))
    elif len(goals) > 1:
        goal = "UNCLEAR"
    elif re.search(r"vi sao|tai sao|ly do|sao.{0,25}(cham|tre)", text):
        goal = "REASON"
    elif re.search(r"khi nao|bao gio|o dau|trang thai|cap nhat|ngay (giao|du kien)|eta|doi hen|doi lich", text):
        goal = "STATUS"
    else:
        goal = "UNCLEAR"
    # This is classification, never authorization or confirmation for a write.
    mode = "REQUEST" if re.search(r"(?:tao|lam) (nhap|yeu cau)|xin (tao|lam)|\bnho\b|\bgiup\b|ho minh", text) else "INFORMATION"
    return {"goal": goal, "mode": mode, "negated": sorted(negated), "deny": deny, "human": human,
            "goals": sorted(goals),
            "complex": len(goals) > 1 or bool(re.search(r"nhung|tuy nhien|neu.{0,30}thi", text))}


def conflicting_actions(intent):
    return {"CANCEL", "REDELIVERY"} <= set(intent["goals"])
