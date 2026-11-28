# Xác định bài toán: người mua có đơn bị trễ hoặc kẹt

> Căn cứ:
> (1) 1.020 review 1–3★ của app người mua Shopee, Lazada, Tiki trên Google Play, trong khoảng 27/08 – 27/11/2026 (`evidence/buyer-pain-delivery.md`, `evidence/buyer_reviews_3months.csv`).
> (2) Khảo sát Google Form, 18 phản hồi ngày 27/11/2026 (mục 2b).
> Còn thiếu: khảo sát mới có 18 người (17 người có mua hàng), **chưa đạt ngưỡng ≥ 20**.

---

## 1. Pain point thật của người mua

Khoảng **1/4 số review tiêu cực** (252/1.020, tức 24,7%) nói về giao hàng hoặc huỷ đơn. Đây là chủ đề lớn nhất, kể cả trong review 3★ (21,6%).

Pain **không phải là "giao chậm"**. Giao chậm là chuyện vận hành kho bãi và vận chuyển, AI không làm hàng đi nhanh hơn được. Pain thật là:

> **Khi đơn có vấn đề, người mua không biết chuyện gì đang xảy ra, không được hỏi ý kiến, và không có ai để hỏi.**

Data chia pain này thành 3 cụm. Một review có thể thuộc nhiều cụm.

---

## 2. Ba cụm pain

### Cụm A: "Chờ mà không biết" (106/252, 42%)

**Là gì:** đơn vẫn đang trên đường đi, chưa hỏng. Nhưng người mua không biết chính xác khi nào hàng tới, vì thông tin app đưa ra không đúng hoặc không đủ.

**Gồm những chỗ hỏng:**

| Chỗ hỏng | Số review | Biểu hiện điển hình |
|---|---|---|
| Trễ, ngày dự kiến bị dời liên tục | 93 | Hẹn 20, rồi 21, 22, 23, giờ là 24 |
| Hàng nằm kho/bưu cục nhiều ngày, tracking đứng yên hoặc sai | 37 | Đơn hiện "đã đến kho" 4–10 ngày mà không giao |

**Người mua thấy gì:** một con số "ngày dự kiến" cứ âm thầm trượt đi, và dòng trạng thái "đang vận chuyển" không cho biết gì thêm. Họ không biết hàng kẹt ở đâu, vì sao kẹt, và có nên chờ tiếp hay huỷ để mua chỗ khác.

**Trích nguyên văn:**
- "ngày dự kiến giao cứ hẹn hoài 20 rồi 21 qua 22 23 giờ là 24 đã hối giao hàng vì 26 cần mà vẫn vậy"
- "dự kiến thời gian giao hàng thường không chính xác đã làm mất nhiều thời gian của tôi" (review 3★)

**Vì sao AI giúp được:** AI không đẩy hàng đi nhanh hơn được, nhưng đọc được toàn bộ lịch sử tracking và lịch sử các lần dời ngày. Từ đó AI nói thật cho người mua: hàng đang ở đâu, kẹt bao lâu rồi, ngày dự kiến đã bị dời mấy lần, và họ có những lựa chọn gì.

---

### Cụm B: "Đơn hỏng giữa đường mà người mua không được hỏi" (120/252, 48%)

**Là gì:** trạng thái đơn bị thay đổi một chiều, gồm huỷ, hoàn về, hoặc báo đã giao, mà người mua không được hỏi ý kiến. Họ chỉ biết khi mọi chuyện đã xong.

| Chỗ hỏng | Số review |
|---|---|
| Hệ thống tự huỷ đơn: không lý do, "giao dịch bất thường", khi dùng voucher | 73 |
| Shipper tự hoàn hàng về, báo "khách từ chối nhận" dù không gọi lần nào | 42 |
| Shop huỷ đơn, không gửi hàng, hết hàng | 15 |
| Báo "đã giao" nhưng chưa nhận, hoặc mất hàng | 14 |

**Vì sao không chọn làm lát cắt chính:** đây là cụm lớn nhất, nhưng phần lớn nằm ở bộ lọc chống gian lận của sàn (tự huỷ vì "giao dịch bất thường"). AI không được tiết lộ quy tắc lọc, và cũng không có quyền khôi phục đơn. Cụm này nên dùng làm **tình huống khó** trong bộ test.

---

### Cụm C: "Kêu không ai nghe" (69/252, 27%)

**Là gì:** người mua đã chủ động tìm cách giải quyết, nhưng mọi kênh đều không có tác dụng.

**Gồm những chỗ hỏng:**

| Chỗ hỏng | Số review | Biểu hiện điển hình |
|---|---|---|
| Hối giao, CSKH, bot không có tác dụng | 43 | Bấm hối giao không đổi gì; bot trả lời tự động, không gặp được người |
| Không liên lạc được shipper | 27 | Không có số điện thoại shipper hay trạm giao; shipper không gọi, không nghe máy |
| Bồi thường không tương xứng | 5 | Trễ vài ngày chỉ được voucher 15k |

**Người mua thấy gì:** họ đã làm đúng mọi thứ app gợi ý (hối giao, chat CSKH, gọi tổng đài) nhưng không nhận được câu trả lời cụ thể. Bot trả lời chung chung, còn họ không biết hỏi ai khác.

**Trích nguyên văn:**
- "đơn hàng lưu kho 5 ngày không giao, hối giao không được, hủy đơn cũng không cho, yêu cầu gặp nhân viên thì toàn trả lời tự động"
- "chăm sóc khách hàng thì bằng AI mà câu trả lời thì không giải quyết được trọng tâm"
- "đề nghị cập nhật tên shipper và số điện thoại như tiktok để người nhận hàng liên lạc với họ" (review 3★)

**Vì sao AI giúp được, và vì sao phải cẩn thận:** người dùng **đã ghét bot sẵn rồi**. Nếu AI của nhóm chỉ là thêm một con bot trả lời chung chung thì sẽ làm cụm C tệ hơn. AI chỉ giúp được khi làm được ba việc: (1) trả lời cụ thể dựa trên dữ liệu đơn, (2) làm được việc thật như tạo yêu cầu giao lại hoặc đền bù đúng chính sách, (3) **biết lúc nào phải chuyển cho người thật** và chuyển kèm tóm tắt ca, để người mua không phải kể lại từ đầu.

---

### Tóm tắt ba cụm

| | Cụm A | Cụm B | Cụm C |
|---|---|---|---|
| Đơn đang ở đâu | Vẫn đang đi | Đã bị huỷ, hoàn hoặc báo giao | Bất kỳ |
| Người mua muốn | Biết sự thật | Được hỏi trước, được giải thích | Có người giải quyết |
| AI làm được | **Cao**: đọc tracking và nói thật | Thấp: vướng quy tắc chống gian lận | **Trung bình**: phải làm việc thật và chuyển người đúng lúc |
| Vai trò trong bài | **Lát cắt chính** | Tình huống khó | **Phần chuyển người của lát cắt** |

---

## 2b. Kiểm chứng bằng khảo sát (18 phản hồi, 27/11/2026)

Khảo sát hỏi người mua về **chuyện đã xảy ra** với họ, không hỏi về giải pháp. Có 18 phản hồi: 17 người có mua hàng trong 3 tháng qua, trong đó **11 người** đã gặp ít nhất một tình huống và trả lời Phần 2. Vì mẫu nhỏ, phần dưới ghi dạng **x/N** thay vì phần trăm.

### Pain có phổ biến không?

| Chỉ số | Kết quả |
|---|---|
| Người có mua hàng đã gặp ≥ 1 tình huống trễ/kẹt/huỷ | **11/17** |
| Thuộc **cụm A** (giao trễ / dời ngày / nằm kho) | **10/17** |
| Thuộc **cụm B** (tự huỷ / tự hoàn / báo đã giao nhưng chưa nhận) | **3/17** |

**Khác với review:** trong review, cụm B (48%) lớn hơn cụm A (42%). Nhưng ở người dùng bình thường, cụm A phổ biến hơn hẳn (10/17 so với 3/17). Cách giải thích hợp lý: những ca bị huỷ hoặc mất hàng gây bực mạnh hơn nên dễ được viết thành review, còn ca "chờ mà không biết" xảy ra thường xuyên hơn nhưng ít ai viết review. Điều này **củng cố lựa chọn cụm A làm lát cắt chính**.

### Người mua thiếu thông tin gì? (cụm A, mẫu số 11)

| Điều người mua **không biết** được lúc đó | Số người |
|---|---|
| Vì sao bị trễ hoặc bị huỷ | **6/11** |
| Khi nào thật sự nhận được hàng | 5/11 |
| Nên hỏi ai để được giải quyết | 5/11 |
| Hàng đang ở đâu | 4/11 |
| Mình có được đền bù gì không | 4/11 |
| Tôi biết đủ thông tin cần thiết | 2/11 |

→ **9/11** người không biết ít nhất một trong ba điều: hàng ở đâu, vì sao trễ, khi nào tới. **"Vì sao"** là khoảng trống lớn nhất.

### Họ đã làm gì, có được giải quyết không? (cụm C, mẫu số 11)

| Hành động | Số người |
|---|---|
| Không làm gì, chờ tiếp | 6/11 |
| Xem tracking trên app | 5/11 |
| Nhắn tin cho shop | 5/11 |
| Chat với CSKH hoặc bot | 2/11 |
| Tìm cách liên lạc shipper | 2/11 |
| Bấm "hối giao" | 1/11 |
| Gọi tổng đài | 0/11 |

- **Người mua hầu như không dùng kênh của sàn.** Chỉ 1 người bấm hối giao, 2 người chat CSKH/bot, không ai gọi tổng đài. Phần lớn chọn nhắn shop hoặc chờ, dù shop không biết nhiều hơn về vận chuyển. Điều này khớp với việc 5/11 người không biết **nên hỏi ai**.
- Trong 7 người đã liên hệ ai đó (shop, CSKH, shipper, hối giao), **6/7 không được giải quyết trọn vẹn** (4 người được giải quyết một phần, 2 người không được giải quyết).
- 5/11 người mất **từ 15 phút trở lên** để theo dõi hoặc hỏi về một đơn.

### Hậu quả (mẫu số 11)

| Kết quả cuối của đơn | Số người |
|---|---|
| Nhận được hàng, trễ 1–2 ngày | 8/11 |
| Nhận được hàng, trễ ≥ 3 ngày | 1/11 |
| Bị huỷ hoặc hoàn về | 1/11 |
| Tự huỷ để mua chỗ khác | 1/11 |

| Ảnh hưởng | Số người |
|---|---|
| Lỡ việc vì cần hàng gấp | **6/11** |
| Mất voucher hoặc mã giảm giá | 5/11 |
| Không ảnh hưởng đáng kể | 3/11 |

→ Phần lớn đơn **cuối cùng vẫn tới**, chỉ trễ 1–2 ngày. Nhưng 6/11 người vẫn lỡ việc. Như vậy, cái gây hại không nằm ở số ngày trễ, mà ở chỗ người mua **không biết trước** để kịp xoay xở. Điều này đúng với nhận định pain là thông tin, không phải tốc độ giao.

### Trích nguyên văn (câu mở, ẩn danh)
- "Cần hàng cho sự kiện, nhưng bị giao trễ và không thể liên hệ để giải quyết"
- "đơn bị giao trễ so với dự kiến trên app 2 ngày, và vào đúng hôm mình không có nhà nên phải nhờ nhà hàng xóm nhận hộ nên cũng hơi bất tiện"

### Giới hạn của khảo sát
- **18 phản hồi, chưa đạt ngưỡng ≥ 20.** Phần 2 chỉ có 11 người, nên số liệu chỉ cho thấy hướng.
- Toàn bộ phản hồi được gửi trong khoảng 17:34–18:38 ngày 27/11, nhiều khả năng đến từ mạng lưới quen biết của nhóm. Mẫu thuận tiện, không ngẫu nhiên.
- Dữ liệu là tự kể lại, nên có thể nhớ sai thời gian.

---

## 3. Bài toán

**Câu canvas** (ai — đang làm gì — vướng đâu — hậu quả):

> Người mua có đơn quá ngày dự kiến đang cố biết khi nào nhận được hàng và mình được làm gì. Họ vướng vì tracking không nói thật và CSKH/bot chỉ trả lời chung chung. Hậu quả là họ hối giao vô ích, lỡ việc, mất voucher và bỏ sàn.

**Lát cắt** (1 người dùng · 1 việc · 1 quyết định AI · 1 kết quả):

> Khi người mua có đơn quá ngày dự kiến hỏi "đơn tôi đâu?", AI chọn giải thích kèm ngày dự kiến mới, tạo yêu cầu giao lại, đền bù trong hạn mức hoặc chuyển nhân viên, để người mua biết sự thật và bước tiếp theo ngay lần hỏi đầu.

**Phép thử "bỏ AI đi":** việc này vẫn tồn tại, vì hiện CSKH và bot đang làm, chỉ là làm kém. Vậy bài toán qua được phép thử.

---

## 4. Mục tiêu

1. Người mua nhận được câu trả lời **đúng theo dữ liệu tracking**, gồm lý do trễ, ngày dự kiến mới (hoặc nói thẳng là chưa biết) và bước tiếp theo, ngay trong lần hỏi đầu tiên.
2. Đền bù **luôn nằm trong chính sách**, không vượt hạn mức.
3. Ca vượt quyền được **chuyển người ngay**, kèm tóm tắt, để người mua không bị kẹt trong vòng lặp với bot.

---

## 5. Metric

### Đo được trong hackathon (chạy trên bộ 30–50 tình huống giả lập có đáp án)

| Metric | Cách đo | Chuẩn đề xuất |
|---|---|---|
| Bám dữ liệu | Ngày dự kiến và lý do trong câu trả lời có khớp với tracking không | **100%**, không có ngày bịa (chuẩn "đạt" cứng) |
| Đền bù đúng hạn mức | Code kiểm tra số tiền đền so với bảng chính sách | **100%** |
| Chọn đúng quyết định | So với đáp án gán sẵn (giải thích / giao lại / đền bù / chuyển người) | ≥ 85% |
| Chuyển người đúng lúc | Ca cần chuyển người mà AI không chuyển | ~0% bỏ sót |

### Đề xuất cho sản phẩm thật (không đo được trong hackathon)

- Số lần một người mua phải liên hệ lại cho cùng một đơn
- Tỉ lệ review 1★ có nhắc giao hàng
- Điểm hài lòng (CSAT) sau mỗi cuộc chat

**Baseline từ data hiện có:**
- Review: 43/252 review giao/huỷ than hối giao hoặc CSKH vô ích, 27/252 than không liên lạc được shipper.
- Khảo sát: 9/11 người không biết hàng ở đâu, vì sao trễ hoặc khi nào tới. 6/7 người đã liên hệ mà không được giải quyết trọn. 5/11 người mất ≥ 15 phút cho một đơn.

---

## 6. Input và output

### Input AI cần đọc

| Input | Dùng để |
|---|---|
| Lịch sử tracking: mốc thời gian, vị trí, mã trạng thái | Biết hàng đang ở đâu và kẹt bao lâu |
| Lịch sử các lần dời ngày dự kiến | Nói thật là ngày đã bị dời bao nhiêu lần |
| Đơn vị vận chuyển, giá trị đơn, voucher đã dùng | Chọn hành động và tính đền bù |
| Chính sách: SLA, bảng đền bù theo số ngày trễ, ngưỡng chuyển người | Giới hạn những gì AI được làm |
| Tin nhắn của người mua | Hiểu họ đang hỏi gì, có gấp không |

### Output

1. **Câu trả lời bằng ngôn ngữ thường:** hàng đang ở đâu, vì sao trễ, khi nào dự kiến tới (hoặc "chưa xác định được").
2. **Một hành động cụ thể:** tạo yêu cầu với đơn vị vận chuyển, đền bù theo bảng chính sách, hoặc chuyển nhân viên kèm tóm tắt ca.

### Cải thiện so với hiện tại

| Hiện tại | Sau khi có AI |
|---|---|
| "Đang vận chuyển", ngày dự kiến âm thầm bị dời | Có lý do cụ thể và ngày dự kiến mới, nói rõ đã dời mấy lần |
| Voucher 15k cố định | Đền bù theo bảng chính sách, tính bằng code |
| Bot trả lời vòng vo, không gặp được người | Chuyển người đúng lúc, kèm tóm tắt ca |

---

## 7. Việc còn phải làm trước khi chốt

- [ ] **Khảo sát: đang có 18/20 phản hồi.** Cần thêm ít nhất 3 người có mua hàng (hiện mới 17) để đạt ngưỡng. Tốt nhất mời thêm 5–10 người để Phần 2 có nhiều người trả lời hơn 11.
- [ ] **Dựng 30–50 đơn giả có seed** (BTC không cho dùng dữ liệu thật), bao phủ các tình huống khó: trễ 1 ngày, dời ngày 3 lần, nằm kho 5 ngày, báo "đã giao" nhưng chưa nhận, bị huỷ vì "giao dịch bất thường", khách dọa đánh giá 1 sao để đòi đền thêm.
- [ ] **Viết bảng chính sách giả:** SLA, mức đền theo số ngày trễ, ngưỡng chuyển người.
