"""Đếm số cách ghép thẻ quà tặng để thanh toán trên ví MoMo."""

import sys
from functools import lru_cache


def clean_values(values):
    """List mệnh giá hợp lệ (số nguyên dương), mỗi mệnh giá một lần, xếp tăng dần."""
    ket_qua = []
    for x in values:
        if x > 0 and x not in ket_qua:
            ket_qua.append(x)
    ket_qua.sort()
    return ket_qua


def count_pay_ways_v1(amount, values):
    """Số cách ghép đúng amount (nghìn đồng) từ các mệnh giá trong values, mỗi mệnh giá dùng bao nhiêu thẻ cũng được, không kể thứ tự."""
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    coins = clean_values(values)
    if not coins:
        return 0

    # Tăng giới hạn đệ quy để tránh RecursionError khi amount lớn.
    if sys.getrecursionlimit() < 2000:
        sys.setrecursionlimit(2000)

    @lru_cache(maxsize=None)
    def tinh(chi_so, so_tien_con_lai):
        if so_tien_con_lai == 0:
            return 1
        if so_tien_con_lai < 0 or chi_so >= len(coins):
            return 0

        chon = tinh(chi_so, so_tien_con_lai - coins[chi_so])
        bo_qua = tinh(chi_so + 1, so_tien_con_lai)
        return chon + bo_qua

    return tinh(0, amount)


def count_pay_ways_v2(amount, values):
    """Cùng kết quả với count_pay_ways_v1, cài theo giải pháp thứ hai."""
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    coins = clean_values(values)
    if not coins:
        return 0

    dp = [0] * (amount + 1)
    dp[0] = 1

    for menh_gia in coins:
        for s in range(menh_gia, amount + 1):
            dp[s] += dp[s - menh_gia]

    return dp[amount]


def pay_ways_message(amount, values):
    """Thông báo cho người dùng, dùng giải pháp đã chọn."""
    if amount <= 0:
        return "Số tiền không hợp lệ."

    coins = clean_values(values)
    so_cach = count_pay_ways_v2(amount, coins)

    if so_cach == 0:
        return f"Không ghép được {amount} nghìn đồng từ các thẻ hiện có."

    danh_sach_the = ", ".join(str(x) for x in coins)
    return f"Có {so_cach} cách ghép {amount} nghìn đồng từ các thẻ {danh_sach_the}."


if __name__ == "__main__":
    print(pay_ways_message(100, [10, 20, 50]))
    print(pay_ways_message(100, [50, 20, 10, 20]))
    print(pay_ways_message(35, [10, 20]))
    print(pay_ways_message(60, [0, -10, 20, 30]))
    print(pay_ways_message(0, [10, 20]))
    print(pay_ways_message(1000, [1, 2, 5, 10, 20, 50]))
