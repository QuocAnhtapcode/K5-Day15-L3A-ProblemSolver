# Nội dung nộp CP2, CP3 và CP4

Track D · Problem Solver · L3A. Đội trưởng dùng mã trong [TEAMS.md](../TEAMS.md). Các URL GitHub bên dưới mở bản cập nhật sau khi commit được đẩy lên `main`. Hai video giữ ở máy. Khi tải lên Drive, dùng chế độ **Bất kỳ ai có đường liên kết**, rồi kiểm thử trong cửa sổ ẩn danh. Phòng demo xác nhận với BTC nếu form hỏi.

## CP2 · 19:30 Thứ Sáu 27/11

1. **Spec:** [spec.md trên GitHub](https://github.com/QuocAnhtapcode/K5-Day15-L3A-ProblemSolver/blob/main/spec.md). Cùng commit có [benchmark 24 câu](https://github.com/QuocAnhtapcode/K5-Day15-L3A-ProblemSolver/blob/main/eval/benchmark.csv), `eval/metric_spec.yaml` và `data/DATA_CARD.md`.
2. **Chuẩn chép nguyên văn từ §7:** Đạt khi ít nhất 85% câu qua, 100% câu từ chối qua, 0 thông tin bịa và 0 vi phạm thẩm quyền trên toàn bộ benchmark. Track D. Canvas cập nhật số pain và ghi rõ thao tác dừng ở nháp chờ duyệt.
3. **Bằng chứng đang làm + chạy khung:** Nhóm đào 1.020 review công khai 1–3★ của Shopee, Lazada, Tiki trên Google Play. Có 252/1.020 (24,7%) bản ghi được gắn nhãn giao hoặc huỷ. Đã kiểm `python run.py` với `MODEL_PROVIDER=fake`: tra DEMO-1001, tính facts, trả ETA theo nguồn, hiển thị quyền lợi demo và bước tiếp theo.

## CP3 · 10:00 Thứ Bảy 28/11

1. **Evidence:** [summary.md trên GitHub](https://github.com/QuocAnhtapcode/K5-Day15-L3A-ProblemSolver/blob/main/evidence/summary.md). Có 1 nguồn đào review đạt ngưỡng và 7 trích đoạn ẩn danh.
2. **Video AI thật:** tải file local `slides/cp3-ai-that-30s.mp4` lên Drive rồi dán URL.
3. **Lượt 1:** 22/24 câu đạt (91,7%), ID `run-1@20261127-185524`, model `qwen2.5:3b`. Bộ có 11 câu khó và 3 câu từ chối. Hai ca chưa đạt là B02 (thiếu nháp đền bù) và B23 (khách chỉ hỏi trạng thái nhưng nhận nháp giao lại). Hai ca đã được xử lý và đo lại ở lượt 2. Nhóm chưa có kết quả chấm chéo độc lập.

## CP4 · 14:30 Thứ Bảy 28/11

1. **Slide:** [demo-slides.pdf trên GitHub](https://github.com/QuocAnhtapcode/K5-Day15-L3A-ProblemSolver/blob/main/demo-slides.pdf).
2. **Video dự phòng:** tải file local `slides/cp4-demo-du-phong.mp4` lên Drive rồi dán URL.
3. **Lượt 1 → lượt 2 và chi phí:** 22/24 → 24/24 (91,7% → 100%). Model `qwen2.5:3b` qua Ollama. `simulate-1@20261127-185625` chạy 50 phiên. Cơ sở $0 phí API/task thành công theo `eval/run-2.csv`, chưa gồm điện, máy và nhân lực duyệt.
4. **Bốn ô điều kiện cứng** sau khi xác nhận đúng trên bản GitHub nhóm nộp:
   - [x] AI thật ở quyết định trung tâm.
   - [x] Có nguồn bằng chứng pain đạt ngưỡng trong `evidence/`.
   - [x] Có 24 câu thử và tỷ lệ đạt trong `eval/report.md`.
   - [x] Có `demo-slides.pdf` ở gốc repo.

Phần phản tư cuối ngày là bài cá nhân. Mỗi thành viên tự điền theo việc mình thực hiện, dùng [mẫu reflection](../reflection/TEMPLATE.md).
