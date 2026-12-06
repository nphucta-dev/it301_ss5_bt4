# PHÂN TÍCH VÀ THIẾT KẾ — EVN NEIGHBORHOOD BILLING CLI

## 1. Bối cảnh và dữ liệu

Mỗi hộ được lưu dưới dạng list `[mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới]`. Điện tiêu thụ bằng chỉ số mới trừ chỉ số cũ (kWh). Hai chỉ số là số nguyên không âm và chỉ số mới không nhỏ hơn chỉ số cũ. Mã nhập được chuẩn hóa bằng `strip().upper()`.

Bảng giá cố định theo đề, chưa có VAT:

| Bậc | Sản lượng lũy tiến | Số kWh tối đa trong bậc | Đơn giá (đ/kWh) |
|---|---|---:|---:|
| 1 | 1–50 | 50 | 1.893 |
| 2 | 51–100 | 50 | 1.956 |
| 3 | 101–200 | 100 | 2.271 |
| 4 | 201–300 | 100 | 2.860 |
| 5 | 301–400 | 100 | 3.197 |
| 6 | Trên 400 | Không giới hạn (`None`) | 3.302 |

Dữ liệu mẫu (chỉ số tuyệt đối được giả định vì đề không cung cấp file khung):

| Mã | Chủ hộ | Cũ | Mới | kWh | Tiền (đ) |
|---|---|---:|---:|---:|---:|
| PE001 | Nguyễn Văn Hòa | 1200 | 1430 | 230 | 505.350 |
| PE002 | Trần Thị Lan | 800 | 840 | 40 | 75.720 |
| PE003 | Lê Minh Tâm | 2000 | 2400 | 400 | 1.025.250 |
| PE004 | Đỗ Khánh Vy | 500 | 500 | 0 | 0 |

Tổng: 1.606.320đ. Hộ dùng nhiều nhất: PE003 (400 kWh).

## 2. Input/Output và các trường hợp biên

| Chức năng | Input | Output bình thường | Bẫy và xử lý |
|---|---|---|---|
| 1.1 Xem tất cả | Menu chính 1, menu phụ 1 | Mỗi hộ in `mã \| tên \| kWh kWh \| tiền` | Hộ dùng 0 kWh in 0đ; danh sách rỗng không có dòng hộ |
| 1.2 Chi tiết | Menu 1, menu phụ 2, mã khách hàng | `Bậc <i>: <kWh> kWh = <tiền>` theo thứ tự bậc | 0 kWh: `Tháng này không dùng điện.`; 50 kWh chỉ có bậc 1; 51 kWh thêm 1 kWh ở bậc 2; >400 tính bậc 6; mã sai báo lỗi |
| 2. Ghi chỉ số | Mã, chỉ số mới | `Đã ghi <mã>: <kWh> kWh, <tiền>.` | Mã không tồn tại, chỉ số không nguyên/âm, nhỏ hơn chỉ số cũ: báo lỗi, không sửa dữ liệu; bằng chỉ số cũ: hợp lệ, 0đ |
| 3. Tổng tiền | Danh sách hộ | `Tổng tiền cả tổ: <tiền>` | Danh sách rỗng: 0đ |
| 4. Hộ dùng nhiều nhất | Danh sách hộ | `Hộ dùng nhiều điện nhất: <mã> \| <tên> \| <kWh> kWh \| <tiền>` | Đồng hạng chọn hộ đứng trước; rỗng: `Chưa có hộ nào.` |
| 5. Thoát | Menu 5 | `Tạm biệt!` | Kết thúc chương trình |

Thông báo menu phụ sai: `Lựa chọn không hợp lệ.`

Thông báo menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

Thông báo lỗi do phiên bản này quy ước (chưa có docstring gốc):

- `Lỗi: Mã khách hàng không tồn tại`
- `Lỗi: Chỉ số mới phải là số nguyên không âm`
- `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ`

Hàm nghiệp vụ ném `ValueError` với nội dung tương ứng (không có tiền tố `Lỗi: `); giao diện bắt ngoại lệ và thêm tiền tố. Sau lỗi chương trình quay lại menu, không thoát. EOF hoặc Ctrl+C kết thúc an toàn.

## 3. Luồng chương trình

```text
customers = make_customers()
LẶP:
    In menu chính và đọc lựa chọn
    THỬ:
        1: đọc menu phụ
           1: in từng hộ với usage và bill
           2: tìm hộ, gọi breakdown, in từng bậc hoặc thông báo 0 kWh
           khác: in lỗi menu phụ
        2: đọc mã và chỉ số mới; gọi update_reading; in kết quả
        3: gọi total_bill và in tổng
        4: gọi top_user và in kết quả
        5: in lời chào, thoát
        khác: in lỗi menu chính
    NẾU ValueError: in lỗi, quay lại menu chính
```

Menu sử dụng vòng lặp để chạy liên tục; vòng lặp in kết quả chỉ thuộc giao diện. Bốn hàm nghiệp vụ yêu cầu đệ quy không có vòng lặp, comprehension, `sum()` hoặc `max()`. Các hàm nghiệp vụ không gọi `input()`/`print()`.

Mã giả ghi chỉ số:

```text
Tìm hộ theo mã đã chuẩn hóa
Nếu không tìm thấy: báo lỗi
Chuyển chỉ số dạng chuỗi sang số nguyên; nếu sai: báo lỗi
Nếu không phải số nguyên không âm: báo lỗi
Nếu chỉ số mới < chỉ số cũ: báo lỗi
kWh = chỉ số mới - chỉ số cũ
Tiền = bill(kWh, TIERS)
Ghi chỉ số mới vào hộ
Trả (kWh, tiền)
```

Việc cập nhật chỉ xảy ra sau khi kiểm tra và tính toán thành công. Chỉ `update_reading` thay đổi chỉ số mới; bốn hàm tính toán không sửa dữ liệu gốc. Khi ghi lại chỉ số, chỉ số cũ của kỳ vẫn giữ nguyên.

## 4. Thiết kế đệ quy

### 4.1. bill(kwh, tiers)

- Cơ sở: `kwh == 0` trả 0. Nếu bậc hiện tại có `limit is None`, trả toàn bộ kWh còn lại nhân đơn giá. Số âm hoặc hết bảng giá khi vẫn còn kWh là lỗi.
- Bước đệ quy: lấy bậc đầu `(limit, price)`, tính `used = min(kwh, limit)`. Kết quả bằng `used * price + bill(kwh - used, tiers[1:])`.
- Dừng: mỗi bước bỏ một bậc; nếu chưa hết sản lượng thì tới bậc cuối không giới hạn.

### 4.2. breakdown(kwh, tiers, tier_no=1)

- Cơ sở: 0 kWh trả `[]`; bậc cuối trả một phần tử `(tier_no, kwh, kwh * price)`.
- Bước đệ quy: tạo một tuple `(tier_no, used, used * price)`, ghép trước kết quả `breakdown(kwh-used, tiers[1:], tier_no+1)`.
- Dừng: số bậc còn lại giảm sau mỗi lần gọi, hoặc kWh hết. Chỉ các bậc có sản lượng dương mới xuất hiện, giữ thứ tự từ thấp đến cao.

### 4.3. total_bill(customers, index=0)

Có thể viết đệ quy tuyến tính: `bill(usage(customers[index]), TIERS) + total_bill(customers, index+1)`; cơ sở khi index bằng độ dài danh sách trả 0. Tuy nhiên phiên bản triển khai dùng đệ quy chia đôi để tránh tràn stack khi tổ có 2.000 hộ, giữ độ phức tạp thời gian tuyến tính với bảng giá cố định.

Hàm con `subtotal(start, end)` xử lý khoảng nửa mở `[start, end)`:

- Cơ sở: khoảng rỗng trả 0; khoảng một hộ trả tiền điện hộ đó.
- Bước đệ quy: `mid = (start + end) // 2`, trả `subtotal(start, mid) + subtotal(mid, end)`.
- Dừng: với khoảng ít nhất hai hộ, cả hai khoảng con đều ngắn hơn khoảng ban đầu, cuối cùng chỉ còn một hộ.
- Không cắt list, không sửa list, mỗi hộ được tính đúng một lần.

### 4.4. top_user(customers, index=0)

Hàm con `best(start, end)` cũng chia đôi khoảng:

- Cơ sở: khoảng rỗng trả `None`; khoảng một hộ trả chính hộ đó.
- Bước đệ quy: tìm hộ tốt nhất nửa trái và nửa phải, so sánh `usage(left) >= usage(right)`; đúng thì trả trái, ngược lại trả phải.
- Dừng: tương tự subtotal, mỗi khoảng giảm ít nhất một hộ.
- Khi bằng nhau lấy nửa trái vì mọi hộ ở nửa trái đứng trước mọi hộ ở nửa phải. Theo quy nạp, mỗi nửa cũng chọn hộ đứng trước trong các hộ đồng hạng. Do đó toàn danh sách luôn chọn đúng hộ đứng trước. Không dùng `max()`.

## 5. Chạy tay bill(230, TIERS)

| Tầng gọi | kWh còn lại | Bậc | kWh tính | Giá (đ/kWh) | Tiền bậc (đ) | kWh chuyển tiếp |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 230 | 1 | 50 | 1.893 | 94.650 | 180 |
| 2 | 180 | 2 | 50 | 1.956 | 97.800 | 130 |
| 3 | 130 | 3 | 100 | 2.271 | 227.100 | 30 |
| 4 | 30 | 4 | 30 | 2.860 | 85.800 | 0 |
| 5 | 0 | 5 (không xử lý) | 0 | – | 0 | Dừng |

Quá trình trả kết quả từ đáy lên:

```text
bill(0, tiers[4:])   = 0
bill(30, tiers[3:])  = 85.800 + 0       = 85.800
bill(130, tiers[2:]) = 227.100 + 85.800 = 312.900
bill(180, tiers[1:]) = 97.800 + 312.900 = 410.700
bill(230, tiers)     = 94.650 + 410.700 = 505.350
```

Tổng cộng 5 lời gọi (kể cả cơ sở). Bậc 5 và 6 không phát sinh tiền. Kết quả 505.350đ.

## 6. Độ phức tạp và tổ có 2.000 hộ

Gọi `t` là số bậc, `n` là số hộ. Giả sử chi phí phép toán trên số nguyên và truy cập list là hằng số, không tính độ dài chuỗi mã/tên.

| Hàm | Thời gian (tổng quát) | Bộ nhớ phụ (kể cả stack và bản sao list tạm) |
|---|---|---|
| bill | O(t²) do slicing bảng giá | O(t²) |
| breakdown | O(t²) do slicing và nối list | O(t²) |
| total_bill | O(n·t²) | O(log n + t²) với n >= 1 |
| top_user | O(n) | O(log n) với n >= 2 |

Nếu chỉ xét số lời gọi và phép tính ở từng bậc, bill và breakdown duyệt tối đa t bậc (O(t) lời gọi). Python tạo bản sao list với `tiers[1:]`, nên chi phí tổng quát có thể là O(t²). Có thể dùng chỉ số và biến tích lũy để tối ưu. Trong bài, t = 6 cố định, nên bill/breakdown có thời gian và bộ nhớ O(1); total_bill có thời gian O(n), bộ nhớ O(log n); top_user có thời gian O(n), bộ nhớ O(log n). Danh sách rỗng có chi phí O(1).

**Độ sâu của bill:** phụ thuộc số bậc phải xử lý, không phụ thuộc trực tiếp số kWh. Với bảng giá này, tối đa 6 khung bill đồng thời: trường hợp dùng đến bậc 6, bậc 6 tính hết phần còn lại mà không gọi tiếp. Dùng 10.000 kWh cũng không làm số tầng tăng quá 6.

**Độ sâu của total_bill:** đệ quy tuyến tính từng hộ có n+1 khung (kể cả cơ sở), chưa tính các lời gọi từ hàm khác. Với 2.000 hộ, cách đó dễ gặp `RecursionError` do Python thường giới hạn độ sâu khoảng 1.000. Không nên chỉ tăng `sys.setrecursionlimit()` để che vấn đề vì giới hạn phụ thuộc môi trường và stack có thể quá lớn.

Phiên bản thực tế chia đôi: với 2.000 hộ, khoảng 12 tầng `subtotal` (ceil(log2(2000))+1), cộng một khung total_bill và tối đa 6 tầng bill cùng các khung gọi bên ngoài. Do đó xử lý được 2.000 hộ mà không cần thay đổi giới hạn đệ quy mặc định. Tổng số khung subtotal được tạo trong toàn bộ quá trình là 2n-1 (khi n > 0), nhưng không tồn tại đồng thời.

## 7. Kiểm thử

Một số kết quả đối chiếu:

| kWh | Kết quả (đ) | Bậc cuối sử dụng |
|---:|---:|---:|
| 0 | 0 | Không có |
| 50 | 94.650 | 1 |
| 51 | 96.606 | 2 |
| 100 | 192.450 | 2 |
| 200 | 419.550 | 3 |
| 230 | 505.350 | 4 |
| 300 | 705.550 | 4 |
| 400 | 1.025.250 | 5 |
| 401 | 1.028.552 | 6 |
| 500 | 1.355.450 | 6 |

Đã thực thi `python tu_kiem_tra.py` và đạt 6/6 nhóm: bill, breakdown, total_bill, top_user, update_reading và CLI (subprocess). Kiểm tra cả 2.000 hộ có 50 kWh mỗi hộ, tổng 189.300.000đ; đồng hạng lấy hộ đầu. Kiểm tra không sửa dữ liệu trong các hàm tính toán và khi ghi chỉ số lỗi.

## 8. Giới hạn và giả định

Không có `tien_dien.py` khung và `kiem_tra.py` chính thức. Các chỉ số cũ/mới tuyệt đối, chữ ký chưa được trích trong đề, kiểu trả về của breakdown (list tuple ba phần tử), top_user (bản ghi hộ hoặc None), update_reading (tuple kWh và tiền), thông báo lỗi docstring và định dạng đầu ra chưa được nêu rõ được chọn cho bản độc lập. Cần đối chiếu với file gốc trước khi nộp. Không khẳng định đã đạt bộ chấm chính thức. Bảng giá là dữ liệu minh họa của đề, không phải xác nhận biểu giá điện hiện hành.
