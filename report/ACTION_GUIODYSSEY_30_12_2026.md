# GUIOdyssey: chấm thẳng trên bộ dữ liệu thứ hai ngoài AitZ (30/12/2026)

User 30/12: "Okay note vô thành những phần việc cần làm". Phạm vi: chỉ chấm thẳng (không train lại).

**Trạng thái (30/12, 19:20):** G1–G4 xong (`trangphuongngoc/ody-test-build-cpu`, 1,03 h CPU). Kết quả ở `runs/guiodyssey/build_30_12/`, ảnh ở `runs/guiodyssey/zip_30_12/`. Đừng đẩy lại. Phần GPU (G5, G6) chưa chạy.

**Đã từng xét và loại ngày 26/10** (report/320 §6.6): câu từng bước do GPT-4o viết và bài gốc không nói có kiểm chất lượng từng câu, nên kém tin cậy hơn AitZ. Lý do đó vẫn đúng. Điểm khác lần này là G5 đo thẳng độ tin cậy của câu chuẩn trước, dưới 50% thì dừng. User đã được nói rõ việc này và 30/12 vẫn duyệt chạy ("Làm việc 1 với 2 luôn nha"). Đẩy `trangphngngc/ody-cham-t-1` lúc 21:32 (trần 3,4 h; hết giờ thì nối tiếp bằng `ody-cham-t-2` sau 2/1). Mã: `_bundles/guiodyssey/cham/make_k.py`.

## 1. Câu hỏi

Mức tăng của mô hình (SA-SPICE-v3 so với SFT tiếp và S1) có giữ được trên bộ dữ liệu khác AndroidControl không. Trên AitZ, GRPO-SPICE không giữ được: 37,28 so với S1 37,79 (report/320 §6).

## 2. Bộ dữ liệu

GUIOdyssey, Lu et al., ICCV 2025, tr. 22404–22414. Kho **`hflqf88888/GUIOdyssey`** (bản mới, 8.334 tác vụ); không dùng `OpenGVLab/GUI-Odyssey` (bản cũ, 7.735 tác vụ, không có hộp). Giấy phép CC BY 4.0.

| mục | số | nguồn |
|---|---|---|
| tác vụ · app · bước trung bình | 8.334 · 212 · 15,3 | bài báo |
| chia `random_split` | 6.668 train / 1.666 test | [đo] tệp split |
| chia `app_split` | 7.165 / 1.169 | [đo] |
| 150 tác vụ test lấy ngẫu nhiên | 2.305 bước; 1.455 bước chạm có hộp (9,7 mỗi tác vụ); 0 bước thiếu câu; câu ở bước chạm trung bình 7,6 từ | [đo] |
| ảnh | 86,3 GB, 9 phần zip | [đo] |

Trường dùng: `task_info.instruction` (mục tiêu) · `low_level_instruction` (câu chuẩn) · `info` (điểm chạm) · `sam2_bbox` (hộp). Toạ độ chuẩn hoá 0–1000. `CLICK` có thể mang `KEY_HOME`, `KEY_BACK`, `KEY_APPSELECT` thay cho toạ độ: phải loại khỏi bước chạm.

## 3. Việc cần làm

- [x] **G1. Dựng tập test** (Kaggle CPU, không tốn hạn mức GPU). Từ phần test của `random_split`, lấy ngẫu nhiên theo **tác vụ** tới khoảng 1.500 bước chạm, hạt cố định, chốt danh sách trước khi có số. Bỏ Pixel Tablet và Pixel Fold khỏi tập chính vì khác khổ màn hình điện thoại; ghi số bước bị bỏ.
- [x] **G2. Lấy ảnh.** Đọc mục lục của bộ zip nhiều phần rồi tải đúng đoạn cần, tránh tải cả 86 GB [đo: thử 4 ảnh ở máy, 0,6–1,1 s mỗi ảnh, CRC khớp].
- [x] **G3. OCR** bằng `rapidocr_onnxruntime` 1.4.4 trong venv Python 3.12 (Kaggle Python 3.13 chỉ cài được 1.2.3), cùng luật với tập test AndroidControl; kiểm lại trên 20 ảnh cũ phải trùng 20/20.
- [x] **G4. Kiểm dữ liệu trước khi dùng GPU:** xem tay 30 bước (câu, điểm chạm, hộp có khớp nhau không); tỉ lệ hộp phủ quá nửa màn hình; điểm chạm có nằm trong hộp không.
- [ ] **G5. Cổng câu chuẩn** (T4, ~1 h [suy]): chấm riêng câu chuẩn trước. Dưới 50% executability thì dừng, vì câu do GPT-4o viết không đủ rõ cho bộ trỏ, và so sánh giữa các mô hình sẽ nhiễu.
- [ ] **G6. Sinh câu và chấm** (T4×2, ~5–7 h [suy]): S1/101, SFT tiếp, SA-SPICE-v3 ck400. Thêm GRPO-SPICE và SFT-v3 nếu còn giờ. Lịch sử là câu chuẩn các bước trước, như mọi tập khác.
- [ ] **G7. Độ đo văn bản** (CPU).
- [ ] **G8. Ghi kết quả** vào report/320, report/334, `HUONG_DA_THU.md`.

### 3.1 Kết quả G1–G4 (30/12)

- 146 tác vụ, 2.292 bước, **1.502 bước chạm**, 100 app; hạt 101. Duyệt 219 tác vụ, bỏ 39 Pixel Fold và 34 Pixel Tablet. Đủ 2.292/2.292 ảnh, đúng CRC.
- OCR 1.4.4 trùng 20/20 ảnh tập kiểm cũ; đủ 2.292 ảnh.
- **Hộp SAM2 không dùng được cho tiêu chí hộp phần tử:** điểm chạm nằm trong hộp ở 1.333/1.502 bước (88,7%); 39 hộp phủ hơn 20% màn, 13 hộp phủ quá nửa. Xem ảnh thấy nhiều hộp chỉ ôm một mẩu chữ (ảnh 4, 15, 19, 29), hộp khác ôm cả thanh công cụ hay cả hộp thoại (9, 12, 23). ⇒ **không báo D.3 trên bộ này**.
- **Câu chuẩn, xem 30 bước (trợ lý xem, một người):** 3 bước câu sai hẳn so với điểm chạm: ảnh 6 (câu "Save", chạm vào gợi ý dán chữ), 21 (câu nói biểu tượng Maps ở góc dưới trái, chạm vào gợi ý tìm kiếm), 26 (câu nói mũi tên, chạm vào dòng chữ). Vài câu đúng nhưng không nêu đích, ví dụ ảnh 5 "Set the hour on the alarm clock dial", ảnh 25 "Confirm the label for the alarm". Mẫu 30 nhỏ: 3/30 ứng với khoảng 2–27% (Clopper–Pearson 95%).

## 4. Cách đọc, chốt trước khi có số

- Phép so chính: **SA-SPICE-v3 − SFT tiếp**, executability, bootstrap theo cụm (tác vụ và app). Phép so phụ: SA-SPICE-v3 − S1.
- KTC 95% trên 0: được viết "mức tăng giữ được trên GUIOdyssey khi không train lại". Chứa 0 hoặc dưới 0: viết đúng như vậy và để ở phần giới hạn.
- Báo kèm số của câu chuẩn trên cùng tập.
- **Sửa trước khi có số (30/12, 21:30):** bộ này không có cây trợ năng nên không có danh sách nút, vì vậy không tính được điều kiện Voronoi. Số chính trên GUIOdyssey là *đúng loại thao tác, không đảo nghĩa, lệch không quá 14% mỗi chiều*; không gọi là Exec-Voronoi và không đặt cạnh số 61,21 của AndroidControl. Cổng 50% cũng áp trên tiêu chí này. Tiêu chí này lỏng hơn, nên câu chuẩn đạt cổng dễ hơn.

## 5. Phải khai

- Câu chuẩn do **GPT-4o** viết, không phải người. AndroidControl vẫn là bộ chính.
- Hộp do **SAM2** tạo; đã thấy hộp phủ gần cả màn hình ở bước gõ văn bản. Vì vậy executability là số chính, tiêu chí hộp phần tử chỉ báo kèm.
- Aguvis-7B đã học GUIOdyssey ⇒ **không** đưa Aguvis vào bảng này.
- Chưa kiểm UGround và UI-Venus có học GUIOdyssey không; phải tra trước khi viết vào bài.

## 6. Bộ đã xem và không chọn

| bộ | lý do |
|---|---|
| MoTIF (bản HF `cjfcsjt/MoTIF-automation`: 10.900 + 1.344 bước) | câu mơ hồ kiểu "press the item at the top left corner", nhiều câu không nêu tên phần tử |
| LearnGUI (2.401 tác vụ, 31.638 bước trong `low_level_instructions.json`) | khuôn câu "On X screen, click Y, to Z"; dựng lại từ AMEX; [suy] câu do mô hình sinh |
| CMGUI (18k tác vụ) | app tiếng Trung; chưa thấy câu từng bước |
| AMEX | không có câu từng bước |

## 7. Kết quả tạm (31/12/2026, 08:15)

- **Cổng câu chuẩn: ĐẠT.** Câu chuẩn 69,04 trên 1.502 bước chạm, ngưỡng 50 (kernel `trangphngngc/ody-cham-t-1`). Tiêu chí: đúng loại thao tác, không đảo nghĩa, lệch không quá 14%; **không có Voronoi**, nên không đặt cạnh 61,21 hay 75,73 của AndroidControl.
- Kiểm trong kernel: kiểm bộ chấm 10/10; sinh lại 20 bước AndroidControl trùng 16 (S1), 19 (SFT tiếp), 20 (SA-SPICE-v3).
- Câu của ba mô hình đã đủ 1.502 bước mỗi mô hình. Điểm mới có 1.133 bước (SFT tiếp), 926 bước (SA-SPICE-v3), 0 bước (S1). **Chưa đủ nên chưa đọc điểm mô hình.**
- Đang chấm nốt ở `uyenle0712/ody-cham-u-2`, đừng đẩy lại. Tệp thô: `runs/guiodyssey/cham_30_12/out/`.
