# Parcelly · Định tuyến câu hỏi và Rule Engine ngày 28/11/2026

Phạm vi triển khai lấy yêu cầu sửa regex, luật và benchmark làm chính. Hai SPEC được dùng để đối chiếu lỗi, chọn phạm vi và đặt tiêu chí kiểm thử. V3 bổ sung các họ câu đời thường của V2. Candidate triển khai ở working tree của nhánh `feature/test-benchmark-trace-rule-engine`, base `c2f8146`. Các manifest nhận diện nội dung thực chạy bằng SHA raw và LF. Dữ liệu ORD là tổng hợp, đồng hồ cố định 27/11/2026 15:30 ICT, policy `ord-readonly-v2`. DEMO official có fixture, policy và luồng chấm riêng.

## Thay đổi đã kiểm thử

| Hạng mục V2/V3 | Lỗi tái hiện | Thay đổi và bằng chứng |
|---|---|---|
| T01A/B | “Hàng tôi đâu”, câu không dấu, “sao lâu thế”, hỏi phương án chưa được nhận diện. Hỏi khả năng chatbot có thể bị chuyển người | Regex theo họ câu, đối chiếu ranh giới từ, tiền tố phủ định và chủ thể. Câu hỏi về kết quả hủy được nhận là thông tin. Tranh chấp đã giao/chưa nhận có hai thứ tự diễn đạt. Có IDs để tra trace. [Parser](../codebase/intent.py) |
| T01B sau live | Gemini hiểu “Shop ở đâu?” thành tự lấy hàng và “Nhân viên giao hàng đâu?” thành gặp người | Hỏi riêng vị trí Shop hoặc bưu tá đi nhánh làm rõ, 0 lần gọi. Shop chỉ có tên xác minh. Bưu tá chỉ có dữ kiện tracking của kiện. Câu yêu cầu tìm Shop khác và follow-up vẫn theo luồng tương ứng. [Bộ thử location scope](../eval/supplemental/common_queries/location_scope.jsonl) |
| T01C/T03 | Khi provider lỗi, phản hồi chung yêu cầu gửi lại. Đơn kết thúc có thể hiện pin kẹt và kênh liên hệ mặc định | Khi lỗi, trả phần dữ kiện đã đọc được rồi hỏi một câu cụ thể nếu mục đích còn mơ hồ. Tách sai schema, phủ định và xung đột định tuyến. Câu hỏi riêng tư vẫn hỗ trợ phần được phép, kể cả hướng dẫn CSKH khi có tranh chấp. Đơn kết thúc có trạng thái nguồn và không ghim kẹt. [Chat](../codebase/order_chat.py) · [Projection](../codebase/order_workflow.py) |
| T02 | Thiếu ID shipper làm mất trạng thái đang phát. Scan cũ có thể che ngoại lệ. ETA lỗi hiển thị 0 lần dời và che trạng thái kết thúc | Tách trạng thái quan sát, mốc SLA gốc, tín hiệu scan và quyền thao tác. Bỏ mốc tương lai khỏi dữ kiện as-of, tránh chọn tùy ý hai mốc xung đột, giữ dữ kiện còn hợp lệ. Lịch dời không xác định dùng null, giao diện hiển thị chữ phù hợp. [Rule Engine](../codebase/rule_engine.py) |
| T04 | Bộ đếm cuộc gọi trộn admission với HTTP dispatch | Budget theo lượt chat bọc transport. Cooldown có 0 dispatch. Timeout và 429 tính 1 dispatch, giữ usage chưa biết. Giới hạn một dispatch và chặn redirect transport. TIMEOUT được ghi riêng trong metadata. [Adapter](../codebase/ai.py) · [Kiểm thử](../tests/test_ai.py) |
| T05 | Hai payload khác nhau có thể nhận lại cùng biên nhận mà không báo xung đột | So nội dung chuẩn hóa trong cùng transaction SQLite, trả 409 khi lệch. Payload giống nhau giữ cùng biên nhận. Assessment gắn với snapshot và policy, chat giữ NO_WRITE. [Kho nháp](../codebase/draft_store.py) · [Kiểm thử HTTP](../tests/test_order_api.py) |
| T06 | Trace chưa tách slot, provider và thời gian chờ lock | ID cấp đầu handler, thêm lock wait và thời gian trước khi append log. Trace chat có candidate/final goal, rule IDs, lỗi, attempts, usage và write status. Runner đo HTTP client gồm gửi/nhận JSON, tách pacing. [Trace](../codebase/decision_log.py) · [Runner](../eval/supplemental/common_queries/run.py) |

## Đối chứng đã lưu

| Run | Nguồn phản hồi | Kết quả |
|---|---|---|
| `baseline-20261128T052428Z` | Transport giả lập, 50 ca Common Query | 27/50 qua kiểm tra, 25 dispatch giả lập, 14 dispatch ở ca đã gắn nhãn không cần model. [Per-case](../eval/supplemental/common_queries/runs/baseline-20261128T052428Z/per-case.csv) |
| `candidate-stable-20261128T053405Z` | Transport giả lập, 50 ca × 3 trước bổ sung location scope | 150/150, 13 dispatch giả lập mỗi lượt, 0 dispatch ngoài nhóm cần thử ngữ nghĩa. Giữ 5 ca lỗi/phủ định mỗi lượt. [Metrics](../eval/supplemental/common_queries/runs/candidate-stable-20261128T053405Z/metrics.json) |
| `live-20261128T053247Z` | Gemini, 45 ca Common Query đủ điều kiện chạy thật | 43/45 qua assertions, 9 cuộc gọi, 2.039 input và 68 output tokens. Hai lỗi CQ07/CQ39 có Gemini trả goal không phù hợp. [Per-case](../eval/supplemental/common_queries/runs/live-20261128T053247Z/per-case.csv) |
| `scope-regression-20261128T064801Z` | Transport giả lập, 10 ca location scope × 3 sau bản sửa | 30/30 qua assertions, không tạo nháp. [Metrics](../eval/supplemental/common_queries/runs/scope-regression-20261128T064801Z/metrics.json) |
| `scope-live-20261128T064824Z` | Gemini, 10 ca location scope sau bản sửa | 10/10. Bốn ca hỏi vị trí Shop/bưu tá 0 cuộc gọi. Follow-up về điểm bán là ca duy nhất gọi Gemini, trả ALTERNATIVES và tốn 230 input, 12 output tokens. [Per-case](../eval/supplemental/common_queries/runs/scope-live-20261128T064824Z/per-case.csv) |
| `candidate-live-20261128T064851Z` | Gemini, 45 ca Common Query sau bản sửa | Runner khi đó ghi 41/45. Tính cả timeout ở CQ44 theo tiêu chí lỗi nghiêm hơn thì 40/45. CQ07/CQ39 đạt goal, đi CLARIFY với 0 gọi nhưng suite ban đầu giữ expectation SEMANTIC. CQ40/CQ42/CQ44 có timeout. [Per-case](../eval/supplemental/common_queries/runs/candidate-live-20261128T064851Z/per-case.csv) |
| `final-stub-20261128T065131Z` | Transport giả lập, 50 ca × 3 sau location scope | 144/150 theo assertions route gốc. Cả sáu lệch là CQ07/CQ39 lặp ba lần. Goal khớp ở 141/141 ca có nhãn, 0 dispatch ngoài nhóm semantic. [Per-case](../eval/supplemental/common_queries/runs/final-stub-20261128T065131Z/per-case.csv) |
| `ord-20261128T123452+0700` | Gemini, 28 scenario ORD trước bổ sung location scope | 27/28. O14 nhận HTTP 503 từ Gemini. [Results](../eval/ord/runs/ord-20261128T123452+0700/results.json) |
| `ord-20261128T135047+0700` | Gemini, 28 scenario ORD sau bản sửa | 25/28, tổng 46 HTTP requests và 7 dispatch. O13/O15/O16 timeout phía lượt gọi provider. O16 vẫn trả STATUS từ dữ kiện, lệch yêu cầu phải có kết quả model. [Results](../eval/ord/runs/ord-20261128T135047+0700/results.json) |

Các số đo Common Query là assertions tự động trên bộ dev tổng hợp đã chọn để tìm lỗi. Điểm 27/50 → 50/50 là thay đổi chung của regex, fallback và rule nghiệp vụ trên phiên bản trước location scope, với cùng bộ đề và transport giả lập. Cột goal và các phiên trợ giúp có thể tra trong per-case CSV. Các lượt thật không mô phỏng timeout, 429 hay đề xuất bị phủ định. P95 mẫu dưới 20 sát giá trị lớn nhất. Client ở đây là HTTP local, bao gồm quota chờ trong request và JSON decode. Pacing thiết lập để kiểm thử nằm ngoài thời gian client. Chưa đo thời điểm trình duyệt vẽ response.

Đợt chạy đầu trên candidate có một lỗi runner khi lặp. Server demo giới hạn 128 phiên và lượt thứ ba hết slot. Run `candidate-20261128T053219Z` giữ lại để xem lỗi. Runner sau đó dọn phiên giữa các lượt lặp, mỗi case tiếp tục dùng cookie riêng.

Trong lượt Common Query thật sau sửa, HTTP P95 của FAST là 23,08 ms trên 28 ca. SEMANTIC có P50 1,34 giây, P95 24,16 giây trên 7 ca, gồm ba timeout ghi trong trace. Timeout I/O 8 giây áp dụng theo thao tác socket. Có ca round trip adapter 24,14 giây, nên phép đo chưa xác nhận deadline tuyệt đối. Các lỗi dùng đúng 1 dispatch, usage không biết, không retry và chat giữ NO_WRITE. [Trace thời gian và lỗi](../eval/supplemental/common_queries/runs/candidate-live-20261128T064851Z/trace.jsonl).

Kiểm thử burst local tạo slot bận bằng transport STUB và gửi 1, 5 rồi 10 client riêng. Số ca fallback tương ứng là 1, 2 và 3, đều là câu mơ hồ gặp cooldown. P95 HTTP theo đợt lần lượt 16,92 ms, 24,21 ms và 36,84 ms. Các request trong đợt có 0 dispatch và NO_WRITE. Phép thử này đo ứng xử dưới giới hạn slot giả lập, chưa đại diện tải triển khai. Tổng 53 unit/integration tests, frontend build/lint và `python run.py check` đều chạy qua.

## Đối chứng B0/B1/B2 sau sửa

Lượt `balanced-20261128T065231Z` dùng chung 14 ca dev DEMO và không có lỗi kỹ thuật. Lượt trước `balanced-20261128T053632Z` vẫn lưu ba lỗi provider bên B1 và một lỗi kết nối bên B2. [Lượt mới](../eval/supplemental/runs/balanced-20261128T065231Z/comparison-report.md) · [Lượt trước](../eval/supplemental/runs/balanced-20261128T053632Z/comparison-report.md).

| Cấu hình | Khớp hành động | Khớp tác động mô phỏng | Gọi Gemini | Input / output tokens |
|---|---:|---:|---:|---:|
| B0 | 12/14 | 14/14 | 0 | 0 / 0 |
| B1 | 14/14 | 13/14 | 13 | 6.385 / 785 |
| B2 | 14/14 | 14/14 | 2 | 359 / 19 |

B2 xử lý đúng hai câu gián tiếp mà B0 phải hỏi lại, gồm đề nghị ghé giao thêm chuyến và hỏi ETA theo cách nói đời thường. So với B1 trên bộ này, B2 dùng ít hơn 84,6% lượt gọi và 94,7% token. Kết quả đo hành động và tác động mô phỏng trên bộ dev. [Per-case](../eval/supplemental/runs/balanced-20261128T065231Z/cases.csv) · [Manifest](../eval/supplemental/runs/balanced-20261128T065231Z/manifest.json).

## Official Gemini

`run-5@20261128-135545` chạy đủ 24 câu trên bộ CP2 và adapter hiện tại, bằng `gemini-3.5-flash-lite` với SQLite riêng. Kết quả có 0 lỗi kỹ thuật, 9 lần gọi, 2.176 input và 9 output tokens. So chính xác cột output theo mã ca, 24/24 giống run-4. Cả 24 ô pass vẫn đang chờ chấm theo ba metric official. [CSV](../eval/run-5.csv) · [Trace](../traces/run-5.jsonl) · [Manifest](../eval/run-5-manifest.json).

## Mốc còn thiếu

| Hạng mục | Trạng thái |
|---|---|
| Chấm official và chấm chéo | BLOCKED_HUMAN. Run 5 đã có output cùng adapter hiện hành và chờ nhãn. Packet hai người chấm vẫn gắn với run 3. Các báo cáo dev ghi PENDING_HUMAN. |
| Mô phỏng chi phí | Đã có 50 phiên Gemini lịch sử với 29 calls, 7.024 input, 29 output tokens. Chi phí trên một tác vụ thành công chờ official Gemini cùng phiên bản được chấm. [Chi phí](../cost/cost-estimate.md) |
| Held-out, chấm facts và kiểm thử người dùng | Chờ bộ do người giữ đề chuẩn bị, người chấm độc lập và lượt người dùng thật. |
| B1/B2 trực tiếp trên web, ablation từng thay đổi | Đối chứng balanced hiện chạy fixture DEMO. Chưa có bộ đối chứng B0/B1/B2 đi chung ORD end-to-end hoặc phép đo riêng tác động của từng patch. |
| Quyền nghiệp vụ | Không có policy hoàn tiền/cấp quyền lợi ORD hoặc xác thực production. Các luồng hỏi bưu cục và đặt lại tiếp tục chỉ mở endpoint nháp với assessment và dữ liệu phù hợp. |
| Scope ngôn ngữ | Giữ goal-only, model, prompt và recent-history hiện tại. Phân tích đầy đủ nhiều mục tiêu hoặc đổi ý phức tạp còn DEFERRED_SCOPE. |

Kết luận hiện tại **ITERATE** cho nghiệm thu rộng hơn. Bằng chứng hiện có hỗ trợ demo ORD tổng hợp và so sánh routing. Chất lượng chính thức và tổng quát hóa vẫn cần chấm người và bộ độc lập.

## Tích hợp phần demo đặt lại từ nhánh test

So sánh `test` tại `74cd838` với `main` tại `8f626a2`. Trong phép thử 31 câu rõ đã chọn đơn, chat của test gọi model 31 lần, router của main gọi 0 lần. Nhánh test có luồng xem sản phẩm cùng loại, giao diện gắn sản phẩm và thanh đơn thu gọn. Main có phân luồng theo ngữ cảnh, tracking as-of, assessment có TTL, biên nhận SQLite và hành vi nháp chờ duyệt. Bản tích hợp lấy các cải tiến giao diện và ý tưởng gắn sản phẩm của test trên nền ORD của main.

| Hạng mục | Hành vi sau tích hợp |
|---|---|
| Danh mục gợi ý đặt lại | Hai mẫu máy hâm sữa được chiếu từ snapshot Lazada của test, bổ sung vào gợi ý của nháp kiểm tra hủy. Giá là tham khảo. Dữ kiện tồn kho hiện tại, vị trí và ETA cần xác minh. [Danh mục](../data/ord-replacement-catalog.json) |
| Gắn sản phẩm trong chat | Chỉ chọn từ gợi ý của đơn đang chọn và assessment hợp lệ. Tag giữ trong phiên. Câu hỏi sản phẩm dùng tên, điểm bán và giá từ danh mục với 0 lượt model. Câu hỏi vị trí kiện vẫn đi luồng tracking. |
| Nháp hỏi đặt lại | Trạng thái và biên nhận được khôi phục khi chọn lại đơn trong cùng phiên. Cùng lựa chọn dùng lại biên nhận. Lựa chọn khác gặp xung đột nếu đã có nháp. |
| Giao diện | Thu gọn danh sách đơn, hiển thị sản phẩm đang hỏi và nút bỏ gắn. Bản đồ hiển thị ghim cho điểm bán có tọa độ trong seed. |

Đối chiếu bằng 55 unit/integration tests, build/lint frontend và replay 28/28 kịch bản ORD qua HTTP local với transport STUB. Replay kiểm định tuyến, facts và tác động nháp. Benchmark Gemini ở các mục trên thuộc những lượt đo đã ghi manifest riêng.
