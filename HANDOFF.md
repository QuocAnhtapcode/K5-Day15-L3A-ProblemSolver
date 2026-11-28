# Bàn giao phiên Parcelly

## Chạy demo

Từ thư mục gốc, chạy hai lệnh trong hai terminal riêng.

```powershell
python -m codebase.order_api
npm run dev
```

Cài phụ thuộc bằng `npm ci --prefix frontend` nếu checkout mới. Mở [demo cục bộ](http://127.0.0.1:5173/). API chạy cổng 8000 và Vite chuyển tiếp các yêu cầu `/api`.

- Trong `.env` ở gốc repo, cấu hình `MODEL_PROVIDER=anthropic`, `ANTHROPIC_MODEL=claude-haiku-5-5` và `ANTHROPIC_API_KEY`. Khởi động lại API sau khi sửa.
- Trong `frontend/.env.local`, đặt `VITE_MAPBOX_ACCESS_TOKEN` bằng public access token Mapbox bắt đầu bằng `pk.`. Khởi động lại Vite sau khi sửa. Mặc định dùng Mapbox Light.
- Hai tệp cấu hình trên nằm trong danh sách bỏ qua của Git. Xem [README](README.md) để biết thêm tùy chọn.

## Luồng đã triển khai

- [Rule Engine](codebase/rule_engine.py) tính trạng thái từ dữ liệu mẫu, chọn đầu mối và quyết định quyền tự lấy hàng hoặc hủy. Máy chủ kiểm tra lại điều kiện trước khi thực hiện thao tác.
- [API chat](codebase/order_api.py) hỗ trợ ba vai trò AI, Shop và Shipper. [Haiku](codebase/ai.py) tự soạn phản hồi dựa trên câu hỏi, lịch sử gần đây và dữ liệu đơn. Adapter đọc số token thật từ phản hồi Anthropic.
- Khi Haiku đề xuất đặt lại, máy chủ kiểm tra danh sách thay thế trước khi cho giao diện mở ghim. Hiện danh sách lấy hàng trùng tên từ đơn mẫu tại các shop hợp lệ trong bán kính 5 km. Rule Engine giới hạn tối đa hai shop. Hủy và hoàn tiền là thao tác mô phỏng. Đặt lại tạo bản nháp chờ duyệt.
- [Bản đồ](frontend/src/JourneyMap.tsx) dùng Mapbox GL JS và react-map-gl. Tuyến giao và tuyến đi bộ được tính sẵn bằng OSRM từ tọa độ demo. Bản đồ có ghim trạng thái, ghim shop thay thế và zoom bằng con lăn. Tuyến hiển thị là tuyến gợi ý giữa các mốc, dữ liệu bưu tá hiện có là ảnh chụp tại thời điểm ghi nhận.
- [Notebook Lazada](lazada_may_ham_sua.ipynb) đọc link trang sản phẩm hoặc HTML đã lưu và xuất CSV. Bộ trích xuất đã được thử bằng HTML mẫu. Lần chạy thử trang tìm kiếm không tìm thấy link trong HTML, nên chưa có CSV thực tế. Tọa độ chi nhánh và khả năng giao trong 2 giờ cần xác minh riêng.

## Cách thử nhanh

1. Hỏi **“ORD-01 bị chậm, có chỗ nào gần tôi bán máy hâm sữa tương tự và giao hỏa tốc không?”**. Kiểm tra ghim KidPlaza và thẻ sản phẩm trên bản đồ.
2. Chọn ORD-02 và bấm **Tự ra bưu cục lấy hàng**. Kiểm tra tuyến đi bộ 1,99 km và nút sao chép PIN demo.
3. Chọn ORD-03 để thử chuyển sang chat với bưu tá. Đưa chuột lên bản đồ và cuộn để kiểm tra zoom.

```powershell
python -m unittest discover -s tests -v
python run.py check
npm --prefix frontend run lint
npm run build:frontend
```

## Việc ưu tiên tiếp theo

1. Tạo danh mục sản phẩm riêng theo chi nhánh, bắt đầu với máy hâm sữa. Lưu loại sản phẩm, giá, tồn kho và thời điểm kiểm tra, link nguồn, tọa độ chi nhánh và bằng chứng về vùng hoặc thời gian giao.
2. Đối chiếu theo loại sản phẩm để có thể gợi ý khác thương hiệu. Khi ETA hỏa tốc chưa được xác minh cho điểm nhận, ghi rõ cần xác nhận. Cho phép người mua xem đường từ chi nhánh đến điểm nhận trước khi xác nhận hủy đơn cũ.
3. Bổ sung ca kiểm thử cho ORD-01 đặt lại, ORD-02 yêu cầu hủy sai điều kiện và sản phẩm thiếu dữ liệu hỏa tốc. Đo số lần gọi Haiku, token đầu vào, token đầu ra và thời gian phản hồi.
