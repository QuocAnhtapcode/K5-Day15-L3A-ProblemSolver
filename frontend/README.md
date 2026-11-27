# Parcelly — frontend hỗ trợ đơn trễ/kẹt

React + TypeScript + Vite, giao diện tiếng Việt. Đây là **frontend demo**, chưa nối với backend/LLM của repo hoặc API sàn. Không dùng kết quả UI làm kết quả benchmark chính thức.

## Chạy local

Yêu cầu Node.js phù hợp với Vite trong `package.json` (Node 22.12+ hoặc nhánh 20.19+); đã kiểm tra với Node 22.19.0.

Từ thư mục gốc repo:

```powershell
npm --prefix frontend ci
npm run dev
```

Mở địa chỉ Local Vite in ra, mặc định `http://localhost:5173`. Nếu dependencies đã cài, chỉ cần `npm run dev`.

Build và xem bản production:

```powershell
npm run build:frontend
npm run preview:frontend
```

Cũng có thể chạy `npm run dev`, `npm run build`, `npm run preview` ngay trong `frontend/`. Bản build ở `frontend/dist/`, đã được ignore.

## Chức năng hiện có

- Danh sách 4 đơn giả lập, tìm theo mã/tên/shop, lọc trạng thái, xem lịch sử cập nhật.
- Trò chuyện riêng theo đơn, nhập câu hỏi hoặc dùng gợi ý ngày giao/quyền lợi/kiểm tra/gặp nhân viên.
- Ca minh họa: trễ 72 giờ, tracking cũ không có ETA, hệ thống báo giao nhưng khách chưa nhận, quyền lợi vượt trần demo.
- Tạo nháp quyền lợi, kiểm tra vận chuyển hoặc hỗ trợ nhân viên; chống trùng nháp đang chờ theo đơn và loại trong phiên UI.
- Xem/hủy đề nghị, bộ đếm tự cập nhật; điều hướng mobile, thông tin demo và hướng dẫn.

Nháp và chat chỉ nằm trong bộ nhớ React. Tải lại trang sẽ reset; chưa có lưu bền, phiên người dùng được xác thực, transaction, TTL hoặc kiểm chống trùng phía server cho frontend. Mọi đề nghị là `PENDING_REVIEW`, chưa gửi ra ngoài. Phản hồi mô phỏng dùng quy tắc đơn giản, không phải bộ hiểu tiếng Việt hoặc guardrail sản phẩm thật.

## Nơi nối backend sau này

| File | Trách nhiệm |
| --- | --- |
| `src/App.tsx` | Màn hình đơn hàng, chat, đề nghị và điều hướng |
| `src/data/demo.ts` | Fixture synthetic, formatter và phép tính minh họa |
| `src/services/support.ts` | Adapter `requestSupport(order, text, goal?)`, kiểu `Reply`, `Draft`, `Goal` |
| `src/App.css`, `src/index.css` | Bố cục responsive và nhận diện tạm Parcelly |

Khi có HTTP API với contract được thống nhất, thay adapter mô phỏng bằng API có xác thực; lấy order, facts, allowed/required action và draft receipt từ server. Chuyển phép tính tiền/quyền, kiểm ownership, version/TTL, chống trùng và tạo/hủy nháp về backend. Không tin giá trị frontend truyền lên, không gọi provider AI trực tiếp từ browser, không đặt API key trong biến `VITE_*`. Luồng Python `answer(text)` hiện có không bị frontend này sửa đổi.

Mốc fixture: **10:00 27/11/2026, UTC+7**, không phải dữ liệu vận chuyển trực tiếp. Bảng tiền minh họa theo đề xuất `delay-demo-v1` trong `docs/tech/02-workflow-policy.md`, chưa phải policy BA duyệt hay policy sàn. Fixture UI tách biệt với dữ liệu và bộ eval chính thức; mã DEMO giống nhau không bảo đảm snapshot giống nhau khi nối API.

Font Be Vietnam Pro tải từ Google Fonts; khi offline dùng Segoe UI/sans-serif. Icon dùng `lucide-react` đã có trong dependency; hình kiện hàng dựng bằng CSS.

## Kiểm tra đã thực hiện

- Build production gồm TypeScript check thành công.
- Kiểm tra UI trên trình duyệt: tạo nháp 30.000đ, không tạo trùng, hủy nháp, ca chưa nhận hàng, ca vượt trần 50.000đ, tracking cũ/ETA null, tìm kiếm không có kết quả, lọc 2 đơn giao trễ và hộp thông tin.
- Kiểm tra bố cục desktop 1440px và mobile 390px; đây là QA frontend, không phải lượt eval AI hoặc kết quả benchmark.

Không thêm dependency và không sửa runner Python của BTC.
