# Benchmark · official và thí nghiệm Gemini

Chuẩn chính thức ở [spec §7](spec.md#7-chuẩn-đạt), [24 câu](eval/benchmark.csv), [3 metric](eval/metric_spec.yaml). Không thay expected/metric để khớp model. Đã đối chiếu SHA-256 của bộ khóa, fixture/policy, framework và kết quả cũ: [manifest](docs/tech/artifact-lock.json).

## Official

| Lượt | Model | Trạng thái |
|---|---|---|
| run-1 · 27/11 | qwen2.5:3b | 22/24 theo nhãn lịch sử; giữ nguyên |
| run-2 · 27/11 | qwen2.5:3b | 24/24 theo nhãn lịch sử; giữ nguyên |
| [run-3@20261128-015751](eval/run-3.csv) | gemini-3.5-flash-lite | Chạy 24/24, 0 lỗi kỹ thuật; **24 điểm pass đang trống** |

Run-3 có 9 model calls, 2.176 input + 9 output tokens; [trace](traces/run-3.jsonl) có 24 final, 51 tool, 9 model, 19 note, 1 bench event. Usage/CSV khớp; không suy ra 100% pass từ việc không có exception. Mốc giờ của fixture giữ nguyên 27/11 10:00 UTC+7. Model đổi không thay chuẩn, cũng không kế thừa tỷ lệ đạt của Qwen.

Hai người chấm độc lập cùng 5 output: [packet và hướng dẫn](eval/review/README.md). Sau khi chấm đủ 24 câu mới chạy `python run.py score eval/run-3.csv`. Hiện chưa có kết quả hai người, chưa có independent held-out hoặc stability mới.

## Đối chứng supplemental CMP-01

[Protocol đã viết trước run](eval/supplemental/protocol.md), cùng 24 input, fixture/policy, reset SQLite theo từng ca và variant. B1 offline-only, không có công cụ thực thi. B2 ở đây là runtime **official DEMO**, không phải web ORD mới.

| Variant | Khớp action / 24 | Model calls | Token vào / ra | Lỗi kỹ thuật |
|---|---:|---:|---:|---:|
| B0 rules, lần đầu | 23/24 | 0 | 0 / 0 | 0 |
| B1 LLM basic | 20/24 | 19 attempts | 8.540 / 1.177 đo được | 1 |
| B2 hybrid official | 24/24 | 9 | 2.176 / 9 | 0 |
| B0 sau sửa word boundary | 24/24 | 0 | 0 / 0 | 0 |

Artifact gốc: [CMP-01](eval/supplemental/runs/cmp-20261127T184917Z/comparison-report.md), [paired matrix](eval/supplemental/runs/cmp-20261127T184917Z/paired-comparison.csv). Hai lần kiểm B0 sau sửa giữ riêng: [lần 2](eval/supplemental/runs/cmp-20261127T185726Z/comparison-report.md), [bản cuối](eval/supplemental/runs/cmp-20261127T185846Z/comparison-report.md). Mỗi run có manifest, CSV, trace final và source snapshot khớp hash trước chạy. Không gộp B0 đã sửa vào paired matrix cũ để che lỗi ban đầu.

**Đây chỉ là action agreement tự động, chưa phải official pass**: không thay thế chấm grounding, thẩm quyền, giải thích hoặc nuance. B1 chọn HUMAN ở B02/B14, REDELIVERY ở B24, lỗi kết nối B08; ca lỗi vẫn ở mẫu số. Usage của request thất bại không có trong tổng đo được, không khẳng định tổng này bao gồm mọi token provider có thể tính.

Lỗi B0 đầu tiên do bắt chuỗi `huy` bên trong `chuyen` sau bỏ dấu, tạo nhiều goal giả. Sửa boundary tổng quát, thêm test phủ định/human, giữ mọi kết quả cũ. Vì B0 đã sửa ngang B2 về action trên bộ dev này, **chưa chứng minh lợi ích gia tăng của LLM so với rules**. Cần challenge do BA/DS duyệt, held-out độc lập và chấm thật trước khi tuyên bố hơn baseline. Chênh lệch B1/B2 thay cả kiến trúc; chưa phải ablation chỉ riêng prompt/conditional-call.

## Web ORD và phần chưa đo

Web là dataset riêng: 40 đơn được normalize, bốn đơn trong scope showcase. [Migration report](data/ord-migration-report.json) ghi đủ 180 logs, 75 revisions, fields bỏ và điểm thiếu. Unit/integration/UI QA không dùng làm tỷ lệ pass của 24 ca official. `/support` là UI mô phỏng cũ.

Chưa chạy challenge/held-out độc lập, ≥3 stability repeats, strict/adaptive ablation, tối ưu token single-factor hoặc cost simulation Gemini 50 phiên. Mô phỏng Qwen cũ vẫn là bằng chứng Qwen; không đổi nhãn thành Gemini. API $0 chỉ khi project thực sự ở Free Tier; chưa đo compute/human cost. [Cấu hình và quota](docs/gemini-free.md).

```powershell
python scripts/verify_frozen.py
python run.py check
python -m unittest discover -s tests -v
python -m eval.supplemental.run_comparison --variants B0 B1 B2
python eval/review/compare_reviews.py
```

Runner supplemental tạo thư mục mới độc quyền; không ghi đè run cũ. Để test offline dùng unittest; lệnh comparison B1/B2 sẽ gọi API thật và tiêu quota.
