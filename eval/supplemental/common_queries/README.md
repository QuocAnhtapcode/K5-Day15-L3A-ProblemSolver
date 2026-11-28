# Common Query ORD

Hai bộ phát triển độc lập nằm tại [dev.jsonl](dev.jsonl) và [location_scope.jsonl](location_scope.jsonl). Bộ location scope đo phần sửa sau khi lượt live đầu phát hiện nhầm chủ thể. Assertions cũ của hai ca CQ07 và CQ39 vẫn kỳ vọng SEMANTIC. Việc sửa hai ca bằng CLARIFY được kiểm chứng tại bộ location scope với 0 cuộc gọi.

```powershell
python -X utf8 -m eval.supplemental.common_queries.run --label stub-check --repeat 3
python -X utf8 -m eval.supplemental.common_queries.run --suite location_scope --label scope-stub --repeat 3
python -X utf8 -m eval.supplemental.common_queries.run --suite location_scope --mode gemini --label scope-live
```

Chế độ mặc định dùng STUB tại transport, kể cả 429, timeout, cooldown và JSON sai enum. Chế độ Gemini dùng model cấu hình sẵn và giữ giãn cách 12 giây. Run thật bỏ qua ca lỗi có chủ ý, danh sách ca bỏ có trong manifest. Mỗi case dùng phiên HTTP mới, SQLite riêng cho run và giữ history chỉ trong từng case có nhiều lượt. Trace hoàn tất của mỗi request liên kết với per-case qua trace ID.

Các cột goal, route, HTTP, attempt, nội dung bắt buộc và effect đánh giá riêng. Bộ dev chưa có điểm grounding/task từ người chấm. `client_ms` là round trip HTTP tại máy chạy. `pacing_ms` là phần giãn lượt phía benchmark. Token stub để trống và Gemini lấy usage từ adapter. [Báo cáo triển khai](../../../docs/backend-hardening-report.md).
