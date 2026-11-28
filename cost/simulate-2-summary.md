# Tóm tắt mô phỏng simulate-2@20261128-100721

Do `python run.py simulate` sinh ra — không sửa tay. Chép bảng sang `cost/cost-estimate.md`.

| Persona | Số phiên mô phỏng | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên | Gọi model / phiên | Gọi công cụ / phiên |
|---|---:|---:|---:|---:|---:|---:|
| gap_it | 31 | 1 | 148 | 1 | 0.6 | 2.2 |
| gap_vua | 17 | 1 | 129 | 1 | 0.5 | 2.2 |
| gap_nhieu | 2 | 1 | 122 | 0 | 0.5 | 3.0 |

Tỉ lệ đạt dùng để tính: **chưa có** lượt eval chấm xong chạy bằng gemini-3.5-flash-lite. Lượt chấm gần nhất (run-2@20261127-185605) chạy bằng qwen2.5:3b — model khác, nên KHÔNG dùng tỉ lệ đạt đó → chưa tính chi phí / task thành công. Chạy `python run.py eval` bằng đúng model này, chấm xong (`python run.py score …`) rồi chạy lại simulate.

| Model (giá) | Chi phí / phiên | Chi phí / task thành công | Chi phí / câu hỏi đạt | Chi phí / tháng — thấp (50 người) | Chi phí / tháng — cơ sở (200 người) | Chi phí / tháng — cao (500 người) | Chi phí / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5:3b (vào 0 · ra 0 $/1M) | $0 | — | — | $0 | $0 | $0 | $0 |
| gpt-5.4-nano (vào 0.2 · ra 1.25 $/1M) | $0.000029 | — | — | $0.0022 | $0.0088 | $0.0221 | $0.000044 |
| gpt-5.4-mini (vào 0.75 · ra 4.5 $/1M) | $0.00011 | — | — | $0.0083 | $0.0331 | $0.0826 | $0.00017 |

- Chi phí / task thành công = chi phí / phiên ÷ tỉ lệ đạt. Chi phí / câu hỏi đạt = chi phí / phiên ÷ số lượt hỏi trung bình mỗi phiên (1.0) ÷ tỉ lệ đạt — tỉ lệ đạt đo theo từng câu thử.
- Token đo trên model: gemini-3.5-flash-lite. Giá tính theo từng model trong bảng — model khác bộ tách token thì số token thật có thể lệch; ghi rõ "đo trên model X, tính giá model Y" trong cost/cost-estimate.md.
- Phiên lỗi (không tính vào trung bình): 0/50.
