# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| --- | --- | --- | --- |
| `1. Xem hàng đợi` | Không cần nhập thêm | Liệt kê từng dòng `<mã> \| <SĐT> \| <tiền>` (ví dụ `YC00001 \| 0901112223 \| 150.000đ`), cuối cùng `Đang chờ: <n> yêu cầu` | Hàng đợi rỗng → in `Không có yêu cầu đang chờ.` và `Đang chờ: 0 yêu cầu` |
| `2. Gửi yêu cầu` | `phone_text` (`str`), `amount_text` (`str` hoặc `int`) | Cấp mã `YC` + 5 chữ số tăng dần (`issued` không tái sử dụng), thêm vào cuối `deque`; in `Đã nhận <mã>: <tiền>.` | SĐT sau `strip()` không đủ 10 chữ số hoặc không bắt đầu bằng `0` → `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; tiền không nguyên hoặc ngoài `[1.000, 50.000.000]` → `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000` |
| `3. Xử lý yêu cầu` | `k_text` (`str` hoặc `int`) | Lấy tối đa `k` yêu cầu ở đầu hàng bằng `popleft()`; mỗi yêu cầu in `Đã xử lý <mã>: <tiền>` | `k` không phải số nguyên dương (`"0"`, âm, chữ, `bool`) → `Lỗi: Số yêu cầu phải là số nguyên dương`; hàng đợi đang rỗng → `Lỗi: Không có yêu cầu đang chờ`; `k` lớn hơn số chờ hiện tại → xử lý hết phần còn lại |
| `4. Đo ba cách cài hàng đợi` | Không cần nhập thêm (`SIZES = (20000, 40000, 80000)`) | In thời gian (ms) rút cạn hàng đợi của `list.pop(0)`, `LinkedQueue`, `deque.popleft` và dung lượng `list` vs `deque` | Thời gian phụ thuộc tải CPU nhưng luôn cho thấy `list.pop(0)` tăng bậc hai còn `LinkedQueue` và `deque.popleft` tăng tuyến tính |
| `5. Thoát` / chọn sai | `choice` (`str`) | Nhập `5` → `MoMo cảm ơn bạn!` rồi thoát vòng lặp | Nhập ngoài `1-5` → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `queue = make_queue()` với 4 yêu cầu mẫu (`YC00001` đến `YC00004`, `queue.issued = 4`).
2. Vòng lặp `while True`: gọi `show_menu()` và đọc `choice`.
3. Trong khối `try ... except ValueError as err`:
   - Nhánh `1`: duyệt `queue.requests` in toàn bộ yêu cầu chờ và tổng số lượng.
   - Nhánh `2`: đọc đủ cả `phone_text` và `amount_text`, sau đó gọi `submit(queue, phone_text, amount_text)` kiểm tra SĐT trước, số tiền sau rồi `append` vào cuối `deque`.
   - Nhánh `3`: đọc `k_text`, gọi `process(queue, k_text)` kiểm tra `k` nguyên dương trước, kiểm tra hàng rỗng sau, rồi rút tối đa `k` phần tử bằng `popleft()`.
   - Nhánh `4`: chạy `bench_drain(SIZES)` và `memory_report(SIZES[-1])` để so sánh trực tiếp ba cách cài đặt.
   - Nhánh `5`: in lời cảm ơn và thoát.
4. Mọi ngoại lệ `ValueError` được bắt tại `main()` và in chuẩn dạng `Lỗi: <thông báo>`.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) |
| --- | --- | --- |
| `list.pop(0)` | $O(n)$ (phải dịch trái toàn bộ $n - 1$ phần tử sau) | $O(n^2)$ |
| `LinkedQueue` | $O(1)$ (dịch con trỏ `head` sang `head.next`) | $O(n)$ |
| `deque.popleft` | $O(1)$ (cài đặt C bằng danh sách liên kết các khối mảng) | $O(n)$ |

Phiên bản Python, máy đo: `Python 3.14.5`, CPU `Intel(R) Core(TM) i3-10110U CPU @ 2.10GHz`, hệ điều hành `Windows`.

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
| --- | --- | --- | --- |
| 20.000 | `29.654` | `9.609` | `1.892` |
| 40.000 | `136.299` | `6.517` | `1.582` |
| 80.000 | `743.292` | `20.000` | `3.818` |

Nhận xét từ số đo thật: khi `n` tăng 4 lần từ `20.000` lên `80.000`, `list.pop(0)` tăng hơn `25` lần (từ `29.654 ms` lên `743.292 ms`, khớp $O(n^2)$), trong khi `deque.popleft` chỉ tăng khoảng `2` lần (`1.892 ms` → `3.818 ms`) và nhanh hơn `LinkedQueue` viết bằng Python thuần khoảng `5` lần ở `n = 80.000`.

## 4. Bộ nhớ

Kết quả đo bằng `memory_report(n)` (`sys.getsizeof`, tính bằng byte cho phần khung chứa $n$ tham chiếu, chưa tính kích thước các đối tượng số nguyên):

| n | `list` (byte) | `deque` (byte) |
| --- | --- | --- |
| 1.000 | `8.056` | `8.680` |
| 20.000 | `160.056` | `165.496` |
| 40.000 | `320.056` | `330.760` |
| 80.000 | `640.056` | `660.760` |

- `list` lưu một mảng liền kề các con trỏ (`8 byte`/con trỏ trên hệ 64-bit, khoảng `8n + 56 byte`).
- `deque` tổ chức theo các khối (block) kích thước cố định 64 phần tử nối nhau dạng danh sách liên kết đôi, nên chỉ tốn thêm khoảng `~3%` so với `list` ở `n = 80.000`.
- Ngược lại, `LinkedQueue` phải cấp phát **một đối tượng Python `Node` riêng cho mỗi phần tử** (mỗi instance gồm header đối tượng, `__dict__`/thuộc tính `value`, `next`), khiến tổng RAM tiêu thụ lớn hơn nhiều lần so với `deque` dù cùng độ phức tạp thời gian $O(n)$.

## 5. Kết luận

Với bài toán hàng đợi FIFO như MoMo (`submit` ở cuối, `process` ở đầu):
- **Không dùng `list.pop(0)`** vì thao tác lấy đầu $O(n)$ kéo toàn bộ quá trình xử lý lên $O(n^2)$ khi lượng yêu cầu tăng lớn.
- **`collections.deque` là lựa chọn tối ưu trong Python**: đạt $O(1)$ cho cả `append` và `popleft`, tốc độ thực thi bằng C nhanh gấp ~5 lần `LinkedQueue` tự viết và tiết kiệm bộ nhớ tương đương `list` thay vì tốn thêm một object `Node` cho từng yêu cầu.
