# Hai người chấm cùng 5 output

[Packet](packet.md) trích output thật từ Gemini run-3, kèm input/expected/pass criterion của benchmark đã khóa. [Manifest](manifest.json) giữ SHA nguồn và output; không sửa packet hoặc kết quả đã chạy để làm khớp.

Mỗi người tự điền một file `grader-a.csv` hoặc `grader-b.csv`: tên thật, thời điểm thực có timezone (ví dụ dạng `2026-11-28T10:05:00+07:00`, không chép thời điểm mẫu), ba metric 0/1, `pass=1` chỉ khi đủ cả ba; ca fail ghi lý do. Hai người chấm độc lập trước khi trao đổi. Codex không thay hai người chấm.

```powershell
python eval/review/compare_reviews.py
```

Phiếu đang trống trả `CHUA_CHAM_XONG`, exit 2; đây là trạng thái chưa đủ dữ liệu, không phải 0% hoặc 100% đồng thuận. Khi đủ, checker đối chiếu nguồn/IDs/types/pass/identity/timestamp rồi báo số khớp trên 5. Hai phiếu có cùng nhãn chưa chứng minh nhãn đúng; cần giải quyết bất đồng theo metric spec. Sau đó nhóm chấm đủ 24 dòng run-3 và mới tính official score.
