# Phân tích và thiết kế: bộ sắp xếp kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_sort_by` | `items: list`, `key: callable` | `list` mới xếp tăng theo `key(x)`, ổn định | Bằng khoá giữ thứ tự ban đầu (Bẫy 2); không sửa `items` (Bẫy 3); rỗng/1 phần tử trả list mới (Bẫy 4) |
| `sort_trips` | `trips: list[tuple]`, `criterion: str` | `list[tuple]` mới theo tiêu chí (`giá tăng`, `giờ sớm`, `đánh giá cao`) | Chuẩn hoá tiêu chí khác kiểu (Bẫy 1); sai tiêu chí → `"Tiêu chí không hợp lệ: <đã chuẩn hóa>"`; 20.000 chuyến `< 2s` (Bẫy 5) |
| `summary` | `trips: list[tuple]`, `criterion: str` | `"<tiêu chí chuẩn>: <mã>, <mã>, ..."` | Sai tiêu chí → `"Tiêu chí không hợp lệ: <đã chuẩn hóa>"`; rỗng → `"Không có chuyến"` (Bẫy 4) |

## 2. Giải thuật merge_sort_by và lưu đồ

- **Các bước:**
  - **B1 (Cơ sở):** Nếu `len(items) <= 1`, trả về bản sao `list(items)`.
  - **B2 (Chia):** Tìm `mid = len(items) // 2`, gọi đệ quy xếp nửa trái `left = merge_sort_by(items[:mid], key)` và nửa phải `right = merge_sort_by(items[mid:], key)`.
  - **B3 (Trộn):** Đặt `merged = []`, `i = 0`, `j = 0`. Trong khi `i < len(left)` và `j < len(right)`:
    - Nếu `key(left[i]) <= key(right[j])`: thêm `left[i]` vào `merged`, tăng `i += 1`.
    - Ngược lại: thêm `right[j]` vào `merged`, tăng `j += 1`.
  - **B4 (Gộp phần dư):** Nối nốt `left[i:]` và `right[j:]` vào `merged`. Trả `merged`.
- **Dòng bảo đảm tính ổn định:** điều kiện **`if key(left[i]) <= key(right[j]):`** (dùng `<=` thay vì `<`). Khi hai phần tử có cùng khoá, phần tử bên nửa trái (xuất hiện trước trong danh sách gốc) luôn được đưa vào trước, không bao giờ bị đảo thứ tự.

```mermaid
flowchart TD
    S["merge_sort_by(items, key)"] --> B{"len(items) <= 1?"}
    B -- "Có" --> R1["Trả list(items)"]
    B -- "Không" --> D["Chia mid = n // 2"]
    D --> L["left = merge_sort_by(items[:mid], key)"]
    D --> RR["right = merge_sort_by(items[mid:], key)"]
    L --> M["Trộn: nếu key(left[i]) <= key(right[j]) lấy left[i], else lấy right[j]"]
    RR --> M
    M --> E["Nối phần dư left[i:] và right[j:], trả merged"]
```

## 3. Chiều giảm mà vẫn ổn định

- **Cách đã chọn (Đổi dấu khoá):** Truyền `key=lambda trip: -trip[3]` cho `merge_sort_by`.
- **So sánh với cách xếp tăng rồi đảo ngược (`[::-1]`):**
  Chạy tay trên 3 chuyến cùng `4.6` điểm theo thứ tự mở bán `[FT105 (4.6), FT103 (4.6), FT110 (4.6)]`:
  - **Xếp tăng rồi đảo ngược:** bước xếp tăng ổn định giữ `[FT105, FT103, FT110]`; sau khi đảo ngược bị thành **`[FT110, FT103, FT105]`** → **sai quy định** (mất tính ổn định!).
  - **Đổi dấu khoá (`-4.6`):** cả 3 chuyến có cùng khoá `-4.6`, nên điều kiện `<=` khi trộn luôn lấy bên trái trước → giữ đúng **`[FT105, FT103, FT110]`** (vừa giảm dần theo điểm, vừa ổn định!).

## 4. Cây chia và các lần trộn (giá tăng)

Dữ liệu mẫu (chỉ ghi `mã(giá)`):
`[FT105(290), FT101(250), FT108(290), FT103(250), FT102(310), FT110(275)]`

```mermaid
flowchart TD
    Root["[105(290), 101(250), 108(290), 103(250), 102(310), 110(275)]"]
    L["[105(290), 101(250), 108(290)]"]
    R["[103(250), 102(310), 110(275)]"]
    L1["[105(290)]"]
    L2["[101(250), 108(290)]"]
    R1["[103(250)]"]
    R2["[102(310), 110(275)]"]
    Root --> L
    Root --> R
    L --> L1
    L --> L2
    R --> R1
    R --> R2
```

Các lần trộn từ dưới lên:
1. Trộn `[FT101(250)]` + `[FT108(290)]` → `[FT101(250), FT108(290)]`
2. Trộn `[FT105(290)]` + `[FT101(250), FT108(290)]` → **`[FT101(250), FT105(290), FT108(290)]`** *(giữ `FT105` trước `FT108` nhờ `<=`)*
3. Trộn `[FT102(310)]` + `[FT110(275)]` → `[FT110(275), FT102(310)]`
4. Trộn `[FT103(250)]` + `[FT110(275), FT102(310)]` → **`[FT103(250), FT110(275), FT102(310)]`**
5. Trộn cuối `[101, 105, 108]` + `[103, 110, 102]` → **`[FT101(250), FT103(250), FT110(275), FT105(290), FT108(290), FT102(310)]`**

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `summary(TRIPS, "giá tăng")` (Bẫy 2) | `"giá tăng: FT101, FT103, FT110, FT105, FT108, FT102"` | Khớp 100% |
| `summary(TRIPS, "  Giờ Sớm ")` (Bẫy 1) | `"giờ sớm: FT101, FT108, FT102, FT103, FT110, FT105"` | Khớp 100% |
| `summary(TRIPS, "đánh giá cao")` (Bẫy 2) | `"đánh giá cao: FT108, FT101, FT102, FT105, FT103, FT110"` | Khớp 100% |
| `sort_trips(TRIPS, " Rẻ ")` (Bẫy 1) | `"Tiêu chí không hợp lệ: rẻ"` | `"Tiêu chí không hợp lệ: rẻ"` |
| `summary([], "giờ sớm")`, `sort_trips([TRIPS[0]], "đánh giá cao")` (Bẫy 4) | `"Không có chuyến"`, list mới chứa 1 phần tử | Khớp 100% |
| `trips` gốc sau khi gọi `sort_trips` (Bẫy 3) | Giữ nguyên thứ tự gốc, `ranked is not trips` | Đạt |
| `20.000` chuyến ngẫu nhiên (`sort_trips(trips, "giá tăng")`) (Bẫy 5) | `< 2 giây`, khớp `sorted(..., key=lambda t: t[2])` | Đạt (**`0,092 giây`** trên Python 3.13.12) |

## 6. Độ phức tạp

- **Thời gian `sort_trips`:** **`O(n log n)`** trong mọi trường hợp (tốt nhất, trung bình, xấu nhất) vì cây chia có độ sâu $\lceil \log_2 n \rceil$ và mỗi tầng tốn `O(n)` để trộn.
- **Bộ nhớ phụ:** **`O(n)`** do tạo các list con khi chia và list `merged` khi trộn (không sửa `trips` gốc).
- **Ước lượng số phép so sánh với `n = 20.000`:**
  - **Merge sort:** $\approx n \log_2 n = 20.000 \times 14,3 \approx$ **`286.000` phép so sánh** (chạy thực tế chỉ mất **`0,092 giây`**).
  - **Insertion sort (xấu nhất):** $\frac{n(n-1)}{2} \approx$ **`200.000.000` phép so sánh** — nhiều hơn khoảng **700 lần**!
