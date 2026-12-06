"""Bộ kiểm thử độc lập, không phải kiem_tra.py của giảng viên."""
import copy
import os
import subprocess
import sys
from pathlib import Path
from tien_dien import *


def test_bill():
    expected = {0: 0, 1: 1893, 40: 75720, 50: 94650,
                51: 96606, 100: 192450, 101: 194721,
                200: 419550, 201: 422410, 230: 505350,
                300: 705550, 301: 708747, 400: 1025250,
                401: 1028552, 500: 1355450}
    original = copy.deepcopy(TIERS)
    for kwh, amount in expected.items():
        assert bill(kwh, TIERS) == amount, (kwh, bill(kwh, TIERS), amount)
    assert TIERS == original


def test_breakdown():
    original = copy.deepcopy(TIERS)
    assert breakdown(0, TIERS) == []
    assert breakdown(50, TIERS) == [(1, 50, 94650)]
    assert breakdown(51, TIERS) == [(1, 50, 94650), (2, 1, 1956)]
    assert breakdown(230, TIERS) == [(1, 50, 94650), (2, 50, 97800),
                                    (3, 100, 227100), (4, 30, 85800)]
    assert breakdown(401, TIERS)[-1] == (6, 1, 3302)
    for kwh in (0, 50, 51, 230, 400, 401, 1000):
        rows = breakdown(kwh, TIERS)
        assert sum(row[1] for row in rows) == kwh
        assert sum(row[2] for row in rows) == bill(kwh, TIERS)
    assert TIERS == original


def test_total():
    customers = make_customers()
    original = copy.deepcopy(customers)
    assert total_bill([]) == 0
    assert total_bill(customers) == 1606320
    assert total_bill(customers, 2) == 1025250
    assert customers == original
    large = [[f"PE{i}", "Hộ", 0, 50] for i in range(2000)]
    assert total_bill(large) == 2000 * 94650


def test_top():
    customers = make_customers()
    original = copy.deepcopy(customers)
    assert top_user([]) is None
    assert top_user(customers) == customers[2]
    assert customers == original
    tied = [["A", "A", 10, 60], ["B", "B", 20, 70]]
    assert top_user(tied) == tied[0]
    large = [[str(i), "Hộ", 0, 50] for i in range(2000)]
    assert top_user(large) == large[0]


def test_update():
    customers = make_customers()
    original = copy.deepcopy(customers)
    assert find_customer(customers, " pe001 ") == customers[0]
    for code, value in (("BAD", 2000), ("PE001", "abc"),
                        ("PE001", "1200.5"), ("PE001", -1),
                        ("PE001", 1199), ("PE001", True), ("PE001", 1200.5)):
        try:
            update_reading(customers, code, value)
        except ValueError:
            pass
        else:
            raise AssertionError((code, value))
        assert customers == original
    assert update_reading(customers, " pe001 ", "1251") == (51, 96606)
    assert customers[0][3] == 1251
    assert customers[1:] == original[1:]
    assert update_reading(customers, "PE001", 1200) == (0, 0)


def test_cli():
    commands = "\n".join(["1", "1", "1", "2", "pe004", "1", "2", "pe001",
                          "3", "4", "1", "2", "BAD", "2", "BAD", "2000",
                          "2", "PE001", "abc", "2", "PE001", "1199",
                          "2", "pe001", "1251", "1", "9", "9", "5", ""])
    result = subprocess.run([sys.executable, "main.py"], input=commands,
                            cwd=Path(__file__).resolve().parent,
                            capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=10)
    assert result.returncode == 0, result.stderr
    for message in ("PE001 | Nguyễn Văn Hòa | 230 kWh | 505.350đ",
                    "PE002 | Trần Thị Lan | 40 kWh | 75.720đ",
                    "PE003 | Lê Minh Tâm | 400 kWh | 1.025.250đ",
                    "PE004 | Đỗ Khánh Vy | 0 kWh | 0đ",
                    "Tháng này không dùng điện.", "Bậc 1: 50 kWh = 94.650đ",
                    "Bậc 2: 50 kWh = 97.800đ", "Bậc 3: 100 kWh = 227.100đ",
                    "Bậc 4: 30 kWh = 85.800đ", "Tổng tiền cả tổ: 1.606.320đ",
                    "Hộ dùng nhiều điện nhất: PE003", "Lỗi: Mã khách hàng không tồn tại",
                    "Lỗi: Chỉ số mới phải là số nguyên không âm",
                    "Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ",
                    "Đã ghi PE001: 51 kWh, 96.606đ.", "Lựa chọn không hợp lệ.",
                    "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.", "Tạm biệt!"):
        assert message in result.stdout, message


if __name__ == "__main__":
    tests = [test_bill, test_breakdown, test_total, test_top, test_update, test_cli]
    for test in tests:
        test()
        print(f"PASS: {test.__name__}")
    print(f"{len(tests)}/{len(tests)} nhóm kiểm thử đạt.")
