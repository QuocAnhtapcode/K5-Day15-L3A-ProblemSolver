# Chi phí khi dùng thật

[`simulate-1@20261127-185625`](simulate-1-summary.md) chạy 50 phiên (seed 42) với `qwen2.5:3b` qua Ollama local. 0/50 lỗi, một câu mỗi phiên. Dùng tỷ lệ đạt **24/24** từ `run-2@20261127-185605` cùng model. Ba persona và quy mô pilot là giả định, xem [personas.yaml](personas.yaml). Trung bình theo cấu hình là 1,6 phiên/người/tháng.

| Model tính giá | Theo task thành công | 50 người/tháng | 200 người/tháng | 500 người/tháng |
|---|---:|---:|---:|---:|
| qwen2.5:3b · API local | $0 | $0 | $0 | $0 |
| GPT-5.4 nano · áp giá tham chiếu | $0,000030 | $0,0023 | $0,0092 | $0,0230 |
| GPT-5.4 mini · áp giá tham chiếu | $0,00011 | $0,0086 | $0,0344 | $0,0860 |

Chi phí API/task thành công = chi phí API trung bình/phiên ÷ tỉ lệ đạt lượt 2. Hai hàng GPT áp đơn giá công khai ngày 27/11/2026 lên token đo trên Qwen, có thể lệch vì tokenizer và hiệu quả khác nhau. Chưa đo chất lượng GPT. [Giá nano](https://developers.openai.com/api/docs/models/gpt-5.4-nano) · [Giá mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

Kịch bản cơ sở giả định người gặp pain mất 8 phút/phiên, tương đương **12,8 phút/người/tháng**. Mức API local **$0/người/tháng** chỉ là phí token. Cần đo điện, khấu hao/thuê GPU, trực vận hành và thời gian người duyệt để biết tổng chi phí. Chưa có dữ liệu người dùng để quy đổi 12,8 phút thành tiết kiệm thực tế.

**Kết luận so với impact:** giữ quyết định **Iterate ở mức PoC**, chưa đủ bằng chứng chốt triển khai pilot có hiệu quả kinh tế. Đối chiếu phí API local $0/người/tháng với 12,8 phút gặp pain/người/tháng mới là so sánh giả định; phần thời gian tiết kiệm chưa được đo. Cần đo phần thời gian giảm được và tổng vận hành trước khi kết luận chi phí đáng với giá trị. Không suy chất lượng hoặc tỷ lệ đạt của GPT từ phép áp giá token Qwen.
