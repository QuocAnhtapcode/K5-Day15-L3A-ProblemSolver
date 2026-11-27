# Đếm pain từ review Google Play

**Mẫu đã có trong repo.** Nhóm thu tại Google Play ngày 27/11/2026 theo hồ sơ dữ liệu sẵn có. Chọn review công khai 1–3★ của app người mua, ngày review 26/08–26/11/2026. Mẫu gồm 854 bản ghi xếp theo mới nhất và 166 theo liên quan nhất, nhóm thứ hai chỉ thuộc Shopee. Repo hiện không lưu tham số truy vấn hoặc script thu gốc để chạy lại việc chọn mẫu trực tuyến.

[Nguồn Shopee](https://play.google.com/store/apps/details?id=com.shopee.vn) · [Nguồn Lazada](https://play.google.com/store/apps/details?id=com.lazada.android) · [Nguồn Tiki](https://play.google.com/store/apps/details?id=vn.tiki.app.tikiandroid)

**Cách đếm.** Lấy toàn bộ 1.020 bản ghi duy nhất, kể cả 768 bản ghi cờ giao/huỷ = 0. Mã cột `giao_hoac_huy=1` là nhãn nhóm đã gắn cho chủ đề rộng, bao gồm giao hàng, huỷ/hoàn và một số ca phí giao hàng. Đọc tiếp các mã `cho_hong_tu_khoa` ở nhóm 252. Mỗi dòng được tính một lần trong mỗi cụm, có thể thuộc nhiều cụm. Không cộng các cụm để ra tổng.

| Cụm | Mã | Định nghĩa | Kết quả |
|---|---|---|---:|
| A | P1, P2 | Trễ, hẹn lại, hàng nằm kho hoặc tracking sai/đứng yên | 106/252 (42,1%) |
| B | P3, P4, P6, P7 | Hoàn/hủy một chiều hoặc báo đã giao khi người mua chưa nhận | 120/252 (47,6%) |
| C | P5, P8, P9 | Không liên lạc được, hối giao/CSKH không hiệu quả, đền bù bị phản ánh | 69/252 (27,4%) |

**Chạy lại phép đếm** bằng `python evidence/count_reviews.py`. Script đọc [mẫu có nhãn](../data/buyer_reviews_3months.csv), kiểm ID trùng và in phân bố, tỷ lệ và độ trùng toàn bộ tập nhãn. 41/140 dòng đã có nhãn tay khớp hoàn toàn với nhãn từ khoá. Cần đọc lại các trường hợp lệch trước khi dùng số theo cụm làm chỉ báo chính xác. Xem trích đoạn đã lược thông tin định danh trong [tổng hợp](summary.md).
