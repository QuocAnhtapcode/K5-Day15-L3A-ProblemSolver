# Benchmark web ORD bằng Gemini

Runner dùng adapter hiện có để đọc `.env`. Không còn tự ép `MODEL_PROVIDER=ollama` hoặc đổi model sang Qwen. CLI có thể ghi đè cấu hình một cách tường minh; không có provider fallback.

```powershell
python -X utf8 -m eval.ord.run_eval --suite latency --provider gemini --model gemini-3.5-flash-lite
```

Yêu cầu `.env` gốc repo có `GEMINI_API_KEY`. Key không xuất hiện trong manifest, CSV, trace hoặc frontend. Gói miễn phí phụ thuộc project; runner không bật billing hoặc chuyển model trả phí. Giới hạn gọi/timeout/output do adapter cấu hình.

Lệnh này chạy 28 kịch bản từ `cases.json` qua HTTP API local, với SQLite tạm và phiên mới cho mỗi kịch bản. Bộ ORD tách khỏi official DEMO 24 câu. Suite `latency` kiểm thêm route, nguồn và số lần gọi cho O19 theo [cấu hình định trước](latency_expectations.json). Ca này vẫn phải hỏi lại và giữ nguyên kiểm tra tác động. Suite `historical` dùng nguyên bộ assertions cũ, kể cả yêu cầu gọi model ở O19.

Runner `latency` giãn lượt gửi chat để Gemini có slot, với tối đa 15 giây chờ trước request. `benchmark_wait_ms` ghi phần này riêng. Trace của server ghi `latency_ms` cho xử lý API và `decision.provider_latency_ms` cho lượt gọi Gemini thành công. Benchmark chạy tuần tự, mỗi thời điểm một request. Production có thể gặp hết slot khi nhiều khách cùng gửi câu mơ hồ. Chat sẽ dùng dữ kiện đơn hàng và hỏi lại nếu slot đến muộn hơn cấu hình `WEB_MODEL_MAX_QUEUE_SECONDS` (mặc định 0,75 giây).

Để lặp riêng bốn ca đã chọn cùng một cấu hình, dùng:

```powershell
python -X utf8 -m eval.ord.run_eval --suite latency --case O13 O14 O19 O20 --repeat 3 --provider gemini --model gemini-3.5-flash-lite
```

Mỗi lượt tạo một thư mục mới dưới `runs/`, gồm:

- `cases.snapshot.json`: bộ ca và assertions thực chạy, gồm phần ghi đè nếu chọn suite `latency`.
- `manifest.json`: provider/model, commit, source/prompt/dataset/case hashes và cấu hình không chứa bí mật. SHA raw dùng đối chiếu chính xác; SHA canonical LF giúp đối chiếu sau khi Git đổi xuống dòng Windows/Linux.
- `results.json`: kết quả từng bước, pass/fail theo assertions đã định nghĩa, model thực tế và token trong response.
- `trace.jsonl`: final event của từng yêu cầu API, gồm cả ca không gọi model hoặc bị từ chối đúng.

Nếu có ca fail, runner vẫn lưu toàn bộ kết quả rồi trả exit code 1. Exit code 0 khi mọi ca qua assertions. Báo cáo cần ghi rõ suite, số ca và số lượt lặp để phân biệt với ba metric official cần người chấm.

Artifact Qwen trước đây giữ nguyên model/provider và kết quả lịch sử; không đổi nhãn thành Gemini. Ollama adapter vẫn được giữ để tái lập lịch sử khi có yêu cầu riêng.
