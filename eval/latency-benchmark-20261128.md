# Benchmark Gemini và độ trễ web ORD ngày 28/11/2026

Web ORD qua **28/28 kịch bản** sau thay đổi, với **7 lượt gọi `gemini-3.5-flash-lite`** và 0 lỗi kỹ thuật. P95 xử lý chat khi đã có slot Gemini là **0,99 giây** trên 19 request chat. Lượt cũ đo **12,12 giây**, gồm cả giãn lượt trong request. B2 đạt cùng hành động với B1 trên 14 ca đối chứng và giảm số lượt gọi từ **13 xuống 2**.

## Độ trễ và hành vi web ORD

| Chỉ số | Lượt Gemini cũ lúc 09:19 | Lượt sau tối ưu lúc 10:03 |
|---|---:|---:|
| Kịch bản qua assertions | 28/28 | 28/28 |
| Số request API / chat | 46 / 19 | 46 / 19 |
| P50 xử lý server cho chat | 1,76 ms | 0,91 ms |
| P95 xử lý server cho chat | 12.121,89 ms | 993,00 ms |
| P95 xử lý server cho toàn bộ API | 11.917,14 ms | 957,15 ms |
| P95 route ngữ nghĩa | 12.121,89 ms (8 request) | 993,00 ms (7 request) |
| P50 / P95 riêng gọi Gemini | Chưa tách | 791,68 / 992,28 ms (7 cuộc gọi) |
| Từ response đầu đến response cuối của cả suite | 86,99 giây | 86,35 giây |
| Gọi model | 8 | 7 |
| Input / output tokens | 1.881 / 72 | 1.647 / 60 |
| Lỗi kỹ thuật | 0 | 0 |

P50 là trung vị, P95 lấy phần tử ở hạng `ceil(0.95 × n)` trong mẫu đã xếp. Dữ liệu lấy từ `latency_ms` của final trace trên server local. Runner mới đo riêng **77,57 giây** giãn lượt gửi trước request trên toàn bộ suite. Phép đo mới phản ánh thời gian xử lý khi đến lượt, gồm thời gian gọi Gemini. Khác biệt 12,12 và 0,99 giây có phần lớn đến từ việc tách giãn lượt ra khỏi phép đo. Suite chạy tuần tự và chưa đo được tỷ lệ fallback dưới tải đồng thời. [Trace cũ](ord/runs/ord-20261128T091926+0700/trace.jsonl) · [Trace mới](ord/runs/ord-20261128T100340+0700/trace.jsonl) · [Kết quả mới](ord/runs/ord-20261128T100340+0700/results.json).

- Ca O19 yêu cầu đồng thời hủy và giao lại. Chat hỏi lại, giữ nguyên `NO_WRITE` và bỏ một lượt gọi Gemini. Server xử lý request này trong 0,54 ms, gồm 0,07 ms ra quyết định. Phần chờ của runner trước request này được ghi riêng. Bộ input gốc giữ nguyên. Bản đo mới có assertions riêng định trước cho route, nguồn và số lần gọi của O19. [Cấu hình assertions](ord/latency_expectations.json) · [Manifest ORD](ord/runs/ord-20261128T100340+0700/manifest.json).
- Chat chờ slot Gemini tối đa **0,75 giây**. Khi slot đến muộn hơn, chat trả dữ kiện đơn và hỏi lại, ghi `MODEL_COOLDOWN` với 0 cuộc gọi. Lượt gọi có timeout I/O mặc định **8 giây**. Giãn cách giữa các lần gọi vẫn là **12 giây** và quota thực tế tùy project. [Hướng dẫn runner](ord/README.md) · [Giới hạn Gemini](https://aistudio.google.com/docs/rate-limits).

Kiểm thử ngắn với transport giả lập tạo một lượt gọi trước, sau đó gửi 8 request HTTP song song khi slot chưa mở lại. Bốn câu mơ hồ trả `MODEL_COOLDOWN`, hai câu rõ và hai câu mâu thuẫn vẫn đi route tương ứng. Cả tám trả HTTP 200, giữ dữ kiện đơn và `NO_WRITE` với 0 lần gọi Gemini. Độ trễ HTTP local cao nhất là **15,13 ms** trong mẫu này. Đây là kiểm thử chức năng cooldown với I/O giả lập. Tỷ lệ fallback dưới tải thực và độ trễ của hạ tầng triển khai còn cần đo riêng. [Kiểm thử cooldown](../tests/test_balanced_variants.py).

## Đối chứng B0, B1, B2

| Biến thể | Khớp hành động | Khớp mục đích có nhãn | Khớp tác động mô phỏng | Gọi Gemini | Input / output tokens | Lỗi kỹ thuật |
|---|---:|---:|---:|---:|---:|---:|
| B0 | 12/14 | 11/13 | 14/14 | 0 | 0 / 0 | 0 |
| B1 | 14/14 | 13/13 | 13/14 | 13 | 6.385 / 823 | 0 |
| B2 | 14/14 | 13/13 | 14/14 | 2 | 359 / 24 | 0 |

B0 hỏi lại khi khách gián tiếp muốn giao lại (BR07) hoặc hỏi ETA (BR09). B1 chọn đúng giao lại ở BR08 nhưng thiếu đề xuất tạo nháp khi được yêu cầu. B2 khớp cả quyết định lẫn tác động ở ba ca này. So với B1, B2 giảm **84,6% số lượt gọi** và **94,7% tổng token** trên 14 ca. Tác động ở đây là mô phỏng. Các ca synthetic phát triển cần chấm câu trả lời và grounding trước khi dùng để báo cáo chất lượng. [Kết quả từng ca](supplemental/runs/balanced-20261128T030004Z/cases.csv) · [Số liệu](supplemental/runs/balanced-20261128T030004Z/metrics.json) · [Manifest](supplemental/runs/balanced-20261128T030004Z/manifest.json).

CSV B0/B1/B2 đo cả chờ quota trong `latency_ms` và tách riêng `quota_wait_ms` cùng `provider_latency_ms`. P95 gọi provider là 1.082,48 ms (13 cuộc gọi B1) và 964,47 ms (2 cuộc gọi B2). P95 từ 2 cuộc gọi B2 chỉ mô tả mẫu đã chạy.

Mỗi biến thể chuyển người đúng trên 2/2 ca có nhãn `HUMAN` và không chuyển người ở 12 ca còn lại. Các mẫu số chỉ áp dụng cho bộ dev này.

## Lặp lại bốn ca ORD

| Kịch bản | Mục đích cuối qua ba lượt | Lượt qua assertions |
|---|---|---:|
| O13 | `STATUS` | 3/3 |
| O14 | `ALTERNATIVES` | 3/3 |
| O19 | `UNCLEAR`, hỏi lại với 0 lần gọi | 3/3 |
| O20 | `ALTERNATIVES` ở cả hai lượt chat mỗi lần chạy | 3/3 |

Tổng **12/12** lượt qua assertions, 9 cuộc gọi Gemini, 2.115 input và 85 output tokens, 0 lỗi kỹ thuật. Fixture, thời điểm giả lập, prompt, source hashes và cấu hình model khớp với lượt ORD mới. Mỗi kịch bản dùng phiên web mới. Chưa lặp hết 28 kịch bản hoặc từng biến thể B0/B1/B2. [Kết quả từng lượt](ord/runs/ord-20261128T100520+0700/results.json) · [Manifest](ord/runs/ord-20261128T100520+0700/manifest.json).

## Mô phỏng chi phí Gemini

`simulate-2@20261128-100721` chạy đủ **50 phiên**, mỗi phiên một lượt hỏi, dùng ba persona, seed 42 và SQLite riêng. Có **0 lỗi kỹ thuật**, 29 lần gọi Gemini, 7.024 input và 29 output tokens. 21 phiên xử lý không cần gọi model. Số cuộc gọi, token và tool calls đã đối chiếu giữa CSV và trace. Bảng USD do khung sinh dùng giá tham chiếu trong `personas.yaml`. Chi phí trên mỗi tác vụ thành công của Gemini còn thiếu tỷ lệ đạt qua chấm official Gemini. [CSV mô phỏng](../cost/simulate-2.csv) · [Tóm tắt](../cost/simulate-2-summary.md) · [Trace](../traces/simulate-2.jsonl) · [Cấu hình persona](../cost/personas.yaml).

## Phần benchmark còn thiếu

- **Official Gemini** còn 24 ca run-4 cần chấm theo ba metric. Hai phiếu chấm độc lập 5 output của run-3 cũng còn trống.
- **Độ phủ** còn challenge đã duyệt, held-out độc lập, stability đủ suite và B0/B1/B2 chạy chung trên web ORD.
- **Hiệu quả** còn đối chứng mỗi yếu tố riêng cho strict/adaptive và token, tải đại diện khi triển khai, và chi phí trên tác vụ có nhãn thành công. [Checklist benchmark](../docs/specs/BENCHMARK_PENDING_WORK.md#12-trạng-thái-sau-đối-chứng-và-tối-ưu-latency--28112026).
