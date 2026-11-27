# 06 — Kế hoạch triển khai và chia việc

Đây là danh sách việc đề xuất; chưa giao tên người, chưa thực hiện code hoặc chạy eval. Repo hiện là khung mẫu. Đọc [README kỹ thuật](README.md) trước khi chia việc.

## Thứ tự làm

| Chặng | Việc cụ thể | Đầu ra kiểm được |
|---|---|---|
| 1 — chốt lát cắt | Nhóm duyệt ngưỡng demo, định nghĩa một lượt thành công, 4 hướng và ca bắt buộc chuyển người | Một policy có phiên bản; thống nhất phần thật/giả; chuẩn đạt đúng mốc repo |
| 2 — dữ liệu và hàm thuần | Tạo fixture có nhãn; parse datetime; tính delay/shift; quyền lợi; owner check | Ca DEMO-1001 ra 72 giờ, 2 lần dời, 30k; các biên/thiếu dữ liệu bị xử lý đúng |
| 3 — luồng giả hoàn chỉnh | Thay ví dụ `search_example`; nối tools/policy/render/nháp; model vẫn fake | `python run.py` đi hết luồng, không có dịch vụ ngoài hoặc tuyên bố thực thi thật |
| 4 — AI thật | Nối một provider qua `ai.py`; hai schema JSON; chặn output sai | `eval --try` có tên model/usage thật; model thực sự hiểu/chọn hướng |
| 5 — kiểm thử và cải tiến | Chạy benchmark, chấm theo chuẩn đã chốt, tìm lỗi bằng trace | Run ID, output thật, pass/ghi chú; ca fail giữ lại; không sửa expected để khớp output |
| 6 — chi phí và demo | Mô phỏng bằng persona có nguồn; chuẩn bị 4 đường đi | Chi phí đo thật và demo có nhãn synthetic/chờ duyệt |

Nếu thiếu thời gian, giữ CLI và làm chắc chặng 1–5. Web, thông báo chủ động, nhiều agent, RAG và tích hợp vận chuyển thật chưa cần cho lát cắt này.

## Bản đồ file cần code sau

```text
codebase/
  agent.py       điều phối answer(text); dùng tools và model qua hợp đồng sẵn có
  ai.py          chỉ nơi này gọi provider; giữ @model_call và usage thật
  tools.py       đọc dữ liệu, bọc @tool; hàm ghi chỉ tạo nháp local
  policy.py      mới: thời gian, phân loại, điều kiện, tiền, ưu tiên
  contracts.py   mới: schema enum/field, kiểm đầu ra và dữ liệu nguồn
  drafts.py      mới: SQLite, transaction, chống trùng, version và TTL
  render.py      mới: mẫu câu theo fact và receipt; không chèn text tự do
data/
  delay_orders.json     mới: fixture synthetic có version và now
  delay_policy.json     mới: cấu hình demo có nhãn chưa phải chính sách sàn
  DATA_CARD.md          mô tả nguồn, cách tạo, giới hạn và phần kiểm tay thực tế
tests/                  mới nếu nhóm viết kiểm thử code nghiệp vụ
docs/tech/              bộ tài liệu đang đọc
```

Các file đánh dấu “mới” là kế hoạch, chưa được tạo bởi bộ tài liệu này. File DB/runtime cần nằm ngoài Git; nếu tạo `.runtime/`, thêm đúng thư mục đó vào `.gitignore`, không ghi vào tập fixture nguồn hoặc artifact các lượt đã chạy.

Giữ nguyên `run.py`, `codebase/tracing.py`, `eval/run_eval.py`, `cost/simulate.py` theo `AGENTS.md`. Các module mới tuân theo cách import của `codebase` hiện hữu để `python run.py` vẫn chạy từ gốc repo.

## Hình dạng hàm chính

Pseudocode sau giải thích luồng, chưa phải code có thể chép chạy:

```text
answer(text):
    context = trusted_demo_context()
    safe_text = minimize_pii(text)
    orders = get_orders(context)
    understanding = call_model(SYSTEM_UNDERSTAND, safe_text + safe_order_labels)
    parsed = validate_understanding(understanding)
    if unclear_or_out_of_scope(parsed): return {"output": render_clarification(parsed)}
    order = resolve_and_authorize(context, parsed.candidate_order_id)
    snapshot = read_and_validate_snapshot(context, order)
    assessment = evaluate_policy(snapshot, parsed.customer_signals)
    plan = call_model(SYSTEM_PROPOSE, safe_assessment(assessment))
    checked = validate_plan_or_safe_fallback(plan, assessment)
    receipt = create_or_reuse_local_draft_if_needed(context, checked, assessment)
    return {"output": render_checked_facts_and_receipt(assessment, checked, receipt)}
```

Nhánh bắt buộc chuyển người phải được code giữ dù model chọn hướng khác. Khi thiếu dữ liệu nghiêm trọng, có thể dùng mẫu an toàn và không gọi lần 2. Lỗi model ngoài hợp đồng không bị nuốt; runner ghi lỗi thật. Đổi đơn hoặc policy phải đánh giá lại trước khi ghi nháp.

## Chia việc theo vai

Chưa gán tên vì chưa có thông tin thành viên đã điền. Nhóm có thể ghép vai nếu ít người.

| Vai | Phần phụ trách | Cần thống nhất với ai | Dấu hiệu xong |
|---|---|---|---|
| Nghiệp vụ/sản phẩm | Chốt policy demo, câu chữ, spec §4–§6/§9 | Dữ liệu, code và QA | Giải thích được vì sao từng ca đi ①–④ và phần nào phải duyệt |
| Dữ liệu + policy | Fixture, data card, tính thời gian/tiền, bảng quyết định | Người làm AI | Input thiếu/biên/đổi ETA không làm tính sai quyền lợi |
| Workflow/backend | Agent, tools, snapshot, SQLite nháp, quyền và chống trùng | AI, dữ liệu, QA | Một luồng chạy được; hai lượt trùng chỉ có một nháp |
| AI + nội dung phản hồi | Hai prompt/schema, provider adapter, validation và render | Backend và QA | Token thật, không sinh ngày/tiền tự do, hỏi lại đúng lúc |
| QA + demo/chi phí | Benchmark có nguồn, chấm, báo cáo, persona và demo | Tất cả vai | Kết quả truy lại được bằng run ID; không nhầm nháp với xử lý thật |

Ưu tiên ghép cặp ở hợp đồng 03–04 để AI/backend không làm lệch schema. Người kiểm chuẩn đạt nên khác người viết prompt nếu nhân lực cho phép; ghi đúng ai đã kiểm, không tự điền tên hoặc số lượng kiểm tay.

## Những điều nhóm cần quyết định

| Quyết định | Phương án đang đề xuất | Ảnh hưởng nếu đổi |
|---|---|---|
| Mốc trễ | Cam kết gốc, theo giờ có múi giờ | Fixture, policy, giải thích và các biên kiểm thử |
| Ngưỡng/quyền lợi | Bảng demo ở 02 | Policy version và test; không đổi chuẩn đóng băng |
| Tác động ngoài | Tất cả là nháp chờ duyệt | Nếu tích hợp thật phải có adapter, quyền và xác nhận riêng |
| Danh tính demo | Một buyer cố định từ context | Nếu nhiều buyer phải tách phiên và bảo vệ truy cập |
| Model/provider | Chưa chọn | Giá, latency, SDK và cách lấy usage |
| Dữ liệu người thật | Chưa có trong bộ này | Cần nguồn được phép, giảm PII, kiểm tỷ lệ nguồn thật |
| Người duyệt và kênh chuyển | Chưa gán/chưa tích hợp | UI chỉ được nói trạng thái nháp |

Không đợi tích hợp thật mới làm được demo: policy và fixture synthetic đủ cho luồng mô phỏng, miễn là ghi nhãn đúng và không coi đó là bằng chứng pain hoặc kết quả vận chuyển.

## Kịch bản demo bốn đường đi

| Đường đi | Chuẩn bị | Người xem phải thấy |
|---|---|---|
| Suôn sẻ | Đơn có đủ dữ liệu, đủ quyền lợi trong trần demo | Thông tin đúng nguồn; nháp quyền lợi đúng tiền; chưa cấp thật |
| Không chắc | Tin “hàng đâu” với nhiều đơn | Hỏi chọn đơn trước khi xử lý; không có nháp đoán mò |
| Không có căn cứ | ETA null, tracking cũ hoặc tool timeout | Nói rõ giới hạn; nháp kiểm tra/chuyển người phù hợp |
| Người dùng sửa/ca nhạy cảm | Đổi đơn hoặc báo “đã giao nhưng chưa nhận” | Bỏ assessment cũ, kiểm lại; không phán xử; nháp người kèm tóm tắt |

Để minh họa chống trùng, gửi lại cùng câu hỏi và cho xem mã nháp giữ nguyên. Không bấm hay mô phỏng giao dịch ngoài dưới nhãn “thật”.

## Hoàn tất bản MVP khi

- `answer(text)` vẫn trả chuỗi ở khóa `output`; runner/trace/cost giữ hợp đồng.
- Một lời gọi model thật tối thiểu tham gia quyết định trung tâm của ca bình thường; usage được ghi từ API, không ước lượng.
- Đủ bốn hướng và hỏi lại; số tiền/ngày/mã nháp đều có nguồn từ code/receipt.
- Hành động ra ngoài chỉ có nháp; chủ sở hữu, version, TTL và chống trùng được kiểm.
- Benchmark có nguồn, chuẩn chấm đúng hồ sơ, lỗi kỹ thuật được báo, không có kết quả dựng.
- Phần thật/giả, giới hạn và việc dùng AI được cập nhật theo những gì nhóm thực sự đã làm.
