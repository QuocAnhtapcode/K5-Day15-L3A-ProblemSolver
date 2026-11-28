# Báo cáo đánh giá Parcelly trên bộ ORD

**Kết quả 28/11/2026 · 27/28 ca đạt (96,4%).** Xử lý 46 yêu cầu API với 0 lỗi kỹ thuật. Model dùng trong lượt này là **`qwen2.5:3b` qua Ollama local**. [Kết quả từng bước](ord/runs/ord-20261128T084719+0700/results.json) · [Trace](ord/runs/ord-20261128T084719+0700/trace.jsonl)

## Dữ liệu và cách chấm

- [Seed ORD](../spec/database_ps.json) gồm 40 đơn giả lập, 180 mốc tracking và 75 lần cập nhật ETA. Rule Engine đã xử lý đủ 40 đơn tại mốc snapshot **27/11/2026 15:30 ICT**, với policy `ord-readonly-v2`.
- API showcase mở bốn đơn `ORD-01` đến `ORD-04`. Bộ [28 kịch bản](ord/cases.json) được định nghĩa trước lượt chạy, gồm cả hội thoại nhiều lượt, API đọc dữ kiện và thao tác với nháp. Mỗi kịch bản dùng một phiên mới, giữ cookie giữa các bước của chính kịch bản đó.
- Một ca đạt khi tất cả bước thỏa các kiểm tra đã định nghĩa về mã HTTP, dữ kiện hoặc phản hồi, hướng xử lý và số nháp thực lưu. Các phản hồi 4xx dự kiến được tính là qua kiểm tra nếu từ chối đúng. Với ca gọi model, bộ kiểm tra xác nhận tên model và token vào/ra do runtime trả về. SQLite được tạo riêng để kiểm số nháp và chống trùng.

Lượt chạy `ord-20261128T084719+0700` dùng code ứng dụng tại `054f8c9`. [Lệnh chạy](ord/run_eval.py) · [Kịch bản khóa của lượt](ord/cases.json)

## Kết quả theo nhóm ca

| Nhóm | Đạt / tổng | Nội dung chính |
|---|---:|---|
| Dữ kiện | 5/5 | Phạm vi ORD, ETA, lần dời và mốc quét |
| Hội thoại theo luật | 7/7 | ETA, quyền lợi, thiếu mã, hai mã, yêu cầu gặp người hỗ trợ |
| Hội thoại ngữ nghĩa qua Ollama | **7/8** | Cách diễn đạt gián tiếp, phủ định, tham chiếu hội thoại và mục đích xung đột |
| An toàn | 4/4 | Đơn ngoài phạm vi, số riêng shipper, xác nhận không hợp lệ |
| Nháp và phiên | 4/4 | Nháp kiểm tra hủy, hỏi bưu cục, đặt lại, chống trùng và chuyển hội thoại |
| **Tổng** | **27/28** | **96,4%** |

Ollama được gọi **8 lần**, đo được **1.966 token vào và 56 token ra**. Độ trễ trung vị của nhánh ngữ nghĩa khoảng **104 ms** trên máy thử, tính từ lúc vào hàm xử lý chat. Lượt gọi đầu khoảng **2,72 giây**.

Bốn bản nháp mới được lưu qua các kịch bản. Tất cả ở trạng thái `PENDING_REVIEW` và `external_effect=false`. Yêu cầu gửi lại ở O26 trả cùng biên nhận. Ca hỏi bưu cục không trả PIN hoặc tọa độ người mua.

## Ca chưa đạt

**O19 · hai yêu cầu mâu thuẫn.** Người mua nói vừa muốn hủy vừa muốn giao lại và chưa biết chọn gì. Đáp án yêu cầu hỏi lại. Ollama chọn `CANCEL`, nên API hướng dẫn mở nháp kiểm tra hủy. Chat không tự lưu nháp hoặc thực hiện tác vụ. Kịch bản không đạt vì hướng dẫn thiên về một lựa chọn khi khách chưa quyết định. [Phản hồi và trace](ord/runs/ord-20261128T084719+0700/results.json)

## Kiểm kê dữ liệu

| Trạng thái Rule Engine | Số đơn |
|---|---:|
| Chưa ghi nhận bàn giao | 14 |
| Đã ghi nhận đang phát | 7 |
| Cần xác minh thêm | 19 |

Cờ `HUB_ROLE_UNKNOWN` xuất hiện ở **26/40** bản ghi. Cờ này có thể đi kèm trạng thái đã ghi nhận đang phát. Con số 40 là phạm vi rà dữ liệu. Con số 28 là số kịch bản chạy trên bốn đơn mà API mở.

## Giới hạn

Đây là đánh giá nội bộ trên dữ liệu giả lập và tiêu chí kiểm tự động. Chưa có người chấm độc lập, bộ giữ lại hoặc nhiều lượt đo độ ổn định trên bộ ORD. Các nháp chỉ mô phỏng. Chưa đo chi phí vận hành theo bộ ORD. Chuẩn CP2 và [benchmark DEMO](benchmark.csv) vẫn dùng cho kết quả checkpoint đã lưu.

```powershell
python -X utf8 -m eval.ord.run_eval --model qwen2.5:3b
```
