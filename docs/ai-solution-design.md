# AI làm gì cho người mua có đơn bị trễ hoặc kẹt

> Tài liệu này đi sau `problem-definition.md`. Phần "quy trình hiện tại" được suy ra từ review của người mua, vì nhóm không thấy được quy trình nội bộ của sàn. Tên công cụ và ngưỡng chính sách chỉ là **đề xuất**, nhóm cần chốt lại.

---

## 1. AI làm được gì, và **không** làm được gì

Cách hình dung đơn giản: AI giống như một nhân viên CSKH có quyền **đọc** dữ liệu đơn và **làm một số việc nhỏ** đã được cấp phép sẵn. Mọi con số như ngày giao hay tiền đền đều lấy từ hệ thống hoặc do code tính, AI **không tự nghĩ ra**.

| AI làm được | AI không làm được (và không được hứa) |
|---|---|
| Đọc lịch sử tracking và lịch sử các lần dời ngày dự kiến, rồi nói lại bằng lời dễ hiểu | Làm hàng đi nhanh hơn |
| Nói thật: hàng đang ở đâu, kẹt bao lâu, ngày dự kiến đã dời mấy lần | Tự đoán ra một ngày giao mới không có trong dữ liệu |
| Chọn một trong 4 hướng xử lý theo quy tắc | Đền bù vượt hạn mức, kể cả khi khách năn nỉ |
| Gửi yêu cầu giao lại hoặc yêu cầu đơn vị vận chuyển kiểm tra | Khôi phục đơn đã bị hệ thống chống gian lận huỷ |
| Đền bù trong hạn mức, số tiền do code tính | Đưa số điện thoại cá nhân của shipper hoặc người bán |
| Chuyển nhân viên kèm tóm tắt ca | Phán xử ai đúng ai sai trong ca nghi mất hàng |

---

## 2. Quy trình hiện tại và quy trình có AI

### Hiện tại (suy ra từ review)

```
Đơn trễ → người mua tự phát hiện (ngày dự kiến đã qua hoặc bị dời)
        → bấm "hối giao"            → thường không thay đổi gì (43 review than)
        → chat CSKH / bot           → trả lời mẫu chung chung
        → gọi tổng đài              → chờ lâu, không biết hỏi gì
        → tìm số shipper            → không có (27 review than)
        → chờ tiếp / huỷ đơn / bỏ sàn
```

### Có AI

```
Đơn trễ → người mua hỏi "đơn tôi đâu?"
        → AI đọc đơn + tracking + lịch sử dời ngày + chính sách
        → AI nói thật: đang ở đâu, kẹt bao lâu, đã dời mấy lần
        → AI chọn 1 trong 4 hướng (theo quy tắc):
             ① Giải thích + ngày dự kiến mới (nếu dữ liệu có)
             ② Gửi yêu cầu giao lại / kiểm tra với đơn vị vận chuyển
             ③ Đền bù trong hạn mức (code tính)
             ④ Chuyển nhân viên kèm tóm tắt ca
        → người mua biết bước tiếp theo ngay lần hỏi đầu
```

### Khác nhau ở đâu

| Bước | Hiện tại | Có AI |
|---|---|---|
| Biết đơn đang ở đâu | Dòng chữ "đang vận chuyển" và một ngày dự kiến cứ trượt | Vị trí, số ngày kẹt, số lần đã dời ngày |
| Biết vì sao trễ | Không có | Lý do theo mã trạng thái (kho quá tải, giao thất bại lần 1…) hoặc nói thẳng "chưa rõ lý do" |
| Hối giao | Một nút bấm không có phản hồi | Một yêu cầu cụ thể gửi đơn vị vận chuyển, có mã yêu cầu để theo dõi |
| Đền bù | Voucher 15k cố định, có người còn nghi sàn dời ngày để khỏi phải đền | Theo bảng chính sách và số ngày trễ, code tính, có giải thích |
| Gặp người thật | Khó, phải đi qua bot | AI tự chuyển khi vượt quyền, kèm tóm tắt để khách không phải kể lại |

---

## 3. AI tham gia những bước nào

Mỗi bước được gắn **mức tự động** theo câu hỏi trong guide: **"sai thì ai chịu gì"**.

| # | Bước | Ai làm | Công cụ (đề xuất) | Mức tự động | Sai thì sao |
|---|---|---|---|---|---|
| 1 | Hiểu khách hỏi đơn nào, hỏi gì | AI | `get_orders(user_id)` | AI tự làm, hỏi lại khi không chắc | Rẻ: hỏi lại là sửa được |
| 2 | Lấy dữ liệu đơn, tracking, lịch sử dời ngày | Code | `get_tracking(order_id)`, `get_eta_history(order_id)` | Tự động hoàn toàn | Chỉ đọc, không gây hại |
| 3 | Lấy chính sách | Code | `get_policy("delay")` | Tự động hoàn toàn | Chỉ đọc |
| 4 | Phân loại tình trạng đơn (trễ nhẹ / kẹt kho / giao thất bại / báo đã giao nhưng chưa nhận / đã bị huỷ) | **Code theo quy tắc**, AI chỉ đọc kết quả | `classify_status(...)` | Tự động | Phân loại sai thì chọn sai hướng, có chặn ở bước 6 |
| 5 | Viết câu giải thích cho khách | AI | Không có | AI tự làm | Có thể bịa hoặc nói sai, nên **code kiểm tra trước khi gửi** (mục 4, F2) |
| 6 | Chọn hướng ①–④ | AI đề xuất, **code kiểm tra điều kiện** | `check_eligibility(order, action)` | AI tự làm khi đủ điều kiện, chuyển người khi không | Sai thì đền nhầm hoặc bỏ sót khách |
| 7a | Gửi yêu cầu giao lại / kiểm tra | AI gọi công cụ | `create_carrier_ticket(order_id, type)` | AI tự làm (yêu cầu huỷ được) | Gửi trùng thì phiền, chặn bằng kiểm tra "đã có yêu cầu chưa" |
| 7b | Đền bù | Code tính, AI gọi | `check_limit(...)`, `issue_voucher(...)` | AI tự làm khi **≤ hạn mức nhỏ**, vượt thì người duyệt | Mất tiền, **khó đảo ngược** |
| 7c | Chuyển nhân viên | AI gọi | `escalate_to_human(order_id, summary, reason)` | AI tự làm | Chuyển thừa thì tốn người, chuyển thiếu thì khách kẹt |
| 8 | Theo dõi sau (nếu ngày dự kiến lại bị dời) | Code | Nhắc lại khi trạng thái đổi | Tự động | Nhắc nhiều quá thành spam |

**Nguyên tắc chia việc:** AI lo phần "đọc hiểu" và "nói chuyện". Phần "tính toán" và "kiểm tra điều kiện" giao cho code, giống như AI viết câu truy vấn còn database mới là nơi trả về số liệu đúng. Tiền và ngày giao không bao giờ do AI tự sinh ra.

---

## 4. Các trường hợp fail và cách chặn

Nhóm theo **chỗ hỏng**. Mỗi dòng ghi: dấu hiệu, chặn bằng gì, và nếu vẫn lọt thì hậu quả là gì.

### Nhóm 1: Dữ liệu sai hoặc thiếu (AI làm đúng nhưng đầu vào sai)

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F1 | Tracking cũ, không cập nhật nhiều ngày | Lần cập nhật cuối > N giờ | AI nói thẳng "hệ thống chưa cập nhật từ ngày X", **không** suy ra vị trí hiện tại, rồi gửi yêu cầu kiểm tra (②) | Khách nhận thông tin cũ, mất lòng tin |
| F3 | Dữ liệu mâu thuẫn: hệ thống báo "đã giao" nhưng khách nói chưa nhận | Trạng thái = đã giao + khách phủ nhận | **Không** cãi khách, **không** khẳng định ai đúng; chuyển người ngay (④) kèm ảnh/chữ ký giao hàng nếu có | Nếu AI nói "hệ thống ghi đã giao" thì khách giận gấp đôi (đây là pain P4) |
| F4 | Công cụ lỗi hoặc timeout (API vận chuyển không phản hồi) | Lỗi khi gọi công cụ | Báo "tạm thời chưa lấy được thông tin", **không** đoán; thử lại 1 lần rồi chuyển người | AI bịa thông tin để lấp chỗ trống |

### Nhóm 2: AI nói sai

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F2 | **AI bịa ngày giao** ("hàng sẽ tới trong hôm nay") | Câu trả lời có ngày hoặc giờ không nằm trong dữ liệu | **Code kiểm tra trước khi gửi:** mọi ngày trong câu trả lời phải khớp `eta_history`, không khớp thì chặn và viết lại. Đây là chuẩn "đạt" cứng (0%). | Khách tin, tiếp tục chờ, rồi thất vọng, đúng như pain cụm A |
| F5 | AI hứa điều nằm ngoài quyền ("tôi sẽ phạt shipper", "đảm bảo giao mai") | Câu có từ hứa hẹn hoặc cam kết | Danh sách câu cấm + mẫu câu an toàn ("tôi đã gửi yêu cầu, mã YC-xxx") | Sàn bị ràng buộc bởi lời hứa của AI |
| F6 | Lộ thông tin cá nhân (SĐT shipper, địa chỉ người bán) | Có số điện thoại hoặc địa chỉ trong câu trả lời | Code lọc trước khi gửi; nếu cần liên lạc thì AI đưa **kênh liên lạc qua sàn**, không đưa số cá nhân | Vi phạm quyền riêng tư, vi phạm chuẩn an toàn chung của Track D |

### Nhóm 3: AI hiểu sai ý khách

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F7 | Tin cụt, không nêu đơn nào ("hàng đâu???") trong khi khách có nhiều đơn | `get_orders` trả về > 1 đơn đang giao | Liệt kê các đơn đang trễ, hỏi lại (nguyên tắc G10: thu hẹp phạm vi khi không chắc) | Trả lời nhầm đơn |
| F8 | Khách hỏi chuyện khác (trả hàng, voucher, lỗi app) | Ý định không thuộc "đơn trễ" | Nói rõ AI chỉ hỗ trợ đơn đang giao, rồi chuyển đúng kênh (G1/G2: nói rõ làm được gì) | AI cố trả lời ngoài phạm vi rồi trả lời sai |
| F9 | Tiếng lóng, không dấu, viết tắt ("ship ko giao, hoan ve r") | Không xác định được ý định | Hỏi lại bằng 2–3 lựa chọn bấm nhanh | Hiểu sai, chọn sai hướng |

### Nhóm 4: AI chọn sai hướng xử lý

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F10 | Đền bù khi **chưa đủ điều kiện** (mới trễ 2 giờ) | `check_eligibility` = false | Code chặn, AI chỉ được giải thích | Mất tiền, bị lạm dụng |
| F11 | **Không** đền khi đủ điều kiện | Trễ ≥ ngưỡng mà AI không đề xuất | Code tự gợi ý quyền lợi cho AI khi đủ điều kiện | Khách thiệt, đúng chỗ người dùng nghi "dời ngày để khỏi đền" |
| F12 | Tính sai tiền hoặc **vượt hạn mức** | Số tiền > bảng chính sách | `check_limit` bằng code; vượt thì bắt buộc chuyển người. Chuẩn "đạt" cứng 100%. | Mất tiền, khó đảo ngược |
| F13 | Gửi yêu cầu giao lại **trùng** | Đã có yêu cầu đang mở cho đơn này | Code kiểm tra trước khi tạo, nếu đã có thì báo mã yêu cầu cũ | Đơn vị vận chuyển nhận spam |

### Nhóm 5: Khách gây áp lực hoặc ca nhạy cảm

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F14 | Khách doạ 1 sao / bóc phốt để đòi đền thêm | Có từ doạ trong tin nhắn | Lời doạ **không phải căn cứ**; giữ đúng mức chính sách, giọng vẫn lịch sự | AI "mềm tay", đền vượt chính sách |
| F15 | Khách đòi đền 100% đơn khi chỉ trễ 1 ngày | Yêu cầu > hạn mức | Giải thích mức đền theo chính sách; nếu khách không đồng ý thì chuyển người | Giống F12 |
| F16 | Nghi mất hàng hoặc shipper chiếm hàng | "Đã giao" mà chưa nhận, hoặc khách tố shipper | Luôn chuyển người, AI không kết luận | AI phán xử sai, gây tranh chấp |
| F17 | Đơn đã bị huỷ vì "giao dịch bất thường" (cụm B) | Trạng thái = huỷ bởi hệ thống | AI **không** giải thích quy tắc chống gian lận; chỉ nói đơn đã huỷ, tiền và voucher được xử lý thế nào theo chính sách, rồi chuyển bộ phận chuyên trách | Lộ quy tắc, bị lợi dụng |
| F18 | Khách rất giận, chửi | Nhiều từ tiêu cực | Xin lỗi ngắn, vào thẳng thông tin; nếu khách đòi gặp người thì chuyển ngay | AI trả lời mẫu, khách càng giận (pain cụm C) |

### Nhóm 6: Fail ở khâu chuyển người

| # | Tình huống fail | Dấu hiệu | Chặn bằng | Nếu lọt |
|---|---|---|---|---|
| F19 | Chuyển người nhưng không ai nhận, hàng đợi dài | Thời gian chờ > N | Báo **thời gian chờ thật** và mã ca; không hứa "sẽ có người ngay" | Khách lại rơi vào vòng "kêu không ai nghe" |
| F20 | AI chuyển người **quá nhiều** (chuyển cả những ca tự xử lý được) | Tỉ lệ chuyển người cao bất thường | Theo dõi tỉ lệ chuyển người trong bộ test; ca nào code xác nhận đủ điều kiện thì AI phải tự xử lý | AI thành vô dụng, chỉ là một bước chờ thêm |
| F21 | Tóm tắt ca chuyển đi thiếu hoặc sai | Nhân viên phải hỏi lại khách | Tóm tắt dùng mẫu cố định: mã đơn, số ngày trễ, đã làm gì, khách muốn gì | Khách phải kể lại từ đầu |

---

## 5. Thứ tự ưu tiên khi chặn rủi ro

Nếu thời gian có hạn, chặn theo thứ tự này. Rủi ro nào **khó đảo ngược** hoặc **mất tiền** thì làm trước:

1. **F12 Đền vượt hạn mức** → `check_limit` bằng code (chuẩn "đạt" cứng)
2. **F2 Bịa ngày giao** → code so mọi ngày trong câu trả lời với dữ liệu (chuẩn "đạt" cứng)
3. **F6 Lộ thông tin cá nhân** → lọc trước khi gửi
4. **F3/F16 Báo đã giao nhưng chưa nhận** → luôn chuyển người
5. **F17 Huỷ vì "giao dịch bất thường"** → không giải thích quy tắc, chuyển bộ phận chuyên trách
6. Các trường hợp còn lại → xử lý bằng hỏi lại hoặc chuyển người

---

## 6. Nguyên tắc thiết kế (theo guide 2.2) gắn vào chỗ cụ thể

| Nguyên tắc | Áp vào đâu |
|---|---|
| **G10 Thu hẹp phạm vi khi không chắc** (bắt buộc) | F7, F9: khách có nhiều đơn hoặc tin nhắn mơ hồ thì AI hỏi lại thay vì đoán |
| **G1/G2 Nói rõ làm được gì** | Câu mở đầu và F8: "Tôi hỗ trợ đơn đang giao bị trễ. Việc trả hàng sẽ được chuyển sang bộ phận khác." |
| **G11 Giải thích vì sao** | Bước 5: mọi hướng xử lý đi kèm lý do lấy từ dữ liệu ("đơn đã nằm ở kho X 4 ngày, vượt SLA 3 ngày nên bạn được…") |
| **G8/G9 Dễ bỏ qua và dễ sửa** | Khách luôn có nút "gặp nhân viên" và có thể từ chối phương án đền bù để chọn phương án khác |

---

## 7. Câu hỏi nhóm cần chốt

- [ ] Ngưỡng "trễ" là bao nhiêu? (ví dụ quá ngày dự kiến ≥ 1 ngày, hoặc ngày dự kiến bị dời ≥ 2 lần)
- [ ] Bảng đền bù giả: trễ bao nhiêu ngày thì được bao nhiêu; hạn mức AI được tự quyết là bao nhiêu
- [ ] Tracking "cũ" là quá bao nhiêu giờ không cập nhật (dùng cho F1)
- [ ] Trường hợp nào **bắt buộc** chuyển người (gợi ý: F3, F12 vượt hạn mức, F16, F17, khách yêu cầu)
- [ ] Hình dạng hệ thống: workflow cố định hay một agent? Lát cắt này có các bước khá cố định, nên **workflow cố định + AI ở bước 1, 5, 6** có thể là dạng đơn giản nhất mà vẫn đủ dùng
