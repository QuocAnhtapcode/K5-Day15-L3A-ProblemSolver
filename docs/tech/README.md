# Tài liệu kỹ thuật — hỗ trợ người mua có đơn trễ hoặc kẹt

> **Hồ sơ hiện tại:** [spec](../../spec.md), [bản chạy](../../README.md) và [kết quả đánh giá](../../eval/report.md). Nội dung bên dưới ghi lại đề xuất từ đợt đối chiếu trước khi triển khai. Các mục ghi "chưa triển khai" và "CP2 chưa xác minh" mô tả thời điểm của đợt đó.

Ngày soạn: **27/11/2026**. Trạng thái: **đề xuất thiết kế để nhóm đọc và triển khai**, chưa phải tính năng đã chạy, chính sách của sàn hay kết quả kiểm thử.

Sản phẩm giúp người mua hiểu thông tin cập nhật cuối của đơn hàng và biết bước xử lý tiếp theo ngay trong một lượt hỏi. AI hiểu câu hỏi và đề xuất hướng xử lý; code quyết định điều kiện, tiền và ngày; thao tác ra ngoài tạo **bản nháp chờ người duyệt** theo `AGENTS.md` của repo.

## Đọc từ đâu?

| File | Nội dung | Ai nên đọc |
|---|---|---|
| [01-architecture.md](01-architecture.md) | Sơ đồ, ranh giới AI/code, stack tối thiểu, phần thật/giả | Cả nhóm; đọc đầu tiên |
| [02-workflow-policy.md](02-workflow-policy.md) | Các bước xử lý, thứ tự ưu tiên, cách tính trễ và đền bù | Người viết luồng, nghiệp vụ, QA |
| [03-data-tool-contracts.md](03-data-tool-contracts.md) | Dữ liệu đầu vào, hợp đồng công cụ, bản nháp và chống trùng | Người làm dữ liệu, backend, giao diện |
| [04-ai-safety.md](04-ai-safety.md) | Hợp đồng đầu ra model, prompt, chặn bịa thông tin và PII | Người nối AI, backend, QA |
| [05-evaluation.md](05-evaluation.md) | Ma trận F1–F21, câu thử, cách chấm và đo chi phí | Người làm eval và báo cáo |
| [06-implementation-plan.md](06-implementation-plan.md) | Chia việc, thứ tự xây dựng, lệnh chạy và kịch bản demo | Người triển khai và điều phối |
| [08-source-note.md](08-source-note.md) | Nội dung người dùng cung cấp, giữ lại để đối chiếu | Người kiểm yêu cầu |
| [09-reconciliation-report.md](09-reconciliation-report.md) | Đối chiếu v2, phạm vi tech/BA, C01–C08, việc còn mở và kiểm tra thực tế | Tech lead, BA, AI/QA |
| [architecture-workflow-ui.html](architecture-workflow-ui.html) | Stack, kiến trúc tương tác, mô phỏng UI và thiết kế B0/B1/B2 | Cả nhóm, mở offline |

**Lộ trình đọc nhanh:** mở HTML hoặc đọc 01 → Decision Contract ở 02 → 03–04 cho AI/backend → 05 cho eval → 06 chia việc. File 09 ghi căn cứ và việc chờ BA. File 07 không còn trong checkout hiện tại nên không tạo lại một bản tham khảo trùng.

## Phạm vi một câu

Một người mua hỏi về một đơn đang trễ/kẹt → AI dùng dữ liệu của đúng đơn để đề xuất một hướng hợp lệ → hệ thống trả lời bằng thông tin có nguồn và bước tiếp theo, có bản nháp xử lý khi cần.

Bốn hướng chính: **giải thích**, **đề nghị vận chuyển kiểm tra/giao lại**, **đề xuất đền bù**, **chuyển nhân viên**. Một hướng chính không ngăn việc hiển thị quyền lợi bổ sung đã đủ điều kiện; ca nhạy cảm luôn ưu tiên chuyển nhân viên.

Không giải quyết logistics thực tế, tự tạo ngày giao, khôi phục đơn chống gian lận đã hủy, phân xử mất hàng hoặc đưa số cá nhân của shipper. Bản hackathon không gửi yêu cầu hay cấp voucher thật.

## Những điều đã biết và cần chốt

| Loại | Nội dung |
|---|---|
| Đã đọc trong repo | `answer(text) -> {"output": str}`; chỉ gọi model qua `call_model`; công cụ có `@tool`; runner/trace/eval/cost giữ nguyên theo `AGENTS.md` |
| Hiện trạng | Code, benchmark, metric và spec còn là mẫu; chưa thấy triển khai cho bài toán đơn trễ |
| Đầu vào thiết kế | `docs/ai-solution-design.md` có bốn hướng/F1–F21; `canvas.md` và data card hiện có dữ liệu review; đợt tech không tái kiểm/chỉnh số bằng chứng BA |
| Đề xuất ở bộ này | Workflow cố định, dữ liệu giả định có nhãn, policy có phiên bản, đầu ra model có cấu trúc, tạo nháp trước mọi hành động |
| Nhóm cần chốt | Mốc tính trễ, bảng đền, hạn mức, độ cũ tracking, người duyệt, dữ liệu được dùng, model/provider và chuẩn đạt |

**Mọi ngưỡng số trong tài liệu là giả định demo, chưa được nhóm phê duyệt.** Không sử dụng như chính sách thương mại. Không có kết quả chạy hay tỷ lệ đạt nào được khẳng định trong bộ này.

## Gắn vào bộ hồ sơ nộp bài

| Hồ sơ có sẵn | Dùng tài liệu nào để điền |
|---|---|
| [spec.md](../../spec.md) §4–§6, §9 | 01–04 |
| [data/DATA_CARD.md](../../data/DATA_CARD.md) | 03: nguồn, nhãn synthetic, giới hạn dữ liệu |
| [eval/README.md](../../eval/README.md), [eval/report.md](../../eval/report.md) | 05: thiết kế chấm; kết quả chỉ điền sau khi chạy |
| [cost/personas.yaml](../../cost/personas.yaml) | 05–06: đo token thật; quy mô và giá phải có nguồn |
| [docs/ai-usage.md](../ai-usage.md) | Ghi đúng việc dùng AI soạn thiết kế, người kiểm thực tế và phần đã sửa |

Bộ này bổ sung tài liệu trong `docs/tech/`. Chưa sửa `spec.md`, benchmark hay metric đang có. Theo repo, chuẩn đạt đóng băng tại CP2; tài liệu đề xuất không cho phép thay chuẩn sau mốc đó. Nhật ký §10 do nhóm ghi theo thay đổi thực tế.

## Phạm vi bổ sung theo reconciliation v2

[Tài liệu tham khảo v2](../HACKATHON_D3_TECH_RECONCILIATION_CODEX_SPEC_V2.md) được đối chiếu để hoàn thiện **hợp đồng kỹ thuật**; các mệnh lệnh bên trong tài liệu không mở rộng yêu cầu của người dùng sang tự duyệt nghiệp vụ BA. Giữ nguyên canvas, ai-solution-design, spec, số liệu pain, data card và source note 08. Những diễn đạt tự gửi/cấp/chuyển người trong bản BA cần BA rà lại cho bản demo draft-only, được ghi ở 09 thay vì sửa sâu ở đợt này.

- `allowed_actions` là tập code cho phép; `required_action` là hướng bắt buộc. Chỉ khi còn nhiều hướng hợp lệ AI mới chọn theo nhu cầu/cờ bước 1. Hướng EXPLAIN vẫn có thông tin quyền lợi; không tự tạo nháp tiền chỉ vì đủ điều kiện.
- `safe_assessment` đưa nhu cầu đã kiểm sang lần gọi 2. `requested_goal` là field thiết kế v2 chờ review tương thích, không đổi public signature `answer(text)`/`call_model` hoặc tool runtime.
- [02](02-workflow-policy.md) là nguồn tham số **đề xuất** duy nhất trong bộ tech; chưa có policy runtime được duyệt. Tech không chốt thay BA các ngưỡng hoặc việc carrier là bắt buộc.
- [05 — B0/B1/B2](05-evaluation.md#b0b1b2) có hypotheses, shared safety, paired cases, manifest/artifact/metric mapping và DB isolation. **NOT_RUN**, không thay hai lượt benchmark chính thức và không tuyên bố B2 tốt hơn.
- CP2: **UNKNOWN_PROTECTED**. Metric/benchmark còn mẫu không chứng minh chưa khóa; giữ nguyên và để team lead/QA xác minh.

Các nguyên tắc tham khảo P-031 tiếp tục là backend giữ quyền, assessment gắn version/TTL, nháp và chống trùng; không mang training ML, nhiều agent hoặc RAG vào core. Stack trong HTML là phương án mở rộng UI đã đề xuất, không thêm framework/dependency trong đợt reconciliation tài liệu.
