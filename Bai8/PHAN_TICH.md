# Bài 8 — Haravan Promo Formula CLI

## Phân tích yêu cầu

Công thức là biểu thức hậu tố, các phần tử cách nhau bằng khoảng trắng. Toán hạng là `gia` hoặc số nguyên không âm viết bằng chữ số; toán tử là `+ - * /`. Phép chia dùng chia lấy phần nguyên. Hai bộ giải phải cho cùng kết quả và cùng lỗi: `Biểu thức không hợp lệ` hoặc `Không chia được cho 0`.

## Input, output và luồng xử lý

| Chức năng | Input | Output và xử lý lỗi |
|---|---|---|
| 1. Xem giá | Không có; dùng công thức hiện tại và ba giá gốc. | In công thức và giá trước/sau cho từng sản phẩm. Nếu công thức không hợp lệ, in lỗi và tiếp tục với sản phẩm tiếp theo. Ban đầu công thức `gia` giữ nguyên giá. |
| 2. Đổi công thức | Chuỗi công thức mới. | Chuẩn hóa khoảng trắng, tính thử trên cả ba giá. Chỉ lưu nếu mọi phép tính hợp lệ và kết quả không âm. Công thức rỗng, token sai, thiếu/thừa toán hạng hoặc chia 0 báo lỗi và giữ công thức cũ. Kết quả âm báo `Giá khuyến mãi không được âm`. |
| 3. Thử công thức | Chọn bộ giải 1/2, chuỗi công thức, giá gốc nguyên không âm. | In giá khuyến mãi. Menu phụ sai, giá không hợp lệ và lỗi công thức được thông báo; vòng lặp chính vẫn chạy. |
| 4. Đo | Không có; dùng n = 1.000, 2.000, 4.000 toán tử. | In tiêu đề và thời gian mỗi bộ giải theo mili giây. Kết quả phụ thuộc máy và tải hệ thống. |
| 5. Thoát | Chọn 5. | In thông báo thoát và kết thúc. Lựa chọn menu chính khác 1–5 báo lỗi rồi hiện lại menu. |

Các bẫy cú pháp: `gia +`, `1 2`, `+`, chuỗi rỗng, `%`, `-5` đều báo `Biểu thức không hợp lệ`. `5 3 -` bằng 2, `10 3 /` bằng 3. Phép tính theo thứ tự hậu tố: `1 0 / +` báo chia cho 0 trước khi xét phần còn lại; `1 + 0 /` thiếu toán hạng tại `+` nên báo biểu thức không hợp lệ. Giá gốc nhập phải là số nguyên không âm.

Luồng: tạo `Shop` với ba sản phẩm và công thức `gia`; lặp menu đến khi chọn thoát; thực hiện nhánh tương ứng. Khi đổi công thức, chỉ gán sau khi cả ba sản phẩm qua kiểm tra. Hàm nghiệp vụ chỉ trả kết quả hoặc ném `ValueError`, không đọc/ghi giao diện.

## Hai giải pháp

### Giải pháp 1 — Tìm toán tử và rút gọn danh sách

Tìm toán tử đầu tiên, lấy hai toán hạng ngay trước nó theo thứ tự trái/phải, tính rồi thay ba token bằng kết quả. Lặp đến khi còn đúng một giá trị. Trong cách triển khai này, việc tìm toán tử đầu danh sách lặp lại khi kết quả đã được rút gọn về đầu, và thao tác thay lát có thể dịch phần đuôi. Với n toán tử, số lần token được xét/chép có cận O(n²) (trên công thức đo dùng chuỗi `gia 1 + 1 + ...`, quét lại phần đã rút gọn tạo tổng bậc hai). Danh sách token cần O(n) bộ nhớ.

Mã giả:

```text
tokens = tách công thức
while còn toán tử:
    tìm toán tử đầu tiên
    kiểm tra có đủ hai toán hạng
    trái = toán hạng bên trái
    phải = toán hạng bên phải
    thay ba token bằng tính(trái, phải, toán tử)
kiểm tra còn đúng một token và trả về
```

### Giải pháp 2 — Ngăn xếp một lượt

Duyệt token từ trái sang phải. Gặp số hoặc `gia` thì đẩy vào stack. Gặp toán tử thì lấy `right = pop()` trước, rồi `left = pop()`; tính `left op right` và đẩy kết quả. Cuối cùng cần đúng một giá trị. Với n toán tử trong biểu thức hợp lệ có n+1 toán hạng, tổng 2n+1 token; mỗi token được đọc một lần, O(n) thời gian và O(n) bộ nhớ phụ.

Mã giả:

```text
stack = rỗng
for token trong tokens:
    nếu token là toán hạng: push(giá trị(token))
    nếu token là toán tử:
        nếu stack có dưới 2 phần tử: báo biểu thức không hợp lệ
        right = pop(); left = pop()
        nếu toán tử / và right = 0: báo chia cho 0
        push(tính(left, right, toán tử))
nếu stack không có đúng một phần tử: báo biểu thức không hợp lệ
trả về đỉnh stack
```

### Chạy tay với `gia 3 + 2 * 1 - 4 /` và gia = 1.000

| Token | Giải pháp 1 sau rút gọn | Giải pháp 2, stack sau token |
|---|---|---|
| gia |  | [1000] |
| 3 |  | [1000, 3] |
| + | 1003 | [1003] |
| 2 |  | [1003, 2] |
| * | 2006 | [2006] |
| 1 |  | [2006, 1] |
| - | 2005 | [2005] |
| 4 |  | [2005, 4] |
| / | 501 | [501] |

Cả hai trả về 501: `((1000 + 3) * 2 - 1) // 4`. Trong cách rút gọn danh sách, mỗi toán tử được tìm và rút gọn cho đến còn một token; stack đọc đúng 9 token một lần.

## Độ phức tạp và đo thực nghiệm

| Tiêu chí | Giải pháp 1: rút gọn | Giải pháp 2: stack |
|---|---|---|
| Tốc độ | O(n²), tăng nhanh khi công thức dài. | O(n), phù hợp công thức dài. |
| Bộ nhớ phụ | O(n) cho danh sách token. | O(n) cho token và stack. |
| Dễ đọc | Ý tưởng rút gọn trực quan nhưng có thay lát danh sách. | Quy tắc push/pop rõ, cần nhớ lấy phải rồi trái. |
| Dễ bảo trì | Dịch/xóa danh sách dễ gây lỗi chỉ số. | Các nhánh toán tử và kiểm tra stack tập trung. |
| Phù hợp bối cảnh | Bản ban đầu để đối chiếu công thức ngắn. | Chọn dùng thực tế; chạy tuyến tính, phù hợp mục tiêu 200.001 phần tử trong 1 giây. |

Bảng số đo tham chiếu của đề trên Python 3.10. Chức năng 4 đo lại trên máy chạy chương trình; số thực tế phụ thuộc cấu hình và tải máy.

| n toán tử | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 6.3 | 0.4 |
| 2.000 | 23.1 | 0.8 |
| 4.000 | 90.8 | 1.4 |

Chọn giải pháp 2 làm mặc định vì thời gian tuyến tính và bộ nhớ phụ tuyến tính. `eval_v1` được giữ để so sánh. `python kiem_tra.py` kiểm tra thứ tự toán hạng, lỗi, công thức dài, đo và phiên chạy menu có dữ liệu sai.
