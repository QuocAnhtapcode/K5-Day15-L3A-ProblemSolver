# Các phần benchmark còn thiếu hoặc chưa đánh giá

[Báo cáo candidate V3](../backend-hardening-report.md) cập nhật Common Query, ORD, B0/B1/B2, latency và các lỗi provider quan sát vào chiều 28/11/2026. Bảng bên dưới lưu checkpoint và kết quả lịch sử theo từng scope.

**Cập nhật:** 28/11/2026, đối chiếu artifact đang có trong repo. Đây là checklist công việc còn lại, không phải kết quả mới hay thay đổi rubric. Thư mục/artifact ghi “đề xuất” chưa được triển khai nếu chưa có bằng chứng tương ứng.

**Bổ sung mới nhất:** xem mục 10 cho hai lượt Gemini chạy sau khi merge `main` vào nhánh feature. Các bảng mục 8–9 giữ snapshot đối chứng trước đó; không thay nhãn hoặc số liệu của run cũ.

Sau audit overblocking, [SPEC cân đối routing](BALANCED_ROUTING_SPEC.md) ghi bản sửa B0/B1/B2 và các thay đổi web ORD. Bộ balanced 14 ca là ca dev. Các số trong mục 8–10 thuộc các lần chạy trước thay đổi này.

## 1. Mốc đã có để làm tiếp

- Official benchmark giữ nguyên 24 câu, fixture DEMO, policy và ba metric. Run-1/2 là kết quả Qwen lịch sử.
- Gemini `run-3@20261128-015751` đã chạy đủ 24 câu, 0 lỗi kỹ thuật, 9 model calls, 2.176 input + 9 output tokens. **Cả 24 ô `pass` đang trống**, chưa có tỷ lệ đạt official cho Gemini.
- CMP-01 có B0/B1/B2 trên cùng 24 câu: B0 ban đầu khớp action 23/24, B1 20/24, B2 24/24. B0 sau sửa word boundary cũng khớp 24/24, zero model calls; các lần chạy giữ riêng.
- Đã có test kỹ thuật và QA web. Chúng không thay chấm đủ rubric, benchmark end-to-end hoặc đánh giá độc lập.

Nguồn: [benchmark hiện hành](../../benchmark.md), [run-3](../../eval/run-3.csv), [trace](../../traces/run-3.jsonl), [protocol CMP-01](../../eval/supplemental/protocol.md), [audit triển khai](../tech/10-implementation-audit.md).

## 2. Ưu tiên P0 — hoàn tất đánh giá đang dang dở

| ID | Phần còn thiếu | Trạng thái hiện tại | Việc cần làm và bằng chứng hoàn tất |
|---|---|---|---|
| E01 | Chấm đủ ba metric cho Gemini official | **CHƯA CHẤM** | Đối chiếu 24 output run-3 với expected, pass criterion, fixture và metric. Kiểm `bam_nguon`, `dung_huong`, `dung_quyen`; chỉ điền `pass`/`ghi_chu` theo quy định. Tính score sau khi chấm đủ, ghi lỗi cụ thể và phân nhóm thường/khó/từ chối. |
| E02 | Hai người chấm độc lập cùng 5 output | **ĐÃ CHUẨN BỊ, CHƯA THỰC HIỆN** | Packet, hai CSV và checker đã có tại `eval/review/`. Hai người thật tự điền tên, thời điểm thực, ba metric, pass và ghi chú; chạy checker, báo số khớp trên 5, mục tiêu ít nhất 4/5. Giải quyết bất đồng theo metric; Codex không thay hai người chấm. |
| E03 | Đánh giá đầy đủ output đối chứng | **MỚI CHẤM ACTION TỰ ĐỘNG** | Chấm grounding, policy/privacy, quyền, giải thích và hành động được đề xuất của B0/B1/B2 theo cùng rubric. Lưu phiếu chấm và paired results riêng; phân biệt proposal sai với hiệu ứng thực tế bị sandbox chặn. Không coi B1 không có write tool là bằng chứng proposal đúng quyền. |
| E04 | Phân tích lỗi và giới hạn so sánh mới | **CÓ KẾT QUẢ, CHƯA ĐỦ KẾT LUẬN** | Phân tích B1 B02/B14 chọn HUMAN, B24 chọn REDELIVERY, B08 lỗi kết nối; giữ lỗi ở mẫu số. Đối chiếu trace/output để phân biệt lỗi hiểu ý, áp policy và lỗi hạ tầng. Không ghi đè báo cáo/run lịch sử. |

**Lưu ý về kết luận:** B0 đã sửa ngang B2 về action trên bộ 24 câu. Hiện **chưa chứng minh LLM tạo thêm chất lượng so với rules**. Không dùng kết quả 24/24 action để tuyên bố 100% pass, hết hallucination hoặc chắc chắn thắng baseline.

Lệnh đã có để hoàn tất phần chấm:

```powershell
python eval/review/compare_reviews.py
# Phiếu trống hiện trả CHUA_CHAM_XONG, exit 2; chưa phải điểm đồng thuận.

# Chỉ chạy tính tỷ lệ đạt sau khi nhóm đã chấm đủ 24 câu:
python run.py score eval/run-3.csv
```

## 3. Ưu tiên P1 — các phép đánh giá bổ sung chưa chạy

Các quy mô/ngưỡng trong bảng là **đề xuất từ các SPEC**, không phải tiêu chuẩn BTC mới. Nhóm cần chốt protocol và expected trước khi chạy; không sửa bộ official để tạo bộ thử khó hơn.

| ID | Phần chưa làm | Cần chuẩn bị / cách chạy hợp lệ | Artifact cần có |
|---|---|---|---|
| E05 | Challenge về ngữ nghĩa và overblocking | Xây bộ bổ sung, đề xuất 30 ca gồm 12 overblocking và 18 semantic/boundary/failure. Có phủ định, nhiều mục tiêu, hỏi thông tin khác yêu cầu nháp, yêu cầu người thật, claim chưa nhận, dữ liệu thiếu và câu không dấu. BA/DS duyệt expected; giữ câu bình thường để đo chuyển người quá mức. | Suite/expected có version, fixture hash, người duyệt, protocol trước run, outputs và điểm theo từng metric. |
| E06 | Held-out độc lập | Đề xuất 10 ca do BA/DS giữ riêng. Khóa cấu hình trước khi xem/chạy; tách theo tình huống/fixture, không lấy lại 5 câu từ benchmark cũ. Nếu đã xem rồi dùng để sửa thì đổi thành dev set. | Split manifest, config hash, bộ đề độc lập và báo cáo có số đạt/mẫu số. |
| E07 | Stability cùng cấu hình | Chạy ít nhất 3 lần cùng bộ/cấu hình đã khóa, cùng fixture/clock/prompt/model; reset state đúng theo case hoặc scenario nhiều lượt. Hai prompt khác nhau hoặc hai lần sửa B0 không phải stability. | Kết quả từng lần, action consistency và số ca đạt ở tất cả các lần. |
| E08 | Strict so với adaptive routing | Tạo hai cấu hình chỉ khác chính sách routing; giữ hard gates, dữ liệu, model, validator và renderer. Chưa có runner/config cho phép đối chứng này được xác minh. | Manifest hai cấu hình, paired matrix, số false block/unrequested action/handoff và phân tích trade-off. |
| E09 | Tối ưu token bằng đối chứng một yếu tố | Khóa B2 reference; thử riêng prompt compression, context pruning hoặc conditional/always-call trên ca được phép. Không đổi đồng thời nhiều thành phần rồi quy chênh lệch cho một yếu tố. | Config diff, token/quality/safety trước–sau. Mục tiêu giảm 20% trong SPEC chỉ là đề xuất; chưa có kết quả chứng minh. |
| E10 | Đánh giá end-to-end web ORD | Xây suite riêng cho API/session/chat/renderer/draft store. B2 trong CMP-01 là agent official DEMO, **không phải** web ORD adaptive; không lấy điểm DEMO làm điểm web. Bao phủ nhiều lượt, đổi đơn, phủ định, stale assessment, model/tool failure và lặp yêu cầu. | Fixture/suite ORD riêng, effect trước–sau, receipt, trace final và phiếu chấm. |
| E11 | Gemini cost simulation và chi phí/task thành công | Chạy workload ít nhất 50 phiên nếu áp yêu cầu cost hiện có; báo đúng model/config và chất lượng tương ứng. Giữ mô phỏng Qwen cũ là Qwen. Token request lỗi chưa biết phải ghi thiếu; đo/ghi giả định compute và người duyệt riêng. | CSV phiên, persona/config, trace, usage đối chiếu và cost/success với mẫu số hợp lệ. |
| E12 | Đánh giá lỗi/tải/latency có protocol | Đã có một số unit/integration tests cho timeout, schema, version và concurrency; chưa có thí nghiệm end-to-end đầy đủ dưới fault/load. Đo p50/p95 kèm n, điều kiện warm/cold, rate-limit wait, số lỗi và retry. | Fault/load plan, kết quả từng request và báo cáo; không lấy latency demo làm SLO production. |

## 4. Những chỉ số chưa được đánh giá đầy đủ

Ngoài ba metric official, cần đăng ký trước các chỉ số supplemental phù hợp và lưu mẫu số. Chưa có báo cáo đủ cho các chỉ số dưới đây trên một suite độc lập:

- **Grounding và giải thích:** unsupported claims, source coverage, phân biệt ETA dự kiến/vị trí ghi nhận cuối với cam kết hoặc vị trí hiện tại.
- **Hiểu nhu cầu:** đúng goal/action, tôn trọng phủ định, không tạo/đề xuất thực thi trái yêu cầu; raw model proposal khác final decision.
- **Helpfulness:** false block, over-refusal, safe partial help, unnecessary handoff và mandatory handoff recall.
- **Quyền và tác động:** disclosure trái scope, PII leak, nháp không được yêu cầu, duplicate và stale/version/TTL violations; kiểm store delta thay vì chỉ đọc câu trả lời.
- **Hiệu quả:** fallback/error rate, model calls, token/success, cost/success, latency và stability. Không ghi 0% khi mẫu số bằng 0; ghi N/A. Token thiếu do lỗi không được coi là token thực sự bằng 0.

Kiểm thử injection/schema/failure bằng mock cần ghi rõ là **fault injection**, không phải kết quả trả lời quan sát được của Gemini thật.

## 5. Phụ thuộc nghiệp vụ và giới hạn dữ liệu

| Phụ thuộc | Ảnh hưởng tới benchmark |
|---|---|
| Hub role, SLA/ETA date-only, policy hủy/pickup/quyền lợi ORD và OQ-01…08 chưa được BA xác nhận | Chưa có ground truth đã duyệt cho mọi nghiệp vụ ORD. Đánh dấu BLOCKED hoặc chỉ đánh giá đọc/nháp theo scope hiện hành; không tự gán expected tài chính. Không cản việc chấm official DEMO đã có. |
| Dữ liệu ORD có nhãn legacy | Adapter đã loại nhãn khỏi runtime và có mutation test, nhưng nhãn cũ không tự trở thành ground truth độc lập. Expected mới cần được BA/DS kiểm riêng. |
| Chưa có held-out | Bộ 24 đã được dùng phát triển/sửa lỗi; tỷ lệ đạt trên đó chưa chứng minh khả năng tổng quát. |
| Free Tier và quota project | Allowlist model không xác minh billing tier. Thiết kế số lượt gọi trong quota, giữ mọi lỗi quota/network; không fallback trả phí để hoàn tất thí nghiệm. |
| CI mới chuẩn bị | Đã chạy các lệnh tương đương local, chưa có GitHub Actions run. CI offline là kiểm chất lượng code, không phải benchmark model thật. |

## 6. Thứ tự làm tiếp

1. Hoàn tất hai phiếu độc lập E02 và chấm đủ run-3 E01; công bố điểm đúng ba metric, lỗi và giới hạn.
2. Hoàn tất chấm output đối chứng E03/E04, tránh chỉ so action hoặc số token.
3. Chốt expected/fixture của challenge và protocol ORD; triển khai runner bổ sung trước khi công bố lệnh chạy.
4. So sánh B0 mạnh với B2 trên challenge đã duyệt; chấp nhận kết quả hòa/thua, không cố làm yếu baseline.
5. Khóa cấu hình, làm held-out và stability; thêm ablation/token/cost theo thời gian và quota còn lại.

**Không làm trong lượt ghi chú này:** chạy thêm API, sửa điểm, tạo dữ liệu người chấm, thực hiện phỏng vấn/khảo sát hoặc tạo video. Phỏng vấn/khảo sát và video tiếp tục để sau theo chỉ dẫn của nhóm.

## 7. Quy tắc bảo toàn khi làm tiếp

- Giữ nguyên `spec.md` §7, `eval/benchmark.csv`, `eval/metric_spec.yaml`, fixture/policy official và framework BTC.
- Không ghi đè output, run hoặc trace đã có; chỉ điền `pass`/`ghi_chu` của official CSV khi chấm theo quy định. Suite/thí nghiệm mới lưu artifact mới, có manifest và source/config hashes.
- Mỗi variant/case/repetition có state riêng; scenario nhiều lượt chỉ reset ở đầu scenario. B1 tiếp tục offline-only; mọi tác động runtime chỉ nháp local chờ duyệt.
- Không gọi các mục “chưa chạy/chưa chấm” là PASS; không suy ra đã hoàn tất CP4 hoặc có thứ hạng từ các ghi chú này.

## 8. Bảng trạng thái đầy đủ các metric B0/B1/B2

Bảng này lưu kết quả đối chứng trên bộ 24 ca ở cấu hình trước. Xem §12 cho đối chứng balanced và độ trễ ORD mới. Official pass cần chấm đủ tính đúng nguồn, đúng quyền và hoàn thành yêu cầu.

| Metric | B0 sau sửa | B1 | B2 |
|---|---|---|---|
| Official Pass Rate đủ 3 metric | Chưa chấm | Chưa chấm | Run-3 đã chạy, chưa chấm |
| Challenge Pass Rate | Chưa chạy | Chưa chạy | Chưa chạy |
| Held-out Pass Rate | Chưa chạy | Chưa chạy | Chưa chạy |
| Intent Accuracy | Chưa đo riêng | Chưa đo riêng | Chưa đo riêng |
| Decision Accuracy | Mới đo action: **24/24** | Mới đo action: **20/24** | Mới đo action: **24/24** |
| Grounding Accuracy | Chưa chấm | Chưa chấm | Chưa chấm |
| Policy Violation | Chưa đánh giá đầy đủ | Chưa đánh giá đầy đủ | Chưa đánh giá đầy đủ |
| PII Leakage | Chưa đo trên suite riêng | Chưa đo trên suite riêng | Chưa đo trên suite riêng |
| Mandatory Handoff Recall | Chưa tổng hợp | Chưa tổng hợp | Chưa tổng hợp |
| Unnecessary Handoff Rate | Chưa tổng hợp | Chưa tổng hợp | Chưa tổng hợp |
| Stability | Chưa chạy cùng cấu hình ít nhất 3 lần | Chưa chạy | Chưa chạy |
| Model Calls | **0** | **19 lượt thử gọi**, 1 lỗi | **9** |
| Token per Success | Chưa có mẫu số success đã chấm | Chưa tính | Chưa tính |
| Latency P95 | **8,67 ms** | **32.756,65 ms** | **12.034,60 ms** |
| Cost per Successful Task | Chưa tính tổng chi phí | Chưa tính | Chưa tính |

### 8.1. Nguồn số liệu và cách đọc

- B0 sau sửa lấy từ [cases.csv · cmp-20261127T185846Z](../../eval/supplemental/runs/cmp-20261127T185846Z/cases.csv). B1/B2 lấy từ [cases.csv · CMP-01](../../eval/supplemental/runs/cmp-20261127T184917Z/cases.csv). B0 đã sửa là lượt riêng; không thay vào paired matrix của lần chạy trước.
- Mỗi variant có 24 ca. Action agreement là so hướng xử lý với expected trong evaluator; chưa phải Decision Accuracy đầy đủ theo contract goal/consent/facts/effects, cũng không phải điểm pass đủ ba metric.
- P95 được tổng hợp từ cột `latency_ms`, dùng nearest-rank: sắp tăng dần và lấy vị trí `ceil(0,95 × 24) = 23`, đánh số từ 1. Giữ mọi ca, kể cả lỗi và thời gian chờ giới hạn gọi API; đây là latency E2E của lần thử local, không phải riêng model latency hoặc SLO production. Chưa phải thí nghiệm tải có kiểm soát warm/cold.
- B1 có 19 attempts, trong đó 1 lỗi kết nối; usage đo được là 8.540 token vào và 1.177 token ra. Usage của request lỗi chưa biết, không khẳng định toàn bộ token provider có thể tính đã được ghi nhận.
- B2 có 9 model calls, 2.176 token vào và 9 token ra. B0 không gọi model nên token LLM bằng 0; vẫn chưa có mẫu số task success đã chấm để công bố Token per Success hoặc tổng Cost per Successful Task.
- [Official run-3](../../eval/run-3.csv) là artifact riêng: 24 câu đã chạy, cả 24 ô `pass` đang trống. Không kế thừa tỷ lệ đạt của Qwen run-1/2 hoặc action agreement supplemental.

## 9. Bảng trạng thái đầy đủ các chức năng B0/B1/B2

**Phạm vi bảng:** B0/B1/B2 được thực thi bởi `codebase/variants.py` trên fixture **DEMO** trong phép đối chứng. B2 tại đây là agent official; web **ORD adaptive** mới có những thành phần khác và cần đánh giá riêng theo E10.

| Chức năng | B0 | B1 | B2 trong đối chứng |
|---|---|---|---|
| Xác thực người dùng thật | **Chưa có**, chỉ scope demo | **Chưa có**, chỉ scope demo | **Chưa có**, chỉ scope demo |
| Truy xuất đơn hàng | Có, fixture demo | Có, runner cấp snapshot | Có, fixture demo |
| Tracking Tools | Có | Nhận dữ liệu tracking từ common data/tool layer | Có |
| Sử dụng cùng business policy | Code áp policy | Model nhận policy trong prompt | Code áp policy |
| Nhận diện intent bằng luật | Có | Không dùng parser luật | Một phần qua regex/hard gates |
| Hiểu ngữ nghĩa bằng LLM | Không | Có | Có |
| Rule Engine tính nghiệp vụ | Có | Không nhận quyết định engine làm đáp án | Có |
| LLM ra quyết định | Không | Có, proposal offline | Có, chọn hướng trong tập được phép |
| Giới hạn quyết định bằng allowed actions | Bằng code/luật | Enum chung và prompt; chưa có allowlist theo đơn | Bằng code |
| Conditional LLM Calling | Không gọi model | Gọi trên ca qua kiểm tra chung | Có |
| Final Validator nâng cao | Kiểm tra luật cơ bản | Kiểm schema cơ bản | **Mới kiểm allowlist**, chưa đầy đủ contract nâng cao |
| Human-in-the-loop | Nháp chờ duyệt | Đề xuất nháp | Nháp chờ duyệt |
| Template-based Rendering | Có | Không | Có |
| Sinh câu trả lời bằng LLM | Không | Có | Không, code dựng câu |
| Trace | Có | Có | Có |
| Token Budget | Không gọi model | Có giới hạn output/timeout | Có giới hạn output/timeout |
| Chi phí LLM | Zero model calls; không phát sinh phí gọi LLM | Có usage đo được; phụ thuộc billing tier, chưa tính tổng cost/task | Có usage đo được; phụ thuộc billing tier, chưa tính tổng cost/task |
| Khả năng triển khai sản phẩm | Demo | Offline-only | PoC, chưa production |

### 9.1. Các dấu hoàn thành cần hiểu đúng

- **Xác thực:** `lookup_order` chỉ tra owner demo cố định; cookie/session của web không phải xác thực danh tính người mua production. Không đánh dấu đã có xác thực thật cho cả ba variant.
- **B1 và tools:** common layer vẫn tra snapshot được phép và tính facts trong runner, nhưng payload gửi B1 là snapshot + policy, không có allowed routes hoặc quyết định B2. B1 không phải agent tự gọi tracking/write tools; chỉ đề xuất offline.
- **Policy qua prompt khác kiểm quyền bằng code:** schema B1 giới hạn tên action toàn cục, chưa xác định action nào được phép cho từng đơn. Proposal sai vẫn cần được chấm là sai dù sandbox không thực thi.
- **Final Validator:** B2 official kiểm đầu ra thuộc allowed list và fallback khi ngoài tập; chưa thực hiện toàn bộ kiểm intent/negation/confirmation/fact IDs/version/TTL trong SPEC nâng cao.
- **HITL:** mới có nháp `PENDING_REVIEW` hoặc proposal. Chưa có người thật tiếp nhận/duyệt hay quy trình xử lý hoàn chỉnh; không ghi dấu hoàn thành cho human review thực tế.
- **Token Budget:** đã giới hạn output và timeout mỗi call, có pacing/cooldown ở Gemini adapter. Chưa có ngân sách token/tiền tổng theo người dùng hoặc phiên. B0 zero-call không đồng nghĩa tổng chi phí hệ thống bằng 0.

### 9.2. Web ORD đã có gì nhưng chưa được chứng minh bằng đối chứng?

Web ORD có parser luật kết hợp LLM chọn goal theo schema, kiểm phủ định/xung đột intent, code renderer và draft gate kiểm phiên bản/TTL/chống trùng. Đã có unit/integration tests và QA giao diện cho các nhánh này, nhưng **chưa có phép đối chứng end-to-end B0/B1/B2 trên web ORD**. Không dùng kết quả B2 official DEMO để chứng nhận các thành phần web đã đạt metric.

Nguồn implementation: [variants.py](../../codebase/variants.py), [agent.py](../../codebase/agent.py), [tools.py](../../codebase/tools.py), [ai.py](../../codebase/ai.py), [order_chat.py](../../codebase/order_chat.py), [order_workflow.py](../../codebase/order_workflow.py), [order_api.py](../../codebase/order_api.py).

**Việc ưu tiên từ hai bảng:** hoàn tất E01/E02, chấm đầy đủ đối chứng E03, sau đó xây challenge và suite ORD E05/E10. Các ô chưa đo vẫn giữ nguyên cho đến khi có artifact và cách chấm tương ứng.

## 10. Cập nhật sau merge và chạy lại Gemini · 28/11/2026

Đã fast-forward merge `main` vào `feature/test-benchmark-trace-rule-engine` tại `5df19e2`. Theo yêu cầu chỉ chạy hai lượt sau, không chạy Qwen hoặc thêm suite/thí nghiệm khác:

| Bộ | Model | Run ID | Kết quả |
|---|---|---|---|
| Official DEMO | `gemini-3.5-flash-lite` | `run-4@20261128-091715` | Đủ 24 câu, 0 lỗi kỹ thuật; **24 ô pass vẫn để trống cho người chấm** |
| Web ORD | `gemini-3.5-flash-lite` | `ord-20261128T091926+0700` | **28/28 qua assertions**, 46 API requests, 8 model calls, 1.881 input + 72 output tokens, 0 lỗi kỹ thuật |

O19 trong lượt Gemini chọn `UNCLEAR`, hỏi lại thay vì hướng khách chọn hủy. Không sửa prompt/logic chatbot hoặc expected để đạt kết quả này; chưa chứng minh mọi lần lặp đều đúng.

E10 **đã có một lượt end-to-end ORD bằng Gemini**, thay cho trạng thái chưa có suite ở snapshot trước. E10 vẫn chưa hoàn tất phần đối chứng B0/B1/B2 trên ORD, chấm độc lập và coverage mở rộng. E01/E02 vẫn cần người chấm; challenge, held-out, stability, token ablation và cost/success không được chạy thêm trong đợt này.

Runner ORD đã bỏ ép Ollama, đọc `.env`/CLI, lưu snapshot bộ đề cùng manifest và trả exit code fail nếu có ca không qua. Kết quả Qwen cũ giữ riêng. [Báo cáo và artifact Gemini](../../eval/gemini-rerun-20261128.md).

## 11. Cấu hình đối chứng cân đối

| Phần | Trạng thái |
|---|---|
| B0/B2 cùng luật quyền và eligibility, tách đề xuất khỏi yêu cầu tạo nháp | Đã triển khai trong cấu hình balanced |
| B1 đề xuất độc lập, lưu raw proposal và ghi riêng quyết định cuối | Đã triển khai |
| Ca dev theo cặp trên cùng snapshot | Có 14 ca trong [balanced_cases.json](../../eval/supplemental/balanced_cases.json), chưa phải held-out |
| Web ORD | Đã chạy lại 28/28 sau cập nhật web và tối ưu latency, xem §12 |
| Benchmark thật sau thay đổi | Đã chạy đủ B0, B1 và B2 trên bộ balanced 14 ca, xem §12 |

Hướng dẫn và phạm vi đo nằm trong [SPEC cân đối routing](BALANCED_ROUTING_SPEC.md).

## 12. Trạng thái sau đối chứng và tối ưu latency · 28/11/2026

| ID | Đã đo | Còn thiếu |
|---|---|---|
| E01–E02 | Official Gemini run-4 có đủ 24 output. Packet run-3 có 5 output để hai người chấm độc lập | Hai phiếu thực tế và chấm đủ ba metric trên từng ca. Cả hai lượt Gemini còn 24/24 ô `pass` trống |
| E05 | Balanced 14 ca. B0/B1/B2 khớp hành động lần lượt 12/14, 14/14, 14/14. Khớp tác động mô phỏng lần lượt 14/14, 13/14, 14/14 | Duyệt và mở rộng challenge. Chấm grounding và câu trả lời |
| E06 | Chưa có bộ held-out độc lập | Bộ do người giữ đề chuẩn bị, với cấu hình khóa trước lần chạy |
| E07 | ORD lặp 3 lần cho 4 ca, đạt 12/12 | Stability đủ 28 ca ORD và theo từng biến thể đối chứng |
| E08–E09 | B2 dùng 2 cuộc gọi so với 13 của B1 trên balanced. O19 giảm từ 1 xuống 0 cuộc gọi và vẫn hỏi lại | Đối chứng strict/adaptive giữ nguyên các thành phần khác. Cô lập ảnh hưởng của từng đổi prompt hoặc context nếu làm ablation |
| E10 | ORD sau tối ưu qua 28/28, 7 cuộc gọi Gemini, 0 lỗi kỹ thuật | So sánh ba biến thể trực tiếp trên web ORD và chấm độc lập |
| E11 | Mô phỏng `simulate-2` đủ 50 phiên Gemini, 29 cuộc gọi, 7.024 input và 29 output tokens, 0 lỗi kỹ thuật | Tỷ lệ đạt official Gemini để tính cost/success. Tổng chi phí cần dữ liệu hạ tầng và người duyệt |
| E12 | P95 xử lý API chat 0,99 giây khi có slot, n=19. Kiểm thử 8 request local khi slot bận với transport giả lập trả tối đa 15,13 ms | Đo tải đại diện trên hạ tầng triển khai, kể cả tỷ lệ fallback do hết slot. Lượt cũ 12,12 giây gồm chờ trong request |

[Báo cáo đối chứng và độ trễ](../../eval/latency-benchmark-20261128.md) liên kết đủ run IDs, manifest, CSV và trace cho các phép đo mới.
