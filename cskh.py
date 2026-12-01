"""Công cụ tra cứu bằng dòng lệnh cho bộ phận chăm sóc khách hàng của Shopee."""


def find_order(orders, code):
    """Trả về (vị trí tính từ 1 của đơn có mã code, số đơn đã xét); không có thì (None, số đơn đã xét) (xem đề, mục 2.1)."""
    checked = 0
    for index, order in enumerate(orders, start=1):
        checked += 1
        if order["code"] == code:
            return index, checked
    return None, checked


def count_status(orders, status):
    """Trả về số đơn có trạng thái status, không phân biệt hoa thường (xem đề, mục 2.1)."""
    target = status.lower()
    count = 0
    for order in orders:
        if order["status"].lower() == target:
            count += 1
    return count


def orders_of(orders, buyer):
    """Trả về list mã đơn của khách buyer, theo thứ tự trong orders (xem đề, mục 2.1)."""
    result = []
    for order in orders:
        if order["buyer"] == buyer:
            result.append(order["code"])
    return result


def duplicate_codes(orders):
    """Trả về list các mã đơn xuất hiện từ hai lần trở lên, xếp tăng dần, mỗi mã một lần (xem đề, mục 2.1)."""
    if len(orders) < 2:
        return []
    codes = [order["code"] for order in orders]
    codes.sort()
    duplicates = []
    for i in range(1, len(codes)):
        if codes[i] == codes[i - 1]:
            if not duplicates or duplicates[-1] != codes[i]:
                duplicates.append(codes[i])
    return duplicates


def handle(orders, line):
    """Xử lý một dòng lệnh, trả về thông báo (xem đề, mục 2.2 và 3)."""
    parts = line.split()
    if not parts:
        return "Chưa nhập lệnh."

    cmd = parts[0].upper()

    if cmd == "TIM":
        if len(parts) < 2:
            return "Thiếu thông tin. Cú pháp: TIM <mã đơn>"
        code = parts[1].upper()
        pos, checked = find_order(orders, code)
        if pos is None:
            return f"Không tìm thấy {code} (đã xét {checked} đơn)."
        status = orders[pos - 1]["status"]
        return f"Đơn {code}: {status} (vị trí {pos}, đã xét {checked} đơn)."

    if cmd == "DEM":
        if len(parts) < 2:
            return "Thiếu thông tin. Cú pháp: DEM <trạng thái>"
        status = " ".join(parts[1:])
        count = count_status(orders, status)
        return f'Có {count} đơn "{status}".'

    if cmd == "KHACH":
        if len(parts) < 2:
            return "Thiếu thông tin. Cú pháp: KHACH <mã khách>"
        buyer = parts[1].lower()
        codes = orders_of(orders, buyer)
        if not codes:
            return f"Khách {buyer} chưa có đơn."
        return f"Khách {buyer} có {len(codes)} đơn: {', '.join(codes)}."

    if cmd == "TRUNG":
        codes = duplicate_codes(orders)
        if not codes:
            return "Không có mã đơn trùng."
        return f"Có {len(codes)} mã đơn trùng: {', '.join(codes)}."

    return f"Lệnh không hợp lệ: {cmd}"


if __name__ == "__main__":
    orders = [
        {"code": "DH1001", "buyer": "an.nguyen", "status": "Đang giao"},
        {"code": "DH1002", "buyer": "binh.tran", "status": "Đã giao"},
        {"code": "DH1003", "buyer": "an.nguyen", "status": "Chờ lấy hàng"},
        {"code": "DH1004", "buyer": "chi.le", "status": "Đang giao"},
        {"code": "DH1002", "buyer": "binh.tran", "status": "Đã giao"},
        {"code": "DH1005", "buyer": "an.nguyen", "status": "Đã hủy"},
    ]
    for line in ["TIM dh1004", "TIM DH9999", "  dem   đang giao ", "KHACH An.Nguyen", "KHACH dung.pham",
                 "TRUNG", "TIM", "XOA DH1001", ""]:
        print(">", line)
        print(handle(orders, line))
