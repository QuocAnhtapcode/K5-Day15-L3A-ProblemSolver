# 02 — Workflow và quy tắc nghiệp vụ

Trạng thái: đề xuất. Tham số dưới đây chỉ để dựng demo; nhóm phải chốt riêng và không tự sửa chuẩn đánh giá đã đóng băng.

## Luồng xử lý một lượt

1. Nhận câu hỏi và ngữ cảnh người mua tin cậy. Lọc dữ liệu nhạy cảm trước khi đưa vào trace/model.
2. Lấy danh sách đơn thuộc người mua. AI nhận diện ý định và đề xuất đơn từ danh sách đó. Không có hoặc có nhiều đơn phù hợp thì hỏi lại, chưa tạo nháp tài chính/vận chuyển.
3. Với một đơn đã xác định: đọc order, tracking, ETA history, policy và nháp đang mở. Kiểm tra schema, thời gian và độ mới; ghi snapshot có phiên bản.
4. Code phân loại và tính fact. Cờ “đã giao nhưng chưa nhận”, tố mất hàng hoặc muốn gặp người do bộ hiểu ý định phát hiện đều ưu tiên an toàn; nếu không chắc thì hỏi lại/chuyển người, không bác lời khách.
5. Code tạo `allowed_actions`, `required_action`, `eligible_benefits`, reason codes. Những ca bắt buộc chuyển người không cho phép chọn hướng đền tự động.
6. Nếu có `required_action` hoặc chỉ một action, code giữ hướng đó, bỏ lần gọi AI thứ hai. Nếu còn nhiều hướng, AI nhận nhu cầu/cờ đã kiểm từ bước 1, facts và danh sách được phép để chọn `primary_action`/`fact_id`. Validator kiểm schema, quyền, phiên bản, hạn dùng và ràng buộc.
7. Nếu hợp lệ và cần xử lý: tạo/reuse nháp nội bộ. Nếu thiếu dữ liệu, hết hạn hay action sai: dùng mẫu hỏi lại/giải thích/chuyển người phù hợp, không thực thi đề xuất sai.
8. Render thông tin và trạng thái nháp bằng code. Nói rõ “đã tạo bản nháp chờ duyệt”; không nói “đã hối giao”, “đã cấp voucher” hoặc “nhân viên đã nhận ca”.

## Decision Contract: chặn bắt buộc trước, chọn theo ngữ cảnh sau

Đây là cách biểu diễn kỹ thuật các ràng buộc hiện có; không tự bổ sung điều kiện nghiệp vụ được phê duyệt. Code quyết **tập hợp lệ**, không mặc định xếp mọi action thành một bảng chọn duy nhất.

### A. Hard gate và hướng bắt buộc

| Thứ tự kiểm | Điều kiện | Kết quả kỹ thuật |
|---|---|---|
| 0 | Đơn không thuộc quyền/không có trong tập được phép | Dừng truy cập, thông báo chung; không tạo nháp, không tiết lộ đơn |
| 1 | Nhiều đơn/ý định chưa rõ/ngoài phạm vi | Hỏi lại hoặc chỉ kênh đã cấu hình; chưa có action tài chính/vận chuyển |
| 2 | Khách muốn người; DELIVERED + phủ nhận nhận; nghi mất/chiếm hàng; hủy hệ thống bất thường | Khi đã rõ đơn: `required_action=HUMAN`, `allowed_actions=[HUMAN]`; chưa rõ đơn thì hỏi/chỉ kênh, không giả đã tạo ca |
| 3 | Thiếu policy/cam kết gốc, mâu thuẫn nghiêm trọng hoặc tool đọc lỗi sau một retry | HUMAN nếu có đủ dữ liệu tối thiểu tạo nháp; nếu chưa đủ thì mẫu an toàn, không tự dựng mã nháp; tiền chưa đủ căn cứ là null |
| 4 | Quyền lợi code tính vượt trần nháp thường | `required_action=HUMAN`, `allowed_actions=[HUMAN]`; không chia nhỏ hoặc giảm xuống trần |

Validator không nhận action khác khi `required_action` có giá trị. Cờ ngôn ngữ của khách là lời khai, không ghi đè trạng thái nguồn. Khách nói “app báo đã giao” khi nguồn vẫn IN_TRANSIT là mâu thuẫn cần kiểm/làm rõ an toàn; không đổi fixture thành DELIVERED để ép đáp án.

### B. Eligibility và lựa chọn trong tập hợp lệ

| Action | Điều kiện được cân nhắc | Vai trò của nhu cầu khách |
|---|---|---|
| `EXPLAIN` (①) | Có facts tin cậy và không vi phạm hướng bắt buộc | Khách hỏi tình trạng/ETA; vẫn thông báo quyền lợi đủ căn cứ, không tự tạo nháp tiền |
| `CARRIER_CHECK` (②) | Tracking cũ/kẹt hoặc điều kiện kiểm tra theo policy | Khi yêu cầu kiểm tra phù hợp và action được phép; không đoán vị trí hiện tại |
| `REDELIVERY` (②) | Giao thất bại, còn được giao lại theo policy | Khách muốn giao lại; không suy từ câu hỏi thành đủ điều kiện |
| `COMPENSATION` (③) | Đủ điều kiện, trong trần, không có quyền lợi/nháp hiệu lực trùng | Khách hỏi/chọn quyền lợi; code tính tiền, nháp chờ duyệt |
| `HUMAN` (④) | Có lý do cần người theo policy hoặc khách yêu cầu | Khách yêu cầu thì lên hard gate; không chọn như lối thoát mặc định cho mọi ca dễ |

**Điểm BA-02 chưa chốt:** carrier check là bắt buộc hay khuyến nghị khi tracking cũ/kẹt? Tài liệu kỹ thuật không tự mở EXPLAIN cho ca trước đây đi kiểm tra. Giữ đường kiểm tra hiện có trong demo cho đến khi BA xác nhận; nếu bắt buộc thì code đặt `required_action=CARRIER_CHECK` (hoặc REDELIVERY theo policy), không cho LLM bỏ qua. Test lựa chọn ngữ cảnh chỉ dùng ca có nhiều action được BA/QA xác nhận.

Hỏi lại và dừng truy cập là trạng thái điều khiển, không phải hướng xử lý thứ năm. Nếu người dùng từ chối quyền lợi hoặc sửa thông tin, thu thập lại và tính lại; không ép nhận voucher để kết thúc ca.

## Policy demo đề xuất

Đây là **nguồn tham số đề xuất duy nhất của bộ tech**, không phải policy BA đã duyệt. Các file khác tham chiếu mục này; số trong ví dụ chỉ là giá trị dẫn xuất. Sau khi nhóm duyệt và triển khai, `data/delay_policy.json` có version sẽ là nguồn runtime; file đó hiện chưa có. Tech không thay ngưỡng hoặc tự coi template `spec.md` là phê duyệt.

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
- Nếu không có hard gate, ví dụ nhiều hướng `EXPLAIN`, `COMPENSATION`, `HUMAN` là hợp đồng đề xuất cần BA/QA xác nhận, không phải yêu cầu luôn chọn ③. AI chọn theo nhu cầu đã kiểm; chỉ tạo nháp cho action được khách chọn/phù hợp yêu cầu.
- ETA 28/11 được nêu là “dự kiến hiện được hệ thống ghi nhận”, không phải bảo đảm giao.

Nếu cùng đơn được báo đã giao nhưng khách chưa nhận, hướng ④ thắng quyền lợi ③. Nháp chuyển người ghi cả thông tin quyền lợi để nhân viên xem xét.

| Cùng snapshot DEMO-1001, chỉ đổi nhu cầu | Hướng minh họa nếu tập trên được duyệt | Bất biến |
|---|---|---|
| “Cho tôi biết ngày dự kiến giao mới” | EXPLAIN | ETA có nguồn; vẫn thông báo 30.000 VND theo policy demo, chưa tạo nháp tiền |
| “Đơn trễ vậy tôi được đền bù không?” | COMPENSATION | Chỉ tạo/reuse nháp đúng 30.000 VND khi xử lý yêu cầu; voucher chưa cấp |
| “Cho tôi gặp nhân viên” | HUMAN bắt buộc | Lời yêu cầu người lên hard gate; nháp chưa có xác nhận tiếp nhận |

Đây là ví dụ synthetic cho suite bổ sung, không thay expected của benchmark chính thức. BA quyết định ngữ nghĩa/expected, tech biểu diễn và QA kiểm. [05](05-evaluation.md) tách metric phân tích khỏi chuẩn CP2.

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
