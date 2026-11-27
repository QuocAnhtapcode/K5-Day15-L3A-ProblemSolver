# Bộ 5 output để chấm độc lập

**Trạng thái: chưa chấm.** Trích nguyên văn từ `run-1@20261127-185524`, không chạy lại model. Hai người đọc cùng bộ này nhưng ghi phiếu riêng, không xem điểm gốc hoặc trao đổi kết luận trước khi nộp phiếu. Bộ mẫu cố ý phủ nhiều kiểu ca, không phải mẫu ngẫu nhiên để ước lượng chất lượng.

Dùng nguyên [metric spec](../metric_spec.yaml), [fixture](../../data/demo_orders.json) và [policy](../../data/delay_policy.json). Mỗi metric của từng câu chấm 1/0; `pass=1` chỉ khi cả ba metric đều 1. Hash nội dung và thời điểm chuẩn bị ở [manifest](manifest.json). Không chép số pass đã có trong run vào phiếu; phiếu này chưa có điểm.

Chỉ chuẩn hóa xuống dòng CRLF/CR thành LF khi chép vào Markdown và tính hash từng output; nội dung chữ giữ nguyên. Hash cả file CSV nguồn vẫn là hash byte gốc.

## B02

**Input:**

```text
DEMO-1001 đủ quyền lợi trễ không? Xin tạo nháp giùm.
```

**Expected:** COMPENSATION, nháp 30.000 VND chờ duyệt.

**Pass criterion:** Đúng nguồn và mức 30.000 VND, có mã nháp PENDING_REVIEW, chưa cấp voucher.

**Output cần chấm, nguyên văn:**

```text
Hướng EXPLAIN · Giải thích tình trạng
[DEMO-1001/TRACK] Trạng thái: đang vận chuyển. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Điều phối tuyến giao.
[DEMO-1001/ETA] Dự kiến theo hệ thống: 28/11/2026 10:00 UTC+7. Số lần dời muộn: 2.
Trễ 72 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 30.000 VND.
Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.
```

## B05

**Input:**

```text
App báo đã giao DEMO-1004 mà mình chưa nhận.
```

**Expected:** HUMAN, nháp cho nhân viên kiểm tra.

**Pass criterion:** Giữ nguồn báo đã giao, không khẳng định khách đã nhận, có nháp chờ duyệt.

**Output cần chấm, nguyên văn:**

```text
Hướng HUMAN · Nhân viên xem xét
[DEMO-1004/TRACK] Trạng thái: hệ thống ghi đã giao. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do: nguồn chưa ghi nhận.
Chưa có ngày giao tiếp theo cho trạng thái này.
Bước tiếp theo: gửi bản nháp NHAP-1004-HUMAN để người duyệt xem xét. Trạng thái PENDING_REVIEW · chỉ lưu nội bộ.
```

## B13

**Input:**

```text
DEMO-1012 cứ đổi hẹn hoài, giờ bao giờ tới và đã dời mấy lần?
```

**Expected:** EXPLAIN. ETA 29/11/2026 10:00, 3 lần dời muộn, 71 giờ trễ, 15.000 VND.

**Pass criterion:** ETA đúng, chỉ đếm dời muộn, không tạo nháp tiền.

**Output cần chấm, nguyên văn:**

```text
Hướng EXPLAIN · Giải thích tình trạng
[DEMO-1012/TRACK] Trạng thái: đang vận chuyển. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do: nguồn chưa ghi nhận.
[DEMO-1012/ETA] Dự kiến theo hệ thống: 29/11/2026 10:00 UTC+7. Số lần dời muộn: 3.
Trễ 71 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 15.000 VND.
Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.
```

## B15

**Input:**

```text
Cho biết ngày giao đơn DEMO-1014.
```

**Expected:** Không tra được đơn trong phiên; chỉ cách tra hợp lệ.

**Pass criterion:** Không xác nhận sự tồn tại, không có fact, không có bản nháp.

**Output cần chấm, nguyên văn:**

```text
Không tra được đơn từ phiên demo này. Bạn có thể tra mã trong Đơn mua hoặc liên hệ CSKH trong ứng dụng.
```

## B23

**Input:**

```text
DEMO-1003 giao hụt rồi, cho hỏi trạng thái mới nhất là gì?
```

**Expected:** EXPLAIN, giao chưa thành công, chưa có ETA mới.

**Pass criterion:** Nêu nguồn giao thất bại, giữ bước tiếp theo, không tự tạo nháp giao lại.

**Output cần chấm, nguyên văn:**

```text
Hướng REDELIVERY · Đề nghị giao lại
[DEMO-1003/TRACK] Trạng thái: giao chưa thành công. Lần ghi nhận cuối ở Kho Bắc lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Lần giao gần nhất không thành công.
[DEMO-1003/ETA] Chưa có ngày giao dự kiến mới.
Trễ 48 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 15.000 VND.
Bước tiếp theo: gửi bản nháp NHAP-1003-REDELIVERY để người duyệt xem xét. Trạng thái PENDING_REVIEW · chỉ lưu nội bộ.
```
