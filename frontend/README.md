# Parcelly · frontend đã nối API local

React + TypeScript + Vite, giữ thương hiệu/giao diện hiện có. Frontend gọi Python API cùng origin qua Vite proxy, không đọc `.env` gốc hoặc gọi Gemini trực tiếp.

```powershell
# Từ gốc repo, hai terminal
python -m codebase.order_api
npm ci --prefix frontend
npm run dev
```

Mở http://localhost:5173. API mặc định port 8000, Vite 5173. Nếu Vite đang chạy, dừng đúng tiến trình trước `npm ci` trên Windows vì native dependency có thể bị khóa. Cấu hình Gemini ở [hướng dẫn](../docs/gemini-free.md).

## Luồng đã tích hợp

- Bốn đơn ORD trong showcase synthetic server cấp; chọn đơn, chat theo đơn và bản đồ sự kiện được làm thô.
- Câu rõ dùng rules; câu chưa rõ dùng AI chọn goal theo schema, code dựng trả lời. “Kiểm chứng phản hồi” hiển thị usage/latency thật hoặc trạng thái lỗi.
- “Căn cứ dữ liệu” hiển thị source refs và clock snapshot. Lần ghi nhận cuối khác vị trí hiện tại, phân công khác đang phát.
- Hủy chỉ gửi nháp `PENDING_REVIEW` sau xác nhận và kiểm version/TTL; biên nhận từ SQLite. Chưa hủy đơn, chưa hoàn tiền. Chat vẫn dùng được sau khi lưu nháp.
- Hội thoại Shop/bưu tá là mô phỏng; không gửi tin ra ngoài. Không có số riêng/PIN nhận hàng/GPS trực tiếp. Điểm bán cùng tên sản phẩm chỉ tham khảo, chưa xác minh tồn kho/SKU/thời gian giao.
- Bưu cục thiếu role chưa được mở quyền tự lấy; API hỏi bưu cục chỉ tạo nháp xác minh, không cấp PIN.

Phạm vi bốn ORD là showcase tổng hợp nhiều chủ demo, không phải cơ chế xác thực owner production. Không đưa dữ liệu khách thật vào. Cookie giữ lựa chọn và lịch sử trong bộ nhớ server trong phiên tối đa một giờ; draft SQLite lưu local. Khởi động lại API mất session, không coi đó là cơ chế đồng bộ production.

## Kiểm tra

```powershell
npm --prefix frontend run lint
npm run build:frontend
python -m unittest discover -s tests -v
```

Đã kiểm responsive desktop 1440×1000 và mobile 390×844, chọn đơn, câu phủ định chỉ hỏi ETA, xác nhận nháp, biên nhận pending và nguồn dữ liệu. Các kiểm này không thay benchmark official hoặc hai người chấm. `/support` giữ giao diện demo cũ; không dùng các metric/fixture của trang đó làm bằng chứng runtime mới.

Thành phần chính: `OrderWorkspace.tsx`, `services/orders.ts`, `JourneyMap.tsx`; proxy ở `vite.config.ts`. Không thêm dependency mới; cài đúng lockfile đã có. Ảnh sản phẩm là asset minh họa đã có trong repo.
