# Data card

| Dữ liệu | Phiên bản · nguồn | Số lượng và xử lý | Công dụng |
|---|---|---|---|
| Review công khai có nhãn | [buyer_reviews_3months.csv](buyer_reviews_3months.csv) · nhóm lấy ngày 27/11/2026 từ Google Play | 1.020 review 1–3★ từ 26/08 đến 26/11. Shopee 622, Lazada 361, Tiki 37. 0 ID trùng. Nhãn do nhóm gắn. Bản trích dẫn bỏ tên và định danh người viết. | Đếm pain bằng [script](../evidence/count_reviews.py), trích đoạn công khai, phỏng theo nhu cầu cho 13 câu thử. Runtime chỉ nhận câu hỏi demo và snapshot giả. |
| Đơn hàng và tracking `synthetic` | [demo_orders.json](demo_orders.json) · sinh từ [script](generate_orders.py), seed 42, ngày 27/11/2026 | 32 snapshot, 16 biên nghiệp vụ thiết kế tay và 16 biến thể gieo seed. Có chủ sở hữu giả, cam kết gốc, lịch sử ETA, sự kiện quét và mốc dịch chuyển, trạng thái và cờ quyền lợi. | Tra cứu bằng mã DEMO. Không có tên người mua, mã thật, địa chỉ, điện thoại hay dữ liệu thanh toán. |
| Chính sách `synthetic` | [delay_policy.json](delay_policy.json) · `delay-demo-v1` · đồng hồ 10:00 ICT 27/11/2026 | Mốc trễ 24/72/120h, tracking cũ >48h, kẹt >72h, trần nháp 30.000 VND. | Tính từ cam kết gốc và dữ liệu demo. Dùng riêng cho hackathon. |
| Benchmark | [benchmark.csv](../eval/benchmark.csv) · 24 câu độc lập | 10 thường, 11 khó, 3 từ chối. 13 câu phỏng theo review công khai, tất cả mã đơn đều giả. Cột source ghi bản ghi hoặc lý do tự viết. | Cùng bộ câu và đáp án cho cả hai lượt. |

**Giới hạn.** Mẫu review chỉ gồm người viết đánh giá thấp, 503/1.020 dòng thuộc tháng 11, 166 dòng xếp theo “liên quan nhất” chỉ thuộc Shopee. Mẫu gắn tay và nhãn từ khoá trùng toàn bộ ở 41/140 bản ghi. Chưa lưu công cụ thu ban đầu. Phân bố fixture do thiết kế để kiểm ca biên và không đại diện cho phân bố đơn thực tế. Tình huống đã được Codex kiểm qua benchmark và trace, chưa ghi nhận người rà độc lập.
