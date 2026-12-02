import random
import timeit


def make_books() -> tuple[list[list], list[list]]:
    """Dữ liệu mẫu hai sổ, mỗi sổ 5 giao dịch (giữ nguyên như file khởi đầu)."""
    system_book = [
        ["VP1001", 1200000],
        ["VP1002", 850000],
        ["VP1003", 89000],
        ["VP1005", 1500000],
        ["VP1006", 660000],
    ]
    bank_book = [
        ["VP1006", 660000],
        ["VP1003", 98000],
        ["VP1001", 1200000],
        ["VP1004", 985000],
        ["VP1002", 850000],
    ]
    return system_book, bank_book


def make_big_books(n: int) -> tuple[list[list], list[list]]:
    """Sinh hai sổ giả lập gồm n giao dịch mỗi sổ (giữ nguyên nếu đã có sẵn)."""
    rng = random.Random(42)
    sys_book = [[f"VP{100000 + i}", (i % 50 + 1) * 10000] for i in range(n)]
    bank_book = [[tx[0], tx[1]] for tx in sys_book]
    rng.shuffle(bank_book)
    if n >= 3:
        sys_book[0][0] = "VP999998"
        bank_book[0][0] = "VP999999"
        bank_book[1][1] += 5000
    return sys_book, bank_book


def format_vnd(amount: int) -> str:
    """Định dạng số nguyên thành chuỗi tiền tệ ngăn cách dấu chấm, vd: 4299000 -> '4.299.000đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def summarize_book(book: list[list]) -> tuple[int, int]:
    """Chức năng 1: Trả về (số giao dịch, tổng tiền) của một sổ trong O(n)."""
    total_amount = 0
    for _, amount in book:
        total_amount += amount
    return len(book), total_amount


def is_valid_tx_code(tx_code: str) -> bool:
    """Kiểm tra mã giao dịch có dạng VP + từ 4 chữ số trở lên (Bẫy 3)."""
    cleaned = tx_code.strip().upper()
    return len(cleaned) >= 6 and cleaned.startswith("VP") and cleaned[2:].isdigit()


def add_tx(book: list[list], tx_code: str, amount_raw: str | int) -> tuple[bool, str]:
    """
    Chức năng 2: Thêm giao dịch mới vào một sổ.
    Kiểm tra: mã hợp lệ, mã chưa trùng trong sổ, số tiền là số nguyên dương (Bẫy 3).
    """
    norm_code = tx_code.strip().upper()
    if not is_valid_tx_code(norm_code):
        return False, "Lỗi: Mã giao dịch phải gồm VP và từ 4 chữ số trở lên."

    for existing_code, _ in book:
        if existing_code == norm_code:
            return False, f"Lỗi: Mã giao dịch {norm_code} đã tồn tại trong sổ."

    if isinstance(amount_raw, bool):
        return False, "Lỗi: Số tiền phải là số nguyên dương."
    if isinstance(amount_raw, int):
        amount = amount_raw
    else:
        cleaned_amt = str(amount_raw).strip()
        if not cleaned_amt.isdigit():
            return False, "Lỗi: Số tiền phải là số nguyên dương."
        amount = int(cleaned_amt)

    if amount <= 0:
        return False, "Lỗi: Số tiền phải là số nguyên dương."

    book.append([norm_code, amount])
    return True, f"Đã thêm giao dịch {norm_code}: {format_vnd(amount)}"


def reconcile_v1(
    system_book: list[list], bank_book: list[list]
) -> tuple[list[str], list[str], list[tuple[str, int, int]]]:
    """
    Giải pháp 1 (Vét cạn O(n * m) thời gian, O(1) bộ nhớ phụ ngoài kết quả):
    Với mỗi giao dịch ở sổ này, quét tuyến tính toàn bộ sổ kia để đối chiếu.
    Không dùng dict/set/collections và không làm đổi hai sổ đầu vào.
    """
    only_system: list[str] = []
    only_bank: list[str] = []
    mismatched: list[tuple[str, int, int]] = []

    for sys_code, sys_amt in system_book:
        found = False
        for bank_code, bank_amt in bank_book:
            if sys_code == bank_code:
                found = True
                if sys_amt != bank_amt:
                    mismatched.append((sys_code, sys_amt, bank_amt))
                break
        if not found:
            only_system.append(sys_code)

    for bank_code, _ in bank_book:
        found = False
        for sys_code, _ in system_book:
            if bank_code == sys_code:
                found = True
                break
        if not found:
            only_bank.append(bank_code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return only_system, only_bank, mismatched


def reconcile_v2(
    system_book: list[list], bank_book: list[list]
) -> tuple[list[str], list[str], list[tuple[str, int, int]]]:
    """
    Giải pháp 2 (Sắp xếp bản sao + Hai con trỏ O(n log n + m log m) thời gian, O(n + m) bộ nhớ phụ):
    Tạo bản sao đã sắp xếp theo mã giao dịch để giữ nguyên hai sổ gốc (Bẫy 4),
    sau đó dùng hai con trỏ i, j duyệt song song một lượt. Không dùng dict/set/collections.
    """
    sorted_sys = sorted(system_book, key=lambda item: item[0])
    sorted_bank = sorted(bank_book, key=lambda item: item[0])

    only_system: list[str] = []
    only_bank: list[str] = []
    mismatched: list[tuple[str, int, int]] = []

    i = 0
    j = 0
    len_sys = len(sorted_sys)
    len_bank = len(sorted_bank)

    while i < len_sys and j < len_bank:
        sys_code, sys_amt = sorted_sys[i]
        bank_code, bank_amt = sorted_bank[j]

        if sys_code == bank_code:
            if sys_amt != bank_amt:
                mismatched.append((sys_code, sys_amt, bank_amt))
            i += 1
            j += 1
        elif sys_code < bank_code:
            only_system.append(sys_code)
            i += 1
        else:
            only_bank.append(bank_code)
            j += 1

    while i < len_sys:
        only_system.append(sorted_sys[i][0])
        i += 1

    while j < len_bank:
        only_bank.append(sorted_bank[j][0])
        j += 1

    return only_system, only_bank, mismatched


def benchmark(sizes: tuple[int, ...] = (1000, 2000, 4000)) -> list[tuple[int, float, float]]:
    """
    Chức năng 4: Đo thời gian (ms) 1 lần gọi reconcile_v1 và reconcile_v2 bằng timeit
    trên hai sổ giả lập make_big_books(n).
    """
    results: list[tuple[int, float, float]] = []
    for n in sizes:
        sys_book, bank_book = make_big_books(n)
        t1_ms = timeit.timeit(lambda: reconcile_v1(sys_book, bank_book), number=1) * 1000
        t2_ms = timeit.timeit(lambda: reconcile_v2(sys_book, bank_book), number=1) * 1000
        results.append((n, t1_ms, t2_ms))
    return results