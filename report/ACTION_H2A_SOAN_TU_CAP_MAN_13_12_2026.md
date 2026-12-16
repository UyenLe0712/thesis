# ACTION H2-A: soạn hướng dẫn từ chuỗi màn hình đã ghi lại (13/12/2026)

User duyệt 13/12: "Có thể thử A với B luôn cũng được nè". Phần B (dùng câu viết lại làm lịch sử) do phiên khác làm, xem
`report/ACTION_H2_GHI_LAI_LICH_SU_13_12_2026.md`. Tệp này chỉ nói phần A.

## 1. Câu hỏi

Một người đã làm xong tác vụ và có sẵn chuỗi ảnh màn hình. Mô hình đọc màn trước và màn sau của mỗi thao tác thì viết được câu hướng dẫn
đúng hơn bao nhiêu so với chỉ đọc màn trước? Tình huống này khớp với tên đề tài (phát sinh hướng dẫn sử dụng phần mềm), khác bài toán
hiện tại của luận văn là đoán thao tác kế tiếp khi người dùng chưa làm.

Hướng gần nhất đã thử: "Selector màn sau" (28/9, report/233) dùng đặc trưng chữ của màn sau để **chọn** giữa các mẫu S1, thua greedy; ở đó
màn sau chỉ có lúc dạy, không có lúc chạy. A khác ở chỗ màn sau là **đầu vào** lúc chạy và mô hình được huấn luyện để đọc nó. Dấu hiệu bất
lợi đã biết: đếm chữ trên màn sau gần như trung tính (268 bước nghiêng về câu chuẩn, 211 nghiêng về câu ck500, `07_man_sau_chu.py`).

## 2. Thiết kế

Quần thể: các bước của tập kiểm có ảnh bước kế tiếp, gồm **3.356 bước chạm** (trong 4.463) và 1.962 bước không chạm (trong 2.495). Bước cuối
của tác vụ không có màn sau nên nằm ngoài. Vì vậy mọi số so sánh phải tính lại trên đúng quần thể này, không đặt cạnh 60,65.

| nhánh | mô hình | màn sau lúc chạy | lịch sử |
|---|---|---|---|
| **hai** | bộ phận ghi lại của `h2-train` (4.000 cặp màn, S1 hoà + LoRA mới) | màn sau thật | không |
| **mot** | cùng công thức, cùng 4.000 mẫu, cùng thứ tự, câu nhắc chỉ có màn trước | không có | không |
| **nham** | adapter của nhánh hai | màn sau của một bước thuộc tác vụ khác | không |
| S1, ck500 (có sẵn) | mô hình hiện tại | không có | câu tự sinh, và câu chuẩn |

Nhánh nham chỉ chạy trên 1.000 bước chạm lấy ngẫu nhiên (hạt 101).

Mốc đã biết trên đúng quần thể này [đo]:

| | chạm, lịch sử tự sinh | chạm, lịch sử chuẩn | không chạm, tự sinh | không chạm, chuẩn |
|---|---|---|---|---|
| S1 | 52,68 | 56,97 | 80,73 | 84,86 |
| ck500 | 54,23 | 58,58 | 75,08 | 82,93 |

## 3. Luật quyết định (ghi trước khi có số)

Thước chính: exec ở 3.356 bước chạm, báo kèm D.3. Bước không chạm: đúng loại thao tác (`strict_back`). KTC95 bootstrap cụm tác vụ, B = 10.000.

- **ĐẠT** khi cả hai điều sau đúng:
  1. hai − mot > 0, KTC95 loại 0 (phần tăng đến từ màn sau);
  2. hai − ck500 lịch sử tự sinh > 0, KTC95 loại 0 (hai bên đều không dùng câu chuẩn của bước trước).
- **MẠNH** khi ĐẠT và hai − ck500 lịch sử chuẩn > 0, KTC95 loại 0.
- Kiểm cơ chế: hai − nham trên 1.000 bước phải > 0. Nếu không thì mô hình không thật sự đọc màn sau, và kết quả ĐẠT không được dùng.
- Không ĐẠT thì ghi kết quả âm và dừng A, không đổi công thức rồi chạy lại trên tập kiểm.

Không có siêu tham số nào được chọn trên tập kiểm. Công thức huấn luyện lấy nguyên của H2.

**Phải khai:**
- A được xem thêm một ảnh, nên hơn ck500 không có nghĩa là thuật toán tốt hơn; phần đóng góp nằm ở hai − mot.
- Nhánh mot không có lịch sử nên yếu hơn S1; nó chỉ dùng để tách phần của màn sau.
- Nếu `h2-train` phải giảm số bước vì hết giờ thì nhánh mot (đủ 1.000 bước) được học nhiều hơn, phép so nghiêng bất lợi cho nhánh hai.
- Bộ trỏ chấm trên màn trước, như mọi phép đo exec của dự án.
- Tiền lệ: CAPdroid (ICSE 2023), SeeAction (ICSE 2025), Teach-and-Repeat (preprint 2606.12817, có huấn luyện trên AndroidControl) đã viết
  câu mô tả thao tác từ bản ghi màn hình. Không được viết "đầu tiên".

## 4. Các lượt chạy

| lượt | việc | máy | ước tính [suy] |
|---|---|---|---|
| `h2a-mot` | huấn luyện nhánh mot, viết câu trên tập kiểm, chấm | trang2, T4 ×2 | 8 đến 9 giờ |
| `h2a-mot-2` (14/12) | nối tiếp `h2a-mot` từ bước 300, rồi viết câu và chấm | trang2, T4 ×2 | 7 đến 8 giờ |
| `h2a-hai` | nhánh hai và nham trên tập kiểm, chấm | chờ adapter `h2-train` | 5 đến 6 giờ |

**Nhật ký.** `h2a-mot` đẩy 08:03 14/12, **dừng ở bước 333/1.000** (ERROR giữa 10:12 và 10:22, 1,34 giờ phiên): một mẫu trên GPU 1 cho loss không hữu hạn ở fp16, và
`h2_ghi_lai.train` thoát hẳn khi gặp ca này. Hai mẫu GPU 1 đọc ở bước đó là ep2692 s13 và ep15328 s3; log không ghi mẫu nào trong hai mẫu bị lỗi. Chưa có câu nào
được viết trên tập kiểm (trừ vài câu chạy thử), nên sửa mã ở đây không dựa trên kết quả. `h2a-mot-2` đẩy 10:26 14/12.
Cách sửa (`va_loss_vo_han` trong `harness/h2a_man.py`): mẫu có loss không hữu hạn đóng góp gradient 0, các mẫu khác giữ nguyên, quá 20 mẫu trên một GPU thì
dừng. Công thức còn lại không đổi. Nối tiếp từ điểm lưu bước 300 (đủ trạng thái optimizer, scaler, thứ tự mẫu) bằng kernel `h2a-mot-2`.
**Phải khai:** danh sách mẫu bị bỏ ở mỗi nhánh; nếu `h2-train` không bỏ mẫu nào thì hai nhánh khác nhau ở đúng các mẫu đó.
`h2-train` (nhánh hai màn, phiên khác giữ) cũng dừng ở đúng bước 333 với cùng hai mẫu, theo báo lại của phiên đó; nối tiếp bằng `uyenle0712/h2-train-2` từ điểm
lưu 300 với cùng cách bỏ mẫu. Nếu hai nhánh bỏ đúng cùng một mẫu thì phép so hai − mot không bị lệch vì chỗ này; phải đối chiếu hai danh sách khi có.
Log lượt lỗi: `runs/h2a/mot_loi_14_12/log/`.

Mã: `harness/h2a_man.py` (gọi lại `harness/h2_ghi_lai.py`, không sửa tệp đó) · builder `_bundles/h2a/make_h2a.py`.

## 5. Kết quả

### 5.1. Nhánh một màn (14/12, kernel `h2a-mot-2`, 6,00 giờ phiên). Chưa phán quyết, còn chờ nhánh hai màn

Kiểm: nối tiếp khớp lượt cũ (loss ở bước 310, 320, 330 trùng ba chữ số); hai GPU cùng trọng số; 40/40 câu dùng lại điểm ở mỗi GPU chấm lại trùng tuyệt đối;
không có câu rỗng hay chuỗi "!!!"; bốn mốc S1 và ck500 tính lại khớp §2. Đủ 1.000 bước, adapter md5 `c533004f64aeed1349e2ce18924ee1fd`.
**Ba mẫu bị bỏ** vì loss NaN: ep2692 s13 (bước 333), ep6418 s2 (bước 485), ep13886 s2 (bước 532), tức 3 trong 4.000 mẫu.
Đọc bằng `harness/doc_h2a.py` → `runs/h2a/ket_qua.json`.

| 3.356 bước chạm và 1.962 bước không chạm | exec | D.3 | đúng loại ở bước chạm | không chạm |
|---|---|---|---|---|
| **mot (không lịch sử, một màn)** | **55,21** | 61,53 | 95,71 | 74,72 |
| S1, lịch sử tự sinh | 52,68 | 59,21 | 91,33 | 80,73 |
| ck500, lịch sử tự sinh | 54,23 | 60,43 | 94,37 | 75,08 |
| S1, lịch sử chuẩn | 56,97 | 63,68 | 94,52 | 84,86 |
| ck500, lịch sử chuẩn | 58,58 | 65,23 | 96,28 | 82,93 |

| exec ở bước chạm | Δ [KTC95] | cứu/phá | p |
|---|---|---|---|
| mot − S1 tự sinh | +2,53 [+0,98; +4,10] | 277/192 | 1e−4 |
| mot − ck500 tự sinh | +0,98 [−0,50; +2,54] | 266/233 | 0,15 |
| mot − S1 chuẩn | −1,76 [−3,09; −0,47] | 192/251 | 0,006 |
| mot − ck500 chuẩn | −3,37 [−4,72; −2,04] | 178/291 | 2e−7 |

Ở bước không chạm, mot kém S1 tự sinh 6,01 điểm [−8,35; −3,71] và ngang ck500 tự sinh (−0,36, KTC chứa 0). Vì vậy mot hơn S1 ở bước chạm một phần là do nghiêng về
câu chạm; không được trích riêng +2,53.

Với luật §3, nhánh hai màn phải vượt 55,21 có ý nghĩa thì mới tính là phần tăng đến từ màn sau.
