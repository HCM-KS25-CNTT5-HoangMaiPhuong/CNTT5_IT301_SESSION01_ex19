"""Nghiên cứu mở rộng: so sánh duplicate_codes dùng sắp xếp bản sao với collections.Counter."""

from collections import Counter
import platform
import random
import sys
import timeit

from cskh import duplicate_codes


def duplicate_codes_counter(orders):
    """Tìm các mã đơn xuất hiện >= 2 lần bằng Counter (giữ thứ tự xuất hiện đầu tiên)."""
    counts = Counter(order["code"] for order in orders)
    return [code for code, freq in counts.items() if freq >= 2]


def duplicate_codes_counter_sorted(orders):
    """Tìm các mã đơn xuất hiện >= 2 lần bằng Counter, có sắp xếp tăng dần."""
    counts = Counter(order["code"] for order in orders)
    return sorted(code for code, freq in counts.items() if freq >= 2)


def benchmark(label, orders, repeat=5):
    """Đo thời gian trung bình (và nhỏ nhất) qua `repeat` lần chạy bằng timeit."""
    t_sort = timeit.repeat(lambda: duplicate_codes(orders), number=1, repeat=repeat)
    t_cnt = timeit.repeat(lambda: duplicate_codes_counter(orders), number=1, repeat=repeat)
    t_cnt_sorted = timeit.repeat(
        lambda: duplicate_codes_counter_sorted(orders), number=1, repeat=repeat
    )

    assert duplicate_codes(orders) == duplicate_codes_counter_sorted(orders)

    print(f"=== {label} (n = {len(orders):,}, đo {repeat} lần, number=1) ===")
    print(f"  Sắp xếp bản sao        : TB = {sum(t_sort)/repeat:.4f}s | min = {min(t_sort):.4f}s")
    print(f"  Counter (chưa sắp xếp) : TB = {sum(t_cnt)/repeat:.4f}s | min = {min(t_cnt):.4f}s")
    print(
        f"  Counter + sorted()     : TB = {sum(t_cnt_sorted)/repeat:.4f}s | min = {min(t_cnt_sorted):.4f}s"
    )
    print()


if __name__ == "__main__":
    print(f"Python  : {sys.version.split()[0]}")
    print(f"OS      : {platform.platform()}")
    print(f"CPU     : {platform.processor() or platform.machine()}")
    print()

    # 1. Kiểm chứng thứ tự kết quả khi dùng Counter
    sample = [
        {"code": "DH300", "buyer": "a", "status": "Đã giao"},
        {"code": "DH100", "buyer": "b", "status": "Đã giao"},
        {"code": "DH300", "buyer": "a", "status": "Đã giao"},
        {"code": "DH200", "buyer": "c", "status": "Đã giao"},
        {"code": "DH100", "buyer": "b", "status": "Đã giao"},
    ]
    print("Kiểm tra thứ tự kết quả trên mẫu nhỏ [DH300, DH100, DH300, DH200, DH100]:")
    print("  duplicate_codes (sắp xếp)       :", duplicate_codes(sample))
    print("  duplicate_codes_counter         :", duplicate_codes_counter(sample))
    print("  duplicate_codes_counter_sorted  :", duplicate_codes_counter_sorted(sample))
    print()

    # 2. Bộ dữ liệu 200.000 đơn giống kiem_tra.py (có 50.000 mã trùng, 2 dãy tăng dần)
    orders_ordered = [
        {"code": f"DH{i % 150000:06d}", "buyer": "k", "status": "Đã giao"}
        for i in range(200_000)
    ]
    benchmark("200.000 đơn giống kiem_tra.py (theo thứ tự từng đợt)", orders_ordered)

    # 3. Bộ dữ liệu 200.000 đơn đã xáo trộn ngẫu nhiên (trường hợp thực tế tổng quát)
    orders_shuffled = list(orders_ordered)
    random.Random(42).shuffle(orders_shuffled)
    benchmark("200.000 đơn xáo trộn ngẫu nhiên (trường hợp tổng quát)", orders_shuffled)
