"""Giao diện dòng lệnh EVN; nghiệp vụ nằm trong tien_dien.py."""
from tien_dien import (TIERS, make_customers, money, usage, bill, breakdown,
                       total_bill, top_user, find_customer, update_reading)

MENU = """===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====
1. Xem tiền điện
2. Ghi chỉ số mới
3. Tổng tiền cả tổ
4. Hộ dùng nhiều điện nhất
5. Thoát"""


def customer_line(customer):
    code, name, _, _ = customer
    kwh = usage(customer)
    return f"{code} | {name} | {kwh} kWh | {money(bill(kwh, TIERS))}"


def show_bills(customers):
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        for customer in customers:  # Vòng lặp chỉ để in giao diện.
            print(customer_line(customer))
    elif choice == "2":
        code = input("Mã khách hàng: ")
        customer = find_customer(customers, code)
        if customer is None:
            raise ValueError("Mã khách hàng không tồn tại")
        rows = breakdown(usage(customer), TIERS)
        if not rows:
            print("Tháng này không dùng điện.")
        else:
            for tier_no, kwh, amount in rows:
                print(f"Bậc {tier_no}: {kwh} kWh = {money(amount)}")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    customers = make_customers()
    while True:
        try:
            print(MENU)
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_bills(customers)
            elif choice == "2":
                code = input("Mã khách hàng: ").strip().upper()
                new_reading = input("Chỉ số mới: ")
                kwh, amount = update_reading(customers, code, new_reading)
                print(f"Đã ghi {code}: {kwh} kWh, {money(amount)}.")
            elif choice == "3":
                print(f"Tổng tiền cả tổ: {money(total_bill(customers))}")
            elif choice == "4":
                customer = top_user(customers)
                if customer is None:
                    print("Chưa có hộ nào.")
                else:
                    print(f"Hộ dùng nhiều điện nhất: {customer_line(customer)}")
            elif choice == "5":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except RecursionError:
            print("Lỗi: Dữ liệu vượt giới hạn đệ quy.")
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break
        print()


if __name__ == "__main__":
    main()
