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
