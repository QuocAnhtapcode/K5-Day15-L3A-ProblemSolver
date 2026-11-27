# Dàn slide và lời demo

| Trang | Nội dung và nguồn |
|---|---|
| 1 | 252/1.020 review 1–3★ có nhãn giao/huỷ. Trích bản ghi 512 nói về việc dời lịch nhiều lần. [Evidence](../evidence/summary.md) |
| 2 | Chọn làm rõ đơn trễ/kẹt. Kịch bản giả định 200 người × 1,6 lần × 8 phút = 2.560 phút/tháng. Hướng phân xử đơn hủy cần quyền đối soát. [Spec §2](../spec.md#2-impact-và-quyết-định-chọn) |
| 3 | Một workflow. Tra nguồn và kiểm quyền trước. Qwen chọn hướng khi có lựa chọn. Code dựng lời đáp và giữ nháp nội bộ. [Spec §4](../spec.md#4-thiết-kế) |
| 4 | Chạy DEMO-1001: hỏi ETA rồi hỏi quyền lợi. DEMO-1004: báo đã giao nhưng khách chưa nhận. Mở video dự phòng nếu Ollama hoặc máy trục trặc. [Benchmark](../eval/benchmark.csv) |
| 5 | 22/24 → 24/24. Hai lỗi B02 và B23. 3/3 từ chối ở cả hai lượt. [Báo cáo](../eval/report.md) |
| 6 | 50 phiên thật. $0 phí API/task của Qwen local. Hai mức giá cloud tham chiếu. [Chi phí](../cost/cost-estimate.md) |
| 7 | Iterate. Kiểm giả định thời gian và cách hiểu nháp trước pilot. [Spec](../spec.md) |
| 8 | Dùng bộ kiểm mới, chấm độc lập, thử với người ngoài đội; đo điện/GPU và người duyệt. [Hồ sơ eval](../eval/README.md) |

Lệnh demo `python run.py`. Cấu hình model `MODEL_PROVIDER=ollama`, `MODEL_NAME=qwen2.5:3b`. Mỗi thành viên cần giải thích phần mình tham gia theo [TEAMS.md](../TEAMS.md).

Video ghi sẵn ở máy làm bài: `cp3-ai-that-30s.mp4` và `cp4-demo-du-phong.mp4` trong thư mục slides. Nhóm giữ file video ở local để tự tải lên Drive.
