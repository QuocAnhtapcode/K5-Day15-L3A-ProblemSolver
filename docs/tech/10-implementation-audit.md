# Audit triển khai từ docs/specs · 28/11/2026

Baseline Git: `a0f0d11c1a60ef488e6fbbc9e33fc7c601c90d8a`, working tree sạch trước thay đổi. Đã đọc đủ ba tài liệu trong `docs/specs/`, đối chiếu AGENTS, spec chính thức, FSD, rules, code, tests và hồ sơ eval/cost. Đây là nhánh cải tiến local, không xác nhận thay đổi đã nộp checkpoint.

## Inventory trước sửa

| Phần | File thật | Trạng thái và nhận xét |
|---|---|---|
| Workflow official | `codebase/agent.py`, `tools.py` | DONE với Qwen theo artifact lịch sử; chưa đo Gemini |
| Gemini | `codebase/ai.py`, `.env.example` | NOT_IMPLEMENTED; chỉ có Ollama/Anthropic/fake |
| Web | `order_api.py`, `order_workflow.py`, `frontend/src/OrderWorkspace.tsx` | PARTIAL: API local, cookie và lock phiên; chat còn sinh tự do |
| Dữ liệu ORD | `order_data.py`, `spec/database_ps.json` | PARTIAL: adapter còn đoán hub_role và đọc projection/nhãn legacy |
| Rules | `rule_engine.py`, `tests/test_rule_engine.py` | PARTIAL: test reference đã có, thiếu dữ liệu future/conflict/unknown, fallback ON_TRACK thiếu căn cứ |
| B0/B1/B2 | chưa có runner/variants | NOT_IMPLEMENTED; run-1/2 không phải đối chứng |
| Human review | `eval/README.md` | NOT_RUN: chưa có hai người chấm độc lập |
| Held-out/optimization | chưa có artifact | NOT_RUN; không tự gọi test do Codex tạo là held-out độc lập |
| TOP1 SPEC được adaptive spec nhắc | `PROBLEMSOLVER_RULE_ENGINE_TOP1_SPEC.md` | MISSING trong repo |
| Cost | `cost/simulate-1.csv`, summary, personas | Có artifact lịch sử; không cần tạo lại để khớp nhận xét thiếu file trong spec đề xuất |

## Quyết định triển khai

1. Cấu hình Gemini có free tier, không bật billing, không fallback sang provider/model trả phí. Token lấy usage thật. Adapter không thể xác minh billing tier của project từ API key; free tier phải được kiểm tra trên AI Studio.
2. Chỉ sửa tính đúng/safety và luồng local: LLM phân loại mục tiêu trong schema; code render facts, không nhận tiền/ETA/câu khẳng định do model tự viết. Eligibility không tự tạo hành động. Giữ entrypoint và runner BTC.
3. FSD hủy/hoàn tiền tức thì xung đột AGENTS: mọi yêu cầu chỉ `PENDING_REVIEW`, không đổi trạng thái vận chuyển hay hứa hoàn tiền. Pickup chỉ bản nháp hỏi bưu cục; không phát PIN nhận hàng. Không tự duyệt OQ tài chính/SLA/hub role.
4. ORD và DEMO giữ hai dataset/clock riêng. Không thay official fixture bằng 40 đơn ORD. Không lấy nhãn diagnosis/routing/map legacy làm quyết định runtime.
5. B0/B1/B2 nếu chạy sẽ ghi thư mục supplemental riêng, chấm tự động chỉ các invariant xác định được; chấm semantic và rubric chính thức vẫn cần người. Không tự điền pass lịch sử.

## Khóa bảo toàn

Đã chụp SHA-256 18 mục gồm framework, benchmark/metrics, fixtures/policy, raw ORD, báo cáo và artifact lịch sử, cùng nguyên văn §7; manifest local `.demo-state/protected-before.json`. Kiểm lại sau sửa. Không sửa các file đó; bổ sung báo cáo riêng.

## Phần cần nhóm xác nhận

OQ-01…08, mapping hub_role, chính sách hủy/pickup và quyền lợi ORD vẫn chưa có phê duyệt BA: chỉ đọc/nháp, không mở quyền thực thi. Hai thành viên thật cần tự chấm output; phỏng vấn/khảo sát và video làm sau theo chỉ dẫn của nhóm. Không có bảo đảm thứ hạng từ cải tiến kỹ thuật.


## Kết quả sau triển khai

| Ticket | Trạng thái | Bằng chứng / giới hạn |
|---|---|---|
| T0 Audit & khóa | DONE | `scripts/verify_frozen.py`: 18/18 mục không đổi byte tại máy; `--portable` kiểm nội dung LF cho Git/Linux, có manifest riêng |
| T1 Facts-only | DONE cho adapter; PARTIAL policy | Đủ 40 orders/180 logs/75 revisions; chặn duplicate/orphan, bỏ legacy decision/PII; `data/ord-migration-report.json`. Hub role và nghĩa SLA vẫn chưa được BA xác nhận |
| T2 Rule safety | DONE cho các lỗi P0 đã chọn | Future/conflict/unknown không ON_TRACK, terminal/current state ưu tiên, ETA muộn dedup, raw distance. Pure evaluator không đưa tọa độ qua tracer; audit tool chỉ nhận summary |
| T3 Helpful routing | PARTIAL | Web goal/schema + code renderer, phủ định/mục tiêu xung đột có validator, provider fallback hiển thị; chưa chứng minh đầy đủ hiểu tiếng Việt trên challenge độc lập |
| Draft gate | DONE cho local demo | SQLite atomic unique theo actor/order/version/action; server scope, revalidation version, TTL 15 phút, xác nhận, receipt thật. Chưa có auth/financial integration production |
| T4 Đối chứng | DONE cho official DEMO | CMP-01 đủ B0/B1/B2 + B0 correction riêng; action agreement, không chấm đủ rubric. B2 là agent official hiện có, chưa là ablation web ORD adaptive |
| T5 Official Gemini | PARTIAL | run-3 chạy 24/24, 0 technical errors, 9 calls, 2176+9 tokens; pass còn trống, review packet/phiếu/checker đã chuẩn bị |
| T6/T7 | NOT_RUN | Challenge/held-out do BA/DS duyệt, stability 3 repeats, strict/adaptive, token optimization và Gemini cost 50 sessions chưa có bằng chứng |
| T8 Web QA | DONE cho các thao tác đã thử | Build/lint, desktop 1440×1000/mobile 390×844, Gemini semantic live, rule-only status, negated cancel, pending receipt; 0 console errors quan sát |
| CI | PREPARED | `.github/workflows/quality.yml` chạy offline, không dùng API key; đã chạy các lệnh tương đương local, chưa chạy GitHub Actions |

Bộ test v2 thay kỳ vọng snapshot/format cũ theo contract an toàn mới; 13 ca reference vẫn giữ trong `spec/RULE_ENGINE_SPEC.md` và `docs/specs/RULE_ENGINE_SPEC.md`, source test cũ ở baseline Git. Không dùng test v2 để tuyên bố OQ đã được BA duyệt. Không đổi ngưỡng tiền/metric official; không mở thực thi hủy, pickup hay refund.

Lệnh đã thực hiện: `python run.py check`; `python -m unittest discover -s tests -q`; `npm --prefix frontend run lint`; `npm run build:frontend`; `python -m eval.supplemental.run_comparison --variants B0 B1 B2`; hai lần kiểm B0 sau sửa tổng quát; `python run.py eval`; `python scripts/verify_frozen.py`; `python eval/review/compare_reviews.py` (exit 2 đúng vì phiếu trống). Kết quả chi tiết và run IDs ở `benchmark.md`.

B0 sau sửa cũng đạt 24/24 action agreement: chưa có bằng chứng B2 thắng B0 về chất lượng. B1 có lỗi kết nối và proposal sai được giữ nguyên. Không đổi output/expected để làm đẹp tỷ lệ. Hệ thống đã cải tiến local, chưa phải production-ready, chưa hoàn tất mọi ticket trong các SPEC và không có bảo đảm Top 1.
