# Problem Solver · Đơn trễ có căn cứ

Bản chạy thử Track D của nhóm L3A. Người mua hỏi về một đơn trễ hoặc kẹt. Hệ thống tra dữ liệu demo, giải thích trạng thái và chọn bước xử lý. Các yêu cầu vận chuyển, đền bù và nhân viên chỉ được lưu thành nháp cục bộ. [Thành viên](TEAMS.md) · [Spec](spec.md)

## Chạy trên máy

Cần Python ≥3.10. Model thật chạy bằng Ollama local với `qwen2.5:3b`, không cần API key.

```powershell
ollama pull qwen2.5:3b
Copy-Item .env.example .env
python run.py
```

Mở Ollama trước nếu server local chưa chạy. Nếu đã có `.env`, chỉ kiểm hai giá trị `MODEL_PROVIDER=ollama` và `MODEL_NAME=qwen2.5:3b`. Đóng CLI bằng Enter trên hai dòng trống.

- **Cùng một đơn, hai nhu cầu:** “DEMO-1001 khi nào giao?” rồi “DEMO-1001 cho mình làm nháp bồi thường vì trễ”. Reply in tên model, số lần gọi và token thực tế.
- **Ca khó:** “App báo đã giao DEMO-1004 mà mình chưa nhận”. Hướng bắt buộc sang nhân viên xem xét. Nháp chờ duyệt, chưa có người nhận ca.
- **Thiếu ETA:** “DEMO-1002 lưu kho nhiều ngày rồi, kiểm tra hộ mình”. Chỉ hiện lần ghi nhận cuối và đường xử lý.
- **Khung CP2:** PowerShell `$env:MODEL_PROVIDER='fake'`, chạy `python run.py`. Khôi phục model thật bằng `$env:MODEL_PROVIDER='ollama'`. Trên macOS/Linux thay bằng `MODEL_PROVIDER=fake python run.py`.

Nháp lưu trong `.demo-state/drafts.sqlite`. Khi chạy lại eval/chi phí có thể đặt `DRAFT_DB` đến một file SQLite trống để biệt lập nháp. Mỗi lượt gọi chỉ nhập câu hỏi và mã đơn giả.

## Hồ sơ checkpoint

[Nội dung dán vào form CP2–CP4](docs/checkpoints.md)

[Tự soát R1–R7 và phần còn mở](docs/rubric-status.md) · [Bộ 5 output để hai người chấm độc lập](eval/review/README.md). Các phiếu chấm được chuẩn bị sẵn, chưa có kết quả của người chấm.

| Mốc | Tài liệu |
|---|---|
| CP2 | [Canvas](canvas.md) · [Spec §4 và §7](spec.md) · [Benchmark](eval/benchmark.csv) · [Metric](eval/metric_spec.yaml) · [Data card](data/DATA_CARD.md) |
| CP3 | [Tổng hợp pain](evidence/summary.md) · [Lượt 1](eval/run-1.csv) · [Trace](traces/run-1.jsonl) |
| CP4 | [Báo cáo 2 lượt](eval/report.md) · [Mô phỏng 50 phiên](cost/simulate-1-summary.md) · [Chi phí](cost/cost-estimate.md) · [Slide PDF](demo-slides.pdf) |

```
python evidence/count_reviews.py
python run.py check
python run.py eval --try
python run.py score eval/run-1.csv
python run.py score eval/run-2.csv
python run.py simulate --rate-from eval/run-2.csv
```

`python run.py eval` tạo lượt đánh số tiếp theo. Khi có lượt mới, chấm cột `pass` và `ghi_chu` dựa theo metric cố định rồi chạy `score`.

## Dữ liệu và dùng AI

Review Google Play đã có do nhóm thu dùng làm nguồn pain và gợi ý ý định. Runtime đọc 32 snapshot và bảng chính sách giả lập. Không kết nối hay tự động gửi tác vụ đến sàn, hãng vận chuyển hoặc hệ thống thật.

Codex hoàn thiện workflow, script, hồ sơ và kiểm tra đánh giá. Ollama chạy Qwen để chọn hướng trực tiếp trong demo, đánh giá và mô phỏng. Khâu xác nhận nghiệp vụ và chấm chéo của nhóm chờ thực hiện. [Khai báo chi tiết](docs/ai-usage.md)
