import random
import timeit

HOURS_IN_DAY = 24
MINUTES_PER_HOUR = 60


def make_logs() -> list[list]:
    """Dữ liệu mẫu 8 lượt quẹt từ 07:50 đến 13:30 (giữ nguyên như file khởi đầu)."""
    return [
        ["VT1024", 470],  # 07:50
        ["VT2048", 485],  # 08:05
        ["VT1024", 510],  # 08:30
        ["VT3001", 535],  # 08:55
        ["VT4096", 615],  # 10:15
        ["VT1024", 720],  # 12:00
        ["VT3001", 725],  # 12:05
        ["VT4096", 810],  # 13:30
    ]


def make_big_logs(n: int) -> list[list]:
    """Sinh nhật ký giả lập n lượt xếp tăng dần theo thời gian (giữ nguyên nếu đã có sẵn)."""
    rng = random.Random(42)
    logs: list[list] = []
    cur = 0
    for i in range(n):
        if i % max(1, n // 1400) == 0 and cur < 1439:
            cur += 1
        card = f"VT{rng.randint(1000, 9999)}"
        logs.append([card, cur])
    return logs


def format_time(minutes: int) -> str:
    """Chuyển số phút từ 00:00 sang chuỗi HH:MM."""
    hour = minutes // MINUTES_PER_HOUR
    minute = minutes % MINUTES_PER_HOUR
    return f"{hour:02d}:{minute:02d}"


def parse_time(time_str: str) -> int | None:
    """
    Kiểm tra chuỗi giờ HH:MM (00:00..23:59) và đổi sang số phút từ 00:00.
    Trả về None nếu sai định dạng (Bẫy 1).
    """
    cleaned = time_str.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        return None
    hh_part, mm_part = cleaned[:2], cleaned[3:]
    if not (hh_part.isdigit() and mm_part.isdigit()):
        return None
    hh, mm = int(hh_part), int(mm_part)
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        return None
    return hh * MINUTES_PER_HOUR + mm


def is_valid_card(card_id: str) -> bool:
    """Kiểm tra mã thẻ chuẩn hóa có dạng VT + 4 chữ số hay không (Bẫy 3)."""
    cleaned = card_id.strip().upper()
    return len(cleaned) == 6 and cleaned.startswith("VT") and cleaned[2:].isdigit()


def get_recent_logs(logs: list[list], k: int) -> list[str]:
    """
    Chức năng 1: Lấy tối đa k lượt gần nhất (mới nhất trước) dạng '<i>. <HH:MM> | <mã thẻ>'.
    Thời gian: O(min(k, n)), Bộ nhớ phụ: O(min(k, n)).
    """
    if k <= 0 or not logs:
        return []
    count = min(k, len(logs))
    lines: list[str] = []
    for idx in range(1, count + 1):
        card, minutes = logs[-idx]
        lines.append(f"{idx}. {format_time(minutes)} | {card}")
    return lines


def add_log(logs: list[list], card_id: str, time_str: str) -> tuple[bool, str]:
    """
    Chức năng 2: Kiểm tra hợp lệ và thêm lượt quẹt mới vào cuối danh sách logs.
    Thời gian: O(1), Bộ nhớ phụ: O(1).
    """
    norm_card = card_id.strip().upper()
    if not is_valid_card(norm_card):
        return False, "Lỗi: Mã thẻ phải gồm VT và 4 chữ số"

    minutes = parse_time(time_str)
    if minutes is None:
        return False, "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"

    if logs and minutes < logs[-1][1]:
        last_time = format_time(logs[-1][1])
        return False, f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({last_time})"

    logs.append([norm_card, minutes])
    return True, f"Đã ghi: {format_time(minutes)} | {norm_card}"


def count_card_swipes(logs: list[list], card_id: str) -> int:
    """
    Chức năng 3.1: Đếm số lượt quẹt của một thẻ (không phân biệt hoa/thường).
    Thời gian: O(n), Bộ nhớ phụ: O(1).
    """
    target = card_id.strip().upper()
    total = 0
    for card, _ in logs:
        if card == target:
            total += 1
    return total


def find_peak_hour(logs: list[list]) -> tuple[int, int]:
    """
    Chức năng 3.2: Tìm khung giờ đông nhất (0..23) và số lượt; bằng nhau chọn giờ sớm hơn.
    Dùng mảng đếm cố định 24 ô -> Thời gian: O(n), Bộ nhớ phụ: O(1).
    """
    counts = [0] * HOURS_IN_DAY
    for _, minutes in logs:
        hour = minutes // MINUTES_PER_HOUR
        if 0 <= hour < HOURS_IN_DAY:
            counts[hour] += 1

    best_hour = 0
    best_count = counts[0]
    for hour in range(1, HOURS_IN_DAY):
        if counts[hour] > best_count:
            best_count = counts[hour]
            best_hour = hour
    return best_hour, best_count


def benchmark(sizes: tuple[int, ...] = (20000, 40000, 80000)) -> list[tuple[int, float, float]]:
    """
    Chức năng 4: Đo thời gian (ms) 1 lần gọi count_card_swipes và find_peak_hour
    bằng timeit trên nhật ký giả lập make_big_logs(n).
    """
    results: list[tuple[int, float, float]] = []
    for n in sizes:
        big_logs = make_big_logs(n)
        t_card_ms = timeit.timeit(lambda: count_card_swipes(big_logs, "VT1024"), number=1) * 1000
        t_peak_ms = timeit.timeit(lambda: find_peak_hour(big_logs), number=1) * 1000
        results.append((n, t_card_ms, t_peak_ms))
    return results