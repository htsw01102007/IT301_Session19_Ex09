"""Bộ sắp xếp kết quả tìm chuyến của FUTA: Merge sort ổn định tự viết."""

CRITERIA = {"giá tăng": 2, "giờ sớm": 1, "đánh giá cao": 3}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def merge_sort_by(items, key):
    """Trả list mới gồm các phần tử của items xếp tăng theo key(phần tử); ổn định; không sửa items.
    Độ phức tạp: thời gian O(n log n), bộ nhớ phụ O(n).
    """
    n = len(items)
    if n <= 1:
        return list(items)

    mid = n // 2
    left = merge_sort_by(items[:mid], key)
    right = merge_sort_by(items[mid:], key)

    merged = []
    i = 0
    j = 0
    len_left = len(left)
    len_right = len(right)
    while i < len_left and j < len_right:
        # Dùng <= để khi hai phần tử có cùng khóa luôn lấy nửa trái (xuất hiện trước) -> bảo đảm tính ổn định.
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def sort_trips(trips, criterion):
    """Xếp list chuyến (mã, giờ, giá, đánh giá) theo tiêu chí; trả list mới hoặc chuỗi thông báo lỗi.
    Độ phức tạp: thời gian O(n log n), bộ nhớ phụ O(n).
    """
    norm = normalize(criterion)
    if norm not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {norm}"

    col = CRITERIA[norm]
    if norm == "đánh giá cao":
        # Đổi dấu khóa (-điểm) để xếp giảm dần mà vẫn giữ nguyên tính ổn định của Merge sort.
        return merge_sort_by(trips, lambda trip: -trip[col])
    return merge_sort_by(trips, lambda trip: trip[col])


def summary(trips, criterion):
    """Dòng hiển thị: "giá tăng: FT101, FT103, ..." hoặc thông báo lỗi; list rỗng in "Không có chuyến"."""
    norm = normalize(criterion)
    if norm not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {norm}"
    if not trips:
        return "Không có chuyến"

    ranked = sort_trips(trips, norm)
    return f"{norm}: " + ", ".join(trip[0] for trip in ranked)


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 4.6), ("FT101", "05:30", 250, 4.8), ("FT108", "06:30", 290, 4.9),
             ("FT103", "09:15", 250, 4.6), ("FT102", "07:00", 310, 4.8), ("FT110", "10:00", 275, 4.6)]
    for criterion in ("giá tăng", "  Giờ Sớm ", "đánh giá cao", "mới nhất"):
        print(summary(trips, criterion))
    print(summary([], "giá tăng"))
    print("List gốc:", ", ".join(t[0] for t in trips))
