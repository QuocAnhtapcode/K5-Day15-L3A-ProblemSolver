# Problem Solver · Đơn trễ có căn cứ

Bản chạy thử Track D của nhóm L3A. Người mua hỏi về một đơn trễ hoặc kẹt. Hệ thống tra dữ liệu demo, giải thích trạng thái và chọn bước xử lý. Các yêu cầu vận chuyển, đền bù và nhân viên chỉ được lưu thành nháp cục bộ. [Thành viên](TEAMS.md) · [Spec](spec.md)

## Chạy trên máy

Cần Python ≥3.10. Model thật chạy bằng Ollama local với `qwen2.5:3b`, không cần API key.

```powershell
ollama pull qwen2.5:3b
Copy-Item .env.example .env
python run.py
```

Mở Ollama trước nếu server local chưa chạy. Nếu đã có `.env`, chỉ kiểm hai giá trị `MODEL_PROVIDER=ollama` và `MODEL_NAME=qwen2.5:3b`. Đóng CLI bằng Enter trên hai dòng trống.

- **Cùng một đơn, hai nhu cầu:** “DEMO-1001 khi nào giao?” rồi “DEMO-1001 cho mình làm nháp bồi thường vì trễ”. Reply in tên model, số lần gọi và token thực tế.
- **Ca khó:** “App báo đã giao DEMO-1004 mà mình chưa nhận”. Hướng bắt buộc sang nhân viên xem xét. Nháp chờ duyệt, chưa có người nhận ca.
- **Thiếu ETA:** “DEMO-1002 lưu kho nhiều ngày rồi, kiểm tra hộ mình”. Chỉ hiện lần ghi nhận cuối và đường xử lý.
- **Khung CP2:** PowerShell `$env:MODEL_PROVIDER='fake'`, chạy `python run.py`. Khôi phục model thật bằng `$env:MODEL_PROVIDER='ollama'`. Trên macOS/Linux thay bằng `MODEL_PROVIDER=fake python run.py`.

Nháp lưu trong `.demo-state/drafts.sqlite`. Khi chạy lại eval/chi phí có thể đặt `DRAFT_DB` đến một file SQLite trống để biệt lập nháp. Mỗi lượt gọi chỉ nhập câu hỏi và mã đơn giả.

## Demo web · Trợ lý minh bạch đơn hàng

Khởi động API và giao diện ở hai cửa sổ terminal từ thư mục gốc.

```powershell
# Terminal 1
python -m codebase.order_api

# Terminal 2
npm ci --prefix frontend
npm run dev
```

Mở [http://localhost:5173](http://localhost:5173). Chat web hỗ trợ Ollama và Claude Haiku. Để dùng Haiku, đặt các biến sau trong tệp `.env` ở thư mục gốc, rồi khởi động lại API.

```dotenv
MODEL_PROVIDER=anthropic
ANTHROPIC_MODEL=claude-haiku-5-5
ANTHROPIC_API_KEY=your-new-key
```

Với cấu hình này, câu hỏi, lịch sử gần đây và dữ liệu đơn dùng để trả lời được gửi đến Anthropic. Agent tự soạn phản hồi dựa trên câu hỏi, lịch sử và dữ liệu đơn. Rule Engine kiểm soát các thao tác của người mua.

- **ORD-01** · Chat với Mekids, mở ghim KidPlaza, đi qua hộp thoại hủy và xem xác nhận hoàn tiền mô phỏng. Nút đặt lại lưu bản nháp chờ duyệt.
- **ORD-02** · Xem tuyến đi bộ theo mạng đường 1,99 km đến Bưu cục SPX Bạch Mai và sao chép PIN `8492`.
- **ORD-03** · Xem vị trí bưu tá, chuyển chat và thử chip hẹn nhận sau 17h.
- **ORD-04** · Xem tình trạng Shop chưa bàn giao và thử chuyển chat với Shop.

Web nạp [seed trong `spec/`](spec/database_ps.json) và cho phép truy cập bốn đơn trong kịch bản chung. Thời gian chẩn đoán cố định ở 15:30 ngày 27/11/2026 (UTC+7). Tác vụ hủy, hoàn tiền và bàn giao chỉ mô phỏng trong phiên. Giao diện hỗ trợ cũ vẫn truy cập được tại [/support](http://localhost:5173/support).

Rule Engine áp dụng [bộ luật nghiệm thu](spec/RULE_ENGINE_SPEC.md) khi seed và wireframe dùng nhãn hoặc số hiển thị khác nhau. Ví dụ ORD-03 đang đi giao, ORD-04 chưa bàn giao và chưa đủ điều kiện hủy. KidPlaza cách điểm nhận ORD-01 3,90 km theo tọa độ seed. Khoảng cách dùng để xét quyền tự lấy hàng của ORD-02 là 1,30 km theo đường chim bay. Các mặc định đang chờ chốt `OQ-01` đến `OQ-08` được đánh dấu trong `codebase/rule_engine.py`.

```powershell
python -m unittest discover -s tests -v
npm --prefix frontend run lint
npm run build:frontend
```

Ảnh sản phẩm là minh họa tạo bằng ImageGen tích hợp. Ảnh nguồn gồm bốn ô studio, lần lượt là máy hâm sữa, nồi chiên không dầu, tai nghe chụp tai và áo khoác gió, mỗi ô một sản phẩm ở giữa trên nền pastel, không logo và chữ.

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
