# TÀI LIỆU ĐẶC TẢ CHỨC NĂNG (FSD)

**Hệ thống:** Trợ lý AI Minh bạch Đơn hàng & Điều phối Kết nối Nội sàn

**Phạm vi:** Giải quyết cụm vấn đề "Chờ mà không biết" (trượt ngày dự kiến giao liên tục và tracking đứng yên tại điểm trung chuyển).

---

## 1. Danh sách Chức năng & Phân quyền Tác nhân

| Mã CN | Tên chức năng | Tác nhân kích hoạt | Mục tiêu nghiệp vụ cốt lõi |
|---|---|---|---|
| F01 | Chẩn đoán Minh bạch Đơn hàng | Người mua / AI Agent | Đọc lịch sử tracking ẩn và lịch sử trượt hẹn (ETA) để giải thích đúng nguyên nhân trễ và xác định bên chịu trách nhiệm. |
| F02 | Bản đồ Điểm chạm & Giải pháp | Hệ thống (Frontend Map) | Trực quan hóa vị trí hàng đang kẹt và cung cấp giải pháp thoát kẹt theo khoảng cách địa lý (tự ra bưu cục lấy hoặc đổi shop hỏa tốc). |
| F03 | Điều phối Kết nối Nội sàn (Live Handoff) | Người mua | Chuyển đổi ngữ cảnh khung chat trực tiếp sang Shop hoặc Shipper kèm thẻ tóm tắt sự cố và nút chọn nhanh 1 chạm. |
| F04 | Hủy đơn & Hoàn tiền Tức thì | Người mua | Cho phép hủy đơn không cần chờ Shop duyệt khi hệ thống xác nhận vi phạm cam kết giao hàng (SLA). |

---

## 2. Đặc tả Chi tiết Các Chức năng

### F01. Chẩn đoán Minh bạch Đơn hàng (Order Transparency & Diagnosis)

**Điều kiện kích hoạt:** Người mua chọn một đơn hàng hoặc nhập câu hỏi về tiến độ giao hàng (ví dụ: *"Sao đơn ORD-01 của tôi đến chậm thế?"*).

**Luồng xử lý nghiệp vụ:**

1. AI Agent gọi công cụ `get_order_diagnosis(order_id)` để truy xuất dữ liệu từ bảng `orders`, `eta_history` và `tracking_logs`.
2. Hệ thống tính toán các chỉ số thực tế:
   - **Số lần dời lịch (`delay_count`):** Tổng số bản ghi trong `eta_history` trừ đi 1.
   - **Thời gian đứng yên (`stuck_days`):** Khoảng thời gian từ mốc `timestamp` của bản ghi tracking gần nhất đến thời điểm hiện tại.
   - **Nguyên nhân gốc (`root_cause`):** Phân loại thành 3 nhóm:
     - `SHOP_DELAY_HANDOVER`: Shop chưa giao ĐVVC.
     - `LOCAL_HUB_BACKLOG`: Kẹt tại bưu cục phát.
     - `IN_TRANSIT_DRIVER`: Shipper đang đi giao.
   - **Cờ vi phạm SLA (`sla_breached`):** Gán giá trị `true` nếu `delay_count` từ 3 lần trở lên hoặc `stuck_days` từ 3 ngày trở lên do lỗi của Shop/ĐVVC.

**Đầu ra hiển thị:**

- Thẻ thông tin sản phẩm, mã đơn, và trạng thái thực tế (thay vì hiển thị chung chung "Đang vận chuyển").
- Câu trả lời thẳng thắn của AI nêu rõ: hàng đang nằm ở đâu, đứng yên bao lâu, đã dời ngày mấy lần và ai đang nắm quyền xử lý.

### F02. Bản đồ Điểm chạm & Giải pháp Thoát kẹt (Actionable Map Point)

Hệ thống render bản đồ tương tác ngay trong luồng hội thoại dựa trên mảng `route_points` của đơn hàng.

**Quy tắc hiển thị điểm ghim (Markers):**

| Ký hiệu | Trạng thái | Ý nghĩa |
|---|---|---|
| Ghim Xanh lá | `completed` | Các điểm shop/kho hàng đã đi qua. |
| Ghim Đỏ nhấp nháy | `stuck` | Điểm hàng đang bị kẹt (ví dụ: Cửa hàng Mekids - 341 Bạch Mai hoặc Bưu cục SPX Bạch Mai). |
| Icon Xe máy | `active_shipper` | Vị trí hiện tại của Shipper trên tuyến đường giao. |
| Ghim Xám | `pending` | Địa chỉ nhận hàng của người mua. |

**Hai tính năng giải pháp tích hợp trực tiếp trên bản đồ:**

| Chức năng con | Điều kiện kích hoạt | Hành vi hệ thống & Đầu ra |
|---|---|---|
| **F02.1.** Tự ra bưu cục lấy hàng | Điểm `stuck` hiện tại là Bưu cục (HUB) **VÀ** khoảng cách từ bưu cục tới địa chỉ khách nhỏ hơn 3.0 km. | • Hiển thị nút **Tự ra bưu cục lấy hàng** trên bản đồ.<br>• Khi bấm: Vẽ tuyến đường ngắn nhất từ nhà khách tới bưu cục, hiển thị địa chỉ bưu cục, giờ mở cửa và cấp Mã nhận hàng PIN 4 số (ví dụ: `8492`) để khách đọc cho nhân viên kho. |
| **F02.2.** Tìm Shop thay thế giao 2h | `sla_breached == true` do lỗi Shop ngâm hàng (`SHOP_DELAY_HANDOVER`). | • Hiển thị nút **Tìm Shop thay thế giao 2h** trên bản đồ.<br>• Khi bấm: Bật thêm các ghim xanh lá của những Shop cùng ngành hàng trong bán kính 5 km có hỗ trợ giao hỏa tốc (ví dụ: đơn của Mekids - 341 Bạch Mai bị kẹt sẽ gợi ý KidPlaza - 372 Xã Đàn) kèm nút **Đặt lại ngay**. |

### F03. Điều phối Kết nối & Chuyển tiếp Hội thoại Nội sàn (Smart In-App Handoff)

Thay vì điều hướng người dùng ra ứng dụng bên ngoài, hệ thống giữ nguyên khung chat và chuyển đổi tác nhân tham gia trực tiếp.

**Ma trận định tuyến đầu mối:**

| Điều kiện | Đầu mối kết nối |
|---|---|
| `root_cause == "SHOP_DELAY_HANDOVER"` | **Cửa hàng (Shop)** (ví dụ: Mekids - Đồ Dùng Mẹ & Bé). |
| `root_cause` thuộc nhóm kho/vận chuyển | **Shipper / Bưu cục** (hiển thị kèm Số điện thoại Shipper và nút gọi nhanh `tel:`). |

**Luồng chuyển đổi trạng thái (Live Handoff Flow):**

1. Người mua bấm nút **Chat trực tiếp với [Tên Shop / Tên Shipper]**.
2. Hệ thống chuyển trạng thái khung chat từ `AI_AGENT` sang `SHOP_DIRECT` hoặc `SHIPPER_DIRECT`.
3. **Bàn giao ngữ cảnh tự động (Context Ticket):** Hệ thống chèn một dải phân cách thông báo và ghim thẻ tóm tắt lên đầu khung chat (ví dụ: *"Mã đơn #ORD-01 | Trễ 4 ngày chưa xuất kho | Dời hẹn 4 lần"*), giúp Shop/Shipper nắm thông tin ngay mà khách không cần giải thích lại.
4. **Nút phản hồi nhanh (Quick Action Chips):** Hiển thị sẵn các lựa chọn 1 chạm phía trên ô nhập liệu:

| Đối tượng chat | Lựa chọn 1 chạm |
|---|---|
| Shop | `Yêu cầu xuất kho trong 24h`, `Hỏi lý do chưa giao ĐVVC`, `Xác nhận tình trạng tồn kho` |
| Shipper | `Hẹn giao sau 17h`, `Gửi lễ tân / bảo vệ`, `Gửi lại định vị chính xác` |

5. **Quay lại AI:** Người dùng có thể bấm nút **Quay lại Trợ lý AI** trên thanh tiêu đề bất kỳ lúc nào để tiếp tục dùng các công cụ khác.

### F04. Hủy đơn & Hoàn tiền Tức thì (SLA-Breached Instant Cancel)

**Điều kiện hiển thị:** Chỉ mở khóa khi `instant_cancel_eligible == true` (đơn đã dời lịch từ 3 lần trở lên hoặc Shop không giao hàng cho ĐVVC quá 3 ngày).

**Luồng xử lý:**

1. Người mua bấm nút **Hủy & Hoàn tiền tức thì (Miễn chờ duyệt)** trên thẻ hành động của AI.
2. Hệ thống hiển thị hộp thoại xác nhận nêu rõ lý do hợp lệ (*"Đơn hàng đã vi phạm cam kết thời gian giao hàng 4 lần"*).
3. Khi khách xác nhận, hệ thống gọi `cancel_order_instant(order_id)`, cập nhật trạng thái đơn sang `CANCELLED_BY_SLA` ngay lập tức (bỏ qua bước chờ Shop phê duyệt 24–48h) và mở gợi ý đặt lại từ Shop thay thế trên bản đồ (F02.2).

---

## 3. Đặc tả Giao tiếp Dữ liệu (Tool / API Contract)

| Tên hàm / Endpoint | Tham số đầu vào | Dữ liệu trả về (Payload) |
|---|---|---|
| `diagnose_order` | `order_id` (string) | Thông tin sản phẩm, `diagnosis` (`summary`, `delay_count`, `stuck_days`, `sla_breached`), `route_points`, `routing_actions`. |
| `initiate_handoff` | `order_id`, `target_type` (`SHOP`/`SHIPPER`) | Cập nhật `chat_session_mode`, trả về `context_ticket`, danh sách `quick_chips` và hồ sơ người nhận (`shop` hoặc `shipper`). |
| `generate_hub_pickup` | `order_id`, `hub_id` | Trả về `pickup_pin` (4 chữ số), tọa độ bưu cục, khoảng cách và khung giờ làm việc. |
| `execute_instant_cancel` | `order_id`, `reason_code` | Trả về trạng thái `CANCELLED_BY_SLA`, thời gian hoàn tiền dự kiến và danh sách `alternative_shops`. |

---

## 4. Bảng Xử lý Các Trường hợp Ngoại lệ (Edge Cases)

| Tình huống ngoại lệ | Cách hệ thống xử lý |
|---|---|
| Đơn hàng vẫn đang giao đúng hẹn (`delay_count == 0`, `stuck_days == 0`) | AI thông báo đơn đang đi đúng tiến độ dự kiến, hiển thị bản đồ vị trí hiện tại nhưng **ẩn nút Hủy tức thì** và không khuyến khích làm phiền Shop/Shipper. |
| Người dùng hỏi chung chung không kèm mã đơn | AI tự động truy xuất danh sách các đơn đang hoạt động của tài khoản, ưu tiên hiển thị đơn có `sla_breached == true` hoặc `stuck_days` cao nhất để khách chọn. |
| Kẹt tại bưu cục nhưng khoảng cách từ 3.0 km trở lên | Hệ thống **ẩn tính năng F02.1** (Tự ra bưu cục lấy hàng) để tránh trải nghiệm bất tiện cho khách, chỉ giữ lại kênh chat/gọi điện với bưu cục và Shipper. |
| Đơn hàng kẹt tại Shop dưới 3 ngày | Cho phép chat nội sàn với Shop (F03) để hối giao hàng, nhưng **khóa nút Hủy tức thì (F04)** nhằm bảo vệ quyền lợi người bán trong thời gian chuẩn bị hàng tiêu chuẩn. |
