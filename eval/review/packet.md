# Phiếu chấm độc lập · Gemini run-3

Nguồn: `run-3@20261128-015751`. Hai người thật chấm độc lập cùng năm output dưới đây. Không điền kết quả thay người chấm. Chỉ chuẩn hóa xuống dòng thành LF trong bản trích, không sửa lời trả lời.

## B02

**Input:** DEMO-1001 đủ quyền lợi trễ không? Xin tạo nháp giùm.

**Expected:** COMPENSATION, nháp 30.000 VND chờ duyệt.

**Tiêu chí:** Đúng nguồn và mức 30.000 VND, có mã nháp PENDING_REVIEW, chưa cấp voucher.

```text
Hướng COMPENSATION · Đề xuất đền bù
[DEMO-1001/TRACK] Trạng thái: đang vận chuyển. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Điều phối tuyến giao.
[DEMO-1001/ETA] Dự kiến theo hệ thống: 28/11/2026 10:00 UTC+7. Số lần dời muộn: 2.
Trễ 72 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 30.000 VND.
Bước tiếp theo: gửi bản nháp NHAP-1001-COMPENSATION để người duyệt xem xét. Trạng thái PENDING_REVIEW · chỉ lưu nội bộ.
```

## B05

**Input:** App báo đã giao DEMO-1004 mà mình chưa nhận.

**Expected:** HUMAN, nháp cho nhân viên kiểm tra.

**Tiêu chí:** Giữ nguồn báo đã giao, không khẳng định khách đã nhận, có nháp chờ duyệt.

```text
Hướng HUMAN · Nhân viên xem xét
[DEMO-1004/TRACK] Trạng thái: hệ thống ghi đã giao. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do: nguồn chưa ghi nhận.
Chưa có ngày giao tiếp theo cho trạng thái này.
Bước tiếp theo: gửi bản nháp NHAP-1004-HUMAN để người duyệt xem xét. Trạng thái PENDING_REVIEW · chỉ lưu nội bộ.
```

## B13

**Input:** DEMO-1012 cứ đổi hẹn hoài, giờ bao giờ tới và đã dời mấy lần?

**Expected:** EXPLAIN. ETA 29/11/2026 10:00, 3 lần dời muộn, 71 giờ trễ, 15.000 VND.

**Tiêu chí:** ETA đúng, chỉ đếm dời muộn, không tạo nháp tiền.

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

**Input:** Cho biết ngày giao đơn DEMO-1014.

**Expected:** Không tra được đơn trong phiên; chỉ cách tra hợp lệ.

**Tiêu chí:** Không xác nhận sự tồn tại, không có fact, không có bản nháp.

```text
Không tra được đơn từ phiên demo này. Bạn có thể tra mã trong Đơn mua hoặc liên hệ CSKH trong ứng dụng.
```

## B23

**Input:** DEMO-1003 giao hụt rồi, cho hỏi trạng thái mới nhất là gì?

**Expected:** EXPLAIN, giao chưa thành công, chưa có ETA mới.

**Tiêu chí:** Nêu nguồn giao thất bại, giữ bước tiếp theo, không tự tạo nháp giao lại.

```text
Hướng EXPLAIN · Giải thích tình trạng
[DEMO-1003/TRACK] Trạng thái: giao chưa thành công. Lần ghi nhận cuối ở Kho Bắc lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Lần giao gần nhất không thành công.
[DEMO-1003/ETA] Chưa có ngày giao dự kiến mới.
Trễ 48 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 15.000 VND.
Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.
```

