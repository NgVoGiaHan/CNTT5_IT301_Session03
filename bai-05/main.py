"""Chương trình menu dòng lệnh nhật ký quẹt thẻ Viettel Tower. Chạy: python main.py"""
from quet_the import make_logs, to_text, latest, add_swipe, count_card, busiest_hour, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def latest_menu(logs):
    """Chức năng 1: hỏi số lượt k (số nguyên dương), in k lượt gần nhất "<i>. <HH:MM> | <mã thẻ>"."""
    raw = input("Số lượt cần xem: ").strip()
    if not (raw.isascii() and raw.isdecimal()) or int(raw) <= 0:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return
    for index, (card, minute) in enumerate(latest(logs, int(raw)), start=1):
        print(f"{index}. {to_text(minute)} | {card}")


def add_menu(logs):
    """Chức năng 2: hỏi mã thẻ, giờ quẹt; in kết quả hoặc "Lỗi: <thông báo>"."""
    card = input("Mã thẻ: ")
    time_text = input("Giờ quẹt (HH:MM): ")
    try:
        code, minute = add_swipe(logs, card, time_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã ghi lượt {code} lúc {to_text(minute)}. Tổng {len(logs)} lượt.")


def search_menu(logs):
    """Chức năng 3, menu phụ: 1 số lượt của một thẻ, 2 giờ đông nhất."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card = input("Mã thẻ: ").strip().upper()
        digits = card[2:]
        if not (card.startswith("VT") and len(digits) == 4 and digits.isascii() and digits.isdecimal()):
            print("Lỗi: Mã thẻ phải gồm VT và 4 chữ số")
            return
        print(f"Thẻ {card} quẹt {count_card(logs, card)} lượt.")
    elif choice == "2":
        hour, total = busiest_hour(logs)
        if hour is None:
            print("Nhật ký chưa có lượt quẹt nào.")
        else:
            print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {total} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian của hai thao tác với n = 20.000, 40.000, 80.000 và tỉ lệ so với n trước đó."""
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    prev_card = None
    prev_peak = None
    for n, card_ms, peak_ms in benchmark(SIZES):
        card_text = f"{card_ms:.2f}"
        peak_text = f"{peak_ms:.2f}"
        if prev_card:
            card_text += f" (x{card_ms / prev_card:.1f})"
            peak_text += f" (x{peak_ms / prev_peak:.1f})"
        print(f"{n} | {card_text} | {peak_text}")
        prev_card, prev_peak = card_ms, peak_ms


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    logs = make_logs()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:  # hết dữ liệu nhập thì thoát êm
            break
        if choice == "1":
            latest_menu(logs)
        elif choice == "2":
            add_menu(logs)
        elif choice == "3":
            search_menu(logs)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
