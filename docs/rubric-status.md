# Tự soát rubric trước CP4

Cập nhật: 28/11 00:03 ICT, năm 2026.

Đối chiếu bộ đề BTC `03-rubric.md` (R1–R7), `02-guide.md` và hồ sơ hiện có. Đây là bảng theo dõi bằng chứng, không phải điểm giám khảo hoặc biên nhận nộp checkpoint. Các mục chuẩn bị biểu mẫu chưa được tính là hoạt động đã thực hiện.

| Khối | Phần đã có trong repo | Phần còn mở |
|---|---|---|
| R1 · Bằng chứng pain | [Tổng hợp](../evidence/summary.md), 7 trích đoạn, [script đếm](../evidence/count_reviews.py) và giới hạn mẫu được ghi | Chưa có nguồn thứ hai; hồ sơ thu mẫu ban đầu chưa đủ tái lập. Phỏng vấn/khảo sát để thực hiện ở bước sau, chưa có kết quả được bổ sung trong đợt này |
| R2 · Impact | [Spec §2](../spec.md#2-impact-và-quyết-định-chọn) có ba hướng, căn cứ pain từng hướng, số tự ước tính, công thức và lý do chọn/loại | Các số người/tần suất/phút chưa được người dùng kiểm chứng; không coi thời gian gặp pain là thời gian đã tiết kiệm |
| R3 · Thiết kế và bản chạy | [Spec §4](../spec.md#4-thiết-kế) có sơ đồ, lý do workflow, ≥3 điều không làm, hợp đồng công cụ, mức tự động, chặn rủi ro, điểm người duyệt, G10/G11/G1-G2. CLI có code và artifact gọi Qwen local | Chưa có người duyệt/adapter sàn thật; đây là giới hạn MVP. Frontend mô phỏng chưa nối CLI, phải công bố nếu trình diễn |
| R4 · Benchmark và metric | 24 câu, ba metric, data card, run/model/token; metric có commit `6d915b4` lúc 19:06:51 ICT 27/11, trước CP2. [Bộ chấm 5 output](../eval/review/README.md) đã chuẩn bị | **Chưa có hai người chấm độc lập**. Hai phiếu còn trắng; chưa đo khớp ≥4/5. Không sửa metric để xử lý bất đồng sau CP2 |
| R5 · Báo cáo | [Hai lượt và ba ví dụ lỗi](../eval/report.md): 22/24 → 24/24; B02/B23 trượt, B01 là lỗi model được fallback cứu, giữ pass=1 | Người trong nhóm cần đọc và giải thích được từng lỗi. Chưa có held-out; đây là phần nâng cao, không thay bộ chính thức |
| R6 · Chi phí | [Ba persona](../cost/personas.yaml), 50 phiên seed 42, tỷ lệ lượt 2, ba quy mô, nhiều mức giá có link/ngày, [so sánh với impact và kết luận](../cost/cost-estimate.md) | Điện/máy/nhân lực duyệt chưa đo; là chi phí ngoài model, không được gọi $0 API là $0 tổng vận hành |
| R7 · Slide và demo | `demo-slides.pdf` có sẵn; [outline và checklist tập demo](../slides/outline.md) trỏ về source | **Chưa có video dự phòng được xác minh hoặc URL xem được**; chưa xác nhận phòng/zone, người nói và việc mỗi người chạy câu hỏi lạ. Video quay sau khi hoàn thiện luồng demo |
| Bonus · Người dùng thử | [Log](../validation/log.md) công khai chưa thực hiện | Cần ≥2 người ngoài nhóm, ghi hành vi/trích dẫn thật và ≥1 thay đổi hoặc lý do giữ nguyên. Chưa nhận bonus từ mẫu trống |
| Phản tư và nộp | [TEAMS](../TEAMS.md), [mẫu phản tư](../reflection/TEMPLATE.md), [checkpoints](checkpoints.md) | Mỗi thành viên tự viết reflection trước 23:59 ngày 28/11; xác nhận phần việc thực tế và nộp form đúng hạn. Repo không chứng minh đã nộp |

## Việc tiếp theo theo thứ tự

1. BA/nhóm đọc lại ba hướng và các giả định impact; xác nhận cách mô tả thiết kế khớp code. Không mở rộng lát cắt đã chốt.
2. Hai người chấm độc lập bộ 5 output; ghi kết quả thật vào hồ sơ eval. Các biểu mẫu đã có không tự hoàn tất tiêu chí này.
3. Tập demo CLI hiện tại với một ca thường, một ca khó và một câu diễn đạt mới; mỗi thành viên giải thích phần mình thực hiện. Nếu demo web, phải nối backend thật hoặc công bố rõ là UI mô phỏng.
4. Sau khi chốt luồng: quay video thao tác với AI thật, tải lên nơi nhóm chọn, kiểm quyền xem, điền URL/phòng/zone và các mục còn thiếu trong form CP4.
5. Phỏng vấn/khảo sát và thử với người dùng thực hiện sau theo kế hoạch của nhóm. Không tự điền người tham gia, phát ngôn hoặc số liệu vào hồ sơ hiện tại.

## Giữ nguyên dữ liệu đã chốt

Đợt bổ sung tài liệu này không thay chuẩn §7, metric, benchmark/expected, fixture/policy, CSV/trace hai lượt, mô phỏng chi phí hoặc PDF đã có. Trích output vào packet/báo cáo không phải sửa output gốc. Sau CP4 mọi thay đổi tiếp tục ghi changelog; bản xét giải là bản CP4 + demo, bản chấm lab là commit cuối trước 23:59 ngày 28/11.
