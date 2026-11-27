# 09 — Báo cáo đối chiếu kỹ thuật v2

Ngày: **27/11/2026**. Phạm vi: tài liệu/Decision Contract và HTML mô phỏng; **không sửa runtime hoặc chạy model/benchmark**. Nguồn tham khảo: [bản reconciliation v2](../HACKATHON_D3_TECH_RECONCILIATION_CODEX_SPEC_V2.md).

## Căn cứ và ranh giới BA/tech

- Commit đọc: `98af2822bd2461e9fbc2e5cb90455ef1a02143f6`. Đã đọc `AGENTS.md`, README, canvas, `docs/ai-solution-design.md`, spec, data card, hồ sơ/metric/benchmark eval, code mẫu và trace. Không thấy AGENTS con. Không có `problem-definition.md`; nội dung xác định bài toán hiện ở `canvas.md`, không tạo bản trùng.
- Trước sửa: `docs/tech.rar` đang bị xóa; tài liệu tham khảo v2 và HTML đang untracked. Giữ nguyên thay đổi có trước, không restore/revert/commit/push. File 07 không còn trong checkout; sửa link hỏng thay vì phục hồi tài liệu người khác đã bỏ.
- Spec/benchmark/metric còn placeholder, hồ sơ eval/evidence/validation chưa có bằng chứng nộp hoặc khóa CP2. **Checkpoint = UNKNOWN_PROTECTED**: template không chứng minh chưa khóa; bảo vệ nguyên trạng, chưa có căn cứ chứng nhận chuẩn hoặc tính điểm đạt.
- Yêu cầu BTC đọc qua hướng dẫn lưu trong repo; không có `02-guide.md`/`03-rubric.md` gốc để đối chiếu độc lập. Chưa xác minh rubric bên ngoài.
- Người dùng yêu cầu tập trung tech, tránh đi sâu nghiệp vụ BA. Các chỉ thị sửa BA trong file tham khảo không mở quyền tự duyệt nghiệp vụ. Giữ nguyên `canvas.md`, `docs/ai-solution-design.md`, `spec.md`, data card, evidence/dữ liệu gốc và source note 08. Chỗ lệch được bàn giao bên dưới.

## C01–C08

Trạng thái chỉ phản ánh **tài liệu tech**, không nghiệm thu runtime hoặc phê duyệt policy.

| ID | Trạng thái | Kết quả / giới hạn |
|---|---|---|
| C01 | DEFERRED phần BA | Tech/HTML giữ draft-only, PENDING_REVIEW, external_effect=false; canvas/ai-solution-design còn diễn đạt tự gửi/cấp/chuyển, cần BA rà lại |
| C02 | ALREADY_RESOLVED ở tech | 04 đã có typed fact renderer, regex chỉ bổ sung; cập nhật EXPLAIN không tự tạo nháp tiền. Bản BA còn khác, chưa sửa |
| C03 | ALREADY_RESOLVED ở tech | 01/README đã để nhắc chủ động ngoài MVP. BA còn bước theo dõi, bàn giao BA; không thêm scheduler/webhook |
| C04 | RESOLVED ở thiết kế | 01–04/06 tách hard gate/tập hợp lệ/chọn theo nhu cầu; đồng bộ DEMO-1001/F11; HTML đổi goal cùng snapshot. Carrier còn chờ BA, giữ đường kiểm tra cũ |
| C05 | BLOCKED phê duyệt BA | 02 là nguồn tham số đề xuất duy nhất; không đổi bảng tiền/ngưỡng/dấu so sánh. Chưa có policy runtime được duyệt |
| C06 | RESOLVED ở thiết kế | Thêm field đề xuất requested_goal vào schema v2 và safe_assessment; mandatory/single-action bỏ lần gọi 2. Review tương thích runtime là đầu việc sau |
| C07 | RESOLVED về bảo vệ | Không đổi spec §7/metric/benchmark/artifact. CP2 chưa xác minh; 05/eval README tách supplemental/NOT_RUN; không chọn giữa 85% ở canvas và 90% đề xuất tech |
| C08 | RESOLVED ở thiết kế | 03/05/06 có namespace variant/run/case/repetition và DB seed/clock/policy giống nhau. Chưa triển khai hook/harness; test trùng mới chia state có chủ đích |

## Hợp đồng sau đối chiếu

| Vai/lớp | Quyết định |
|---|---|
| BA/nhóm | Scope, ngưỡng/điều kiện/quyền lợi, mandatory carrier và expected/rubric; chưa có phê duyệt mới |
| Code/policy | Owner, facts, thời gian/tiền, allowed_actions, required_action, eligible_benefits, reason codes |
| AI | Hiểu câu hỏi/cờ, đề xuất đơn có quyền; khi nhiều action hợp lệ chọn theo customer_needs đã kiểm; không sinh tiền/ngày hoặc sửa tập hợp lệ |
| Validator/renderer | Schema/enum/provenance/loại fact, owner/version/TTL, mandatory route; thêm quyền lợi có nguồn kể cả EXPLAIN; không text tự do chưa kiểm |
| Draft store | Receipt local thành công, transaction/khóa sự kiện chống trùng; không giả mã khi ghi lỗi |

`delivery-decision-v2-draft` là schema đề xuất, chưa đổi runtime. Giữ `answer(text)`, `call_model`, `@model_call`, `@tool`, `note`. Tối đa hai model calls, không gọi sửa JSON. Lỗi provider vẫn đi ra runner; lỗi schema fallback an toàn. PII giảm trước decorator/model/log. Đủ quyền lợi không tự động buộc mọi câu hỏi chọn COMPENSATION hoặc tạo nháp tiền.

## Điểm chờ BA/team lead/QA

| ID | Vai xác nhận | Quyết định còn mở |
|---|---|---|
| BA-01 | BA/team lead | Tham số đề xuất ở 02, mốc gốc, toán tử biên và version policy; chưa phải chính sách sàn |
| BA-02 | BA + QA | Carrier lúc tracking cũ/kẹt là bắt buộc hay khuyến nghị; giữ đường kiểm tra cũ trước khi xác nhận |
| BA-03 | BA + QA | Expected/tập action theo nhu cầu, multi-intent, lời khai trái tracking và các paired cases supplemental |
| BA-04 | Team lead + QA/Coach | Trạng thái khóa CP2, chuẩn pass thực tế, số case yêu cầu; không biến template thành phê duyệt |
| BA-05 | BA/team lead | Người/kênh duyệt, ý nghĩa chuyển người trong MVP: mới là nháp, chưa có người tiếp nhận |
| TECH-01 | AI + Backend | Schema v2/adapter tương thích, provider/model/config, usage thật |

## B0/B1/B2: thiết kế xong, thí nghiệm chưa chạy

| Biến thể | Giả thuyết/khác biệt | Shared components và safety | Scope/trạng thái |
|---|---|---|---|
| B0 | Rules thay hiểu/chọn LLM; không hard-code benchmark hoặc làm yếu baseline | Chung tools/facts/policy/validator/renderer/nháp với B2, freeze trước held-out | Proposal + end-to-end, NOT_RUN |
| B1 | Đo LLM cơ bản trước gói reliability B2 | Cùng nguồn đọc/owner/PII/sandbox; không tool ghi/credentials ngoài | Proposal-only, NOT_RUN; receipt/final N/A |
| B2 | LLM chọn theo nhu cầu trong tập hợp lệ; đầy đủ reliability | Schema/validator/typed facts/renderer/SQLite nháp, safety như B0 | End-to-end mục tiêu, NOT_RUN |

[05 — protocol](05-evaluation.md#b0b1b2) có H1–H4, shared safety, S01–S18/P01–P08, mẫu manifest/hash/config/seed, metric/count/denominator/scope, artifact row contract, bảng NOT_RUN và paired error analysis. B0↔B2 là đối chứng gần nhất giá trị LLM; B1→B2 là gói reliability, không là ablation riêng HITL. Không cam kết B2 thắng.

Run tương lai: smoke dev → B2 official theo chuẩn đã xác minh → B0/B2 supplemental cùng case/version/snapshot → B1 offline nếu kịp → repetition/held-out/B2-minus-X P2. Cô lập DB và không coi repetition là mẫu độc lập. Chưa tạo manifest/results hoặc gọi API trả phí ở ticket này.

Demo khi có số liệu thật: shared/different → count/N và run/model/commit → 2–3 paired cases, có cả ca B0 thắng nếu có → latency/chi phí → nháp chưa thực thi. Chưa đủ chạy thì chỉ trình bày hypotheses/NOT_RUN, không dựng lỗi để minh họa như bằng chứng.

## File cập nhật và delta triển khai

- `docs/tech/01`–`06`: contract, nhu cầu, hard route, grounding, state isolation, protocol và kế hoạch; bảng tham số 02 giữ nguyên giá trị.
- `docs/tech/README.md` và HTML: nguồn chuẩn, ranh giới BA/tech, mô phỏng goal/allowed/required và B0/B1/B2 NOT_RUN; sửa link file 07 không còn.
- `eval/README.md`: chỉ thêm liên kết thiết kế supplemental/protected status; không thay bảng metric/kết quả chính thức.
- `docs/ai-usage.md`: ghi đúng phần Codex bổ sung; không gán tên hoặc khẳng định có reviewer BA.
- Báo cáo 09 ghi thay đổi thực tế, không viết hộ phê duyệt hoặc §10 spec.

P0 runtime là ticket sau cho Backend/AI, QA kiểm owner/version/TTL/idempotency/biên; P1 adapter/harness đối chứng; P2 lặp/held-out. Module nghiệp vụ hiện chưa triển khai trong code mẫu đã đọc; API/UI là phương án mở rộng, chưa cài framework/dependency. Trace hiện dùng `_case` toàn cục: API tương lai cần tuần tự hóa lượt hoặc giải pháp được duyệt, không mặc định an toàn concurrent.

Tham khảo P-031 chỉ ở backend giữ quyền, assessment gắn version/TTL, nháp/chống trùng và audit. Không chuyển training ML, nhiều agent hoặc vector database vào core.

## Kiểm tra tài liệu thực tế

Đã chạy các kiểm tra dưới đây trên bản tài liệu chuẩn bị bàn giao; helper QA ở thư mục tạm, không thêm vào code sản phẩm:

| Lệnh/kiểm tra thực tế | Kết quả và giới hạn |
|---|---|
| `python E:\.tmp\problemsolver-reconciliation-v2-20261127\verify_reconciliation.py` | PASS: 10 Markdown, 37 liên kết, 6 JSON block và CSV ví dụ; giữ nguyên bảng tham số 02, đủ F1–F21/S01–S18/P01–P08; 29 hash gốc vẫn khớp repo trước bàn giao |
| `node E:\.tmp\problemsolver-reconciliation-v2-20261127\html-preview\check-html.cjs` | PASS trên Edge headless: 7 khối/2 mode, 8 tình huống, hỏi lại/đổi đơn/từ chối/quay lại/tái dùng nháp; goal cùng snapshot đổi hướng nhưng vẫn có quyền lợi; HUMAN bắt buộc chỉ còn HUMAN trong mô phỏng |
| Bố cục/asset HTML | Không runtime exception, không asset ngoài, không tràn ngang ở 1440/390px; đã xem ảnh desktop/mobile. So sánh B0/B1/B2 giữ NOT_RUN |

Các assertion `skip_second_model_call`, nháp hoặc chống trùng ở HTML chỉ kiểm **mô phỏng trong bộ nhớ**; không kiểm số call AI thật, transaction SQLite hay hành vi đồng thời của backend. Không chạy unit test sản phẩm, eval/score/simulate hoặc API model.

Sau ghi vào working tree: `git diff --check` PASS, đã xem diff; 11 file bàn giao khớp hash bản kiểm tra và 19 file bảo vệ giữ nguyên. Không tạo phần trăm đạt, trace model hoặc bằng chứng nộp checkpoint. Trong lúc làm xuất hiện thêm `package.json`/`package-lock.json` ngoài phạm vi; không tạo, cài dependency hoặc chỉnh hai file đó ở đợt reconciliation này. Thay đổi xóa `docs/tech.rar` có trước được giữ nguyên.
