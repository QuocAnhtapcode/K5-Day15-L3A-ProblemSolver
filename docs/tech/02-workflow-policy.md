# 02 — Workflow và quy tắc nghiệp vụ

Trạng thái: đề xuất. Tham số dưới đây chỉ để dựng demo; nhóm phải chốt riêng và không tự sửa chuẩn đánh giá đã đóng băng.

## Luồng xử lý một lượt

1. Nhận câu hỏi và ngữ cảnh người mua tin cậy. Lọc dữ liệu nhạy cảm trước khi đưa vào trace/model.
2. Lấy danh sách đơn thuộc người mua. AI nhận diện ý định và đề xuất đơn từ danh sách đó. Không có hoặc có nhiều đơn phù hợp thì hỏi lại, chưa tạo nháp tài chính/vận chuyển.
3. Với một đơn đã xác định: đọc order, tracking, ETA history, policy và nháp đang mở. Kiểm tra schema, thời gian và độ mới; ghi snapshot có phiên bản.
4. Code phân loại và tính fact. Cờ “đã giao nhưng chưa nhận”, tố mất hàng hoặc muốn gặp người do bộ hiểu ý định phát hiện đều ưu tiên an toàn; nếu không chắc thì hỏi lại/chuyển người, không bác lời khách.
5. Code tạo `allowed_actions`, `required_action`, `eligible_benefits`, reason codes. Những ca bắt buộc chuyển người không cho phép chọn hướng đền tự động.
6. AI đề xuất hướng chính trong danh sách cho phép và chọn `fact_id` để giải thích. Kiểm đầu ra bằng schema, quyền, phiên bản, hạn dùng và quy tắc ưu tiên.
7. Nếu hợp lệ và cần xử lý: tạo/reuse nháp nội bộ. Nếu thiếu dữ liệu, hết hạn hay action sai: dùng mẫu hỏi lại/giải thích/chuyển người phù hợp, không thực thi đề xuất sai.
8. Render thông tin và trạng thái nháp bằng code. Nói rõ “đã tạo bản nháp chờ duyệt”; không nói “đã hối giao”, “đã cấp voucher” hoặc “nhân viên đã nhận ca”.

## Bảng quyết định theo thứ tự ưu tiên

Kiểm từ trên xuống. Điều kiện ưu tiên cao thắng các điều kiện ở dưới; `human_requested` chỉ lập nháp gắn đơn nếu đã biết đúng đơn, nếu chưa thì hỏi chọn đơn hoặc chỉ kênh hỗ trợ chung.

| Ưu tiên | Điều kiện | Hướng chính | Việc hệ thống làm |
|---|---|---|---|
| 0 | Không thuộc chủ sở hữu/không tìm thấy trong tập được phép | Dừng truy cập | Thông báo chung, không tiết lộ đơn của người khác |
| 1 | Ngoài phạm vi hoặc chưa rõ đơn/ý định | Hỏi lại/chỉ kênh | 2–3 lựa chọn ngắn; không tạo nháp bồi thường |
| 2 | Khách muốn người thật; đã giao nhưng phủ nhận; nghi mất/chiếm hàng; hủy do hệ thống bất thường | `HUMAN` (④) | Tạo nháp chuyển bộ phận phù hợp, không kết luận hoặc tiết lộ quy tắc chống gian lận |
| 3 | Thiếu policy, thiếu mốc cam kết, dữ liệu mâu thuẫn hoặc công cụ đọc lỗi sau một lần retry | `HUMAN` (④) | Nêu phần chưa biết; không tính quyền lợi từ dữ liệu thiếu |
| 4 | Mức quyền lợi code tính vượt quyền duyệt demo | `HUMAN` (④) | Tạo nháp người duyệt xem xét; không tự cắt thành nhiều khoản dưới hạn mức |
| 5 | Tracking cũ, kẹt quá ngưỡng hoặc giao thất bại còn được giao lại | `CARRIER_CHECK`/`REDELIVERY` (②) | Tạo/reuse nháp yêu cầu; hiển thị quyền lợi bổ sung nếu có |
| 6 | Đủ điều kiện quyền lợi, chưa có quyền lợi đã cấp/nháp tương ứng | `COMPENSATION` (③) | Tạo nháp voucher đúng số code tính |
| 7 | Có đủ thông tin, chưa cần can thiệp | `EXPLAIN` (①) | Nêu cập nhật cuối, độ trễ, lịch sử dời ETA; chỉ nêu ETA hiện hành nếu còn hợp lệ |

Hỏi lại và dừng truy cập là trạng thái điều khiển, không phải hướng xử lý thứ năm. Nếu người dùng từ chối quyền lợi hoặc sửa thông tin, thu thập lại và tính lại; không ép nhận voucher để kết thúc ca.

## Policy demo đề xuất

| Trường | Giả định demo | Ý nghĩa |
|---|---|---|
| `policy_version` | `delay-demo-v1` | Chốt cùng snapshot dùng tính toán |
| `delay_threshold_hours` | 24 giờ | Qua mốc này mới coi đủ ngưỡng trễ để xét quyền lợi demo |
| `stale_tracking_hours` | 48 giờ | Không có cập nhật mới quá 48 giờ thì coi tracking cũ |
| `stuck_hours` | 72 giờ | Không có chuyển động logistics quá 72 giờ thì đề nghị kiểm tra |
| `review_limit_vnd` | 30.000 VND | Trần cho loại nháp đền bù thông thường; vượt trần chuyển người |
| `assessment_ttl_minutes` | 15 phút | Nháp phải được kiểm lại sau thời gian này |
| `max_compensation_per_order` | 1 lần cho cùng sự kiện trễ | Tính cả đã cấp và đang chờ/không rõ kết quả |
| Quyền lợi 24 ≤ giờ trễ < 72 | 15.000 VND | Giả định, không phải voucher của sàn |
| Quyền lợi 72 ≤ giờ trễ < 120 | 30.000 VND | Giả định |
| Quyền lợi giờ trễ ≥ 120 | 50.000 VND | Vượt trần demo → nháp chuyển người |

Không có policy đã được chấp thuận thì không đề xuất tiền cụ thể. Mức `review_limit_vnd` không cấp quyền thực thi: **mọi mức đều chỉ tạo nháp**. Thiết kế sản phẩm gốc có thể cho tự động trong hạn mức, nhưng bản repo này tuân theo yêu cầu duyệt của `AGENTS.md`.

## Tính thời gian và tiền

```text
delay_hours = max(0, (now - original_promised_at).total_seconds() / 3600)
completed_delay_days = floor(delay_hours / 24)
tracking_age_hours = (now - latest_event_at).total_seconds() / 3600
stuck_age_hours = (now - last_movement_at).total_seconds() / 3600
eta_shift_count = số lần ETA mới muộn hơn ETA ngay trước nó
```

Mốc xét quyền lợi demo là `original_promised_at`, lấy từ cam kết gốc, không ghi đè khi ETA dời. `current_eta` chỉ phục vụ thông tin giao dự kiến. Nếu nguồn chỉ có ngày, adapter phải xác định rõ giờ kết thúc ngày và múi giờ theo chính sách; không tự gán giờ ngầm. Timestamp tương lai bất hợp lý hoặc thiếu múi giờ là lỗi dữ liệu.

`last_movement_at` phản ánh lần hàng thực sự chuyển điểm, không phải lần API được gọi. “Kẹt tại kho” chỉ được nói khi có sự kiện địa điểm nhất quán; tracking cũ chỉ được mô tả là **lần ghi nhận cuối**. Tuổi dữ liệu cao không chứng minh vị trí hiện tại.

Tiền là số nguyên VND, tra bảng policy bằng code; không làm tròn từ số model sinh. Không đủ dữ liệu → `amount_vnd=null`, kèm lý do, thay vì số 0 dễ bị hiểu là không có quyền lợi.

## Ví dụ có thể đối chiếu

Fixture chốt `now=2026-11-27T10:00:00+07:00`; đơn DEMO-1001 có cam kết gốc `2026-11-24T10:00:00+07:00`, ETA sau đó dời tới 26/11 rồi 28/11.

- Code tính trễ đúng **72 giờ**, hai lần dời ETA và quyền lợi demo **30.000 VND**.
- Nếu tracking cập nhật gần nhất là `2026-11-26T22:00:00+07:00`, tuổi dữ liệu là 12 giờ; không gắn cờ tracking cũ.
- Nếu không có cờ ưu tiên cao, hướng chính là ③; phản hồi nói tạo **nháp** voucher chờ duyệt.
- ETA 28/11 được nêu là “dự kiến hiện được hệ thống ghi nhận”, không phải bảo đảm giao.

Nếu cùng đơn được báo đã giao nhưng khách chưa nhận, hướng ④ thắng quyền lợi ③. Nháp chuyển người ghi cả thông tin quyền lợi để nhân viên xem xét.

## Trạng thái nháp và duyệt

```mermaid
stateDiagram-v2
    [*] --> PENDING_REVIEW: tạo nháp nội bộ
    PENDING_REVIEW --> REJECTED: người duyệt từ chối
    PENDING_REVIEW --> CANCELLED: người dùng rút yêu cầu
    PENDING_REVIEW --> EXPIRED: hết hạn hoặc dữ liệu đổi
    PENDING_REVIEW --> APPROVED: người duyệt xác nhận
    APPROVED --> SIMULATED: demo chỉ mô phỏng kết quả
```

`SIMULATED` vẫn không có tác động ra ngoài. MVP có thể dừng ở `PENDING_REVIEW`, chưa cần màn hình duyệt. Trong tích hợp tương lai, phải kiểm owner, order version, policy version, TTL, quyền lợi đã cấp và chống trùng ngay tại thời điểm thực thi; duyệt một nháp cũ không đủ để cho phép hành động.
