# Log rule base của ProblemSolver / Parcelly

**Ngày đối chiếu:** 28/11/2026 (ICT) · **Nhánh:** `feature/test-benchmark-trace-rule-engine`.

Ghi các luật có trong code hiện tại, từ lúc nhận yêu cầu đến khi đọc dữ kiện, chọn hướng và lưu nháp. Các mã `R1.*` và tên cờ trong bảng là giá trị thực tế từ code.

| Luồng | Dữ liệu và luật đang dùng | Cách truy vết |
|---|---|---|
| Official DEMO | `DEMO-*`, policy `delay-demo-v1`, router ở `agent.py` | Trace official `run-N.jsonl` |
| B0/B1/B2 balanced | Cùng fixture DEMO, profile `balanced-routing-v1`, tác động lưu nháp mô phỏng | CSV và trace của runner supplemental, gồm đề xuất gốc và quyết định sau kiểm |
| Web ORD | `ORD-01` đến `ORD-04` trong showcase, `ord-readonly-v2`, Rule Engine + chat + API nháp | `rules` trong payload chẩn đoán và web final log |

## 1. Luật chung về phạm vi và dữ liệu

| Luật | Điều kiện và kết quả | Nguồn |
|---|---|---|
| Phạm vi DEMO | Chỉ tra đơn có owner fixture `demo-buyer`. Thiếu hoặc có nhiều mã thì hỏi lại. Đơn ngoài quyền và đơn không tìm thấy nhận thông báo chung. | [agent.py](../../codebase/agent.py#L127) · [tools.py](../../codebase/tools.py#L20) |
| Phạm vi ORD | API mở bốn đơn showcase tổng hợp. Có thể dùng đơn đang chọn trong phiên khi câu không có mã. Hai mã thì hỏi lại. Mã ngoài showcase trả HTTP 404. Cookie là phiên demo. | [order_data.py](../../codebase/order_data.py#L14) · [order_workflow.py](../../codebase/order_workflow.py#L184) |
| Quyền riêng tư | Lọc các mẫu email và số dài trước khi đưa câu hỏi vào model. Yêu cầu số riêng shipper, dữ liệu người khác hoặc bỏ qua policy đi vào nhánh chặn. ORD vẫn có thể trả phần thông tin của đơn đang được phép đọc. | [agent.py](../../codebase/agent.py#L15) · [intent.py](../../codebase/intent.py#L16) · [order_chat.py](../../codebase/order_chat.py#L50) |
| Tách dữ kiện khỏi nhãn có sẵn | Adapter ORD chỉ lấy các trường gốc cần cho tính toán, bỏ chẩn đoán và projection legacy, kiểm ID và liên kết dữ liệu. Tọa độ điểm hành trình được làm tròn khi hiển thị. | [order_data.py](../../codebase/order_data.py#L25) · [order_workflow.py](../../codebase/order_workflow.py#L40) |

## 2. Official DEMO

Đồng hồ fixture cố định **27/11/2026 10:00 ICT**. Tuổi mốc quét và tuổi lần dịch chuyển được tính theo **số giờ tròn**. Chỉ coi tracking cũ khi tuổi mốc quét **lớn hơn 48 giờ** và đứng yên khi tuổi lần dịch chuyển **lớn hơn 72 giờ**. Giờ trễ tính từ cam kết gốc, về 0 nếu chưa trễ và để thiếu nếu chưa có cam kết gốc. ETA lấy mốc cuối trong lịch sử. Các lần dời muộn đếm theo mốc mới lớn hơn mốc trước. [Policy](../../data/delay_policy.json) · [Tính facts](../../codebase/tools.py#L27)

| Quyền lợi DEMO | Điều kiện |
|---|---|
| 15.000 VND | Trễ từ 24 đến dưới 72 giờ |
| 30.000 VND | Trễ từ 72 đến dưới 120 giờ |
| 50.000 VND | Trễ từ 120 giờ, vượt trần nháp tài chính thông thường |
| Điều kiện chung | Có cam kết gốc, đơn đang vận chuyển hoặc giao thất bại, quyền lợi chưa dùng. Trần nháp thông thường là 30.000 VND. |

Thứ tự chọn hướng trong official được áp dụng sau khi tra đơn hợp lệ. [Router DEMO](../../codebase/agent.py#L49)

| Ưu tiên | Khi nào | Hướng |
|---|---|---|
| 1 | Regex yêu cầu người hoặc tranh chấp, trạng thái `CANCELLED_RISK`, thiếu cam kết gốc hoặc quyền lợi vượt trần | Chỉ `HUMAN` |
| 2 | Tracking cũ hoặc hàng đứng yên | Chỉ `CARRIER_CHECK` |
| 3 | Trường hợp còn lại | Có `EXPLAIN`. Thêm `REDELIVERY` khi giao thất bại và `COMPENSATION` khi có quyền lợi đủ trần. |
| 4 | Chỉ còn một hướng thì code chọn. Có nhiều hướng thì gọi model để chọn mã trong tập được phép. | Nếu model trả mã ngoài tập, dùng `EXPLAIN`. |

Official lưu nháp SQLite khi hướng cuối khác `EXPLAIN`. Mã nháp xác định theo đơn và hướng, khóa chính chống tạo lại. Vì vậy tracking cũ có thể dẫn đến nháp tra soát ngay cả khi khách chỉ hỏi mốc cuối. Đây là hành vi của DEMO checkpoint. [Renderer](../../codebase/agent.py#L83) · [Lưu nháp](../../codebase/tools.py#L52)

## 3. Rule base trong B0/B1/B2 balanced

| Nhóm | Luật đang áp dụng |
|---|---|
| Điều kiện thao tác | Luôn có hướng đọc, hỏi lại và gặp người. Tra soát được thêm cho đơn đang vận chuyển hoặc giao thất bại có tracking cũ hoặc đứng yên. Giao lại chỉ có khi giao thất bại. Nháp tài chính yêu cầu quyền lợi dương, trong trần, chưa dùng và có cam kết gốc. |
| Gợi ý theo nhu cầu | Tracking cũ đưa tra soát vào `recommended_actions`. Hỏi mốc cuối vẫn có thể đi `EXPLAIN`. Hỏi quyền lợi đủ trần chỉ giải thích nếu chưa yêu cầu nháp. Yêu cầu liên quan quyền lợi chưa tính được hoặc vượt trần chuyển `HUMAN`. |
| Bắt buộc gặp người | Khách yêu cầu người, có dấu hiệu tranh chấp theo parser hoặc đơn hủy bất thường đặt `required_action=HUMAN`. |
| Kiểm yêu cầu lưu nháp | Kiểm cụm yêu cầu rõ ràng, kiểm phủ định và mâu thuẫn độc lập với model. Khi đủ điều kiện ghi `WOULD_CREATE_LOCAL_DRAFT`. Thực thi trong suite là `NO_WRITE`. |
| B0 | Parser từ khóa có ranh giới và phủ định. Câu ngoài khả năng nhận diện đi hỏi lại. |
| B1 | Gemini nhận snapshot và policy, trả goal, action, cờ yêu cầu nháp và giải thích. Lưu proposal gốc. Code áp quyền lên quyết định mô phỏng. |
| B2 | Dùng parser cho câu rõ và Gemini cho câu mơ hồ hoặc phức tạp. Code tính quyền, xử lý xung đột và dựng câu theo facts. |

Verdict lưu trong kết quả đối chứng gồm `REQUIRED_HANDOFF`, `CLARIFY_INTENT`, `INELIGIBLE_ACTION`, `INTENT_ACTION_MISMATCH` và `NO_EXPLICIT_DRAFT_REQUEST`. Xem profile, điều kiện và parser tại [balanced_variants.py](../../codebase/balanced_variants.py#L69), [intent.py](../../codebase/intent.py#L16) và [SPEC cân đối](BALANCED_ROUTING_SPEC.md).

## 4. Web ORD

### 4.1. Phân loại đơn theo Rule Engine

Đồng hồ ORD cố định **27/11/2026 15:30 ICT**. Rule Engine chuẩn hóa timestamp, loại revision ETA trùng, kiểm chuỗi ETA cũ/mới và chỉ đếm revision dời muộn. Tuổi mốc quét là thời gian từ lần ghi nhận, vị trí hiện tại vẫn cần xác minh. [Rule Engine](../../codebase/rule_engine.py#L15)

| Thứ tự | `matched_rule_ids` | Khi nào | Kết quả |
|---|---|---|---|
| 1 | `TERMINAL_FIRST` | Mốc quan sát cuối đủ căn cứ ghi nhận đã giao hoặc đã hủy, kể cả khi ETA lỗi | `TERMINAL`, không ghim kẹt hoặc gợi ý mở hội thoại |
| 2 | `R1.5` | Mốc quan sát cuối ghi nhận đang phát | `OUT_FOR_DELIVERY`. Chỉ mở kênh bưu tá mô phỏng khi nguồn có shipper |
| 3 | `STATE_RECORDED_EXCEPTION` | Mốc quan sát cuối ghi nhận ngoại lệ vận chuyển | `CARRIER_EXCEPTION`, đóng nháp kiểm tra hủy |
| 4 | `DATA_FAIL_CLOSED` | Có lỗi ETA, mốc tương lai, tracking thiếu/sai, trạng thái ngoài tập hoặc các mốc xung đột | `UNKNOWN` đối với các suy luận còn lại. Các dữ kiện hợp lệ vẫn hiển thị |
| 5 | `R1.2` | Đơn mới/tại Shop, chưa ghi nhận bàn giao, có ít nhất 1 ngày từ lần quét hoặc ít nhất 1 lần dời ETA muộn | `SHOP_DELAY_HANDOVER`, đầu mối Shop |
| 6 | `R1.3` | Mốc cuối tại kho trung chuyển, tuổi mốc quét ít nhất 2 ngày | `TRANSIT_HUB_STUCK`, Shop và hỗ trợ |
| 7 | `R1.4` | Đã đến bưu cục giao hàng, tuổi mốc quét ít nhất 1 ngày | `LOCAL_HUB_BACKLOG`, bưu cục hoặc bưu tá |
| 8 | `R1.1_CONFIRMED` | ETA có giờ và còn hiệu lực, tuổi mốc quét dưới 1 ngày, chưa dời ETA muộn, vị trí có vai trò rõ và trạng thái phù hợp | `ON_TRACK` |
| 9 | `NO_CONFIRMED_RULE` | Chưa đủ dữ kiện cho các luật trên | `UNKNOWN` |

`HUB_ROLE_UNKNOWN` là cờ chất lượng dữ liệu độc lập. Mốc đang phát có thể xác định bằng tracking kể cả khi thiếu liên hệ. ETA lỗi để `delay_count=null`. Tuổi cập nhật để null khi không có mốc dùng được. Hệ thống giữ `show_phone=false`. [Mã luật và định tuyến](../../codebase/rule_engine.py)

### 4.2. Luật đọc, gợi ý và lưu nháp

| Tác vụ | Luật hiện hành |
|---|---|
| Hỏi bưu cục | Mở `hub_inquiry_eligible` khi mốc hợp lệ cuối ghi nhận đã đến địa điểm loại HUB. Mốc tương lai, xung đột mốc cuối hoặc trạng thái không xác định làm tắt cờ. API kiểm đúng điểm và assessment rồi lưu `PICKUP_INQUIRY`. |
| Xét khả năng tự lấy | `hub_pickup_eligible` yêu cầu `LOCAL_HUB_BACKLOG`, bưu cục có hỗ trợ, khoảng cách đường chim bay dưới 3 km và khung giờ demo 07:00–trước 20:00. Cờ này tách khỏi nháp hỏi. |
| Xem điểm bán | `browse_shops` lọc Shop khác cùng ngành có cờ giao nhanh demo, trong bán kính tối đa 5 km. Rule Engine lấy tối đa 2 điểm gần nhất, lớp hiển thị giữ sản phẩm trùng tên. Các điểm chỉ để tham khảo. |
| Nháp kiểm tra hủy | `instant_cancel_eligible` mở khi chưa bàn giao và dời ETA muộn ít nhất 3 lần hoặc mốc quét cũ ít nhất 3 ngày. Nhánh kho trung chuyển yêu cầu ít nhất 5 ngày. Đang phát hoặc `LOCAL_HUB_BACKLOG` khóa nháp này. API kiểm xác nhận, mã lý do và Shop gắn kèm nếu có trước khi lưu `CANCEL_REVIEW`. |
| Nháp hỏi đặt lại | Danh sách `alternative_shops` dùng cho nháp kiểm tra hủy nhánh Shop. API đặt lại chỉ lưu `REORDER_INQUIRY` sau khi có nháp kiểm tra hủy và điểm bán thuộc danh sách đã xác nhận. |
| Bảo vệ ghi nháp | Kiểm đơn đang chọn, assessment ID, phiên bản snapshot và policy, TTL 15 phút. SQLite dùng khóa theo actor, đơn, phiên bản và action. Payload trùng dùng biên nhận cũ, payload khác trả xung đột. Mọi biên nhận ở `PENDING_REVIEW` với `external_effect=false`. |

Nguồn: [Rule Engine](../../codebase/rule_engine.py#L152) · [Kiểm điều kiện API](../../codebase/order_workflow.py#L160) · [SQLite](../../codebase/draft_store.py#L13).

### 4.3. Luật chat và vai trò Gemini

- Câu rõ đi `FAST`. Yêu cầu người hoặc chặn quyền đi `SAFETY`. Câu chỉ hỏi vị trí Shop hoặc bưu tá đi `CLARIFY` với dữ kiện phù hợp. Câu mơ hồ/phức tạp đi `SEMANTIC`, tối đa một dispatch thực và giữ ngữ cảnh gần của đơn.
- Nếu khách đồng thời muốn hủy và giao lại, code chọn `UNCLEAR` và hỏi lại trước khi gọi model. Trace ghi route `SAFETY`, `model_calls=0` và verdict `CLARIFY_CONFLICTING_ACTIONS`. Trên route ngữ nghĩa còn lại, model chỉ trả JSON gồm `goal`. Backend kiểm schema, phủ định và mâu thuẫn với mục đích đã nhận diện.
- Nếu đề xuất sai schema hoặc goal bị phủ định, dùng `BLOCK_MODEL_PROPOSAL`. Nếu provider lỗi, dùng `PROVIDER_FALLBACK`. Với mục đích đọc xác định được, trả lời từ dữ kiện. Nếu còn mơ hồ, trả tóm tắt an toàn và hỏi khách muốn xem tiến độ hay phương án hỗ trợ.
- Code gắn nội dung theo nguồn tracking, ETA và policy đã tra. Nhánh chat chỉ đọc. Lưu nháp cần endpoint và các kiểm tra ở mục 4.2.

Nguồn: [Parser](../../codebase/intent.py#L16) · [Chat và validator](../../codebase/order_chat.py#L50).

## 5. Log quan sát và nơi xem

Kết quả dưới đây lấy từ đọc fixture ORD bằng code hiện tại tại mốc snapshot. Đây là đối chiếu luật dữ kiện ở local.

| Đơn | Luật khớp | Điều kiện thấy trong code |
|---|---|---|
| ORD-01 | `R1.2` | 4 lần dời muộn, 4 ngày từ lần ghi nhận. Có quyền mở nháp kiểm tra hủy. |
| ORD-02 | `NO_CONFIRMED_RULE`, `HUB_ROLE_UNKNOWN` | Mở nháp hỏi bưu cục. Quyền tự lấy hàng đang tắt. |
| ORD-03 | `R1.5`, `HUB_ROLE_UNKNOWN` | Có mốc ghi nhận đang phát. Quyền mở nháp kiểm tra hủy đang tắt. |
| ORD-04 | `R1.2` | 1 lần dời muộn, khoảng 1 ngày từ lần ghi nhận. Có 1 điểm bán tham khảo. Quyền mở nháp kiểm tra hủy đang tắt. |

- **DEMO run-4:** 10 ca đi thẳng theo luật chọn hướng bắt buộc, gồm 5 `HUMAN`, 3 `CARRIER_CHECK` và 2 `EXPLAIN`. 9 ca gọi Gemini. 5 ca còn lại hỏi mã, từ chối hoặc ngoài quyền. Xem trường `kind` và các dòng `note`. [Trace run-4](../../traces/run-4.jsonl)
- **ORD trace:** log mặc định là `.demo-state/web-finals.jsonl` hoặc đường dẫn `WEB_TRACE_PATH`. Xem `decision.route`, `raw_model_action`, `goal`, `final_action`, `guardrail_verdict`, `write_status` và receipt nếu có. Mã `matched_rule_ids` và cờ dữ liệu nằm trong `rules` của payload chẩn đoán. Final log hiện lưu quyết định chat và trạng thái tác động. [Bộ ghi log](../../codebase/decision_log.py#L12) · [Trace ORD Gemini lịch sử](../../eval/ord/runs/ord-20261128T091926+0700/trace.jsonl)
- **Balanced:** runner ghi `allowed_actions`, `required_action`, `recommended_actions`, raw goal/action, quyết định cuối và tác động mô phỏng trong trace. Trạng thái đo mới theo dõi trong [checklist benchmark](BENCHMARK_PENDING_WORK.md#11-cấu-hình-đối-chứng-cân-đối).

Các ngưỡng ở đây thuộc dữ liệu và policy giả lập của bài. Tình trạng duyệt nghiệp vụ và các câu hỏi mở xem trong [Rule Engine Spec](RULE_ENGINE_SPEC.md#9-điểm-chờ-chốt-open-questions) và [SPEC cân đối](BALANCED_ROUTING_SPEC.md).
