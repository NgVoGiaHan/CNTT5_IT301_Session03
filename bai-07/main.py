from doi_soat import (
    add_tx,
    benchmark,
    format_vnd,
    make_books,
    reconcile_v1,
    reconcile_v2,
    summarize_book,
)


def print_main_menu() -> None:
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def format_reconcile_output(
    only_system: list[str],
    only_bank: list[str],
    mismatched: list[tuple[str, int, int]],
) -> list[str]:
    sys_str = ", ".join(only_system) if only_system else "(không có)"
    bank_str = ", ".join(only_bank) if only_bank else "(không có)"
    if mismatched:
        mismatch_parts = [
            f"{code} hệ thống {format_vnd(sys_amt)}, ngân hàng {format_vnd(bank_amt)}"
            for code, sys_amt, bank_amt in mismatched
        ]
        mismatch_str = "; ".join(mismatch_parts)
    else:
        mismatch_str = "(không có)"

    return [
        f"Chỉ có ở hệ thống: {sys_str}",
        f"Chỉ có ở ngân hàng: {bank_str}",
        f"Lệch số tiền: {mismatch_str}",
    ]


def format_benchmark_rows(rows: list[tuple[int, float, float]]) -> list[str]:
    lines = ["n | giải pháp 1 (ms) | giải pháp 2 (ms)"]
    prev_t1: float | None = None
    prev_t2: float | None = None
    for n, t1, t2 in rows:
        if prev_t1 is None or prev_t2 is None:
            col1 = f"{t1:.1f}"
            col2 = f"{t2:.1f}"
        else:
            r1 = (t1 / prev_t1) if prev_t1 > 0 else 0.0
            r2 = (t2 / prev_t2) if prev_t2 > 0 else 0.0
            col1 = f"{t1:.1f} (x{r1:.1f})"
            col2 = f"{t2:.1f} (x{r2:.1f})"
        lines.append(f"{n} | {col1} | {col2}")
        prev_t1, prev_t2 = t1, t2
    return lines


def run_cli() -> None:
    system_book, bank_book = make_books()
    while True:
        print_main_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            sys_cnt, sys_total = summarize_book(system_book)
            bank_cnt, bank_total = summarize_book(bank_book)
            print(f"Hệ thống: {sys_cnt} giao dịch, tổng {format_vnd(sys_total)}")
            print(f"Ngân hàng: {bank_cnt} giao dịch, tổng {format_vnd(bank_total)}")

        elif choice == "2":
            print("1. Sổ hệ thống  2. Sổ ngân hàng")
            sub = input("Chọn sổ: ").strip()
            if sub not in ("1", "2"):
                print("Lựa chọn không hợp lệ.")
            else:
                tx_code = input("Mã giao dịch: ")
                amount_raw = input("Số tiền: ")
                target_book = system_book if sub == "1" else bank_book
                _, msg = add_tx(target_book, tx_code, amount_raw)
                print(msg)

        elif choice == "3":
            print("1. Giải pháp 1  2. Giải pháp 2")
            sub = input("Chọn giải pháp: ").strip()
            if sub == "1":
                only_sys, only_bank, mismatched = reconcile_v1(system_book, bank_book)
                for line in format_reconcile_output(only_sys, only_bank, mismatched):
                    print(line)
            elif sub == "2":
                only_sys, only_bank, mismatched = reconcile_v2(system_book, bank_book)
                for line in format_reconcile_output(only_sys, only_bank, mismatched):
                    print(line)
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "4":
            rows = benchmark()
            for line in format_benchmark_rows(rows):
                print(line)

        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    run_cli()