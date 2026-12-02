# Phân tích và thiết kế giải pháp — Bài 5: Hệ thống nhật ký quẹt thẻ ra vào tòa nhà Viettel Tower

## 1. Phân tích Input / Output & xử lý các bẫy dữ liệu

### 1.1. Chức năng 1 — Xem các lượt quẹt gần nhất (`get_recent_logs`)
- **Input:** Danh sách `logs` (xếp tăng dần theo thời gian) và số nguyên dương `k`.
- **Output bình thường:** Danh sách `min(k, n)` chuỗi định dạng `<i>. <HH:MM> | <mã thẻ>` theo thứ tự mới nhất trước.
- **Bẫy 3 (`k` sai hoặc `k > n`):**
  - `k` không phải số nguyên dương (`0`, `-2`, `"abc"`, `""`): in `"Lỗi: Số lượt phải là số nguyên dương"` và quay lại menu chính.
  - `k > len(logs)`: in toàn bộ `len(logs)` lượt hiện có mà không gây lỗi chỉ số.

### 1.2. Chức năng 2 — Ghi lượt quẹt mới (`add_log`)
- **Input:** `card_id: str`, `time_str: str` (`HH:MM`).
- **Output bình thường:** Thêm `[norm_card, minutes]` vào cuối `logs` và thông báo thành công.
- **Bẫy 1 (Giờ sai):** `"7:05"`, `"24:00"`, `"08:60"`, `"08-30"` -> không thêm vào `logs`, in `"Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"`.
- **Bẫy 2 (Giờ lùi):** Nếu `logs` không rỗng và `minutes < logs[-1][1]` -> không thêm vào `logs`, in `"Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"`. Trường hợp `minutes == logs[-1][1]` vẫn hợp lệ.
- **Bẫy 3 (Mã thẻ sai):** Không đúng dạng `VT` (không phân biệt hoa/thường) + 4 chữ số -> in `"Lỗi: Mã thẻ phải gồm VT và 4 chữ số"`.

### 1.3. Chức năng 3 — Tra cứu (`count_card_swipes` & `find_peak_hour`)
- **Menu phụ `1` (Số lượt của một thẻ):**
  - Chuẩn hóa `card_id` bằng `.strip().upper()`; nếu sai định dạng báo `"Lỗi: Mã thẻ phải gồm VT và 4 chữ số"`.
  - Đếm số phần tử trong `logs` khớp mã thẻ và in `"Thẻ <MÃ_THẺ> quẹt <X> lượt."`.
- **Menu phụ `2` (Giờ đông nhất):**
  - Dùng mảng đếm cố định `counts` gồm `24` phần tử (`0..23`), duyệt từ `0` đến `23` và chỉ cập nhật khi `counts[h] > best_count` để ưu tiên khung giờ sớm hơn khi bằng nhau.
  - In `"Giờ đông nhất: HH:00-HH:59 với X lượt."`.
- **Bẫy 4 (Dữ liệu lớn `n = 200.000`):** Cả hai thao tác đều chạy trong một lượt duyệt $O(n)$ với bộ nhớ phụ $O(1)$, hoàn thành trong vài mili-giây (dưới 3 giây).
- **Bẫy 5 (Menu sai):** Nhập khác `"1"` và `"2"` ở menu phụ -> in `"Lựa chọn không hợp lệ."`.

### 1.4. Chức năng 4 & 5 — Đo hiệu năng (`benchmark`) & Thoát
- **Chức năng 4:** Gọi `timeit.timeit(..., number=1)` trên `make_big_logs(n)` với `n = 20000, 40000, 80000`, tính tỉ lệ so với mốc liền trước và in bảng kết quả.
- **Chức năng 5:** In `"Đã lưu nhật ký. Tạm biệt!"` và thoát vòng lặp chính.
- **Bẫy 5 (Menu chính sai):** Nhập ngoài `1..5` -> in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."`.

---

## 2. Luồng chương trình (Mã giả)

```text
CHƯƠNG TRÌNH CHÍNH:
    logs <- make_logs()
    LẶP VÔ HẠN:
        IN menu chính (1..5)
        choice <- ĐỌC lựa chọn người dùng
        NẾU choice == "1":
            ĐỌC k; kiểm tra số nguyên dương -> gọi get_recent_logs(logs, k) và in từng dòng
        NGƯỢC LẠI NẾU choice == "2":
            ĐỌC card_id, time_str -> gọi add_log(logs, card_id, time_str) và in thông báo
        NGƯỢC LẠI NẾU choice == "3":
            IN menu phụ (1, 2); ĐỌC sub_choice
            NẾU sub_choice == "1": kiểm tra mã thẻ -> gọi count_card_swipes và in kết quả
            NGƯỢC LẠI NẾU sub_choice == "2": gọi find_peak_hour và in khung giờ đông nhất
            NGƯỢC LẠI: IN "Lựa chọn không hợp lệ."
        NGƯỢC LẠI NẾU choice == "4":
            rows <- benchmark((20000, 40000, 80000))
            IN bảng thời gian (ms) và hệ số tăng so với mốc trước
        NGƯỢC LẠI NẾU choice == "5":
            IN "Đã lưu nhật ký. Tạm biệt!"
            THOÁT vòng lặp
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."