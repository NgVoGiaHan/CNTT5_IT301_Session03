# Phân tích và thiết kế giải pháp — Bài 7: Hệ thống đối soát giao dịch cuối ngày của VNPAY

## 1. Phân tích Input / Output & xử lý các bẫy dữ liệu

### 1.1. Chức năng 1 — Xem tóm tắt hai sổ (`summarize_book`)
- **Input:** `system_book`, `bank_book` (mỗi sổ là list các cặp `[mã_giao_dịch, số_tiền]`).
- **Output bình thường:** In hai dòng dạng `Hệ thống: <số> giao dịch, tổng <tiền>đ` và `Ngân hàng: <số> giao dịch, tổng <tiền>đ`.
- **Trường hợp sổ rỗng (Bẫy 2):** Trả về `0 giao dịch, tổng 0đ`.

### 1.2. Chức năng 2 — Thêm giao dịch (`add_tx`)
- **Input:** Sổ đích (`1` hệ thống / `2` ngân hàng), `tx_code: str`, `amount_raw: str`.
- **Output bình thường:** Thêm `[norm_code, amount]` vào cuối sổ được chọn và báo thành công.
- **Xử lý bẫy:**
  - **Bẫy 3 (Thêm giao dịch sai):** Mã không đúng `VP` + từ 4 chữ số trở lên, mã đã tồn tại trong sổ được chọn, hoặc số tiền không phải số nguyên dương (`0`, âm, chữ, rỗng) -> từ chối thêm vào sổ và in đúng thông báo lỗi.
  - **Bẫy 5 (Menu sai):** Chọn sổ khác `1` và `2` -> in `Lựa chọn không hợp lệ.`.

### 1.3. Chức năng 3 — Đối soát (`reconcile_v1` và `reconcile_v2`)
- **Input:** `system_book`, `bank_book`.
- **Output bình thường:** Ba nhóm được sắp xếp tăng dần theo mã giao dịch: `only_system`, `only_bank`, `mismatched` (nhóm rỗng hiển thị `(không có)`).
- **Xử lý bẫy:**
  - **Bẫy 1 (Hai sổ khác thứ tự):** Vẫn đối chiếu đúng mọi mã bất kể vị trí đứng trong từng sổ.
  - **Bẫy 2 (Sổ rỗng):** Một sổ rỗng thì toàn bộ mã của sổ còn lại rơi vào nhóm "Chỉ có ở..."; cả hai rỗng thì cả ba nhóm đều `(không có)`.
  - **Bẫy 4 (Không làm đổi sổ):** Tuyệt đối không dùng `.sort()` trực tiếp trên `system_book` hay `bank_book`; dùng `sorted(...)` tạo bản sao mới để giữ nguyên thứ tự gốc phục vụ kiểm toán.
  - **Bẫy 5 (Menu sai):** Chọn giải pháp khác `1` và `2` -> in `Lựa chọn không hợp lệ.`.

### 1.4. Chức năng 4 & 5 — Đo so sánh (`benchmark`) & Thoát
- **Chức năng 4:** Chạy `timeit.timeit(..., number=1)` trên `make_big_books(n)` với `n = 1000, 2000, 4000` và in bảng thời gian (ms) kèm tỉ lệ tăng so với mốc trước.
- **Chức năng 5:** In `Đã lưu biên bản đối soát. Tạm biệt!` và kết thúc chương trình.
- **Bẫy 5 (Menu chính sai):** Nhập ngoài `1..5` -> in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

---

## 2. Luồng chương trình (Mã giả)

```text
CHƯƠNG TRÌNH CHÍNH:
    system_book, bank_book <- make_books()
    LẶP VÔ HẠN:
        IN menu chính (1..5)
        choice <- ĐỌC lựa chọn
        NẾU choice == "1":
            IN tóm tắt số giao dịch và tổng tiền của system_book và bank_book
        NGƯỢC LẠI NẾU choice == "2":
            IN menu chọn sổ (1, 2); ĐỌC sub
            NẾU sub không thuộc {"1", "2"}: IN "Lựa chọn không hợp lệ."
            NGƯỢC LẠI: ĐỌC tx_code, amount_raw -> gọi add_tx và IN kết quả
        NGƯỢC LẠI NẾU choice == "3":
            IN menu chọn giải pháp (1, 2); ĐỌC sub
            NẾU sub == "1": gọi reconcile_v1(system_book, bank_book) và IN 3 nhóm kết quả
            NGƯỢC LẠI NẾU sub == "2": gọi reconcile_v2(system_book, bank_book) và IN 3 nhóm kết quả
            NGƯỢC LẠI: IN "Lựa chọn không hợp lệ."
        NGƯỢC LẠI NẾU choice == "4":
            rows <- benchmark((1000, 2000, 4000))
            IN bảng thời gian (ms) và tỉ lệ tăng
        NGƯỢC LẠI NẾU choice == "5":
            IN "Đã lưu biên bản đối soát. Tạm biệt!"
            THOÁT vòng lặp
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."