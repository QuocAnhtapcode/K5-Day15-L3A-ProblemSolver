# Hai lượt benchmark Gemini · 28/11/2026

**Nhánh:** `feature/test-benchmark-trace-rule-engine`, đã fast-forward merge `main` từ `45a2c82` lên `5df19e2`. Các thay đổi runner và artifact mới là thay đổi local trên nhánh này.

Theo yêu cầu, chỉ chạy **một lượt DEMO official và một lượt web ORD**, cùng `gemini-3.5-flash-lite`. Không chạy Qwen, B0/B1/B2 supplemental, simulation, challenge hoặc lượt tối ưu nào trong đợt này. Không đổi prompt, logic chatbot, fixture, expected hoặc chuẩn chấm.

## Kết quả

| Bộ | Run ID | Kết quả | Model calls | Token vào / ra | Lỗi kỹ thuật |
|---|---|---|---:|---:|---:|
| Official DEMO 24 câu | `run-4@20261128-091715` | Chạy đủ 24/24; **chưa chấm pass** | 9 | 2.176 / 9 | 0 |
| Web ORD 28 kịch bản | `ord-20261128T091926+0700` | **28/28 qua assertions**, 46 yêu cầu API | 8 | 1.881 / 72 | 0 |

Tổng hai lượt có 17 model calls, 4.057 input + 81 output tokens, lấy từ usage thật. Các ca không cần model vẫn dùng rules; không ép gọi AI để tăng số lần gọi.

Official chưa có tỷ lệ pass: [metric spec](metric_spec.yaml) quy định `grader: nguoi`; cả 24 ô `pass`/`ghi_chu` của run-4 để trống cho chấm theo ba metric đã khóa. Việc chạy không lỗi hoặc khớp action không thay thế bước này. Không tự điền điểm hoặc giả hai người chấm độc lập.

ORD dùng assertions đã có của 28 kịch bản. Nhóm ngữ nghĩa có gọi model đạt **8/8**; các nhóm còn lại đều qua. O19 lần này chọn `UNCLEAR`, hỏi lại khi người mua vừa muốn hủy vừa muốn giao lại; không tự tạo nháp. Đây là kết quả quan sát của một lượt Gemini, chưa phải bằng chứng validator đã được sửa hoặc mọi lần lặp đều đúng.

## Artifact

- Official: [CSV run-4](run-4.csv), [trace](../traces/run-4.jsonl), [manifest](run-4-manifest.json).
- ORD: [results](ord/runs/ord-20261128T091926+0700/results.json), [trace](ord/runs/ord-20261128T091926+0700/trace.jsonl), [manifest](ord/runs/ord-20261128T091926+0700/manifest.json), [snapshot đúng bộ đề đã nạp](ord/runs/ord-20261128T091926+0700/cases.snapshot.json).
- Qwen ORD lịch sử: [results 27/28](ord/runs/ord-20261128T084719+0700/results.json), không chạy lại hoặc đổi nhãn trong đợt này. Hash đề của lượt Qwen cũ chưa khớp đề hiện có, nên chưa công bố đây là so sánh paired được tái lập đầy đủ.

Đã đối chiếu token/calls giữa trace và output; đủ 24 official finals và 46 ORD finals. Provider/model thực tế trong cả hai lượt là Gemini. Toàn bộ 72 file framework/dataset/artifact cũ đã chụp checksum trước chạy giữ nguyên byte. Thay đổi tài liệu local có trước merge được giữ nguyên.

## Runner ORD đã được chỉnh gì?

- Bỏ việc ép `MODEL_PROVIDER=ollama`; đọc `.env` qua adapter hiện có, cho phép CLI chỉ định rõ provider/model. Không fallback provider.
- Lưu snapshot bộ đề trước chạy, source/prompt/dataset hashes và thông tin provider/model không chứa key. Có hash raw và canonical LF để đối chiếu Windows/Linux.
- Giữ cách chấm và assertions; chỉ bổ sung exit code 1 khi có ca fail sau khi đã lưu kết quả. Lượt ORD này trả exit code 0.

Code ứng dụng ngoài runner không đổi trong đợt chạy này. Hai bộ có đồng hồ/fixture riêng giữ nguyên theo thiết kế, không đổi DEMO thành ORD.

## Lệnh đã chạy

Với `MODEL_PROVIDER=gemini`, `MODEL_NAME=gemini-3.5-flash-lite`, `GEMINI_FREE_TIER_ONLY=true`; key lấy từ `.env` local bị ignore:

```powershell
python run.py eval
python -X utf8 -m eval.ord.run_eval --provider gemini --model gemini-3.5-flash-lite
```

Official dùng SQLite nháp mới riêng lượt; ORD dùng SQLite tạm và phiên mới theo kịch bản. Mỗi lệnh chỉ chạy một lần; không dùng `--try`, không retry toàn bộ suite khi có kết quả. Adapter có pacing 12 giây, timeout 30 giây, max output 256 và Gemini thinking `MINIMAL`; latency có thể gồm chờ pacing, không dùng làm SLO production.

Model đang dùng có Free Tier; không bật billing hoặc chuyển model trả phí. Chưa xác minh billing tier từ key, chưa đo tổng chi phí máy/người duyệt, held-out hoặc stability. Các phần đó không được tính hoàn thành từ kết quả trên.
