"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    message = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    cleaned = text.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError(message)
    hour_text, minute_text = cleaned[:2], cleaned[3:]
    for part in (hour_text, minute_text):
        if not (part.isascii() and part.isdecimal()):  # chặn cả chữ số kiểu Unicode
            raise ValueError(message)
    hour, minute = int(hour_text), int(minute_text)
    if hour > 23 or minute > 59:
        raise ValueError(message)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs.
    Thời gian O(min(k, n)), bộ nhớ phụ O(min(k, n))."""
    if k <= 0:
        return []
    result = []
    for offset in range(1, min(k, len(logs)) + 1):
        card, minute = logs[-offset]
        result.append([card, minute])
    return result


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)".
    Thời gian O(1), bộ nhớ phụ O(1)."""
    code = card.strip().upper()
    digits = code[2:]
    if not (code.startswith("VT") and len(digits) == 4 and digits.isascii() and digits.isdecimal()):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    minute = parse_time(time_text)
    # nhật ký xếp theo thời gian: sớm hơn lượt cuối là sai, bằng lượt cuối vẫn hợp lệ
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    entry = [code, minute]
    logs.append(entry)
    return entry


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường).
    Thời gian O(n), bộ nhớ phụ O(1)."""
    target = card.strip().upper()
    total = 0
    for code, _ in logs:
        if code == target:
            total += 1
    return total


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt.
    Thời gian O(n), bộ nhớ phụ O(1)."""
    if not logs:
        return None, 0
    counters = [0] * 24
    for _, minute in logs:
        counters[minute // 60] += 1
    best_hour = 0
    for hour in range(1, 24):
        if counters[hour] > counters[best_hour]:  # chỉ đổi khi lớn hơn hẳn: bằng nhau giữ giờ sớm hơn
            best_hour = hour
    return best_hour, counters[best_hour]


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs)).
    Mỗi đợt chạy `number` lần rồi chia trung bình; lặp 5 đợt, lấy đợt nhỏ nhất để bớt nhiễu."""
    rows = []
    for n in sizes:
        logs = make_big_logs(n)
        card_ms = min(timeit.repeat(lambda: count_card(logs, "VT1000"), number=number, repeat=5)) / number * 1000
        peak_ms = min(timeit.repeat(lambda: busiest_hour(logs), number=number, repeat=5)) / number * 1000
        rows.append((n, card_ms, peak_ms))
    return rows
