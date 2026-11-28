# Dàn slide và lời demo Parcelly

| Trang | Nội dung và nguồn |
|---|---|
| 1 | 252/1.020 review 1–3★ có nhãn giao hoặc hủy. Trích bản ghi 512 nói về việc dời lịch nhiều lần. [Bằng chứng](../evidence/summary.md) |
| 2 | Kịch bản giả định 200 người × 1,6 lần × 8 phút = 2.560 phút/tháng. Phân xử đơn hủy cần quyền đối soát. [Spec §2](../spec.md#2-impact-và-quyết-định-chọn) |
| 3 | Bộ ORD có 40 đơn giả lập và bốn đơn trên web. Code tra nguồn, phân hướng rõ bằng luật và dùng Ollama cho ca cần hiểu ngữ cảnh. Thao tác đủ điều kiện chỉ tạo nháp nội bộ. [Báo cáo ORD](../eval/report.md) |
| 4 | ORD-01 hỏi ETA rồi hỏi điểm bán khác. ORD-03 xem mốc đang phát, mở hội thoại bưu tá và quay lại trợ lý. [Kịch bản ORD](../eval/ord/cases.json) |
| 5 | 27/28 ca đạt, 7/8 ca ngữ nghĩa đạt. O19 chọn hủy khi khách chưa quyết định giữa hủy và giao lại. [Kết quả ORD](../eval/report.md) |
| 6 | ORD ghi 8 lượt gọi, 1.966 token vào và 56 token ra. Mô phỏng 50 phiên trên bộ DEMO trước đó ghi $0 phí API/task của Ollama local. Chưa đo tổng chi phí ORD. [Kết quả ORD](../eval/report.md) · [Mô phỏng DEMO](../cost/simulate-1-summary.md) |
| 7 | Cải thiện rồi mới thử pilot. Chưa có chấm độc lập trên ORD. [Kết quả ORD](../eval/report.md) |
| 8 | Kiểm câu nhiều ý định, xác minh 26/40 bản ghi thiếu vai trò bưu cục, chấm độc lập và thử với người ngoài nhóm. [Kết quả ORD](../eval/report.md) |

## Kịch bản trình bày

Mở web Parcelly theo [hướng dẫn trong README](../README.md). Dùng `MODEL_PROVIDER=ollama` và `MODEL_NAME=qwen2.5:3b` khi khởi động API. Chuẩn bị token Mapbox công khai nếu trình bày bản đồ.

1. Với ORD-01, hỏi “ORD-01 bao giờ giao?”. Chỉ ra bốn lần dời và ETA ghi ngày 27/11/2026.
2. Hỏi “ORD-01 bị chậm, có chỗ nào gần tôi bán máy hâm sữa tương tự và giao hỏa tốc không?”. Mở ghim KidPlaza, nói rõ đây là điểm bán tham khảo. Có thể lưu nháp kiểm tra hủy để cho thấy trạng thái `PENDING_REVIEW`.
3. Chọn ORD-03, kiểm mốc đang phát lúc 09:15 ngày 27/11, mở hội thoại bưu tá mô phỏng rồi quay lại trợ lý.

Hai video đang lưu local quay phiên CLI trên bộ DEMO cũ. Khi trình bày theo slide ORD, dùng web Parcelly.
