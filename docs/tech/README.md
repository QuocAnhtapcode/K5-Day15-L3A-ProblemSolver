# Tài liệu kỹ thuật — hỗ trợ người mua có đơn trễ hoặc kẹt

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
| [07-reference-p031.md](07-reference-p031.md) | Những nguyên tắc học từ P-031 và cách áp dụng vừa sức | Người cần giải thích lựa chọn kiến trúc |
| [08-source-note.md](08-source-note.md) | Nội dung người dùng cung cấp, giữ lại để đối chiếu | Người kiểm yêu cầu |

**Lộ trình đọc nhanh:** mọi người đọc file này → 01 → bảng quyết định ở 02. Người code đọc thêm 03–04; người kiểm thử đọc 05; chia việc bằng 06. File 07 giúp trả lời “vì sao thiết kế như vậy?”.

## Phạm vi một câu

Một người mua hỏi về một đơn đang trễ/kẹt → AI dùng dữ liệu của đúng đơn để đề xuất một hướng hợp lệ → hệ thống trả lời bằng thông tin có nguồn và bước tiếp theo, có bản nháp xử lý khi cần.

Bốn hướng chính: **giải thích**, **đề nghị vận chuyển kiểm tra/giao lại**, **đề xuất đền bù**, **chuyển nhân viên**. Một hướng chính không ngăn việc hiển thị quyền lợi bổ sung đã đủ điều kiện; ca nhạy cảm luôn ưu tiên chuyển nhân viên.

Không giải quyết logistics thực tế, tự tạo ngày giao, khôi phục đơn chống gian lận đã hủy, phân xử mất hàng hoặc đưa số cá nhân của shipper. Bản hackathon không gửi yêu cầu hay cấp voucher thật.

## Những điều đã biết và cần chốt

| Loại | Nội dung |
|---|---|
| Đã đọc trong repo | `answer(text) -> {"output": str}`; chỉ gọi model qua `call_model`; công cụ có `@tool`; runner/trace/eval/cost giữ nguyên theo `AGENTS.md` |
| Hiện trạng | Code, benchmark, metric và spec còn là mẫu; chưa thấy triển khai cho bài toán đơn trễ |
| Đầu vào thiết kế | Tài liệu người dùng gửi có bốn hướng xử lý và F1–F21; các số review trong đó chưa được kiểm chứng bằng dữ liệu gốc |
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
