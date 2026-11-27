# Data card — dữ liệu bản chạy thử dùng

> Điền ở guide bước 2.4 (bản đầu ở CP2, đủ ở CP3). Ôn lại: ngày 6 · lab ngày 6. Chấm ở rubric R4.
> Một trang. Mỗi dataset một mục. Dữ liệu chạy thử (bài mẫu, thông báo mẫu, đoạn transcript…) để trong thư mục `data/` này.
> Không commit nguyên tài liệu khoá, dữ liệu cá nhân thật hay nguyên file data BTC cấp — chỉ đoạn trích ngắn, bản viết lại, hoặc số đã tổng hợp.

## Dataset 1 · Review 1–3★ của app người mua Shopee, Lazada, Tiki trên Google Play (3 tháng)

File: `data/buyer_reviews_3months.csv`

| | |
|---|---|
| Dùng để làm gì | **Đào bằng chứng pain** (`canvas.md` §1–2): đếm chủ đề giao hàng/huỷ đơn và chia thành 3 cụm A/B/C · lấy trích dẫn nguyên văn · gợi ý tình huống cho bộ câu thử (`eval/benchmark.csv`). **Không** dùng làm input cho công cụ của agent (agent đọc đơn giả, xem Dataset 2). |
| Từ đâu | Nhóm tự cào review công khai trên Google Play (không phải data BTC cấp). 3 app: Shopee 622 · Lazada 361 · Tiki 37 dòng. Cột `cach_lay` cho biết thứ tự lấy: "mới nhất" 854 dòng · "liên quan nhất" 166 dòng (chỉ Shopee). Công cụ / script cào: __ *(nhóm ghi tên)* |
| Xử lý những bước gì | **Lọc:** chỉ giữ review 1–3★, ngày 26/08 – 26/11/2026 · **Làm sạch:** bỏ trùng theo `review_id` (kiểm lại: 0 dòng trùng) · **Gắn nhãn:** `chu_de` (14 mã: GIAO, HUY, CSKH, VOUCHER…, có thể nhiều mã/dòng, 365 dòng không có mã) → cờ `giao_hoac_huy` (0/1) → `cho_hong_tu_khoa` (mã chỗ hỏng P1–P10, gắn theo từ khoá) → `nhan_tay_vong_truoc` (nhãn gắn tay, có ở 140/252 dòng giao/huỷ) · **Ẩn danh:** không giữ tên/avatar người viết; vẫn còn `review_id` và `link` về review gốc · Script đếm: __ *(chưa có trong repo — cần thêm, vd `evidence/count.py`)* |
| Số dòng / số đoạn | **1.020 dòng** · 1★ 555 · 2★ 266 · 3★ 199 · Có nhắc giao/huỷ: **252/1.020 (24,7%)** |
| Phiên bản / ngày lấy | Review từ 26/08/2026 đến 26/11/2026 · file lấy ngày 27/11/2026 · theo tháng: 08: 24 · 09: 138 · 10: 355 · 11: 503 dòng |
| Nhãn | **thật** (review công khai của người dùng thật) · nhãn chủ đề do nhóm gắn |
| Giới hạn | (1) **Lệch về người bức xúc:** chỉ người chủ động viết review 1–3★, không đại diện cho người mua bình thường → cần khảo sát ≥ 20 người (`canvas.md` §7). (2) **Lệch thời gian:** dồn về tháng 11 (503/1.020) vì lấy theo "mới nhất", tháng 8 chỉ 24 dòng. (3) **Lệch app:** Tiki chỉ 37 dòng, không đủ để so sánh giữa sàn; 166 dòng "liên quan nhất" chỉ có ở Shopee. (4) **Nhãn từ khoá chưa kiểm hết:** `cho_hong_tu_khoa` có ở 227/252 dòng giao/huỷ, nhãn tay chỉ phủ 140/252 dòng và trong số đó chỉ 41 dòng trùng khớp với nhãn từ khoá → con số từng cụm (A 106, B 120, C 69) là ước lượng, cần kiểm tay thêm. (5) Nhiều review rất ngắn (141 dòng ≤ 3 từ), không đủ ngữ cảnh. (6) Review cho biết người mua **than gì**, không cho biết đơn thật đã đi thế nào (không có tracking). |

**Bảng mã chỗ hỏng** (theo `canvas.md` §2, số = số dòng mang mã đó trong `cho_hong_tu_khoa`):

| Mã | Chỗ hỏng | Dòng | Cụm |
|---|---|---|---|
| P1 | Trễ, ngày dự kiến bị dời liên tục | 93 | A |
| P2 | Nằm kho/bưu cục nhiều ngày, tracking đứng yên hoặc sai | 37 | A |
| P6 | Hệ thống tự huỷ đơn (không lý do, "giao dịch bất thường", khi dùng voucher) | 73 | B |
| P3 | Shipper tự hoàn hàng, báo "khách từ chối nhận" | 42 | B |
| P7 | Shop huỷ đơn, không gửi hàng, hết hàng | 15 | B |
| P4 | Báo "đã giao" nhưng chưa nhận / mất hàng | 14 | B |
| P8 | Hối giao, CSKH, bot không có tác dụng | 43 | C |
| P5 | Không liên lạc được shipper | 27 | C |
| P9 | Bồi thường không tương xứng | 5 | C |
| P10 | Phí vận chuyển *(chưa định nghĩa trong canvas — nhóm xác nhận)* | 12 | — |

**Lưu ý commit:** file chứa nội dung review công khai, không có tên người viết. Nếu nhóm/BTC coi cột `link` + `review_id` là truy được về người viết thì xoá 2 cột này trước khi commit. `canvas.md` đang trỏ tới `evidence/buyer_reviews_3months.csv` — cần sửa thành `data/buyer_reviews_3months.csv`.

## Dataset 2 · Đơn hàng giả lập + bảng chính sách giả *(chưa tạo)*

| | |
|---|---|
| Dùng để làm gì | Nguồn cho công cụ tra đơn/tracking và tính đền bù trong `codebase/tools.py` · bộ câu thử `eval/benchmark.csv` (30–50 tình huống có đáp án) |
| Từ đâu | Nhóm tự sinh có seed (BTC không cho dùng dữ liệu đơn thật). Tình huống lấy cảm hứng từ cụm A/B/C ở Dataset 1 |
| Xử lý những bước gì | Sinh bằng script `__` · seed `__` · gồm: lịch sử tracking, lịch sử dời ngày dự kiến, đơn vị vận chuyển, giá trị đơn, voucher; bảng chính sách: SLA, mức đền theo số ngày trễ, ngưỡng chuyển người |
| Số dòng / số đoạn | Dự kiến 30–50 đơn · đã tạo: __ |
| Phiên bản / ngày lấy | __ |
| Nhãn | `synthetic` |
| Giới hạn | Do nhóm tự dựng nên **không phải bằng chứng pain**; phân bố tình huống do nhóm chọn (cố ý nhiều ca khó: trễ 1 ngày, dời ngày 3 lần, nằm kho 5 ngày, báo "đã giao" chưa nhận, huỷ vì "giao dịch bất thường", khách doạ 1★ đòi đền thêm), không phản ánh tỉ lệ thật. Bảng chính sách là giả, không phải chính sách của sàn nào |

**Data `synthetic`:** cách sinh (prompt / script): __ · seed: __ · người kiểm: __ · số dòng đã kiểm tay: __/__
