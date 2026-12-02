
# Phân tích và thiết kế: số cách ghép thẻ quà tặng

## 1. Input / Output

| Hàm                                  | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| ------------------------------------- | ---------------------------- | --------------------- | ------------------------ |
| `clean_values(values)`              | `values: list[int]` | `list[int]` gồm các số nguyên dương duy nhất, sắp xếp tăng dần. Ví dụ `[50, 20, 10, 20]` → `[10, 20, 50]`. | • Danh sách rỗng `[]` → `[]`.<br>• Toàn số `<= 0`, ví dụ `[0, -10]` → `[]`.<br>• Có phần tử trùng → chỉ giữ một bản sao. |
| `count_pay_ways_v1(amount, values)` | `amount: int`<br>`values: list[int]` | `int` là tổng số cách ghép đúng `amount` nghìn đồng từ `values`, không kể thứ tự. Ví dụ `(100, [10, 20, 50])` → `10`. | • `amount < 0` → `0`.<br>• `amount == 0` → `1` (không dùng thẻ nào).<br>• Không ghép được, ví dụ `(35, [10, 20])` → `0`.<br>• `values` rỗng hoặc toàn `<= 0` khi `amount > 0` → `0`.<br>• `values` có số trùng/`<= 0` → tự gọi `clean_values` trước khi tính. |
| `count_pay_ways_v2(amount, values)` | `amount: int`<br>`values: list[int]` | `int` giống hệt `count_pay_ways_v1`. Ví dụ `(100, [10, 20, 50])` → `10`. | Giống hệt `count_pay_ways_v1`: `amount < 0` → `0`; `amount == 0` → `1`; không ghép được hoặc không có mệnh giá dương → `0`. |
| `pay_ways_message(amount, values)`  | `amount: int`<br>`values: list[int]` | `str` dạng `"Có {so_cach} cách ghép {amount} nghìn đồng từ các thẻ {danh_sach_the}."`. Ví dụ `"Có 10 cách ghép 100 nghìn đồng từ các thẻ 10, 20, 50."`. | • `amount <= 0` → `"Số tiền không hợp lệ."`.<br>• `so_cach == 0` (không ghép được hoặc `values` không có thẻ dương) → `"Không ghép được {amount} nghìn đồng từ các thẻ hiện có."`. |

## 2. Giải pháp 1

Ý tưởng:

Sau khi làm sạch `values` thành danh sách `coins` tăng dần, bài toán được giải bằng hàm đệ quy `tinh(chi_so, so_tien_con_lai)` — số cách ghép `so_tien_con_lai` nghìn đồng chỉ dùng các mệnh giá từ vị trí `chi_so` trở đi. Tại mỗi bước có hai lựa chọn rời nhau:

* **Chọn** dùng thêm một thẻ `coins[chi_so]`: giữ nguyên `chi_so`, giảm tiền còn `so_tien_con_lai - coins[chi_so]`.
* **Bỏ qua** mệnh giá này: tăng `chi_so + 1`, giữ nguyên số tiền.

Kết quả là tổng của hai nhánh. `@lru_cache(maxsize=None)` lưu kết quả theo trạng thái `(chi_so, so_tien_con_lai)` nên mỗi trạng thái chỉ được tính một lần.

Minh họa trên ví dụ ở mục 1:

Với `amount = 100`, `values = [10, 20, 50]` → `coins = [10, 20, 50]`:

* Gọi `tinh(0, 100)`.
* Nhánh `chon` gọi `tinh(0, 90)` — dùng ít nhất một thẻ `10` — cho **8 cách**: `50+20+20`, `50+20+10+10`, `50+10+10+10+10`, `20+20+20+20+10`, `20+20+20+10+10+10`, `20+20+10+10+10+10+10`, `20+10+…+10` (7 thẻ `10`), `10+…+10` (9 thẻ `10`).
* Nhánh `bo_qua` gọi `tinh(1, 100)` — chỉ dùng `20` và `50` — cho **2 cách**: `50+50` và `20+20+20+20+20`.
* Tổng cộng: `8 + 2 = 10` cách.

Mã giả:

```text
HÀM count_pay_ways_v1(amount, values):
    NẾU amount < 0: TRẢ VỀ 0
    NẾU amount == 0: TRẢ VỀ 1

    coins ← clean_values(values)
    NẾU coins rỗng: TRẢ VỀ 0

    NẾU giới hạn đệ quy hiện tại < 2000:
        Đặt giới hạn đệ quy = 2000

    HÀM tinh(chi_so, so_tien_con_lai) CÓ NHỚ:
        NẾU so_tien_con_lai == 0: TRẢ VỀ 1
        NẾU so_tien_con_lai < 0 HOẶC chi_so >= độ dài(coins): TRẢ VỀ 0

        chon   ← tinh(chi_so, so_tien_con_lai - coins[chi_so])
        bo_qua ← tinh(chi_so + 1, so_tien_con_lai)
        TRẢ VỀ chon + bo_qua

    TRẢ VỀ tinh(0, amount)
```

Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:

1. **Có trường hợp cơ sở không?** Có: dừng khi `so_tien_con_lai == 0` (trả về `1`), hoặc `so_tien_con_lai < 0` / `chi_so >= len(coins)` (trả về `0`).
2. **Mỗi bước có tiến gần trường hợp cơ sở không?** Có: nhánh `chon` giảm `so_tien_con_lai` ít nhất `coins[chi_so] >= 1`; nhánh `bo_qua` tăng `chi_so` thêm `1`.
3. **Kết quả hiện tại có đúng nếu các lời gọi con đúng không?** Có: tập nghiệm được chia thành hai tập rời nhau — có dùng ít nhất một thẻ `coins[chi_so]` và không dùng thẻ đó — nên tổng hai nhánh là chính xác và không đếm trùng thứ tự.

*Độ sâu call stack lớn nhất:* `O(K + amount)` với `K` là số mệnh giá hợp lệ. Xấu nhất có mệnh giá `1` và `amount = 1000` thì sâu khoảng `1000 + K` khung, nên cần `sys.setrecursionlimit(2000)`.

## 3. Giải pháp 2

Ý tưởng:

Khử đệ quy hoàn toàn bằng mảng một chiều `dp` kích thước `amount + 1`, trong đó `dp[s]` là số cách ghép ra số tiền `s`; khởi tạo `dp[0] = 1` (một cách duy nhất: không dùng thẻ nào). Vòng lặp ngoài duyệt từng `menh_gia` trong `coins`, vòng lặp trong cập nhật `dp[s] += dp[s - menh_gia]` với `s` chạy từ `menh_gia` đến `amount`. Vì mỗi mệnh giá được xử lý trọn vẹn ở vòng ngoài, mỗi tổ hợp chỉ được đếm đúng một lần, không sinh hoán vị trùng.

Minh họa trên ví dụ ở mục 1:

Với `amount = 100`, `values = [10, 20, 50]` → `coins = [10, 20, 50]`:

* Khởi tạo `dp[0] = 1`, các phần tử khác bằng `0`.
* Sau vòng `menh_gia = 10`: mọi bội số của `10` (`dp[10], dp[20], …, dp[100]`) bằng `1`.
* Sau vòng `menh_gia = 20`: `dp[20] = 2`, `dp[40] = 3`, `dp[50] = 3`, …, `dp[100] = 6`.
* Sau vòng `menh_gia = 50`: `dp[50] += dp[0]` → `4`; đến `s = 100` thì `dp[100] += dp[50]` → `6 + 4 = 10`.

Mã giả:

```text
HÀM count_pay_ways_v2(amount, values):
    NẾU amount < 0: TRẢ VỀ 0
    NẾU amount == 0: TRẢ VỀ 1

    coins ← clean_values(values)
    NẾU coins rỗng: TRẢ VỀ 0

    dp ← mảng gồm (amount + 1) phần tử 0
    dp[0] ← 1

    VỚI MỖI menh_gia TRONG coins:
        VỚI s CHẠY TỪ menh_gia ĐẾN amount:
            dp[s] ← dp[s] + dp[s - menh_gia]

    TRẢ VỀ dp[amount]
```

Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:

* Không áp dụng ba câu hỏi đệ quy: Giải pháp 2 dùng vòng lặp tuần tự, không có lời gọi đệ quy.
* *Độ sâu call stack lớn nhất:* `O(1)` — chỉ một khung hàm `count_pay_ways_v2`, không có nguy cơ `RecursionError`.

## 4. Đo thời gian và số lời gọi

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
| ------------- | --------------------- | --------------------- | ----------------- | ----------------- |
| `amount = 50`  | 0.000286 | 0.000038 | 601 lời gọi `tinh` (438 tính thật + 163 cache hit) | 1 lời gọi hàm, 218 bước lặp |
| `amount = 100` | 0.000629 | 0.000058 | 1.201 lời gọi `tinh` (788 tính thật + 413 cache hit) | 1 lời gọi hàm, 518 bước lặp |
| `amount = 150` | 0.000912 | 0.000209 | 1.801 lời gọi `tinh` (1.138 tính thật + 663 cache hit) | 1 lời gọi hàm, 818 bước lặp |
| `amount = 200` | 0.001340 | 0.000272 | 2.401 lời gọi `tinh` (1.488 tính thật + 913 cache hit) | 1 lời gọi hàm, 1.118 bước lặp |

* Bộ dữ liệu đo: `values = [1, 2, 5, 10, 20, 50]`. Thời gian là giá trị nhỏ nhất của 7 lần chạy `timeit`, mỗi lần 200 lượt, chia cho 200.
* Số lời gọi GP1 đếm cả lời gọi trúng cache: với bộ dữ liệu này đúng bằng `4 × amount + 1`, trong đó số trạng thái thực sự phải tính là 438 / 788 / 1.138 / 1.488; phần còn lại là cache hit.
* Số lời gọi GP2: hàm `count_pay_ways_v2` chỉ được gọi **1 lần**; bên trong có `Σ (amount − c + 1)` bước lặp trên `coins`, tức 218 bước với `amount = 50` và 1.118 bước với `amount = 200`.

Phiên bản Python và máy đo:

Python **3.12.10** (64-bit) trên Windows 10 Enterprise LTSC; CPU Intel Core i5-5200U @ 2.20 GHz, RAM 8 GB.

## 5. So sánh

| Tiêu chí                                | Giải pháp 1 | Giải pháp 2 |
| ----------------------------------------- | ------------- | ------------- |
| Thời gian (Big-O)                        | `O(K × amount)` | `O(K × amount)` |
| Bộ nhớ phụ, kể cả call stack (Big-O) | `O(K × amount)` cho bảng nhớ `lru_cache`, cộng call stack sâu tối đa `O(K + amount)` | `O(amount)` cho mảng `dp`, call stack `O(1)` |
| Kết quả đo                             | Chậm hơn khoảng 4–10 lần do chi phí gọi hàm đệ quy và tra cứu/lưu cache | Nhanh hơn rõ rệt nhờ duyệt mảng liên tiếp |
| Dễ đọc, dễ bảo trì                  | Quen thuộc với tư duy chia để trị, nhưng phải chỉnh `sys.setrecursionlimit` và dễ sai thứ tự tham số | Rất ngắn gọn với hai vòng `for`, ít trạng thái ẩn, dễ đọc và bảo trì |
| Phù hợp với bối cảnh                 | Phù hợp khi số tiền vừa phải hoặc chỉ cần tính một vài trạng thái | Phù hợp với đơn hàng lớn (`amount = 1000` trở lên), luôn đạt yêu cầu dưới 2 giây |

Giải pháp được chọn và lý do:

Chọn **Giải pháp 2 (`count_pay_ways_v2`)** cho `pay_ways_message`: cùng độ phức tạp thời gian `O(K × amount)` nhưng chạy nhanh hơn, chỉ tốn `O(amount)` bộ nhớ thay vì `O(K × amount)`, và loại bỏ hoàn toàn nguy cơ `RecursionError` khi có mệnh giá nhỏ (`1` nghìn) trên đơn hàng lớn.

## 6. Chạy tay

| Bước | Giải pháp 1 | Giải pháp 2 |
| ------ | ------------- | ------------- |
| 1 | `coins = [10, 20]`. Gọi `tinh(0, 30)`. | `coins = [10, 20]`; `dp = [1, 0, …, 0]` (31 phần tử, `dp[0] = 1`). |
| 2 | Nhánh chọn `10`: `tinh(0, 30)` → `tinh(0, 20)` → `tinh(0, 10)` → `tinh(0, 0)` trả về `1` (cách `10+10+10`). | Vòng `menh_gia = 10`, `s` từ 10 đến 30: `dp[10] = 1`, `dp[20] = 1`, `dp[30] = 1`. |
| 3 | Tại `tinh(0, 10)`, xét nhánh bỏ qua `10`: `tinh(1, 10)` = `tinh(1, -10)` (`0`) + `tinh(2, 10)` (`0`) → cache `tinh(1, 10) = 0`. | Vòng `menh_gia = 20`, tại `s = 20`: `dp[20] += dp[0]` → `dp[20] = 2`. |
| 4 | Quay lui về `tinh(0, 20)`, xét nhánh bỏ qua `10`: `tinh(1, 20)` = `tinh(1, 0)` (`1`) + `tinh(2, 20)` (`0`) → `1`. Vậy `tinh(0, 20) = 1 + 1 = 2` (cách `10+10` và `20`). | Tiếp vòng `menh_gia = 20`, tại `s = 30`: `dp[30] += dp[10]` → `1 + 1 = 2`. |
| 5 | Quay lui về `tinh(0, 30)`, xét nhánh bỏ qua `10`: `tinh(1, 30)` = `tinh(1, 10)` (**lấy từ cache = 0**) + `tinh(2, 30)` (`0`) → `0`. Kết quả `2 + 0 = 2`. | Kết thúc vòng lặp, trả về `dp[30] = 2`. |

Bài toán con bị tính lặp lại:

Ở bước 3 và bước 5 của Giải pháp 1, trạng thái `tinh(1, 10)` (số cách ghép 10 nghìn đồng chỉ bằng thẻ mệnh giá `20`) xuất hiện ở cả nhánh đã chọn thẻ `10` trước đó lẫn nhánh bỏ qua thẻ `10` ngay từ đầu. Nhờ `@lru_cache`, lần gặp thứ hai ở bước 5 lấy ngay kết quả `0` từ bộ nhớ đệm mà không đệ quy xuống tiếp. Với `amount = 40`, trạng thái `tinh(1, 20)` cũng bị lặp lại tương tự; đây chính là phần việc mà Giải pháp 2 tránh được bằng cách điền bảng `dp` một lần từ dưới lên.
