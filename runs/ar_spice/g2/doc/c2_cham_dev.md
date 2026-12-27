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
