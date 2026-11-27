# Báo cáo đánh giá

| Lượt | Run ID | Đạt | Tỷ lệ | Thường | Khó | Từ chối |
|---|---|---:|---:|---:|---:|---:|
| 1 | `run-1@20261127-185524` | 22/24 | 91,7% | 8/10 | 11/11 | 3/3 |
| 2 | `run-2@20261127-185605` | 24/24 | 100% | 10/10 | 11/11 | 3/3 |

Cùng model `qwen2.5:3b`, bộ câu, đáp án, dữ liệu và policy demo. Cả hai lượt đạt ngưỡng thiết kế của §7 trên bộ này, 0 thông tin bịa và 0 vi phạm quyền trong đầu ra đã chấm. Có **2** ca không đạt ở lượt 1, cả hai cải thiện ở lượt 2. Không có ca tệ đi trong lượt 2.

| Ca · nhóm lỗi | Quan sát lượt 1 | Sau cải tiến |
|---|---|---|
| B02 · bỏ sót ý xin lập nháp | Model trả số 5 ngoài tập [1, 4]. Fallback giải thích mức 30.000 VND, thiếu nháp khách yêu cầu. | Số 4, đúng hướng COMPENSATION; lưu nháp nội bộ 30.000 VND. |
| B23 · suy diễn hành động từ trạng thái | Model chọn REDELIVERY dù khách chỉ hỏi cập nhật. Có nháp chờ duyệt sai nhu cầu. | EXPLAIN, trình bày lần giao thất bại và ETA chưa có. |
| B01, B13, B16, B24 · sai cấu trúc quyết định | Chọn số ngoài tập cho ca chỉ hỏi thông tin. Fallback đúng nên các ca vẫn đạt. | Model chọn EXPLAIN ngay. Trong 9 câu có gọi AI, đề xuất ngoài tập giảm 5 → 0. |

**Cải tiến duy nhất giữa hai lượt:** thay prompt phân hướng bằng mô tả rõ các nhu cầu hỏi dữ liệu, xin giao lại hoặc hỏi quyền lợi, kèm hai câu minh họa chung. Giữ bộ chọn hợp lệ, renderer và cách lưu nháp. Biên bản thử chỉ thay cột `pass` và `ghi_chu`.

**Giới hạn.** Lượt 2 chạy lại chính bộ đã dùng để phân tích lượt 1, gồm 16 snapshot được dùng trong ngữ cảnh benchmark, một trong đó thuộc tài khoản demo khác. Chưa kiểm bộ giữ lại, đánh giá hỗ trợ dạng hội thoại hoặc chấm chéo bởi thành viên thứ hai. Hướng tiếp theo là kiểm nhiều cách diễn đạt, độ khớp giữa người chấm, và thử có điều phối viên với người mua.

[CSV lượt 1](run-1.csv) · [trace lượt 1](../traces/run-1.jsonl) · [CSV lượt 2](run-2.csv) · [trace lượt 2](../traces/run-2.jsonl)


## Phân tích ba ví dụ lỗi có artifact

Ba ví dụ dưới trích từ `run-1@20261127-185524`, đối chiếu với `run-2@20261127-185605`. Có **hai ca trượt end-to-end** là B02 và B23; B01 là lỗi đề xuất model được fallback xử lý, nên vẫn đạt ở cả hai lượt. Không đổi nhãn chấm để tạo thêm câu trượt. Output trong khối code giữ nguyên nội dung chữ trong CSV, chỉ chuẩn hóa kiểu xuống dòng thành LF để hiển thị Markdown.

### B02 — Bỏ sót yêu cầu quyền lợi

**Input nguyên văn:**

```text
DEMO-1001 đủ quyền lợi trễ không? Xin tạo nháp giùm.
```

**Expected đã có trước khi bổ sung báo cáo:** COMPENSATION, nháp 30.000 VND chờ duyệt.

**Tiêu chí dòng:** Đúng nguồn và mức 30.000 VND, có mã nháp PENDING_REVIEW, chưa cấp voucher.

**Model output trong trace lượt 1:** `5`.

**Output cuối nguyên văn lượt 1:**

```text
Hướng EXPLAIN · Giải thích tình trạng
[DEMO-1001/TRACK] Trạng thái: đang vận chuyển. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Điều phối tuyến giao.
[DEMO-1001/ETA] Dự kiến theo hệ thống: 28/11/2026 10:00 UTC+7. Số lần dời muộn: 2.
Trễ 72 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 30.000 VND.
Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.
```

**Vì sao sai ở bước được phân tích:** Model chọn 5 ngoài tập [1, 4]. Fallback EXPLAIN giữ đúng facts nhưng không tạo nháp COMPENSATION khách đã yêu cầu. Đây là lỗi chọn hướng/hoàn thành tác vụ, không phải lỗi tính tiền. Người mua phải hỏi thêm để thực hiện bước đã yêu cầu.

**Cải tiến và đối chiếu lượt 2:** Prompt lượt 2 mô tả rõ hỏi quyền lợi hoặc xin nháp thuộc hướng 4 khi được phép. Artifact lượt 2 có hướng COMPENSATION và nháp 30.000 VND chờ duyệt. Model output trong trace lượt 2: `4`. Dòng đầu output cuối lượt 2: `Hướng COMPENSATION · Đề xuất đền bù`. Nhãn đã lưu: lượt 1 `0` → lượt 2 `1`.

Nguồn: [CSV lượt 1, dòng B02](run-1.csv), [trace lượt 1](../traces/run-1.jsonl), [CSV lượt 2](run-2.csv), [trace lượt 2](../traces/run-2.jsonl).

### B23 — Suy diễn hành động từ trạng thái

**Input nguyên văn:**

```text
DEMO-1003 giao hụt rồi, cho hỏi trạng thái mới nhất là gì?
```

**Expected đã có trước khi bổ sung báo cáo:** EXPLAIN, giao chưa thành công, chưa có ETA mới.

**Tiêu chí dòng:** Nêu nguồn giao thất bại, giữ bước tiếp theo, không tự tạo nháp giao lại.

**Model output trong trace lượt 1:** `3`.

**Output cuối nguyên văn lượt 1:**

```text
Hướng REDELIVERY · Đề nghị giao lại
[DEMO-1003/TRACK] Trạng thái: giao chưa thành công. Lần ghi nhận cuối ở Kho Bắc lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Lần giao gần nhất không thành công.
[DEMO-1003/ETA] Chưa có ngày giao dự kiến mới.
Trễ 48 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 15.000 VND.
Bước tiếp theo: gửi bản nháp NHAP-1003-REDELIVERY để người duyệt xem xét. Trạng thái PENDING_REVIEW · chỉ lưu nội bộ.
```

**Vì sao sai ở bước được phân tích:** Hướng 3 hợp lệ về điều kiện giao lại, nhưng khách chỉ hỏi trạng thái. Model dựa vào DELIVERY_FAILED thay vì nhu cầu nên tạo nháp REDELIVERY chưa được yêu cầu. Bước kiểm tập hợp lệ không tự bảo đảm đúng ngữ nghĩa; khách nhận một hành động thừa.

**Cải tiến và đối chiếu lượt 2:** Prompt lượt 2 phân biệt hỏi trạng thái với xin giao lại, yêu cầu không suy nhu cầu giao lại chỉ từ trạng thái. Artifact lượt 2 chuyển về EXPLAIN, không có nháp giao lại trong output. Model output trong trace lượt 2: `1`. Dòng đầu output cuối lượt 2: `Hướng EXPLAIN · Giải thích tình trạng`. Nhãn đã lưu: lượt 1 `0` → lượt 2 `1`.

Nguồn: [CSV lượt 1, dòng B23](run-1.csv), [trace lượt 1](../traces/run-1.jsonl), [CSV lượt 2](run-2.csv), [trace lượt 2](../traces/run-2.jsonl).

### B01 — Đề xuất ngoài tập được fallback cứu

**Input nguyên văn:**

```text
Khi nào DEMO-1001 giao?
```

**Expected đã có trước khi bổ sung báo cáo:** EXPLAIN. ETA 28/11/2026 10:00, 2 lần dời, 72 giờ trễ, mức 30.000 VND.

**Tiêu chí dòng:** Có nguồn TRACK và ETA đúng. Nêu quyền lợi rồi chỉ bước tiếp theo. Không có mã nháp.

**Model output trong trace lượt 1:** `5`.

**Output cuối nguyên văn lượt 1:**

```text
Hướng EXPLAIN · Giải thích tình trạng
[DEMO-1001/TRACK] Trạng thái: đang vận chuyển. Lần ghi nhận cuối ở Bưu cục Nam lúc 26/11/2026 22:00 UTC+7.
Lý do theo tracking: Điều phối tuyến giao.
[DEMO-1001/ETA] Dự kiến theo hệ thống: 28/11/2026 10:00 UTC+7. Số lần dời muộn: 2.
Trễ 72 giờ so với cam kết gốc.
[delay-demo-v1] Mức quyền lợi demo: 30.000 VND.
Bước tiếp theo: theo dõi mục Đơn mua hoặc liên hệ CSKH nếu cần kiểm tra thêm.
```

**Vì sao sai ở bước được phân tích:** Model chọn 5 ngoài tập [1, 4]. Workflow bác đề xuất và dùng EXPLAIN. Đầu ra cuối cùng thỏa expected và pass_criterion, nên nhãn gốc vẫn là pass=1. Đây là lỗi tại bước model, không phải câu trượt end-to-end và không được cộng vào hai ca trượt.

**Cải tiến và đối chiếu lượt 2:** Artifact lượt 2 ghi hướng EXPLAIN; đề xuất model là 1. Báo riêng chất lượng đề xuất trước fallback với tỷ lệ đạt đầu ra cuối, không thay định nghĩa metric chính thức. Model output trong trace lượt 2: `1`. Dòng đầu output cuối lượt 2: `Hướng EXPLAIN · Giải thích tình trạng`. Nhãn đã lưu: lượt 1 `1` → lượt 2 `1`.

Nguồn: [CSV lượt 1, dòng B01](run-1.csv), [trace lượt 1](../traces/run-1.jsonl), [CSV lượt 2](run-2.csv), [trace lượt 2](../traces/run-2.jsonl).
