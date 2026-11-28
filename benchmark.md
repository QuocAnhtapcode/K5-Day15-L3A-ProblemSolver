# Benchmark Parcelly · Gemini

Candidate V3 có benchmark câu hỏi đời thường qua HTTP, gồm bộ dev 50 ca và bộ kiểm tra định tuyến vị trí Shop/bưu tá 10 ca. Lượt thật của bộ vị trí đạt **10/10**, gọi Gemini một lần ở câu nối tiếp về điểm bán. Lượt ORD 28 ca cùng candidate ghi **25/28**, có ba timeout ở nhánh Gemini. Xem giới hạn, per-case và trace trong [báo cáo triển khai V3](docs/backend-hardening-report.md).

[Đối chứng 14 ca sau V3](eval/supplemental/runs/balanced-20261128T065231Z/comparison-report.md) ghi B0 **12/14**, B1 **14/14** và B2 **14/14** khớp hành động. Số lượt gọi lần lượt là 0, 13 và 2.

[Official run-5](eval/run-5.csv) có 24 output, 0 lỗi kỹ thuật, 9 cuộc gọi Gemini và đang chờ người chấm. Cột output khớp cả 24 ca với run-4. [Manifest](eval/run-5-manifest.json) · [Trace](traces/run-5.jsonl).

[Báo cáo đối chứng và độ trễ lúc 10:03 ICT](eval/latency-benchmark-20261128.md) ghi lượt lịch sử bằng **`gemini-3.5-flash-lite`**. ORD đạt **28/28**, P95 xử lý chat **0,99 giây** khi có slot Gemini. Trên 14 ca phát triển của lượt đó, B0 khớp hành động **12/14**, B1 và B2 đều khớp **14/14**. B2 gọi Gemini 2 lượt, B1 gọi 13 lượt.

Bốn ca ORD lặp ba lần đạt **12/12**. [Mô phỏng chi phí Gemini](cost/simulate-2-summary.md) chạy **50 phiên**, 29 cuộc gọi model, 0 lỗi kỹ thuật. Cost/success đang chờ điểm official Gemini.

[Báo cáo lượt Gemini trước](eval/gemini-rerun-20261128.md) ghi hai lượt đầu ngày 28/11/2026.

| Bộ | Run ID | Trạng thái |
|---|---|---|
| Official DEMO 24 câu | `run-4@20261128-091715` | Chạy đủ 24/24, 0 lỗi kỹ thuật; **chưa chấm pass** |
| Web ORD 28 kịch bản | `ord-20261128T091926+0700` | **28/28 qua assertions**, 0 lỗi kỹ thuật, ngữ nghĩa 8/8 |

- Official: [CSV](eval/run-4.csv) · [trace](traces/run-4.jsonl) · [manifest](eval/run-4-manifest.json). Ba metric vẫn yêu cầu người chấm; không coi 0 lỗi là 100% pass.
- ORD: [results](eval/ord/runs/ord-20261128T091926+0700/results.json) · [trace](eval/ord/runs/ord-20261128T091926+0700/trace.jsonl) · [manifest](eval/ord/runs/ord-20261128T091926+0700/manifest.json) · [snapshot bộ đề](eval/ord/runs/ord-20261128T091926+0700/cases.snapshot.json).
- [Seed ORD](spec/database_ps.json) có 40 đơn giả lập, API mở bốn đơn. Tỷ lệ ORD tính trên 28 kịch bản, tách biệt [DEMO đã khóa](eval/benchmark.csv) và [chuẩn CP2](eval/metric_spec.yaml).
- Lượt Qwen ORD cũ vẫn giữ nguyên [báo cáo 27/28](eval/report.md), [results](eval/ord/runs/ord-20261128T084719+0700/results.json) và [trace](eval/ord/runs/ord-20261128T084719+0700/trace.jsonl). Không đổi nhãn kết quả cũ thành Gemini.
- [Những phần còn thiếu](docs/specs/BENCHMARK_PENDING_WORK.md) gồm chấm người, held-out, stability toàn bộ suite, ablation và cost/success.
