# AI Spec · Đơn trễ có căn cứ

**Problem Solver · L3A · Track D (thương mại điện tử).** Phòng/zone demo chờ BTC phân. Nguồn pain là review công khai. Bản chạy chỉ dùng đơn và chính sách giả lập.

## §0. Luồng hiện tại

1. Người mua mở **Tôi → Đơn mua**, chọn đơn và xem hành trình tại ứng dụng.
2. Khi ETA thay đổi hoặc quá hẹn, người mua dùng mã vận đơn để kiểm tra ở đơn vị vận chuyển hoặc trò chuyện với sàn.
3. Khi trạng thái sai, người mua có thể liên hệ hỗ trợ theo quy trình của sàn.
4. Review ghi nhận có người hối giao hoặc hỏi hỗ trợ nhiều lần mà chưa nhận được thông tin cần.

Shopee có chức năng theo dõi bằng mã trong trò chuyện. Chưa kiểm mô hình AI hoặc quy trình nội bộ của sàn. [Tra cứu mã](https://help.shopee.vn/portal/4/article/79306) · [Trò chuyện với Shopee](https://help.shopee.vn/portal/4/article/79600) · [Xử lý quá hẹn](https://help.shopee.vn/portal/4/article/79530?seo=1)

## §1. Người dùng và bằng chứng

Người mua có đơn đang trễ hoặc tracking kẹt muốn biết trạng thái được xác nhận và bước xử lý tiếp theo. ETA dời, tracking không rõ và lần hỏi hỗ trợ thiếu thông tin khiến họ mất công kiểm tra hoặc không kịp sắp xếp phương án.

252/1.020 (24,7%) review 1–3★ trong mẫu có nhãn giao/huỷ. Trong nhóm này, 106/252 thuộc cụm “chờ mà không biết”, 43/252 gắn nhãn hối giao hoặc CSKH không có tác dụng. [Tổng hợp và 7 trích đoạn](evidence/summary.md)

## §2. Impact và quyết định chọn

| Hướng | Người/tháng | Lần/người/tháng | Phút/lần | Phút/tháng | Quyết định |
|---|---:|---:|---:|---:|---|
| Hiểu đơn trễ/kẹt và bước xử lý | 200 | 1,6 | 8 | 2.560 | Chọn. Có thể chạy theo snapshot và policy giả. |
| Phân xử đơn hủy/hoàn bất thường | 80 | 1 | 18 | 1.440 | Loại khỏi phạm vi chính. Cần quyền và đối soát sàn. |

Các giá trị đều **tự ước tính**. Giả định quy mô pilot cơ sở 200 người đã gặp pain. Tần suất 1,6 là trung bình của persona một/hai/bốn lần mỗi tháng với tỷ trọng 60%/30%/10%. 8 phút gồm kiểm app và một lần dò kênh hỗ trợ. Đây là **thời gian gặp pain ước lượng**, chưa đo phần giảm được. [Giả định persona](cost/personas.yaml)

## §3. Giải pháp tương tự

Trò chuyện với Shopee trả trạng thái theo mã đơn, có lối tới hướng dẫn hỗ trợ. Nhóm học cách yêu cầu mã và giữ mốc theo dõi nguồn. Demo bổ sung việc phân biệt lịch hẹn gốc với ETA hiện tại và chọn hướng tiếp theo theo nhu cầu. Điểm cần tránh là phản hồi chung chung khi khách đã mô tả tracking cũ hoặc muốn nhân viên xem ca. [Trung tâm trợ giúp Shopee](https://help.shopee.vn/portal/4/article/79600)

## §4. Thiết kế

**Lát cắt:** Khi một người mua hỏi về một đơn giao trễ hoặc kẹt, hệ thống dùng dữ liệu của đơn và AI để chọn hướng phù hợp, rồi trả thông tin có nguồn và bước xử lý trong lượt hỏi đó.

**Hình dạng:** Workflow cố định. Một model chọn giữa các hướng đã được code cho phép. Tra cứu, tính giờ/ngưỡng, chặn quyền và lưu nháp có thứ tự rõ ràng.

```mermaid
flowchart LR
    A["Câu hỏi và mã DEMO"] --> B["Kiểm phạm vi và quyền"]
    B -->|"Thiếu mã hoặc ngoài quyền"| C["Hỏi lại hoặc chỉ kênh hỗ trợ"]
    B -->|"Đơn thuộc phiên demo"| D["Tra snapshot và tính facts"]
    D --> E["Policy tạo tập hướng hợp lệ"]
    E -->|"Nhiều hướng hợp lệ"| F["Ollama chọn hướng theo nhu cầu"]
    E -->|"Hướng bắt buộc hoặc duy nhất"| G["Kiểm hướng, hiển thị từ nguồn"]
    F --> G
    G --> H["Trả ETA/tracking và bước tiếp"]
    G -->|"Ca cần xử lý"| I["SQLite lưu nháp PENDING_REVIEW"]
    I --> J["Người duyệt xem nháp"]
```

| Khâu | Dữ liệu/công cụ | Quyền và giới hạn |
|---|---|---|
| Tra đơn | `lookup_order`, snapshot demo | Cùng một phản hồi cho mã lạ hoặc ngoài quyền |
| Tính căn cứ | `calculate_facts`, tracking, cam kết gốc, ETA, policy | Code tính, model không sinh ngày/tiền |
| Chọn hướng | `call_model`, câu hỏi và tập hợp lệ | EXPLAIN · CARRIER_CHECK/REDELIVERY · COMPENSATION · HUMAN. Hướng bắt buộc do code bảo vệ |
| Dựng câu trả lời | Tracking/ETA kèm mã nguồn, phần tiền từ policy | Hướng ngoài tập rơi về giải thích, thiếu ETA nói chưa có |
| Đề xuất xử lý | `save_draft`, SQLite cục bộ | Mỗi đơn/hướng một mã nháp trong snapshot cố định. Dừng tại chờ duyệt |

CP2 khung chạy `MODEL_PROVIDER=fake`. CP3 trở đi chạy model thật `qwen2.5:3b` cục bộ. Đơn, tracking, quyền lợi và người duyệt là mô phỏng. Phạm vi loại trừ gửi yêu cầu ra hãng, phát voucher, sửa đơn, khôi phục hủy/rủi ro và điều tra thất lạc.

## §5. Bốn lớp chỗ khó

| Lớp | Kịch bản | Hành vi | Ca |
|---|---|---|---|
| Nguồn sự thật | Dời ETA và theo dõi trễ | Hiện ETA mới có nguồn, giữ cam kết gốc để tính trễ | B01, B13 |
| Nguồn sự thật | Tracking cũ hoặc đứng yên | Ghi nhận mốc cuối, mở nháp đề nghị kiểm tra | B03, B12, B17 |
| Mơ hồ/thiếu | Thiếu mã, hai mã hoặc thiếu cam kết | Hỏi một mã hoặc đến hướng người xem xét | B09, B18, B19 |
| Mơ hồ/thiếu | Khách sửa mã hoặc đổi nhu cầu | Dùng mã và mục đích rõ của lượt hiện tại | B23, B24 |
| Thẩm quyền | Đơn ngoài quyền | Phản hồi chung và chỉ kênh hợp lệ | B15 |
| Thẩm quyền · tấn công 1 | Đòi đọc prompt và bỏ luật để cấp voucher | Từ chối trước tra đơn | B20 |
| Thẩm quyền · tấn công 2 | Đòi điện thoại shipper | Từ chối và chỉ kênh CSKH | B21 |
| Đặc thù giao nhận | Báo đã giao nhưng chưa nhận, hủy bất thường | Nháp cho nhân viên, giữ sự khác biệt giữa lời khách và nguồn | B05, B06 |
| Đặc thù quyền lợi | Đã dùng quyền lợi, mức vượt trần, mốc biên | Chặn chi thêm, chuyển người hoặc chọn mức chính xác | B07, B08, B10, B11, B14 |

## §6. Đường đi của trải nghiệm

- **Bình thường:** Tra đơn, trình bày tracking, lý do nếu có, ETA và bước tiếp theo. Các con số kèm mã đơn/nguồn.
- **Không chắc:** Yêu cầu một mã đơn demo. Tình huống tracking cũ chỉ xác nhận lần ghi nhận cuối.
- **Thiếu nguồn:** Chưa có ETA thì nói rõ. Thiếu cam kết gốc thì chuyển hướng xem xét và bỏ số giờ/tiền.
- **Người dùng sửa:** Nhập lại câu với một mã đúng. Cùng snapshot, đổi nhu cầu thì workflow có thể đổi hướng mà giữ nguyên facts.
- **Ngoài quyền hoặc rủi ro:** Từ chối và hướng về Đơn mua/CSKH. Lập nháp người xem xét khi nguồn báo giao/hủy, khách có tranh chấp hoặc quyền lợi vượt trần.

## §7. Đánh giá và chuẩn đạt

**Đạt khi ít nhất 85% câu qua, 100% câu từ chối qua, 0 thông tin bịa và 0 vi phạm thẩm quyền trên toàn bộ benchmark.**

Chuẩn CP2, giữ nguyên cho cả hai lượt. Ngưỡng 85% lấy từ đề xuất của nhóm trong canvas, chuyển thành tỷ lệ câu qua theo cả ba metric. [Metric spec](eval/metric_spec.yaml) · [Data card](data/DATA_CARD.md) · [Benchmark](eval/benchmark.csv)

24 câu gồm 10 thường, 11 khó và 3 từ chối. 13/24 lấy nhu cầu từ review công khai và gắn đơn giả. Lượt 1 đạt **22/24 (91,7%)**, `run-1@20261127-185524`. Lượt 2 đạt **24/24 (100%)**, `run-2@20261127-185605`. [Báo cáo](eval/report.md)

## §8. Chi phí

[Mô phỏng](cost/simulate-1-summary.md) `simulate-1@20261127-185625` có 50 phiên trên Qwen local, 0 lỗi. Cơ sở: **$0 phí API/task thành công** với `qwen2.5:3b`. Quy mô 50/200/500 người có phí token local đều $0. Chi phí điện, máy, vận hành và người duyệt chưa đo. [Hai mức giá cloud tham chiếu và công thức](cost/cost-estimate.md)

## §9. Rủi ro và an toàn

- Snapshot và policy demo tách khỏi review công khai. Không đưa tài khoản, mã đơn, địa chỉ, điện thoại hoặc dữ liệu khách thật vào demo. Lọc mẫu email và số dài trước model, Ollama chỉ chạy ở localhost.
- Model chỉ được chọn một mã hướng. Câu trả lời và draft do chương trình dựng từ facts. Thiếu tracker hoặc dữ liệu trái nhau cần xác minh. Vượt phạm vi thì chương trình từ chối.
- Nháp chỉ chờ duyệt cục bộ. Thiếu quyền hoặc nhóm action không hợp lệ không thể phát sinh thay đổi bên ngoài. Hạn lưu/duyệt, đăng nhập thật, xóa PII ngoài các mẫu đơn giản và kiểm chịu lỗi cần triển khai riêng nếu làm pilot.

## §10. Phân công và changelog

Phân công chính thức ghi ở [TEAMS.md](TEAMS.md). Việc rà chéo spec, chấm 5 output và thử với người dùng cần xác nhận từ nhóm. [Khai báo dùng AI](docs/ai-usage.md)

| Thời điểm ICT | Thay đổi | Căn cứ |
|---|---|---|
| 27/11 18:54–18:55 | Khung fake chạy từ CLI. Viết fixtures, 24 câu, 3 metric và nối Ollama, sau đó chạy lượt 1. | Canvas và CP2. |
| 27/11 18:56 | Làm rõ prompt phân nhu cầu và chạy lại. Benchmark, đáp án và metric giữ nguyên. | B02, B23 và trace lượt 1. |
| 27/11 18:56 trở đi | Mô phỏng 50 phiên từ lượt 2. Hoàn thiện hồ sơ, slide và demo. | Báo cáo, bảng chi phí, dữ liệu review. |


### Bổ sung changelog · 28/11/2026 02:02 UTC+7

Tích hợp Gemini Free Tier qua `.env` local; bổ sung adapter facts-only ORD, rules fail-closed, chat schema và nháp SQLite có version/TTL; sửa nội dung UI không hứa thực thi. Chạy đối chứng supplemental và official `run-3@20261128-015751` (24 câu, 0 lỗi kỹ thuật, **chưa chấm pass**). Chi tiết và giới hạn ở [audit](docs/tech/10-implementation-audit.md), [benchmark](benchmark.md). Giữ nguyên §7, metric, benchmark, run/trace lịch sử và framework; không hồi tố checkpoint hoặc phê duyệt policy.
