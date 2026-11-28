# Problem Solver · Đơn trễ có căn cứ

Bản chạy thử Track D của nhóm L3A. Người mua hỏi về một đơn trễ hoặc kẹt. Hệ thống tra dữ liệu demo, giải thích trạng thái và chọn bước xử lý. Các yêu cầu vận chuyển, đền bù và nhân viên chỉ được lưu thành nháp cục bộ. [Thành viên](TEAMS.md) · [Spec](spec.md)

## Chạy trên máy

Cần Python ≥3.10 và Node.js phù hợp Vite. Cấu hình mặc định mới dùng Gemini có Free Tier; chưa bật billing và không có fallback trả phí.

```powershell
# Chỉ copy nếu chưa có .env; giữ key ở file local, không đưa lên Git.
Copy-Item .env.example .env
# Điền GEMINI_API_KEY trong .env bằng key từ project Free Tier.
python run.py
```

Nếu `.env` đã được cấu hình, bỏ bước copy. Môi trường shell có ưu tiên cao hơn `.env`; sau thay đổi cần khởi động lại API. Muốn dùng local hoàn toàn: cài Ollama, `ollama pull qwen2.5:3b`, đổi provider/model tương ứng. Hướng dẫn: [Gemini miễn phí](docs/gemini-free.md).

## Demo web · Parcelly

```powershell
# Terminal 1
python -m codebase.order_api
# Terminal 2, từ gốc repo
npm ci --prefix frontend
npm run dev
```

Mở [http://localhost:5173](http://localhost:5173). AI chỉ phân loại nhu cầu; code dựng nội dung có nguồn. Câu hỏi rõ dùng quy tắc, câu ngữ nghĩa chưa rõ mới gọi Gemini; API lỗi vẫn cho xem dữ kiện và không giả thành AI thành công.

- ORD-01: xem lịch dời, hỏi ETA khác hỏi hủy; xác nhận chỉ lưu nháp `PENDING_REVIEW`, có biên nhận SQLite và chống trùng.
- ORD-02: lần ghi nhận tại bưu cục, chưa biết hub role. Không suy đoán đang ở đó, không cấp PIN hoặc hứa được tự lấy.
- ORD-03: có sự kiện đang phát trong snapshot; không có GPS trực tiếp hay bưu tá thật tham gia chat.
- ORD-04: chưa ghi nhận bàn giao. Hội thoại với Shop là mô phỏng, chưa gửi tin ra ngoài.

Đây là phạm vi showcase tổng hợp bốn đơn synthetic do server cấp, **chưa phải xác thực người mua production**. Dataset ORD giữ clock riêng `27/11/2026 15:30 UTC+7`; benchmark official vẫn dùng DEMO và clock cũ. Bản đồ là vị trí được làm thô từ sự kiện, đường nối minh họa; không phải lộ trình trực tiếp. Điểm bán tham khảo chưa xác minh SKU/tồn kho/thời gian giao.

- **ORD-01** · Chat với Mekids, mở ghim KidPlaza, đi qua hộp thoại hủy và xem xác nhận hoàn tiền mô phỏng. Nút đặt lại lưu bản nháp chờ duyệt.
- **ORD-02** · Xem tuyến đi bộ theo mạng đường 1,99 km đến Bưu cục SPX Bạch Mai và sao chép PIN `8492`.
- **ORD-03** · Xem vị trí bưu tá, chuyển chat và thử chip hẹn nhận sau 17h.
- **ORD-04** · Xem tình trạng Shop chưa bàn giao và thử chuyển chat với Shop.

Web nạp [seed trong `spec/`](spec/database_ps.json) và cho phép truy cập bốn đơn trong kịch bản chung. Thời gian chẩn đoán cố định ở 15:30 ngày 27/11/2026 (UTC+7). Tác vụ hủy, hoàn tiền và bàn giao chỉ mô phỏng trong phiên. Giao diện hỗ trợ cũ vẫn truy cập được tại [/support](http://localhost:5173/support).

Rule Engine áp dụng [bộ luật nghiệm thu](spec/RULE_ENGINE_SPEC.md) khi seed và wireframe dùng nhãn hoặc số hiển thị khác nhau. Ví dụ ORD-03 đang đi giao, ORD-04 chưa bàn giao và chưa đủ điều kiện hủy. KidPlaza cách điểm nhận ORD-01 3,90 km theo tọa độ seed. Khoảng cách dùng để xét quyền tự lấy hàng của ORD-02 là 1,30 km theo đường chim bay. Các mặc định đang chờ chốt `OQ-01` đến `OQ-08` được đánh dấu trong `codebase/rule_engine.py`.
Dữ liệu runtime loại các nhãn `diagnosis`, `routing_actions`, map projection, PIN và contact cá nhân của seed. [Audit và quyết định](docs/tech/10-implementation-audit.md) · [Frontend](frontend/README.md). `/support` là giao diện mô phỏng cũ, không đại diện runtime hay kết quả mới.

```powershell
python -m unittest discover -s tests -v
python run.py check
npm --prefix frontend run lint
npm run build:frontend
python -m eval.supplemental.run_comparison --suite balanced --variants B0 B1 B2
```

Đối chứng tạo thư mục mới dưới `eval/supplemental/runs`. Suite `balanced` đo 14 ca dev và tác động mô phỏng của B0/B1/B2. Dùng `--suite demo` để tái lập cấu hình đối chứng checkpoint. Điểm official vẫn cần chấm đủ ba metric. [Protocol cân đối](docs/specs/BALANCED_ROUTING_SPEC.md) · [Benchmark](benchmark.md).

Ảnh sản phẩm là minh họa đã có trong repo. Không thực hiện hủy, hoàn tiền, cấp voucher hoặc liên hệ hãng/Shop thật.

Mapbox GL JS cần token công khai. Đặt `VITE_MAPBOX_ACCESS_TOKEN=pk....` trong `frontend/.env.local` rồi khởi động lại Vite. Kiểu bản đồ mặc định là Mapbox Light. Có thể chuyển sang Streets bằng `VITE_MAPBOX_STYLE=mapbox://styles/mapbox/streets-v12`. Vite đưa các biến `VITE_*` vào trình duyệt, vì vậy chỉ dùng token Mapbox công khai. [Tài liệu token Mapbox](https://visgl.github.io/react-map-gl/docs/get-started/mapbox-tokens)

Các tuyến demo trên bản đồ được tính trước từ các điểm giao nhận bằng OSRM/FOSSGIS và dữ liệu OpenStreetMap. Tuyến giao dùng hồ sơ ô tô, tuyến tự lấy dùng hồ sơ đi bộ. Đây là tuyến gợi ý từ tọa độ demo. [Nguồn định tuyến](https://routing.openstreetmap.de/about.html).

## Hồ sơ checkpoint

[Nội dung dán vào form CP2–CP4](docs/checkpoints.md)

| Mốc | Tài liệu |
|---|---|
| CP2 | [Canvas](canvas.md) · [Spec §4 và §7](spec.md) · [Benchmark](eval/benchmark.csv) · [Metric](eval/metric_spec.yaml) · [Data card](data/DATA_CARD.md) |
| CP3 | [Tổng hợp pain](evidence/summary.md) · [Lượt 1](eval/run-1.csv) · [Trace](traces/run-1.jsonl) |
| CP4 | [Báo cáo 2 lượt](eval/report.md) · [Mô phỏng 50 phiên](cost/simulate-1-summary.md) · [Chi phí](cost/cost-estimate.md) · [Slide PDF](demo-slides.pdf) |

```
python evidence/count_reviews.py
python run.py check
python run.py eval --try
python run.py score eval/run-1.csv
python run.py score eval/run-2.csv
python run.py simulate --rate-from eval/run-2.csv
```

`python run.py eval` tạo lượt đánh số tiếp theo. Khi có lượt mới, chấm cột `pass` và `ghi_chu` dựa theo metric cố định rồi chạy `score`.

## Dữ liệu và dùng AI

Review Google Play đã có do nhóm thu dùng làm nguồn pain và gợi ý ý định. Runtime đọc 32 snapshot và bảng chính sách giả lập. Không kết nối hay tự động gửi tác vụ đến sàn, hãng vận chuyển hoặc hệ thống thật.

Codex hoàn thiện workflow, script, hồ sơ và kiểm tra đánh giá. Ollama chạy Qwen để chọn hướng trực tiếp trong demo, đánh giá và mô phỏng. Khâu xác nhận nghiệp vụ và chấm chéo của nhóm chờ thực hiện. [Khai báo chi tiết](docs/ai-usage.md)
