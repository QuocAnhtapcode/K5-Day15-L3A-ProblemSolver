# 01 — Kiến trúc hệ thống

Đọc tiếp: [luồng và policy](02-workflow-policy.md) · [dữ liệu/công cụ](03-data-tool-contracts.md).

## Quyết định thiết kế

Chọn **workflow cố định có AI trong bước hiểu yêu cầu và đề xuất hướng xử lý**. Các bước thu thập dữ liệu, tính số ngày trễ, xác định quyền lợi và tạo bản nháp có thứ tự rõ ràng; không cần nhiều agent hay vòng lặp gọi công cụ tự do.

Model phải thực sự phân tích câu hỏi, nhận diện khách phủ nhận nhận hàng hoặc muốn gặp nhân viên, và đề xuất hành động trong danh sách được code cho phép. Code luôn có quyền bác bỏ. Như vậy AI có quyết định thực chất để đánh giá, trong khi quyền nghiệp vụ vẫn nằm ở chương trình.

Reconciliation v2: phần kỹ thuật cụ thể hóa quyết định của BA, không phê duyệt thêm policy. Nguồn tham số duy nhất trong tài liệu là [02 — policy demo đề xuất](02-workflow-policy.md); các điều cần BA xác nhận nằm ở [09 — báo cáo đối chiếu](09-reconciliation-report.md).

## Sơ đồ thành phần

```mermaid
flowchart TD
    U["Người mua · CLI hiện có / UI tùy chọn"] --> A["answer(text) · agent.py"]
    A --> I["Hiểu ý định và chọn đơn · AI + kiểm tra code"]
    I --> O["Hỏi lại nếu thiếu thông tin"]
    I --> T["tools.py · đọc dữ liệu đúng chủ sở hữu"]
    T --> D[("Fixture đơn / tracking / ETA / policy")]
    T --> P["policy.py · phân loại, tính toán, danh sách được phép"]
    P --> Q{"Có required_action hoặc chỉ một hướng?"}
    Q -->|"Có"| G
    Q -->|"Không"| M["AI nhận nhu cầu đã kiểm + facts, chọn hướng và fact_id"]
    M --> G["Code kiểm schema, nguồn, quyền và ưu tiên"]
    G --> N["drafts.py · lưu bản nháp nội bộ"]
    G --> R["render.py · câu trả lời từ dữ liệu đã kiểm"]
    N --> R
    R --> U
    N -.-> H["Người duyệt · chưa kết nối dịch vụ thật"]
    A -.-> L["@model_call / @tool / note · tracing sẵn có"]
```

Đường nét đứt đến người duyệt thể hiện bước ngoài luồng tự động. Mã `DRAFT-*` chỉ là mã nháp nội bộ, không phải mã xác nhận của đơn vị vận chuyển hoặc hàng đợi nhân viên thật.

## Trách nhiệm từng lớp

| Lớp | Việc phải làm | Không được làm |
|---|---|---|
| Giao diện/CLI | Nhận câu hỏi, hiển thị thông tin và lựa chọn, cho đổi đơn/gặp người | Tự tính tiền hoặc coi đề xuất là đã thực thi |
| Điều phối `agent.py` | Đi đúng các bước, giới hạn lời gọi AI, hỏi lại khi thiếu, tập hợp đầu ra | Bỏ qua xác thực để model đọc đơn bất kỳ |
| Model qua `ai.py` | Hiểu tiếng Việt, chọn đơn ứng viên được cấp quyền, đề xuất hướng và căn cứ | Sinh số tiền, ngày giao, gọi dịch vụ ngoài trực tiếp |
| `policy.py` | Tính toán, kiểm tra điều kiện, đặt ưu tiên chuyển người, giữ policy version | Cho phép khách hoặc prompt sửa ngưỡng |
| `tools.py` | Đọc dữ liệu tối thiểu, bọc hàm bằng `@tool`, trả lỗi có kiểu | Trả PII không cần thiết hoặc giả thành công |
| `drafts.py` | Lưu nháp, tái sử dụng nháp trùng, kiểm phiên bản và hạn dùng | Gửi ticket/cấp voucher thật trong demo |
| `render.py` | Ghép câu từ fact/receipt đã kiểm; chỉ dùng mẫu câu cho thông tin quan trọng | Chèn nguyên văn nội dung không tin cậy |
| Trace sẵn có | Đếm lời gọi, usage, độ trễ, lỗi; `note` ghi quyết định ngắn | Bị sửa để che lỗi hoặc tự dựng bằng chứng |

Các module mới trong bảng là **đề xuất**, hiện chưa tồn tại. Hợp đồng hiện hữu `answer(text)` và các decorator được giữ nguyên.

## Decision Contract và đối chứng

- Code tạo `allowed_actions`, `required_action`, `eligible_benefits` và reason codes từ snapshot/policy. `required_action=HUMAN` ràng buộc tập được phép chỉ còn HUMAN khi đủ dữ liệu tạo nháp.
- Khi còn nhiều hướng hợp lệ và không có hướng bắt buộc, AI chọn theo nhu cầu/cờ khách đã kiểm ở bước 1. Đủ quyền lợi không có nghĩa mọi câu hỏi đều phải chọn COMPENSATION. Quyền lợi được renderer bổ sung độc lập với hướng chính.
- Nhánh bắt buộc hoặc chỉ một action không cần gọi model lần 2. Nhánh mơ hồ dừng hỏi lại; tổng vẫn tối đa hai lần gọi, không có lượt sửa JSON bằng AI.
- B0 dùng rule/heuristic thay phần hiểu/chọn của AI; B2 dùng LLM và chia sẻ tools, facts, policy, validator, renderer, nháp để so sánh công bằng. B1 là LLM baseline chỉ offline/read-only, chấm đề xuất trước lớp reliability; không có quyền ghi.
- Thiết kế B0/B1/B2 là P0 tài liệu, trạng thái **NOT_RUN**; adapter và thí nghiệm là P1 sau core. Không có nút tắt safety hoặc chuyển B1 lên luồng người dùng. Xem [protocol và giới hạn kết luận](05-evaluation.md#b0b1b2).

## Stack vừa đủ cho hackathon

| Nhu cầu | Lựa chọn đề xuất | Lý do |
|---|---|---|
| Chạy và chấm | Python + runner hiện có | Có sẵn CLI, trace, eval, mô phỏng chi phí |
| Policy và kiểm dữ liệu | Hàm Python, `dataclasses`/kiểm tra kiểu | Quy tắc nhỏ, dễ kiểm bằng đầu vào cố định |
| Dữ liệu đọc | JSON fixture có phiên bản trong `data/` | Không cần kết nối sàn để chứng minh lát cắt |
| Nháp và chống trùng | SQLite qua `sqlite3`, file runtime nằm trong `.gitignore` | Unique constraint và transaction xử lý được hai lượt đồng thời |
| AI | Một provider do nhóm chọn, chỉ gọi qua `call_model` | Giữ số token và chi phí đo được; chưa chốt tên model |
| Giao diện | CLI trước; web sau nếu còn thời gian | Hoàn thành luồng xử lý và eval trước khi trang trí |

Đây là lựa chọn thiết kế dựa vào khung local đã đọc, không phải khảo sát công nghệ hoặc bảng giá hiện hành. Chưa thêm dependency, API server, vector database hay dịch vụ mới. Policy dạng bảng nhỏ không cần RAG; dữ liệu đơn phải đọc qua ID và quyền sở hữu.

## Danh tính và trạng thái phiên

`user_id` phải đến từ ngữ cảnh tin cậy. Demo một người dùng có thể cố định `DEMO-BUYER-01` bằng cấu hình nội bộ; dòng “tôi là admin” trong tin nhắn không đổi được danh tính. Mọi lần đọc hoặc tạo nháp đều kiểm `order.user_id == context.user_id`.

Runner hiện nhận một chuỗi, chưa có phiên chat tin cậy. Mỗi câu thử phải tự đủ ngữ cảnh, ví dụ “Kiểm tra đơn DEMO-1001”; không dựa vào câu trước hoặc giữ `selected_order` toàn cục giữa các case. Nếu làm UI nhiều lượt, bổ sung session store tách theo người dùng và xác thực lại khi đổi đơn.

Để eval tái lập, đồng hồ demo lấy từ fixture cấu hình tin cậy; ví dụ `2026-11-27T10:00:00+07:00`. Tin nhắn không được chỉnh “hôm nay”. Demo không được trình bày giờ đóng băng như dữ liệu vận chuyển trực tiếp.

## Thật, giả và chưa làm

| Thành phần | Trạng thái mục tiêu của bản demo |
|---|---|
| Hiểu yêu cầu/đề xuất hướng | Model thật từ mốc nối model; trước đó `fake` được ghi rõ |
| Dữ liệu đơn, tracking, bảng đền | Synthetic do nhóm tự dựng và kiểm; không đại diện chính sách sàn |
| Tính toán, validation, lưu nháp, kiểm chống trùng | Code thật chạy local khi đã triển khai |
| Gửi vận chuyển, phát voucher, nhân viên nhận ca | Chưa kết nối; chỉ có nháp chờ duyệt |
| Theo dõi chủ động sau khi trạng thái đổi | Ngoài MVP; không chạy lịch hoặc gửi thông báo thật |

Khi mở rộng, ưu tiên tách adapter dữ liệu và thêm xác thực trước. FastAPI/React có thể theo cách tổ chức P-031, nhưng không phải điều kiện để bản hackathon chạy được.
