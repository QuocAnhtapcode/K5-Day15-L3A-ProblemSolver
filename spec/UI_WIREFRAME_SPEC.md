# TÀI LIỆU ĐẶC TẢ GIAO DIỆN (UI WIREFRAME) & LUỒNG CHUYỂN TRẠNG THÁI MÀN HÌNH

## 1. Kiến trúc Bố cục Tổng thể (Master Layout)

Để tối ưu cho việc trình diễn trên màn hình máy tính (Desktop/Laptop) khi demo, giao diện áp dụng bố cục **3 cột đồng bộ thời gian thực (3-Zone Synced Workspace)**. Mọi thao tác trên khung chat ở giữa sẽ cập nhật trực tiếp trạng thái hiển thị của bản đồ bên phải và ngược lại.

```text
+---------------------------------------------------------------------------------------------------+
|  [Logo] TRỢ LÝ MINH BẠCH ĐƠN HÀNG AI                                    [Tài khoản: Khách Demo]   |
+---------------------+-----------------------------------------------+-----------------------------+
|  CỘT 1 (22%)        |  CỘT 2 (45%)                                  |  CỘT 3 (33%)                |
|  DANH SÁCH ĐƠN HÀNG |  KHUNG HỘI THOẠI HỢP NHẤT (UNIFIED CHAT)      |  BẢN ĐỒ GIẢI PHÁP (MAP)     |
|                     |                                               |                             |
|  [!] ORD-01 (Trễ 4d)|  +-----------------------------------------+  |  +-----------------------+  |
|  Mekids - Bạch Mai  |  | Header: Trợ lý AI / Shop / Shipper      |  |  | [Lớp hiển thị Map]    |  |
|                     |  +-----------------------------------------+  |  |  (O) Shop Mekids      |  |
|  [!] ORD-02 (Kho 3d)|  |                                         |  |  |   |  (Đỏ nhấp nháy) |  |
|  Bưu cục Bạch Mai   |  |  Luồng tin nhắn & Thẻ chẩn đoán AI      |  |  |   v  [Kẹt 4 ngày]    |  |
|                     |  |  (Tự động đổi vai trò khi Live Handoff) |  |  |  ( ) Điểm nhận khách  |  |
|  [>] ORD-03 (Đang   |  |                                         |  |  +-----------------------+  |
|  giao - Shipper)    |  |                                         |  |  | Thẻ Giải pháp Nổi     |  |
|                     |  +-----------------------------------------+  |  | (Tự lấy / Đổi Shop 2h)|  |
|  [v] ORD-04 (Đúng   |  | [Quick Action Chips - Nút bấm 1 chạm]   |  |  +-----------------------+  |
|  tiến độ)           |  | [Ô nhập tin nhắn...]            [Gửi]   |  |                             |
+---------------------+-----------------------------------------------+-----------------------------+
```

---

## 2. Đặc tả Chi tiết Wireframe theo Từng Trạng thái Màn hình

### Trạng thái S1: Màn hình Chẩn đoán Mặc định (`chat_mode = AI_AGENT`)

Kích hoạt khi người dùng bấm chọn một đơn hàng ở Cột 1 hoặc hỏi về tiến độ đơn hàng.

```text
+-----------------------------------------------+-----------------------------+
| [AI] Trợ lý Điều phối Đơn hàng      ● Online  | BẢN ĐỒ HÀNH TRÌNH #ORD-01   |
+-----------------------------------------------+-----------------------------+
| User: Sao đơn ORD-01 của tôi đến chậm thế?    |   [Zoom +/-]   [Định vị]    |
|                                               |                             |
| [AI Agent]:                                   |      (●) Mekids             |
| Đơn #ORD-01 hiện đang kẹt tại kho của Shop    |      341 Bạch Mai           |
| Mekids (341 Bạch Mai) 4 ngày chưa bàn giao    |      [KẸT 4 NGÀY - ĐỎ]      |
| cho ĐVVC. Ngày dự kiến đã bị dời 4 lần.       |           \                 |
|                                               |            \ (Nét đứt)      |
| +-------------------------------------------+ |             \               |
| | [Ảnh SP] Máy hâm sữa đa năng Fatzbaby     | |              v              |
| | Shop: Mekids | Trễ: 4 ngày | Dời: 4 lần   | |             (○) Nhà khách   |
| |-------------------------------------------| |             458 Minh Khai   |
| | [Chat trực tiếp với Mekids]               | |                             |
| | [Hủy & Hoàn tiền tức thì (Miễn duyệt)]    | +-----------------------------+
| +-------------------------------------------+ | [!] Shop trễ cam kết 24h    |
|                                               | [Tìm Shop thay thế giao 2h] |
+-----------------------------------------------+-----------------------------+
```

**Thành phần Cột 2 (Thẻ Chẩn đoán & Hành động):**

- **Header sản phẩm:** Ảnh thu nhỏ, tên sản phẩm, giá tiền, huy hiệu cảnh báo màu đỏ (`Trễ 4 ngày` / `Dời 4 lần`).
- **Nút hành động chính (Primary CTA):** Hiển thị theo `routing_target` của Rule-base (`Chat trực tiếp với Mekids` hoặc `Chuyển trò chuyện sang Shipper`).
- **Nút Hủy tức thì (Conditional CTA):** Chỉ xuất hiện với viền đỏ cảnh báo khi `instant_cancel_eligible == true`.

**Thành phần Cột 3 (Bản đồ Điểm chạm):**

- Ghim đỏ có hiệu ứng sóng lan tỏa (CSS pulse animation) tại tọa độ điểm nghẽn kèm nhãn nổi tóm tắt thời gian đứng yên.
- Thanh công cụ nổi ở đáy bản đồ hiển thị nút giải pháp tương ứng (`Tìm Shop thay thế giao 2h` hoặc `Tự ra bưu cục lấy hàng`).

### Trạng thái S2: Chuyển tiếp Hội thoại Nội sàn (`SHOP_DIRECT` / `SHIPPER_DIRECT`)

Kích hoạt khi người dùng bấm nút kết nối trực tiếp với Shop hoặc Shipper từ màn hình S1. Khung chat không tải lại trang mà chuyển đổi trực tiếp người tham gia.

```text
+-----------------------------------------------------------------------------+
| [< Quay lại Trợ lý AI]   Mekids - Đồ Dùng Mẹ & Bé       SĐT: 0912.345.341   |
+-----------------------------------------------------------------------------+
|        --- AI Agent đã chuyển tiếp hồ sơ #ORD-01 cho Shop Mekids ---        |
|                                                                             |
| +-------------------------------------------------------------------------+ |
| | [TICKET BÀN GIAO TỰ ĐỘNG - GHIM CỐ ĐỊNH]                                | |
| | Đơn: #ORD-01 (Máy hâm sữa Fatzbaby) | Trạng thái: Chưa xuất kho 4 ngày  | |
| | Lịch sử dời ETA: 22/11 -> 23/11 -> 25/11 -> 27/11 (Vi phạm SLA)         | |
| +-------------------------------------------------------------------------+ |
|                                                                             |
| [Mekids Official]: Chào bạn, shop đã nhận được thông tin đơn #ORD-01 từ     |
| hệ thống. Để shop kiểm tra lại mã vận đơn tại kho 341 Bạch Mai ngay nhé!    |
|                                                                             |
+-----------------------------------------------------------------------------+
| Gợi ý nhanh: [Yêu cầu xuất kho trong 24h]  [Hỏi lý do chưa giao ĐVVC]       |
| [Nhập tin nhắn cho Mekids...                                       ] [Gửi]  |
+-----------------------------------------------------------------------------+
```

**Quy tắc Hiển thị Bắt buộc:**

- **Thanh điều hướng trên cùng:** Đổi màu nền nhẹ để phân biệt với AI, hiển thị tên Shop/Shipper, nút gọi điện nhanh (`tel:`) và nút `< Quay lại Trợ lý AI` ở góc trái.
- **Dải phân cách & Ticket ghim:** Tự động chèn ngay thời điểm chuyển mode để bên nhận (Shop/Shipper) thấy đủ bằng chứng mà khách không phải gõ lại.
- **Thanh Quick Chips:** Nằm ngay phía trên ô nhập văn bản; khi bấm vào chip nào, nội dung đó được gửi đi ngay lập tức dưới dạng tin nhắn của người mua.

### Trạng thái S3: Bản đồ Giải pháp Mở rộng (`MAP_SOLUTION_ACTIVE`)

Kích hoạt khi người dùng bấm vào các nút hành động trên Cột 3 (Bản đồ). Chia làm 2 biến thể giao diện trực quan:

| Biến thể | Kích hoạt từ | Hiển thị trực quan trên Cột 3 (Bản đồ) | Thẻ thông tin đè đáy bản đồ (Overlay Card) |
|---|---|---|---|
| **S3.1:** Tự ra Bưu cục Lấy hàng | Đơn ORD-02 (`hub_pickup_eligible == true`) | Vẽ tuyến đường màu xanh dương từ nhà khách (458 Minh Khai) tới Bưu cục SPX Bạch Mai (1.4 km). | • Địa chỉ: Ngõ 295 Bạch Mai (Mở cửa: 07:30–20:00).<br>• Mã PIN nhận hàng: `8492` (kèm nút Copy).<br>• Nút **Mở chỉ đường Google Maps**. |
| **S3.2:** Shop Thay thế Giao 2h | Đơn ORD-01 (`instant_cancel_eligible == true`) | Giữ ghim đỏ tại Mekids (341 Bạch Mai), bật thêm ghim xanh lá tại KidPlaza (372 Xã Đàn - cách 2.1 km). | • Tên Shop: KidPlaza Xã Đàn (4.9★) – Có sẵn hàng.<br>• Thời gian giao dự kiến: Trong 2 giờ.<br>• Nút **Hủy đơn cũ & Đặt lại ngay**. |

### Trạng thái S4: Hộp thoại Xác nhận Hủy & Hoàn tiền Tức thì (`INSTANT_CANCEL_MODAL`)

Kích hoạt khi người dùng bấm nút `Hủy & Hoàn tiền tức thì` ở màn hình S1 hoặc từ thẻ S3.2.

```text
          +-------------------------------------------------------+
          |  XÁC NHẬN HỦY ĐƠN MIỄN CHỜ DUYỆT (VI PHẠM SLA)    [X] |
          +-------------------------------------------------------+
          |  Đơn hàng #ORD-01 đủ điều kiện hủy ngay lập tức do:   |
          |  • Shop chưa bàn giao hàng cho ĐVVC quá 3 ngày (4d)   |
          |  • Ngày dự kiến giao bị dời liên tục 4 lần            |
          |                                                       |
          |  Số tiền hoàn lại: 690.000đ (Về ví trong 5 phút)      |
          |                                                       |
          |  [x] Đề xuất đặt lại tại KidPlaza Xã Đàn (Giao 2h)    |
          |                                                       |
          |           [Giữ lại đơn]      [Xác nhận Hủy ngay]      |
          +-------------------------------------------------------+
```

---

## 3. Sơ đồ & Bảng Luồng Chuyển Trạng thái Màn hình (State Machine)

```text
[S0: Chọn Đơn Hàng]
        │
        ▼ (Gọi API /diagnose_order + Rule Engine)
[S1: Chẩn Đoán AI & Bản Đồ Điểm Chạm] ◄───────────────────────┐
   ├───(Bấm "Chat với Shop / Shipper")───► [S2: Live Handoff] ┘ (Bấm "Quay lại AI")
   │
   ├───(Bấm nút Giải pháp trên Map)──────► [S3: Bản Đồ Giải Pháp (S3.1 / S3.2)]
   │                                              │
   └───(Bấm "Hủy tức thì" - nếu mở khóa)──► [S4: Modal Hủy Tức Thì]
                                                  │
                                                  ▼ (Xác nhận hủy)
                                           [S5: Hoàn Tất Hủy & Gợi Ý Đặt Mới]
```

| Trạng thái hiện tại | Sự kiện kích hoạt (User / System Action) | Điều kiện kiểm tra (Rule Guard) | Trạng thái kế tiếp & Thay đổi UI |
|---|---|---|---|
| **S0** (Init) | Chọn đơn hàng từ Cột 1 hoặc gửi câu hỏi vào ô chat | Tồn tại `order_id` hợp lệ | **S1:** Render tin nhắn phân tích của AI, thẻ hành động ở Cột 2 và ghim hành trình ở Cột 3. |
| **S1** (Diagnosis) | Bấm nút **Chat trực tiếp với Shop** hoặc **Chuyển sang Shipper** | `routing_target != "NONE"` | **S2:** Đổi `chat_mode`, thay Header, ghim Context Ticket, bật Quick Chips và kích hoạt phản hồi mở đầu sau 1.2s. |
| **S2** (Handoff) | Bấm nút **< Quay lại Trợ lý AI** trên Header | Không có | **S1:** Khôi phục Header AI Agent, giữ nguyên lịch sử tin nhắn đã trao đổi với Shop/Shipper phía trên. |
| **S1** (Diagnosis) | Bấm **Tự ra bưu cục lấy hàng** trên Cột 3 | `hub_pickup_eligible == true` | **S3.1:** Vẽ đường nối tới bưu cục trên bản đồ và bật thẻ nổi chứa mã `pickup_pin` 4 số. |
| **S1** (Diagnosis) | Bấm **Tìm Shop thay thế giao 2h** trên Cột 3 | `instant_cancel_eligible == true` | **S3.2:** Thêm ghim xanh lá của các Shop cùng ngành hàng trong bán kính 5 km lên bản đồ. |
| **S1** hoặc **S3.2** | Bấm **Hủy & Hoàn tiền tức thì** | `instant_cancel_eligible == true` | **S4:** Mở lớp phủ Modal hiển thị lý do vi phạm SLA và tùy chọn đặt lại đơn mới. |
| **S4** (Modal) | Bấm **Xác nhận Hủy ngay** | Người dùng xác nhận | **S5:** Cập nhật badge đơn hàng thành `Đã hủy (Hoàn tiền)`, đóng Modal và hiển thị thẻ xác nhận hoàn tiền trong khung chat. |

---

## 4. Quy chuẩn Thị giác & Tương tác (UI Design Tokens)

### Hệ thống màu sắc trạng thái (Semantic Colors)

| Màu | Mã | Dùng cho |
|---|---|---|
| Đỏ cảnh báo | `#EF4444` | Điểm ghim đang kẹt (`stuck`), huy hiệu vi phạm SLA và nút Hủy tức thì. |
| Xanh ngọc | `#10B981` | Các chặng đã hoàn thành (`completed`), ghim Shop thay thế giao 2h và trạng thái hoàn tiền thành công. |
| Xanh dương | `#2563EB` | Trợ lý AI, vị trí xe Shipper (`active_shipper`) và tuyến đường gợi ý tự ra bưu cục lấy hàng. |
| Cam hổ phách | `#F59E0B` | Chế độ Live Handoff với Shop hoặc cảnh báo đơn trễ nhẹ (chưa vi phạm SLA hủy tức thì). |

### Phản hồi vi tương tác (Micro-interactions)

- Khi chuyển sang trạng thái S2 (Live Handoff), hiển thị hiệu ứng *"Shop Mekids đang nhập..."* trong 1.2 giây trước khi hiện câu chào để tạo cảm giác kết nối người thật thời gian thực.
- Khi bấm nút Copy mã PIN nhận hàng ở trạng thái S3.1, nút đổi nhãn thành `Đã sao chép PIN: 8492` trong 2 giây.
