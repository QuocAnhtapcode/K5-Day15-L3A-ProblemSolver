# Tóm tắt mô phỏng simulate-1@20261127-185625

Do `python run.py simulate` sinh ra — không sửa tay. Chép bảng sang `cost/cost-estimate.md`.

| Persona | Số phiên mô phỏng | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên | Gọi model / phiên | Gọi công cụ / phiên |
|---|---:|---:|---:|---:|---:|---:|
| gap_it | 31 | 1 | 151 | 1 | 0.6 | 2.2 |
| gap_vua | 17 | 1 | 131 | 1 | 0.5 | 2.2 |
| gap_nhieu | 2 | 1 | 124 | 1 | 0.5 | 3.0 |

Tỉ lệ đạt dùng để tính: 24/24 (100%) — lượt run-2@20261127-185605

- Tỉ lệ đạt lấy từ lượt nhóm chọn: eval/run-2.csv (--rate-from).

| Model (giá) | Chi phí / phiên | Chi phí / task thành công | Chi phí / câu hỏi đạt | Chi phí / tháng — thấp (50 người) | Chi phí / tháng — cơ sở (200 người) | Chi phí / tháng — cao (500 người) | Chi phí / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5:3b (vào 0 · ra 0 $/1M) | $0 | $0 | $0 | $0 | $0 | $0 | $0 |
| gpt-5.4-nano (vào 0.2 · ra 1.25 $/1M) | $0.000030 | $0.000030 | $0.000030 | $0.0023 | $0.0092 | $0.0230 | $0.000046 |
| gpt-5.4-mini (vào 0.75 · ra 4.5 $/1M) | $0.00011 | $0.00011 | $0.00011 | $0.0086 | $0.0344 | $0.0860 | $0.00017 |

- Chi phí / task thành công = chi phí / phiên ÷ tỉ lệ đạt. Chi phí / câu hỏi đạt = chi phí / phiên ÷ số lượt hỏi trung bình mỗi phiên (1.0) ÷ tỉ lệ đạt — tỉ lệ đạt đo theo từng câu thử.
- Token đo trên model: qwen2.5:3b. Giá tính theo từng model trong bảng — model khác bộ tách token thì số token thật có thể lệch; ghi rõ "đo trên model X, tính giá model Y" trong cost/cost-estimate.md.
- Phiên lỗi (không tính vào trung bình): 0/50.
