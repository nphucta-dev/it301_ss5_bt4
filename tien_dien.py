"""Nghiệp vụ tính tiền điện bậc thang, không nhập/xuất console."""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860),
         (100, 3197), (None, 3302)]


def make_customers():
    """Tạo dữ liệu mẫu; chỉ số tuyệt đối giả định, kWh đúng theo đề."""
    return [
        ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
        ["PE002", "Trần Thị Lan", 800, 840],
        ["PE003", "Lê Minh Tâm", 2000, 2400],
        ["PE004", "Đỗ Khánh Vy", 500, 500],
    ]


def money(amount):
    """Định dạng tiền theo mẫu đề bài."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    return customer[3] - customer[2]


def bill(kwh, tiers=TIERS):
    """Tính tiền theo bậc bằng đệ quy; không đổi bảng giá."""
    if kwh < 0:
        raise ValueError("Điện tiêu thụ phải không âm")
    if kwh == 0:
        return 0
    if not tiers:
        raise ValueError("Bảng giá không đủ bậc")
    limit, price = tiers[0]
    if limit is None:
        return kwh * price
    used = min(kwh, limit)
    return used * price + bill(kwh - used, tiers[1:])


def breakdown(kwh, tiers=TIERS, tier_no=1):
    """Trả list (số bậc, kWh, tiền); chỉ gồm bậc đã sử dụng."""
    if kwh < 0:
        raise ValueError("Điện tiêu thụ phải không âm")
    if kwh == 0:
        return []
    if not tiers:
        raise ValueError("Bảng giá không đủ bậc")
    limit, price = tiers[0]
    if limit is None:
        return [(tier_no, kwh, kwh * price)]
    used = min(kwh, limit)
    return [(tier_no, used, used * price)] + breakdown(
        kwh - used, tiers[1:], tier_no + 1)


def total_bill(customers, index=0):
    """Tổng tiền bằng đệ quy chia đôi; không sửa danh sách, không slicing."""
    def subtotal(start, end):
        if start >= end:
            return 0
        if end - start == 1:
            return bill(usage(customers[start]), TIERS)
        mid = (start + end) // 2
        return subtotal(start, mid) + subtotal(mid, end)

    return subtotal(index, len(customers))


def top_user(customers, index=0):
    """Trả hộ tiêu thụ cao nhất (None nếu rỗng), ưu tiên hộ đứng trước."""
    def best(start, end):
        if start >= end:
            return None
        if end - start == 1:
            return customers[start]
        mid = (start + end) // 2
        left = best(start, mid)
        right = best(mid, end)
        # Nếu bằng nhau, nửa trái chứa hộ đứng trước.
        if usage(left) >= usage(right):
            return left
        return right

    return best(index, len(customers))


def find_customer(customers, code):
    """Tìm theo mã đã chuẩn hóa; trả hộ hoặc None."""
    normalized = code.strip().upper()

    def search(start, end):
        if start >= end:
            return None
        if end - start == 1:
            customer = customers[start]
            return customer if customer[0] == normalized else None
        mid = (start + end) // 2
        left = search(start, mid)
        return left if left is not None else search(mid, end)

    return search(0, len(customers))


def update_reading(customers, code, new_reading):
    """Ghi chỉ số mới và trả (kWh, tiền).

    ValueError: Mã khách hàng không tồn tại
    ValueError: Chỉ số mới phải là số nguyên không âm
    ValueError: Chỉ số mới không được nhỏ hơn chỉ số cũ
    Mọi lỗi đều xảy ra trước khi sửa dữ liệu.
    """
    customer = find_customer(customers, code)
    if customer is None:
        raise ValueError("Mã khách hàng không tồn tại")
    if isinstance(new_reading, str):
        try:
            new_reading = int(new_reading.strip())
        except ValueError:
            raise ValueError("Chỉ số mới phải là số nguyên không âm") from None
    if type(new_reading) is not int or new_reading < 0:
        raise ValueError("Chỉ số mới phải là số nguyên không âm")
    if new_reading < customer[2]:
        raise ValueError("Chỉ số mới không được nhỏ hơn chỉ số cũ")
    kwh = new_reading - customer[2]
    amount = bill(kwh, TIERS)
    customer[3] = new_reading
    return kwh, amount
