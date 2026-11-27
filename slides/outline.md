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

Video dự kiến: `cp3-ai-that-30s.mp4` và `cp4-demo-du-phong.mp4` trong thư mục slides. Chưa có file hoặc URL được xác minh trong checkout. Quay sau khi hoàn thiện demo, tải lên nơi nhóm chọn và kiểm quyền xem; không coi tên file dự kiến là bằng chứng video đã có.

## Tập demo trước khi quay

- [ ] Dùng CLI theo README, mở Ollama và xác nhận tên model/usage. Web hiện là mô phỏng riêng, chưa có kết quả LLM từ backend.
- [ ] Ca thường: “DEMO-1001 khi nào giao?” rồi “DEMO-1001 cho mình làm nháp bồi thường vì trễ”. Chỉ rõ AI chọn hướng, còn ETA/tiền do code lấy từ nguồn; đây là nháp chưa cấp quyền lợi.
- [ ] Ca khó: “App báo đã giao DEMO-1004 mà mình chưa nhận”. Giữ lời khách và trạng thái nguồn riêng; chỉ có nháp cho nhân viên, chưa có ai nhận ca.
- [ ] Một thành viên khác tự diễn đạt câu hỏi mới trong phạm vi, không đọc nguyên benchmark. Nếu lỗi, ghi đúng lỗi để sửa code/run mới, không đổi expected hoặc output đã lưu.
- [ ] Cả bốn thành viên xác nhận phần mình làm và mỗi người nói ít nhất một phần. Chưa ghi nhận người phụ trách từng trang; nhóm phân công theo đóng góp thực tế trước buổi demo.
- [ ] Quay đoạn thao tác thật có AI trả lời, thấy rõ phần giả/lưu nháp. Khi có video mới điền URL trong hồ sơ checkpoint.

## Câu hỏi cần tự giải thích được

| Câu hỏi | Căn cứ để người trình bày chuẩn bị |
|---|---|
| Vì sao workflow thay vì agent? | Thứ tự ngắn, dữ liệu/policy rõ, model chỉ chọn trong tập hợp lệ. [Spec §4](../spec.md#4-thiết-kế) |
| Bỏ AI đi có được không? | Chưa chạy B0/B2 nên chưa có bằng chứng so hơn rules. Demo cho thấy quyết định phân nhu cầu có model thật và có hai lỗi đã phân tích; không tuyên bố AI thắng baseline chưa chạy |
| Lỗi nguy hiểm nhất và cách chặn? | Sai nguồn/đơn/quyền hoặc chọn sai nhu cầu. Chỉ rõ owner check, tập hướng, renderer, nháp; B23 là ví dụ action hợp lệ nhưng sai ý khách |
| Vì sao 24/24 không chứng minh hết lỗi? | Bộ nhỏ, lượt 2 dùng lại bộ phân tích lượt 1, chưa held-out/chấm chéo. Xem giới hạn ở báo cáo |
| Chi phí/task tính thế nào? | Chi phí API trung bình/phiên chia tỷ lệ đạt thật cùng model; $0 là phí API local, không phải tổng vận hành |
| Phần mình làm là gì? | Nêu đúng file/commit/thao tác bản thân đã thực hiện. Mẫu câu trả lời không thay được đóng góp và hiểu biết thực tế |

Những ô trên là việc cần tập; chưa tích hoàn thành hoặc khẳng định thành viên đã trả lời được khi chưa có buổi tập.
