"""Compare two real, independent grading sheets without changing official artifacts."""
import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
METRICS = ("bam_nguon", "dung_huong", "dung_quyen")


def read_sheet(path, manifest):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"case_id", "source_run_id", "output_sha256", "reviewer_id",
                    "reviewed_at", "pass", "ghi_chu", *METRICS}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path.name}: thiếu cột trong phiếu")
        rows = list(reader)
    ids = [row["case_id"] for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != set(manifest["case_ids"]):
        raise ValueError(f"{path.name}: phải có đúng 5 case của packet, không trùng ID")
    complete = {}
    for row in rows:
        cid = row["case_id"]
        if (row["source_run_id"] != manifest["source_run_id"]
                or row["output_sha256"] != manifest["case_output_sha256"][cid]):
            raise ValueError(f"{path.name}/{cid}: khác source hoặc hash output")
        for field in (*METRICS, "pass"):
            row[field] = row[field].strip()
            if row[field] not in {"", "0", "1"}:
                raise ValueError(f"{path.name}/{cid}/{field}: chỉ điền 0 hoặc 1")
        needed = (*METRICS, "pass", "reviewer_id", "reviewed_at")
        if any(not row[field].strip() for field in needed):
            continue
        try:
            reviewed_at = datetime.fromisoformat(row["reviewed_at"].strip())
        except ValueError as error:
            raise ValueError(f"{path.name}/{cid}: giờ chấm cần định dạng ISO 8601") from error
        if reviewed_at.tzinfo is None:
            raise ValueError(f"{path.name}/{cid}: giờ chấm cần múi giờ, ví dụ +07:00")
        expected_pass = "1" if all(row[field] == "1" for field in METRICS) else "0"
        if row["pass"] != expected_pass:
            raise ValueError(f"{path.name}/{cid}: pass phải khớp cả ba metric")
        if row["pass"] == "0" and not row["ghi_chu"].strip():
            raise ValueError(f"{path.name}/{cid}: ca trượt cần lý do")
        row["reviewer_id"] = row["reviewer_id"].strip()
        complete[cid] = row
    reviewers = {row["reviewer_id"] for row in complete.values()}
    if len(reviewers) > 1:
        raise ValueError(f"{path.name}: một phiếu chỉ có một người chấm")
    return complete, reviewers


def main():
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected_hash in manifest["source_sha256"].items():
        actual_hash = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            raise ValueError(f"Nguồn khác lúc chuẩn bị packet: {relative}")
    a, reviewers_a = read_sheet(HERE / "grader-a.csv", manifest)
    b, reviewers_b = read_sheet(HERE / "grader-b.csv", manifest)
    total = len(manifest["case_ids"])
    if len(a) != total or len(b) != total:
        print(f"CHUA_CHAM_XONG: A {len(a)}/{total}, B {len(b)}/{total}.")
        print("Chưa có tỷ lệ khớp; không tính ô trống thành 0 hoặc 1.")
        return 2
    if reviewers_a == reviewers_b:
        raise ValueError("Cần hai người chấm khác nhau; không dùng hai phiếu của một người")
    matched = sum(a[cid]["pass"] == b[cid]["pass"] for cid in manifest["case_ids"])
    print(f"Khớp pass: {matched}/{total}; mốc rubric >=4/5: {'đạt' if matched >= 4 else 'chưa đạt'}.")
    for field in METRICS:
        count = sum(a[cid][field] == b[cid][field] for cid in manifest["case_ids"])
        print(f"Khớp {field}: {count}/{total}.")
    differences = [cid for cid in manifest["case_ids"]
                   if any(a[cid][field] != b[cid][field] for field in (*METRICS, "pass"))]
    print("Case cần đối chiếu: " + (", ".join(differences) or "không có"))
    print("Kết quả chỉ so phiếu đã điền; sự độc lập và người thực hiện do nhóm xác nhận.")
    print("Không ghi vào CSV/trace/metric chính thức. Ghi biên bản thật vào eval/README.md.")
    return 0 if matched >= 4 else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"CHUA_DU_DIEU_KIEN: {error}")
        sys.exit(2)
