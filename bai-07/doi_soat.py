"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()
    digits = code[2:]
    if not (code.startswith("VP") and len(digits) >= 4 and digits.isascii() and digits.isdecimal()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for existing_code, _ in book:
        if existing_code == code:
            raise ValueError(f"Mã {code} đã có trong sổ")
    amount_clean = str(amount_text).strip()
    if not (amount_clean.isascii() and amount_clean.isdecimal()) or int(amount_clean) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    entry = [code, int(amount_clean)]
    book.append(entry)
    return entry


def summary(book):
    """(số giao dịch, tổng tiền). Thời gian O(n), bộ nhớ phụ O(1)."""
    total = 0
    for _, amount in book:
        total += amount
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank.
    Vét cạn: mỗi giao dịch quét tuyến tính cả sổ kia. Thời gian O(n*m), bộ nhớ phụ O(1) ngoài kết quả."""
    only_system = []
    only_bank = []
    mismatched = []
    for code, amount in system:
        found = False
        for bank_code, bank_amount in bank:
            if bank_code == code:
                found = True
                if bank_amount != amount:
                    mismatched.append((code, amount, bank_amount))
                break
        if not found:
            only_system.append(code)
    for code, _ in bank:
        found = False
        for system_code, _ in system:
            if system_code == code:
                found = True
                break
        if not found:
            only_bank.append(code)
    only_system.sort()
    only_bank.sort()
    mismatched.sort()
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn.
    Sắp xếp BẢN SAO hai sổ theo mã rồi duyệt hai con trỏ một lượt.
    Thời gian O(n log n + m log m), bộ nhớ phụ O(n + m)."""
    sorted_system = sorted(system)  # sorted tạo list mới nên hai sổ gốc không bị đổi thứ tự
    sorted_bank = sorted(bank)
    only_system = []
    only_bank = []
    mismatched = []
    i = 0
    j = 0
    while i < len(sorted_system) and j < len(sorted_bank):
        system_code, system_amount = sorted_system[i]
        bank_code, bank_amount = sorted_bank[j]
        if system_code == bank_code:
            if system_amount != bank_amount:
                mismatched.append((system_code, system_amount, bank_amount))
            i += 1
            j += 1
        elif system_code < bank_code:
            only_system.append(system_code)
            i += 1
        else:
            only_bank.append(bank_code)
            j += 1
    while i < len(sorted_system):
        only_system.append(sorted_system[i][0])
        i += 1
    while j < len(sorted_bank):
        only_bank.append(sorted_bank[j][0])
        j += 1
    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2).
    Mỗi đợt chạy `number` lần rồi chia trung bình; lặp 3 đợt, lấy đợt nhỏ nhất để bớt nhiễu."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        v1_ms = min(timeit.repeat(lambda: reconcile_v1(system, bank), number=number, repeat=3)) / number * 1000
        v2_ms = min(timeit.repeat(lambda: reconcile_v2(system, bank), number=number, repeat=3)) / number * 1000
        rows.append((n, v1_ms, v2_ms))
    return rows
