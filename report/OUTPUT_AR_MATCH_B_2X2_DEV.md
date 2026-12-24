# OUTPUT · AR, MATCH+B 2×2 trên DEV: đã có số DEV của đủ bốn ô (một seed, ck400)

Cập nhật 25/12/2026 06:28 giờ VN, theo `ACTION_AR_MATCH_B_KIEM_CHAM_VA_BO_SUNG_2_NHANH_23_12_2026.md`. Mọi số DEV trong file này là **[DEV nội bộ, không trích vào bài]**.
Ký hiệu: SFT = SFT-cont · M = MATCH T4 · MB = MATCH+B · A = AR · AB = AR+B T4. Bốn ô GRPO dùng ck400, seed 101.

## 1. Trạng thái

| phần | trạng thái | ghi chú |
|---|---|---|
| A1. Bộ mã, manifest, SHA-256 đầu vào | ĐÃ CHẠY | bốn SHA-256 khớp; hai manifest G1 chỉ khác `arm` và `can_bang`; không thấy lượt AR hay MATCH+B nào trong REPO và trên ba tài khoản Kaggle |
| A2. Tái lập ba mốc | ĐÃ CHẠY | khớp mọi số trong ACTION, kể cả 105 / 104 / 43 / 48 và ba KTC của AB − M |
| A3. Phiếu kiểm mù | ĐÃ CHẠY phần tạo phiếu | 120 câu: 60 kiểm chung, 60 soi lỗi (đủ 10 mỗi nhóm, 5 khớp log và 5 lệch log) |
| A3. Người đọc gán nhãn | CHƯA CHẠY | **CHƯA KIỂM ĐỊNH BẰNG NGƯỜI**; AI không gán nhãn thay |
| A4. Mã train G1, selftest, replay | ĐÃ CHẠY | MD5 `d4aa9a32…` khớp manifest; 8/8 tệp mã giống bản trong `ar-spice-g1-t2-2/` |
| A4. Bản sao hai builder | ĐÃ CHẠY | notebook train chỉ có `AR,MATCH+B`; builder DEV thử bằng điểm lưu G1 thế chỗ, chưa có notebook thật |
| B. Train hai ô thiếu | ĐÃ CHẠY | người dùng duyệt chạy thử một seed ngày 23/12; hai phiên, 11,05 + 6,7 giờ GPU; cả hai nhánh dừng ở ck400 |
| C. Chấm DEV hai ô mới | ĐÃ CHẠY | xong ngày 24/12, 3,4 giờ; mỗi nhánh đủ 2.223 câu và 1.338 bước chạm có điểm; câu sinh thử trùng G1 3/3; UGround tải từ Hugging Face |

## 2. Kết quả bốn ô và mốc SFT

Đọc nhanh, tất cả là một seed trên DEV:

- **Phép so ưu tiên AB − MB trên F1 Back: −0,89 [−5,11; +4,17]**, KTC chứa 0. Khi có B, thêm AR làm tăng độ nhạy Back (+5,50) nhưng giảm độ chính xác Back (−5,89), và giảm Exec-Voronoi 1,79 điểm [−2,70; −0,92].
- A − M (AR khi không có B): F1 Back +1,61 [−2,37; +6,04]; Exec-Voronoi −1,20 [−1,99; −0,44].
- MB − M (B khi không có AR): F1 Back +3,01 [−0,54; +7,10]; Exec-Voronoi −0,37 [−1,04; +0,28].
- AB − A (B khi có AR): F1 Back +0,51 [−3,25; +5,22]; Exec-Voronoi −0,97 [−1,69; −0,31].
- Tương tác: F1 Back −2,50 [−8,00; +3,31]; mọi cột đều có KTC chứa 0.
- So với SFT, không ô GRPO nào có F1 Back cao hơn; M và A thấp hơn với KTC không chứa 0.
- Hai ô có AR đổi nhiều câu chạm thành cuộn hơn: 42 (A) và 47 (AB) bước click bị nhận là cuộn, so với 23 (M), 28 (MB) và 21 (SFT).

KTC chứa 0 không có nghĩa là hai nhánh ngang nhau. KTC chỉ tính dao động do chọn package, không tính dao động giữa các lượt train; hai lượt MATCH cùng công thức đã lệch nhau 8,04 điểm F1 Back và 1,05 điểm Exec-Voronoi (mục 4.4).

#### Năm nhánh, ck400 với bốn ô GRPO [DEV nội bộ, không trích vào bài]

| nhánh | Back TP / FP / FN | F1 Back | FP Back/1.000 âm | F1 Back, tính cả back_ui | F1 cuộn | M5 | M8 | GA | Exec-Box | Exec-Voronoi | Box-log-v1 (chẩn đoán) | click thành Back | click thành cuộn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SFT | 87 / 33 / 22 | 75,98 | 15,61 | 75,86 | 83,58 | 83,98 | 57,85 | 71,08 | 70,33 | 62,93 | 69,43 | 20 | 21 |
| M | 75 / 26 / 34 | 71,43 | 12,30 | 71,96 | 83,54 | 83,10 | 57,29 | 71,75 | 71,00 | 63,60 | 70,03 | 13 | 23 |
| MB | 83 / 31 / 26 | 74,44 | 14,66 | 74,34 | 84,15 | 83,88 | 57,79 | 71,23 | 70,40 | 63,23 | 69,36 | 18 | 28 |
| A | 84 / 37 / 25 | 73,04 | 17,50 | 72,96 | 83,70 | 83,55 | 57,58 | 70,63 | 69,66 | 62,41 | 68,61 | 22 | 42 |
| AB | 89 / 44 / 20 | 73,55 | 20,81 | 73,25 | 83,50 | 83,37 | 58,77 | 69,73 | 68,68 | 61,43 | 67,49 | 27 | 47 |

#### Chênh và tương tác, KTC 95% ghép cặp theo 275 package, 10.000 lần, seed 20261223 [DEV nội bộ, không trích vào bài]

| phép so | F1 Back | P Back | R Back | FP Back/1.000 âm | F1 cuộn | M5 | M8 | GA | Exec-Box | Exec-Voronoi | lượt không xác định (lớn nhất) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AB − MB | -0,89 [-5,11; +4,17] | -5,89 [-10,50; -1,81] | +5,50 [+0,88; +11,97] | +6,15 [+3,00; +9,91] | -0,66 [-2,64; +1,21] | -0,51 [-1,60; +0,67] | +0,99 [-0,82; +4,29] | -1,49 [-2,45; -0,55] | -1,72 [-2,69; -0,78] | -1,79 [-2,70; -0,92] | 0 |
| A − M | +1,61 [-2,37; +6,04] | -4,84 [-9,59; -0,60] | +8,26 [+3,39; +14,29] | +5,20 [+2,48; +8,40] | +0,15 [-2,44; +2,37] | +0,46 [-0,66; +1,57] | +0,28 [-0,41; +0,98] | -1,12 [-1,95; -0,31] | -1,35 [-2,20; -0,54] | -1,20 [-1,99; -0,44] | 0 |
| AB − A | +0,51 [-3,25; +5,22] | -2,50 [-6,53; +1,51] | +4,59 [+0,00; +10,83] | +3,31 [+0,00; +6,91] | -0,20 [-1,17; +0,80] | -0,18 [-1,16; +0,95] | +1,19 [-0,62; +4,58] | -0,90 [-1,79; -0,08] | -0,97 [-1,87; -0,15] | -0,97 [-1,69; -0,31] | 0 |
| MB − M | +3,01 [-0,54; +7,10] | -1,45 [-5,52; +2,36] | +7,34 [+2,78; +12,96] | +2,37 [+0,00; +5,02] | +0,61 [-0,84; +1,96] | +0,79 [-0,08; +1,71] | +0,49 [-0,05; +1,07] | -0,52 [-1,23; +0,14] | -0,60 [-1,33; +0,08] | -0,37 [-1,04; +0,28] | 0 |
| AB − M | +2,13 [-3,59; +8,49] | -7,34 [-13,16; -1,77] | +12,84 [+6,31; +20,24] | +8,51 [+4,61; +12,99] | -0,05 [-2,81; +2,36] | +0,27 [-1,15; +1,75] | +1,48 [-0,45; +4,85] | -2,02 [-3,07; -1,04] | -2,32 [-3,39; -1,33] | -2,17 [-3,08; -1,32] | 0 |
| A − SFT | -2,94 [-5,88; -0,33] | -3,08 [-7,11; +0,70] | -2,75 [-6,11; +0,00] | +1,89 [-1,00; +4,88] | +0,12 [-2,58; +2,49] | -0,43 [-1,55; +0,56] | -0,27 [-0,97; +0,35] | -0,45 [-1,52; +0,61] | -0,67 [-1,77; +0,39] | -0,52 [-1,54; +0,49] | 0 |
| MB − SFT | -1,54 [-4,44; +1,10] | +0,31 [-2,44; +3,50] | -3,67 [-7,52; -0,84] | -0,95 [-3,34; +1,02] | +0,58 [-1,22; +2,23] | -0,10 [-1,01; +0,80] | -0,06 [-0,63; +0,50] | +0,15 [-0,66; +0,98] | +0,07 [-0,73; +0,90] | +0,30 [-0,58; +1,22] | 0 |
| AB − SFT | -2,43 [-5,95; +1,18] | -5,58 [-9,70; -2,13] | +1,83 [-2,02; +6,38] | +5,20 [+2,39; +8,60] | -0,08 [-3,00; +2,49] | -0,61 [-1,75; +0,45] | +0,93 [-0,99; +4,38] | -1,35 [-2,48; -0,24] | -1,64 [-2,82; -0,52] | -1,49 [-2,60; -0,41] | 0 |
| M − SFT | -4,55 [-9,58; -0,18] | +1,76 [-2,71; +6,32] | -11,01 [-17,58; -5,51] | -3,31 [-6,47; -0,51] | -0,03 [-1,19; +1,19] | -0,88 [-2,10; +0,28] | -0,55 [-1,31; +0,18] | +0,67 [-0,23; +1,61] | +0,67 [-0,23; +1,61] | +0,67 [-0,29; +1,64] | 0 |
| tương tác (AB − MB) − (A − M) | -2,50 [-8,00; +3,31] | -1,05 [-6,48; +4,50] | -2,75 [-10,62; +5,66] | +0,95 [-3,00; +4,94] | -0,81 [-2,22; +0,80] | -0,97 [-2,27; +0,40] | +0,70 [-1,25; +4,10] | -0,37 [-1,34; +0,60] | -0,37 [-1,34; +0,61] | -0,60 [-1,53; +0,33] | 0 |

#### Số bước đổi theo từng cặp [DEV nội bộ, không trích vào bài]

| phép so | bước đổi lớp | từ click của nhánh sau | click thành Back | click thành cuộn | sai thành đúng | đúng thành sai | GA được / mất | Exec-Box được / mất | Exec-Voronoi được / mất |
|---|---|---|---|---|---|---|---|---|---|
| AB − MB | 74 | 74 | 19 | 38 | 26 | 38 | 14 / 34 | 13 / 36 | 9 / 33 |
| A − M | 75 | 70 | 20 | 42 | 32 | 32 | 9 / 24 | 8 / 26 | 9 / 25 |
| AB − A | 44 | 40 | 14 | 13 | 14 | 19 | 11 / 23 | 11 / 24 | 9 / 22 |
| MB − M | 33 | 31 | 14 | 15 | 18 | 11 | 8 / 15 | 8 / 16 | 8 / 13 |
| AB − M | 105 | 104 | 33 | 53 | 43 | 48 | 12 / 39 | 11 / 42 | 7 / 36 |
| A − SFT | 70 | 58 | 3 | 46 | 28 | 33 | 23 / 29 | 21 / 30 | 21 / 28 |
| MB − SFT | 40 | 26 | 0 | 20 | 19 | 17 | 17 / 15 | 16 / 15 | 18 / 14 |
| AB − SFT | 92 | 89 | 13 | 57 | 35 | 45 | 22 / 40 | 21 / 43 | 21 / 41 |
| M − SFT | 44 | 13 | 0 | 6 | 18 | 23 | 27 / 18 | 26 / 17 | 25 / 16 |

Ví dụ bước M và A khác loại thao tác (câu nguyên văn, chọn tay để minh hoạ, không phải mẫu ngẫu nhiên):

| bước | mã log | câu chuẩn | M | MB | A | AB |
|---|---|---|---|---|---|---|
| (4420, 0) | navigate_back | Go back to the previous page. | Click on the camera icon at the top right corner of the screen. | Go back to the previous page | Go back to the previous screen | Go back to the previous page. |
| (3022, 0) | scroll | Swipe up on the screen | Click on the Black formal shirt to view the details of this shirt | Swipe up to view the Black formal shirt | Swipe up to view the Black formal shirt | Swipe up to view the Black formal shirt |
| (847, 0) | click | Click on the Customize option | Click on the Customize tab | Click on the Customize tab | Swipe down to view the add to cart option | Swipe down to view the add to cart option |
| (5327, 0) | click | Click on the share icon at the top right corner of the screen. | Click on the share icon at the top right corner of the screen | Click on the share icon at the top right corner of the screen | Go back to the previous page | Go back to the previous page |

M5 và M8 lấy F1 = 0 cho lớp không có câu dự đoán hoặc mã log nào, như `cham_dev.py`.

## 3. Kiểm mù bộ nhận diện

CHƯA KIỂM ĐỊNH BẰNG NGƯỜI. Phiếu chỉ có ID, câu đã che thông tin nhạy cảm, ô chọn thao tác và ba cờ. Bảng đối chiếu để ở thư mục khác. Khi có `nhan.csv`, `phieu_mu.py --doc` đối chiếu riêng bộ chấm với người đọc và log với người đọc; mẫu soi lỗi không dùng để ước lượng tỷ lệ lỗi.
Số cặp (bước, câu) đủ điều kiện mỗi nhóm: Back hệ thống/nút Back 203 · cuộn/chạm 413 · nhấn giữ 18 · mở app 245 · chạm/nhập 255 · Wait/lặp lịch sử 464.

## 4. Chuẩn bị chạy (viết trước khi train, giữ để đối chiếu)

### 4.1. Tài sản

| tài sản | tình trạng |
|---|---|
| Ảnh và OCR TRAIN, `train_v3.jsonl`, adapter S1, `sft_final`, mã | đủ; dataset riêng tư `ar-spice-v1` của lượt G1 vẫn còn trên tài khoản đã chạy G1, không phải tải lên lại. Notebook so MD5 từng tệp mã và dữ liệu |
| Ảnh và OCR DEV | đủ; dataset riêng tư `ar-dev-v3` còn trên hai tài khoản khác. Chấm DEV cùng tài khoản với train thì phải tải 1,4 GB lên |
| Java 8, SPICE, CoreNLP | như G1: Java cài bằng apt, jar CoreNLP từ dataset riêng tư có sẵn |
| Qwen2.5-VL-3B-Instruct | lấy từ Kaggle Models `qwen-lm/qwen2.5-vl/transformers/3b-instruct/2`, không qua Hugging Face. Hai trọng số và 7 tệp nhỏ trùng SHA-256 với bản Hugging Face cục bộ (revision `66285546…`); `generation_config.json` và `preprocessor_config.json` khác nên nhúng bản cục bộ. Lệch thì dừng |
| Cây trợ năng DEV | cắt từ tệp cục bộ, 1.338 mục, giống bản gốc từng byte, 4,9 MB; phải tải lên trong dataset riêng tư mới |
| UGround-V1-2B | **THIẾU**: máy này chỉ có tệp cấu hình, tìm trên Kaggle Models không thấy. G1 tải từ Hugging Face, revision `ea7109f9…` |

### 4.2. Dự toán

| đợt | G1 thực tế | hạn mức | chi phí |
|---|---|---|---|
| Train phiên 1 | 11,0 giờ T4×2, tới ck250 | 30 giờ GPU mỗi tài khoản, cả ba còn đủ 30 giờ, làm mới 07:00 ngày 26/12 giờ VN | 0 đồng |
| Train phiên 2 | 11,3 giờ, tới ck500 | như trên | 0 đồng |
| Chấm DEV hai nhánh | 3,7 giờ | như trên | 0 đồng |

Cộng khoảng 26 giờ, vừa một tài khoản trong một tuần hạn mức. Phiên 2 cần đưa điểm lưu của phiên 1 vào dataset riêng tư.

### 4.3. Khác G1

- Trọng số Qwen lấy từ Kaggle Models và bật chế độ offline; cùng SHA-256 nên không đổi mô hình. Bản offline mới kiểm phần nạp processor và cấu hình trên CPU, chưa kiểm nạp trọng số trên Kaggle.
- Notebook train vẫn cài gói qua pip và Java qua apt như G1. TRL, Transformers, PEFT bị khoá phiên bản; torch theo image của Kaggle (G1: 2.11.0+cu130), có thể đã đổi, notebook in ra để đối chiếu.
- Hai ô mới chạy sau hai ô G1 khoảng hai tuần, nên chênh AB − MB và A − M lẫn cả khác biệt giữa hai lượt chạy.

### 4.4. Điều nên biết trước khi duyệt

- M (T4) và MATCH L4 cùng công thức, cùng seed, cùng ck400 đã lệch nhau 1,05 điểm Exec-Voronoi (63,60 và 64,65), còn F1 Back lệch 8,04 điểm (71,43 và 63,39). Hai lượt này khác loại GPU, nên đây chỉ là cỡ tham khảo.
- KTC của AB − M trên F1 Back rộng khoảng ±6 điểm vì DEV chỉ có 109 bước Back. Với một seed, chênh F1 Back dưới mức đó có thể không phân định được. KTC theo package cũng không tính dao động giữa các lượt train.

### 4.5. Kiểm mã G1

```text
✅ selftest ar_grpo ĐẠT (ar-spice-1: tap/wait = SPICE-MATCH, rỗng 0, back, scroll, w_k, ×w_k, 4 arm, LAST)
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139
✅ replay ar_grpo ĐẠT: khớp mọi số mục 5.2
```

## 5. Chờ người dùng và chat phân tích quyết định

1. Đọc kết quả 2×2 ở mục 2 và quyết việc tiếp theo. File này không chọn nhánh thắng.
2. Có chạy thêm seed hay không. Một seed không tách được chênh F1 Back cỡ này khỏi dao động giữa các lượt train.
3. Thước chạm chính là Exec-Box hay Exec-Voronoi: chưa chốt trước khi có số mới. Hai thước cho cùng dấu và cùng kết luận KTC ở mọi phép so trong bảng.
4. Giới hạn Back báo thừa và mức giảm điểm chạm chấp nhận được: chưa đặt.
5. Kiểm mù bộ nhận diện: phiếu có sẵn, chưa ai gán nhãn.

## 6. Tái lập

Python 3.12.3, NumPy 2.4.4, chỉ CPU. `REPO` là clone, `W` là thư mục làm việc ngoài clone.

```bash
python -B REPO/_bundles/ar_b_23_12/cham_dev.py --repo REPO --khong-cu --nhanh SFT=REPO/runs/sa_spice_v3/dev/a/dev_sftcont.jsonl \
  --nhanh M=REPO/runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl --nhanh AB=REPO/runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl --so AB-M --so AB-SFT --so M-SFT
# phụ lục A: thêm --nhanh A=NEW/dev_ar_ck400.jsonl --nhanh MB=NEW/dev_matchpb_ck400.jsonl --so AB-MB --so A-M --so AB-A --so MB-M --so A-SFT --so MB-SFT
python -B W/doc_2x2.py --repo REPO --moi NEW
python -B W/phieu_mu.py --repo REPO --tao             # và --doc nhan.csv
python -B W/builder/va.py REPO                        # dựng hai bản sao builder
REPO=REPO ARMS="AR,MATCH+B" SEED=101 CAT_H=11 python -B W/builder/make_k4_2x2.py <tài khoản> ar-spice-2x2-t2-1
REPO=REPO UGROUND=hf CK_AR=<thư mục điểm lưu mới> python -B W/builder/make_k_2x2.py <tài khoản> <tên kernel> ar_ck400 matchpb_ck400
```

| tệp | SHA-256 |
|---|---|
| REPO/runs/sa_spice_v3/split/train_v3.jsonl | aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa |
| REPO/runs/sa_spice_v3/split/dev_v3.jsonl | 58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6 |
| REPO/_bundles/ar_b_23_12/eval_action_v1.py | 5cc8d784b6a59f077354cb935bfcb73366ac93ad54235980bcb0cad8dde68e8b |
| REPO/_bundles/ar_b_23_12/cham_dev.py | dc72a616c2969fb663ae6f05eeff9f4aaeb6a4f0242093565c7a04a8503edf38 |
| REPO/harness/ar_grpo.py | f1a1ab768aa779a6a83e8f33597b432e4dbb11015ae7f28713ba574c207f5406 |
| REPO/runs/sa_spice_v3/dev/a/dev_sftcont.jsonl | d5571acb7f812483fac1236a7fb2a5327b9c4f2de53a97eb49fff737ffc95c59 |
| REPO/runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl | 71df75c8cc4d7d462682ba9bca830276d4985c0b016267a0eb432b5481c1c0eb |
| REPO/runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl | 657ab74faeb879ebe9e4568b132fc40ddb04ca12f17dbc0244ba4a36c2dba82d |
| W/doc_2x2.py | e8c7a622b015371a5db2eb613d6944801703f49acb3eec4699fdadd8052291e2 |
| W/phieu_mu.py | aa3bd48acfd85306ba7f507f34b28e9a303203c005d4024abba9cae32b8f4e3e |
| W/builder/va.py | da7118fc0e71e12b0dc5bacf3c8c81aecc7dd25879f3b159870efe8ed20ba623 |
| W/builder/make_k4_2x2.py | cbfdd323011f7619756760ab56fb816ba64f8a8c1bf297e1accdd8f2cdf59ae9 |
| W/builder/make_k_2x2.py | 6e96109606d79a93a9c4cc687077f46b0a548ff3fa20807ebcb346a8de1096aa |

Sự cố: bản sao builder DEV đầu tiên vẫn có thể tự tải cây trợ năng, vì tiến trình notebook nạp `huggingface_hub` trước khi bật offline; đã sửa bằng cách trỏ thẳng vào tệp cục bộ. Phiên train v1 dừng sau 2 phút vì `generation_config.json` của Kaggle Models khác bản G1 (có `top_k: 1`); phép so SHA-256 chặn trước khi train. Bản v2 bị đẩy nhầm với notebook cũ, chưa sửa. Bản v3 nhúng hai tệp cấu hình cục bộ và chạy hết trần 11 giờ (11,05 giờ GPU).

Kiểm log phiên 1: `ar_grpo.py` khớp MD5 G1, `prompt_keys.json` trùng G1, manifest chỉ khác `arm` và `can_bang`, kiểm hoà 3/3, mọi trọng số ở các điểm lưu hữu hạn. KL cuối / trung bình 20 bước / max: AR 0,0055 / 0,0186 / 0,0745; MATCH+B 0,0026 / 0,0049 / 0,0118.

Sự cố đã báo: `grad_norm` là nan ở bước 18 (AR), bước 4 và 8 (MATCH+B). Hệ số của GradScaler còn 32768 và 16384, bộ đếm 257 và 242, khớp với việc mỗi lần nan bộ này giảm hệ số một nửa và bỏ qua lần cập nhật đó. Lượt G1 cũng có: MATCH ở bước 57, AR+B ở bước 4, 8 và 131. ACTION yêu cầu gặp giá trị không hữu hạn thì dừng và báo, nên đã báo và hỏi; người dùng đồng ý chạy tiếp ngày 24/12.
 Dữ liệu tải lên thêm trong đợt này là điểm lưu của hai nhánh mới (hai dataset riêng tư); ảnh và câu dùng dataset riêng tư có sẵn.

Khác ACTION: phiên 2 dự kiến dừng khi cả hai nhánh có ck400 thay vì chạy tới 500 cập nhật, theo yêu cầu chạy tối thiểu của người dùng. Learning rate hằng số sau 10 bước đầu nên việc dừng sớm không đổi điểm lưu ck400. Phiên 2 đã chạy đúng như vậy: nối tiếp từ ck275 (AR) và ck250 (MATCH+B), dừng khi có ck400, hết 6,7 giờ GPU. Trọng số ck400 hữu hạn, manifest và prompt_keys khớp G1. KL trung bình 20 bước cuối của phiên là 0,0176 (AR) và 0,0098 (MATCH+B). AR có thêm một `grad_norm` nan ở bước 357; GradScaler bỏ qua bước này (scale giảm từ 32768 xuống 16384, bộ tối ưu dừng ở 398 trên 400 bước), cùng loại với các bước nan ở phiên 1. Phiên chấm DEV chạy trên tài khoản đã có sẵn ảnh DEV nên không tải lại 1,4 GB ảnh.

## Phụ lục A. Đầu ra đầy đủ của cham_dev.py cho năm nhánh

#### Tệp dự đoán và tệp chấm chạm

| nhánh | số khoá | bước không chạm | gold lệch | loại lệch | package lệch | câu trống | khoá chạm | chạm: câu trống | chạm: thiếu điểm | chạm: thiếu hộp | sha256 dự đoán (16 ký tự) | sha256 raw (16 ký tự) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SFT | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | d5571acb7f812483 | 5956f8232138f5cc |
| M | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | 71df75c8cc4d7d46 | 596cd849e9710089 |
| AB | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | 657ab74faeb879eb | b1daf0c482d66384 |
| A | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | e264304053f79317 | a6ca2789b0aa6cd6 |
| MB | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | b32dc86f6cebbf17 | 9e32162127d026ad |

#### 1. Phân loại thao tác trên 2.223 bước, bộ chấm eval-action-v1 [DEV nội bộ, không trích vào bài]

| nguồn câu | Macro-F1 (8 lớp) | trung bình F1 5 lớp | unknown | multi | back_ui | mơ hồ | câu trống | cut96 |
|---|---|---|---|---|---|---|---|---|
| câu chuẩn | 70,41 | 93,61 | 9 | 0 | 10 | 96 | 0 | NA |
| SFT | 57,85 | 83,98 | 1 | 1 | 3 | 41 | 0 | 0 |
| M | 57,29 | 83,10 | 2 | 1 | 4 | 35 | 0 | 0 |
| AB | 58,77 | 83,37 | 4 | 1 | 1 | 86 | 0 | 0 |
| A | 57,58 | 83,55 | 3 | 1 | 3 | 41 | 0 | 0 |
| MB | 57,79 | 83,88 | 2 | 1 | 3 | 42 | 0 | 0 |

Macro-F1 gồm cả `navigate_home` (1 bước) và `long_press` (10 bước) nên rất dao động; lớp không có dự đoán đúng nào thì F1 = 0.

**câu chuẩn**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1305 | 0 | 0 | 19 | 2 | 0 | 0 | 0 | 2 | 1328 | 141 | 90,25 | 98,27 | 94,09 |
| long_press | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 90,91 | 100,00 | 95,24 |
| scroll | 0 | 0 | 284 | 0 | 1 | 0 | 0 | 0 | 5 | 290 | 6 | 97,93 | 97,93 | 97,93 |
| input_text | 9 | 0 | 0 | 133 | 0 | 0 | 0 | 0 | 1 | 143 | 30 | 81,60 | 93,01 | 86,93 |
| open_app | 4 | 0 | 0 | 0 | 166 | 0 | 0 | 0 | 0 | 170 | 29 | 85,13 | 97,65 | 90,96 |
| navigate_back | 2 | 0 | 0 | 0 | 0 | 107 | 0 | 0 | 0 | 109 | 2 | 98,17 | 98,17 | 98,17 |
| wait | 126 | 1 | 6 | 11 | 26 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**SFT**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1250 | 0 | 21 | 27 | 10 | 20 | 0 | 0 | 0 | 1328 | 227 | 84,63 | 94,13 | 89,13 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 53 | 0 | 229 | 0 | 1 | 7 | 0 | 0 | 0 | 290 | 29 | 88,76 | 78,97 | 83,58 |
| input_text | 15 | 0 | 0 | 128 | 0 | 0 | 0 | 0 | 0 | 143 | 35 | 78,53 | 89,51 | 83,66 |
| open_app | 4 | 0 | 0 | 0 | 162 | 4 | 0 | 0 | 0 | 170 | 38 | 81,00 | 95,29 | 87,57 |
| navigate_back | 15 | 0 | 2 | 0 | 5 | 87 | 0 | 0 | 0 | 109 | 33 | 72,50 | 79,82 | 75,98 |
| wait | 133 | 1 | 6 | 8 | 22 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**M**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1256 | 0 | 23 | 28 | 7 | 13 | 0 | 0 | 1 | 1328 | 237 | 84,13 | 94,58 | 89,05 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 52 | 0 | 231 | 0 | 1 | 6 | 0 | 0 | 0 | 290 | 32 | 87,83 | 79,66 | 83,54 |
| input_text | 13 | 0 | 0 | 130 | 0 | 0 | 0 | 0 | 0 | 143 | 37 | 77,84 | 90,91 | 83,87 |
| open_app | 6 | 0 | 0 | 0 | 159 | 5 | 0 | 0 | 0 | 170 | 34 | 82,38 | 93,53 | 87,60 |
| navigate_back | 27 | 0 | 3 | 0 | 4 | 75 | 0 | 0 | 0 | 109 | 26 | 74,26 | 68,81 | 71,43 |
| wait | 132 | 1 | 6 | 9 | 22 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**AB**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1208 | 0 | 47 | 32 | 12 | 27 | 0 | 0 | 2 | 1328 | 181 | 86,97 | 90,96 | 88,92 |
| long_press | 6 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 80,00 | 40,00 | 53,33 |
| scroll | 26 | 0 | 253 | 0 | 1 | 9 | 0 | 0 | 1 | 290 | 63 | 80,06 | 87,24 | 83,50 |
| input_text | 12 | 0 | 0 | 131 | 0 | 0 | 0 | 0 | 0 | 143 | 41 | 76,16 | 91,61 | 83,17 |
| open_app | 1 | 0 | 0 | 0 | 164 | 5 | 0 | 0 | 0 | 170 | 40 | 80,39 | 96,47 | 87,70 |
| navigate_back | 11 | 0 | 4 | 0 | 5 | 89 | 0 | 0 | 0 | 109 | 44 | 66,92 | 81,65 | 73,55 |
| wait | 125 | 1 | 12 | 9 | 22 | 2 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**A**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1227 | 0 | 42 | 26 | 10 | 22 | 0 | 0 | 1 | 1328 | 200 | 85,98 | 92,39 | 89,07 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 33 | 0 | 249 | 0 | 1 | 6 | 0 | 0 | 1 | 290 | 56 | 81,64 | 85,86 | 83,70 |
| input_text | 13 | 0 | 0 | 130 | 0 | 0 | 0 | 0 | 0 | 143 | 34 | 79,27 | 90,91 | 84,69 |
| open_app | 2 | 0 | 0 | 0 | 161 | 7 | 0 | 0 | 0 | 170 | 38 | 80,90 | 94,71 | 87,26 |
| navigate_back | 17 | 0 | 3 | 0 | 5 | 84 | 0 | 0 | 0 | 109 | 37 | 69,42 | 77,06 | 73,04 |
| wait | 128 | 1 | 11 | 8 | 22 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**MB**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1246 | 0 | 28 | 28 | 7 | 18 | 0 | 0 | 1 | 1328 | 217 | 85,17 | 93,83 | 89,29 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 44 | 0 | 239 | 0 | 1 | 6 | 0 | 0 | 0 | 290 | 39 | 85,97 | 82,41 | 84,15 |
| input_text | 13 | 0 | 0 | 130 | 0 | 0 | 0 | 0 | 0 | 143 | 37 | 77,84 | 90,91 | 83,87 |
| open_app | 5 | 0 | 0 | 0 | 160 | 5 | 0 | 0 | 0 | 170 | 35 | 82,05 | 94,12 | 87,67 |
| navigate_back | 18 | 0 | 3 | 0 | 5 | 83 | 0 | 0 | 0 | 109 | 31 | 72,81 | 76,15 | 74,44 |
| wait | 130 | 1 | 8 | 9 | 22 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

#### 2. Bảng Back, mẫu số 109 bước Back và 2.114 bước khác [DEV nội bộ, không trích vào bài]

| nguồn câu | cách chấm | TP | FP | FN | TN | P | R | F1 | FP/1.000 bước âm |
|---|---|---|---|---|---|---|---|---|---|
| câu chuẩn | eval-action-v1 (chính) | 107 | 2 | 2 | 2112 | 98,17 | 98,17 | 98,17 | 0,95 |
| câu chuẩn | độ nhạy: back_ui tính là Back | 107 | 12 | 2 | 2102 | 89,92 | 98,17 | 93,86 | 5,68 |
| câu chuẩn | bộ cũ canon_action, strict_back=True | 107 | 16 | 2 | 2098 | 86,99 | 98,17 | 92,24 | 7,57 |
| SFT | eval-action-v1 (chính) | 87 | 33 | 22 | 2081 | 72,50 | 79,82 | 75,98 | 15,61 |
| SFT | độ nhạy: back_ui tính là Back | 88 | 35 | 21 | 2079 | 71,54 | 80,73 | 75,86 | 16,56 |
| SFT | bộ cũ canon_action, strict_back=True | 88 | 37 | 21 | 2077 | 70,40 | 80,73 | 75,21 | 17,50 |
| M | eval-action-v1 (chính) | 75 | 26 | 34 | 2088 | 74,26 | 68,81 | 71,43 | 12,30 |
| M | độ nhạy: back_ui tính là Back | 77 | 28 | 32 | 2086 | 73,33 | 70,64 | 71,96 | 13,25 |
| M | bộ cũ canon_action, strict_back=True | 77 | 30 | 32 | 2084 | 71,96 | 70,64 | 71,30 | 14,19 |
| AB | eval-action-v1 (chính) | 89 | 44 | 20 | 2070 | 66,92 | 81,65 | 73,55 | 20,81 |
| AB | độ nhạy: back_ui tính là Back | 89 | 45 | 20 | 2069 | 66,42 | 81,65 | 73,25 | 21,29 |
| AB | bộ cũ canon_action, strict_back=True | 89 | 46 | 20 | 2068 | 65,93 | 81,65 | 72,95 | 21,76 |
| A | eval-action-v1 (chính) | 84 | 37 | 25 | 2077 | 69,42 | 77,06 | 73,04 | 17,50 |
| A | độ nhạy: back_ui tính là Back | 85 | 39 | 24 | 2075 | 68,55 | 77,98 | 72,96 | 18,45 |
| A | bộ cũ canon_action, strict_back=True | 85 | 40 | 24 | 2074 | 68,00 | 77,98 | 72,65 | 18,92 |
| MB | eval-action-v1 (chính) | 83 | 31 | 26 | 2083 | 72,81 | 76,15 | 74,44 | 14,66 |
| MB | độ nhạy: back_ui tính là Back | 84 | 33 | 25 | 2081 | 71,79 | 77,06 | 74,34 | 15,61 |
| MB | bộ cũ canon_action, strict_back=True | 84 | 35 | 25 | 2079 | 70,59 | 77,06 | 73,68 | 16,56 |

FP của Back tách theo mã log (bộ chấm chính):

| nguồn câu | click | long_press | scroll | input_text | open_app | wait | navigate_home |
|---|---|---|---|---|---|---|---|
| câu chuẩn | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| SFT | 20 | 0 | 7 | 0 | 4 | 1 | 1 |
| M | 13 | 0 | 6 | 0 | 5 | 1 | 1 |
| AB | 27 | 0 | 9 | 0 | 5 | 2 | 1 |
| A | 22 | 0 | 6 | 0 | 7 | 1 | 1 |
| MB | 18 | 0 | 6 | 0 | 5 | 1 | 1 |

#### 3. Câu đối chứng trên cùng DEV [DEV nội bộ, không trích vào bài]

| câu | Back TP | Back FP | Back FN | Back F1 | recall Wait | recall Open App | tỷ lệ unknown | câu trống |
|---|---|---|---|---|---|---|---|---|
| luôn `Tap Cancel.` | 0 | 0 | 109 | 0,00 | 0,00 | 0,00 | 0,00 | 0 |
| luôn `Go back.` | 109 | 2114 | 0 | 9,35 | 0,00 | 0,00 | 0,00 | 0 |
| lặp câu cuối history | 31 | 65 | 78 | 30,24 | 0,00 | 0,59 | 23,12 | 509 |
| luôn `xyz ???` | 0 | 0 | 109 | 0,00 | 0,00 | 0,00 | 100,00 | 0 |
| câu chuẩn | 107 | 2 | 2 | 98,17 | 0,00 | 97,65 | 0,40 | 0 |
| SFT | 87 | 33 | 22 | 75,98 | 0,00 | 95,29 | 0,04 | 0 |
| M | 75 | 26 | 34 | 71,43 | 0,00 | 93,53 | 0,09 | 0 |
| AB | 89 | 44 | 20 | 73,55 | 0,00 | 96,47 | 0,18 | 0 |
| A | 84 | 37 | 25 | 73,04 | 0,00 | 94,71 | 0,13 | 0 |
| MB | 83 | 31 | 26 | 74,44 | 0,00 | 94,12 | 0,09 | 0 |

#### 4–5. Bước chạm, mẫu số 1.338 [DEV nội bộ, không trích vào bài]

| nhánh | GA | Exec-Box cũ | Exec-Voronoi cũ | Box-log-v1 (chẩn đoán) | Box cũ 0 thành 1 | Box cũ 1 thành 0 |
|---|---|---|---|---|---|---|
| SFT | 71,08 | 70,33 | 62,93 | 69,43 | 1 | 13 |
| M | 71,75 | 71,00 | 63,60 | 70,03 | 2 | 15 |
| AB | 69,73 | 68,68 | 61,43 | 67,49 | 1 | 17 |
| A | 70,63 | 69,66 | 62,41 | 68,61 | 2 | 16 |
| MB | 71,23 | 70,40 | 63,23 | 69,36 | 2 | 16 |

Box-log-v1 = điểm trong hộp, loại thao tác theo bộ chấm mới khớp mã log, không phát hiện bật/tắt trái với câu chuẩn. Chỉ để chẩn đoán, không dùng để chọn thước.

#### 6. So cặp, KTC 95% bootstrap ghép cặp theo 275 package của split, 10.000 lần, seed 20261223 [DEV nội bộ, không trích vào bài]

| phép so | số đo (%, riêng FP là số bước) | nhánh đầu | nhánh sau | chênh | KTC 95% | lượt không xác định |
|---|---|---|---|---|---|---|
| AB − M | Back P | 66,92 | 74,26 | -7,34 | [-13,16; -1,77] | 0 |
| AB − M | Back R | 81,65 | 68,81 | +12,84 | [+6,31; +20,24] | 0 |
| AB − M | Back F1 | 73,55 | 71,43 | +2,13 | [-3,59; +8,49] | 0 |
| AB − M | Back FP/1.000 bước âm | 20,81 | 12,30 | +8,51 | [+4,61; +12,99] | 0 |
| AB − M | GA | 69,73 | 71,75 | -2,02 | [-3,07; -1,04] | 0 |
| AB − M | Exec-Box cũ | 68,68 | 71,00 | -2,32 | [-3,39; -1,33] | 0 |
| AB − M | Exec-Voronoi cũ | 61,43 | 63,60 | -2,17 | [-3,08; -1,32] | 0 |
| AB − SFT | Back P | 66,92 | 72,50 | -5,58 | [-9,70; -2,13] | 0 |
| AB − SFT | Back R | 81,65 | 79,82 | +1,83 | [-2,02; +6,38] | 0 |
| AB − SFT | Back F1 | 73,55 | 75,98 | -2,43 | [-5,95; +1,18] | 0 |
| AB − SFT | Back FP/1.000 bước âm | 20,81 | 15,61 | +5,20 | [+2,39; +8,60] | 0 |
| AB − SFT | GA | 69,73 | 71,08 | -1,35 | [-2,48; -0,24] | 0 |
| AB − SFT | Exec-Box cũ | 68,68 | 70,33 | -1,64 | [-2,82; -0,52] | 0 |
| AB − SFT | Exec-Voronoi cũ | 61,43 | 62,93 | -1,49 | [-2,60; -0,41] | 0 |
| M − SFT | Back P | 74,26 | 72,50 | +1,76 | [-2,71; +6,32] | 0 |
| M − SFT | Back R | 68,81 | 79,82 | -11,01 | [-17,58; -5,51] | 0 |
| M − SFT | Back F1 | 71,43 | 75,98 | -4,55 | [-9,58; -0,18] | 0 |
| M − SFT | Back FP/1.000 bước âm | 12,30 | 15,61 | -3,31 | [-6,47; -0,51] | 0 |
| M − SFT | GA | 71,75 | 71,08 | +0,67 | [-0,23; +1,61] | 0 |
| M − SFT | Exec-Box cũ | 71,00 | 70,33 | +0,67 | [-0,23; +1,61] | 0 |
| M − SFT | Exec-Voronoi cũ | 63,60 | 62,93 | +0,67 | [-0,29; +1,64] | 0 |
| AB − MB | Back P | 66,92 | 72,81 | -5,89 | [-10,50; -1,81] | 0 |
| AB − MB | Back R | 81,65 | 76,15 | +5,50 | [+0,88; +11,97] | 0 |
| AB − MB | Back F1 | 73,55 | 74,44 | -0,89 | [-5,11; +4,17] | 0 |
| AB − MB | Back FP/1.000 bước âm | 20,81 | 14,66 | +6,15 | [+3,00; +9,91] | 0 |
| AB − MB | GA | 69,73 | 71,23 | -1,49 | [-2,45; -0,55] | 0 |
| AB − MB | Exec-Box cũ | 68,68 | 70,40 | -1,72 | [-2,69; -0,78] | 0 |
| AB − MB | Exec-Voronoi cũ | 61,43 | 63,23 | -1,79 | [-2,70; -0,92] | 0 |
| A − M | Back P | 69,42 | 74,26 | -4,84 | [-9,59; -0,60] | 0 |
| A − M | Back R | 77,06 | 68,81 | +8,26 | [+3,39; +14,29] | 0 |
| A − M | Back F1 | 73,04 | 71,43 | +1,61 | [-2,37; +6,04] | 0 |
| A − M | Back FP/1.000 bước âm | 17,50 | 12,30 | +5,20 | [+2,48; +8,40] | 0 |
| A − M | GA | 70,63 | 71,75 | -1,12 | [-1,95; -0,31] | 0 |
| A − M | Exec-Box cũ | 69,66 | 71,00 | -1,35 | [-2,20; -0,54] | 0 |
| A − M | Exec-Voronoi cũ | 62,41 | 63,60 | -1,20 | [-1,99; -0,44] | 0 |
| AB − A | Back P | 66,92 | 69,42 | -2,50 | [-6,53; +1,51] | 0 |
| AB − A | Back R | 81,65 | 77,06 | +4,59 | [+0,00; +10,83] | 0 |
| AB − A | Back F1 | 73,55 | 73,04 | +0,51 | [-3,25; +5,22] | 0 |
| AB − A | Back FP/1.000 bước âm | 20,81 | 17,50 | +3,31 | [+0,00; +6,91] | 0 |
| AB − A | GA | 69,73 | 70,63 | -0,90 | [-1,79; -0,08] | 0 |
| AB − A | Exec-Box cũ | 68,68 | 69,66 | -0,97 | [-1,87; -0,15] | 0 |
| AB − A | Exec-Voronoi cũ | 61,43 | 62,41 | -0,97 | [-1,69; -0,31] | 0 |
| MB − M | Back P | 72,81 | 74,26 | -1,45 | [-5,52; +2,36] | 0 |
| MB − M | Back R | 76,15 | 68,81 | +7,34 | [+2,78; +12,96] | 0 |
| MB − M | Back F1 | 74,44 | 71,43 | +3,01 | [-0,54; +7,10] | 0 |
| MB − M | Back FP/1.000 bước âm | 14,66 | 12,30 | +2,37 | [+0,00; +5,02] | 0 |
| MB − M | GA | 71,23 | 71,75 | -0,52 | [-1,23; +0,14] | 0 |
| MB − M | Exec-Box cũ | 70,40 | 71,00 | -0,60 | [-1,33; +0,08] | 0 |
| MB − M | Exec-Voronoi cũ | 63,23 | 63,60 | -0,37 | [-1,04; +0,28] | 0 |
| A − SFT | Back P | 69,42 | 72,50 | -3,08 | [-7,11; +0,70] | 0 |
| A − SFT | Back R | 77,06 | 79,82 | -2,75 | [-6,11; +0,00] | 0 |
| A − SFT | Back F1 | 73,04 | 75,98 | -2,94 | [-5,88; -0,33] | 0 |
| A − SFT | Back FP/1.000 bước âm | 17,50 | 15,61 | +1,89 | [-1,00; +4,88] | 0 |
| A − SFT | GA | 70,63 | 71,08 | -0,45 | [-1,52; +0,61] | 0 |
| A − SFT | Exec-Box cũ | 69,66 | 70,33 | -0,67 | [-1,77; +0,39] | 0 |
| A − SFT | Exec-Voronoi cũ | 62,41 | 62,93 | -0,52 | [-1,54; +0,49] | 0 |
| MB − SFT | Back P | 72,81 | 72,50 | +0,31 | [-2,44; +3,50] | 0 |
| MB − SFT | Back R | 76,15 | 79,82 | -3,67 | [-7,52; -0,84] | 0 |
| MB − SFT | Back F1 | 74,44 | 75,98 | -1,54 | [-4,44; +1,10] | 0 |
| MB − SFT | Back FP/1.000 bước âm | 14,66 | 15,61 | -0,95 | [-3,34; +1,02] | 0 |
| MB − SFT | GA | 71,23 | 71,08 | +0,15 | [-0,66; +0,98] | 0 |
| MB − SFT | Exec-Box cũ | 70,40 | 70,33 | +0,07 | [-0,73; +0,90] | 0 |
| MB − SFT | Exec-Voronoi cũ | 63,23 | 62,93 | +0,30 | [-0,58; +1,22] | 0 |

Mỗi lượt rút lại đủ các hàng của từng package rồi tính lại từ tổng TP/FP/FN. Lượt không xác định: mẫu số bằng 0 ở một trong hai nhánh.

#### 7. Ca để phân xử, tối đa 5 ca mỗi nhóm, seed 20261223 [DEV nội bộ, không trích vào bài]

Gộp ca của mọi nhánh mô hình rồi mới rút. Email, đường dẫn và dãy từ 7 chữ số đã che. Cột Box ghi Exec-Box cũ / Box-log-v1.

**Back bỏ sót** (tổng 127 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| A | 10811_2 | Go back to the previous page to view the status of this train. | Click on the drop down icon of the Outbound to view the status of this train. | navigate_back | click | CL1 | - | - |
| M | 11288_3 | Go back | Click on the tab "Choose a provider". | navigate_back | click | CL1 | - | - |
| M | 15454_0 | Go back to the previous page | Open the limeroad app | navigate_back | open_app | OA1 | - | - |
| M | 13170_2 | Click on the move to | Click on the internal storage | navigate_back | click | CL1 | - | - |
| M | 12546_0 | Go back to the news app. | Open the Deccan Herald news app. | navigate_back | open_app | OA1 | - | - |

**Back báo thừa** (tổng 171 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| MB | 7875_2 | Scroll down to view more progress. | Go back to the previous page to view my progress. | scroll | navigate_back | BK1 | - | - |
| SFT | 6082_0 | Click on the back icon on the top left of the screen | go back | click | navigate_back | BK1 | - | 1 / 0 |
| SFT | 13561_0 | Open the Timezones app | Go back to the previous screen. | open_app | navigate_back | BK1 | - | - |
| A | 6761_5 | Click on "Robo Mid Back Office Chair". | Go back. | click | navigate_back | BK1 | - | 0 / 0 |
| MB | 5899_0 | Go to the Home tab | Go back to the previous page | click | navigate_back | BK1 | - | 0 / 0 |

**back_ui** (tổng 14 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| A | 11944_0 | Go back to the home screen of the app. | Click on the back arrow at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |
| SFT | 531_0 | Go back to the Recordings. | Click on the back icon at the top left corner of the screen. | navigate_back | click | CL1 | back_ui | - |
| A | 11267_1 | Click on three dot menu icon on the top right side of the screen. | Click on the back icon at the top left corner of the screen. | click | click | CL1 | back_ui | 0 / 0 |
| MB | 11267_0 | Pull down the green screen to view the map. | Click on the back icon at the top left corner of the screen | scroll | click | CL1 | back_ui | - |
| M | 11267_1 | Click on three dot menu icon on the top right side of the screen. | Click on the back icon at the top left corner of the screen. | click | click | CL1 | back_ui | 0 / 0 |

**Wait lặp lịch sử** (tổng 714 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| MB | 1650_9 | Click on the save icon | Click on the save icon | wait | click | CL1 | - | - |
| SFT | 10616_6 | Click on the open in browser option  | Click on the open in browser option | wait | click | CL1 | - | - |
| A | 1650_9 | Click on the save icon | Click on the save icon | wait | click | CL1 | - | - |
| A | 6700_1 | Click on the Go button | Click on the Go button | wait | click | CL1 | - | - |
| SFT | 1499_1 | Open the Evernote app | Open the Evernote app | wait | open_app | OA1 | - | - |

**Open App nhầm click** (tổng 18 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| MB | 1593_0 | Open the PowerPoint app. | Click on the plus icon at the bottom right corner of the screen to create a new slide. | open_app | click | CL1 | - | - |
| M | 11442_0 | open Snapdeal app | Click on the search icon at the top of the screen | open_app | click | CL1 | - | - |
| A | 1895_0 | Open the ClevCal app | Click on the Convert icon at the bottom left corner of the screen | open_app | click | CL1 | - | - |
| MB | 3953_0 | Open the Google Contacts app. | Click on the three dots at the top right corner of the screen | open_app | click | CL1 | - | - |
| A | 3953_0 | Open the Google Contacts app. | Click on the three dots at the top right corner of the screen | open_app | click | CL1 | - | - |

**chạm–nhập** (tổng 207 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| AB | 4021_1 | Click on the SAVE button | Type a name as a test file | click | input_text | IN1 | - | 0 / 0 |
| AB | 6529_9 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |
| A | 6529_5 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |
| AB | 16174_3 | click on kilometer value | enter the kilometers value 10 | click | input_text | IN1 | - | 0 / 0 |
| M | 6529_4 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |

**hai cách chấm Box bất đồng** (tổng 85 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| MB | 15993_0 | Tap on the Walk Luangwa magazine | Open the Flipsnack magazine app | click | open_app | OA1 | - | 1 / 0 |
| SFT | 11922_1 | Click on the back icon at the top left corner of the screen | Go back to the previous screen | click | navigate_back | BK1 | - | 1 / 0 |
| SFT | 2204_0 | click on back page button ( backward arrow) to view the details of File named "perfect" | go back | click | navigate_back | BK1 | - | 1 / 0 |
| A | 14684_3 | Fill out the gmail to share video | Type [email] in the recipient section. | click | input_text | IN1 | - | 1 / 0 |
| AB | 1093_4 | Type world Trade Center Railway Station as Ending Location. | Click on the second column to change the destination. | click | click | CL1 | - | 0 / 1 |

**đồng thuận** (tổng 7550 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| AB | 3251_1 | Click on the Text option | Click on the Text option | click | click | CL1 | - | 1 / 1 |
| AB | 3048_0 | Open the Clock app. | Open the Clock app. | open_app | open_app | OA1 | - | - |
| MB | 8210_3 | Click on Add to cart on the bottom of the screen. | Click on Add to cart on the bottom of the screen. | click | click | CL1 | - | 1 / 1 |
| MB | 2452_1 | Click on the Add to cart button at the bottom of the screen . | Click on the add to cart button at the bottom of the screen | click | click | CL1 | - | 1 / 1 |
| A | 7616_1 | Swipe up to view all details | Swipe up to view details | scroll | scroll | SC1 | - | - |

- PASS Back: TP+FN / TN+FP mọi hàng: đích 109 / 2.114, thực tế đúng mọi hàng
- PASS luôn Go back: TP / FP / FN: đích 109 / 2.114 / 0, thực tế 109 / 2114 / 0
- PASS luôn Tap Cancel: Back TP / FP: đích 0 / 0, thực tế 0 / 0

## Phụ lục B. Mã tự viết và phần sửa builder

### doc_2x2.py

````python
# -*- coding: utf-8 -*-
"""C2–C6: bảng năm dòng, chênh, tương tác; dùng nguyên bộ chấm của cham_dev.py. Nhánh thiếu thì ghi "chưa chạy".
  python -B doc_2x2.py --repo REPO [--moi NEW]     NEW chứa dev_ar_ck400.jsonl, dev_matchpb_ck400.jsonl và score/
Mọi chênh và tương tác dùng chung một ma trận rút 275 package × 10.000 lần; mỗi lượt tính lại F1 từ tổng TP/FP/FN rồi mới trừ.
"""
import argparse, os, sys
sys.dont_write_bytecode = True
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--moi"); a = ap.parse_args()
sys.path[:0] = [f"{a.repo}/_bundles/ar_b_23_12", f"{a.repo}/harness"]
import cham_dev as C
from metric_exec import canon_action
E, so = C.E, C.so
G = f"{a.repo}/runs/ar_spice/g1/dev"
TEP = {"SFT": f"{a.repo}/runs/sa_spice_v3/dev/a/dev_sftcont.jsonl", "M": f"{G}/dev_m0t4_ck400.jsonl", "MB": a.moi and f"{a.moi}/dev_matchpb_ck400.jsonl",
       "A": a.moi and f"{a.moi}/dev_ar_ck400.jsonl", "AB": f"{G}/ar-dev-g1-a/dev_arpb_ck400.jsonl"}
S = C.tu_dien(C.nap_split(a.repo, "dev")[0], "dev"); ks = sorted(S); HOP = C.nap_hop(a.repo, S)
T = {}
for t, p in TEP.items():
    if p:
        P, _ = C.nap_du_doan(p, S, t); raw = f"{os.path.dirname(p)}/score/score_{os.path.basename(p)[:-6]}_raw.jsonl"
        T[t] = C.cham_nhanh(t, ks, S, {k: P[k]["pred"] for k in ks}, canon_action, C.nap_cham(raw, S, P, t), HOP, {k: int(P[k].get("cut96") or 0) for k in ks})
cum, W = C.rut_cum(S); ci = {p: i for i, p in enumerate(cum)}; W = np.vstack([np.ones((1, len(cum))), W])
c_all = np.array([ci[S[k]["package"]] for k in ks]); gop = lambda v, c: np.bincount(c, weights=np.asarray(v, float), minlength=len(cum))
log = np.array([S[k]["action"]["action_type"] for k in ks])


def do(o):
    """Mỗi số đo là vector: phần tử 0 trên toàn DEV, còn lại là 10.000 lượt rút."""
    du = np.array([x["ma"] for x in o["K"]]); F, r = {}, {}
    chia = lambda t, m: np.where(m > 0, 100 * t / np.where(m > 0, m, 1), np.nan)
    for m in E.MA:
        tp, fp, fn = (W @ gop(v, c_all) for v in ((du == m) & (log == m), (du == m) & (log != m), (du != m) & (log == m)))
        F[m] = chia(2 * tp, 2 * tp + fp + fn)
        if m == C.BACK:
            r = {"F1 Back": F[m], "P Back": chia(tp, tp + fp), "R Back": chia(tp, tp + fn), "FP Back/1.000 âm": 10 * chia(fp, W @ gop(log != m, c_all))}
    r["F1 cuộn"] = F["scroll"]
    r["M5"] = np.mean([np.nan_to_num(F[m]) for m in C.NAM], 0); r["M8"] = np.mean([np.nan_to_num(F[m]) for m in E.MA], 0)
    c = np.array([ci[S[k]["package"]] for k in o["cham"]["ks"]]); n = W @ gop(np.ones(len(c)), c)
    for t, m in (("GA", "ga"), ("Exec-Box", "box"), ("Exec-Voronoi", "vor")):
        r[t] = chia(W @ gop(o["cham"][m], c), n)
    return r


V = {t: do(o) for t, o in T.items()}; ten = list(V["SFT"]); L = []
L += [f"#### Năm nhánh, ck400 với bốn ô GRPO {C.NHAN}", ""]
h = []
for t in TEP:
    if t not in T:
        h.append([t, *["chưa chạy"] * 13]); continue
    b, n = T[t]["back"], T[t]["back_nhay"]
    h.append([t, f"{b['tp']} / {b['fp']} / {b['fn']}", *(so(float(V[t][m][0])) for m in ("F1 Back", "FP Back/1.000 âm")), C.pt(n["f1"]), *(so(float(V[t][m][0])) for m in ("F1 cuộn", "M5", "M8", "GA", "Exec-Box", "Exec-Voronoi")),
              so(100 * float(T[t]["cham"]["logv1"].mean())), T[t]["ma_tran"]["click"][E.MA.index(C.BACK)], T[t]["ma_tran"]["click"][E.MA.index("scroll")]])
L += C.bang(["nhánh", "Back TP / FP / FN", "F1 Back", "FP Back/1.000 âm", "F1 Back, tính cả back_ui", "F1 cuộn", "M5", "M8", "GA", "Exec-Box", "Exec-Voronoi", "Box-log-v1 (chẩn đoán)", "click thành Back", "click thành cuộn"], h)
CAP = [("AB", "MB"), ("A", "M"), ("AB", "A"), ("MB", "M"), ("AB", "M"), ("SFT",), ("A", "SFT"), ("MB", "SFT"), ("AB", "SFT"), ("M", "SFT")]
CAP = [c for c in CAP if len(c) == 2]
def dong(nhan, d):
    q = d[1:][~np.isnan(d[1:])]; x, y = np.percentile(q, [2.5, 97.5])
    return f"{so(float(d[0]), dau=True)} [{so(float(x), dau=True)}; {so(float(y), dau=True)}]", int(np.isnan(d[1:]).sum())
def hang(nhan, f, can):
    if not set(can) <= set(V):
        return [nhan, *["chưa chạy"] * (len(ten) + 1)]
    z = [dong(nhan, f(m)) for m in ten]; return [nhan, *(x for x, _ in z), max(u for _, u in z)]
L += [f"#### Chênh và tương tác, KTC 95% ghép cặp theo {len(cum)} package, 10.000 lần, seed {C.SEED} {C.NHAN}", ""]
L += C.bang(["phép so", *ten, "lượt không xác định (lớn nhất)"], [hang(f"{x} − {y}", lambda m: V[x][m] - V[y][m], (x, y)) for x, y in CAP]
            + [hang("tương tác (AB − MB) − (A − M)", lambda m: V["AB"][m] - V["MB"][m] - V["A"][m] + V["M"][m], ("AB", "MB", "A", "M"))])
L += [f"#### Số bước đổi theo từng cặp {C.NHAN}", ""]; h = []
for x, y in CAP:
    if x in T and y in T:
        dx, dy = (np.array([k["ma"] for k in T[t]["K"]]) for t in (x, y)); d = dx != dy; cx, cy = T[x]["cham"], T[y]["cham"]
        h.append([f"{x} − {y}", int(d.sum()), int((d & (dy == "click")).sum()), int((d & (dy == "click") & (dx == C.BACK)).sum()), int((d & (dy == "click") & (dx == "scroll")).sum()), int((d & (dx == log)).sum()), int((d & (dy == log)).sum()),
                  *(f"{int((cx[m] & ~cy[m]).sum())} / {int((cy[m] & ~cx[m]).sum())}" for m in ("ga", "box", "vor"))])
    else:
        h.append([f"{x} − {y}", *["chưa chạy"] * 9])
L += C.bang(["phép so", "bước đổi lớp", "từ click của nhánh sau", "click thành Back", "click thành cuộn", "sai thành đúng", "đúng thành sai", "GA được / mất", "Exec-Box được / mất", "Exec-Voronoi được / mất"], h)
print("\n".join(L))
````

### phieu_mu.py

````python
# -*- coding: utf-8 -*-
"""A3: phiếu kiểm mù bộ nhận diện eval-action-v1.
  python -B phieu_mu.py --repo REPO --tao                 -> phieu/phieu_mu.html (đưa người chấm) và doi_chieu/doi_chieu.json (giữ riêng)
  python -B phieu_mu.py --repo REPO --doc nhan.csv        -> đối chiếu bộ chấm ↔ người đọc, người đọc ↔ log
"""
import argparse, collections, csv, hashlib, html, json, os, random, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--tao", action="store_true"); ap.add_argument("--doc")
a = ap.parse_args(); sys.path.insert(0, f"{a.repo}/_bundles/ar_b_23_12")
import cham_dev as C
E = C.E; SEED = 20261223
TEP = {"SFT": "runs/sa_spice_v3/dev/a/dev_sftcont.jsonl", "M": "runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl", "AB": "runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl"}
NHAN = (*E.MA, E.UNKNOWN); DC = f"{H}/doi_chieu/doi_chieu.json"


def tao():
    assert not os.path.exists(DC), "phiếu đã tạo, không ghi đè"
    S = C.tu_dien(C.nap_split(a.repo, "dev")[0], "dev"); cap = collections.defaultdict(list)
    for t, p in TEP.items():
        for k, r in C.nap_du_doan(f"{a.repo}/{p}", S, t)[0].items():
            cap[k, (r["pred"] or "").strip()].append(t)
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!"); D = {}
    for (k, y) in sorted(cap):
        x = E.phan_loai(y); D[k, y] = (S[k]["action"]["action_type"], x["ma"], list(x["co"]))
    kc = random.Random(f"{SEED}|chung").sample(sorted(D), 60); da = set(kc)
    lap = lambda k, y: bool(S[k].get("history")) and ch(y) != "" and ch(y) == ch(S[k]["history"][-1])
    N = {"Back hệ thống/nút Back": lambda k, y, l, m, c: "navigate_back" in (l, m) or "back_ui" in c,
         "cuộn/chạm": lambda k, y, l, m, c: "scroll" in (l, m) and {l, m} <= {"scroll", "click"},
         "nhấn giữ": lambda k, y, l, m, c: "long_press" in (l, m),
         "mở app": lambda k, y, l, m, c: "open_app" in (l, m),
         "chạm/nhập": lambda k, y, l, m, c: "input_text" in (l, m) and {l, m} <= {"input_text", "click"},
         "Wait/lặp lịch sử": lambda k, y, l, m, c: l == "wait" or m == "wait" or lap(k, y)}
    chon = [(x, "kiểm chung") for x in kc]
    for t, f in N.items():
        r = random.Random(f"{SEED}|{t}"); ung = [x for x in sorted(D) if x not in da and f(*x, *D[x])]
        khop, lech = [x for x in ung if D[x][0] == D[x][1]], [x for x in ung if D[x][0] != D[x][1]]
        n1 = min(5, len(khop)); n2 = min(10 - n1, len(lech)); n1 = min(10 - n2, len(khop))
        lay = r.sample(khop, n1) + r.sample(lech, n2); da |= set(lay); chon += [(x, t) for x in lay]
        print(f"{t}: ứng viên {len(ung)} (khớp log {len(khop)}, lệch {len(lech)}) · lấy {n1} khớp + {n2} lệch" + ("" if len(lay) == 10 else f" · THIẾU {10 - len(lay)}"))
    random.Random(f"{SEED}|tron").shuffle(chon); os.makedirs(f"{H}/phieu", exist_ok=True); os.makedirs(f"{H}/doi_chieu", exist_ok=True)
    B = [dict(id=f"C{i:03d}", khoa=list(k), cau=y, nhanh=cap[k, y], nhom=g, log=D[k, y][0], bo_cham=D[k, y][1], co=D[k, y][2]) for i, ((k, y), g) in enumerate(chon, 1)]
    json.dump(B, open(DC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hang = "".join(f"<tr data-id='{b['id']}'><td>{b['id']}</td><td class=c>{html.escape(C.che(b['cau'])) or '(câu trống)'}</td><td><select><option value=''>chọn</option>"
                   + "".join(f"<option>{n}</option>" for n in NHAN) + "</select></td>" + "".join(f"<td><label><input type=checkbox name={c}> {t}</label></td>" for c, t in
                   (("mo_ho", "mơ hồ"), ("nhieu", "nhiều thao tác"), ("back_ui", "nút back trên màn"))) + "</tr>\n" for b in B)
    open(f"{H}/phieu/phieu_mu.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Phiếu gán nhãn thao tác</title>
<style>body{{font:16px/1.45 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1c1c1c;background:#fff}}table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid #ddd;padding:8px;vertical-align:top}}
.c{{width:52%}}tr.x{{background:#eef6ee}}select,button{{font:inherit;padding:4px 8px}}#t{{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:2px solid #333}}label{{white-space:nowrap;font-size:14px}}</style>
<h1>Phiếu gán nhãn thao tác</h1><p>Đọc câu và chọn <b>thao tác đầu tiên câu yêu cầu</b>. Chỉ dựa vào chữ trong câu, không đoán thao tác lẽ ra phải làm.</p>
<ul><li>"Tap the back arrow" là <code>click</code>, đánh dấu thêm "nút back trên màn". "Go back" là <code>navigate_back</code>.</li>
<li>Không xác định được thì chọn <code>unknown</code>. Câu hiểu được hai cách thì vẫn chọn một nhãn và đánh dấu "mơ hồ".</li><li>Phiếu tự lưu trong trình duyệt. Xong thì bấm nút tải tệp CSV.</li></ul>
<div id=t><span id=d></span> <button id=b>Tải nhan.csv</button></div><table>{hang}</table>
<script>const K='phieu_ar2x2',R=[...document.querySelectorAll('tr[data-id]')];let S=JSON.parse(localStorage.getItem(K)||'{{}}');
const doc=r=>({{nhan:r.querySelector('select').value,...Object.fromEntries([...r.querySelectorAll('input')].map(i=>[i.name,+i.checked]))}});
function ve(){{let n=0;R.forEach(r=>{{const x=!!r.querySelector('select').value;r.className=x?'x':'';n+=x}});d.textContent='Đã chọn '+n+'/'+R.length}}
R.forEach(r=>{{const s=S[r.dataset.id];if(s){{r.querySelector('select').value=s.nhan;r.querySelectorAll('input').forEach(i=>i.checked=!!s[i.name])}}
r.addEventListener('change',()=>{{S[r.dataset.id]=doc(r);localStorage.setItem(K,JSON.stringify(S));ve()}})}});ve();
b.onclick=()=>{{const t='id,nhan,mo_ho,nhieu,back_ui\\n'+R.map(r=>{{const o=doc(r);return [r.dataset.id,o.nhan,o.mo_ho,o.nhieu,o.back_ui].join(',')}}).join('\\n');
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([t],{{type:'text/csv'}}));l.download='nhan.csv';l.click()}}</script></html>""")
    print("phiếu", len(B), "câu · sha256 đối chiếu", hashlib.sha256(open(DC, "rb").read()).hexdigest()[:16])


def doc():
    B = json.load(open(DC, encoding="utf-8")); N = {r["id"]: r for r in csv.DictReader(open(a.doc, encoding="utf-8-sig"))}
    assert set(N) <= {b["id"] for b in B} and all(r["nhan"] in ("", *NHAN) for r in N.values()), "ID hoặc nhãn lạ"
    for ten, X in (("mẫu kiểm chung", [b for b in B if b["nhom"] == "kiểm chung"]), ("mẫu soi lỗi (không dùng để ước lượng tỷ lệ lỗi)", [b for b in B if b["nhom"] != "kiểm chung"])):
        Y = [(b, N[b["id"]]["nhan"]) for b in X if N.get(b["id"], {}).get("nhan")]
        print(f"#### {ten}: có nhãn {len(Y)}/{len(X)}\n")
        for t, f in (("bộ chấm ↔ người đọc", "bo_cham"), ("log ↔ người đọc", "log")):
            lech = [(b, n) for b, n in Y if b[f] != n]; print(f"- {t}: khớp {len(Y) - len(lech)}/{len(Y)}")
            for lop in ("navigate_back", "scroll"):
                g = lambda p, q: sum((b[f] == lop) == p and (n == lop) == q for b, n in Y)
                print(f"  - {lop}: cả hai {g(1, 1)} · chỉ {t.split(' ↔')[0]} {g(1, 0)} · chỉ người đọc {g(0, 1)}")
            for b, n in lech[:10]:
                print(f"  - {b['id']}: \"{C.che(b['cau'])}\" · {t.split(' ↔')[0]} {b[f]} · người đọc {n}")


if a.tao: tao()
if a.doc: doc()
````

### builder/va.py

````python
# -*- coding: utf-8 -*-
"""Dựng bản sao làm việc của hai builder G1. Mỗi chỗ thay phải khớp đúng một lần, không thì dừng. Không sửa tệp trong REPO."""
import hashlib, json, os, sys
R, H = os.path.abspath(sys.argv[1]), os.path.dirname(os.path.abspath(__file__))
SN = os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/66285546d2b821cf421d4f5eb2576359d3770cd3")
QW = json.load(open(f"{H}/qwen_sha.json")) if os.path.exists(f"{H}/qwen_sha.json") else {f: b if len(b := os.path.basename(os.readlink(f"{SN}/{f}"))) == 64 else hashlib.sha256(open(f"{SN}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(SN))}   # tệp LFS: tên blob là SHA-256
json.dump(QW, open(f"{H}/qwen_sha.json", "w"), indent=1)
# hai tệp cấu hình của Kaggle Models khác bản Hugging Face (generation_config có top_k 1) nên nhúng bản cục bộ vào notebook
NHO = {f: open(f"{SN}/{f}", encoding="utf-8").read() for f in ("generation_config.json", "preprocessor_config.json")}
# cache HF giả lập trỏ vào Kaggle Models; HF_HUB_OFFLINE đặt trước mọi lệnh nạp model
OFF = f'''QW = {QW!r}
NHO = {NHO!r}
_g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/model-00001-of-00002.safetensors", recursive=True) if "3b-instruct" in p]
assert len(_g) == 1, _g; _g = _g[0]
def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
_r = "/tmp/hf/hub/models--Qwen--Qwen2.5-VL-3B-Instruct"; _v = "66285546d2b821cf421d4f5eb2576359d3770cd3"
os.makedirs(f"{{_r}}/refs", exist_ok=True); os.makedirs(f"{{_r}}/snapshots/{{_v}}", exist_ok=True); open(f"{{_r}}/refs/main", "w").write(_v)
for f, h in QW.items():
    _d = f"{{_r}}/snapshots/{{_v}}/{{f}}"
    if f in NHO: open(_d, "w", encoding="utf-8", newline="").write(NHO[f])
    elif not os.path.lexists(_d): os.symlink(f"{{_g}}/{{f}}", _d)
    assert _sha(_d) == h, f"DUNG: Qwen {{f}} khac ban G1 dung"
os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
'''
OFF_ = OFF.replace("\\", "\\\\").replace("{", "{{").replace("}", "}}")          # chèn vào chuỗi f''' của builder
MS = '"competition_sources": [], "kernel_sources": []'
def va(src, dst, prs):
    s = open(f"{R}/{src}", encoding="utf-8").read()
    for x, y in prs:
        assert s.count(x) == 1, (src, s.count(x), x[:80]); s = s.replace(x, y)
    compile(s, dst, "exec"); open(f"{H}/{dst}", "w", encoding="utf-8").write(s); print("ok", dst, hashlib.sha256(s.encode()).hexdigest())
GOC = ('R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\nH = os.path.dirname(os.path.abspath(__file__))\n',
       'R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này\n')
s = open(f"{R}/_bundles/ar_grpo/make_k4.py", encoding="utf-8").read()
chep = s[s.index('SRC1 = f"{R}'):s.index('PY = ("ar_grpo.py"')]; chep2 = 'for f in PY:\n    shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")\n'
md = s[s.index('json.dump({"title": "ar-spice-v1"'):s.index("TAG = {a:")]
va("_bundles/ar_grpo/make_k4.py", "make_k4_2x2.py", [GOC,
   ('ARMS = os.environ.get("ARMS", "AR+B,MATCH").split(",")', 'ARMS = os.environ["ARMS"].split(",")\nassert ARMS == ["AR", "MATCH+B"], "2x2: chỉ được chạy AR,MATCH+B"'),
   ('DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")\nos.makedirs(DS, exist_ok=True); os.makedirs(K, exist_ok=True)',
    'DS, K = f"{R}/_bundles/ar_grpo/ds", os.path.join(H, f"k_{name}")   # dataset G1 đã có trên trang2, chỉ kiểm lại, không chép\nos.makedirs(K, exist_ok=True)'),
   (chep, ""), (chep2, 'for f in PY:\n    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f\n'), (md, ""),
   ('import importlib.util\nSPL =', OFF_ + 'import importlib.util\nSPL ='),
   ("print(trl.__version__,", 'import importlib.metadata as im; print("sacrebleu", im.version("sacrebleu"), "accelerate", im.version("accelerate"), flush=True)\nprint(trl.__version__,'),
   ("    if time.time() - T_NB > CAT:\n", '''    for a, o, p in P:     # 2x2: chỉ cần ck400; learning rate hằng số nên dừng ở đây không đổi điểm lưu ck400
        x = f"{{o}}/checkpoint-400/trainer_state.json"
        if p.poll() is None and os.path.exists(x) and time.time() - os.path.getmtime(x) > 60:
            p.terminate(); p.wait(); print(f"  [{{a}}] da co ck400, dung nhanh nay", flush=True)
    if time.time() - T_NB > CAT:
'''),
   (MS, MS + ',\n           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]')])
d = open(f"{R}/_bundles/ar_dev/make_k.py", encoding="utf-8").read()
dl = d[d.index("# ---- dữ liệu DEV-v3 ----"):d.index("# ---- adapter GRPO ----")]
chep3 = d[d.index("for f in PY:\n    shutil.copy2"):d.index('assert md5(f"{DS}/sft_final')]
va("_bundles/ar_dev/make_k.py", "make_k_2x2.py", [GOC,
   ('assert len(MODELS) == 2, MODELS', 'assert MODELS == ["ar_ck400", "matchpb_ck400"], MODELS\nassert os.environ.get("UGROUND") == "hf", "2x2: UGround chỉ có trên Hugging Face, cần người dùng duyệt rồi đặt UGROUND=hf"\nimport zipfile'),
   ('DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")\nos.makedirs(DS + "/images", exist_ok=True); os.makedirs(DS + "/thesis/harness", exist_ok=True); os.makedirs(K, exist_ok=True)',
    'DS, DA, K = f"{R}/_bundles/ar_dev/ds", os.path.join(H, "ds_dev_ad"), os.path.join(H, f"k_{name}")   # DS: dataset ar-dev-v3 đã có; DA: adapter mới + cây trợ năng DEV\nos.makedirs(DA, exist_ok=True); os.makedirs(K, exist_ok=True)'),
   (dl, '''assert hashlib.sha256(open(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", "rb").read()).hexdigest() == "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"
assert md5(f"{DS}/dev_v3.jsonl") == md5(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl")
taps = [json.loads(l) for l in open(f"{DS}/recs_tap.jsonl", encoding="utf-8")]; NT = len(taps); assert NT == 1338
sys.path.insert(0, f"{R}/harness")
import a11y_inventory as A11Y
os.environ["HF_HUB_OFFLINE"] = "1"
z = A11Y._zip(); need = sorted({A11Y.key_for(f"episode_{r['episode_id']}_screenshot_{r['step_id']}.png") for r in taps}); assert len(need) == NT
with zipfile.ZipFile(f"{DA}/a11y_dev.bin", "w", zipfile.ZIP_DEFLATED) as o:     # đuôi .bin để Kaggle không tự bung
    for n in need: o.writestr(zipfile.ZipInfo(n), z.read(n), zipfile.ZIP_DEFLATED)
'''),
   ('d = f"{DS}/ad/{mo}"', 'd = f"{DA}/ad/{mo}"'), (chep3, '''for f in PY:
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
for f in ("score_run.py", "metric_exec.py", "a11y_inventory.py"):
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/thesis/harness/{f}"), f
'''),
   ('M.update({f"ad/{mo}/adapter_model.safetensors": md5(f"{DS}/ad/{mo}/adapter_model.safetensors") for mo in MODELS if mo != "sftcont"})',
    'MA = {f: md5(f"{DA}/{f}") for f in ["a11y_dev.bin"] + [f"ad/{mo}/adapter_model.safetensors" for mo in MODELS]}'),
   ('json.dump({"title": "ar-dev-v3", "id": f"{user}/ar-dev-v3"', 'json.dump({"title": "ar-dev-2x2-ad", "id": f"{user}/ar-dev-2x2-ad"'), ('open(f"{DS}/dataset-metadata.json", "w")', 'open(f"{DA}/dataset-metadata.json", "w")'),
   ('for f in {PY!r}:\n    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")\n', '''DA = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/a11y_dev.bin", recursive=True)]; assert len(DA) == 1, DA; DA = DA[0]
for f, h in {MA!r}.items():
    assert md5(f"{{DA}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f in {PY!r}:
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
''' + OFF_.replace('os.environ.update(', '''from huggingface_hub import snapshot_download
print("UGround:", snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06", cache_dir="/tmp/hf/hub"), flush=True)   # ngoại lệ đã duyệt; sau dòng này là offline
os.makedirs("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs", exist_ok=True); open("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs/main", "w").write("ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
_a = "/tmp/hf/hub/datasets--HarrytheOrange--parsed_AndroidControl"; _w = "131de08594daf4deb1b10091d50ec4cfc576b397"
os.makedirs(f"{{_a}}/refs", exist_ok=True); os.makedirs(f"{{_a}}/snapshots/{{_w}}", exist_ok=True); open(f"{{_a}}/refs/main", "w").write(_w)
shutil.copy(f"{{DA}}/a11y_dev.bin", f"{{_a}}/snapshots/{{_w}}/all_forest_dict.zip")
os.environ.update(''')),
   ('from huggingface_hub import snapshot_download\nprint("UGround:", snapshot_download("osunlp/UGround-V1-2B"), flush=True)\n', ""),
   ("import a11y_inventory as A11Y, score_run as SR\n", 'import a11y_inventory as A11Y, score_run as SR\nA11Y._ZIP = zipfile.ZipFile(f"{{DA}}/a11y_dev.bin")   # tiến trình này nạp huggingface_hub trước khi bật offline, nên trỏ thẳng\n'),
   ('f"{{D}}/ad/{{mo}}"]', 'f"{{DA}}/ad/{{mo}}"]'), ('"dataset_sources": [f"{user}/ar-dev-v3"]', '"dataset_sources": [f"{user}/ar-dev-v3", f"{user}/ar-dev-2x2-ad"]'),
   (MS, MS + ',\n           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]')])
````

### make_k4_2x2.py, phần khác _bundles/ar_grpo/make_k4.py

````diff
--- _bundles/ar_grpo/make_k4.py
+++ make_k4_2x2.py
@@ -18,3 +18,4 @@
 CAT_H = float(os.environ.get("CAT_H", 7.5))
-ARMS = os.environ.get("ARMS", "AR+B,MATCH").split(",")
+ARMS = os.environ["ARMS"].split(",")
+assert ARMS == ["AR", "MATCH+B"], "2x2: chỉ được chạy AR,MATCH+B"
 SEED = int(os.environ.get("SEED", 101))
@@ -23,19 +24,10 @@
 assert 1 <= len(ARMS) <= 2
-R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
-H = os.path.dirname(os.path.abspath(__file__))
-DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")
-os.makedirs(DS, exist_ok=True); os.makedirs(K, exist_ok=True)
+R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này
+DS, K = f"{R}/_bundles/ar_grpo/ds", os.path.join(H, f"k_{name}")   # dataset G1 đã có trên trang2, chỉ kiểm lại, không chép
+os.makedirs(K, exist_ok=True)
 md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
 
-SRC1 = f"{R}/_bundles/sa3_grpo/ds"   # bản gốc: sa3_mau/ds (đã dọn images/adapter/sft_final)
-for d in ("images", "adapter_s1_seed101", "sft_final"):
-    if not os.path.isdir(f"{DS}/{d}"):
-        shutil.copytree(f"{SRC1}/{d}", f"{DS}/{d}")
-for f in ("ocr.jsonl",):
-    shutil.copy2(f"{SRC1}/{f}", f"{DS}/{f}")
-shutil.copy2(f"{R}/runs/sa_spice_v3/split/train_v3.jsonl", f"{DS}/train_v3.jsonl")
-shutil.copy2(f"{R}/runs/sa_spice_v3/mau_k1/mau_0.jsonl", f"{DS}/mau_0.jsonl")
 PY = ("ar_grpo.py", "sa3_grpo.py", "grpo_luoi.py", "grpo_spice.py", "build_branch_data.py", "sa3_reward_screen.py", "sa3_action_verify.py", "h4_spice_tuple_7_11.py")
 for f in PY:
-    shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")
+    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
 assert len(os.listdir(f"{DS}/images")) == 1000
@@ -46,4 +38,2 @@
 M = {f: md5(f"{DS}/{f}") for f in PY + ("train_v3.jsonl", "mau_0.jsonl", "ocr.jsonl")}
-json.dump({"title": "ar-spice-v1", "id": f"{user}/ar-spice-v1", "licenses": [{"name": "other"}], "isPrivate": True},
-          open(f"{DS}/dataset-metadata.json", "w"), indent=1)
 TAG = {a: {"MATCH": "match", "MATCH+B": "matchpb", "AR": "ar", "AR+B": "arpb"}[a] for a in ARMS}
@@ -60,2 +50,3 @@
 import trl, transformers, peft, torch
+import importlib.metadata as im; print("sacrebleu", im.version("sacrebleu"), "accelerate", im.version("accelerate"), flush=True)
 print(trl.__version__, transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), flush=True)
@@ -78,2 +69,20 @@
     print("[ép fp16] grpo_spice.py ban chep trong W", flush=True)
+QW = {{'chat_template.json': 'ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96', 'config.json': '7ed3eed5be6924cc800e8a5e53fc405c1aab1aaf36bad65c33403b36c56827f5', 'generation_config.json': '533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9', 'merges.txt': '599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3', 'model-00001-of-00002.safetensors': '41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8', 'model-00002-of-00002.safetensors': '365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4', 'model.safetensors.index.json': 'c7dd78a4c6bea60b51332f1baf37b8f8124ecab2c35395a29a29825bf2619768', 'preprocessor_config.json': 'f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0', 'tokenizer.json': 'c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539', 'tokenizer_config.json': '4abd3520120e266da84c0864fee064d1fb10806f02225911a47253dd38dc5f56', 'vocab.json': 'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910'}}
+NHO = {{'generation_config.json': '{{\\n  "bos_token_id": 151643,\\n  "pad_token_id": 151643,\\n  "do_sample": true,\\n  "eos_token_id": [\\n    151645,\\n    151643\\n  ],\\n  "repetition_penalty": 1.05,\\n  "temperature": 0.000001,\\n  "transformers_version": "4.49.0"\\n}}', 'preprocessor_config.json': '{{\\n  "min_pixels": 3136,\\n  "max_pixels": 12845056,\\n  "patch_size": 14,\\n  "temporal_patch_size": 2,\\n  "merge_size": 2,\\n  "image_mean": [\\n    0.48145466,\\n    0.4578275,\\n    0.40821073\\n  ],\\n  "image_std": [\\n    0.26862954,\\n    0.26130258,\\n    0.27577711\\n  ],\\n  "image_processor_type": "Qwen2VLImageProcessor",\\n  "processor_class": "Qwen2_5_VLProcessor"\\n}}'}}
+_g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/model-00001-of-00002.safetensors", recursive=True) if "3b-instruct" in p]
+assert len(_g) == 1, _g; _g = _g[0]
+def _sha(p):
+    h = hashlib.sha256()
+    with open(p, "rb") as f:
+        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
+    return h.hexdigest()
+_r = "/tmp/hf/hub/models--Qwen--Qwen2.5-VL-3B-Instruct"; _v = "66285546d2b821cf421d4f5eb2576359d3770cd3"
+os.makedirs(f"{{_r}}/refs", exist_ok=True); os.makedirs(f"{{_r}}/snapshots/{{_v}}", exist_ok=True); open(f"{{_r}}/refs/main", "w").write(_v)
+for f, h in QW.items():
+    _d = f"{{_r}}/snapshots/{{_v}}/{{f}}"
+    if f in NHO: open(_d, "w", encoding="utf-8", newline="").write(NHO[f])
+    elif not os.path.lexists(_d): os.symlink(f"{{_g}}/{{f}}", _d)
+    assert _sha(_d) == h, f"DUNG: Qwen {{f}} khac ban G1 dung"
+os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
+print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
 import importlib.util
@@ -152,2 +161,6 @@
     for a, o, p in P: print(tinh_trang(a, o), flush=True)
+    for a, o, p in P:     # 2x2: chỉ cần ck400; learning rate hằng số nên dừng ở đây không đổi điểm lưu ck400
+        x = f"{{o}}/checkpoint-400/trainer_state.json"
+        if p.poll() is None and os.path.exists(x) and time.time() - os.path.getmtime(x) > 60:
+            p.terminate(); p.wait(); print(f"  [{{a}}] da co ck400, dung nhanh nay", flush=True)
     if time.time() - T_NB > CAT:
@@ -175,3 +188,4 @@
            "dataset_sources": [f"{user}/ar-spice-v1", f"{user}/grpo-luoi-script"] + DS_THEM + ([prev] if False else []),
-           "competition_sources": [], "kernel_sources": []},
+           "competition_sources": [], "kernel_sources": [],
+           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]},
           open(f"{K}/kernel-metadata.json", "w"), indent=1)
````

### make_k_2x2.py, phần khác _bundles/ar_dev/make_k.py

````diff
--- _bundles/ar_dev/make_k.py
+++ make_k_2x2.py
@@ -17,8 +17,9 @@
 user, name, *MODELS = sys.argv[1:]
-assert len(MODELS) == 2, MODELS
+assert MODELS == ["ar_ck400", "matchpb_ck400"], MODELS
+assert os.environ.get("UGROUND") == "hf", "2x2: UGround chỉ có trên Hugging Face, cần người dùng duyệt rồi đặt UGROUND=hf"
+import zipfile
 CAT_H = float(os.environ.get("CAT_H", 10.5))
-R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
-H = os.path.dirname(os.path.abspath(__file__))
-DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")
-os.makedirs(DS + "/images", exist_ok=True); os.makedirs(DS + "/thesis/harness", exist_ok=True); os.makedirs(K, exist_ok=True)
+R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này
+DS, DA, K = f"{R}/_bundles/ar_dev/ds", os.path.join(H, "ds_dev_ad"), os.path.join(H, f"k_{name}")   # DS: dataset ar-dev-v3 đã có; DA: adapter mới + cây trợ năng DEV
+os.makedirs(DA, exist_ok=True); os.makedirs(K, exist_ok=True)
 md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
@@ -29,35 +30,11 @@
 
-# ---- dữ liệu DEV-v3 ----
-TA = f"{R}/harness/dg1_cache/train_ac"
-dev = [json.loads(l) for l in open(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", encoding="utf-8")]
-assert len(dev) == 2223
-shutil.copy2(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", f"{DS}/dev_v3.jsonl")
-imgs = {r["image"] for r in dev}
-with open(f"{DS}/ocr_dev.jsonl", "w", encoding="utf-8") as f:
-    for l in open(f"{TA}/ocr.jsonl", encoding="utf-8"):
-        if json.loads(l)["image"] in imgs:
-            f.write(l)
-for i in imgs:
-    if not os.path.exists(f"{DS}/{i}"):
-        shutil.copy2(f"{TA}/{i}", f"{DS}/{i}")
-taps = [r for r in dev if r["action"]["action_type"] in TAPT and "x" in r["action"]]
-with open(f"{DS}/recs_tap.jsonl", "w", encoding="utf-8") as f:
-    for r in taps:
-        f.write(json.dumps({**r, "gold_instruction": r["target_instruction"]}, ensure_ascii=False) + "\n")
-NT = len(taps)
-# ---- dựng sft_cont_merged + kiểm hoà (như make_k4) ----
-SRC = f"{R}/_bundles/sa3_grpo/ds"
-for d in ("adapter_s1_seed101", "sft_final"):
-    if not os.path.isdir(f"{DS}/{d}"):
-        shutil.copytree(f"{SRC}/{d}", f"{DS}/{d}")
-shutil.copy2(f"{SRC}/mau_0.jsonl", f"{DS}/mau_0.jsonl"); shutil.copy2(f"{SRC}/train_v3.jsonl", f"{DS}/train_v3.jsonl")
-m0 = [json.loads(l) for l in open(f"{DS}/mau_0.jsonl", encoding="utf-8")][:3]
-tv = {(r["episode_id"], r["step_id"]): r for r in map(json.loads, open(f"{DS}/train_v3.jsonl", encoding="utf-8"))}
-need = {tv[(d["episode_id"], d["step_id"])]["image"] for d in m0}
-for i in need:
-    shutil.copy2(f"{SRC}/{i}", f"{DS}/{i}")
-with open(f"{DS}/ocr.jsonl", "w", encoding="utf-8") as f:            # cho kiem_hoa (3 câu nhắc train)
-    for l in open(f"{SRC}/ocr.jsonl", encoding="utf-8"):
-        if json.loads(l)["image"] in need:
-            f.write(l)
+assert hashlib.sha256(open(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", "rb").read()).hexdigest() == "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"
+assert md5(f"{DS}/dev_v3.jsonl") == md5(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl")
+taps = [json.loads(l) for l in open(f"{DS}/recs_tap.jsonl", encoding="utf-8")]; NT = len(taps); assert NT == 1338
+sys.path.insert(0, f"{R}/harness")
+import a11y_inventory as A11Y
+os.environ["HF_HUB_OFFLINE"] = "1"
+z = A11Y._zip(); need = sorted({A11Y.key_for(f"episode_{r['episode_id']}_screenshot_{r['step_id']}.png") for r in taps}); assert len(need) == NT
+with zipfile.ZipFile(f"{DA}/a11y_dev.bin", "w", zipfile.ZIP_DEFLATED) as o:     # đuôi .bin để Kaggle không tự bung
+    for n in need: o.writestr(zipfile.ZipInfo(n), z.read(n), zipfile.ZIP_DEFLATED)
 # ---- adapter GRPO ----
@@ -73,3 +50,3 @@
         assert os.path.exists(f"{s}/adapter_model.safetensors"), f"DUNG: thieu {s}/adapter_model.safetensors"
-        d = f"{DS}/ad/{mo}"
+        d = f"{DA}/ad/{mo}"
         os.makedirs(d, exist_ok=True)
@@ -80,5 +57,5 @@
 for f in PY:
-    shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")
+    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
 for f in ("score_run.py", "metric_exec.py", "a11y_inventory.py"):
-    shutil.copy2(f"{R}/harness/{f}", f"{DS}/thesis/harness/{f}")
+    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/thesis/harness/{f}"), f
 assert md5(f"{DS}/sft_final/adapter_model.safetensors") == "113e2a3e6a0781fd5121acda99962d1b"
@@ -86,5 +63,5 @@
 M = {f: md5(f"{DS}/{f}") for f in PY + ("dev_v3.jsonl", "recs_tap.jsonl", "ocr_dev.jsonl")}
-M.update({f"ad/{mo}/adapter_model.safetensors": md5(f"{DS}/ad/{mo}/adapter_model.safetensors") for mo in MODELS if mo != "sftcont"})
-json.dump({"title": "ar-dev-v3", "id": f"{user}/ar-dev-v3", "licenses": [{"name": "other"}], "isPrivate": True},
-          open(f"{DS}/dataset-metadata.json", "w"), indent=1)
+MA = {f: md5(f"{DA}/{f}") for f in ["a11y_dev.bin"] + [f"ad/{mo}/adapter_model.safetensors" for mo in MODELS]}
+json.dump({"title": "ar-dev-2x2-ad", "id": f"{user}/ar-dev-2x2-ad", "licenses": [{"name": "other"}], "isPrivate": True},
+          open(f"{DA}/dataset-metadata.json", "w"), indent=1)
 
@@ -108,4 +85,31 @@
     assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
+DA = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/a11y_dev.bin", recursive=True)]; assert len(DA) == 1, DA; DA = DA[0]
+for f, h in {MA!r}.items():
+    assert md5(f"{{DA}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
 for f in {PY!r}:
     shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
+QW = {{'chat_template.json': 'ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96', 'config.json': '7ed3eed5be6924cc800e8a5e53fc405c1aab1aaf36bad65c33403b36c56827f5', 'generation_config.json': '533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9', 'merges.txt': '599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3', 'model-00001-of-00002.safetensors': '41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8', 'model-00002-of-00002.safetensors': '365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4', 'model.safetensors.index.json': 'c7dd78a4c6bea60b51332f1baf37b8f8124ecab2c35395a29a29825bf2619768', 'preprocessor_config.json': 'f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0', 'tokenizer.json': 'c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539', 'tokenizer_config.json': '4abd3520120e266da84c0864fee064d1fb10806f02225911a47253dd38dc5f56', 'vocab.json': 'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910'}}
+NHO = {{'generation_config.json': '{{\\n  "bos_token_id": 151643,\\n  "pad_token_id": 151643,\\n  "do_sample": true,\\n  "eos_token_id": [\\n    151645,\\n    151643\\n  ],\\n  "repetition_penalty": 1.05,\\n  "temperature": 0.000001,\\n  "transformers_version": "4.49.0"\\n}}', 'preprocessor_config.json': '{{\\n  "min_pixels": 3136,\\n  "max_pixels": 12845056,\\n  "patch_size": 14,\\n  "temporal_patch_size": 2,\\n  "merge_size": 2,\\n  "image_mean": [\\n    0.48145466,\\n    0.4578275,\\n    0.40821073\\n  ],\\n  "image_std": [\\n    0.26862954,\\n    0.26130258,\\n    0.27577711\\n  ],\\n  "image_processor_type": "Qwen2VLImageProcessor",\\n  "processor_class": "Qwen2_5_VLProcessor"\\n}}'}}
+_g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/model-00001-of-00002.safetensors", recursive=True) if "3b-instruct" in p]
+assert len(_g) == 1, _g; _g = _g[0]
+def _sha(p):
+    h = hashlib.sha256()
+    with open(p, "rb") as f:
+        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
+    return h.hexdigest()
+_r = "/tmp/hf/hub/models--Qwen--Qwen2.5-VL-3B-Instruct"; _v = "66285546d2b821cf421d4f5eb2576359d3770cd3"
+os.makedirs(f"{{_r}}/refs", exist_ok=True); os.makedirs(f"{{_r}}/snapshots/{{_v}}", exist_ok=True); open(f"{{_r}}/refs/main", "w").write(_v)
+for f, h in QW.items():
+    _d = f"{{_r}}/snapshots/{{_v}}/{{f}}"
+    if f in NHO: open(_d, "w", encoding="utf-8", newline="").write(NHO[f])
+    elif not os.path.lexists(_d): os.symlink(f"{{_g}}/{{f}}", _d)
+    assert _sha(_d) == h, f"DUNG: Qwen {{f}} khac ban G1 dung"
+from huggingface_hub import snapshot_download
+print("UGround:", snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06", cache_dir="/tmp/hf/hub"), flush=True)   # ngoại lệ đã duyệt; sau dòng này là offline
+os.makedirs("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs", exist_ok=True); open("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs/main", "w").write("ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
+_a = "/tmp/hf/hub/datasets--HarrytheOrange--parsed_AndroidControl"; _w = "131de08594daf4deb1b10091d50ec4cfc576b397"
+os.makedirs(f"{{_a}}/refs", exist_ok=True); os.makedirs(f"{{_a}}/snapshots/{{_w}}", exist_ok=True); open(f"{{_a}}/refs/main", "w").write(_w)
+shutil.copy(f"{{DA}}/a11y_dev.bin", f"{{_a}}/snapshots/{{_w}}/all_forest_dict.zip")
+os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
+print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
 WS = f"{{W}}/pk/thesis"; shutil.copytree(f"{{D}}/thesis", WS, dirs_exist_ok=True)
@@ -124,6 +128,5 @@
 assert py("sa3_grpo.py", "--kiem-hoa", "--data", D, "--merged", SFTM) == 0, "DUNG: kiem hoa"
-from huggingface_hub import snapshot_download
-print("UGround:", snapshot_download("osunlp/UGround-V1-2B"), flush=True)
 sys.path.insert(0, f"{{WS}}/harness")
 import a11y_inventory as A11Y, score_run as SR
+A11Y._ZIP = zipfile.ZipFile(f"{{DA}}/a11y_dev.bin")   # tiến trình này nạp huggingface_hub trước khi bật offline, nên trỏ thẳng
 recs = [json.loads(l) for l in open(f"{{VD}}/recs_tap.jsonl")]
@@ -139,3 +142,3 @@
     c = ["python", "-u", "sa3_dev.py", "--data", D, "--merged", SFTM, "--out", out]
-    if mo != "sftcont": c += ["--adapter", f"{{D}}/ad/{{mo}}"]
+    if mo != "sftcont": c += ["--adapter", f"{{DA}}/ad/{{mo}}"]
     return c + (["--n", str(n)] if n else [])
@@ -194,3 +197,4 @@
            "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
-           "dataset_sources": [f"{user}/ar-dev-v3"], "competition_sources": [], "kernel_sources": []},
+           "dataset_sources": [f"{user}/ar-dev-v3", f"{user}/ar-dev-2x2-ad"], "competition_sources": [], "kernel_sources": [],
+           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]},
           open(f"{K}/kernel-metadata.json", "w"), indent=1)
````
