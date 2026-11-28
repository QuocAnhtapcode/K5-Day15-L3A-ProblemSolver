# Khai báo dùng AI

| Công việc | AI | Phần đã thực hiện và kiểm tra |
|---|---|---|
| Frontend demo | Codex | Dựng giao diện React/TypeScript/Vite, fixture UI synthetic và adapter phản hồi mô phỏng; nháp lưu trong phiên UI. Build và kiểm thao tác trên trình duyệt, xem frontend/README.md. Chưa nối frontend với backend/LLM. |
| Thiết kế và hiện thực luồng | Codex | Hiện thực adapter, chọn hướng, tra snapshot, tính policy, dựng câu và nháp SQLite. Kiểm CLI ở chế độ giả và Ollama. |
| Quyết định của bản demo | Qwen2.5 3B qua Ollama | Chọn một hướng hợp lệ đối với yêu cầu có nhiều hướng. Code giữ quyền truy cập, giờ/tiền, xuất câu có nguồn và lưu nháp. |
| Bằng chứng | Codex | Đếm lại dữ liệu do nhóm thu, trích nguyên văn từ CSV đã có và rà nguồn. |
| Dataset và benchmark | Codex | Sinh 32 fixture bằng seed 42, viết 24 câu dựa trên lưới độ phủ, 13 câu phỏng theo review có nguồn. |
| Đánh giá | Codex | Đọc output và trace hai lượt, đối chiếu tiêu chí từng ca. Chỉ chấm cột pass/ghi chú. Chưa có người chấm thứ hai. |
| Hồ sơ và demo | Codex | Soạn và kiểm spec, báo cáo, slide, video và biểu mẫu bàn giao. |
| Đợt thiết kế trước đó | Codex | Chi tiết ở [báo cáo kỹ thuật 09](tech/09-reconciliation-report.md). |

Chưa có người duyệt nghiệp vụ hoặc người dùng thử được xác nhận qua repo.


## Bổ sung triển khai 28/11/2026 · 02:02 UTC+7

Codex đọc đủ ba tài liệu `docs/specs`, audit code hiện hành và cải tiến local theo [báo cáo triển khai](tech/10-implementation-audit.md). Đã nối Gemini 3.5 Flash-Lite bằng key trong `.env` bị ignore, giữ model có Free Tier và không bật billing/fallback trả phí. Không đưa key vào báo cáo hoặc frontend.

Web hiện đã nối Python API. Gemini chỉ phân loại goal theo schema, renderer dùng facts; câu rõ đi rules. Hủy/pickup/đặt lại chỉ local draft chờ duyệt, không thực thi bên ngoài. Đây là showcase synthetic, chưa phải owner authentication production. Baseline non-AI, LLM basic và hybrid được chạy ở supplemental, cùng official inputs nhưng báo action agreement riêng, chưa là official pass.

`run-3@20261128-015751` chạy Gemini thật đủ 24 câu, 0 lỗi kỹ thuật, 9 model calls, 2.176 input + 9 output tokens. Cột pass giữ trống. Hai phiếu chấm ở `eval/review` cũng trống; chưa có hai người độc lập hoặc xác nhận nghiệp vụ. Không dùng Codex giả người phỏng vấn/chấm chéo. Không tạo video, không tuyên bố đã hoàn thành CP4 hoặc có giải.

Các khai báo frontend/Ollama ở bảng trên mô tả giai đoạn trước; không dùng chúng làm mô tả runtime mới. Không commit/push hay nộp form trong lượt cải tiến này.
