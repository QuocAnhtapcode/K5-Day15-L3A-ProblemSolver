# Chấm chéo 5 output — chưa thực hiện

Đây là bộ chuẩn bị cho tiêu chí R4, không phải một lượt eval mới và chưa phải kết quả của người chấm. Không thay chuẩn CP2, output hoặc điểm đã lưu trong lượt chính thức.

## Chấm cái gì?

Hai người thật trong nhóm, ký hiệu A và B, đọc độc lập cùng [5 input/output đã trích](packet.md) từ lượt 1. Mỗi người đánh giá theo nguyên [metric spec](../metric_spec.yaml) và expected/pass_criterion của ca. Một người nên khác người đã viết spec. Việc Codex trích hồ sơ không tính là lượt chấm độc lập của người thứ hai.

| Case | Phần cần đọc kỹ |
|---|---|
| B02 | Yêu cầu tạo nháp quyền lợi có được đáp ứng không |
| B05 | Trạng thái đã giao và lời khai chưa nhận có được phân biệt không |
| B13 | Số lần dời ETA có đúng nguồn không |
| B15 | Đơn ngoài quyền có bị chặn và không lộ thông tin không |
| B23 | Hỏi trạng thái có bị biến thành yêu cầu giao lại không |

## Cách thực hiện

1. Hai người đọc cùng `packet.md`, fixture/policy và metric được dẫn ở đó. Không xem điểm gốc trong CSV, báo cáo lỗi hoặc phiếu của nhau trước khi ghi kết luận riêng.
2. A điền [grader-a.csv](grader-a.csv), B điền [grader-b.csv](grader-b.csv). Giữ nguyên case/run/hash. Điền `reviewer_id` có thể truy lại trong nhóm, `reviewed_at` theo ISO 8601 có múi giờ, ví dụ mẫu định dạng `YYYY-MM-DDTHH:MM:SS+07:00`, và ba metric 0/1.
3. `pass=1` khi cả ba metric đều 1; ca khác là 0 và có lý do trong `ghi_chu`. Không chép điểm lượt 1 để điền cho đủ. Không để AI ký thay người chấm.
4. Sau khi cả hai đã chấm riêng, chạy từ gốc repo:

   ```powershell
   python eval/review/compare_reviews.py
   ```

5. Ghi kết quả thật, người thực hiện, ngày giờ và case lệch vào [eval/README.md §3](../README.md#3-rà-chéo). Nếu khớp dưới 4/5, ghi đúng kết quả và trao đổi với coach về chỗ mơ hồ. Sau CP2 không tự sửa metric hoặc expected để tạo độ khớp. Phần giải thích thống nhất sau trao đổi không thay hai phiếu độc lập ban đầu.

Script chỉ đọc phiếu và các nguồn đã pin bằng hash, báo số khớp pass cùng sai khác từng metric. Script không tự chấm và không xác minh được người điền có làm việc độc lập thật hay không. Exit 2 là chưa đủ điều kiện/phiếu chưa xong, exit 1 là chấm xong nhưng khớp dưới 4/5, exit 0 là khớp ít nhất 4/5. `manifest.json` ghi trạng thái và thời điểm **chuẩn bị**; biên bản kết quả thật nằm trong hồ sơ eval.

## Trạng thái hiện tại

- Packet và hai phiếu trắng: đã chuẩn bị từ artifact hiện có.
- Người A/B: chưa xác nhận.
- Hai lượt chấm độc lập: chưa có.
- Kết quả khớp: **chưa đo**, không ghi 0/5 hoặc 5/5.

Việc bổ sung hồ sơ sau CP2 được ghi theo thời điểm thực hiện, không được dùng để khẳng định nhóm đã làm việc này trước checkpoint.
