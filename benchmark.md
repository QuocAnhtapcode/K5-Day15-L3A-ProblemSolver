# Benchmark Parcelly · ORD

[Báo cáo hiện hành](eval/report.md) đánh giá bộ ORD mới bằng **`qwen2.5:3b` qua Ollama local**. Lượt `ord-20261128T084719+0700` qua **27/28 kịch bản**, gồm **7/8** ca ngữ nghĩa có gọi model thật. Ca chưa đạt liên quan đến hai mục đích mâu thuẫn.

- [Seed ORD](spec/database_ps.json) có 40 đơn giả lập. [Bộ kịch bản](eval/ord/cases.json) chạy qua API trên bốn đơn hiển thị của Parcelly.
- [Kết quả từng bước](eval/ord/runs/ord-20261128T084719+0700/results.json) · [Trace](eval/ord/runs/ord-20261128T084719+0700/trace.jsonl).
- [Bộ DEMO đã khóa](eval/benchmark.csv) và [chuẩn CP2](eval/metric_spec.yaml) dùng cho hồ sơ checkpoint lịch sử. Tỷ lệ đạt của bộ ORD được tính trên 28 kịch bản riêng.
