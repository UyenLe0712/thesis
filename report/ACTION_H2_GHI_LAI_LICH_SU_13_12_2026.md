# ACTION H2: viết lại lịch sử từ hai màn hình liền nhau (13/12/2026)

User duyệt 13/12: "Vậy thử đi, test thử". Căn cứ và tiền lệ ở `reports/Đóng góp mô hình vòng 4.md`.

## 1. Câu hỏi

Khi lịch sử là câu mô hình tự viết, S1 mất 4,33 điểm và ck500 mất 5,38 điểm trên 6.958 bước. Phần lớn nằm ở các bước có câu lịch sử
sai, và khoảng 70% số bước đó là mô hình lặp lại câu sai của nó. H2 hỏi: nếu thay câu lịch sử bằng câu do một bộ phận đọc hai màn
hình liền nhau viết ra, thì lấy lại được bao nhiêu?

Khác các hướng đã dừng: cổng H0 (12/12) thử lịch sử rỗng và không đạt, kèm điều kiện thử lại "phải có cách làm câu lịch sử tự sinh đúng
hơn". H2 là cách đó. "Selector màn sau" đã dừng dùng màn sau để chọn câu cho bước hiện tại; H2 chỉ dùng các màn **đã thấy** để ghi lại
bước đã qua, không dùng màn tương lai.

## 2. Thiết kế

**Bộ phận ghi lại.** Nền S1 đã hoà (Qwen2.5-VL-3B), thêm một LoRA mới cùng cỡ S1.
- Đầu vào: mục tiêu, chữ OCR của màn trước, ảnh màn t−1 (tối đa 1.003.520 điểm ảnh), ảnh màn t (tối đa 602.112).
- Đích: câu chuẩn của bước t−1. Không đưa câu lịch sử nào vào, để lỗi không cộng dồn.
- Dữ liệu: 4.000 cặp màn liền nhau của tập dạy, tối đa 2 cặp mỗi tác vụ, hạt 101, loại mọi tác vụ của DEV-v3 và CONFIRM-v3, giữ phân bố
  loại thao tác tự nhiên (gồm cả bước `wait`).
- Huấn luyện: lr 1e-4 (như S1), khởi động 20 bước rồi giảm cosine, mỗi bước 4 cặp (2 GPU × 2), một lượt qua dữ liệu. Nếu tốc độ không
  đủ cho trần giờ thì giảm số bước ngay sau 10 bước đầu và ghi vào log.

**Lúc sinh câu ở bước t.** Với mỗi bước trước j < t:
- thiếu ảnh bước j: lấy câu chuẩn, đúng giao thức lịch sử tự sinh 26/10 (hai nhánh được đối xử như nhau);
- có ảnh j và j+1: lấy câu bộ phận ghi lại viết;
- có ảnh j nhưng thiếu j+1, hoặc câu ghi lại rỗng: lấy câu mô hình tự viết ở bước j.

**Thước.** Bước chạm tính exec (kèm D.3 trên tập kiểm), bước không chạm tính đúng loại thao tác (`strict_back`), gộp toàn bộ bước. KTC95
bootstrap cụm tác vụ, B = 10.000.

## 3. Luật quyết định (ghi trước khi có số)

**G1, trên DEV-v3 (2.223 bước, 600 tác vụ), mô hình sinh câu là S1.** S1 đã thấy DEV khi huấn luyện nên số ở đây chỉ để quyết định, cấm trích.
- **ĐẠT** khi H2 − tự sinh ≥ +1,0 trên toàn bộ bước **và** H2 − tự sinh ≥ 0 ở riêng bước chạm (điểm ước lượng).
- Nếu chuẩn − tự sinh trên DEV < 1,5 thì DEV không còn chỗ để đo. Khi đó quyết theo tỉ lệ câu lịch sử đúng: ĐẠT khi câu ghi lại đúng hơn
  câu tự sinh ≥ 8 điểm. Câu đúng = bước chạm trùng từ F1 ≥ 0,75 với câu chuẩn; bước không chạm đúng loại, riêng nhập chữ và mở ứng dụng thêm F1 ≥ 0,5.
- Không đạt thì dừng H2, ghi kết quả âm.

Luật này thay cổng ghi ở báo cáo vòng 4 ("sửa đúng ≥ 50% câu sai, hỏng ≤ 10% câu đúng"). Lý do đổi, trước khi có số: một phần câu bị tính
sai là do bộ trỏ không nhận, không bộ phận nào sửa được, nên ngưỡng 50% đo lẫn lỗi dụng cụ; đo thẳng tác động lên câu sinh ra thì đúng câu hỏi hơn.

**G2, trên tập kiểm (6.958 bước), S1 và ck500.**
- **ĐẠT** khi H2 − tự sinh > 0 với KTC95 loại 0 trên toàn bộ bước ở **cả hai** mô hình.
- Báo kèm: bước chạm (exec, D.3) và bước không chạm riêng; phần lấy lại = (H2 − tự sinh)/(chuẩn − tự sinh); ck500 − S1 dưới H2.
- Chỉ viết thành đóng góp khi có thêm hai nhánh so sánh: SFT tiếp với lịch sử tự sinh (H1) và luật chống lặp không cần huấn luyện.

**Phải khai:** ý tưởng H2 chọn sau khi phân tích lỗi trên chính tập kiểm, nên kết quả G2 có thiên vị chọn hướng; bộ phận ghi lại không học
gì từ tập kiểm. Màn hình trong dữ liệu luôn đi theo thao tác đúng, nên phép đo mô phỏng người dùng làm đúng dù câu hướng dẫn sai.

## 4. Các lượt chạy

| lượt | việc | máy |
|---|---|---|
| `uyenle0712/h2-dev-nen` | S1 trên DEV-v3 với lịch sử tự sinh và lịch sử chuẩn, chấm UGround (đẩy 13/12 22:18, xong; bản v1 thiếu dataset mã, bỏ) | Kaggle T4 ×2 |
| `uyenle0712/h2-train` | thử trọn đường, huấn luyện bộ phận ghi lại, ghi lại cặp màn DEV-v3, S1 sinh câu với lịch sử ghi lại, chấm UGround (đẩy 14/12 07:53, dừng ở bước 333) · `h2-train-2` nối tiếp từ bước 300 (đẩy 14/12 trưa) | Kaggle T4 ×2 |
| G2 | dựng sau khi G1 đạt | Kaggle T4 ×2 |

Dataset (riêng tư, tài khoản uyenle): `h2-ghi-lai-ma` (mã), `h2-cap-man` (4.000 cặp màn đã thu nhỏ), `ar-dev-v3` (DEV và mã chấm, có sẵn).
Mã: `harness/h2_ghi_lai.py` · builder `_bundles/h2/make_h2.py` · đọc số `harness/doc_h2.py`.

Một phiên làm việc khác làm phần A (dùng chính bộ phận này để soạn hướng dẫn từ cặp màn đã ghi, so với nhánh chỉ thấy màn trước); hai phần
dùng chung adapter của `h2-train`, tệp mã riêng.

## 5. Kết quả

**Lượt nền trên DEV-v3 (14/12, chỉ để quyết định, cấm trích).** `runs/h2/dev_nen/`, KTC bootstrap cụm 600 tác vụ.

| nhóm | bước | lịch sử chuẩn | lịch sử tự sinh | chuẩn − tự sinh |
|---|---|---|---|---|
| tất cả | 2.223 | 71,61 | 69,01 | +2,61 [+1,38; +3,97] |
| chạm | 1.338 | 61,36 | 60,39 | +0,97 [−0,30; +2,25] |
| không chạm | 885 | 87,12 | 82,03 | +5,08 [+2,80; +7,63] |

Phần hụt 2,61 ≥ 1,5 nên G1 đọc theo luật chính: H2 − tự sinh ≥ +1,0 trên toàn bộ bước và ≥ 0 ở bước chạm. Phần hụt trên DEV nhỏ hơn
tập kiểm (4,33), và ở bước chạm gần như không còn chỗ để đo, nên dấu ở bước chạm chỉ là ràng buộc không gây hại.

**Lượt huấn luyện:** `h2-train` dừng ở bước 333/1.000 lúc 11:35 ngày 14/12 vì một trong hai mẫu ep2692 s13, ep15328 s3 cho loss không hữu
hạn. Lượt `h2a-mot` (chỉ nhận màn trước) dừng ở đúng bước đó; hai cặp màn này mở ra bình thường, nên nguyên nhân nhiều khả năng là tràn số fp16
do nội dung ảnh. `h2-train-2` nối tiếp từ điểm lưu bước 300, dùng `harness/h2_tiep.py`: mẫu như vậy đóng góp gradient 0, quá 20 mẫu trên một
GPU thì dừng. Cách xử lý này giống nhánh một màn. Tốc độ 22,8 s/bước, VRAM 9,9 GiB.
