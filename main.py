"""Chương trình menu dòng lệnh hàng đợi thanh toán MoMo. Chạy: python main.py"""
from thanh_toan import make_queue, money, submit, process, bench_drain, memory_report

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOMO - HÀNG ĐỢI THANH TOÁN =====")
    print("1. Xem hàng đợi")
    print("2. Gửi yêu cầu")
    print("3. Xử lý yêu cầu")
    print("4. Đo ba cách cài hàng đợi")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    queue = make_queue()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        try:
            if choice == "1":
                if not queue.requests:
                    print("Không có yêu cầu đang chờ.")
                else:
                    for code, phone, amount in queue.requests:
                        print(f"{code} | {phone} | {money(amount)}")
                print(f"Đang chờ: {len(queue.requests)} yêu cầu")
            elif choice == "2":
                phone_text = input("Nhập số điện thoại (10 số, bắt đầu bằng 0): ")
                amount_text = input("Nhập số tiền (1.000 - 50.000.000): ")
                code, _, amount = submit(queue, phone_text, amount_text)
                print(f"Đã nhận {code}: {money(amount)}.")
            elif choice == "3":
                k_text = input("Nhập số yêu cầu cần xử lý: ")
                for code, _, amount in process(queue, k_text):
                    print(f"Đã xử lý {code}: {money(amount)}")
            elif choice == "4":
                for n, ms_list, ms_linked, ms_deque in bench_drain(SIZES):
                    print(f"n = {n:,}: list={ms_list:.3f} ms | LinkedQueue={ms_linked:.3f} ms | deque={ms_deque:.3f} ms")
                list_bytes, deque_bytes = memory_report(SIZES[-1])
                print(f"Bộ nhớ (n = {SIZES[-1]:,}): list = {list_bytes:,} byte | deque = {deque_bytes:,} byte")
            elif choice == "5":
                print("MoMo cảm ơn bạn!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()
