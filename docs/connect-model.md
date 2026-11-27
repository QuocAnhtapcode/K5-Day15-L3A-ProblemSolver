# Ollama local

1. Mở Ollama. Nếu chưa có model, chạy `ollama pull qwen2.5:3b`.
2. Tạo `.env` từ `.env.example` hoặc đặt `MODEL_PROVIDER=ollama` và `MODEL_NAME=qwen2.5:3b` trong môi trường shell. Biến shell ưu tiên hơn file.
3. Chạy `python run.py eval --try`. Kết quả thử phải có một số câu ghi model và token >0. Một số ca có hướng bắt buộc theo policy sẽ ghi 0 lượt gọi.
4. Nếu server chưa mở, chạy `ollama serve` trong terminal riêng hoặc mở Ollama từ menu. Dùng `ollama list` để kiểm model. Lỗi API được runner ghi riêng. Chế độ `fake` chỉ dùng thử khung CP2.

Adapter đọc `prompt_eval_count` và `eval_count` trực tiếp từ phản hồi. [API chat](https://docs.ollama.com/api/chat) · [Qwen2.5](https://ollama.com/library/qwen2.5)
