# RULE ENGINE SPEC: Trợ lý AI Minh bạch Đơn hàng

> Tài liệu dành cho Coding Agent đọc và triển khai.

## 0. Chỉ dẫn cho Agent

Web ORD hiện tách `hub_inquiry_eligible` khỏi `hub_pickup_eligible` và `browse_shops` khỏi `alternative_shops`. Xem [SPEC cân đối routing](BALANCED_ROUTING_SPEC.md#web-ord) để áp dụng đúng các cờ đọc và thao tác của API.

**Mục tiêu:** Triển khai hàm `evaluate_order_rules`, bộ test ở mục 8 và đăng ký hàm làm Tool cho AI Agent.

**Nguyên tắc bắt buộc:**

1. Rule Engine là lõi quyết định cứng (Deterministic Engine), chạy **trước** khi LLM sinh câu trả lời.
2. LLM **không** được tự quyết định cho khách hủy đơn hay liên hệ ai. LLM chỉ đọc kết quả để giải thích và điều phối hội thoại.
3. Không tự thêm nhãn `root_cause`, ngưỡng hoặc luật mới.
4. Mục 9 là các điểm **chưa chốt**: giữ hành vi mặc định đã ghi, đặt `TODO(OQ-xx)` trong code và báo lại cho người phụ trách.

**Thứ tự triển khai:**

- [ ] Định nghĩa kiểu dữ liệu theo mục 1
- [ ] Cài đặt engine theo mục 2–6
- [ ] Viết test theo mục 8, tất cả phải pass
- [ ] Gắn ràng buộc LLM theo mục 7
- [ ] Báo cáo các `TODO(OQ-xx)`

---

## 1. Hợp đồng Dữ liệu

### 1.1. Đầu vào

| Tham số | Kiểu | Mô tả |
|---|---|---|
| `order` | dict | Đơn hàng cần đánh giá |
| `all_shops` | list[dict] | Danh sách Shop để tìm thay thế |
| `buyer_coords` | tuple(float, float) | `(lat, lng)` người mua |
| `now_str` | string | Thời điểm đánh giá, định dạng `YYYY-MM-DD HH:MM`, cùng múi giờ với log |

**`order`**

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `order_id` | string | Có | |
| `shop_id` | string | Có | |
| `category` | string | Có | Ngành hàng |
| `shipper_id` | string / null | Không | Cần có để nhận diện `OUT_FOR_DELIVERY` |
| `eta_history` | list | Có | Mỗi phần tử là một mốc ETA |
| `tracking_logs` | list[dict] | Có, ít nhất 1 | Xem bảng dưới |

**`tracking_logs[]`**

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `timestamp` | string | `YYYY-MM-DD HH:MM` |
| `status` | string | `CREATED`, `PACKING`, `PICKED_UP`, `ARRIVED_HUB`, `OUT_FOR_DELIVERY` |
| `location_type` | string | `SORTING_HUB`, `DELIVERY_HUB`, hoặc loại khác (ví dụ `SHOP`) |
| `lat`, `lng` | float | Bắt buộc với log tại bưu cục phát |
| `pickup_supported` | bool | Bưu cục có cho khách tự lấy hàng; thiếu thì coi là `false` |

**`all_shops[]`:** `shop_id`, `category`, `fast_delivery_2h` (bool), `lat`, `lng`.

### 1.2. Đầu ra

| Trường | Kiểu | Mô tả |
|---|---|---|
| `order_id` | string | |
| `root_cause` | enum | `ON_TRACK`, `SHOP_DELAY_HANDOVER`, `TRANSIT_HUB_STUCK`, `LOCAL_HUB_BACKLOG`, `OUT_FOR_DELIVERY` |
| `delay_count` | int | Số lần dời lịch |
| `stuck_days` | float | Làm tròn 1 chữ số, **chỉ để hiển thị** |
| `routing_target` | enum | `NONE`, `SHOP`, `SHOP_AND_SUPPORT`, `HUB_OR_SHIPPER`, `SHIPPER` |
| `show_phone` | bool | Có hiển thị SĐT/hotline của đầu mối |
| `quick_chips` | list[string] | Nút hành động nhanh |
| `hub_pickup_eligible` | bool | Mở nút tự ra bưu cục lấy hàng |
| `hub_distance_km` | float / null | Chỉ tính khi là `LOCAL_HUB_BACKLOG` và `pickup_supported` |
| `instant_cancel_eligible` | bool | Mở nút hủy & hoàn tiền tức thì |
| `alternative_shops` | list[dict] | Tối đa 2 Shop, kèm `distance_km` |

---

## 2. Biến Nền tảng

| Biến | Công thức |
|---|---|
| `delay_count` | `max(0, len(eta_history) - 1)` |
| `stuck_days` | `(now - timestamp của log cuối) / 86400 giây` |

- Log cuối là log có `timestamp` lớn nhất.
- So sánh ngưỡng bằng giá trị **chưa làm tròn**.
- `tracking_logs` rỗng: báo lỗi, không suy đoán trạng thái.

---

## 3. Tầng 1: Nguyên nhân Gốc (`root_cause`)

Đánh giá **từ trên xuống**, luật khớp đầu tiên thắng.

| Thứ tự | Mã | Điều kiện | `root_cause` | Ý nghĩa |
|---|---|---|---|---|
| 1 | R1.2 | Log cuối là `CREATED` hoặc `PACKING` **VÀ** chưa có log `PICKED_UP` **VÀ** (`stuck_days >= 1` **HOẶC** `delay_count >= 1`) | `SHOP_DELAY_HANDOVER` | Shop đã lên đơn nhưng chưa giao ĐVVC |
| 2 | R1.3 | Log cuối có `location_type == "SORTING_HUB"` **VÀ** `stuck_days >= 2` | `TRANSIT_HUB_STUCK` | Kẹt kho tổng: quá tải phân loại hoặc nghi thất lạc |
| 3 | R1.4 | Log cuối có `location_type == "DELIVERY_HUB"` **VÀ** `status == "ARRIVED_HUB"` **VÀ** `stuck_days >= 1` | `LOCAL_HUB_BACKLOG` | Hàng đã về gần khách nhưng thiếu bưu tá phát |
| 4 | R1.5 | Log cuối là `OUT_FOR_DELIVERY` **VÀ** có `shipper_id` | `OUT_FOR_DELIVERY` | Shipper đang giao |
| 5 | R1.1 | Không khớp luật nào ở trên (xem OQ-01) | `ON_TRACK` | Đơn đúng tiến độ |

Định nghĩa nghiệp vụ gốc của R1.1: `stuck_days < 1` **VÀ** `delay_count == 0` **VÀ** chưa quá hạn `current_eta`.

---

## 4. Tầng 2: Định tuyến Đầu mối (`routing_target`)

| `root_cause` | `routing_target` | `show_phone` | `quick_chips` |
|---|---|---|---|
| `ON_TRACK` | `NONE` | false | Không có |
| `SHOP_DELAY_HANDOVER` | `SHOP` (chat nội sàn) | true (SĐT Shop) | `Yêu cầu xuất kho trong 24h`, `Hỏi lý do chưa giao ĐVVC`, `Xác nhận tình trạng tồn kho` |
| `TRANSIT_HUB_STUCK` | `SHOP_AND_SUPPORT` | true (SĐT Shop) | `Nhờ Shop giục ĐVVC tra soát`, `Báo cáo đơn kẹt kho lâu ngày` |
| `LOCAL_HUB_BACKLOG` | `HUB_OR_SHIPPER` | true (hotline bưu cục) | `Giữ hàng tại bưu cục để tôi ra lấy`, `Ưu tiên phát giúp tôi hôm nay` |
| `OUT_FOR_DELIVERY` | `SHIPPER` (Live Handoff) | true (SĐT Shipper) | `Hẹn khung giờ nhận (sau 17h)`, `Gửi lễ tân / bảo vệ`, `Gửi ghim vị trí chính xác` |

---

## 5. Tầng 3: Action Guardrails

### 5.1. Tự ra bưu cục lấy hàng (`hub_pickup_eligible`)

`true` khi thỏa **đồng thời** 4 điều kiện:

1. `root_cause == "LOCAL_HUB_BACKLOG"`
2. `pickup_supported == true`
3. `distance(buyer, hub) < 3.0 km`
4. Bưu cục đang mở: `7 <= giờ hiện tại < 20` (xem OQ-02)

Khi `true`, tầng ứng dụng mở nút **Tự ra bưu cục lấy hàng**, vẽ tuyến đường trên Map và sinh `pickup_pin` 4 chữ số (ngoài phạm vi hàm đánh giá luật).

### 5.2. Hủy đơn & Hoàn tiền tức thì (`instant_cancel_eligible`)

Mặc định `false`. Chỉ `true` khi thỏa một trong hai nhánh:

| Nhánh | `root_cause` | Ngưỡng |
|---|---|---|
| A: Shop ngâm hàng | `SHOP_DELAY_HANDOVER` | `delay_count >= 3` **HOẶC** `stuck_days >= 3` |
| B: Nghi thất lạc | `TRANSIT_HUB_STUCK` | `stuck_days >= 5` |

**Hard Lock (ưu tiên cao nhất):** luôn `false` nếu trạng thái log cuối là `OUT_FOR_DELIVERY`, hoặc `root_cause == "LOCAL_HUB_BACKLOG"` (xem OQ-03).

### 5.3. Shop thay thế giao 2h (`alternative_shops`)

- Chỉ chạy khi `instant_cancel_eligible == true` **VÀ** `root_cause == "SHOP_DELAY_HANDOVER"`.
- Lọc: khác `shop_id` của đơn, cùng `category`, `fast_delivery_2h == true`, khoảng cách tới khách `<= 5.0 km`.
- Sắp xếp theo khoảng cách tăng dần, lấy tối đa 2.

---

## 6. Tầng 4: Code Tham chiếu (Python)

```python
import math
from datetime import datetime

TIME_FORMAT = "%Y-%m-%d %H:%M"

# root_cause: (routing_target, show_phone, quick_chips)
ROUTING_MAP = {
    "ON_TRACK": ("NONE", False, []),
    "SHOP_DELAY_HANDOVER": ("SHOP", True, [
        "Yêu cầu xuất kho trong 24h",
        "Hỏi lý do chưa giao ĐVVC",
        "Xác nhận tình trạng tồn kho",
    ]),
    "TRANSIT_HUB_STUCK": ("SHOP_AND_SUPPORT", True, [
        "Nhờ Shop giục ĐVVC tra soát",
        "Báo cáo đơn kẹt kho lâu ngày",
    ]),
    "LOCAL_HUB_BACKLOG": ("HUB_OR_SHIPPER", True, [
        "Giữ hàng tại bưu cục để tôi ra lấy",
        "Ưu tiên phát giúp tôi hôm nay",
    ]),
    "OUT_FOR_DELIVERY": ("SHIPPER", True, [
        "Hẹn khung giờ nhận (sau 17h)",
        "Gửi lễ tân / bảo vệ",
        "Gửi ghim vị trí chính xác",
    ]),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def evaluate_order_rules(order: dict, all_shops: list, buyer_coords: tuple, now_str: str) -> dict:
    """
    Đánh giá toàn bộ Rule-base cho một đơn hàng.
    Trả về bộ cờ điều khiển UI và ngữ cảnh cho LLM.
    """
    logs = order["tracking_logs"]
    if not logs:
        raise ValueError("tracking_logs is empty")

    now = datetime.strptime(now_str, TIME_FORMAT)
    last_log = max(reversed(logs), key=lambda x: datetime.strptime(x["timestamp"], TIME_FORMAT))
    last_time = datetime.strptime(last_log["timestamp"], TIME_FORMAT)

    # Biến nền tảng
    delay_count = max(0, len(order["eta_history"]) - 1)
    stuck_days = (now - last_time).total_seconds() / 86400

    # Tầng 1: root_cause
    status = last_log["status"]
    loc_type = last_log["location_type"]
    picked_up = any(x["status"] == "PICKED_UP" for x in logs)

    if status in ("CREATED", "PACKING") and not picked_up and (stuck_days >= 1 or delay_count >= 1):
        root_cause = "SHOP_DELAY_HANDOVER"
    elif loc_type == "SORTING_HUB" and stuck_days >= 2:
        root_cause = "TRANSIT_HUB_STUCK"
    elif loc_type == "DELIVERY_HUB" and status == "ARRIVED_HUB" and stuck_days >= 1:
        root_cause = "LOCAL_HUB_BACKLOG"
    elif status == "OUT_FOR_DELIVERY" and order.get("shipper_id"):
        root_cause = "OUT_FOR_DELIVERY"
    else:
        root_cause = "ON_TRACK"  # TODO(OQ-01)

    # Tầng 2: định tuyến
    routing_target, show_phone, quick_chips = ROUTING_MAP[root_cause]

    # Tầng 3: tự ra bưu cục lấy hàng
    hub_pickup_eligible = False
    hub_distance = None
    if root_cause == "LOCAL_HUB_BACKLOG" and last_log.get("pickup_supported"):
        hub_distance = haversine_km(*buyer_coords, last_log["lat"], last_log["lng"])
        is_open = 7 <= now.hour < 20  # TODO(OQ-02)
        hub_pickup_eligible = hub_distance < 3.0 and is_open

    # Tầng 3: hủy tức thì
    instant_cancel_eligible = (
        (root_cause == "SHOP_DELAY_HANDOVER" and (delay_count >= 3 or stuck_days >= 3))
        or (root_cause == "TRANSIT_HUB_STUCK" and stuck_days >= 5)
    )
    if status == "OUT_FOR_DELIVERY":  # Hard Lock
        instant_cancel_eligible = False

    # Tầng 3: Shop thay thế
    alternative_shops = []
    if instant_cancel_eligible and root_cause == "SHOP_DELAY_HANDOVER":
        for shop in all_shops:
            if (shop["shop_id"] != order["shop_id"]
                    and shop["category"] == order["category"]
                    and shop.get("fast_delivery_2h")):
                dist = haversine_km(*buyer_coords, shop["lat"], shop["lng"])
                if dist <= 5.0:
                    alternative_shops.append({**shop, "distance_km": dist})
        alternative_shops.sort(key=lambda x: x["distance_km"])

    return {
        "order_id": order["order_id"],
        "root_cause": root_cause,
        "delay_count": delay_count,
        "stuck_days": round(stuck_days, 1),
        "routing_target": routing_target,
        "show_phone": show_phone,
        "quick_chips": list(quick_chips),
        "hub_pickup_eligible": hub_pickup_eligible,
        "hub_distance_km": hub_distance,
        "instant_cancel_eligible": instant_cancel_eligible,
        "alternative_shops": alternative_shops[:2],
    }
```

---

## 7. Phối hợp Rule Engine và LLM (Chống "ảo giác" nghiệp vụ)

**Frontend**

- Chỉ đọc `instant_cancel_eligible`, `hub_pickup_eligible`, `routing_target`, `show_phone`, `quick_chips` để vẽ nút bấm và bản đồ.
- Không tự tính lại điều kiện nghiệp vụ.

**LLM Agent**

- Nhận toàn bộ dictionary kết quả dưới dạng **Read-only Context**.
- Không sửa, không suy diễn thêm cờ.
- Nếu `instant_cancel_eligible == false`: **cấm** hứa hủy đơn ngay, kể cả khi khách năn nỉ hay đe dọa.

Đoạn nên đưa vào system prompt:

```text
Bạn nhận kết quả từ Rule Engine ở dạng chỉ đọc.
- Chỉ giải thích và điều phối dựa trên dữ liệu này.
- Không tự quyết định việc hủy đơn hoặc liên hệ ai.
- Nếu instant_cancel_eligible = false, không được hứa hủy đơn ngay trong mọi trường hợp.
- Chỉ đề xuất đầu mối đúng với routing_target.
```

Backend phải **đánh giá lại luật** tại thời điểm thực thi lệnh hủy, không tin cờ do client gửi lên.

---

## 8. Test Nghiệm thu

**Dữ liệu chung**

- `buyer_coords = (21.0000, 105.8500)`
- `now = "2026-11-28 10:00"` (trừ khi ghi khác)
- Bưu cục "gần": `lat = 21.0090` (khoảng 1 km). Bưu cục "xa": `lat = 21.0360` (khoảng 4 km). `lng = 105.8500`
- "Tuổi log" là khoảng cách từ log cuối đến `now`

| TC | Log cuối (`status` / `location_type`) | Tuổi log | Số mốc ETA | Điều kiện thêm | Kết quả mong đợi |
|---|---|---|---|---|---|
| 01 | `PICKED_UP` / `SORTING_HUB` | 2 giờ | 1 | | `ON_TRACK`, `NONE`, hủy = false |
| 02 | `PACKING` / `SHOP` | 4 ngày | 1 | | `SHOP_DELAY_HANDOVER`, hủy = true, 2 Shop gần nhất |
| 03 | `CREATED` / `SHOP` | 2 ngày | 2 | | `SHOP_DELAY_HANDOVER`, hủy = false, Shop = [] |
| 04 | `PACKING` / `SHOP` | 1 ngày | 4 | | `SHOP_DELAY_HANDOVER`, hủy = true |
| 05 | `ARRIVED_HUB` / `SORTING_HUB` | 2 ngày | 1 | | `TRANSIT_HUB_STUCK`, hủy = false |
| 06 | `ARRIVED_HUB` / `SORTING_HUB` | 5 ngày | 1 | | `TRANSIT_HUB_STUCK`, hủy = true, Shop = [] |
| 07 | `ARRIVED_HUB` / `SORTING_HUB` | 4 ngày 23 giờ | 1 | | hủy = false |
| 08 | `ARRIVED_HUB` / `DELIVERY_HUB` | 1 ngày | 1 | Bưu cục gần, hỗ trợ lấy | `LOCAL_HUB_BACKLOG`, pickup = true |
| 09 | `ARRIVED_HUB` / `DELIVERY_HUB` | 1 ngày | 1 | Bưu cục xa, hỗ trợ lấy | pickup = false |
| 10 | `ARRIVED_HUB` / `DELIVERY_HUB` | 1 ngày | 1 | Bưu cục gần, `now = 21:00` | pickup = false |
| 11 | `ARRIVED_HUB` / `DELIVERY_HUB` | 6 ngày | 5 | | `LOCAL_HUB_BACKLOG`, hủy = false |
| 12 | `OUT_FOR_DELIVERY` / `DELIVERY_HUB` | 2 giờ | 6 | Có `shipper_id` | `OUT_FOR_DELIVERY`, `SHIPPER`, hủy = false |
| 13 | `tracking_logs` rỗng | | 1 | | `ValueError` |

**Dữ liệu Shop cho TC02:** cùng `category` và `fast_delivery_2h = true` ở khoảng 1 km, 3 km, 4 km, 10 km; thêm một Shop khác ngành và một Shop không giao 2h ở sát khách. Kỳ vọng chỉ trả Shop 1 km và 3 km.

---

## 9. Điểm Chờ Chốt (Open Questions)

| Mã | Vấn đề | Hành vi mặc định hiện tại |
|---|---|---|
| OQ-01 | Đơn không khớp R1.2–R1.5 nhưng đã trễ (quá `current_eta`, `delay_count >= 1`, kẹt kho tổng 1 đến dưới 2 ngày, `OUT_FOR_DELIVERY` thiếu `shipper_id`) vẫn thành `ON_TRACK`, trái định nghĩa R1.1. `current_eta` chưa có trong hợp đồng dữ liệu. | Trả `ON_TRACK` |
| OQ-02 | Giờ mở cửa đang cố định 07:00–20:00 cho mọi bưu cục. | Giữ cố định |
| OQ-03 | Luật gốc ghi khóa hủy với `LOCAL_HUB_BACKLOG` "dưới 5 ngày", nhưng không có nhánh nào cho hủy khi từ 5 ngày. | Luôn khóa |
| OQ-04 | FSD dùng `IN_TRANSIT_DRIVER`, bộ luật dùng `OUT_FOR_DELIVERY` và có thêm `TRANSIT_HUB_STUCK`, `ON_TRACK`. | Theo bộ luật này |
| OQ-05 | FSD cho hủy khi dời lịch từ 3 lần (không xét nguyên nhân); bộ luật chỉ cho theo nhánh A/B. | Theo bộ luật này |
| OQ-06 | FSD hiển thị Tự lấy hàng chỉ xét loại điểm và khoảng cách; bộ luật thêm `pickup_supported` và giờ mở cửa. | Theo bộ luật này |
| OQ-07 | FSD có cờ `sla_breached`; bộ luật không định nghĩa. | Không sinh cờ |
| OQ-08 | FSD và bộ luật khác nhau ở chữ trên nút chat với Shipper; với đơn kẹt bưu cục, FSD hiển thị SĐT Shipper còn bộ luật hiển thị hotline bưu cục. | Theo bộ luật này |
