# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các lượt gần nhất | `k` (chuỗi, đổi sang số nguyên dương) | `k` lượt mới nhất trước, dạng `<i>. <HH:MM> | <mã thẻ>`; `k` lớn hơn số lượt thì in tất cả | `k` không phải số nguyên dương: `Lỗi: Số lượt phải là số nguyên dương` |
| 2. Ghi lượt quẹt mới | mã thẻ (chuỗi), giờ `HH:MM` (chuỗi) | `Đã ghi lượt <mã> lúc <HH:MM>. Tổng <n> lượt.` (mã được `strip().upper()`) | Giờ sai (`7:05`, `24:00`, `08:60`, `08-30`): `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`. Giờ sớm hơn lượt cuối: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)` (bằng giờ lượt cuối vẫn hợp lệ). Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Nhật ký không đổi khi có lỗi |
| 3.1 Số lượt của một thẻ | mã thẻ (chuỗi) | `Thẻ <MÃ> quẹt <x> lượt.` (không phân biệt hoa thường) | Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số` |
| 3.2 Giờ đông nhất | không có | `Giờ đông nhất: HH:00-HH:59 với <x> lượt.` (bằng nhau lấy giờ sớm hơn) | Nhật ký rỗng: hàm trả `(None, 0)`, chương trình in `Nhật ký chưa có lượt quẹt nào.` |
| 4. Đo hiệu năng | không có | Bảng `n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)` với n = 20000, 40000, 80000, kèm tỉ lệ so với n trước | không có |
| Menu chính, menu phụ | lựa chọn (chuỗi) | Chức năng 5 in `Đã lưu nhật ký. Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

```text
logs <- make_logs()
LẶP:
    IN menu chính; ĐỌC lựa chọn
    "1": ĐỌC k; nếu k không là số nguyên dương -> IN lỗi
         ngược lại IN từng dòng của latest(logs, k)
    "2": ĐỌC mã thẻ, giờ
         thử add_swipe(logs, mã, giờ)
             thành công -> IN "Đã ghi lượt ... Tổng ... lượt."
             ValueError -> IN "Lỗi: " + thông báo (nhật ký giữ nguyên)
    "3": IN menu phụ; ĐỌC lựa chọn phụ
         "1": kiểm tra mã thẻ -> IN count_card(...) (sai mã -> IN lỗi)
         "2": IN busiest_hour(logs)
         khác: IN "Lựa chọn không hợp lệ."
    "4": IN bảng benchmark(SIZES)
    "5": IN lời chào; THOÁT
    khác: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Big-O

Ký hiệu: `n` là số lượt trong nhật ký, `k` là số lượt cần xem.

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt gần nhất (`latest`) | O(min(k, n)) | O(min(k, n)) | Đọc từ cuối về, chỉ lấy `min(k, n)` phần tử chứ không duyệt cả nhật ký; list kết quả dài `min(k, n)` |
| Ghi một lượt (`add_swipe`) | O(1) | O(1) | Chỉ so với lượt cuối `logs[-1]` rồi `append` |
| Đếm lượt theo thẻ (`count_card`) | O(n) | O(1) | Duyệt hết nhật ký một lần, chỉ giữ một biến đếm |
| Giờ đông nhất (`busiest_hour`) | O(n) | O(1) | Duyệt một lượt để đếm vào list 24 bộ đếm cố định, rồi duyệt 24 giờ; số bộ đếm không phụ thuộc n |

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: Python 3.12.3, Linux (máy đo của mình là môi trường chạy thử, bạn nên đo lại trên máy bạn). Mỗi ô là ms của **một lần gọi**, lấy từ `benchmark(SIZES)`: mỗi đợt chạy 10 lần rồi chia trung bình, lặp 5 đợt và lấy đợt nhỏ nhất.

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 0.26 | 0.58 |
| 40.000 | 0.53 (x2.0) | 1.20 (x2.1) |
| 80.000 | 1.06 (x2.0) | 2.43 (x2.0) |

Nhận xét: n gấp đôi thì thời gian của cả hai thao tác tăng khoảng 2 lần, khớp với O(n): số phép so sánh hoặc cộng tỉ lệ thẳng với n. `busiest_hour` chậm hơn `count_card` cỡ 2 lần vì mỗi lượt phải chia lấy phần nguyên rồi cộng vào bộ đếm, còn `count_card` chỉ so sánh chuỗi; cả hai vẫn cùng bậc O(n).

Vì sao không kết luận từ một lần chạy: mỗi lần đo chỉ cỡ vài phần mười đến vài mili-giây nên rất dễ lệch do bộ nhớ đệm CPU, tiến trình khác đang chạy hoặc lần chạy đầu phải khởi động (khi thử với một lần đo, có lúc tỉ lệ nhảy từ x1.0 đến x3.4 dù code không đổi). Vì vậy phải đo nhiều lần, lấy trung bình trong mỗi đợt và nhỏ nhất giữa các đợt, rồi chỉ kết luận khi xu hướng lặp lại ở nhiều mốc n.

Kết luận cho trưởng bộ phận: nhật ký dài gấp đôi thì thời gian tra cứu tăng khoảng gấp đôi (tăng tuyến tính, không bùng nổ). Với hàng chục nghìn lượt mỗi ngày, mỗi lần tra cứu chỉ vài mili-giây nên chưa cần nâng cấp máy chủ vì lý do tra cứu.
