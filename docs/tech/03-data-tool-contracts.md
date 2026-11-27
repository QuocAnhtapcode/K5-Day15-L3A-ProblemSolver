# 03 — Dữ liệu và hợp đồng công cụ

Tất cả schema dưới đây là hợp đồng đề xuất để nhóm thống nhất trước khi code, không phải API đã có của sàn. MVP là hàm Python, chưa cần HTTP server.

## Nguồn dữ liệu tối thiểu

| Dữ liệu | Trường bắt buộc | Lưu ý |
|---|---|---|
| Ngữ cảnh tin cậy | `user_id`, `now`, `mode` | Do chương trình cấp; không đọc danh tính/đồng hồ từ tin nhắn |
| Đơn | `order_id`, `user_id`, `version`, `status`, `original_promised_at`, `current_eta` | `current_eta` được null; cam kết gốc không bị dời theo ETA |
| Tracking | `event_id`, `order_id`, `occurred_at`, `status_code`, `location_label`, `is_movement` | Nhãn địa điểm công khai, không chứa địa chỉ cá nhân |
| Lịch sử ETA | `order_id`, `eta`, `recorded_at`, `source_ref`, `is_original` | Giữ thứ tự và nguồn; phát hiện bản ghi trùng/mâu thuẫn |
| Policy | `policy_version`, `effective_at`, `parameters`, `compensation_bands` | Cấu hình tin cậy do nhóm chốt, không cho model sửa |
| Quyền lợi trước đó | `order_id`, `incident_id`, `status`, `amount_vnd` | Phải đọc cả `PENDING`/`UNKNOWN`, không chỉ các khoản đã cấp |
| Snapshot đánh giá | `assessment_id`, owner, phiên bản, `created_at`, `expires_at`, `facts`, `allowed_actions`, `required_action`, `eligible_benefits` | Gắn toàn bộ quyết định với cùng một ảnh chụp dữ liệu |
| Nhu cầu/cờ đã kiểm | `requested_goal`, `customer_reports_not_received`, `suspected_loss_or_misappropriation`, `customer_requests_human` | Dữ liệu ngữ nghĩa từ bước 1, không là quyền hoặc sự thật tracking; field mới ở mức thiết kế v2 |
| Nháp hành động | `draft_id`, `assessment_id`, `order_id`, `incident_id`, `type`, `status`, `reason_codes`, `amount_vnd` | Chỉ lưu nội bộ; idempotency do backend tính |

`status`: `IN_TRANSIT`, `DELIVERY_FAILED`, `DELIVERED`, `CANCELLED_SYSTEM`, `CANCELLED_OTHER`, `UNKNOWN`. Trạng thái vận chuyển không thay cho lời khai của khách: lưu riêng `customer_reports_not_received` và `customer_requests_human`.

## Fixture mẫu — dữ liệu tự dựng

```json
{
  "metadata": {
    "synthetic": true,
    "fixture_version": "delay-demo-v1",
    "now": "2026-11-27T10:00:00+07:00"
  },
  "order": {
    "order_id": "DEMO-1001",
    "user_id": "DEMO-BUYER-01",
    "version": 3,
    "status": "IN_TRANSIT",
    "original_promised_at": "2026-11-24T10:00:00+07:00",
    "current_eta": "2026-11-28T18:00:00+07:00"
  },
  "tracking": [{
    "event_id": "EV-03",
    "order_id": "DEMO-1001",
    "occurred_at": "2026-11-26T22:00:00+07:00",
    "status_code": "ARRIVED_AT_HUB",
    "location_label": "Kho demo A",
    "is_movement": true
  }],
  "eta_history": [
    {"order_id": "DEMO-1001", "eta": "2026-11-24T10:00:00+07:00", "recorded_at": "2026-11-21T10:00:00+07:00", "source_ref": "fixture:eta:1", "is_original": true},
    {"order_id": "DEMO-1001", "eta": "2026-11-26T18:00:00+07:00", "recorded_at": "2026-11-24T09:00:00+07:00", "source_ref": "fixture:eta:2", "is_original": false},
    {"order_id": "DEMO-1001", "eta": "2026-11-28T18:00:00+07:00", "recorded_at": "2026-11-26T09:00:00+07:00", "source_ref": "fixture:eta:3", "is_original": false}
  ]
}
```

Lưu mô tả nguồn và giới hạn trong `data/DATA_CARD.md`. Review người mua giúp xác định pain, **không** phải nguồn tracking, trạng thái hay chính sách của sàn.

## Fact có nguồn cho model

```json
{
  "assessment_id": "ASM-DEMO-001",
  "order_id": "DEMO-1001",
  "order_version": 3,
  "policy_version": "delay-demo-v1",
  "decision_contract_version": "delivery-decision-v2-draft",
  "customer_needs": {
    "requested_goal": "STATUS_ETA",
    "customer_reports_not_received": false,
    "suspected_loss_or_misappropriation": false,
    "customer_requests_human": false
  },
  "facts": [
    {"fact_id": "F-LAST", "kind": "last_event", "source_ref": "tracking:EV-03"},
    {"fact_id": "F-DELAY", "kind": "delay_hours", "value": 72, "source_ref": "calc:original_promise+now"},
    {"fact_id": "F-SHIFT", "kind": "eta_shift_count", "value": 2, "source_ref": "calc:eta_history"},
    {"fact_id": "F-ETA", "kind": "current_eta", "source_ref": "fixture:eta:3"},
    {"fact_id": "F-BENEFIT", "kind": "compensation_vnd", "value": 30000, "source_ref": "policy:delay-demo-v1"}
  ],
  "allowed_actions": ["EXPLAIN", "COMPENSATION", "HUMAN"],
  "required_action": null,
  "eligible_benefits": ["F-BENEFIT"]
}
```

Ứng dụng giữ snapshot đầy đủ để render; chỉ gửi model dữ liệu đã giảm nhạy cảm. Một `fact_id` có thể đúng nhưng không được dùng sai vai trò: ETA cũ không làm ETA mới; thời điểm tracking không làm ngày hứa giao. Validator kiểm cả ID lẫn `kind` và tính hiện hành.

Tập `EXPLAIN/COMPENSATION/HUMAN` trên là ví dụ hợp đồng chờ BA/QA xác nhận, không phải policy đã duyệt. Cùng facts nhưng nhu cầu STATUS_ETA có thể chọn EXPLAIN và vẫn thông báo F-BENEFIT. Không tự tạo nháp voucher chỉ vì F-BENEFIT xuất hiện. Nếu `required_action=HUMAN`, code thay tập trên bằng `[HUMAN]`, không giữ action thay thế.

### Payload `safe_assessment` của lần gọi 2

| Field | Nguồn và kiểm tra |
|---|---|
| `decision_contract_version` | Version schema do chương trình pin; đây là đề xuất v2, không tự nâng API đang tích hợp |
| `customer_needs` | Nhu cầu enum và cờ bước 1 đã validate; không gửi nguyên tin nhắn/PII hoặc xem lời khai là xác nhận giao hàng |
| `facts`, `eligible_benefits` | Code tính từ snapshot cùng policy, có kind/source_ref; quyền lợi hiển thị độc lập với hướng chính |
| `allowed_actions`, `required_action`, `reason_codes` | Code quyết, không nhận sửa từ model; tập rỗng thì dừng mẫu an toàn |
| `assessment_id`, order/policy version, `created_at`, `expires_at` | Gắn đề xuất đúng snapshot và hạn dùng; owner kiểm ở context, không cho model lựa chọn |

Payload trên chỉ đi qua message dữ liệu của lần gọi 2, không chèn text tracking hoặc lời khách vào system prompt. Không cần lần 2 nếu đã có mandatory action/chỉ một lựa chọn. Sơ đồ/pseudocode tương ứng ở [01](01-architecture.md) và [06](06-implementation-plan.md).

`requested_goal` là field **đề xuất bổ sung**, enum được mô tả tại [04](04-ai-safety.md). Chưa có field tương đương trong code mẫu đã đọc. Khi triển khai phải pin schema v2; consumer v1 được adapter gán UNCLEAR hoặc hỏi lại theo khả năng, không tự suy ra nhu cầu từ trạng thái đơn. Giữ nguyên `answer(text)`, `call_model` và tên tool đã tích hợp; ticket tài liệu này không đổi signature runtime.

## Hợp đồng hàm

Mỗi hàm công cụ đặt `@tool`, docstring ghi tên, input, output và tác động ra ngoài. Context do workflow truyền; model không tự truyền `user_id` khác.

| Hàm đề xuất | Input chính | Output chính | Tác động |
|---|---|---|---|
| `get_orders(context)` | Ngữ cảnh tin cậy | Danh sách đơn tối thiểu thuộc owner | Đọc |
| `get_tracking(context, order_id)` | Đơn đã kiểm owner | Events đã chuẩn hóa, thời điểm cập nhật | Đọc |
| `get_eta_history(context, order_id)` | Đơn đã kiểm owner | Lịch sử ETA và nguồn | Đọc |
| `get_policy(context, policy_type)` | `"delay"`, thời gian tin cậy | Policy có phiên bản hoặc lỗi thiếu policy | Đọc |
| `get_existing_actions(context, order_id)` | Đơn đã kiểm owner | Nháp/quyền lợi trước đó của đơn | Đọc |
| `classify_status(snapshot, customer_signal)` | Dữ liệu đã kiểm | Cờ phân loại và lý do | Hàm code thuần, không cần `@tool` nếu gọi nội bộ |
| `check_eligibility(snapshot, action)` | Snapshot, action enum | `allowed`, lý do, tiền code tính, yêu cầu duyệt | Code thuần |
| `create_carrier_ticket(context, assessment_id, type)` | `CHECK` hoặc `REDELIVERY` | Receipt nháp hoặc nháp đã có | **Chỉ ghi nháp local**, không gửi ticket |
| `issue_voucher(context, assessment_id)` | ID đánh giá; không nhận tiền do AI truyền | Nháp quyền lợi đúng tiền code tính | **Chỉ ghi nháp local**, tên giữ để đối chiếu tài liệu gốc |
| `escalate_to_human(context, assessment_id, reason)` | Enum lý do + snapshot | Nháp chuyển ca có tóm tắt chuẩn | **Chỉ ghi nháp local**, chưa vào hàng đợi thật |

Nên đặt tên implementation là `draft_carrier_ticket`, `draft_voucher`, `draft_human_case` để tránh hiểu sai; nếu giữ tên gốc, docstring và receipt phải ghi rõ `external_effect=false`. Một bước người duyệt/thực thi tương lai là adapter riêng, không cấp cho model.

## Kết quả thống nhất

```json
{
  "ok": true,
  "data": {
    "draft_id": "DRAFT-DEMO-001",
    "status": "PENDING_REVIEW",
    "type": "COMPENSATION",
    "amount_vnd": 30000,
    "external_effect": false,
    "reused_existing": false
  },
  "error": null
}
```

Khi lỗi dự kiến: `{"ok": false, "data": null, "error": {"code": "STALE_ASSESSMENT", "retryable": false}}`. Không trộn lỗi với dữ liệu thành công. Các lỗi miền nghiệp vụ: `ORDER_UNAVAILABLE`, `AMBIGUOUS_ORDER`, `POLICY_MISSING`, `DATA_INCOMPLETE`, `TOOL_TIMEOUT`, `STALE_ASSESSMENT`, `LIMIT_EXCEEDED`, `ALREADY_PENDING`, `RESULT_UNKNOWN`.

Ở giao diện người mua, `ORDER_UNAVAILABLE` không phân biệt đơn không tồn tại với đơn không thuộc quyền để tránh tiết lộ. Exception không dự kiến vẫn được trace/runner ghi lỗi; không đổi thành “đã xử lý xong”.

## Chống trùng và dữ liệu đổi

- Backend tính khóa nghiệp vụ từ `(owner, order_id, incident_id, action_family)`, không nhận khóa do AI đặt. `incident_id` là ID sự kiện trễ tin cậy, giữ ổn định khi ETA hoặc policy version thay đổi.
- Unique constraint + transaction bảo đảm hai yêu cầu đồng thời cùng sự kiện chỉ có một nháp đang hiệu lực. Lưu idempotency key riêng cho việc retry cùng một request; không chỉ “SELECT rồi INSERT”.
- Một nháp đền đang chờ, đã cấp hoặc chưa rõ kết quả đều chặn phát sinh quyền lợi lặp. Không dùng assessment ID hay policy version làm khóa duy nhất, vì đánh giá lại có thể tạo ID mới.
- Order/policy version đổi hoặc hết TTL: đánh dấu nháp cũ hết hiệu lực, tính lại; cập nhật/thay thế trong cùng transaction và giữ lịch sử. Không để nháp cũ và mới đồng thời có thể duyệt.
- Tương lai có dịch vụ thật: timeout khi ghi có thể là “đã ghi nhưng mất phản hồi”. Tra cứu bằng khóa trước khi retry; chưa xác minh được thì `RESULT_UNKNOWN`, chuyển người. Không retry mù thao tác tiền.

## Tóm tắt chuyển người

Code lập tóm tắt theo mẫu: mã đơn được phép xem; trạng thái hệ thống; lời khai khách (đánh dấu chưa xác minh); mốc và độ trễ; dữ liệu thiếu/cũ; đã tạo nháp gì và trạng thái; quyền lợi tính được; khách muốn gì; reason code; policy/snapshot version.

Không có dữ liệu thật về thời gian chờ thì ghi “chưa có thời gian tiếp nhận được xác nhận”. Không tạo số phút chờ hoặc tên nhân viên giả.

## Cô lập trạng thái và hợp đồng thí nghiệm

Mỗi ca eval độc lập có namespace `(variant, run_id, case_id, repetition)`: nạp cùng fixture/policy/now và tạo DB sạch từ bản khởi tạo có checksum. Không dùng chung `.runtime/demo.db` của UI; không chạy song song các case trên cùng DB. Riêng test chống trùng/concurrency chia sẻ một namespace có chủ đích; sau test đóng tài nguyên riêng, không xóa DB người dùng đang làm việc.

`case_id`/expected chỉ nằm ở harness, tuyệt đối không đi vào model, công cụ quyết định hoặc logic trả lời. Chỉ truyền dữ liệu của case và context tin cậy. Việc cô lập phải ghi được manifest/DB seed hash; không chỉ “xóa nháp trước khi chạy lại”.

B0/B2 chia sẻ cùng tools/facts/policy/validator/renderer/draft store. B1 nhận cùng nguồn dữ liệu được cấp nhưng chỉ trả proposal trong sandbox; `final_action`, `draft_id`, `draft_status` là null khi không áp dụng, không tạo receipt để giả tương đương end-to-end. Các trường artifact, scope metric và manifest ở [05 — B0/B1/B2](05-evaluation.md#b0b1b2); hiện **NOT_RUN**, chưa tạo suite kết quả.
