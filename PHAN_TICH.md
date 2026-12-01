# Phân tích và thiết kế: công cụ tra cứu cho chăm sóc khách hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_order` | `orders: list[dict]`, `code: str` (mã đơn cần tìm) | `tuple[int, int]` dạng `(vị_trí_từ_1, số_đơn_đã_xét)` — ví dụ `(4, 4)` | Không tìm thấy hoặc `orders` rỗng (Bẫy 3): `(None, len(orders))`, ví dụ `(None, 6)` hoặc `(None, 0)` |
| `count_status` | `orders: list[dict]`, `status: str` (trạng thái cần đếm) | `int` — số đơn có `status` trùng khớp không phân biệt hoa/thường (ví dụ `2`) | Trạng thái khác hoa/thường (Bẫy 1, ví dụ `"đang GIAO"`): vẫn đếm đúng. Không có đơn nào hoặc `orders` rỗng (Bẫy 3): trả về `0` |
| `orders_of` | `orders: list[dict]`, `buyer: str` (mã khách hàng) | `list[str]` — danh sách mã đơn của khách theo đúng thứ tự xuất hiện trong `orders` | Khách chưa có đơn hoặc `orders` rỗng (Bẫy 3): trả về `[]` |
| `duplicate_codes` | `orders: list[dict]` | `list[str]` — danh sách các mã đơn xuất hiện từ 2 lần trở lên, mỗi mã ghi đúng 1 lần, xếp tăng dần | Không có mã trùng / `orders` có 0 hoặc 1 đơn (Bẫy 3): `[]`. Mã xuất hiện 3+ lần (Bẫy 4): chỉ ghi 1 lần. 200.000 đơn (Bẫy 5): trả kết quả đúng trong < 3 giây và không sửa `orders` |
| `handle` | `orders: list[dict]`, `line: str` (một dòng lệnh từ nhân viên) | `str` — câu trả lời đúng mẫu cho 4 lệnh `TIM`, `DEM`, `KHACH`, `TRUNG` | Bẫy 1 (gõ vội, thừa khoảng trắng, lẫn hoa/thường): chuẩn hóa tên lệnh chữ hoa, mã đơn chữ hoa, mã khách chữ thường, trạng thái gom 1 khoảng trắng giữa các từ.<br>Bẫy 2: dòng trống/toàn khoảng trắng → `"Chưa nhập lệnh."`; thiếu tham số → `"Thiếu thông tin. Cú pháp: TIM <mã đơn>"` (tương tự `DEM <trạng thái>`, `KHACH <mã khách>`); lệnh lạ → `"Lệnh không hợp lệ: <LỆNH>"`.<br>Bẫy 3: không tìm thấy đơn → `"Không tìm thấy <mã> (đã xét <k> đơn)."`; khách chưa có đơn → `"Khách <khách> chưa có đơn."`; không có mã trùng → `"Không có mã đơn trùng."` |

## 2. Cách làm, trường hợp tốt nhất và xấu nhất của từng hàm

### 2.1. `find_order(orders, code)`
- **Cách làm:** Tìm kiếm tuần tự (linear search) từ đầu đến cuối danh sách `orders` bằng vòng lặp `enumerate(orders, start=1)`, tăng biến đếm `checked` ở mỗi đơn. Ngay khi gặp `order["code"] == code`, dừng vòng lặp và trả về `(index, checked)`. Nếu duyệt hết mà không thấy thì trả về `(None, checked)`.
- **Trường hợp tốt nhất:** Đơn cần tìm nằm ngay vị trí đầu tiên (`index = 1`). Chỉ cần xét đúng 1 đơn và dừng ngay → $O(1)$.
- **Trường hợp xấu nhất:** Đơn cần tìm nằm ở vị trí cuối cùng hoặc không tồn tại trong danh sách. Phải duyệt toàn bộ $n$ đơn → $O(n)$.

### 2.2. `count_status(orders, status)`
- **Cách làm:** Chuyển `status` cần tìm sang chữ thường một lần trước vòng lặp (`target = status.lower()`). Duyệt qua từng đơn trong `orders`, so sánh `order["status"].lower() == target`, nếu khớp thì tăng biến đếm `count`. Trả về `count`.
- **Trường hợp tốt nhất & xấu nhất:** Không có sự khác biệt (cả hai đều $\Theta(n)$), vì để đếm chính xác tổng số đơn thì luôn phải kiểm tra toàn bộ $n$ đơn trong danh sách, không thể dừng sớm.

### 2.3. `orders_of(orders, buyer)`
- **Cách làm:** Khởi tạo list rỗng `result`. Duyệt lần lượt từng đơn trong `orders` theo đúng thứ tự ban đầu; nếu `order["buyer"] == buyer` thì thêm `order["code"]` vào cuối `result`. Trả về `result`.
- **Trường hợp tốt nhất & xấu nhất:** Về thời gian, cả hai đều là $\Theta(n)$ vì phải duyệt toàn bộ $n$ đơn để không bỏ sót đơn nào của khách (có thể nằm rải rác từ đầu tới cuối). Về bộ nhớ kết quả: tốt nhất khi khách không có đơn nào ($0$ phần tử), xấu nhất khi cả $n$ đơn đều của cùng một khách ($n$ phần tử).

### 2.4. `duplicate_codes(orders)`
- **Cách làm:** Trích xuất danh sách bản sao chỉ chứa các mã đơn (`codes = [order["code"] for order in orders]`) để không làm thay đổi `orders`. Sắp xếp `codes` tăng dần (`codes.sort()`). Sau khi sắp xếp, các mã giống nhau đứng liền kề nhau; duyệt từ vị trí thứ 2 (`i = 1`) trở đi, nếu `codes[i] == codes[i - 1]` và mã đó chưa phải phần tử cuối cùng của `duplicates` thì thêm vào `duplicates`.
- **Trường hợp tốt nhất:** Danh sách `orders` có ít hơn 2 đơn (trả về `[]` ngay trong $O(1)$), hoặc danh sách mã đã được sắp xếp sẵn (hoặc gồm ít đoạn tăng dần) — thuật toán Timsort của Python chạy trong $O(n)$ nên toàn hàm đạt $O(n)$.
- **Trường hợp xấu nhất:** Các mã đơn phân bố ngẫu nhiên không có thứ tự sẵn; bước sắp xếp cần $O(n \log n)$ phép so sánh và bước quét liền kề cần $O(n)$, tổng cộng $O(n \log n)$.

## 3. duplicate_codes: so sánh hai cách, mã giả

### So sánh hai cách làm với $n = 200.000$ đơn

| Tiêu chí | Cách 1: So từng cặp (vòng lặp lồng nhau) | Cách 2: Sắp xếp bản sao rồi duyệt liền kề |
|---|---|---|
| Ý tưởng | Với mỗi đơn `i`, quét toàn bộ các đơn `j > i` để xem `code` có lặp lại không; cuối cùng sắp xếp kết quả | Tạo list bản sao gồm các `code`, sắp xếp tăng dần rồi duyệt một lượt so sánh hai phần tử kề nhau |
| Độ phức tạp thời gian | $O(n^2)$ | $O(n \log n)$ |
| Ước lượng số phép so sánh khi $n = 200.000$ | $\frac{n(n - 1)}{2} \approx 2 \times 10^{10}$ (khoảng **20 tỷ** phép so sánh) | $n \log_2 n \approx 200.000 \times 17{,}6 \approx 3{,}5 \times 10^6$ (khoảng **3,5 triệu** phép so sánh — ít hơn khoảng **5.600 lần**) |
| Thời gian chạy ước tính trong Python | Hàng chục phút (~20–30 phút), chắc chắn vượt xa giới hạn **3 giây** | Dưới **0,3 giây** (thực đo: ~0,03 giây đến ~0,24 giây), thoải mái đạt yêu cầu 3 giây |
| Bảo toàn list `orders` | Không sửa `orders` | Không sửa `orders` (chỉ sắp xếp trên list bản sao `codes`) |
| Thứ tự tăng dần của kết quả | Phải sắp xếp thêm danh sách kết quả | Có sẵn thứ tự tăng dần ngay sau khi duyệt |

**Lý do chọn Cách 2 (sắp xếp bản sao):**
1. Đáp ứng yêu cầu hiệu năng ngày sale (200.000 đơn chạy trong < 3 giây), trong khi cách so từng cặp $O(n^2)$ bị treo quá lâu khi khách đang chờ máy.
2. Không sử dụng `set`, `dict` hay `collections` theo đúng ràng buộc của đề bài.
3. Không sửa đổi list `orders` dùng chung cho nhiều màn hình.
4. Danh sách mã trùng thu được tự động tăng dần mà không cần bước sắp xếp bổ sung.

### Mã giả của `duplicate_codes(orders)`

```text
HÀM duplicate_codes(orders):
    NẾU độ_dài(orders) < 2:
        TRẢ VỀ []

    // Tạo bản sao chỉ chứa mã đơn để KHÔNG sửa list orders gốc
    codes ← danh sách rỗng
    VỚI MỖI order TRONG orders:
        thêm order["code"] vào codes

    SẮP_XẾP_TĂNG_DẦN(codes)          // O(n log n)

    duplicates ← danh sách rỗng
    VỚI i TỪ 1 ĐẾN độ_dài(codes) - 1:
        NẾU codes[i] == codes[i - 1]:
            // [CHỖ BẢO ĐẢM MỖI MÃ CHỈ GHI MỘT LẦN]
            // Vì codes đã sắp xếp nên mọi bản sao của cùng một mã đứng liền nhau.
            // Nếu mã này đã được thêm ở lần trùng trước (tức nằm ngay ở cuối duplicates),
            // ta bỏ qua không thêm lại (xử lý được mã xuất hiện 3, 4, ... lần).
            NẾU duplicates rỗng HOẶC duplicates[cuối] != codes[i]:
                thêm codes[i] vào duplicates

    TRẢ VỀ duplicates
```

## 4. Độ phức tạp

Gọi $n$ là số đơn hàng trong `orders` (xem độ dài chuỗi mã đơn, mã khách và trạng thái là hằng số nhỏ):

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `find_order` | $O(n)$ (tốt nhất $O(1)$, xấu nhất $O(n)$) | $O(1)$ |
| `count_status` | $O(n)$ | $O(1)$ |
| `orders_of` | $O(n)$ | $O(n)$ (chính xác là $O(k)$ với $k \le n$ là số đơn của khách; $O(1)$ nếu không tính danh sách kết quả) |
| `duplicate_codes` | $O(n \log n)$ (tốt nhất $O(n)$ nhờ Timsort khi dữ liệu gần có thứ tự) | $O(n)$ (chứa bản sao `codes`, vùng đệm Timsort và danh sách kết quả `duplicates`) |

## Nghiên cứu mở rộng

dict và Counter:

Trong Python, `dict` được cài đặt bằng **bảng băm (hash table)** và `collections.Counter` là một lớp con (subclass) của `dict` chuyên dùng để đếm tần suất xuất hiện của các phần tử (khóa là phần tử, giá trị là số lần xuất hiện).

Khi tra cứu một khóa `k` trong `dict`, Python **không duyệt tuần tự** từ đầu đến cuối như `list`. Thay vào đó:
1. Python tính một số nguyên gọi là **giá trị băm** `hash(k)`.
2. Từ giá trị băm này, Python ánh xạ thẳng (thông qua phép chia lấy dư / mặt nạ bit với kích thước bảng) tới **chỉ số ô nhớ (bucket/slot)** nơi cặp khóa–giá trị được lưu.
3. Python kiểm tra trực tiếp ô nhớ đó (nếu xảy ra va chạm băm — hai khóa khác nhau trỏ cùng ô — thì dò theo chuỗi thăm dò mở / open addressing vài bước ngắn cho tới khi thấy đúng khóa hoặc ô trống).

Nhờ đi thẳng tới vị trí lưu trữ bằng phép tính băm, chi phí tra cứu, thêm và cập nhật trên `dict` (và `Counter`) có độ phức tạp **trung bình $O(1)$**, không phụ thuộc vào số lượng phần tử $n$ đang có trong bảng. (Chỉ trong trường hợp xấu nhất rất hiếm khi có quá nhiều va chạm băm cùng lúc thì mới thoái hóa về $O(n)$.) Do đó, đếm tần suất $n$ mã đơn bằng `Counter` có độ phức tạp lý thuyết trung bình là $O(n)$.

**Kết quả thực nghiệm bằng `timeit` (tệp `nghien_cuu.py`, đo 5 lần với `number=1`, 200.000 đơn có 50.000 mã trùng):**

| Cách làm | Thời gian với 200.000 đơn (dữ liệu giống `kiem_tra.py`, 2 đợt tăng dần) | Thời gian với 200.000 đơn (xáo trộn ngẫu nhiên) |
|---|---|---|
| Sắp xếp bản sao (`duplicate_codes`) | TB: `0.0307s` (min: `0.0245s`) | TB: `0.2355s` (min: `0.1213s`) |
| `Counter` (chưa sắp xếp kết quả) | TB: `0.0455s` (min: `0.0427s`) | TB: `0.5826s` (min: `0.3210s`) |
| `Counter` + `sorted()` (đúng thứ tự tăng dần) | TB: `0.0463s` (min: `0.0389s`) | TB: `0.6174s` (min: `0.3932s`) |

*Nhận xét số đo:* Cả hai cách đều chạy rất nhanh (dưới 0,7 giây, vượt xa mục tiêu 3 giây). Đáng chú ý là ở mốc $n = 200.000$ trong CPython, cách **sắp xếp bản sao** lại nhanh hơn `Counter` trong thực tế vì hai nguyên nhân:
1. Với bộ dữ liệu theo đợt như `kiem_tra.py`, thuật toán **Timsort** nhận diện sẵn 2 đoạn đã tăng dần nên chỉ tốn $O(n)$ phép trộn, rất nhanh.
2. Với dữ liệu xáo trộn ngẫu nhiên, dù `Counter` có Big-O trung bình $O(n)$ còn sắp xếp là $O(n \log n)$, hằng số ẩn của `Counter` lớn hơn ở quy mô 200.000 phần tử: phải băm 200.000 chuỗi, mở rộng bảng băm chứa 150.000 khóa riêng biệt (dễ bị trượt cache bộ nhớ khi truy cập ngẫu nhiên) và cấp phát/cập nhật số nguyên đếm, trong khi `list.sort()` trên mảng con trỏ chuỗi chạy thuần C liên tục trong bộ nhớ.

Phiên bản Python và máy đo:

- **Python:** `3.14.5`
- **Hệ điều hành:** `Windows-11-10.0.26300-SP0`
- **CPU:** `Intel64 Family 6 Model 170 Stepping 4, GenuineIntel`

Thứ tự kết quả khi dùng Counter:

- **Không giữ được thứ tự tăng dần.** Từ Python 3.7 trở đi, `dict` (và `Counter`) giữ **thứ tự chèn (insertion order)** — tức thứ tự mã đơn xuất hiện **lần đầu tiên** trong `orders`, chứ không phải thứ tự tăng dần theo bảng chữ cái.
- Ví dụ thực chạy trong `nghien_cuu.py` với danh sách `[DH300, DH100, DH300, DH200, DH100]`:
  - `duplicate_codes` (sắp xếp): `['DH100', 'DH300']`
  - `duplicate_codes_counter` (chỉ lọc `freq >= 2`): `['DH300', 'DH100']` — sai yêu cầu "xếp tăng dần".
- **Phải làm thêm gì:** Sau khi lọc ra danh sách $m$ mã trùng có tần suất $\ge 2$, cần gọi thêm `sorted(...)` lên danh sách mã trùng đó:
  ```python
  counts = Counter(order["code"] for order in orders)
  return sorted(code for code, freq in counts.items() if freq >= 2)
  ```
  Khi đó độ phức tạp tổng thể trở thành $O(n + m \log m)$ (với $m \le n/2$ là số mã bị trùng).

Nguồn đã đọc:

1. Python Official Documentation — `collections.Counter`: <https://docs.python.org/3/library/collections.html#collections.Counter>
2. Python Official Documentation — Built-in Types (`dict`, Mapping Types): <https://docs.python.org/3/library/stdtypes.html#mapping-types-dict>
3. Python Wiki — TimeComplexity (độ phức tạp các thao tác trên `list` và `dict` trong CPython): <https://wiki.python.org/moin/TimeComplexity>
4. Trao đổi với trợ lý AI (mức AI-1 theo quy định mục mở rộng) để tìm hiểu nguyên lý bảng băm và lý giải chênh lệch hằng số ẩn giữa `Counter` và Timsort, sau đó tự viết mã `nghien_cuu.py` và chạy đo kiểm chứng trực tiếp trên máy.
