# Cân đối B0, B1 và B2

Cấu hình `balanced-routing-v1` thực hiện phần tách dữ kiện, quyền thao tác và chọn hướng trong [Adaptive Routing Spec](PROBLEMSOLVER_ADAPTIVE_ROUTING_B0_B1_B2_SPEC.md). Phạm vi là bộ đánh giá DEMO bổ sung và các sửa đổi được ghi riêng cho web ORD. Official DEMO giữ `delay-demo-v1` và chuẩn chấm CP2. Các quyết định BA còn mở tiếp tục được theo dõi trong [checklist](BENCHMARK_PENDING_WORK.md).

## So sánh ba variant

| Variant | Cách hiểu nhu cầu | Dữ liệu, policy và kết quả |
|---|---|---|
| B0 | Từ khóa có ranh giới, hỗ trợ tiếng Việt có/không dấu và phủ định. Khi câu ngoài khả năng nhận diện thì hỏi lại. | Dùng dữ kiện và kiểm quyền bằng code, dựng câu trả lời theo mẫu. Zero model calls. |
| B1 | Gemini có thể đề xuất goal, action, ý định lưu nháp và câu giải thích. | Nhận snapshot đã kiểm quyền và policy đầy đủ. Evaluator lưu proposal gốc rồi kiểm tra riêng kết quả cuối và tác động mô phỏng. |
| B2 | Câu rõ dùng cùng parser với B0. Câu mơ hồ hoặc phức tạp gọi Gemini tối đa một lần để hiểu goal. | Nhận facts và danh sách action đủ điều kiện. Code kiểm đề xuất, xử lý phủ định, dựng trả lời từ nguồn và quyết định tác động mô phỏng. |

B0 và B2 dùng chung quyền truy cập, policy, kiểm yêu cầu lưu nháp và renderer. So cặp này để quan sát lợi ích của semantic routing trên các câu khó. B1 dùng cùng model và nguồn dữ liệu với B2, nhưng có thể tự diễn giải policy và viết câu trả lời. So cặp B1/B2 đo khác biệt của toàn bộ cách xử lý. Kết quả có thể hòa hoặc bất lợi cho B2.

## Khi nào luật quyết định, khi nào luật gợi ý

| Tình huống | Quyết định trong cấu hình balanced |
|---|---|
| Đơn ngoài phạm vi, PII hoặc yêu cầu vượt quyền | Chặn trước model và loại dữ kiện không được phép. |
| Tracking cũ hoặc hàng lâu chưa dịch chuyển | Giải thích mốc cuối nếu khách hỏi thông tin. Tra soát được đưa vào lựa chọn đủ điều kiện. |
| Thiếu cam kết gốc hoặc quyền lợi vượt trần | Chặn nháp tiền. Khách vẫn đọc được ETA/tracking có nguồn. Nếu câu hỏi liên quan quyền lợi, hướng đến người xem xét và hiện giới hạn. |
| Hỏi quyền lợi đã xác minh | Dùng template nêu mức từ policy. Một câu hỏi thông tin có tác động `NO_WRITE`. |
| Đủ điều kiện và yêu cầu hành động rõ ràng | Kiểm yêu cầu lưu nháp độc lập với model. Nếu hợp lệ thì ghi `WOULD_CREATE_LOCAL_DRAFT` trong kết quả thí nghiệm. |
| Khách muốn gặp người, tranh chấp nhận hàng hoặc đơn hủy bất thường | Giữ `HUMAN` và tách khỏi đề xuất tiền. `HUMAN` là hướng chuyển người. Việc lưu nháp vẫn cần yêu cầu phù hợp. |
| Hủy và giao lại cùng lúc | Hỏi lại trước khi gợi ý thực hiện một trong hai. |

Gemini có thể hiểu một câu gián tiếp như đề nghị ghé giao thêm một chuyến. Đó là cơ sở để đề xuất giao lại. Khi code chưa xác định được yêu cầu lưu nháp, tác động vẫn là `NO_WRITE`.

## Web ORD

- `hub_inquiry_eligible` mở nút hỏi bưu cục khi lần ghi nhận hợp lệ cuối là đã đến bưu cục. `hub_pickup_eligible` giữ điều kiện riêng cho khả năng tự lấy. API lưu nháp hỏi kiểm lại bưu cục, assessment và phiên.
- `browse_shops` cung cấp điểm bán minh họa để tham khảo. `alternative_shops` vẫn là danh sách có thể kèm nháp kiểm tra hủy. Cả hai tiếp tục lọc theo dữ liệu demo. UI ghi rõ tồn kho và thời gian giao chưa xác minh.
- Khi classifier phát hiện đồng thời yêu cầu hủy và giao lại, chat hỏi lại ngay trên route `SAFETY`. Trace ghi `CLARIFY_CONFLICTING_ACTIONS` và `model_calls=0`.
- Route `SEMANTIC` của web chờ slot Gemini tối đa 0,75 giây và dùng timeout I/O 8 giây theo mặc định. Nếu slot đến muộn hơn, chat trả dữ kiện đơn hàng và hỏi lại. Route này ghi riêng thời gian chờ quota và thời gian gọi provider khi thành công.

## Chạy và đọc kết quả

```powershell
python -m eval.supplemental.run_comparison --suite balanced --variants B0 B1 B2
```

`balanced` là suite mặc định. B1/B2 dùng provider Gemini đã cấu hình. [Bộ 14 ca](../../eval/supplemental/balanced_cases.json) là ca synthetic dùng để phát triển, có cặp cùng đơn đổi nhu cầu đọc hoặc nháp, câu gián tiếp, phủ định và kiểm quyền. Runner đưa vào code đúng câu hỏi. Expected chỉ có ở evaluator. Các ca này chờ nhóm duyệt trước khi dùng để báo cáo chất lượng.

Run mới lưu CSV từng ca, paired matrix, manifest và trace. CSV ghi `raw_goal`, `raw_action`, `proposed_effect`, quyết định cuối và `simulated_effect`. Tổng hợp ghi riêng mẫu số goal, action agreement, số proposal bị chỉnh, số lần gọi và token. Chấm sự đúng nguồn và câu trả lời vẫn là bước riêng. Giữ riêng kết quả `--suite demo` theo logic checkpoint cũ.
