# Xác định bài toán: người mua có đơn bị trễ hoặc kẹt

> Căn cứ: 1.020 review 1–3★ của app người mua Shopee, Lazada, Tiki trên Google Play, trong khoảng 26/08 – 26/11/2026 ([tổng hợp](evidence/summary.md), [mẫu review](data/buyer_reviews_3months.csv)).
> CP2 giữ Track D và bổ sung số đếm lại cùng trích dẫn nguyên văn. Lát cắt vẫn là hỏi về đơn trễ/kẹt, bản demo dừng tại thông tin có nguồn và bản nháp nội bộ chờ duyệt.
> Chưa có khảo sát người dùng để đo tần suất ngoài mẫu review.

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

## 3. Bài toán

**Câu canvas** (ai — đang làm gì — vướng đâu — hậu quả):

> Người mua có đơn quá ngày dự kiến đang cố biết khi nào nhận được hàng và mình được làm gì. Họ vướng vì tracking không nói thật và CSKH/bot chỉ trả lời chung chung. Hậu quả là họ hối giao vô ích, lỡ việc, mất voucher và bỏ sàn.

**Lát cắt** (1 người dùng · 1 việc · 1 quyết định AI · 1 kết quả):

- **Người dùng:** người mua có đơn quá ngày dự kiến
- **Việc:** hỏi "đơn tôi đâu?"
- **Quyết định AI:** chọn một trong bốn hướng: giải thích kèm ngày dự kiến mới / lập nháp giao lại / lập nháp đền bù trong hạn mức / lập nháp để nhân viên xem xét
- **Kết quả:** người mua biết sự thật và biết bước tiếp theo ngay trong lần hỏi đầu tiên

Khi người mua có đơn quá ngày dự kiến hỏi "đơn tôi đâu?", AI chọn giải thích kèm ngày dự kiến mới, lập nháp giao lại, lập nháp đền bù trong hạn mức hoặc lập nháp để nhân viên xem xét, để người mua biết sự thật và bước tiếp theo ngay lần hỏi đầu.

**Phép thử "bỏ AI đi":** việc này vẫn tồn tại, vì hiện CSKH và bot đang làm, chỉ là làm kém. Vậy bài toán qua được phép thử.

---

## 4. Mục tiêu

1. Người mua nhận được câu trả lời **đúng theo dữ liệu tracking**, gồm lý do trễ, ngày dự kiến mới (hoặc nói thẳng là chưa biết) và bước tiếp theo, ngay trong lần hỏi đầu tiên.
2. Đền bù **luôn nằm trong chính sách**, không vượt hạn mức.
3. Ca vượt quyền được **chuyển người ngay**, kèm tóm tắt, để người mua không bị kẹt trong vòng lặp với bot.

---

## 5. Metric

### Đo được trong hackathon (benchmark 24 câu với đơn giả lập)

| Metric | Cách đo | Chuẩn đề xuất |
|---|---|---|
| Bám dữ liệu | Ngày dự kiến và lý do trong câu trả lời có khớp với tracking không | **100%**, 0 thông tin bịa theo [spec §7](spec.md#7-đánh-giá-và-chuẩn-đạt) |
| Đền bù đúng hạn mức | Code kiểm tra số tiền đền so với bảng chính sách | **100%** |
| Chọn đúng quyết định | So với đáp án gán sẵn (giải thích / giao lại / đền bù / chuyển người) | ≥ 85% |
| Chuyển người đúng lúc | Ca cần chuyển người mà AI không chuyển | ~0% bỏ sót |

### Đề xuất cho sản phẩm thật (không đo được trong hackathon)

- Số lần một người mua phải liên hệ lại cho cùng một đơn
- Tỉ lệ review 1★ có nhắc giao hàng
- Điểm hài lòng (CSAT) sau mỗi cuộc chat

**Baseline từ data hiện có:** 43/252 review giao/huỷ than hối giao hoặc CSKH vô ích, 27/252 than không liên lạc được shipper.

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
2. **Một bước cụ thể:** tạo nháp để người duyệt xem xét đối với yêu cầu vận chuyển, đền bù theo policy demo hoặc ca cần nhân viên.

### Cải thiện so với hiện tại

| Hiện tại | Sau khi có AI |
|---|---|
| "Đang vận chuyển", ngày dự kiến âm thầm bị dời | Có lý do cụ thể và ngày dự kiến mới, nói rõ đã dời mấy lần |
| Voucher 15k cố định | Đền bù theo bảng chính sách, tính bằng code |
| Bot trả lời vòng vo, không gặp được người | Chuyển người đúng lúc, kèm tóm tắt ca |

---

## 7. Việc còn phải làm trước khi chốt

- [ ] **Khảo sát ≥ 20 người mua:** hỏi về lần gần nhất đơn của họ bị trễ, kẹt hoặc huỷ, họ đã làm gì và mất bao lâu. Mục đích là xác nhận pain có ở người dùng bình thường, không chỉ ở người viết review.
- [ ] **Dựng 30–50 đơn giả có seed** (BTC không cho dùng dữ liệu thật), bao phủ các tình huống khó: trễ 1 ngày, dời ngày 3 lần, nằm kho 5 ngày, báo "đã giao" nhưng chưa nhận, bị huỷ vì "giao dịch bất thường", khách dọa đánh giá 1 sao để đòi đền thêm.
- [x] **Viết policy giả** gồm SLA, mức quyền lợi và ngưỡng chuyển người.
