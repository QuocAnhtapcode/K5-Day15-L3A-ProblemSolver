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
