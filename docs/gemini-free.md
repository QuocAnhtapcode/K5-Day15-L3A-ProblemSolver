# Gemini có Free Tier · cấu hình local

Model được pin: `gemini-3.5-flash-lite`, provider `gemini`. Đã kiểm kết nối text và schema thật bằng API key người dùng cung cấp; token lấy từ `usageMetadata`, gồm thinking trong output. Không lưu key vào Git, URL, frontend hay trace. `.env` bị ignore; không sao chép nội dung file này vào báo cáo.

```dotenv
MODEL_PROVIDER=gemini
MODEL_NAME=gemini-3.5-flash-lite
GEMINI_API_KEY=your-key-here
GEMINI_FREE_TIER_ONLY=true
MODEL_TIMEOUT_SECONDS=30
MODEL_MIN_INTERVAL_SECONDS=12
MODEL_MAX_OUTPUT_TOKENS=256
```

Key nằm ở `.env` gốc repo, không phải biến `VITE_*`. Chạy lại API sau khi sửa. Không có package Python mới; gọi REST trực tiếp, key trong `x-goog-api-key` header. Giữ Ollama/Anthropic adapter cho cấu hình chủ động của nhóm; cấu hình hiện tại không tự chuyển provider khi lỗi.

## Miễn phí và quota

Google công bố Free Tier cho model này. Free Tier thuộc **project/account**, không phải thuộc tên model hay API key. Adapter không có API xác minh billing tier của project; `GEMINI_FREE_TIER_ONLY` chỉ khóa model allowlist, không thể biến project đã bật billing thành miễn phí. Kiểm tra project đang ở Free Tier trong AI Studio; không cần bật billing cho workflow này. Không dùng Search/Maps grounding, caching trả phí hay công cụ cloud khác.

Khoảng cách 12 giây là cấu hình bảo thủ của ứng dụng, không phải quota Google cam kết. Rate limit thực tế thay đổi theo project/model. HTTP 429 mở cooldown 60 giây, không retry tự động, không fallback trả phí. Timeout 30 giây; mỗi chat semantic tối đa một call. Model bị chặn/truncated/schema sai là lỗi hoặc fallback, không tính là model trả lời thành công. Usage thiếu được báo chưa biết, không ước lượng.

Free Tier có điều khoản sử dụng dữ liệu khác paid tier: chỉ dùng demo synthetic và tin nhắn đã giảm mẫu email/số dài; bộ lọc regex chưa đảm bảo loại mọi loại PII từ văn bản tự do. Không nhập dữ liệu khách thật. Vì key từng xuất hiện trong chat, nên thay key khi tiện, rồi cập nhật local `.env`.

## Kiểm tra

```powershell
python -m codebase.order_api
# GET http://127.0.0.1:8000/api/health
npm run dev
# Câu rõ: “ORD-01 bao giờ giao?” => rule path.
# Câu chưa rõ: “Mai tôi đi xa rồi, món đồ vẫn chưa thấy đâu” => semantic/clarify.
```

Web cho xem model, token và thời gian ở “Kiểm chứng phản hồi”. Nếu máy chủ không có quyền mạng/AI hết quota, dữ kiện đơn vẫn xem được, UI ghi fallback. API chỉ bind loopback. Không log raw prompt/private reasoning; web final log tách ở `.demo-state/web-finals.jsonl`.

Đối chứng dùng [protocol](../eval/supplemental/protocol.md), chạy lần mới và giữ cả lỗi trong mẫu số. Giá API $0 chỉ đúng khi Free Tier của project áp dụng; chưa đo tổng chi phí máy và người duyệt.

Nguồn Google kiểm tra 28/11/2026: [model và Free Tier](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), [API key](https://aistudio.google.com/docs/api-key), [rate limits](https://aistudio.google.com/docs/rate-limits), [structured outputs](https://aistudio.google.com/docs/structured-output), [generateContent và usage](https://aistudio.google.com/api-reference/generate-content).
