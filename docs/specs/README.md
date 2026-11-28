# Từ SPEC đề xuất đến implementation

Ba tài liệu tại đây được đọc đầy đủ và giữ nguyên. Chúng là thiết kế đề xuất ở thời điểm chưa audit repo, không phải bằng chứng đã hoàn thành hoặc nguồn được phép thay checkpoint.

Kết quả đối chiếu hiện hành: [audit và quyết định](../tech/10-implementation-audit.md), [benchmark mới](../../benchmark.md), [Gemini Free Tier](../gemini-free.md), [migration ORD](../../data/ord-migration-report.json).

Danh sách phần đánh giá còn thiếu và thứ tự làm tiếp: [BENCHMARK_PENDING_WORK.md](BENCHMARK_PENDING_WORK.md).

- Đã triển khai: facts-only adapter, fail-closed với dữ liệu future/conflict/unknown, đếm ETA muộn, precedence trạng thái, privacy-safe projection, chat chọn goal/schema và code renderer, local pending draft có version/TTL/idempotency, trace web riêng, đối chứng B0/B1/B2 official và Gemini run-3.
- Chưa phê duyệt: OQ-01…08, hub-role, policy tài chính/pickup ORD. Không thực thi hủy/hoàn tiền/cấp PIN hoặc giả người thật tham gia.
- Chưa có bằng chứng hoàn tất: hai human reviewers, challenge/held-out độc lập, stability, strict/adaptive/token ablation và cost Gemini. Các mục PROPOSED không được đổi thành PASS.
- `PROBLEMSOLVER_RULE_ENGINE_TOP1_SPEC.md` được adaptive spec tham chiếu nhưng chưa có trong repo; không bịa nội dung thay thế.

Ưu tiên tiếp theo để tranh giải là chấm độc lập và bổ sung evaluation đủ khó để phân biệt rules với LLM, rồi hoàn thiện video/slide từ kết quả thật. Không thêm framework hoặc scope nghiệp vụ chỉ để làm kiến trúc lớn hơn.
