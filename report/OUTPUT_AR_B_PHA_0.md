# OUTPUT · AR+B 2×2 pha 0: bộ chấm trên DEV, selftest và replay

Chạy lúc 23/12/2026 22:08:46 giờ VN theo `ACTION_AR_B_2X2_PHA_0_23_12_2026.md`. Chỉ CPU. Không huấn luyện, không nạp trọng số, không sinh câu, không gọi bộ trỏ.
Mọi số trên DEV mang nhãn **[DEV nội bộ, không trích vào bài]**.

## 1. Trạng thái

| phần | trạng thái | phạm vi thực sự đã chạy |
|---|---|---|
| Đầu vào TRAIN-v3, DEV-v3 | PASS | SHA-256, số bước/episode/package, số bước từng loại, khoá trùng, episode chung |
| Bộ chấm eval_action_v1, selftest | PASS | ví dụ trong ACTION và ví dụ tự dựng; chưa có nhãn người |
| Chấm ba nhánh cũ trên DEV | PASS | 2.223 bước mỗi nhánh; tái lập hai cột lịch sử; đối chứng; KTC |
| ar_b_grpo selftest | PASS | SPICE giả, trainer giả, tensor CPU |
| ar_b_grpo replay | PASS | 8.000 câu TRAIN-v3 đã lưu, điểm SPICE và chrF dựng ngược từ tệp sàng |
| SPICE thật (Java) trong hàm thưởng | CHƯA CHẠY | replay không phải xác minh độc lập cho Java SPICE |
| Đường --train trên TRL thật, GPU | CHƯA CHẠY | có mã; phần bọc trainer mới kiểm bằng trainer giả |
| Bốn mô hình mới và phép so AR+B − MATCH+B | CHƯA CHẠY | chưa có đầu ra |
| Người phân xử lỗi của bộ chấm | CHƯA CHẠY | ca đã rút sẵn ở mục 2.7 |

**Lỗi còn mở và chỗ cần biết**

- **Lệch chỉ dẫn:** ACTION ghi không tạo phiên Kaggle và không đẩy dữ liệu; người dùng yêu cầu chạy trên Kaggle, nên lượt này chạy bằng notebook CPU riêng tư với dataset riêng tư. Gói chỉ có các tệp ACTION chỉ định; `descriptors.jsonl` được lọc còn khoá chạm của DEV trước khi đẩy, vì tệp gốc chứa cả bước ngoài DEV. Không có CONFIRM-v3 hay tập test trong gói.
- Bộ chấm mới độc lập về mã với bộ dùng cho thưởng, nhưng cả hai cùng đọc động từ trong câu. Nhánh có AR được thưởng theo tín hiệu gần với thứ bộ chấm đo, nên cần người phân xử trước khi dùng làm thước chính.
- **Lớp `wait` không nhận ra được từ câu:** trong 172 bước log `wait` của DEV, câu chuẩn được bộ chấm nhận là wait ở 0 bước; 168 câu chuẩn trùng câu cuối của history, tức chỉ nhắc lại thao tác trước. Macro-F1 8 lớp vì thế bị kéo xuống ở mọi nguồn câu, kể cả câu chuẩn; FP của click, open_app, input_text cũng phần lớn đến từ các bước này.
- Mã log `click` và câu `Tap the back arrow` cùng dẫn về màn trước; bảng độ nhạy `back_ui` cho biết số Back đổi bao nhiêu nếu coi hai cách nói là một.
- Replay chuẩn hoá bằng độ lệch chuẩn quần thể như ACTION yêu cầu; TRL dùng độ lệch chuẩn mẫu. Tỷ phần theo lớp gần như không đổi, độ lớn |A| khác khoảng 7%.

## 2. Đầu vào và kết quả bộ chấm

### 2.0. Kiểm đầu vào

| tệp | bước / episode / package | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|
| runs/sa_spice_v3/split/train_v3.jsonl | 1000 / 1000 / 369 | 616 | 6 | 135 | 49 | 85 | 39 | 70 | 0 | aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa |
| runs/sa_spice_v3/split/dev_v3.jsonl | 2223 / 600 / 275 | 1328 | 10 | 290 | 143 | 170 | 109 | 172 | 1 | 58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6 |

Episode chung giữa TRAIN và DEV: 0. Khoá trùng: 0 ở cả hai tệp (có trùng thì dừng trước khi tới đây).

Tệp đã đưa vào gói chạy, so SHA-256 với bản trên máy trước khi chạy:

| tệp trong REPO | SHA-256 | ghi chú |
|---|---|---|
| runs/sa_spice_v3/split/train_v3.jsonl | aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa | nguyên bản |
| runs/sa_spice_v3/split/dev_v3.jsonl | 58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6 | nguyên bản |
| runs/sa_spice_v3/mau_k1/mau_0.jsonl | 4c835f3e0ec88dea3396183148f4ea817c823e17d29e21e99a54a9d6ed2eb482 | nguyên bản |
| runs/sa_spice_v3/mau_k1/mau_1.jsonl | f56f30544e5b8c59e614e8e43aea29cd644b9162c0cef2c5858e1edc70da934d | nguyên bản |
| runs/sa_spice_v3/screen/out/sa3_screen_buoc.jsonl | 7c45ce3d96092afc13ceb20555f0f3cf1dee26a56bb4c9237e0cbe991a18b743 | nguyên bản |
| runs/sa_spice_v3/dev/a/dev_sftcont.jsonl | d5571acb7f812483fac1236a7fb2a5327b9c4f2de53a97eb49fff737ffc95c59 | nguyên bản |
| runs/sa_spice_v3/dev/a/score/score_dev_sftcont_raw.jsonl | 5956f8232138f5cce2c129eef71e9357acf579d20af55ecfe3b9aea33314c3a9 | nguyên bản |
| runs/sa_spice_v3/dev/match/dev_match_ck400.jsonl | 9eb9f1a7e98ad887fee0646e7de4d268ee9b706eca979f2aa12fc9584b5e548e | nguyên bản |
| runs/sa_spice_v3/dev/match/score/score_dev_match_ck400_raw.jsonl | e99c3cacade714e647f71af4daadc92d125267423dc194d5aaec6592b0827d40 | nguyên bản |
| runs/sa_spice_v3/dev/b/dev_sa_ck400.jsonl | 92ed9a3df0a782fa443380e69a9a7b6aaaad0fd9f9e0e6530a1cb602db959854 | nguyên bản |
| runs/sa_spice_v3/dev/b/score/score_dev_sa_ck400_raw.jsonl | 745d49f518a20dad904a7f585e861d5953feedf982de00fe0618dc94d98a6b90 | nguyên bản |
| harness/sa3_action_verify.py | 92d8faf0e8538c149b17100c0e5500bd63c72c2ac511fd93b1f8287ce737ebfb | nguyên bản |
| harness/sa3_reward_screen.py | c37b7af741b748f041faac14beff33e2c4288add4243655a1cd00c524c93ac74 | nguyên bản |
| harness/metric_exec.py | 7acb5a6fc75cddf9949e5e83516a9128564d315fa2700e722c63432adabdb510 | nguyên bản |
| harness/grpo_spice.py | dc92e46f0ed341ca73c6deed7c01d96e876d2ccbd5ffbe11af3eb01d2d326d81 | nguyên bản |
| harness/grpo_luoi.py | e4ede6d361b4f6e5463f645e82d9da912fd1e202836db9825e767f5929aa61f5 | nguyên bản |
| harness/build_branch_data.py | 9f3038b11583d1c7c35f41c2777eaea1ee3029d025f60c0d5d232d589baa5960 | nguyên bản |
| harness/dg1_cache/train_ac/descriptors.jsonl | 276c663368ed068bda3f2ffbfa8f8182bcafa7ad3f1bb534b74d965b9dab5f26 | chỉ giữ 1338 dòng thuộc khoá DEV, chép nguyên dòng; tệp gốc có SHA-256 911ace786bf6df4f78e2f55afcc0f288fafeb7164bd92225abf61feaf8f7ef17 |

Bộ chấm khoá trước khi đọc câu của các mô hình: phiên bản `eval-action-v1`, SHA-256 `5cc8d784b6a59f077354cb935bfcb73366ac93ad54235980bcb0cad8dde68e8b`, selftest PASS, lúc 23/12/2026 22:08:40 giờ VN. Quy tắc phát triển trên câu chuẩn TRAIN-v3 và ví dụ tự dựng.

### 2.1–2.7. Kết quả trên DEV

#### Tệp dự đoán và tệp chấm chạm

| nhánh | số khoá | bước không chạm | gold lệch | loại lệch | package lệch | câu trống | khoá chạm | chạm: câu trống | chạm: thiếu điểm | chạm: thiếu hộp | sha256 dự đoán (16 ký tự) | sha256 raw (16 ký tự) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sftcont | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | d5571acb7f812483 | 5956f8232138f5cc |
| match_ck400 | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | 9eb9f1a7e98ad887 | e99c3cacade714e6 |
| sa_ck400 | 2223 | 885 | 0 | 0 | 0 | 0 | 1338 | 0 | 0 | 0 | 92ed9a3df0a782fa | 745d49f518a20dad |

#### 1. Phân loại thao tác trên 2.223 bước, bộ chấm eval-action-v1 [DEV nội bộ, không trích vào bài]

| nguồn câu | Macro-F1 (8 lớp) | trung bình F1 5 lớp | unknown | multi | back_ui | mơ hồ | câu trống | cut96 |
|---|---|---|---|---|---|---|---|---|
| câu chuẩn | 70,41 | 93,61 | 9 | 0 | 10 | 96 | 0 | NA |
| sftcont | 57,85 | 83,98 | 1 | 1 | 3 | 41 | 0 | 0 |
| match_ck400 | 56,52 | 81,87 | 2 | 1 | 14 | 25 | 0 | 0 |
| sa_ck400 | 56,80 | 82,30 | 3 | 1 | 8 | 26 | 0 | 0 |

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

**sftcont**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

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

**match_ck400**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1267 | 0 | 22 | 23 | 7 | 8 | 0 | 0 | 1 | 1328 | 251 | 83,47 | 95,41 | 89,04 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 49 | 0 | 236 | 0 | 1 | 4 | 0 | 0 | 0 | 290 | 32 | 88,06 | 81,38 | 84,59 |
| input_text | 15 | 0 | 0 | 128 | 0 | 0 | 0 | 0 | 0 | 143 | 30 | 81,01 | 89,51 | 85,05 |
| open_app | 7 | 0 | 0 | 0 | 161 | 2 | 0 | 0 | 0 | 170 | 38 | 80,90 | 94,71 | 87,26 |
| navigate_back | 40 | 0 | 3 | 0 | 8 | 58 | 0 | 0 | 0 | 109 | 16 | 78,38 | 53,21 | 63,39 |
| wait | 133 | 1 | 7 | 7 | 22 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

**sa_ck400**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)

| log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home | unknown | n | FP | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| click | 1260 | 0 | 25 | 25 | 6 | 11 | 0 | 0 | 1 | 1328 | 240 | 84,00 | 94,88 | 89,11 |
| long_press | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 1 | 75,00 | 30,00 | 42,86 |
| scroll | 45 | 0 | 240 | 0 | 1 | 3 | 0 | 0 | 1 | 290 | 36 | 86,96 | 82,76 | 84,81 |
| input_text | 13 | 0 | 0 | 130 | 0 | 0 | 0 | 0 | 0 | 143 | 32 | 80,25 | 90,91 | 85,25 |
| open_app | 6 | 0 | 0 | 0 | 160 | 4 | 0 | 0 | 0 | 170 | 36 | 81,63 | 94,12 | 87,43 |
| navigate_back | 38 | 0 | 3 | 0 | 6 | 62 | 0 | 0 | 0 | 109 | 20 | 75,61 | 56,88 | 64,92 |
| wait | 131 | 1 | 8 | 7 | 23 | 1 | 0 | 0 | 1 | 172 | 0 | NA | 0,00 | 0,00 |
| navigate_home | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | NA | 0,00 | 0,00 |

#### 2. Bảng Back, mẫu số 109 bước Back và 2.114 bước khác [DEV nội bộ, không trích vào bài]

| nguồn câu | cách chấm | TP | FP | FN | TN | P | R | F1 | FP/1.000 bước âm |
|---|---|---|---|---|---|---|---|---|---|
| câu chuẩn | eval-action-v1 (chính) | 107 | 2 | 2 | 2112 | 98,17 | 98,17 | 98,17 | 0,95 |
| câu chuẩn | độ nhạy: back_ui tính là Back | 107 | 12 | 2 | 2102 | 89,92 | 98,17 | 93,86 | 5,68 |
| câu chuẩn | bộ cũ canon_action, strict_back=True | 107 | 16 | 2 | 2098 | 86,99 | 98,17 | 92,24 | 7,57 |
| sftcont | eval-action-v1 (chính) | 87 | 33 | 22 | 2081 | 72,50 | 79,82 | 75,98 | 15,61 |
| sftcont | độ nhạy: back_ui tính là Back | 88 | 35 | 21 | 2079 | 71,54 | 80,73 | 75,86 | 16,56 |
| sftcont | bộ cũ canon_action, strict_back=True | 88 | 37 | 21 | 2077 | 70,40 | 80,73 | 75,21 | 17,50 |
| match_ck400 | eval-action-v1 (chính) | 58 | 16 | 51 | 2098 | 78,38 | 53,21 | 63,39 | 7,57 |
| match_ck400 | độ nhạy: back_ui tính là Back | 66 | 22 | 43 | 2092 | 75,00 | 60,55 | 67,01 | 10,41 |
| match_ck400 | bộ cũ canon_action, strict_back=True | 64 | 24 | 45 | 2090 | 72,73 | 58,72 | 64,97 | 11,35 |
| sa_ck400 | eval-action-v1 (chính) | 62 | 20 | 47 | 2094 | 75,61 | 56,88 | 64,92 | 9,46 |
| sa_ck400 | độ nhạy: back_ui tính là Back | 68 | 22 | 41 | 2092 | 75,56 | 62,39 | 68,34 | 10,41 |
| sa_ck400 | bộ cũ canon_action, strict_back=True | 68 | 23 | 41 | 2091 | 74,73 | 62,39 | 68,00 | 10,88 |

FP của Back tách theo mã log (bộ chấm chính):

| nguồn câu | click | long_press | scroll | input_text | open_app | wait | navigate_home |
|---|---|---|---|---|---|---|---|
| câu chuẩn | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| sftcont | 20 | 0 | 7 | 0 | 4 | 1 | 1 |
| match_ck400 | 8 | 0 | 4 | 0 | 2 | 1 | 1 |
| sa_ck400 | 11 | 0 | 3 | 0 | 4 | 1 | 1 |

#### 3. Câu đối chứng trên cùng DEV [DEV nội bộ, không trích vào bài]

| câu | Back TP | Back FP | Back FN | Back F1 | recall Wait | recall Open App | tỷ lệ unknown | câu trống |
|---|---|---|---|---|---|---|---|---|
| luôn `Tap Cancel.` | 0 | 0 | 109 | 0,00 | 0,00 | 0,00 | 0,00 | 0 |
| luôn `Go back.` | 109 | 2114 | 0 | 9,35 | 0,00 | 0,00 | 0,00 | 0 |
| lặp câu cuối history | 31 | 65 | 78 | 30,24 | 0,00 | 0,59 | 23,12 | 509 |
| luôn `xyz ???` | 0 | 0 | 109 | 0,00 | 0,00 | 0,00 | 100,00 | 0 |
| câu chuẩn | 107 | 2 | 2 | 98,17 | 0,00 | 97,65 | 0,40 | 0 |
| sftcont | 87 | 33 | 22 | 75,98 | 0,00 | 95,29 | 0,04 | 0 |
| match_ck400 | 58 | 16 | 51 | 63,39 | 0,00 | 94,71 | 0,09 | 0 |
| sa_ck400 | 62 | 20 | 47 | 64,92 | 0,00 | 94,12 | 0,13 | 0 |

#### 4–5. Bước chạm, mẫu số 1.338 [DEV nội bộ, không trích vào bài]

| nhánh | GA | Exec-Box cũ | Exec-Voronoi cũ | Box-log-v1 (chẩn đoán) | Box cũ 0 thành 1 | Box cũ 1 thành 0 |
|---|---|---|---|---|---|---|
| sftcont | 71,08 | 70,33 | 62,93 | 69,43 | 1 | 13 |
| match_ck400 | 72,57 | 71,90 | 64,65 | 71,08 | 2 | 13 |
| sa_ck400 | 72,20 | 71,52 | 64,28 | 70,63 | 2 | 14 |

Box-log-v1 = điểm trong hộp, loại thao tác theo bộ chấm mới khớp mã log, không phát hiện bật/tắt trái với câu chuẩn. Chỉ để chẩn đoán, không dùng để chọn thước.

#### 6. So cặp, KTC 95% bootstrap ghép cặp theo 275 package của split, 10.000 lần, seed 20261223 [DEV nội bộ, không trích vào bài]

| phép so | số đo (%, riêng FP là số bước) | nhánh đầu | nhánh sau | chênh | KTC 95% | lượt không xác định |
|---|---|---|---|---|---|---|
| match_ck400 − sftcont | Back P | 78,38 | 72,50 | +5,88 | [-1,28; +12,78] | 0 |
| match_ck400 − sftcont | Back R | 53,21 | 79,82 | -26,61 | [-36,00; -18,27] | 0 |
| match_ck400 − sftcont | Back F1 | 63,39 | 75,98 | -12,59 | [-21,40; -5,46] | 0 |
| match_ck400 − sftcont | Back FP/1.000 bước âm | 7,57 | 15,61 | -8,04 | [-12,46; -4,31] | 0 |
| match_ck400 − sftcont | GA | 72,57 | 71,08 | +1,49 | [+0,57; +2,45] | 0 |
| match_ck400 − sftcont | Exec-Box cũ | 71,90 | 70,33 | +1,57 | [+0,68; +2,52] | 0 |
| match_ck400 − sftcont | Exec-Voronoi cũ | 64,65 | 62,93 | +1,72 | [+0,84; +2,64] | 0 |
| sa_ck400 − sftcont | Back P | 75,61 | 72,50 | +3,11 | [-3,99; +10,61] | 0 |
| sa_ck400 − sftcont | Back R | 56,88 | 79,82 | -22,94 | [-31,96; -14,81] | 0 |
| sa_ck400 − sftcont | Back F1 | 64,92 | 75,98 | -11,06 | [-19,15; -3,95] | 0 |
| sa_ck400 − sftcont | Back FP/1.000 bước âm | 9,46 | 15,61 | -6,15 | [-10,56; -2,39] | 0 |
| sa_ck400 − sftcont | GA | 72,20 | 71,08 | +1,12 | [+0,20; +2,07] | 0 |
| sa_ck400 − sftcont | Exec-Box cũ | 71,52 | 70,33 | +1,20 | [+0,26; +2,16] | 0 |
| sa_ck400 − sftcont | Exec-Voronoi cũ | 64,28 | 62,93 | +1,35 | [+0,33; +2,40] | 0 |
| sa_ck400 − match_ck400 | Back P | 75,61 | 78,38 | -2,77 | [-7,45; +1,92] | 0 |
| sa_ck400 − match_ck400 | Back R | 56,88 | 53,21 | +3,67 | [+0,81; +7,83] | 0 |
| sa_ck400 − match_ck400 | Back F1 | 64,92 | 63,39 | +1,53 | [-1,52; +5,37] | 0 |
| sa_ck400 − match_ck400 | Back FP/1.000 bước âm | 9,46 | 7,57 | +1,89 | [+0,00; +4,22] | 0 |
| sa_ck400 − match_ck400 | GA | 72,20 | 72,57 | -0,37 | [-1,17; +0,40] | 0 |
| sa_ck400 − match_ck400 | Exec-Box cũ | 71,52 | 71,90 | -0,37 | [-1,17; +0,40] | 0 |
| sa_ck400 − match_ck400 | Exec-Voronoi cũ | 64,28 | 64,65 | -0,37 | [-1,15; +0,40] | 0 |

Mỗi lượt rút lại đủ các hàng của từng package rồi tính lại từ tổng TP/FP/FN. Lượt không xác định: mẫu số bằng 0 ở một trong hai nhánh.

#### 7. Ca để phân xử, tối đa 5 ca mỗi nhóm, seed 20261223 [DEV nội bộ, không trích vào bài]

Gộp ca của mọi nhánh mô hình rồi mới rút. Email, đường dẫn và dãy từ 7 chữ số đã che. Cột Box ghi Exec-Box cũ / Box-log-v1.

**Back bỏ sót** (tổng 120 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| sa_ck400 | 10616_1 | Go back to the screen | Click on the 50/700 Mastery Points | navigate_back | click | CL1 | - | - |
| sa_ck400 | 11269_1 | go back | click on the back icon at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |
| sa_ck400 | 15454_0 | Go back to the previous page | Open the limeroad app | navigate_back | open_app | OA1 | - | - |
| sa_ck400 | 13834_0 | Go back to the screen | Click on the JRR Tolkien book file | navigate_back | click | CL1 | - | - |
| sftcont | 12546_0 | Go back to the news app. | Open the Deccan Herald news app. | navigate_back | open_app | OA1 | - | - |

**Back báo thừa** (tổng 69 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| match_ck400 | 11922_0 | Open the Google Drive app | Go back to the previous page | open_app | navigate_back | BK1 | - | - |
| sftcont | 7731_2 | Click on the Discard button at the bottom left of the screen | Go back to previous page of the app | click | navigate_back | BK1 | - | 1 / 0 |
| sa_ck400 | 7995_0 | Open the MobiDrive app | Go back to the previous page | open_app | navigate_back | BK1 | - | - |
| match_ck400 | 6761_5 | Click on "Robo Mid Back Office Chair". | Go back. | click | navigate_back | BK1 | - | 0 / 0 |
| sa_ck400 | 14629_0 | Click on the arrow icon at the top left corner of the screen. | Go back to the previous page. | click | navigate_back | BK1 | - | 1 / 0 |

**back_ui** (tổng 25 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| match_ck400 | 13942_2 | Get back to the previous page of the app | Click on the back icon at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |
| match_ck400 | 327_1 | Go back to the previous page | Click on the arrow icon at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |
| match_ck400 | 9831_0 | Go back to the previous page | Click on the arrow icon on the top left corner of the screen. | navigate_back | click | CL1 | back_ui | - |
| sa_ck400 | 11944_0 | Go back to the home screen of the app. | Click on the back icon at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |
| sa_ck400 | 7995_1 | Go back to the previous page | Click on the back icon at the top left corner of the screen | navigate_back | click | CL1 | back_ui | - |

**Wait lặp lịch sử** (tổng 422 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| sftcont | 1593_4 | Click on the No thanks option to remove this pop up window. | Click on the No thanks option to remove this pop up window. | wait | click | CL1 | - | - |
| match_ck400 | 8505_3 | Swipe towards left side to go backward for 3 seconds | Swipe towards left side to go backward for 3 seconds | wait | scroll | SC1 | - | - |
| match_ck400 | 1593_4 | Click on the No thanks option to remove this pop up window. | Click on the No thanks option to remove this pop up window. | wait | click | CL1 | - | - |
| sftcont | 5750_7 | Click on the search button | Click on the search button | wait | click | CL1 | - | - |
| sa_ck400 | 1324_24 | click on the option save . | click on the option save . | wait | click | CL1 | - | - |

**Open App nhầm click** (tổng 17 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| sa_ck400 | 1593_0 | Open the PowerPoint app. | Click on the plus icon at the bottom right corner of the screen to create a new slide. | open_app | click | CL1 | - | - |
| sa_ck400 | 11442_0 | open Snapdeal app | Click on the search icon at the top of the screen | open_app | click | CL1 | - | - |
| sftcont | 13712_1 | open Keep Note app | open google play store | open_app | click | GM2 | mo_ho | - |
| match_ck400 | 6866_0 | Open the Flora app | click on the gallery icon at the top right corner of the screen | open_app | click | CL1 | - | - |
| match_ck400 | 3953_0 | Open the Google Contacts app. | Click on the three dots at the top right corner of the screen | open_app | click | CL1 | - | - |

**chạm–nhập** (tổng 118 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| sa_ck400 | 4001_5 | Type Full Name | Add Full Name | input_text | click | GM2 | mo_ho | - |
| match_ck400 | 6529_7 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |
| sa_ck400 | 6529_3 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |
| match_ck400 | 14667_4 | enter the second number 97 | enter the second number 97 | click | input_text | IN1 | - | 0 / 0 |
| match_ck400 | 6529_3 | type We Make | type We Make | click | input_text | IN1 | - | 0 / 0 |

**hai cách chấm Box bất đồng** (tổng 45 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| match_ck400 | 15993_0 | Tap on the Walk Luangwa magazine | Open the Flipsnack magazine app | click | open_app | OA1 | - | 1 / 0 |
| sa_ck400 | 11922_1 | Click on the back icon at the top left corner of the screen | Go back to the previous screen | click | navigate_back | BK1 | - | 1 / 0 |
| sa_ck400 | 2204_0 | click on back page button ( backward arrow) to view the details of File named "perfect" | go back | click | navigate_back | BK1 | - | 1 / 0 |
| sa_ck400 | 14667_1 | enter the first number 26 | enter the first number 26 | click | input_text | IN1 | - | 1 / 0 |
| match_ck400 | 1093_4 | Type world Trade Center Railway Station as Ending Location. | Click on the second input box to enter the ending location. | click | click | CL1 | - | 0 / 1 |

**đồng thuận** (tổng 4553 ca)

| nhánh | ID | câu chuẩn | câu sinh | log | dự đoán | quy tắc | cờ | Box |
|---|---|---|---|---|---|---|---|---|
| sftcont | 5750_4 | Enter the Ac Hotel Honolulu | Search for Honolulu | input_text | input_text | IN2 | - | - |
| sftcont | 5594_0 | Swipe down on the screen to view the comments | Swipe up to view the reviews option | scroll | scroll | SC1 | - | - |
| sa_ck400 | 13561_3 | Click on the "America/Dawson _ creek" tab" | Click on the tab "America/Dawson_Creek". | click | click | CL1 | - | 1 / 1 |
| sftcont | 4851_2 | Click on the Filter | Click on the Filter option at the top right of the screen | click | click | CL1 | - | 1 / 1 |
| match_ck400 | 12984_9 | Scroll Down the minutes section | Scroll up the hour section | scroll | scroll | SC1 | - | - |

#### Số thực tế so với đích

| phép kiểm | đích | thực tế | kết quả |
|---|---|---|---|
| sftcont: Exec-Voronoi / Exec-Box lịch sử | 62,93 / 70,33 | 62,93 / 70,33 | PASS |
| match_ck400: Exec-Voronoi / Exec-Box lịch sử | 64,65 / 71,90 | 64,65 / 71,90 | PASS |
| sa_ck400: Exec-Voronoi / Exec-Box lịch sử | 64,28 / 71,52 | 64,28 / 71,52 | PASS |
| Back: TP+FN / TN+FP mọi hàng | 109 / 2.114 | đúng mọi hàng | PASS |
| luôn Go back: TP / FP / FN | 109 / 2.114 / 0 | 109 / 2114 / 0 | PASS |
| luôn Tap Cancel: Back TP / FP | 0 / 0 | 0 / 0 | PASS |

## 3. Selftest, replay và B

### 3.1. Replay trên TRAIN-v3, so với đích

Đây là kiểm tra đường tính, không phải F1 của mô hình sau train.

| phép kiểm | đích | thực tế | kết quả |
|---|---|---|---|
| đủ khoá: TRAIN = mẫu = sàng, mỗi khoá 8 mẫu | 1.000 | 1.000 | PASS |
| MATCH dựng lại, sai số lớn nhất so với điểm đã lưu | ≤ 1e-8 | 5.6e-17 | PASS |
| số nhóm chạm có thưởng AR khác MATCH | 0/622 | 0/622 | PASS |
| số nhóm, bộ lọc cũ / bộ lọc chặt | 22 / 18 | 22 / 18 | PASS |
| MATCH: Back trong tổng \|A\| (%) | 4,1 | 4,1 | PASS |
| MATCH: nhóm không tín hiệu trước B | 173 | 173 | PASS |
| MATCH: Back đúng loại có A âm, bộ lọc cũ | 37/120 | 37/120 | PASS |
| MATCH: Back đúng loại, bộ lọc chặt âm/0/dương | 27/6/59 | 27/6/59 | PASS |
| MATCH: tổng \|A\| sau = trọng số × trước, từng lớp | đúng 6 lớp | đúng 6 lớp | PASS |
| MATCH+B: Back trong tổng \|A\| (%) | 8,8 | 8,8 | PASS |
| MATCH+B: nhóm không tín hiệu trước B | 173 | 173 | PASS |
| MATCH+B: Back đúng loại có A âm, bộ lọc cũ | 37/120 | 37/120 | PASS |
| MATCH+B: Back đúng loại, bộ lọc chặt âm/0/dương | 27/6/59 | 27/6/59 | PASS |
| MATCH+B: tổng \|A\| sau = trọng số × trước, từng lớp | đúng 6 lớp | đúng 6 lớp | PASS |
| AR: Back trong tổng \|A\| (%) | 3,1 | 3,1 | PASS |
| AR: nhóm không tín hiệu trước B | 139 | 139 | PASS |
| AR: Back đúng loại có A âm, bộ lọc cũ | 0/120 | 0/120 | PASS |
| AR: Back đúng loại, bộ lọc chặt âm/0/dương | 0/0/92 | 0/0/92 | PASS |
| AR: tổng \|A\| sau = trọng số × trước, từng lớp | đúng 6 lớp | đúng 6 lớp | PASS |
| AR+B: Back trong tổng \|A\| (%) | 6,6 | 6,6 | PASS |
| AR+B: nhóm không tín hiệu trước B | 139 | 139 | PASS |
| AR+B: Back đúng loại có A âm, bộ lọc cũ | 0/120 | 0/120 | PASS |
| AR+B: Back đúng loại, bộ lọc chặt âm/0/dương | 0/0/92 | 0/0/92 | PASS |
| AR+B: tổng \|A\| sau = trọng số × trước, từng lớp | đúng 6 lớp | đúng 6 lớp | PASS |

### 3.2. B hoạt động

Tỷ phần (%) của từng lớp trong tổng |A|, trước và sau khi nhân trọng số, tính từ tổng tích luỹ 1.000 nhóm.

| nhánh | lúc | tap | scroll | open_app | wait | input_text | navigate_back | tổng \|A\| |
|---|---|---|---|---|---|---|---|---|
| trọng số | - | 1,0000 | 2,1465 | 2,7051 | 1,0000 | 3,0000 | 3,0000 | - |
| MATCH | trước B | 71,2 | 10,8 | 4,7 | 3,3 | 6,0 | 4,1 | 5472,7 |
| MATCH | sau B | 71,2 | 10,8 | 4,7 | 3,3 | 6,0 | 4,1 | 5472,7 |
| MATCH+B | trước B | 71,2 | 10,8 | 4,7 | 3,3 | 6,0 | 4,1 | 5472,7 |
| MATCH+B | sau B | 50,7 | 16,4 | 9,0 | 2,3 | 12,7 | 8,8 | 7684,4 |
| AR | trước B | 69,1 | 11,2 | 7,8 | 3,2 | 5,5 | 3,1 | 5638,8 |
| AR | sau B | 69,1 | 11,2 | 7,8 | 3,2 | 5,5 | 3,1 | 5638,8 |
| AR+B | trước B | 69,1 | 11,2 | 7,8 | 3,2 | 5,5 | 3,1 | 5638,8 |
| AR+B | sau B | 48,2 | 16,8 | 14,7 | 2,2 | 11,5 | 6,6 | 8089,6 |

Câu trống trong 8.000 mẫu: 32. Câu có điểm chrF đã lưu bằng 0, dùng c = 0 theo quy ước: 8.

### 3.3. Log nguyên văn

`eval_action_v1.py --selftest`

```text
PASS 'Go back.' -> navigate_back BK1 []
PASS 'Return to the previous screen.' -> navigate_back BK2 []
PASS 'Tap the back arrow.' -> click CL1 ['back_ui']
PASS 'Click on Back.' -> click CL1 ['back_ui']
PASS 'Tap Background.' -> click CL1 []
PASS 'Tap the pause button.' -> click CL1 []
PASS 'Press and hold the playlist.' -> long_press LP2 []
PASS 'Long press the playlist.' -> long_press LP1 []
PASS 'Scroll down.' -> scroll SC1 []
PASS 'Type 100 in the field.' -> input_text IN1 []
PASS 'Open the Zoom app.' -> open_app OA1 []
PASS 'Tap the Zoom icon.' -> click CL1 []
PASS 'Wait for the screen to load.' -> wait WA1 []
PASS 'Go to the home screen.' -> navigate_home HM1 []
PASS 'Tap Search, then type Paris.' -> click CL1 ['multi']
PASS '' -> unknown UK0 []
PASS '   \n' -> unknown UK0 []
PASS 'xyz ???' -> unknown UK2 []
PASS trạng thái 'Click on Off.' so 'Click on Off.' -> không xung đột
PASS trạng thái 'Turn on Wi-Fi.' so 'Turn off Wi-Fi.' -> xung đột
PASS trạng thái 'Click on the menu' so 'Turn off Wi-Fi' -> không xung đột
PASS trạng thái 'Click on Off' so 'Click on On' -> xung đột
PASS trạng thái 'Enable notifications' so 'Click on disable notifications' -> xung đột
PASS trạng thái 'Turn the Wi-Fi on' so 'Turn on the Wi-Fi' -> không xung đột
PASS trạng thái 'Click on Wi-Fi on the left' so 'Turn off Wi-Fi' -> không xung đột
PASS bất biến theo tên nhánh, nhãn log, câu chuẩn
eval-action-v1: 65/65 phép thử qua (tối thiểu 18, thêm 39, trạng thái 7, bất biến 1)
sha256 5cc8d784b6a59f077354cb935bfcb73366ac93ad54235980bcb0cad8dde68e8b
```

`ar_b_grpo.py --selftest (bỏ dòng log từng lần gọi thưởng)`

```text
PASS 1. câu trống nhận 0 ở mọi nhánh
PASS 2. AR = MATCH ở chạm, nhấn giữ, wait và khi câu chuẩn không đáng tin
PASS 3. Back đồng nghĩa nhận 1, Click on the close icon nhận 0
PASS 4. nút Back nhận t = 1
PASS 5. không phân loại được nhận t = 0,5
PASS 6. sai loại nhận 0; Scroll up và Scroll down cùng loại
PASS 7. phạt dài
PASS 8. dừng khi None/NaN/Inf, thiếu kết quả, lệch số hàng, thiếu nhãn, nhánh lạ
PASS 9. bốn nhánh: LAST khớp danh sách trả ra; cặp có B và không B cùng vector thưởng
PASS 10. trọng số B khớp 2,1465 · 2,7051 · 3 · 3
PASS 11. trainer giả: B nhân đúng một lần sau chuẩn hoá, tắt khi eval, reward và phần KL không đổi, giữ dtype
PASS 12. dừng khi thiếu hàng, sai shape, sai key, trộn nhóm, sai nhãn, nhân hoặc bọc lần hai
PASS 13. tỷ phần tính từ tổng tích luỹ, lô toàn 0 không chia, nối tiếp không đếm trùng
PASS 14. chặn nối tiếp sai nhánh hoặc khác cấu hình
PASS 15. chrF thật (2.6.0) ở nhánh scroll
selftest ar_b_grpo ar-b-2x2-1: 15 nhóm phép thử qua · SPICE giả · trainer giả · không nạp mô hình
```

`ar_b_grpo.py --replay`

```text
PASS đủ khoá: TRAIN = mẫu = sàng, mỗi khoá 8 mẫu: đích 1.000, thực tế 1.000
PASS MATCH dựng lại, sai số lớn nhất so với điểm đã lưu: đích ≤ 1e-8, thực tế 5.6e-17
PASS số nhóm chạm có thưởng AR khác MATCH: đích 0/622, thực tế 0/622
PASS số nhóm, bộ lọc cũ / bộ lọc chặt: đích 22 / 18, thực tế 22 / 18
PASS MATCH: Back trong tổng |A| (%): đích 4,1, thực tế 4,1
PASS MATCH: nhóm không tín hiệu trước B: đích 173, thực tế 173
PASS MATCH: Back đúng loại có A âm, bộ lọc cũ: đích 37/120, thực tế 37/120
PASS MATCH: Back đúng loại, bộ lọc chặt âm/0/dương: đích 27/6/59, thực tế 27/6/59
PASS MATCH: tổng |A| sau = trọng số × trước, từng lớp: đích đúng 6 lớp, thực tế đúng 6 lớp
PASS MATCH+B: Back trong tổng |A| (%): đích 8,8, thực tế 8,8
PASS MATCH+B: nhóm không tín hiệu trước B: đích 173, thực tế 173
PASS MATCH+B: Back đúng loại có A âm, bộ lọc cũ: đích 37/120, thực tế 37/120
PASS MATCH+B: Back đúng loại, bộ lọc chặt âm/0/dương: đích 27/6/59, thực tế 27/6/59
PASS MATCH+B: tổng |A| sau = trọng số × trước, từng lớp: đích đúng 6 lớp, thực tế đúng 6 lớp
PASS AR: Back trong tổng |A| (%): đích 3,1, thực tế 3,1
PASS AR: nhóm không tín hiệu trước B: đích 139, thực tế 139
PASS AR: Back đúng loại có A âm, bộ lọc cũ: đích 0/120, thực tế 0/120
PASS AR: Back đúng loại, bộ lọc chặt âm/0/dương: đích 0/0/92, thực tế 0/0/92
PASS AR: tổng |A| sau = trọng số × trước, từng lớp: đích đúng 6 lớp, thực tế đúng 6 lớp
PASS AR+B: Back trong tổng |A| (%): đích 6,6, thực tế 6,6
PASS AR+B: nhóm không tín hiệu trước B: đích 139, thực tế 139
PASS AR+B: Back đúng loại có A âm, bộ lọc cũ: đích 0/120, thực tế 0/120
PASS AR+B: Back đúng loại, bộ lọc chặt âm/0/dương: đích 0/0/92, thực tế 0/0/92
PASS AR+B: tổng |A| sau = trọng số × trước, từng lớp: đích đúng 6 lớp, thực tế đúng 6 lớp
{"ty_phan": {"MATCH": {"truoc": {"tap": 0.7123087198722271, "scroll": 0.10750972489154612, "open_app": 0.04654321296404651, "wait": 0.03288086004423045, "input_text": 0.0596184443989659, "navigate_back": 0.0411390378289839}, "sau": {"tap": 0.7123087198722271, "scroll": 0.10750972489154612, "open_app": 0.04654321296404651, "wait": 0.03288086004423045, "input_text": 0.0596184443989659, "navigate_back": 0.0411390378289839}, "tong_truoc": 5472.694082228073, "tong_sau": 5472.694082228073}, "MATCH+B": {"truoc": {"tap": 0.7123087198722271, "scroll": 0.10750972489154612, "open_app": 0.04654321296404651, "wait": 0.03288086004423045, "input_text": 0.0596184443989659, "navigate_back": 0.0411390378289839}, "sau": {"tap": 0.5072936075085782, "scroll": 0.16434904600787034, "open_app": 0.08966711948616904, "wait": 0.02341716399711408, "input_text": 0.12737758877341615, "navigate_back": 0.08789547422685208}, "tong_truoc": 5472.694082228073, "tong_sau": 7684.401416192245}, "AR": {"truoc": {"tap": 0.6913215685443502, "scroll": 0.11245827885073333, "open_app": 0.07772555658597623, "wait": 0.031912072822781315, "input_text": 0.05520857280483324, "navigate_back": 0.03137395039132563}, "sau": {"tap": 0.6913215685443502, "scroll": 0.11245827885073333, "open_app": 0.07772555658597623, "wait": 0.031912072822781315, "input_text": 0.05520857280483324, "navigate_back": 0.03137395039132563}, "tong_truoc": 5638.834217442918, "tong_sau": 5638.834217442918}, "AR+B": {"truoc": {"tap": 0.6913215685443502, "scroll": 0.11245827885073333, "open_app": 0.07772555658597623, "wait": 0.031912072822781315, "input_text": 0.05520857280483324, "navigate_back": 0.03137395039132563}, "sau": {"tap": 0.4818820980337616, "scroll": 0.16825982249030755, "open_app": 0.14655824508359871, "wait": 0.02224414412069875, "input_text": 0.11544854422230859, "navigate_back": 0.06560714604932474}, "tong_truoc": 5638.834217442918, "tong_sau": 8089.629666406642}}, "cau_trong": 32, "chrf_bang_0": 8, "w": {"tap": 1.0, "scroll": 2.1464872250743556, "open_app": 2.7051149807029513, "wait": 1.0, "input_text": 3.0, "navigate_back": 3.0}}
```

### 3.4. Môi trường, lệnh tái lập, mã

Python 3.13.18 · Linux-6.18.67+-x86_64-with-glibc2.39 · numpy 2.1.3 · torch 2.11.0+cpu · sacrebleu 2.6.0 · trl không cài · transformers 5.20.2

```bash
# đặt bốn tệp ở phụ lục vào ROOT/_ar_b_2312/
cd ROOT/_ar_b_2312
python -B pha0.py --repo ROOT/thesis-master --out ROOT/OUTPUT_AR_B_PHA_0.md
```

| tệp (ROOT/_ar_b_2312/) | SHA-256 |
|---|---|
| eval_action_v1.py | 5cc8d784b6a59f077354cb935bfcb73366ac93ad54235980bcb0cad8dde68e8b |
| cham_dev.py | dc72a616c2969fb663ae6f05eeff9f4aaeb6a4f0242093565c7a04a8503edf38 |
| ar_b_grpo.py | bc76fe1c523caf11c9063a4fa8861be4b204d18e78a9d0931f526f6d22c16e4a |
| pha0.py | 648e062d98fa3c5a5f21afb92dd1172f35c79fc36f5cea26b914e7cb85b56ba9 |

### 3.5. Lệnh dự kiến cho bốn nhánh (CHƯA CHẠY)

Đặt phẳng trong W: `ar_b_grpo.py` và các tệp `sa3_grpo.py`, `grpo_luoi.py`, `grpo_spice.py`, `build_branch_data.py`, `sa3_reward_screen.py`, `sa3_action_verify.py`, `h4_spice_tuple_7_11.py` của `harness/`. D là thư mục có `train_v3.jsonl`, `ocr.jsonl`, `images/`, `adapter_s1_seed101/`, `sft_final/`, `mau_0.jsonl`.

```bash
python grpo_spice.py --merge --bundle D --adapter D/adapter_s1_seed101 --merged W/s1_merged
python sa3_grpo.py --hoa --data D --merged-s1 W/s1_merged --merged W/sft_cont_merged
python sa3_grpo.py --kiem-hoa --data D --merged W/sft_cont_merged
python -B ar_b_grpo.py --train --arm MATCH --data D --merged W/sft_cont_merged --out W/ab23_match_101 --resume auto
python -B ar_b_grpo.py --train --arm MATCH+B --data D --merged W/sft_cont_merged --out W/ab23_matchb_101 --resume auto
python -B ar_b_grpo.py --train --arm AR --data D --merged W/sft_cont_merged --out W/ab23_ar_101 --resume auto
python -B ar_b_grpo.py --train --arm AR+B --data D --merged W/sft_cont_merged --out W/ab23_arb_101 --resume auto
# chấm lại đầu ra DEV bằng cùng bộ chấm, sau khi có câu và điểm chạm của từng nhánh
python -B cham_dev.py --repo ROOT/thesis-master --khong-cu --nhanh ab23_match_101=O/dev_match.jsonl --nhanh ab23_matchb_101=O/dev_matchb.jsonl \
  --nhanh ab23_ar_101=O/dev_ar.jsonl --nhanh ab23_arb_101=O/dev_arb.jsonl \
  --so ab23_arb_101-ab23_matchb_101 --so ab23_arb_101-ab23_ar_101 --so ab23_arb_101-ab23_match_101
```

Siêu tham số khoá trong mã (`CAU_HINH`), không đổi được từ dòng lệnh; tệp `ab_manifest.json` chặn nối tiếp sai nhánh hoặc khác cấu hình. Mã giữ nền ở fp16, không dùng 4-bit, như các lượt từ SFT-cont trước đây.

## 4. Chờ chat phân tích và người dùng quyết

- Bộ chấm `eval_action_v1` có đủ tin cậy không, sau khi đọc các ca ở mục 2.7.
- Có giữ thiết kế 2×2 không.
- Dùng thước chạm nào.
- Giới hạn số Back báo thừa và mức giảm chấp nhận được ở bước chạm.
- Tiêu chí chọn điểm lưu.
- Ngân sách GPU.

Để tính ngân sách: repo đã có hai lượt cũ cùng công thức với `MATCH` và `AR+B` (hạt 101, tháng 12/2026, thư mục `runs/ar_spice/g1`). Lượt này không đọc và không dùng số của chúng.

Lượt này không áp ngưỡng 72/104, không đặt biên −0,5, không chọn mô hình và không kết luận AR+B hơn nhánh nào.

## Phụ lục. Mã nguồn nguyên văn

### eval_action_v1.py

````python
# -*- coding: utf-8 -*-
"""eval_action_v1: bộ phân loại thao tác của MỘT câu hướng dẫn tiếng Anh (ACTION AR+B 2×2 pha 0, mục 3.1).

Độc lập với sa3_action_verify.py (bộ đó dùng cho thưởng): không import, không chép biểu thức của nó.
`phan_loai(cau)` chỉ nhận chính câu cần phân loại, trả dict(ma, quy_tac, co):
  ma       một trong tám mã log hoặc "unknown"
  quy_tac  mã quy tắc đã quyết định
  co       danh sách cờ: multi · back_ui · mo_ho (quy tắc suy từ động từ không nói thẳng thao tác, hoặc câu có hai cách đọc)

Quy ước: chấm hành động được yêu cầu ĐẦU TIÊN; động từ đứng đầu mệnh lệnh quyết định loại, tên nút phía sau thì không.
Phát triển trên câu chuẩn TRAIN-v3 và ví dụ tự dựng; không xem câu mô hình trên DEV khi viết quy tắc.

  python -B eval_action_v1.py --selftest
"""
import argparse, hashlib, inspect, re, unicodedata

VERSION = "eval-action-v1"
MA = ("click", "long_press", "scroll", "input_text", "open_app", "navigate_back", "wait", "navigate_home")
UNKNOWN = "unknown"

# ---------------------------------------------------------------- chuẩn hoá
_NHAY = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-"})


def chuan_hoa(cau):
    s = unicodedata.normalize("NFKC", cau or "").translate(_NHAY).lower()
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- quy tắc theo động từ đứng đầu mệnh lệnh
_THE = r"(?:the |your |my |this |that |a |an )?"
_CUOI = r"\s*[.!]*$"
_APP = r"(?:apps?|application|aap)"
_TRONG_APP = r"\b(?:of|in|on|from|within|inside|for) (?:the|this|that|your) " + _APP + r"\b"
_HOME = r"(?:device |phone |android |main )?home ?(?:screen|page)"

# (mã quy tắc, mã thao tác, biểu thức khớp từ ĐẦU mệnh lệnh, có mơ hồ không)
QUY_TAC = [
    ("LP1", "long_press", r"long[- ]?(?:press|tap|click|touch|hold)\b", False),
    ("LP2", "long_press", r"(?:press|tap|touch|click) (?:and )?hold\b", False),
    ("LP3", "long_press", r"hold (?:down|the|on (?:the|to))\b", True),
    ("WA1", "wait", r"wait\b", False),
    ("WA2", "wait", r"(?:let|allow) .{1,60}\bload\b", False),
    ("WA3", "wait", r"pause (?:for|until)\b", False),
    ("BK3", "navigate_back", r"(?:press|use|hit|tap|click)(?: on)? " + _THE + r"(?:system|device|phone|android|hardware)(?:'s)? back\b", False),
    ("BK1", "navigate_back", r"(?:go|get|navigate|move|come|head|switch|turn) ?back\b(?! (?:\d|a few|ten|five|thirty)\S* ?(?:seconds?|minutes?|secs?))", False),
    ("BK2", "navigate_back", r"return(?: back)?(?: to\b|" + _CUOI + ")", False),
    ("BK4", "navigate_back", r"back(?: to\b.*)?" + _CUOI, True),
    ("HM1", "navigate_home", r"(?:go|navigate|head|move|exit|get)(?: directly)? to " + _THE + _HOME + r"\b(?!.*" + _TRONG_APP + r")(?! (?:tab|icon|button|option|menu|section)\b)", False),
    ("HM2", "navigate_home", r"(?:press|use|hit) " + _THE + r"(?:system |device |phone |android )home (?:button|key)\b", False),
    ("SC1", "scroll", r"(?:scroll|swipe|flick|fling)\b", False),
    ("SC2", "scroll", r"(?:drag|slide)\b", True),
    ("OA1", "open_app", r"(?:open|launch|start|run)(?: up)? (?!.*" + _TRONG_APP + r")(?:.+ )?" + _APP + r"(?:" + _CUOI + r"|[,.]? (?:on|in|from|to|for|by|and|then|with|at|using)\b)", False),
    ("OA2", "open_app", r"(?:go to|switch to|visit) (?!.*" + _TRONG_APP + r")(?:.+ )" + _APP + _CUOI, True),
    ("CL1", "click", r"(?:double[- ]?)?(?:click|tap|press|touch|hit)\w{0,2}\b", False),
    ("CL2", "click", r"(?:select|choose|pick|tick|untick|uncheck|toggle|enable|disable|activate|deactivate)\b", False),
    ("CL3", "click", r"(?:turn|switch) (?:on|off)\b|(?:turn|switch) .{1,60}\b(?:on|off)" + _CUOI, False),
    ("IN1", "input_text", r"(?:type|enter|input|write|key in|fill|paste|insert)\b", False),
    ("IN2", "input_text", r"search\b(?! (?:icon|button|bar|box|field|tab)\b)", False),
    ("IN3", "input_text", r"(?:add|put|give|set) (?:the |a |an )?(?:name|title|text|caption|description)\b", True),
    # Lệnh theo mục đích, không nói thẳng thao tác: trên giao diện là một cú chạm vào đối tượng. Luôn gắn cờ mơ hồ.
    ("GM1", "click", r"(?:go|navigate|move|head|proceed|switch) to\b", True),
    ("GM2", "click", r"(?:open|launch|start|run|view|visit|play|pause|resume|stop|close|cancel|dismiss|skip|submit|confirm|"
                     r"apply|accept|agree|allow|deny|continue|save|share|send|delete|remove|add|book|buy|download|upload|"
                     r"install|follow|like|bookmark|check|mark|show|hide|expand|collapse|set|change|increase|decrease|"
                     r"adjust|sort|filter|refresh|sign (?:in|up|out)|log ?(?:in|out)|create|edit|copy|clear|explore)\b", True),
]
QUY_TAC = [(q, m, re.compile(p), h) for q, m, p, h in QUY_TAC]

# Lời dẫn đứng trước mệnh lệnh
_DAN = re.compile(r"^(?:(?:please|kindly|now|then|next|first|firstly|finally|again|after that|and)[, ]+|"
                  r"(?:you|the user|users?) (?:should|can|could|need to|needs to|must|have to|has to|may) |step \d+ ?[:.-] ?|[\"'\-*.:]+ ?)+")
_TRANG_NGU = re.compile(r"^(?:to|at|in|on|from|under|after|if|when|once|before|for|with|using|inside|near)\b")
_DT_RO = (r"(?:long[- ]?press|press and hold|click|tap|press|select|choose|type|enter|input|scroll|swipe|wait|"
          r"search for|go back|return to|open|launch)")
_SAU_TRANG_NGU = re.compile(r"\b(" + _DT_RO + r")\b")
_NHIEU = re.compile(r"(?:, ?(?:and |then |and then )?|; ?|\. ?(?:then,? |and )?| and then | then | and )(?=" + _DT_RO + r"\b)")
_HOAC = re.compile(r" or (?=" + _DT_RO + r"\b)")
_TRICH = re.compile(r'"[^"]*"')

# Chạm nút Back trên giao diện
_BACK_UI = re.compile(r"\bback[- ]?(?:arrow|button|icon|key|option|sign|symbol|navigation)\b"
                      r"|\barrow\b.*\b(?:to go back|go back|top[- ]left|upper[- ]left|left top)\b"
                      r"|\bleft[- ](?:pointing[- ])?arrow\b.*\b(?:top|upper)\b"
                      r"|^\S+ (?:on )?(?:the )?\"?back\"?(?: (?:at|in|on|from|of|to)\b.*)?" + _CUOI)

_CAN_DON = re.compile(r"\bbackspace\b|\bback space\b")


def _mot_menh_lenh(s):
    for q, m, p, h in QUY_TAC:
        if p.match(s):
            return m, q, h
    return UNKNOWN, "UK2", False


def phan_loai(cau):
    s = chuan_hoa(cau)
    if not re.search(r"[a-z0-9]", s):
        return {"ma": UNKNOWN, "quy_tac": "UK0", "co": []}
    s = _DAN.sub("", s)
    co = []
    if _TRANG_NGU.match(s):                      # "At the top right, click on X" · "To view X, tap Y"
        che = _TRICH.sub(lambda m: "_" * len(m.group()), s)
        x = _SAU_TRANG_NGU.search(che)
        if not x:
            return {"ma": UNKNOWN, "quy_tac": "UK1", "co": co}
        s = s[x.start():]
    ma, q, mo_ho = _mot_menh_lenh(s)
    if mo_ho:
        co.append("mo_ho")
    che = _TRICH.sub(lambda m: "_" * len(m.group()), s)
    if ma != UNKNOWN:
        y = _HOAC.search(che)
        if y:
            co.append("multi")
            if _mot_menh_lenh(s[y.end():])[0] != ma:   # hai thao tác thay thế nhau, không biết cái nào được yêu cầu
                return {"ma": UNKNOWN, "quy_tac": "UK3", "co": co}
        elif _NHIEU.search(che):
            co.append("multi")
        if ma == "click" and _BACK_UI.search(che) and not _CAN_DON.search(che):
            co.append("back_ui")
        if ma == "navigate_back" and re.search(r"\b" + _HOME, s) and not re.search(_TRONG_APP, s) and "mo_ho" not in co:
            co.append("mo_ho")                   # "Go back to the home screen": Back hay Home đều đọc được
    return {"ma": ma, "quy_tac": q, "co": co}


# ---------------------------------------------------------------- trạng thái bật/tắt
_BAT = re.compile(r"\b(?:turn|switch|toggle) on\b|\b(?:enable|activate)\b|\b(?:turn|switch|toggle|set) [^,.]{1,60} on" + _CUOI
                  + r"|^(?:click|tap|press|select|choose)(?: on)? (?:the )?on(?: (?:button|option|toggle|switch))?" + _CUOI)
_TAT = re.compile(r"\b(?:turn|switch|toggle) off\b|\b(?:disable|deactivate)\b|\b(?:turn|switch|toggle|set) [^,.]{1,60} off" + _CUOI
                  + r"|^(?:click|tap|press|select|choose)(?: on)? (?:the )?off(?: (?:button|option|toggle|switch))?" + _CUOI)


def trang_thai(cau):
    s = chuan_hoa(cau)
    b, t = bool(_BAT.search(s)), bool(_TAT.search(s))
    return "bat" if b and not t else "tat" if t and not b else None


def trai_trang_thai(a, b):
    x, y = trang_thai(a), trang_thai(b)
    return x is not None and y is not None and x != y


# ---------------------------------------------------------------- selftest
TOI_THIEU = [  # bảng "Selftest tối thiểu" của ACTION
    ("Go back.", "navigate_back", ()), ("Return to the previous screen.", "navigate_back", ()),
    ("Tap the back arrow.", "click", ("back_ui",)), ("Click on Back.", "click", ("back_ui",)),
    ("Tap Background.", "click", ()), ("Tap the pause button.", "click", ()),
    ("Press and hold the playlist.", "long_press", ()), ("Long press the playlist.", "long_press", ()),
    ("Scroll down.", "scroll", ()), ("Type 100 in the field.", "input_text", ()),
    ("Open the Zoom app.", "open_app", ()), ("Tap the Zoom icon.", "click", ()),
    ("Wait for the screen to load.", "wait", ()), ("Go to the home screen.", "navigate_home", ()),
    ("Tap Search, then type Paris.", "click", ("multi",)),
    ("", UNKNOWN, ()), ("   \n", UNKNOWN, ()), ("xyz ???", UNKNOWN, ()),
]
THEM = [  # ví dụ tự dựng
    ("Go Back to the previous page to search for the message.", "navigate_back", ()),
    ("Go back to the home screen of the app.", "navigate_back", ()),
    ("Go back to the home screen.", "navigate_back", ("mo_ho",)),
    ("Get back to the previous page", "navigate_back", ()),
    ("Press the system back button", "navigate_back", ()),
    ("Click on the back button at the top left", "click", ("back_ui",)),
    ("Click on the arrow at the top left corner", "click", ("back_ui",)),
    ("Tap the back icon to go back to the list", "click", ("back_ui",)),
    ("Click on the backspace key", "click", ()),
    ("Click on Back in Black", "click", ("back_ui",)),          # tên bài hát: giới hạn đã biết của cờ, mã vẫn là click
    ("Click on the type filter", "click", ()), ("Click on the Scroll option", "click", ()),
    ("Click on wait list", "click", ()), ("Click on the search bar", "click", ()),
    ("Click on Zoom to open the app", "click", ()),
    ("Click on Save and Continue", "click", ()),
    ("Click on the search bar and type Paris", "click", ("multi",)),
    ("Swipe up and click on the first item", "scroll", ("multi",)),
    ("Scroll down to select the size", "scroll", ()),
    ("Scroll down or click on the arrow", UNKNOWN, ("multi",)),
    ("Swipe left or scroll right", "scroll", ("multi",)),
    ('Type "tap the button, then scroll" in the box', "input_text", ()),
    ("Enter Pete's Kitchen in the search bar.", "input_text", ()),
    ("Search for hotels in Paris.", "input_text", ()),
    ("Please tap on the OK button", "click", ()),
    ("At the top right of the screen, click on Submit.", "click", ()),
    ("to view the cart list click the bucket icon at the bottom", "click", ()),
    ("In the search box, type shoes", "input_text", ()),
    ("On the left side", UNKNOWN, ()),
    ("Open the settings of the app", "click", ("mo_ho",)),
    ("Open Weather&Radar app", "open_app", ()), ("Launch the Calm application on the phone", "open_app", ()),
    ("Open the first email", "click", ("mo_ho",)), ("Go to the Home icon", "click", ("mo_ho",)),
    ("Go to the home screen of the app", "click", ("mo_ho",)),
    ("Turn on Wi-Fi", "click", ()), ("Turn the Wi-Fi off", "click", ()),
    ("Tarmak shoes, and comfortable.", UNKNOWN, ()), ("The page is loading", UNKNOWN, ()),
]
TT = [("Click on Off.", "Click on Off.", False), ("Turn on Wi-Fi.", "Turn off Wi-Fi.", True),
      ("Click on the menu", "Turn off Wi-Fi", False), ("Click on Off", "Click on On", True),
      ("Enable notifications", "Click on disable notifications", True), ("Turn the Wi-Fi on", "Turn on the Wi-Fi", False),
      ("Click on Wi-Fi on the left", "Turn off Wi-Fi", False)]


def selftest():
    dong, sai = [], 0
    for nhom, bo in (("tối thiểu", TOI_THIEU), ("thêm", THEM)):
        for c, m, f in bo:
            k = phan_loai(c)
            dung = k["ma"] == m and set(k["co"]) == set(f)
            sai += not dung
            if not dung or nhom == "tối thiểu":
                dong.append(f"{'PASS' if dung else 'FAIL'} {c!r} -> {k['ma']} {k['quy_tac']} {k['co']}" + ("" if dung else f" (cần {m} {list(f)})"))
    for a, b, w in TT:
        d = trai_trang_thai(a, b)
        sai += d != w
        dong.append(f"{'PASS' if d == w else 'FAIL'} trạng thái {a!r} so {b!r} -> {'xung đột' if d else 'không xung đột'}")
    # Hàm dự đoán chỉ nhận đúng một đối số; đổi tên nhánh, nhãn log, câu chuẩn trong hàng không đổi dự đoán.
    d = list(inspect.signature(phan_loai).parameters) == ["cau"]
    for c, _, _ in TOI_THIEU + THEM:
        kq = {str(phan_loai({"pred": c, "nhanh": n, "action_type": a, "gold": g}["pred"]))
              for n in ("sftcont", "AR+B") for a in MA for g in ("Go back", "Click on OK")}
        d &= len(kq) == 1
    sai += not d
    dong.append(f"{'PASS' if d else 'FAIL'} bất biến theo tên nhánh, nhãn log, câu chuẩn")
    dong.append(f"{VERSION}: {len(TOI_THIEU) + len(THEM) + len(TT) + 1 - sai}/{len(TOI_THIEU) + len(THEM) + len(TT) + 1} phép thử qua"
                f" (tối thiểu {len(TOI_THIEU)}, thêm {len(THEM)}, trạng thái {len(TT)}, bất biến 1)")
    return sai == 0, dong


def ma_bam():
    return hashlib.sha256(open(__file__, "rb").read()).hexdigest()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--selftest", action="store_true"); ap.parse_args()
    ok, L = selftest()
    print("\n".join(L)); print("sha256", ma_bam())
    raise SystemExit(0 if ok else 1)
````

### cham_dev.py

````python
# -*- coding: utf-8 -*-
"""Chấm câu đã sinh trên DEV-v3 theo mục 3.2 của ACTION AR+B 2×2 pha 0. Chỉ CPU, chỉ đọc tệp có sẵn.

Dùng cho ba nhánh cũ:      python -B cham_dev.py --repo REPO
Dùng lại cho nhánh mới:    python -B cham_dev.py --repo REPO --khong-cu \
      --nhanh ab23_matchb_101=DIR/dev_matchb.jsonl --nhanh ab23_arb_101=DIR/dev_arb.jsonl --so ab23_arb_101-ab23_matchb_101
Mỗi --nhanh là tên=tệp dự đoán đủ 2.223 khoá; tệp chấm chạm mặc định là <thư mục>/score/score_<tên tệp>_raw.jsonl.
Không đọc CONFIRM-v3, không đọc tập test. Mọi số ở đây là DEV nội bộ, không trích vào bài.
"""
import argparse, collections, hashlib, json, os, random, re, sys

sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_action_v1 as E

D = "runs/sa_spice_v3"
SHA = {"train": "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
       "dev": "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"}
DEM = {"train": (1000, 1000, 369), "dev": (2223, 600, 275)}
LOG = {"train": dict(click=616, long_press=6, scroll=135, input_text=49, open_app=85, navigate_back=39, wait=70, navigate_home=0),
       "dev": dict(click=1328, long_press=10, scroll=290, input_text=143, open_app=170, navigate_back=109, wait=172, navigate_home=1)}
CU = {"sftcont": ("dev/a/dev_sftcont.jsonl", 62.93, 70.33), "match_ck400": ("dev/match/dev_match_ck400.jsonl", 64.65, 71.90),
      "sa_ck400": ("dev/b/dev_sa_ck400.jsonl", 64.28, 71.52)}
SO_CU = [("match_ck400", "sftcont"), ("sa_ck400", "sftcont"), ("sa_ck400", "match_ck400")]
CHAM = ("click", "long_press")
NAM = ("click", "scroll", "input_text", "open_app", "navigate_back")
BACK = "navigate_back"
SEED, B = 20261223, 10000
NHAN = "[DEV nội bộ, không trích vào bài]"


class BiChan(Exception):
    """Đầu vào thiếu, sai hash, trùng hoặc lệch khoá: phạm vi bị chặn, không lọc bỏ để đủ số."""


def doc(p):
    if not os.path.exists(p):
        raise BiChan(f"thiếu tệp {p}")
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def khoa(r):
    return r["episode_id"], r["step_id"]


def tu_dien(rows, ten):
    n = collections.Counter(map(khoa, rows))
    tr = [k for k, v in n.items() if v > 1]
    if tr:
        raise BiChan(f"{ten}: {len(tr)} khoá trùng, ví dụ {tr[:3]}")
    return {khoa(r): r for r in rows}


def nap_split(repo, ten):
    p = os.path.join(repo, D, "split", f"{ten}_v3.jsonl")
    if not os.path.exists(p):
        raise BiChan(f"thiếu tệp {p}")
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if h != SHA[ten]:
        raise BiChan(f"{ten}_v3 sai SHA-256: {h}")
    rows = doc(p); tu_dien(rows, ten)
    d = (len(rows), len({r["episode_id"] for r in rows}), len({r["package"] for r in rows}))
    c = collections.Counter(r["action"]["action_type"] for r in rows)
    if d != DEM[ten] or {m: c[m] for m in E.MA} != LOG[ten] or sum(c.values()) != len(rows):
        raise BiChan(f"{ten}_v3 lệch số đếm: {d} {dict(c)}")
    return rows, {"tệp": f"{D}/split/{ten}_v3.jsonl", "sha256": h, "bước/episode/package": d, "loại": {m: c[m] for m in E.MA}}


def nap_du_doan(p, S, ten):
    P = tu_dien(doc(p), ten)
    if set(P) != set(S):
        raise BiChan(f"{ten}: thiếu {len(set(S) - set(P))} khoá, thừa {len(set(P) - set(S))} khoá")
    lech = collections.Counter()
    for k, r in P.items():
        s = S[k]
        lech["gold"] += r["gold"] != s["target_instruction"]
        lech["gold (sau strip)"] += r["gold"].strip() != s["target_instruction"].strip()
        lech["action_type"] += r["action_type"] != s["action"]["action_type"]
        lech["package"] += r["package"] != s["package"]
    if lech["gold (sau strip)"] or lech["action_type"] or lech["package"]:
        raise BiChan(f"{ten}: lệch split {dict(lech)}")
    return P, dict(lech)


def nap_cham(p, S, P, ten):
    R = tu_dien(doc(p), f"raw {ten}")
    can = {k for k, s in S.items() if s["action"]["action_type"] in CHAM}
    if set(R) != can:
        raise BiChan(f"raw {ten}: thiếu {len(can - set(R))} khoá chạm, thừa {len(set(R) - can)}")
    lech = sum((r["sent"] or "").strip() != (P[k]["pred"] or "").strip() for k, r in R.items() if "sent" in r)
    if lech:
        raise BiChan(f"raw {ten}: {lech} câu `sent` khác `pred`")
    return R


def nap_hop(repo, S):
    """Hộp pixel, chỉ giữ khoá DEV."""
    can = {k for k, s in S.items() if s["action"]["action_type"] in CHAM}
    H = [r for r in doc(os.path.join(repo, "harness/dg1_cache/train_ac/descriptors.jsonl")) if khoa(r) in can]
    return {k: r.get("box") for k, r in tu_dien(H, "descriptors (khoá DEV)").items()}


# ---------------------------------------------------------------- đếm
def f1(tp, fp, fn):
    return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None


def bang_loai(log, du):
    """Ma trận 8×9 và P/R/F1 từng lớp; FP tính trên mọi bước. Unknown là FN của lớp thật."""
    M = collections.Counter(zip(log, du)); cot = E.MA + (E.UNKNOWN,)
    lop = {}
    for m in E.MA:
        tp = M[m, m]; fp = sum(M[a, m] for a in E.MA) - tp; n = sum(M[m, c] for c in cot)
        lop[m] = dict(n=n, tp=tp, fp=fp, fn=n - tp, p=tp / (tp + fp) if tp + fp else None, r=tp / n if n else None, f1=f1(tp, fp, n - tp))
    tb = lambda ms: sum(lop[m]["f1"] or 0.0 for m in ms) / len(ms)
    return {"ma_tran": {a: [M[a, c] for c in cot] for a in E.MA}, "lop": lop, "macro8": tb(E.MA), "macro5": tb(NAM)}


def bang_back(log, la_back):
    tp = sum(a == BACK and b for a, b in zip(log, la_back)); fp = sum(a != BACK and b for a, b in zip(log, la_back))
    n = sum(a == BACK for a in log); am = len(log) - n
    return dict(tp=tp, fp=fp, fn=n - tp, tn=am - fp, p=tp / (tp + fp) if tp + fp else None, r=tp / n if n else None,
                f1=f1(tp, fp, n - tp), fp_1000=1000 * fp / am if am else None,
                fp_theo_log={m: sum(a == m and b for a, b in zip(log, la_back)) for m in E.MA if m != BACK})


def trong_hop(xy, box):
    return bool(xy) and bool(box) and box[0] <= xy[0] <= box[2] and box[1] <= xy[1] <= box[3]


def cham_nhanh(ten, ks, S, cau, canon, R=None, H=None, cut=None):
    """Chấm một nguồn câu (mô hình, câu chuẩn hay câu đối chứng)."""
    log = [S[k]["action"]["action_type"] for k in ks]
    K = [E.phan_loai(cau[k]) for k in ks]
    du = [x["ma"] for x in K]
    o = bang_loai(log, du)
    o["ten"], o["log"], o["K"], o["cau"] = ten, log, K, [cau[k] for k in ks]
    o["dem"] = dict(unknown=du.count(E.UNKNOWN), multi=sum("multi" in x["co"] for x in K), back_ui=sum("back_ui" in x["co"] for x in K),
                    mo_ho=sum("mo_ho" in x["co"] for x in K), trong=sum(not (cau[k] or "").strip() for k in ks),
                    cut96=sum(cut[k] for k in ks) if cut else None)
    o["back"] = bang_back(log, [d == BACK for d in du])
    o["back_nhay"] = bang_back(log, [d == BACK or "back_ui" in x["co"] for d, x in zip(du, K)])
    o["back_cu"] = bang_back(log, [canon(cau[k], strict_back=True) == BACK for k in ks])
    if R is not None:
        ct = [k for k in ks if k in R]; vt = {k: i for i, k in enumerate(ks)}
        ga = np.array([trong_hop(R[k].get("pred_xy"), H.get(k)) and bool((cau[k] or "").strip()) for k in ct])
        cu = ga & np.array([bool(R[k].get("action_ok")) and bool(R[k].get("toggle_ok")) for k in ct])
        vo = np.array([bool(R[k].get("executable")) for k in ct])
        moi = ga & np.array([du[vt[k]] == log[vt[k]] and not E.trai_trang_thai(cau[k], S[k]["target_instruction"]) for k in ct])
        o["cham"] = dict(ks=ct, ga=ga, box=cu, vor=vo, logv1=moi, thieu_hop=sum(not H.get(k) for k in ct),
                         thieu_diem=sum(not R[k].get("pred_xy") for k in ct), trong=sum(not (cau[k] or "").strip() for k in ct),
                         len_1=int((moi & ~cu).sum()), xuong_0=int((cu & ~moi).sum()))
    return o


# ---------------------------------------------------------------- bootstrap ghép cặp theo package của split
def so_cap(x, y, ks, S, W, cum):
    """Chênh x − y. W: ma trận số lần mỗi package được rút (B × số package), dùng chung cho mọi phép so."""
    ci = {p: i for i, p in enumerate(cum)}
    c_all = np.array([ci[S[k]["package"]] for k in ks])
    gop = lambda v, c: np.bincount(c, weights=np.asarray(v, float), minlength=len(cum))
    def back(o):
        b = np.array([k["ma"] == BACK for k in o["K"]]); a = np.array([l == BACK for l in o["log"]])
        return [gop(v, c_all) for v in (b & a, b & ~a, ~b & a, ~a)]
    def ti(t, m):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(m > 0, 100 * t / np.where(m > 0, m, 1), np.nan)
    def do(o, w):
        tp, fp, fn, am = (w @ v for v in o["_b"])
        r = {"Back P": ti(tp, tp + fp), "Back R": ti(tp, tp + fn), "Back F1": ti(2 * tp, 2 * tp + fp + fn), "Back FP/1.000 bước âm": 10 * ti(fp, am)}
        if "cham" in o:
            for t, m in (("GA", "ga"), ("Exec-Box cũ", "box"), ("Exec-Voronoi cũ", "vor")):
                r[t] = ti(w @ o["_c"][m], w @ o["_c"]["n"])
        return r
    for o in (x, y):
        o["_b"] = back(o)
        if "cham" in o:
            c = np.array([ci[S[k]["package"]] for k in o["cham"]["ks"]])
            o["_c"] = {m: gop(o["cham"][m], c) for m in ("ga", "box", "vor")}; o["_c"]["n"] = gop(np.ones(len(c)), c)
    mot = np.ones((1, len(cum)))
    px, py, bx, by = do(x, mot), do(y, mot), do(x, W), do(y, W)
    kq = {}
    for t in px:
        if t not in py:
            continue
        d = bx[t] - by[t]; ok = d[~np.isnan(d)]
        kq[t] = dict(x=float(px[t][0]), y=float(py[t][0]), chenh=float(px[t][0] - py[t][0]),
                     ktc=[float(v) for v in np.percentile(ok, [2.5, 97.5])] if len(ok) else None, khong_xac_dinh=int(np.isnan(d).sum()))
    return kq


def rut_cum(S, b=B, seed=SEED):
    cum = sorted({s["package"] for s in S.values()})
    rng = np.random.default_rng(seed); n = len(cum)
    return cum, np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(b)]).astype(float)


# ---------------------------------------------------------------- mẫu để phân xử
def che(s):
    s = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[email]", s or "")
    s = re.sub(r"(?:https?://|www\.)\S+", "[url]", s)
    return re.sub(r"\+?\d(?:[ ()-]?\d){6,}", "[số]", s)


def rut_mau(NH, ks, S, moi=5):
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!")
    G = collections.OrderedDict((t, []) for t in ("Back bỏ sót", "Back báo thừa", "back_ui", "Wait lặp lịch sử", "Open App nhầm click",
                                                  "chạm–nhập", "hai cách chấm Box bất đồng", "đồng thuận"))
    for o in NH:
        bx = {}
        if "cham" in o:
            c = o["cham"]; bx = {k: (int(c["box"][i]), int(c["logv1"][i])) for i, k in enumerate(c["ks"])}
        for i, k in enumerate(ks):
            a, x, y = o["log"][i], o["K"][i], o["cau"][i]; m = x["ma"]; ls = S[k].get("history") or []
            it = (o["ten"], k, S[k]["target_instruction"], y, a, m, x["quy_tac"], x["co"], bx.get(k))
            if a == BACK and m != BACK: G["Back bỏ sót"].append(it)
            if a != BACK and m == BACK: G["Back báo thừa"].append(it)
            if "back_ui" in x["co"]: G["back_ui"].append(it)
            if a == "wait" and ls and ch(y) and ch(y) == ch(ls[-1]): G["Wait lặp lịch sử"].append(it)
            if a == "open_app" and m == "click": G["Open App nhầm click"].append(it)
            if (a in CHAM and m == "input_text") or (a == "input_text" and m in CHAM): G["chạm–nhập"].append(it)
            if k in bx and bx[k][0] != bx[k][1]: G["hai cách chấm Box bất đồng"].append(it)
            if a == m and not x["co"] and (k not in bx or bx[k] == (1, 1)): G["đồng thuận"].append(it)
    out = collections.OrderedDict()
    for t, v in G.items():
        v = sorted(v, key=lambda z: (z[1], z[0]))
        out[t] = (len(v), random.Random(f"{SEED}|{t}").sample(v, min(moi, len(v))))
    return out


# ---------------------------------------------------------------- in markdown
pt = lambda x, n=2: "NA" if x is None or x != x else f"{100 * x:.{n}f}".replace(".", ",")
so = lambda x, n=2, dau=False: "NA" if x is None or x != x else (f"{x:+.{n}f}" if dau else f"{x:.{n}f}").replace(".", ",")
def bang(dau, hang):
    e = lambda c: str(c).replace("|", "\\|").replace("\n", " ")
    return ["| " + " | ".join(map(e, dau)) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(map(e, h)) + " |" for h in hang] + [""]


def chay(repo, nhanh, cap):
    """nhanh: {tên: (tệp dự đoán, tệp raw hoặc None, (voronoi, box) lịch sử hoặc None)}. Trả (dòng markdown, kiểm, thông tin)."""
    sys.path.insert(0, os.path.join(repo, "harness"))
    from metric_exec import canon_action
    rows, tt = nap_split(repo, "dev"); S = tu_dien(rows, "dev"); ks = sorted(S)
    L, kiem, chan = [], [], []
    H = nap_hop(repo, S)
    NH, dau_vao = [], []
    vang = {k: S[k]["target_instruction"] for k in ks}
    NH.append(cham_nhanh("câu chuẩn", ks, S, vang, canon_action))
    for t, (p, raw, ls) in nhanh.items():
        try:
            P, lech = nap_du_doan(p, S, t)
            R = nap_cham(raw, S, P, t) if raw else None
        except (BiChan, KeyError) as e:
            chan.append(f"{t}: {e!r}"); continue
        o = cham_nhanh(t, ks, S, {k: P[k]["pred"] for k in ks}, canon_action, R, H, {k: int(P[k].get("cut96") or 0) for k in ks})
        NH.append(o); c = o.get("cham")
        dau_vao.append([t, len(P), sum(k not in (R or {}) for k in ks), lech["gold"], lech["action_type"], lech["package"], o["dem"]["trong"],
                        len(R) if R else "NA", c["trong"] if c else "NA", c["thieu_diem"] if c else "NA", c["thieu_hop"] if c else "NA",
                        hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], hashlib.sha256(open(raw, "rb").read()).hexdigest()[:16] if raw else "NA"])
        if ls:
            v, b = round(100 * float(c["vor"].mean()), 2), round(100 * float(c["box"].mean()), 2)
            kiem.append((f"{t}: Exec-Voronoi / Exec-Box lịch sử", f"{so(ls[0])} / {so(ls[1])}", f"{so(v)} / {so(b)}", (v, b) == ls))
    L += ["#### Tệp dự đoán và tệp chấm chạm", ""]
    L += bang(["nhánh", "số khoá", "bước không chạm", "gold lệch", "loại lệch", "package lệch", "câu trống", "khoá chạm", "chạm: câu trống", "chạm: thiếu điểm",
               "chạm: thiếu hộp", "sha256 dự đoán (16 ký tự)", "sha256 raw (16 ký tự)"], dau_vao)
    for x in chan:
        L += [f"- **BLOCKED** {x}"]
    # 1. phân loại
    L += [f"#### 1. Phân loại thao tác trên 2.223 bước, bộ chấm {E.VERSION} {NHAN}", ""]
    L += bang(["nguồn câu", "Macro-F1 (8 lớp)", "trung bình F1 5 lớp", "unknown", "multi", "back_ui", "mơ hồ", "câu trống", "cut96"],
              [[o["ten"], pt(o["macro8"]), pt(o["macro5"]), *(o["dem"][c] if o["dem"][c] is not None else "NA" for c in ("unknown", "multi", "back_ui", "mo_ho", "trong", "cut96"))] for o in NH])
    L += ["Macro-F1 gồm cả `navigate_home` (1 bước) và `long_press` (10 bước) nên rất dao động; lớp không có dự đoán đúng nào thì F1 = 0.", ""]
    for o in NH:
        L += [f"**{o['ten']}**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)", ""]
        L += bang(["log", *E.MA, "unknown", "n", "FP", "P", "R", "F1"],
                  [[m, *o["ma_tran"][m], o["lop"][m]["n"], o["lop"][m]["fp"], pt(o["lop"][m]["p"]), pt(o["lop"][m]["r"]), pt(o["lop"][m]["f1"])] for m in E.MA])
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!")
    wt = [k for k in ks if S[k]["action"]["action_type"] == "wait"]
    tt["wait"] = dict(n=len(wt), nhan_ra=NH[0]["lop"]["wait"]["tp"], lap=sum(bool(S[k].get("history")) and ch(vang[k]) == ch(S[k]["history"][-1]) for k in wt))
    # 2. Back
    L += [f"#### 2. Bảng Back, mẫu số 109 bước Back và 2.114 bước khác {NHAN}", ""]
    hb = lambda o, t, b: [o["ten"], t, b["tp"], b["fp"], b["fn"], b["tn"], pt(b["p"]), pt(b["r"]), pt(b["f1"]), so(b["fp_1000"])]
    L += bang(["nguồn câu", "cách chấm", "TP", "FP", "FN", "TN", "P", "R", "F1", "FP/1.000 bước âm"],
              [h for o in NH for h in (hb(o, "eval-action-v1 (chính)", o["back"]), hb(o, "độ nhạy: back_ui tính là Back", o["back_nhay"]),
                                       hb(o, "bộ cũ canon_action, strict_back=True", o["back_cu"]))])
    L += ["FP của Back tách theo mã log (bộ chấm chính):", ""]
    kb = [m for m in E.MA if m != BACK]
    L += bang(["nguồn câu", *kb], [[o["ten"], *(o["back"]["fp_theo_log"][m] for m in kb)] for o in NH])
    d = all(b["tp"] + b["fn"] == 109 and b["tn"] + b["fp"] == 2114 for o in NH for b in (o["back"], o["back_nhay"], o["back_cu"]))
    kiem.append(("Back: TP+FN / TN+FP mọi hàng", "109 / 2.114", "đúng mọi hàng" if d else "lệch", d))
    # 3. đối chứng
    DC = [cham_nhanh(t, ks, S, c, canon_action) for t, c in (
        ("luôn `Tap Cancel.`", {k: "Tap Cancel." for k in ks}), ("luôn `Go back.`", {k: "Go back." for k in ks}),
        ("lặp câu cuối history", {k: (S[k].get("history") or [""])[-1] for k in ks}), ("luôn `xyz ???`", {k: "xyz ???" for k in ks}))]
    L += [f"#### 3. Câu đối chứng trên cùng DEV {NHAN}", ""]
    L += bang(["câu", "Back TP", "Back FP", "Back FN", "Back F1", "recall Wait", "recall Open App", "tỷ lệ unknown", "câu trống"],
              [[o["ten"], o["back"]["tp"], o["back"]["fp"], o["back"]["fn"], pt(o["back"]["f1"]), pt(o["lop"]["wait"]["r"]), pt(o["lop"]["open_app"]["r"]),
                pt(o["dem"]["unknown"] / len(ks)), o["dem"]["trong"]] for o in DC + NH])
    g, t = DC[1]["back"], DC[0]["back"]
    kiem.append(("luôn Go back: TP / FP / FN", "109 / 2.114 / 0", f"{g['tp']} / {g['fp']} / {g['fn']}", (g["tp"], g["fp"], g["fn"]) == (109, 2114, 0)))
    kiem.append(("luôn Tap Cancel: Back TP / FP", "0 / 0", f"{t['tp']} / {t['fp']}", t["tp"] == t["fp"] == 0))
    # 4–5. bước chạm
    NC = [o for o in NH if "cham" in o]
    L += [f"#### 4–5. Bước chạm, mẫu số 1.338 {NHAN}", ""]
    tb = lambda v: so(100 * float(v.mean()))
    L += bang(["nhánh", "GA", "Exec-Box cũ", "Exec-Voronoi cũ", "Box-log-v1 (chẩn đoán)", "Box cũ 0 thành 1", "Box cũ 1 thành 0"],
              [[o["ten"], *(tb(o["cham"][m]) for m in ("ga", "box", "vor", "logv1")), o["cham"]["len_1"], o["cham"]["xuong_0"]] for o in NC])
    L += ["Box-log-v1 = điểm trong hộp, loại thao tác theo bộ chấm mới khớp mã log, không phát hiện bật/tắt trái với câu chuẩn. Chỉ để chẩn đoán, không dùng để chọn thước.", ""]
    # 6. so cặp
    cum, W = rut_cum(S); T = {o["ten"]: o for o in NH}
    L += [f"#### 6. So cặp, KTC 95% bootstrap ghép cặp theo {len(cum)} package của split, {B:,} lần, seed {SEED} {NHAN}".replace(",000 lần", ".000 lần"), ""]
    h = []
    for x, y in cap:
        if x in T and y in T:
            for m, v in so_cap(T[x], T[y], ks, S, W, cum).items():
                h.append([f"{x} − {y}", m, so(v["x"]), so(v["y"]), so(v["chenh"], dau=True),
                          f"[{so(v['ktc'][0], dau=True)}; {so(v['ktc'][1], dau=True)}]" if v["ktc"] else "NA", v["khong_xac_dinh"]])
        else:
            chan.append(f"phép so {x} − {y}: thiếu nhánh")
    L += bang(["phép so", "số đo (%, riêng FP là số bước)", "nhánh đầu", "nhánh sau", "chênh", "KTC 95%", "lượt không xác định"], h)
    L += ["Mỗi lượt rút lại đủ các hàng của từng package rồi tính lại từ tổng TP/FP/FN. Lượt không xác định: mẫu số bằng 0 ở một trong hai nhánh.", ""]
    # 7. mẫu
    L += [f"#### 7. Ca để phân xử, tối đa 5 ca mỗi nhóm, seed {SEED} {NHAN}", "",
          "Gộp ca của mọi nhánh mô hình rồi mới rút. Email, đường dẫn và dãy từ 7 chữ số đã che. Cột Box ghi Exec-Box cũ / Box-log-v1.", ""]
    for t, (n, v) in rut_mau([o for o in NH if o["ten"] != "câu chuẩn"], ks, S).items():
        L += [f"**{t}** (tổng {n} ca)", ""]
        L += bang(["nhánh", "ID", "câu chuẩn", "câu sinh", "log", "dự đoán", "quy tắc", "cờ", "Box"],
                  [[a, f"{k[0]}_{k[1]}", che(g_), che(y_), l_, m_, q_, ", ".join(c_) or "-", f"{b_[0]} / {b_[1]}" if b_ else "-"] for a, k, g_, y_, l_, m_, q_, c_, b_ in v]) if v else ["Không có ca nào.", ""]
    return L, kiem, chan, tt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--nhanh", action="append", default=[]); ap.add_argument("--so", action="append", default=[])
    ap.add_argument("--khong-cu", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args()
    raw = lambda p: os.path.join(os.path.dirname(p), "score", "score_" + os.path.basename(p)[:-6] + "_raw.jsonl")
    N = {} if a.khong_cu else {t: (os.path.join(a.repo, D, p), raw(os.path.join(a.repo, D, p)), (v, b)) for t, (p, v, b) in CU.items()}
    for x in a.nhanh:
        t, p = x.split("=", 1); N[t] = (p, raw(p) if os.path.exists(raw(p)) else None, None)
    ok, _ = E.selftest(); assert ok, "bộ chấm không qua selftest"
    L, kiem, chan, _ = chay(a.repo, N, ([] if a.khong_cu else SO_CU) + [tuple(s.split("-", 1)) for s in a.so])
    s = "\n".join(L + [f"- {'PASS' if d else 'FAIL'} {t}: đích {x}, thực tế {y}" for t, x, y, d in kiem] + [f"- BLOCKED {c}" for c in chan])
    open(a.out, "w", encoding="utf-8").write(s + "\n") if a.out else print(s)
    return 0 if all(k[3] for k in kiem) and not chan else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### ar_b_grpo.py

````python
# -*- coding: utf-8 -*-
"""AR+B 2×2 (ACTION 23/12/2026, mục 4): hai thay đổi tách riêng trên GRPO từ sft_cont_merged.

  AR: ở bước back/scroll/type/open_app có câu chuẩn đáng tin, thưởng nhận loại thao tác (công thức ar-spice-1); còn lại đúng SPICE-MATCH.
  B : nhân trọng số lớp vào advantage MỘT lần, sau khi TRL đã chuẩn hoá trong nhóm; không đụng reward và KL.

  python -B ar_b_grpo.py --selftest --repo REPO        # CPU, SPICE giả, trainer giả
  python -B ar_b_grpo.py --replay   --repo REPO        # CPU, dựng lại từ mẫu đã lưu trên TRAIN-v3
  python -B ar_b_grpo.py --train --arm AR+B --data D --merged W/sft_cont_merged --out W/ab23_arb_101 --resume auto   # GPU, CHƯA CHẠY
Hàm thưởng (`thuong_mot`, `lam_thuong`) và hàm nhân B (`nhan_b`) dùng chung cho cả ba đường.
"""
import argparse, collections, glob, hashlib, json, math, os, sys, time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def _tim_harness():
    r = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv[:-1] else os.environ.get("AR_B_REPO", "")
    for p in (os.path.join(r, "harness") if r else "", HERE):       # lúc train, mọi tệp nằm phẳng cùng thư mục
        if p and os.path.exists(os.path.join(p, "sa3_action_verify.py")):
            return os.path.abspath(p)
    raise SystemExit("DỪNG: không thấy sa3_action_verify.py, cần --repo")


HARNESS = _tim_harness()
sys.path.insert(0, HARNESS)
import sa3_action_verify as V                          # noqa: E402  (chỉ dùng cho thưởng)
from sa3_reward_screen import clip, penalty            # noqa: E402

VERSION = "ar-b-2x2-1"
# arm: (AR, B, thư mục dự kiến)
ARM = {"MATCH": (False, False, "ab23_match_101"), "MATCH+B": (False, True, "ab23_matchb_101"),
       "AR": (True, False, "ab23_ar_101"), "AR+B": (True, True, "ab23_arb_101")}
CO_AR = {"back", "scroll", "type", "open_app"}
CHAM = ("click", "long_press")
LOP = ("tap", "scroll", "open_app", "wait", "input_text", "navigate_back")
W_DICH = {"tap": 1.0, "wait": 1.0, "scroll": 2.1465, "open_app": 2.7051, "input_text": 3.0, "navigate_back": 3.0}
N_LORA = 14_966_784
CAU_HINH = dict(seed=101, G=8, bs=4, accum=4, max_steps=500, lr=1e-5, beta=0.04, gen_chunk=8, q4=False, loss_type="dapo", scale_rewards="group",
                num_iterations=1, max_completion_length=96, temperature=1.0, save_steps=25, remove_invalid_values=True, xuat_phat="sft_cont_merged")
EPS0 = 1e-9
STAT = {"n": 0, "t": 0.0}


def dung(msg):
    raise SystemExit("DỪNG: " + msg)


def huu_han(x, ten, y):
    if x is None or isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        dung(f"{ten} không hữu hạn ({x!r}) ở câu {y!r}")
    return float(x)


# ================================================================ thưởng
def loai(at):
    return "tap" if at in CHAM else at


def dinh_tuyen(g, at):
    """Bước này có đổi sang thưởng AR hay không."""
    return V.CANON[at] in CO_AR and V.trusted(g, at)


def do_t(y, canon):
    """1 đúng loại · 0,5 không phân loại được · 0 khác loại."""
    c = V.classify(y)
    if c == canon or (canon == "back" and V.BACK_TGT.search(V.toks(y))):
        return 1.0
    return 0.5 if c is None else 0.0


def thuong_mot(ar, y, g, at, s, c):
    """Thưởng một câu. s = SPICE F1; c = chrF/100, chỉ cần ở ba loại scroll/type/open_app được định tuyến."""
    if at not in V.CANON:
        dung(f"nhãn thao tác lạ {at!r}")
    if not (y or "").strip():
        return 0.0
    d = penalty(y, g)
    if not (ar and dinh_tuyen(g, at)):
        return clip(0.8 * huu_han(s, "SPICE", y) + 0.1 - d)
    canon = V.CANON[at]
    t = do_t(y, canon)
    if canon == "back":
        return clip(t - d)
    return clip(t * (0.5 + 0.5 * huu_han(c, "chrF", y)) - d)


def _chrf(y, g):
    import sacrebleu
    return sacrebleu.sentence_chrf(y, [g]).score / 100


def lam_thuong(arm, spice_fn=None, chrf_fn=_chrf):
    """Hàm thưởng cho GRPOTrainer: nhận completions, gold, action_type, **kw."""
    if arm not in ARM:
        dung(f"nhánh lạ {arm!r}")
    import grpo_spice as GS
    import grpo_luoi as GL
    ar = ARM[arm][0]
    if spice_fn is None:
        from h4_spice_tuple_7_11 import spice_chi_tiet as spice_fn

    def thuong(completions, gold=None, action_type=None, **kw):
        t0 = time.time()
        if gold is None or action_type is None:
            dung("hàm thưởng thiếu gold hoặc action_type")
        if not len(completions) == len(gold) == len(action_type):
            dung(f"lệch số hàng: {len(completions)} câu, {len(gold)} gold, {len(action_type)} nhãn")
        for g, at in zip(gold, action_type):
            if at not in V.CANON:
                dung(f"nhãn thao tác thiếu hoặc lạ {at!r}")
            if not (g or "").strip():
                dung("câu chuẩn trống")
        ys = [(GS._text(c) or "").strip() for c in completions]
        ix = [i for i, y in enumerate(ys) if y]
        res = spice_fn([ys[i] for i in ix], [gold[i] for i in ix], nhan=f"spice {STAT['n'] + 1}") if ix else []
        if len(res) != len(ix):
            dung(f"SPICE trả {len(res)} kết quả cho {len(ix)} câu")
        S = {i: huu_han(o["scores"]["All"]["f"], "SPICE", ys[i]) for i, o in zip(ix, res)}
        out, nd = [], 0
        for i, (y, g, at) in enumerate(zip(ys, gold, action_type)):
            dt = bool(y) and ar and dinh_tuyen(g, at)
            nd += dt
            out.append(thuong_mot(ar, y, g, at, S.get(i), chrf_fn(y, g) if dt and at != "navigate_back" else None))
        GL.LAST["r"] = list(out)
        STAT["n"] += 1; STAT["t"] += time.time() - t0
        STAT["dinh_tuyen"] = STAT.get("dinh_tuyen", 0) + nd
        print(f"[{arm}] lần {STAT['n']} · {len(ys)} câu · {time.time() - t0:.1f}s · thưởng TB {sum(out) / max(len(out), 1):.3f}"
              f" · định tuyến {nd} (cộng dồn {STAT['dinh_tuyen']}) · rỗng {len(ys) - len(ix)}", flush=True)
        return out
    thuong.__name__ = "r_" + ARM[arm][2]
    return thuong


# ================================================================ B
def tinh_w(action_types):
    """Trọng số từ tần suất CÂU NHẮC TRAIN (không phải số câu sinh)."""
    n = collections.Counter(map(loai, action_types))
    if set(n) != set(LOP) or n["tap"] != 622 or sum(n.values()) != 1000:
        dung(f"tần suất câu nhắc lệch TRAIN-v3: {dict(n)}")
    w = {k: 1.0 if k in ("tap", "wait") else min(3.0, math.sqrt(n["tap"] / n[k])) for k in LOP}
    for k, v in W_DICH.items():
        if abs(w[k] - v) > 5e-5:
            dung(f"trọng số {k} = {w[k]:.4f}, cần {v}")
    return w


def nhan_b(A, action_types, w):
    """Nhân trọng số lớp vào advantage đã chuẩn hoá. A là list số hoặc tensor 1 chiều; giữ shape, device, dtype."""
    m = [w[loai(a)] for a in action_types]
    if isinstance(A, list):
        if len(A) != len(m):
            dung(f"advantage {len(A)} phần tử, có {len(m)} hàng")
        return [a * x for a, x in zip(A, m)]
    if A.dim() != 1 or A.shape[0] != len(m):
        dung(f"advantage shape {tuple(A.shape)}, có {len(m)} hàng")
    if getattr(A, "_ab_da_nhan", False):
        dung("advantage đã nhân B một lần")
    R = A * A.new_tensor(m)
    assert R.shape == A.shape and R.dtype == A.dtype and R.device == A.device
    R._ab_da_nhan = True
    return R


def ty_phan(T):
    """Tỷ phần từng lớp từ tổng |A| tích luỹ; tổng bằng 0 thì trả None, không chia."""
    s = sum(T.values())
    return {k: T.get(k, 0.0) / s for k in LOP} if s > 0 else None


class SoCai:
    """Cộng dồn tổng |A| theo lớp trước và sau B, ghi từng lần gọi ra tệp để chạy nối tiếp không mất."""

    def __init__(self, tep=None, tu_buoc=0):
        self.tep, self.n, self.truoc, self.sau = tep, 0, collections.Counter(), collections.Counter()
        if tep and os.path.exists(tep):
            giu = [r for r in map(json.loads, open(tep, encoding="utf-8")) if r["buoc"] < tu_buoc]   # bỏ phần sau điểm lưu, sẽ sinh lại
            with open(tep, "w", encoding="utf-8") as f:
                for r in giu:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n"); self._cong(r)

    def _cong(self, r):
        self.n += 1; self.truoc.update(r["truoc"]); self.sau.update(r["sau"])

    def ghi(self, buoc, ats, truoc, sau):
        r = {"buoc": buoc, "truoc": {}, "sau": {}}
        for a, x, y in zip(ats, truoc, sau):
            k = loai(a)
            r["truoc"][k] = r["truoc"].get(k, 0.0) + abs(x); r["sau"][k] = r["sau"].get(k, 0.0) + abs(y)
        self._cong(r)
        if self.tep:
            with open(self.tep, "a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


def lop_ab(goc, co_b, w, key_loai, so_cai):
    """Bọc lớp trainer do `goc()` trả về. key_loai: key câu nhắc TRAIN thành action_type."""
    def lop_trainer():
        Cha = goc()
        if getattr(Cha, "_ab", False):
            dung("trainer đã bọc AR+B một lần")

        class ABTrainer(Cha):
            _ab = True

            def _generate_and_score_completions(self, inputs):
                out = super()._generate_and_score_completions(inputs)
                if not self.model.training:
                    return out
                A, G = out["advantages"], self.num_generations
                if A.dim() != 1 or A.shape[0] != len(inputs) or len(inputs) % G:
                    dung(f"advantage shape {tuple(A.shape)}, {len(inputs)} hàng, G={G}")
                for i in range(0, len(inputs), G):
                    ks = {x.get("key") for x in inputs[i:i + G]}
                    if len(ks) != 1 or next(iter(ks)) not in key_loai:
                        dung(f"nhóm {i // G}: key sai hoặc không cùng câu nhắc {sorted(map(str, ks))}")
                    if {x.get("action_type") for x in inputs[i:i + G]} != {key_loai[next(iter(ks))]}:
                        dung(f"nhóm {i // G}: action_type lệch với TRAIN")
                ats = [x["action_type"] for x in inputs]
                if co_b:
                    out["advantages"] = nhan_b(A, ats, w)
                so_cai.ghi(int(getattr(self.state, "global_step", 0)), ats, A.detach().float().tolist(), out["advantages"].detach().float().tolist())
                if so_cai.n % 10 == 1:
                    in_ = lambda T: " ".join(f"{k} {100 * v:.1f}%" for k, v in (ty_phan(T) or {}).items()) or "tổng |A| = 0"
                    print(f"[tỷ phần |A| tích luỹ] {so_cai.n} lần · tổng {sum(so_cai.truoc.values()):.1f} thành {sum(so_cai.sau.values()):.1f}"
                          f" · trước: {in_(so_cai.truoc)} · sau: {in_(so_cai.sau)}", flush=True)
                return out
        return ABTrainer
    return lop_trainer


# ================================================================ train (KHÔNG gọi trong pha 0)
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def kiem_manifest(out, moi):
    """Có điểm lưu thì manifest cũ phải tồn tại và trùng cấu hình; trả bước của điểm lưu đủ tệp mới nhất (điểm mà GL.train sẽ nối tiếp)."""
    p = os.path.join(out, "ab_manifest.json")
    ck = glob.glob(os.path.join(out, "checkpoint-*"))
    du = [int(c.rsplit("-", 1)[1]) for c in ck if all(os.path.exists(os.path.join(c, f)) for f in ("trainer_state.json", "optimizer.pt", "adapter_model.safetensors"))]
    if os.path.exists(p):
        cu = json.load(open(p, encoding="utf-8"))
        lech = sorted(k for k in set(cu) | set(moi) if cu.get(k) != moi.get(k))
        if lech:
            dung(f"{out} thuộc lượt khác, lệch {lech}: cũ {[cu.get(k) for k in lech]}, mới {[moi.get(k) for k in lech]}")
    elif ck:
        dung(f"{out} có điểm lưu nhưng không có ab_manifest.json")
    os.makedirs(out, exist_ok=True)
    json.dump(moi, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return max(du, default=0)


def train(a):
    if a.arm not in ARM:
        dung(f"nhánh lạ {a.arm!r}")
    ar, co_b, thu_muc = ARM[a.arm]
    if os.path.basename(os.path.normpath(a.out)) != thu_muc:
        dung(f"--out phải kết thúc bằng {thu_muc}")
    if os.path.basename(os.path.normpath(a.merged)) != CAU_HINH["xuat_phat"] or not os.path.exists(os.path.join(a.merged, "config.json")):
        dung("--merged phải là sft_cont_merged đã hoà (sa3_grpo.py --hoa rồi --kiem-hoa)")
    import importlib.metadata as im
    import grpo_spice as GS
    import grpo_luoi as GL
    import sa3_grpo as S3
    rows = S3.dung_hang_v3(a.data)
    w = tinh_w([r["action_type"] for r in rows])
    key_loai = {r["key"]: r["action_type"] for r in rows}
    assert len(key_loai) == 1000
    a.adapter = os.path.join(a.data, "adapter_s1_seed101")          # chỉ lấy cấu hình LoRA; trọng số LoRA khởi tạo mới
    if GS._n_s1(a.adapter) != N_LORA:
        dung("adapter mẫu không đúng 14.966.784 tham số")            # GL.train kiểm tiếp LoRA mới cùng cỡ
    man = {"version": VERSION, "arm": a.arm, "AR": ar, "B": co_b, "w": w, "cau_hinh": CAU_HINH,
           "phien_ban": {p: im.version(p) for p in ("trl", "transformers", "peft", "torch", "sacrebleu")},
           "sha256": {f: sha(os.path.join(HARNESS, f)) for f in ("grpo_spice.py", "grpo_luoi.py", "sa3_grpo.py", "sa3_action_verify.py",
                                                                  "sa3_reward_screen.py", "h4_spice_tuple_7_11.py")}
           | {"ar_b_grpo.py": sha(os.path.abspath(__file__)), "train_v3.jsonl": sha(os.path.join(a.data, "train_v3.jsonl"))}}
    buoc = kiem_manifest(a.out, man)
    if buoc and a.resume != "auto":
        dung("thư mục có điểm lưu, cần --resume auto")
    print(f"[AR+B] {json.dumps(man, ensure_ascii=False)}", flush=True)
    print(f"[trọng số B] {'BẬT' if co_b else 'tắt'} · " + " · ".join(f"{k} {w[k]:.4f}" for k in LOP), flush=True)
    th = lam_thuong(a.arm)
    GS.dung_hang = lambda *x, **k: (rows, {"nguon": "train_v3.jsonl"})
    GL.dung_bo_cham = lambda *x, **k: None
    GL.lam_thuong = lambda ten: th
    GL.STAT = STAT
    GL.lop_trainer = lop_ab(GL.lop_trainer, co_b, w, key_loai, SoCai(os.path.join(a.out, "ab_so_cai.jsonl"), buoc))
    for k in ("seed", "G", "bs", "accum", "max_steps", "lr", "beta", "gen_chunk", "q4"):
        setattr(a, k, CAU_HINH[k])
    a.bundle, a.algo, a.reward, a.probe, a.keys_ck500, a.n_prompt = a.data, "grpo", "spice", False, "", 1000
    GS.MODE.update(reward="spice", G=a.G, seed=a.seed)
    goc = GS.sinh_theo_khuc

    def sinh_chan_nan(model, k, pad_id):                              # như sa3_grpo.train: bọc ngoài bản sinh theo khúc
        goc(model, k, pad_id)
        g0 = model.generate
        model.generate = lambda *x, **kw: g0(*x, **{"remove_invalid_values": True, **kw})
        print("[chặn NaN] remove_invalid_values=True khi sinh", flush=True)
    GS.sinh_theo_khuc = sinh_chan_nan
    GL.train(a)       # phần còn lại (GRPOConfig, LoRA mới, nạp adapter default khi nối tiếp, lưu mỗi 25 bước) dùng nguyên bản


# ================================================================ selftest
def selftest():
    import tempfile
    import torch
    import grpo_luoi as GL
    ok = []
    qua = lambda t: ok.append(t)

    def phai_dung(f, chua=""):
        try:
            f()
        except SystemExit as e:
            assert str(e).startswith("DỪNG") and chua in str(e), e
            return
        raise AssertionError(f"phải DỪNG ({chua})")
    spice = lambda gia: (lambda hyp, ref, nhan="": [{"scores": {"All": {"f": gia}}, "ref": []} for _ in hyp])
    gb, gs, gt = "Go back to the previous page", "Scroll down to view more", "Click on the Settings icon"
    R1 = lambda ar, y, g, at, s=0.5, c=0.3: thuong_mot(ar, y, g, at, s, c)

    assert all(R1(ar, y, g, at) == 0.0 for ar in (0, 1) for y in ("", "  \n") for g, at in ((gb, "navigate_back"), (gt, "click"), (gs, "scroll")))
    qua("câu trống nhận 0 ở mọi nhánh")
    for g, at in ((gt, "click"), ("Long press on the mail", "long_press"), ("Wait for the page to load", "wait"), (gt, "navigate_back"), ("Open Gmail", "open_app")):
        for y in (gt, "Swipe up", "Go back", "Hmm"):
            for s in (0.0, 0.37, 1.0):
                assert R1(1, y, g, at, s) == R1(0, y, g, at, s) == clip(0.8 * s + 0.1 - penalty(y, g))
    qua("AR = MATCH ở chạm, nhấn giữ, wait và khi câu chuẩn không đáng tin")
    assert R1(1, "Go back to the previous screen", gb, "navigate_back") == 1.0 and R1(1, "Click on the close icon", gb, "navigate_back", 1.0) == 0.0
    assert R1(1, "Navigate back", gb, "navigate_back") == 1.0
    qua("Back đồng nghĩa nhận 1, Click on the close icon nhận 0")
    assert R1(1, "Click on the back arrow", gb, "navigate_back") == 1.0
    qua("nút Back nhận t = 1")
    assert R1(1, "Hmm", gb, "navigate_back") == 0.5 and abs(R1(1, "Hmm", gs, "scroll") - 0.5 * 0.65) < 1e-12
    qua("không phân loại được nhận t = 0,5")
    assert R1(1, "Click on the menu", gs, "scroll", 1.0, 1.0) == 0.0 and abs(R1(1, "Scroll up", gs, "scroll") - 0.65) < 1e-12
    qua("sai loại nhận 0; Scroll up và Scroll down cùng loại")
    dai = "Go back to the previous page now and then stay there for a while please"
    assert penalty(dai, gb) == 0.05 and abs(R1(1, dai, gb, "navigate_back") - 0.95) < 1e-12
    assert abs(R1(0, gt + " at the top right corner", gt, "click") - (0.5 - penalty(gt + " at the top right corner", gt))) < 1e-12
    qua("phạt dài")
    for x in (None, float("nan"), float("inf")):
        phai_dung(lambda: lam_thuong("MATCH", spice(x))([gt], [gt], ["click"]), "SPICE")
        phai_dung(lambda: lam_thuong("AR", spice(0.5), lambda y, g: x)([gs], [gs], ["scroll"]), "chrF")
    phai_dung(lambda: lam_thuong("AR", lambda h, r, nhan="": [])([gt], [gt], ["click"]), "kết quả")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt, gt], [gt], ["click"]), "số hàng")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt], [gt], [None]), "nhãn")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt], [gt]), "thiếu")
    phai_dung(lambda: lam_thuong("ABC"), "nhánh lạ")
    qua("dừng khi None/NaN/Inf, thiếu kết quả, lệch số hàng, thiếu nhãn, nhánh lạ")

    # Hai nhóm 8 mẫu khác loại qua trainer giả
    yt = [gt, "Tap the settings icon", "", "Swipe up", "Click on the search bar", "Go back", "Select Settings", "Click on Wi-Fi"]
    yb = ["Go back to the previous screen", "Click on the close icon", "", "Navigate back", "Swipe up", "Hmm", "Tap the back arrow", "Go back"]
    Y, GO, AT, KE = yt + yb, [gt] * 8 + [gb] * 8, ["click"] * 8 + ["navigate_back"] * 8, ["1_1"] * 8 + ["2_2"] * 8
    diem = {y: 0.1 + 0.05 * i for i, y in enumerate(Y) if y}
    fk = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": diem[h]}}, "ref": []} for h in hyp]
    R = {}
    for arm in ARM:
        R[arm] = lam_thuong(arm, fk)([[{"role": "assistant", "content": y}] for y in Y], GO, AT, key=KE)
        assert GL.LAST["r"] == R[arm]
        assert R[arm] == [thuong_mot(ARM[arm][0], y, g, at, diem.get(y), None) for y, g, at in zip(Y, GO, AT)]
    assert R["MATCH"] == R["MATCH+B"] and R["AR"] == R["AR+B"] and R["AR"][:8] == R["MATCH"][:8] and R["AR"][8:] != R["MATCH"][8:]
    qua("bốn nhánh: LAST khớp danh sách trả ra; cặp có B và không B cùng vector thưởng")
    w = tinh_w(["click"] * 616 + ["long_press"] * 6 + ["scroll"] * 135 + ["open_app"] * 85 + ["wait"] * 70 + ["input_text"] * 49 + ["navigate_back"] * 39)
    qua("trọng số B khớp 2,1465 · 2,7051 · 3 · 3")

    class St:
        global_step = 0

    def goc(kieu):
        class Goc:
            num_generations = 8

            def __init__(self, th, training=True):
                self.th, self.state = th, St()
                self.model = type("M", (), {"training": training})()

            def _generate_and_score_completions(self, inputs):
                r = torch.tensor(self.th(Y[:len(inputs)], [x["gold"] for x in inputs], [x["action_type"] for x in inputs]), dtype=torch.float64).view(-1, 8)
                A = ((r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + 1e-4)).flatten().to(kieu)
                self.A0, self.kl0 = A.clone(), torch.arange(len(inputs), dtype=torch.float32)
                return {"advantages": A, "ref_per_token_logps": self.kl0.clone()}
        return Goc
    vao = [dict(gold=g, action_type=a, key=k) for g, a, k in zip(GO, AT, KE)]
    kl = {"1_1": "click", "2_2": "navigate_back"}
    for arm, (_, co_b, _) in ARM.items():
        for kieu in (torch.float32, torch.float16):
            sc = SoCai(); T = lop_ab(lambda: goc(kieu), co_b, w, kl, sc)()
            t = T(lam_thuong(arm, fk)); o = t._generate_and_score_completions(vao); A = o["advantages"]
            he = torch.tensor([1.0] * 8 + [3.0 if co_b else 1.0] * 8, dtype=kieu)
            assert A.dtype == kieu and torch.equal(A, t.A0 * he) and torch.equal(o["ref_per_token_logps"], t.kl0) and GL.LAST["r"] == R[arm]
            b0, b1 = sc.truoc["navigate_back"], sc.sau["navigate_back"]
            assert abs(b1 - (3 if co_b else 1) * b0) < 1e-2 and sc.sau["tap"] == sc.truoc["tap"]
            t = T(lam_thuong(arm, fk), training=False)
            assert torch.equal(t._generate_and_score_completions(vao)["advantages"], t.A0) and sc.n == 1
    qua("trainer giả: B nhân đúng một lần sau chuẩn hoá, tắt khi eval, reward và phần KL không đổi, giữ dtype")
    T = lop_ab(lambda: goc(torch.float32), True, w, kl, SoCai())()
    tr = lambda: T(lam_thuong("AR+B", fk))
    phai_dung(lambda: nhan_b(torch.zeros(15), AT, w), "15")
    phai_dung(lambda: nhan_b(torch.zeros(16, 1), AT, w), "shape")
    phai_dung(lambda: nhan_b([0.0] * 15, AT, w), "15")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "key": "9_9"} for x in vao]), "key")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "key": KE[(i + 1) % 16]} for i, x in enumerate(vao)]), "key")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "action_type": "scroll"} if i < 8 else x for i, x in enumerate(vao)]), "action_type")
    phai_dung(lambda: nhan_b(nhan_b(torch.ones(16), AT, w), AT, w), "một lần")
    phai_dung(lambda: lop_ab(lambda: T, True, w, kl, SoCai())(), "đã bọc")

    class Thieu(goc(torch.float32)):
        def _generate_and_score_completions(self, inputs):
            o = super()._generate_and_score_completions(inputs); o["advantages"] = o["advantages"][:-1]; return o
    phai_dung(lambda: lop_ab(lambda: Thieu, True, w, kl, SoCai())()(lam_thuong("AR+B", fk))._generate_and_score_completions(vao), "15")
    qua("dừng khi thiếu hàng, sai shape, sai key, trộn nhóm, sai nhãn, nhân hoặc bọc lần hai")
    sc = SoCai(); sc.ghi(0, AT, [0.0] * 16, [0.0] * 16)
    assert ty_phan(sc.sau) is None
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "so.jsonl"); s1 = SoCai(p)
        for b, x in ((0, 1.0), (1, 2.0), (2, 5.0)):
            s1.ghi(b, ["click", "navigate_back"], [x, x], [x, 3 * x])
        s2 = SoCai(p, tu_buoc=2)
        assert s2.n == 2 and s2.sau == {"tap": 3.0, "navigate_back": 9.0} and abs(ty_phan(s2.sau)["navigate_back"] - 0.75) < 1e-12
        qua("tỷ phần tính từ tổng tích luỹ, lô toàn 0 không chia, nối tiếp không đếm trùng")
        o = os.path.join(td, "ab"); m = {"arm": "AR+B", "w": w}
        assert kiem_manifest(o, m) == 0 and kiem_manifest(o, m) == 0
        for b in (25, 50):                                             # checkpoint-50 thiếu tệp nên không được tính
            os.makedirs(os.path.join(o, f"checkpoint-{b}"))
            for f in ("trainer_state.json", "optimizer.pt", "adapter_model.safetensors")[:3 if b == 25 else 1]:
                open(os.path.join(o, f"checkpoint-{b}", f), "w").close()
        assert kiem_manifest(o, m) == 25
        phai_dung(lambda: kiem_manifest(o, {**m, "arm": "AR"}), "arm")
        os.remove(os.path.join(o, "ab_manifest.json")); phai_dung(lambda: kiem_manifest(o, m), "manifest")
    qua("chặn nối tiếp sai nhánh hoặc khác cấu hình")
    try:
        import sacrebleu  # noqa: F401
        r = lam_thuong("AR", spice(0.5))(["Scroll up", gs, "Click on the menu"], [gs] * 3, ["scroll"] * 3)
        assert 0.5 < r[0] < 1 and r[1] == 1.0 and r[2] == 0.0
        qua(f"chrF thật ({sacrebleu.__version__}) ở nhánh scroll")
    except ImportError:
        print("CHƯA CHẠY: chrF thật, máy không có sacrebleu", flush=True)
    for i, t in enumerate(ok, 1):
        print(f"PASS {i}. {t}")
    print(f"selftest ar_b_grpo {VERSION}: {len(ok)} nhóm phép thử qua · SPICE giả · trainer giả · không nạp mô hình", flush=True)


# ================================================================ replay
SHA_TRAIN = "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa"
DICH = {"ty_phan": ("4,1", "8,8", "3,1", "6,6"), "nhom0": (173, 173, 139, 139), "cu": ("37/120", "37/120", "0/120", "0/120"),
        "chat": ("27/6/59", "27/6/59", "0/0/92", "0/0/92")}


def chuan_hoa_nhom(R):
    """Chuẩn hoá nhóm 8 theo quy ước replay: độ lệch chuẩn quần thể + 1e-4 (TRL dùng độ lệch chuẩn mẫu)."""
    m = sum(R) / len(R)
    return [(x - m) / (math.sqrt(sum((v - m) ** 2 for v in R) / len(R)) + 1e-4) for x in R]


def replay(repo):
    """Trả danh sách (mục, đích, thực tế, khớp)."""
    D = os.path.join(repo, "runs/sa_spice_v3")

    def doc(p):
        rows = [json.loads(l) for l in open(os.path.join(D, p), encoding="utf-8")]
        return rows
    k_ = lambda r: (r["episode_id"], r["step_id"])

    def td(rows, ten):
        if len({k_(r) for r in rows}) != len(rows):
            dung(f"{ten}: khoá trùng")
        return {k_(r): r for r in rows}
    assert sha(os.path.join(D, "split/train_v3.jsonl")) == SHA_TRAIN, "sai hash train_v3"
    S = td(doc("split/train_v3.jsonl"), "train")
    M = td(doc("mau_k1/mau_0.jsonl") + doc("mau_k1/mau_1.jsonl"), "mau")
    Q = td(doc("screen/out/sa3_screen_buoc.jsonl"), "sàng")
    if not set(S) == set(M) == set(Q) or len(S) != 1000:
        dung(f"lệch khoá: TRAIN {len(S)}, mẫu {len(M)}, sàng {len(Q)}")
    lech = sum(M[k]["gold"].strip() != S[k]["target_instruction"].strip() or M[k]["action_type"] != S[k]["action"]["action_type"] for k in S)
    if lech or any(len(m["mau"]) != 8 for m in M.values()) or any(len(q["R"]) != 9 for q in Q.values()):
        dung(f"mẫu lệch split ({lech}) hoặc không đủ 8 câu")
    w = tinh_w([r["action"]["action_type"] for r in S.values()])
    lm, trong, chrf0, cham_khac = 0.0, 0, 0, 0
    KQ = {a: dict(sc=SoCai(), n0=0, cu=[0, 0], chat=[0, 0, 0]) for a in ARM}
    ncu = nchat = 0
    for k in sorted(S):
        g, at, ys = S[k]["target_instruction"].strip(), S[k]["action"]["action_type"], [(y or "").strip() for y in M[k]["mau"]]
        R = {}
        for ar in (False, True):
            v = []
            for y, q in zip(ys, Q[k]["R"][1:9]):
                rm, rc = q["R"]["SPICE-MATCH"], q["R"]["chrF"]
                s = c = None
                if y:
                    d = penalty(y, g); s = (rm - 0.1 + d) / 0.8; c = rc + d if rc > 0 else 0.0
                v.append(thuong_mot(ar, y, g, at, s, c))
                if not ar:
                    lm = max(lm, abs(v[-1] - rm)); trong += not y; chrf0 += bool(y) and rc <= 0
            R[ar] = v
        cham_khac += at in CHAM and R[True] != R[False]
        # bộ lọc cũ và bộ lọc chặt (chỉ để chẩn đoán)
        cu = chat = None
        if at == "navigate_back":
            if dinh_tuyen(g, at):
                x = [bool(y) and do_t(y, "back") == 1.0 for y in ys]
                cu = x if any(x) and not all(x) else None
            nh = lambda y: None if V.BACK_TGT.search(V.toks(y)) else V.classify(y)
            x = [nh(y) for y in ys]
            if nh(g) == "back" and "back" in x and any(l in V.ACTIVE and l != "back" for l in x):
                chat = [l == "back" for l in x]
        ncu += cu is not None; nchat += chat is not None
        for arm, (ar, co_b, _) in ARM.items():
            A0 = chuan_hoa_nhom(R[ar]); A = nhan_b(A0, [at] * 8, w) if co_b else A0
            o = KQ[arm]; o["sc"].ghi(0, [at] * 8, A0, A); o["n0"] += sum(map(abs, A0)) < EPS0
            if cu:
                o["cu"][0] += sum(b and a < -EPS0 for a, b in zip(A, cu)); o["cu"][1] += sum(cu)
            if chat:
                for a, b in zip(A, chat):
                    if b:
                        o["chat"][0 if a < -EPS0 else 1 if abs(a) <= EPS0 else 2] += 1
    ph = lambda x: f"{x:.1f}".replace(".", ",")
    B_ = {a: 100 * ty_phan(o["sc"].sau)["navigate_back"] for a, o in KQ.items()}
    H = [("đủ khoá: TRAIN = mẫu = sàng, mỗi khoá 8 mẫu", "1.000", "1.000", True),
         ("MATCH dựng lại, sai số lớn nhất so với điểm đã lưu", "≤ 1e-8", f"{lm:.1e}", lm <= 1e-8),
         ("số nhóm chạm có thưởng AR khác MATCH", "0/622", f"{cham_khac}/622", cham_khac == 0),
         ("số nhóm, bộ lọc cũ / bộ lọc chặt", "22 / 18", f"{ncu} / {nchat}", (ncu, nchat) == (22, 18))]
    for i, arm in enumerate(ARM):
        o = KQ[arm]
        for t, d, x in (("Back trong tổng |A| (%)", DICH["ty_phan"][i], ph(B_[arm])), ("nhóm không tín hiệu trước B", DICH["nhom0"][i], o["n0"]),
                        ("Back đúng loại có A âm, bộ lọc cũ", DICH["cu"][i], "/".join(map(str, o["cu"]))),
                        ("Back đúng loại, bộ lọc chặt âm/0/dương", DICH["chat"][i], "/".join(map(str, o["chat"])))):
            H.append((f"{arm}: {t}", d, x, str(d) == str(x)))
        t, s = o["sc"].truoc, o["sc"].sau
        dung_b = all(abs(s[k] - (w[k] if ARM[arm][1] else 1.0) * t[k]) < 1e-6 for k in LOP)
        H.append((f"{arm}: tổng |A| sau = trọng số × trước, từng lớp", "đúng 6 lớp", "đúng 6 lớp" if dung_b else "lệch", dung_b))
    phu = {arm: dict(truoc=ty_phan(o["sc"].truoc), sau=ty_phan(o["sc"].sau), tong_truoc=sum(o["sc"].truoc.values()), tong_sau=sum(o["sc"].sau.values()))
           for arm, o in KQ.items()}
    return H, phu, dict(cau_trong=trong, chrf_bang_0=chrf0, w=w)


def main():
    ap = argparse.ArgumentParser()
    for f in ("--selftest", "--replay", "--train"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--repo"); ap.add_argument("--arm", choices=list(ARM)); ap.add_argument("--data"); ap.add_argument("--merged")
    ap.add_argument("--out"); ap.add_argument("--resume", choices=["auto"], default=None)
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if a.replay:
        if not a.repo:
            dung("--replay cần --repo")
        H, phu, tt = replay(a.repo)
        for t, d, x, ok in H:
            print(f"{'PASS' if ok else 'FAIL'} {t}: đích {d}, thực tế {x}")
        print(json.dumps({"ty_phan": phu, **tt}, ensure_ascii=False))
        if not all(h[3] for h in H):
            raise SystemExit(1)
    if a.train:
        if not (a.arm and a.data and a.merged and a.out):
            dung("--train cần --arm --data --merged --out")
        train(a)


if __name__ == "__main__":
    main()
````

### pha0.py

````python
# -*- coding: utf-8 -*-
"""Chạy trọn pha 0 của ACTION AR+B 2×2 (23/12/2026) trên CPU và ghi đúng một tệp OUTPUT_AR_B_PHA_0.md.

  python -B pha0.py --repo REPO --out ROOT/OUTPUT_AR_B_PHA_0.md [--goi goi.json]
Thứ tự: khoá bộ chấm (phiên bản, mã băm, selftest) TRƯỚC, rồi mới chấm các nhánh DEV cũ. Không gọi --train.
"""
import argparse, collections, datetime, hashlib, importlib.metadata as im, json, os, platform, subprocess, sys, traceback

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
TEP = ("eval_action_v1.py", "cham_dev.py", "ar_b_grpo.py", "pha0.py")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
gio = lambda: datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d/%m/%Y %H:%M:%S giờ VN")


def goi_lenh(*a):
    print("[chạy]", " ".join(a), flush=True)
    r = subprocess.run([sys.executable, "-B", *a], cwd=H, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    s = (r.stdout + r.stderr).strip()
    print(s, flush=True)
    return r.returncode, s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True); ap.add_argument("--goi")
    a = ap.parse_args(); repo = os.path.abspath(a.repo)
    # 1. khoá bộ chấm trước khi đọc câu của bất kỳ mô hình nào
    rc_e, log_e = goi_lenh("eval_action_v1.py", "--selftest")
    khoa = dict(tep="eval_action_v1.py", sha256=sha(f"{H}/eval_action_v1.py"), selftest="PASS" if rc_e == 0 else "FAIL", luc=gio())
    json.dump(khoa, open(f"{H}/khoa_bo_cham.json", "w"), ensure_ascii=False, indent=1); print("[khoá bộ chấm]", khoa, flush=True)
    import cham_dev as C
    E = C.E
    # 2. đầu vào
    dv, loi, S = [], [], {}
    for t in ("train", "dev"):
        try:
            rows, tt = C.nap_split(repo, t); S[t] = rows; dv.append(tt)
        except Exception as e:
            loi.append(f"{t}: {e!r}")
    chung = len({r["episode_id"] for r in S["train"]} & {r["episode_id"] for r in S["dev"]}) if len(S) == 2 else None
    ok_dv = not loi and chung == 0
    print("[đầu vào]", dv, loi, "episode chung", chung, flush=True)
    # 3. DEV
    print("[DEV] chấm ba nhánh cũ, bootstrap 10.000 lần", flush=True)
    try:
        raw = lambda p: os.path.join(repo, C.D, os.path.dirname(p), "score", "score_" + os.path.basename(p)[:-6] + "_raw.jsonl")
        Ld, kd, chan, tt = C.chay(repo, {t: (os.path.join(repo, C.D, p), raw(p), (v, b)) for t, (p, v, b) in C.CU.items()}, C.SO_CU)
    except Exception:
        tt = {}
        Ld, kd, chan = ["```", traceback.format_exc(), "```"], [], ["mục 3.2 lỗi, xem vết lỗi"]
        print(Ld[1], flush=True)
    tt_dev = "BLOCKED" if chan else "PASS" if kd and all(k[3] for k in kd) else "FAIL"
    for k in kd:
        print("PASS" if k[3] else "FAIL", *k[:3], flush=True)
    # 4. thưởng, B, replay
    rc_s, log_s = goi_lenh("ar_b_grpo.py", "--selftest", "--repo", repo)
    rc_r, log_r = goi_lenh("ar_b_grpo.py", "--replay", "--repo", repo)
    dr = [l for l in log_r.splitlines() if l[:5] in ("PASS ", "FAIL ")]
    phu = next((json.loads(l) for l in log_r.splitlines() if l.startswith("{")), None)

    b = C.bang; F = lambda ok: "PASS" if ok else "FAIL"
    L = ["# OUTPUT · AR+B 2×2 pha 0: bộ chấm trên DEV, selftest và replay", "",
         f"Chạy lúc {gio()} theo `ACTION_AR_B_2X2_PHA_0_23_12_2026.md`. Chỉ CPU. Không huấn luyện, không nạp trọng số, không sinh câu, không gọi bộ trỏ.",
         f"Mọi số trên DEV mang nhãn **{C.NHAN}**.", "",
         "## 1. Trạng thái", ""]
    L += b(["phần", "trạng thái", "phạm vi thực sự đã chạy"], [
        ["Đầu vào TRAIN-v3, DEV-v3", "PASS" if ok_dv else "BLOCKED", "SHA-256, số bước/episode/package, số bước từng loại, khoá trùng, episode chung"],
        ["Bộ chấm eval_action_v1, selftest", F(rc_e == 0), "ví dụ trong ACTION và ví dụ tự dựng; chưa có nhãn người"],
        ["Chấm ba nhánh cũ trên DEV", tt_dev, "2.223 bước mỗi nhánh; tái lập hai cột lịch sử; đối chứng; KTC"],
        ["ar_b_grpo selftest", F(rc_s == 0), "SPICE giả, trainer giả, tensor CPU"],
        ["ar_b_grpo replay", F(rc_r == 0), "8.000 câu TRAIN-v3 đã lưu, điểm SPICE và chrF dựng ngược từ tệp sàng"],
        ["SPICE thật (Java) trong hàm thưởng", "CHƯA CHẠY", "replay không phải xác minh độc lập cho Java SPICE"],
        ["Đường --train trên TRL thật, GPU", "CHƯA CHẠY", "có mã; phần bọc trainer mới kiểm bằng trainer giả"],
        ["Bốn mô hình mới và phép so AR+B − MATCH+B", "CHƯA CHẠY", "chưa có đầu ra"],
        ["Người phân xử lỗi của bộ chấm", "CHƯA CHẠY", "ca đã rút sẵn ở mục 2.7"]])
    L += ["**Lỗi còn mở và chỗ cần biết**", ""]
    L += [f"- {x}" for x in loi + chan + [f"FAIL {k[0]}: đích {k[1]}, thực tế {k[2]}" for k in kd if not k[3]] + [l for l in dr if l.startswith("FAIL")]]
    L += ["- **Lệch chỉ dẫn:** ACTION ghi không tạo phiên Kaggle và không đẩy dữ liệu; người dùng yêu cầu chạy trên Kaggle, nên lượt này chạy bằng notebook CPU riêng tư với dataset riêng tư. "
          "Gói chỉ có các tệp ACTION chỉ định; `descriptors.jsonl` được lọc còn khoá chạm của DEV trước khi đẩy, vì tệp gốc chứa cả bước ngoài DEV. Không có CONFIRM-v3 hay tập test trong gói.",
          "- Bộ chấm mới độc lập về mã với bộ dùng cho thưởng, nhưng cả hai cùng đọc động từ trong câu. Nhánh có AR được thưởng theo tín hiệu gần với thứ bộ chấm đo, nên cần người phân xử trước khi dùng làm thước chính.",
          *([f"- **Lớp `wait` không nhận ra được từ câu:** trong {tt['wait']['n']} bước log `wait` của DEV, câu chuẩn được bộ chấm nhận là wait ở {tt['wait']['nhan_ra']} bước; "
             f"{tt['wait']['lap']} câu chuẩn trùng câu cuối của history, tức chỉ nhắc lại thao tác trước. Macro-F1 8 lớp vì thế bị kéo xuống ở mọi nguồn câu, kể cả câu chuẩn; "
             "FP của click, open_app, input_text cũng phần lớn đến từ các bước này."] if tt.get("wait") else []),
          "- Mã log `click` và câu `Tap the back arrow` cùng dẫn về màn trước; bảng độ nhạy `back_ui` cho biết số Back đổi bao nhiêu nếu coi hai cách nói là một.",
          "- Replay chuẩn hoá bằng độ lệch chuẩn quần thể như ACTION yêu cầu; TRL dùng độ lệch chuẩn mẫu. Tỷ phần theo lớp gần như không đổi, độ lớn |A| khác khoảng 7%.", ""]
    # ---- mục 2
    L += ["## 2. Đầu vào và kết quả bộ chấm", "", "### 2.0. Kiểm đầu vào", ""]
    L += b(["tệp", "bước / episode / package", *E.MA, "SHA-256"], [[t["tệp"], " / ".join(map(str, t["bước/episode/package"])), *(t["loại"][m] for m in E.MA), t["sha256"]] for t in dv])
    L += [f"Episode chung giữa TRAIN và DEV: {chung}. Khoá trùng: 0 ở cả hai tệp (có trùng thì dừng trước khi tới đây)." if not loi else "Đầu vào bị chặn, xem mục 1.", ""]
    if a.goi:
        g = json.load(open(a.goi, encoding="utf-8"))
        L += ["Tệp đã đưa vào gói chạy, so SHA-256 với bản trên máy trước khi chạy:", ""] + b(["tệp trong REPO", "SHA-256", "ghi chú"], [[t, h, n] for t, h, n in g])
    L += [f"Bộ chấm khoá trước khi đọc câu của các mô hình: phiên bản `{E.VERSION}`, SHA-256 `{khoa['sha256']}`, selftest {khoa['selftest']}, lúc {khoa['luc']}. "
          "Quy tắc phát triển trên câu chuẩn TRAIN-v3 và ví dụ tự dựng.", "", "### 2.1–2.7. Kết quả trên DEV", ""]
    L += Ld
    L += ["#### Số thực tế so với đích", ""] + b(["phép kiểm", "đích", "thực tế", "kết quả"], [[t, x, y, F(d)] for t, x, y, d in kd])
    # ---- mục 3
    L += ["## 3. Selftest, replay và B", "", "### 3.1. Replay trên TRAIN-v3, so với đích", "", "Đây là kiểm tra đường tính, không phải F1 của mô hình sau train.", ""]
    h = []
    for l in dr:
        t, x = l[5:].rsplit(": đích ", 1); d, y = x.split(", thực tế ")
        h.append([t, d, y, l[:4]])
    L += b(["phép kiểm", "đích", "thực tế", "kết quả"], h)
    if phu:
        L += ["### 3.2. B hoạt động", "", "Tỷ phần (%) của từng lớp trong tổng |A|, trước và sau khi nhân trọng số, tính từ tổng tích luỹ 1.000 nhóm.", ""]
        lop = list(phu["w"])
        L += b(["nhánh", "lúc", *lop, "tổng |A|"], [["trọng số", "-", *(C.so(phu["w"][k], 4) for k in lop), "-"]] +
               [[n, t, *(C.pt(o[c][k], 1) for k in lop), C.so(o[f"tong_{c}"], 1)] for n, o in phu["ty_phan"].items() for t, c in (("trước B", "truoc"), ("sau B", "sau"))])
        L += [f"Câu trống trong 8.000 mẫu: {phu['cau_trong']}. Câu có điểm chrF đã lưu bằng 0, dùng c = 0 theo quy ước: {phu['chrf_bang_0']}.", ""]
    L += ["### 3.3. Log nguyên văn", ""]
    for t, s in (("eval_action_v1.py --selftest", log_e), ("ar_b_grpo.py --selftest (bỏ dòng log từng lần gọi thưởng)", "\n".join(l for l in log_s.splitlines() if not l.startswith("["))),
                 ("ar_b_grpo.py --replay", log_r)):
        L += [f"`{t}`", "", "```text", s, "```", ""]
    v = lambda p: next((im.version(p) for _ in [0] if _co(p)), "không cài")
    L += ["### 3.4. Môi trường, lệnh tái lập, mã", "",
          f"Python {platform.python_version()} · {platform.platform()} · " + " · ".join(f"{p} {v(p)}" for p in ("numpy", "torch", "sacrebleu", "trl", "transformers")), "",
          "```bash", "# đặt bốn tệp ở phụ lục vào ROOT/_ar_b_2312/", "cd ROOT/_ar_b_2312", "python -B pha0.py --repo ROOT/thesis-master --out ROOT/OUTPUT_AR_B_PHA_0.md", "```", ""]
    L += b(["tệp (ROOT/_ar_b_2312/)", "SHA-256"], [[t, sha(f"{H}/{t}")] for t in TEP])
    L += ["### 3.5. Lệnh dự kiến cho bốn nhánh (CHƯA CHẠY)", "",
          "Đặt phẳng trong W: `ar_b_grpo.py` và các tệp `sa3_grpo.py`, `grpo_luoi.py`, `grpo_spice.py`, `build_branch_data.py`, `sa3_reward_screen.py`, `sa3_action_verify.py`, "
          "`h4_spice_tuple_7_11.py` của `harness/`. D là thư mục có `train_v3.jsonl`, `ocr.jsonl`, `images/`, `adapter_s1_seed101/`, `sft_final/`, `mau_0.jsonl`.", "",
          "```bash", "python grpo_spice.py --merge --bundle D --adapter D/adapter_s1_seed101 --merged W/s1_merged",
          "python sa3_grpo.py --hoa --data D --merged-s1 W/s1_merged --merged W/sft_cont_merged", "python sa3_grpo.py --kiem-hoa --data D --merged W/sft_cont_merged"]
    L += [f"python -B ar_b_grpo.py --train --arm {n} --data D --merged W/sft_cont_merged --out W/{t} --resume auto" for n, (_, _, t) in _arm(repo).items()]
    L += ["# chấm lại đầu ra DEV bằng cùng bộ chấm, sau khi có câu và điểm chạm của từng nhánh",
          "python -B cham_dev.py --repo ROOT/thesis-master --khong-cu --nhanh ab23_match_101=O/dev_match.jsonl --nhanh ab23_matchb_101=O/dev_matchb.jsonl \\",
          "  --nhanh ab23_ar_101=O/dev_ar.jsonl --nhanh ab23_arb_101=O/dev_arb.jsonl \\",
          "  --so ab23_arb_101-ab23_matchb_101 --so ab23_arb_101-ab23_ar_101 --so ab23_arb_101-ab23_match_101", "```", "",
          "Siêu tham số khoá trong mã (`CAU_HINH`), không đổi được từ dòng lệnh; tệp `ab_manifest.json` chặn nối tiếp sai nhánh hoặc khác cấu hình. Mã giữ nền ở fp16, không dùng 4-bit, như các lượt từ SFT-cont trước đây.", "",
          "## 4. Chờ chat phân tích và người dùng quyết", "",
          "- Bộ chấm `eval_action_v1` có đủ tin cậy không, sau khi đọc các ca ở mục 2.7.", "- Có giữ thiết kế 2×2 không.", "- Dùng thước chạm nào.",
          "- Giới hạn số Back báo thừa và mức giảm chấp nhận được ở bước chạm.", "- Tiêu chí chọn điểm lưu.", "- Ngân sách GPU.", "",
          "Để tính ngân sách: repo đã có hai lượt cũ cùng công thức với `MATCH` và `AR+B` (hạt 101, tháng 12/2026, thư mục `runs/ar_spice/g1`). Lượt này không đọc và không dùng số của chúng.", "",
          "Lượt này không áp ngưỡng 72/104, không đặt biên −0,5, không chọn mô hình và không kết luận AR+B hơn nhánh nào.", "",
          "## Phụ lục. Mã nguồn nguyên văn", ""]
    for t in TEP:
        L += [f"### {t}", "", "````python", open(f"{H}/{t}", encoding="utf-8").read().rstrip("\n"), "````", ""]
    open(a.out, "w", encoding="utf-8").write("\n".join(L))
    print("[xong]", a.out, os.path.getsize(a.out), "byte ·", dict(collections.Counter([F(rc_e == 0), tt_dev, F(rc_s == 0), F(rc_r == 0), "PASS" if ok_dv else "BLOCKED"])), flush=True)


def _co(p):
    try:
        im.version(p); return True
    except im.PackageNotFoundError:
        return False


def _arm(repo):
    os.environ["AR_B_REPO"] = repo
    import ar_b_grpo as G
    return G.ARM


if __name__ == "__main__":
    main()
````
