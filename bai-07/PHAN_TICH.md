# Phân tích và thiết kế: đối soát VNPAY

Ký hiệu: `n` là số giao dịch của sổ hệ thống, `m` là số giao dịch của sao kê ngân hàng.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | không có | `Hệ thống: <số> giao dịch, tổng <tiền>đ` và `Ngân hàng: <số> giao dịch, tổng <tiền>đ` (tiền dạng `4.299.000đ`) | Sổ rỗng: `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | chọn sổ (chuỗi `1` hoặc `2`), mã giao dịch (chuỗi), số tiền (chuỗi) | `Đã thêm <mã> <tiền>đ. Sổ có <x> giao dịch.` (mã được `strip().upper()`) | Mã sai dạng: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`. Mã đã có trong sổ đó: `Lỗi: Mã <MÃ> đã có trong sổ`. Số tiền không phải số nguyên dương (`0`, `-1`, `1.5`, rỗng, chữ): `Lỗi: Số tiền phải là số nguyên dương`. Chọn sổ sai: `Lựa chọn không hợp lệ.` Sổ giữ nguyên khi có lỗi |
| 3. Đối soát | chọn giải pháp (chuỗi `1` hoặc `2`) | Ba dòng `Chỉ có ở hệ thống: ...`, `Chỉ có ở ngân hàng: ...`, `Lệch số tiền: <mã> hệ thống <tiền>đ, ngân hàng <tiền>đ`; mã xếp tăng dần | Nhóm rỗng in `(không có)`. Sổ rỗng: mọi giao dịch của sổ còn lại thuộc nhóm "chỉ có ở". Hai sổ khác thứ tự vẫn đối soát đúng. Sổ gốc không bị đổi thứ tự. Chọn giải pháp sai: `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh | không có | Bảng `n | giải pháp 1 (ms) | giải pháp 2 (ms)` với n = 1.000, 2.000, 4.000, kèm tỉ lệ so với n trước | không có |
| Menu chính | lựa chọn (chuỗi) | Chức năng 5 in `Đã lưu biên bản đối soát. Tạm biệt!` | Sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
system, bank <- make_books()
LẶP:
    IN menu chính; ĐỌC lựa chọn
    "1": IN summary của từng sổ (tiền in bằng money)
    "2": IN menu chọn sổ; ĐỌC lựa chọn phụ
         nếu không thuộc {"1","2"}: IN "Lựa chọn không hợp lệ."
         ngược lại ĐỌC mã, số tiền
             thử add_tx(sổ được chọn, mã, số tiền)
                 thành công -> IN "Đã thêm <mã> <tiền>đ. Sổ có <x> giao dịch."
                 ValueError -> IN "Lỗi: " + thông báo
    "3": IN menu giải pháp; ĐỌC lựa chọn phụ
         "1": print_result(reconcile_v1(system, bank))
         "2": print_result(reconcile_v2(system, bank))
         khác: IN "Lựa chọn không hợp lệ."
    "4": IN bảng benchmark(SIZES)
    "5": IN lời chào; THOÁT
    khác: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Hai giải pháp đối soát

Dữ liệu mẫu (xếp theo mã cho dễ nhìn):

| Mã | Hệ thống | Ngân hàng |
|---|---|---|
| VP1001 | 150.000 | 150.000 |
| VP1002 | 2.300.000 | 2.300.000 |
| VP1003 | 89.000 | 98.000 |
| VP1004 | không có | 45.000 |
| VP1005 | 560.000 | không có |
| VP1006 | 1.200.000 | 1.200.000 |

Kết quả đúng: chỉ có ở hệ thống `VP1005`; chỉ có ở ngân hàng `VP1004`; lệch `VP1003` (89.000 so với 98.000).

### Giải pháp 1

**Ý tưởng (vét cạn):** với mỗi giao dịch của hệ thống, quét tuyến tính cả sao kê ngân hàng để tìm cùng mã: không thấy thì chỉ có ở hệ thống, thấy mà khác tiền thì lệch. Sau đó quét ngược lại để tìm mã chỉ có ở ngân hàng, cuối cùng sắp xếp ba nhóm.

**Minh họa:** `VP1001` quét sao kê gặp ở vị trí thứ 2, cùng tiền; `VP1003` gặp ở vị trí thứ 3, 89.000 khác 98.000 nên ghi lệch; `VP1005` quét hết 5 giao dịch không thấy nên chỉ có ở hệ thống. Chiều ngược lại, `VP1004` quét hết sổ hệ thống không thấy nên chỉ có ở ngân hàng.

```text
CHO MỖI (mã, tiền) TRONG system:
    tìm <- sai
    CHO MỖI (mã2, tiền2) TRONG bank:
        NẾU mã == mã2: tìm <- đúng; nếu tiền khác tiền2 thì thêm vào lệch; DỪNG
    NẾU không tìm: thêm mã vào chỉ_có_ở_hệ_thống
CHO MỖI mã TRONG bank: nếu không có trong system -> thêm vào chỉ_có_ở_ngân_hàng
sắp xếp ba nhóm theo mã
```

### Giải pháp 2

**Ý tưởng (sắp xếp bản sao + hai con trỏ):** tạo bản sao hai sổ bằng `sorted(...)` (sổ gốc không đổi thứ tự) rồi cho hai con trỏ `i` (hệ thống), `j` (ngân hàng) cùng tiến: mã bằng nhau thì so tiền rồi tiến cả hai; mã hệ thống nhỏ hơn thì chỉ có ở hệ thống, tiến `i`; mã ngân hàng nhỏ hơn thì chỉ có ở ngân hàng, tiến `j`. Hết một bên thì phần còn lại của bên kia đều là "chỉ có ở". Duyệt theo mã tăng dần nên ba nhóm tự xếp đúng thứ tự.

**Minh họa trên dữ liệu mẫu:**

| Bước | `i` (hệ thống) | `j` (ngân hàng) | Quyết định |
|---|---|---|---|
| 1 | VP1001 | VP1001 | bằng nhau, cùng tiền, tiến cả hai |
| 2 | VP1002 | VP1002 | bằng nhau, cùng tiền, tiến cả hai |
| 3 | VP1003 | VP1003 | bằng nhau, 89.000 khác 98.000 nên ghi lệch, tiến cả hai |
| 4 | VP1005 | VP1004 | `VP1004` nhỏ hơn nên chỉ có ở ngân hàng, tiến `j` |
| 5 | VP1005 | VP1006 | `VP1005` nhỏ hơn nên chỉ có ở hệ thống, tiến `i` |
| 6 | VP1006 | VP1006 | bằng nhau, cùng tiền, tiến cả hai |

```text
a <- sorted(system); b <- sorted(bank)      # bản sao, sổ gốc giữ nguyên
i <- 0; j <- 0
TRONG KHI i < len(a) VÀ j < len(b):
    NẾU a[i].mã == b[j].mã: (nếu tiền khác -> lệch); i++; j++
    NGƯỢC LẠI NẾU a[i].mã < b[j].mã: a[i].mã -> chỉ_có_ở_hệ_thống; i++
    NGƯỢC LẠI: b[j].mã -> chỉ_có_ở_ngân_hàng; j++
phần còn lại của a -> chỉ_có_ở_hệ_thống; phần còn lại của b -> chỉ_có_ở_ngân_hàng
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n·m). Số đo: n gấp đôi thì thời gian tăng khoảng 4 lần (bậc hai) | O(n log n + m log m). Số đo: tăng chậm hơn nhiều, gần tuyến tính; 100.000 giao dịch mất khoảng 150 ms |
| Bộ nhớ phụ | O(1) ngoài danh sách kết quả | O(n + m) cho hai bản sao đã sắp xếp |
| Độ dễ đọc | Rất dễ: hai vòng lặp lồng nhau, đúng cách người làm tay | Khó hơn chút: phải hiểu hai con trỏ và điều kiện dừng |
| Dễ bảo trì | Ít chỗ sai nhưng chậm; dữ liệu tăng là phải viết lại | Cần cẩn thận phần "còn lại" khi một bên hết trước; thêm loại sai lệch chỉ cần sửa trong vòng duyệt |
| Phù hợp ngày sale | Không: ước lượng theo Big-O (không đo thật) cỡ vài phút với 100.000 giao dịch, quá giờ chốt sổ | Có: xử lý 100.000 giao dịch trong vài trăm mili-giây, dưới xa giới hạn 2 giây |

Phiên bản Python, máy đo: Python 3.12.3, Linux (máy đo của mình là môi trường chạy thử, bạn nên đo lại trên máy bạn). Mỗi ô là ms của **một lần gọi**, lấy từ `benchmark(SIZES)`: mỗi đợt chạy vài lần rồi chia trung bình, lặp 3 đợt và lấy đợt nhỏ nhất.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 14.9 | 0.8 |
| 2.000 | 72.5 (x4.9) | 1.0 (x1.2) |
| 4.000 | 238.1 (x3.3) | 2.2 (x2.2) |

Giải pháp 1 tăng khoảng 4 lần mỗi khi n gấp đôi, khớp với O(n·m) khi n bằng m. Giải pháp 2 chỉ mất vài mili-giây nên số đo dao động mạnh giữa các lần chạy (tỉ lệ từ khoảng x1 đến x4 qua các lần thử); vì vậy không kết luận từ một lần chạy mà dựa vào xu hướng qua nhiều mốc n và phép đo 100.000 giao dịch.

Lựa chọn và lý do: chọn **giải pháp 2** cho ngày sale. Giải pháp 1 ở n = 4.000 đã mất cỡ 250 đến 300 ms; theo Big-O, n = 100.000 là gấp 25 lần nên tốn cỡ 25² = 625 lần, tức vài phút (chỉ là ước lượng, không đo thật), quá giờ chốt sổ. Giải pháp 2 chỉ cần thêm bộ nhớ cho hai bản sao, một cái giá chấp nhận được. Giải pháp 1 vẫn hữu ích để đối chiếu kết quả khi kiểm thử vì dễ chứng minh đúng.
