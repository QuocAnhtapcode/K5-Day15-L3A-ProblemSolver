"""Reproduce the count from the team's pre-labelled Google Play sample."""
import csv
import sys
from collections import Counter
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "data" / "buyer_reviews_3months.csv"
CLUSTERS = {"A": {"P1", "P2"}, "B": {"P3", "P4", "P6", "P7"}, "C": {"P5", "P8", "P9"}}


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = {row["review_id"] for row in rows}
    assert len(ids) == len(rows), "Review ID trùng"
    assert all(row["sao"] in {"1", "2", "3"} and row["giao_hoac_huy"] in {"0", "1"} for row in rows)
    delivery = [row for row in rows if row["giao_hoac_huy"] == "1"]
    keyword_codes = [set(filter(None, row["cho_hong_tu_khoa"].split(";"))) for row in delivery]

    def rate(count, total):
        return f"{count}/{total} ({100 * count / total:.1f}%)"

    print("Date:", min(row["ngay"] for row in rows), "to", max(row["ngay"] for row in rows))
    for column in ("app", "sao", "thang", "cach_lay"):
        print(column, dict(Counter(row[column] for row in rows)))
    print("Giao/huy:", rate(len(delivery), len(rows)))
    for group, codes in CLUSTERS.items():
        print(group, rate(sum(bool(codes & labels) for labels in keyword_codes), len(delivery)))
    print("Nhan:", dict(sorted(Counter(code for labels in keyword_codes for code in labels).items())))
    reviewed = [(set(row["nhan_tay_vong_truoc"].split(";")), labels)
                for row, labels in zip(delivery, keyword_codes) if row["nhan_tay_vong_truoc"]]
    print("Khop toan bo nhan tay/tu khoa:", rate(sum(manual == keywords for manual, keywords in reviewed), len(reviewed)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    main()
