from quet_the import (
    add_log,
    benchmark,
    count_card_swipes,
    find_peak_hour,
    get_recent_logs,
    is_valid_card,
    make_logs,
)


def print_main_menu() -> None:
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def parse_positive_int(raw: str) -> int | None:
    cleaned = raw.strip()
    if not cleaned.isdigit():
        return None
    val = int(cleaned)
    return val if val > 0 else None


def format_benchmark_table(rows: list[tuple[int, float, float]]) -> list[str]:
    lines = ["n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)"]
    prev_card: float | None = None
    prev_peak: float | None = None
    for n, t_card, t_peak in rows:
        if prev_card is None or prev_peak is None:
            card_str = f"{t_card:.2f}"
            peak_str = f"{t_peak:.2f}"
        else:
            ratio_card = (t_card / prev_card) if prev_card > 0 else 0.0
            ratio_peak = (t_peak / prev_peak) if prev_peak > 0 else 0.0
            card_str = f"{t_card:.2f} (x{ratio_card:.1f})"
            peak_str = f"{t_peak:.2f} (x{ratio_peak:.1f})"
        lines.append(f"{n} | {card_str} | {peak_str}")
        prev_card, prev_peak = t_card, t_peak
    return lines


def run_cli() -> None:
    logs = make_logs()
    while True:
        print_main_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            raw_k = input("Số lượt cần xem: ")
            k = parse_positive_int(raw_k)
            if k is None:
                print("Lỗi: Số lượt phải là số nguyên dương")
            else:
                for line in get_recent_logs(logs, k):
                    print(line)

        elif choice == "2":
            card_id = input("Mã thẻ: ")
            time_str = input("Giờ quẹt (HH:MM): ")
            _, message = add_log(logs, card_id, time_str)
            print(message)

        elif choice == "3":
            print("1. Số lượt của một thẻ  2. Giờ đông nhất")
            sub_choice = input("Chọn tra cứu: ").strip()
            if sub_choice == "1":
                raw_card = input("Mã thẻ: ")
                if not is_valid_card(raw_card):
                    print("Lỗi: Mã thẻ phải gồm VT và 4 chữ số")
                else:
                    norm_card = raw_card.strip().upper()
                    total = count_card_swipes(logs, norm_card)
                    print(f"Thẻ {norm_card} quẹt {total} lượt.")
            elif sub_choice == "2":
                peak_hour, peak_count = find_peak_hour(logs)
                print(f"Giờ đông nhất: {peak_hour:02d}:00-{peak_hour:02d}:59 với {peak_count} lượt.")
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "4":
            rows = benchmark()
            for line in format_benchmark_table(rows):
                print(line)

        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    run_cli()