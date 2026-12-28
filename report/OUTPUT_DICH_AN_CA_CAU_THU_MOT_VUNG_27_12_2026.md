Z1-2712-v1 | pha B (gồm cả A) | XONG B, DỪNG: NO_VISUAL_EVIDENCE · chưa vượt XY, SHUFFLE | GPU Kaggle T4×2, 58,5 phút | dữ liệu thật đã đọc: TRAIN-v3, câu và điểm k0–k8, descriptor bước chạm TRAIN, trace RW1 | có cập nhật trọng số: 10 đầu nhỏ (5 fold × VIS, XY), nền đóng băng | DEV/test/CONFIRM: không

# Kết quả Z1: đích ẩn dùng chung cả câu, thử bộ sinh một vùng

## 1. Kết quả chính

**`NO_VISUAL_EVIDENCE`, chưa vượt cả `XY` lẫn `SHUFFLE`.** Trên toàn bộ L (142 cặp, 97 package), PairHit bằng **0/142 ở cả bốn nhánh**. Hiệu VIS − XY = 0,00 [0,00; 0,00], VIS − SHUFFLE = 0,00 [0,00; 0,00].

**L**, n = 142

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 123 (86,62) | 2 (1,41) | 0 (0,00) | 0 (0,00) | 17 (11,97) | 0 (0,00) | 0 (0,00) |
| XY | 123 (86,62) | 2 (1,41) | 0 (0,00) | 0 (0,00) | 17 (11,97) | 1 (0,70) | 0 (0,00) |
| VIS | 124 (87,32) | 2 (1,41) | 0 (0,00) | 0 (0,00) | 15 (10,56) | 29 (20,42) | 2 (1,41) |
| SHUFFLE | 123 (86,62) | 3 (2,11) | 0 (0,00) | 0 (0,00) | 16 (11,27) | 15 (10,56) | 0 (0,00) |

Mỗi ô là số cặp (phần trăm). Điều quan sát được:

- **Ép sang D không kéo câu sang D.** Khi ép D, câu của `VIS` trỏ trúng D 2/142 cặp, bằng đúng câu nền, trong khi vẫn trúng G ở 125/142.
- **Đầu `VIS` có làm đổi chữ nhưng không đổi đích.** Khi ép D, 39/142 câu khác câu nền; trong 39 câu đó 36 câu vẫn trỏ vào G, 3 câu ra ngoài cả hai hộp, không câu nào vào D.
- **`SHUFFLE` cũng đổi câu** ở 15/142 cặp (VIS 29/142), nên phần đổi chữ này không chứng tỏ mô hình đọc đúng vùng.

KTC [0; 0] là do không có cặp nào khác nhau để lấy mẫu lại, **không** có nghĩa là đo chính xác tuyệt đối. Với 0/142, cận trên một phía 95% của PairHit thật khoảng 2,1% nếu coi các cặp độc lập; L có cụm theo package nên cận thật rộng hơn.

### Được phép kết luận tới đâu

- Với đúng cấu hình đã duyệt (hạng 16, lr 3e-4, 3 epoch, chỉ học với G), phần dư đặt trước LM head **không điều khiển được đích của câu**.
- **Chưa** kết luận được rằng kiến trúc này không thể làm được. Hai dấu hiệu dưới đây cho thấy lượt học yếu, nên không tách được "không học được" khỏi "học chưa đủ":
  - `XY` gần như chưa học: |delta_h|/|h| khoảng 0,01%, loss đứng yên, 3/142 câu ép G và 2/142 câu ép D khác câu nền. Vì vậy `XY` ở lượt này gần trùng `BASE`, là nhánh so sánh yếu. `VIS` vẫn không vượt được nó.
  - `VIS` có học trên tập học (loss giảm khoảng 6% sau 3 epoch) nhưng **không chuyển sang fold giữ lại**: CE của câu chuẩn trên L là 0,5280 khi không có đầu, 0,5330 khi ép G, 0,5308 khi ép D, 0,5294 với `SHUFFLE`. Ép đúng vùng G không làm câu chuẩn dễ sinh hơn ép vùng D.
- Điểm thứ hai nặng hơn: nếu đầu đọc đúng vùng thì CE giữ lại khi ép G phải thấp hơn khi ép D, và điều đó không xảy ra.
- Một lý do có thể, chưa kiểm [suy]: tập học luôn ép G và nền đã thường nói về G, nên loss không buộc đầu phải nghe theo vùng.

BASE có PairHit = 0 theo cấu trúc (một câu không thể trúng cả hai hộp rời nhau), nên không dùng BASE làm bằng chứng.

## 1b. Bảng đầy đủ của pha B

### PairHit theo nhóm

KTC95 lấy mẫu lại theo package, 10.000 lần, seed 2712. "Được/mất" là số cặp chỉ VIS trúng và số cặp chỉ nhánh kia trúng.

| nhóm | n | package | VIS − XY | được/mất | VIS − SHUFFLE | được/mất |
|---|---|---|---|---|---|---|
| L | 142 | 97 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| S | 108 | 73 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| H | 59 | 46 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| fold 0 | 23 | 19 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| fold 1 | 25 | 17 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| fold 2 | 40 | 25 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| fold 3 | 33 | 22 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| fold 4 | 21 | 14 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| hint G | 83 | 62 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |
| nền không đạt Exec cũ | 34 | 33 | 0,00 [0,00; 0,00] | 0/0 | 0,00 [0,00; 0,00] | 0/0 |

Nhóm "nền không đạt Exec cũ" (34 cặp) tách sau khi đo. Nhóm "hint G" là phần tôi thêm ngoài ACTION.

**S**, n = 108

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 93 (86,11) | 2 (1,85) | 0 (0,00) | 0 (0,00) | 13 (12,04) | 0 (0,00) | 0 (0,00) |
| XY | 93 (86,11) | 2 (1,85) | 0 (0,00) | 0 (0,00) | 13 (12,04) | 0 (0,00) | 0 (0,00) |
| VIS | 94 (87,04) | 2 (1,85) | 0 (0,00) | 0 (0,00) | 11 (10,19) | 18 (16,67) | 1 (0,93) |
| SHUFFLE | 93 (86,11) | 2 (1,85) | 0 (0,00) | 0 (0,00) | 13 (12,04) | 7 (6,48) | 0 (0,00) |

**H**, n = 59

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 49 (83,05) | 2 (3,39) | 0 (0,00) | 0 (0,00) | 8 (13,56) | 0 (0,00) | 0 (0,00) |
| XY | 49 (83,05) | 2 (3,39) | 0 (0,00) | 0 (0,00) | 8 (13,56) | 1 (1,69) | 0 (0,00) |
| VIS | 50 (84,75) | 2 (3,39) | 0 (0,00) | 0 (0,00) | 6 (10,17) | 12 (20,34) | 2 (3,39) |
| SHUFFLE | 49 (83,05) | 3 (5,08) | 0 (0,00) | 0 (0,00) | 7 (11,86) | 6 (10,17) | 0 (0,00) |

**fold 0**, n = 23

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 19 (82,61) | 1 (4,35) | 0 (0,00) | 0 (0,00) | 3 (13,04) | 0 (0,00) | 0 (0,00) |
| XY | 19 (82,61) | 1 (4,35) | 0 (0,00) | 0 (0,00) | 3 (13,04) | 0 (0,00) | 0 (0,00) |
| VIS | 19 (82,61) | 1 (4,35) | 0 (0,00) | 0 (0,00) | 3 (13,04) | 4 (17,39) | 0 (0,00) |
| SHUFFLE | 19 (82,61) | 1 (4,35) | 0 (0,00) | 0 (0,00) | 3 (13,04) | 1 (4,35) | 0 (0,00) |

**fold 1**, n = 25

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 23 (92,00) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (8,00) | 0 (0,00) | 0 (0,00) |
| XY | 23 (92,00) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (8,00) | 0 (0,00) | 0 (0,00) |
| VIS | 23 (92,00) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 1 (4,00) | 6 (24,00) | 1 (4,00) |
| SHUFFLE | 23 (92,00) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (8,00) | 3 (12,00) | 0 (0,00) |

**fold 2**, n = 40

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 35 (87,50) | 1 (2,50) | 0 (0,00) | 0 (0,00) | 4 (10,00) | 0 (0,00) | 0 (0,00) |
| XY | 35 (87,50) | 1 (2,50) | 0 (0,00) | 0 (0,00) | 4 (10,00) | 0 (0,00) | 0 (0,00) |
| VIS | 35 (87,50) | 1 (2,50) | 0 (0,00) | 0 (0,00) | 4 (10,00) | 8 (20,00) | 0 (0,00) |
| SHUFFLE | 35 (87,50) | 2 (5,00) | 0 (0,00) | 0 (0,00) | 3 (7,50) | 4 (10,00) | 0 (0,00) |

**fold 3**, n = 33

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 27 (81,82) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 6 (18,18) | 0 (0,00) | 0 (0,00) |
| XY | 27 (81,82) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 6 (18,18) | 0 (0,00) | 0 (0,00) |
| VIS | 28 (84,85) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 5 (15,15) | 8 (24,24) | 1 (3,03) |
| SHUFFLE | 27 (81,82) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 6 (18,18) | 5 (15,15) | 0 (0,00) |

**fold 4**, n = 21

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 19 (90,48) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (9,52) | 0 (0,00) | 0 (0,00) |
| XY | 19 (90,48) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (9,52) | 1 (4,76) | 0 (0,00) |
| VIS | 19 (90,48) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (9,52) | 3 (14,29) | 0 (0,00) |
| SHUFFLE | 19 (90,48) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 2 (9,52) | 2 (9,52) | 0 (0,00) |

**hint G**, n = 83

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 74 (89,16) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 9 (10,84) | 0 (0,00) | 0 (0,00) |
| XY | 74 (89,16) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 9 (10,84) | 0 (0,00) | 0 (0,00) |
| VIS | 74 (89,16) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 9 (10,84) | 17 (20,48) | 0 (0,00) |
| SHUFFLE | 74 (89,16) | 0 (0,00) | 0 (0,00) | 0 (0,00) | 9 (10,84) | 9 (10,84) | 0 (0,00) |

**nền không đạt Exec cũ**, n = 34

| nhánh | ép G trúng G | ép D trúng D | **PairHit** | đảo ngược | ngoài cả hai | câu G khác câu D | đổi loại thao tác |
|---|---|---|---|---|---|---|---|
| BASE | 16 (47,06) | 2 (5,88) | 0 (0,00) | 0 (0,00) | 16 (47,06) | 0 (0,00) | 0 (0,00) |
| XY | 16 (47,06) | 2 (5,88) | 0 (0,00) | 0 (0,00) | 16 (47,06) | 1 (2,94) | 0 (0,00) |
| VIS | 17 (50,00) | 2 (5,88) | 0 (0,00) | 0 (0,00) | 14 (41,18) | 5 (14,71) | 2 (5,88) |
| SHUFFLE | 16 (47,06) | 3 (8,82) | 0 (0,00) | 0 (0,00) | 15 (44,12) | 5 (14,71) | 0 (0,00) |

### Học

Loss là CE trung bình của từng epoch trên tập học. CE giữ lại tính với tiền tố câu chuẩn cho sẵn, sau khi chốt trọng số, không dùng để chọn gì; thứ tự: không có đầu / ép G / ép D / SHUFFLE ép G.

| đầu | bước học | lần cập nhật | loss theo epoch | delta_h/h, epoch cuối | CE giữ lại | SHA-256 điểm lưu |
|---|---|---|---|---|---|---|
| VIS_0 | 506 | 96 | 0,6046 → 0,5859 → 0,5646 | 1,518% | 0,4929 / 0,4975 / 0,4847 / 0,4977 | `22a021a78e8a19de` |
| XY_0 | 506 | 96 | 0,6063 → 0,6061 → 0,6059 | 0,011% | 0,4929 / 0,4930 / 0,4928 / - | `da2005cbbaf0e0b9` |
| VIS_1 | 470 | 90 | 0,6286 → 0,6116 → 0,5875 | 1,410% | 0,4982 / 0,5164 / 0,5113 / 0,5042 | `afe3135e9ef13849` |
| XY_1 | 470 | 90 | 0,6294 → 0,6293 → 0,6291 | 0,010% | 0,4982 / 0,4983 / 0,4985 / - | `34b45d2ec0be0693` |
| VIS_2 | 476 | 90 | 0,6171 → 0,6007 → 0,5797 | 1,451% | 0,5788 / 0,5602 / 0,5793 / 0,5746 | `f87d66030716e020` |
| XY_2 | 476 | 90 | 0,6189 → 0,6188 → 0,6185 | 0,010% | 0,5788 / 0,5787 / 0,5787 / - | `b16fcb0ec1934646` |
| VIS_3 | 481 | 93 | 0,6148 → 0,6022 → 0,5782 | 1,189% | 0,5055 / 0,5103 / 0,4942 / 0,5070 | `f22b30334ef657e9` |
| XY_3 | 481 | 93 | 0,6150 → 0,6149 → 0,6147 | 0,007% | 0,5055 / 0,5054 / 0,5053 / - | `49a08666d0957854` |
| VIS_4 | 507 | 96 | 0,6115 → 0,5976 → 0,5761 | 1,235% | 0,5408 / 0,5756 / 0,5697 / 0,5431 | `ea3ccfd1bc3659af` |
| XY_4 | 507 | 96 | 0,6125 → 0,6124 → 0,6122 | 0,010% | 0,5408 / 0,5407 / 0,5407 / - | `a0b36b2de5212730` |

### Kiểm tính hợp lệ của lượt chạy

- Đủ 852/852 câu, không khoá trùng, không câu rỗng, cả 852 câu kết thúc bằng EOS. Đủ 209/209 cặp (ảnh, câu) duy nhất có điểm: 161 điểm cũ, 48 điểm mới; hai tiến trình gọi lại 40 cặp cũ, lệch 0.
- Probe 9/9 khoá: ID sinh thường, ID khi đầu bằng 0 và ID của trace RW1 trùng nhau.
- PairHit bằng 0 ở mọi nhánh trông giống lỗi đường ống nên tôi kiểm thêm: `doc_lap_b.py` đếm lại từ tệp câu và tệp điểm, không dùng `z1_sum.py` hay `z1_model.py`, ra cùng số; `summarize` chạy lại trên máy cho `tong_ket.json` trùng từng byte với bản Kaggle; các nhánh thật sự sinh câu khác nhau; phép tráo của `SHUFFLE` đổi vector gộp ở mọi cặp. Trên dữ liệu giả, cùng đường ống này cho `VIS` 100% (mục 4), tức bộ đếm có khả năng báo dương.
- Rò nhãn: học và giữ lại không chung package (kiểm lại lúc học từng fold); bộ sinh chỉ nhận ảnh, mục tiêu, lịch sử và vùng ép; bộ trỏ chỉ nhận ảnh và câu.

```
câu 852 · bộ ba khoá duy nhất 852 · cặp điểm 209 · nguồn điểm Counter({'cũ': 161, 'mới': 48})
kết thúc Counter({'eos': 852}) · câu rỗng 0
kiểu box: <class 'dict'> ((198, 5), ([0, 751, 334, 799], [0, 619, 334, 667]))
BASE {'G→G': 123, 'D→D': 2, 'cả hai': 0, 'G→D': 2, 'D→G': 123, 'câu G≠D': 0, 'câu G≠nền': 0, 'câu D≠nền': 0}
XY {'G→G': 123, 'D→D': 2, 'cả hai': 0, 'G→D': 2, 'D→G': 123, 'câu G≠D': 1, 'câu G≠nền': 3, 'câu D≠nền': 2}
VIS {'G→G': 124, 'D→D': 2, 'cả hai': 0, 'G→D': 2, 'D→G': 125, 'câu G≠D': 29, 'câu G≠nền': 39, 'câu D≠nền': 39}
SHUFFLE {'G→G': 123, 'D→D': 3, 'cả hai': 0, 'G→D': 2, 'D→G': 122, 'câu G≠D': 15, 'câu G≠nền': 10, 'câu D≠nền': 6}
```

### Lượt đầu hỏng và phép kiểm đã thay

Lượt đẩy lần một (đẩy 27/12, đọc 28/12) dừng ở khoá đầu của probe với `INVALID_BASELINE`, trước khi học. Lỗi nằm ở **phép kiểm thứ tự ô do tôi tự thêm**: đổi pixel một ô rồi đòi vector ô đó đổi mạnh nhất. Điều đó sai trên mô hình thật vì attention lan thay đổi sang ô khác. Ở cùng khoá, ID vẫn trùng trace và LM head lệch 0.

Tôi chạy tháp ảnh gốc trên CPU với chính ảnh bị báo lỗi: hoán vị cả 1.272 ô đầu vào thì đầu ra hoán vị y hệt, lệch 0. Phép kiểm mới bỏ tạm 32 khối của tháp ảnh, đòi đúng cả 5/5 ô, hoán vị mọi ô lệch không quá 1%, và độ sáng ô tương quan với ảnh gốc từ 0,99; nó bắt được hai kiểu thứ tự sai dựng sẵn trong kiểm thử. Ở lượt hai: 5/5, lệch 0, tương quan 1,0000 trên cả 9 khoá. Selftest 26/26 trên Transformers 5.14.1 (máy nhà) và 5.20.2 (bản của kernel).

Chỉ hàm `raster` và chỗ gọi nó trong `z1_qwen.py` thay đổi, cùng ca kiểm thử tương ứng. Cấu hình học, dữ liệu, tiêu chí đọc kết quả giữ nguyên, và thay đổi này có trước khi có bất kỳ số nào của Z1.

### Thời gian và chi phí

Transformers 5.20.2, PEFT 0.21.2, Torch 2.11.0+cu130, Tesla T4, FP16. Đỉnh VRAM 8,75 GiB. Tổng 58,5 phút (theo mốc ghi mỗi phút: trích 25 phút, học khoảng 1 phút, sinh 18 phút, chấm 3 phút). Hạn mức GPU của tài khoản tăng từ 1,35 lên 2,33 giờ; 0 đồng.

### Chưa đo

- Kết quả với lr lớn hơn, nhiều epoch hơn, hoặc học có cả D: CHƯA ĐO, ngoài phạm vi duyệt.
- Độ dịch logit do đầu gây ra tại vị trí hai đích tách nhau: CHƯA ĐO.
- Hạt giống khác, DEV, test: CHƯA ĐO.

## 2. Đối chiếu §2

Lệnh: `python -B -I reference_z1.py REPO`

```
trace sha256 52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5
T 1000 369 [174, 216, 233, 202, 175] 87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f
A 617 261 [105, 141, 136, 131, 104] 0235c831dc2fcdaa47f00177bcbbbc673bda391a590d501a3f947cba993089a4
P 610 260 [104, 140, 134, 129, 103] 36c1a37ba6566913f01c0324521e9a05709ece03faf6f4437e7b39c169d54ff6
C 366 181 [60, 82, 85, 82, 57] 99a4a56e227247ebbc5044c91ecf522882f9b15c6027ae158c19a35f98ccf31c
J 338 171 [54, 76, 80, 75, 53] 01d8b715f85a0c5354b53ae47b70f246e5fe90103f1c26bd1d7187d8d59eaead
D 199 124 [31, 37, 55, 48, 28] 4b642ea32831bda89a48b160a28a90d13ba22bdff4ffaf967008e613e5c22121
L 142 97 [23, 25, 40, 33, 21] 5ecf9679c3cc90704cf6da68f1e880decd2f1ff86f44fade1d7e31b160ef02fd
S 108 73 [22, 19, 26, 24, 17] 79059be7814379509fc84132906583a9cbeb41b861dc5fed54d7e44b0af2f835
H 59 46 [9, 11, 16, 15, 8] 8a11592e6a3311673728843d00e729cce82806b8b0f466a96f763d8a03c50636
Counter({1: 83, 0: 53, -1: 6})
mã thoát 0
```

Lệnh: `python -B z1.py audit --repo REPO --out WORK/audit` (cài lại bằng số hữu tỉ, không quét từng ô)

```
PASS           trace sha256: 52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5
PASS           T bước/package/fold: (1000, 369, [174, 216, 233, 202, 175])
PASS           T dấu kiểm: 87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f
PASS           A bước/package/fold: (617, 261, [105, 141, 136, 131, 104])
PASS           A dấu kiểm: 0235c831dc2fcdaa47f00177bcbbbc673bda391a590d501a3f947cba993089a4
PASS           P bước/package/fold: (610, 260, [104, 140, 134, 129, 103])
PASS           P dấu kiểm: 36c1a37ba6566913f01c0324521e9a05709ece03faf6f4437e7b39c169d54ff6
PASS           C bước/package/fold: (366, 181, [60, 82, 85, 82, 57])
PASS           C dấu kiểm: 99a4a56e227247ebbc5044c91ecf522882f9b15c6027ae158c19a35f98ccf31c
PASS           J bước/package/fold: (338, 171, [54, 76, 80, 75, 53])
PASS           J dấu kiểm: 01d8b715f85a0c5354b53ae47b70f246e5fe90103f1c26bd1d7187d8d59eaead
PASS           D bước/package/fold: (199, 124, [31, 37, 55, 48, 28])
PASS           D dấu kiểm: 4b642ea32831bda89a48b160a28a90d13ba22bdff4ffaf967008e613e5c22121
PASS           L bước/package/fold: (142, 97, [23, 25, 40, 33, 21])
PASS           L dấu kiểm: 5ecf9679c3cc90704cf6da68f1e880decd2f1ff86f44fade1d7e31b160ef02fd
PASS           S bước/package/fold: (108, 73, [22, 19, 26, 24, 17])
PASS           S dấu kiểm: 79059be7814379509fc84132906583a9cbeb41b861dc5fed54d7e44b0af2f835
PASS           H bước/package/fold: (59, 46, [9, 11, 16, 15, 8])
PASS           H dấu kiểm: 8a11592e6a3311673728843d00e729cce82806b8b0f466a96f763d8a03c50636
PASS           hint trên L (G, hoà, D): (83, 53, 6)
PASS           khoá NaN nền: [(638, 0)]
PASS           L ⊆ P: True
PASS           học từ P còn lại: [506, 470, 476, 481, 507]
PASS           đo cặp L giữ lại: [23, 25, 40, 33, 21]
PASS           bước không đạt Exec cũ trong P / L: (232, 34)
PASS           click trong P có điểm ghi nhận nằm trong G: 610
PASS           G và D rời nhau theo ô trên L: True
[audit] 27/27 PASS · /mnt/d/Master/_z1_2712/audit/audit.json
mã thoát 0
```

Lý do một bước chạm không vào P: chạm giữ 6, không có descriptor 4, hộp G hỏng 1, NaN nền FP16 1 (khoá 638:0). `audit/audit.json` có hash đầu vào, danh sách khoá từng tập, danh sách học/giữ lại từng fold; không có văn bản của bản ghi.

Số "135 thuộc nhóm 136 bị chặn bởi biên RW1" trong ACTION: CHƯA ĐO lại, không dùng cho Z1.

## 3. Kiểm thử §4

Lệnh: `python -B z1.py selftest --device cpu --repo REPO`

```
PASS    §4.1 audit khớp mọi số và dấu kiểm; fold không trùng package/episode/khoá · 3.9 s
PASS    §4.1 trace trùng khoá, mất khoá, sai lưới, lệch hash, lệch câu: đều dừng · 22.1 s
PASS    §4.1 rò package giữa học và giữ lại thì dừng; không ghi vào REPO · 0.0 s
PASS    §4.2 ánh xạ hộp → ô: chạm biên, nhiều ô, chung ô, resize, đảo x/y, đối chiếu quét từng ô · 0.0 s
PASS    §4.2 ô của 610 hộp G và 142 hộp D thật trùng patch_target của harness/pata_model.py · 3.8 s
PASS    §4.2 thứ tự raster: a_z, m_z ở góc/cạnh/giữa so tính tay trên ảnh có giá trị ô phân biệt; mặt nạ rỗng dừng · 0.0 s
PASS    §4.2 SHUFFLE: hoán vị xác định theo SHA-256, cặp (V, m) đi cùng nhau, a_z giữ nguyên, trung bình toàn màn không đổi · 0.0 s
PASS    §4.3 U=0: logits trùng nền ≤ 1e-5 và greedy trùng ID; bias LM head chỉ cộng một lần · 0.1 s
PASS    §4.3 gradient: bước đầu chỉ U nhận, sau khi U đổi cả Wv và Wh nhận; XY chỉ nhận ở hai cột toạ độ; nền không đổi · 1.2 s
PASS    §4.3 công thức trực tiếp từng ô = tính từ hai vector gộp; mọi f_z bằng nhau thì phần dư bằng 0 · 0.0 s
PASS    §4.3 chiều dịch token với trọng số đặt tay: vùng trái đẩy token A, vùng phải đẩy token B · 0.0 s
PASS    §4.3 CE: trung bình token của từng câu rồi trung bình câu, gồm EOS; NaN thì dừng · 0.0 s
PASS    §4.4 thay câu chuẩn, mã log, tên thật và cờ G/D bằng bẫy: câu sinh không đổi · 0.1 s
PASS    §4.4 tráo G/D rồi chạy lại từ đầu: kết quả hoán đổi tương ứng · 0.2 s
PASS    §4.4 trạng thái sinh mới cho mỗi hướng/câu; đổi token đầu thì phần đuôi đổi theo; không trùng teacher forcing giả · 0.4 s
PASS    §4.5 bộ đếm §5 so tổng thủ công: trúng cả hai, chỉ G, chỉ D, đảo ngược, ngoài cả hai, câu rỗng, không có điểm · 0.0 s
PASS    §4.5 KTC theo cụm package: điểm = tổng/tổng, đúng seed, một cụm thì suy biến; quy tắc đọc kết quả · 0.0 s
PASS    §4.5 nối tiếp: chạy nốt đúng phần thiếu; sai manifest, checkpoint, fold, tệp dở dang đều bị từ chối · 0.4 s
PASS    §4.5 chấm: chỉ gọi cặp duy nhất; điểm cũ chỉ dùng lại khi gọi lại trùng hết; quy toạ độ ảnh → hộp · 0.0 s
PASS    §4.5 lệnh thật thiếu cờ duyệt thì dừng trước khi nạp bất cứ gì · 0.1 s
PASS    §4.6 SEQ/RESET hai vùng: 0,41/0,25 khi cùng hướng; 0,09/0,25 khi ngược hướng · 0.0 s
PASS    §4.6 SEQ cập nhật theo tiền tố = cộng trực tiếp trên mô hình giả có trạng thái nền ∅ và EOS; tổng xác suất mọi chuỗi bằng 1 (FP64 ≤ 1e-10) · 0.0 s
PASS    §4.7 Qwen tí hon: số ô, thứ tự raster sau hoàn nguyên cửa sổ, hidden = đầu vào LM head, đầu tắt trùng ID, gỡ sạch hook · 7.3 s
PASS    §4.7 Qwen tí hon: có phần dư, sinh dùng cache = tính lại đầy đủ từng bước, repetition penalty chạy sau phần dư đúng một lần · 2.4 s
PASS    §4.7 Qwen tí hon: chạy trọn hàm probe B1 với trace tự tạo; trace lệch một ID, lệch lưới hay đổi repetition penalty thì dừng · 2.3 s
PASS    §4.7 Qwen tí hon: học được bằng cùng hàm train/extract, trọng số nền không đổi · 2.4 s
[selftest] {'PASS': 26, 'FAIL': 0, 'BLOCKED': 0}
```

## 4. Đường B trên dữ liệu giả

Dữ liệu giả dùng lr 0,02 và 40 epoch, khác cấu hình thật, vì mục đích là xem đường ống có phân biệt được `VIS` với `XY` và `SHUFFLE` hay không. **Các số dưới đây không nói gì về Qwen.**

```
DỮ LIỆU GIẢ: chỉ kiểm bộ đếm
nhóm                       n             BASE               XY              VIS          SHUFFLE   VIS−XY [KTC95]        VIS−SHUFFLE [KTC95]
L                         50             0.00             2.00           100.00             0.00   +98.00 [+94.00; +100.00]   +100.00 [+100.00; +100.00]
S                         25             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
H                         17             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
fold 0                    10             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
fold 1                    10             0.00            10.00           100.00             0.00   +90.00 [+70.00; +100.00]   +100.00 [+100.00; +100.00]
fold 2                    10             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
fold 3                    10             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
fold 4                    10             0.00             0.00           100.00             0.00   +100.00 [+100.00; +100.00]   +100.00 [+100.00; +100.00]
Trên L (%): BASE: g=10.0 d=16.0 pair=0.0 dao=0.0 ngoai=74.0 doi_cau=0.0 doi_loai=0.0 · XY: g=14.0 d=14.0 pair=2.0 dao=6.0 ngoai=56.0 doi_cau=80.0 doi_loai=0.0 · VIS: g=100.0 d=100.0 pair=100.0 dao=0.0 ngoai=0.0 doi_cau=100.0 doi_loai=0.0 · SHUFFLE: g=10.0 d=12.0 pair=0.0 dao=2.0 ngoai=64.0 doi_cau=100.0 doi_loai=0.0
ĐỌC: REVIEW_PLANNER cận dưới VIS−XY > 0 và VIS > SHUFFLE
mã thoát 0
```

## 5. Kiểm đường dữ liệu thật, không nạp mô hình

```
câu nền L: 142 cặp duy nhất, 142 cặp đã có điểm cũ, 0 không có toạ độ
BASE trên L (điểm cũ, điểm trong hộp thuần): trúng G 123/142 · trúng D 2/142 · ngoài cả hai 17 · PairHit 0
ô mỗi hộp, trung vị: G trên P 22.0 · G trên L 24.0 · D trên L 24.5 · tỉ lệ ô G/toàn màn trung vị 0.0174
tokenizer 151643 · câu chuẩn P gồm EOS: tổng 6391 token, trung vị 10.0, dài nhất 40 · mã hoá riêng = mã hoá trong template 610/610
ô mỗi ảnh: trung vị 1272.0, lớn nhất 1272 · cache dự kiến 66 MiB (H = Hv = 2048, FP32)
token câu nền L: trung vị 9.0
```

Câu nền trùng câu chuẩn (không kể hoa thường, dấu chấm cuối): 141/610 trên P, 37/142 trên L. SFT-cont đã học trên chính 1.000 câu nhắc này, nên chỉ được gọi là ngoài fold của đầu mới.

## 6. Quyết định khi cài, cần người phân tích biết

1. **Khối Python §2 chép từ ảnh chụp**, vì tôi chỉ nhận được ảnh. Ảnh đủ khối, và cả 10 dấu kiểm khớp nên coi là đúng nguyên văn về mặt kết quả.
2. **CE học trên logits thô** `LM_head(h + delta_h)`, chưa qua repetition penalty. Khi sinh, repetition penalty 1,05 áp sau phần dư, một lần.
3. **Câu chuẩn được `strip()`** rồi nối `<|im_end|>`, giống dữ liệu SFT; ký tự xuống dòng sau đó không phải nhãn. 62/1.000 câu gốc có khoảng trắng thừa.
4. **Khi sinh:** logits nền FP16 giữ nguyên rồi cộng phần dư tính FP32, để đầu tắt trùng tuyệt đối với trace cũ. **Khi học:** cả hai phần tính FP32. Hai cách lệch nhau cỡ sai số FP16.
5. **`BASE` dùng lại câu của trace RW1** sau khi probe xác nhận trùng ID trên 9 khoá, không sinh lại đủ 142 câu.
6. **Điểm UGround cũ** chỉ dùng lại khi gọi lại 20 cặp và trùng cả 20; lệch một cặp thì chấm mới toàn bộ.
7. **Probe kiểm thứ tự ô** trên mô hình thật là phần tôi thêm. Bản đầu sai và đã thay, xem mục 1b.
8. **Đo thêm ngoài ACTION:** CE teacher forcing trên L giữ lại (nền, G, D, SHUFFLE), tính sau khi chốt trọng số, không dùng để chọn gì. Bảng tổng kết có thêm nhóm "hint G".
9. **Loại thao tác** của câu lấy từ `canon_action(strict_back=True)` trong `harness/metric_exec.py`.
10. Trước khi đọc tới lệnh cấm git, tôi đã chạy `git status` và `git ls-files` một lần, chỉ đọc. Sau đó không chạy `git` hay `gh`. Không sửa tệp nào trong REPO; hai tệp zip ảnh chụp ở gốc REPO xoá theo yêu cầu của người dùng.

Liên hệ các hướng đã dừng: PATA-C1, FGRB và TAGE cũng đưa vị trí vào câu và không cho kết quả. Z1 khác ở chỗ cộng phần dư ngay trước LM head, học CE toàn câu theo vùng, và đo bằng cặp can thiệp G/D có nhánh `XY` với `SHUFFLE` để so.

## 7. Lệnh đã chạy ở B

Một notebook Kaggle riêng tư, dựng bằng `kaggle_b/make_nb.py`, dùng dataset riêng tư 27 tệp (47 MiB) và dataset riêng tư đã có `sa3-mau-train-v3`. Hai mô hình tải từ Hugging Face trong kernel, khoá theo revision; sáu tệp của Qwen so hash với bản trên máy.

```
z1.py pilot --stage probe   --approved-probe ...           # B1
z1.py pilot --stage extract --approved-b ...               # trích trên P
z1.py pilot --stage train   --approved-b --resume ...      # B2: 5 fold × VIS, XY
z1.py pilot --stage gen     --approved-b --resume --shard i/2 ...   # B2: 852 câu
z1.py score --approved-score --shard i/2 ...               # B3: UGround
z1.py summarize --repo REPO --run WORK/z1_b
```

## 8. Cần người dùng quyết

1. **Dừng Z1 hay thử tiếp.** Theo quy tắc của ACTION, kết quả này không mở bước bộ chọn đích (§6).
2. Nếu muốn thử tiếp thì phải là một ACTION mới, có duyệt riêng. Hai điểm lượt này để lại: chỉ học với G không buộc câu nghe theo vùng, và `XY` ở lr 3e-4 gần như không học nên chưa phải nhánh so sánh tốt.
3. **Có ghi Z1 (và RW1) vào `report/HUONG_DA_THU.md` không.** ACTION cấm sửa repo nên tôi chưa ghi.

## Phụ lục A. SHA-256 của mã

```
62934dad1a37a9e8559bd395e4b0ade1703cd007ac7f49129d8f351e618e4dea  reference_z1.py
af00e5afa51e0ef61da6a98a9e8fc04483c1786c297db00f54f92241a4444dc5  z1.py
74ac2a7d044fcdfc80684268f6c3fdd1b92e576b4ab70746663f7a511cb2d8cd  z1_data.py
061d31ea012c6615e3a90cfe17dedeb629b343a175287ee63301c9aaa403e862  z1_model.py
d0fafd4071cf45c5285e8c9cc2e4c01fa5b6075960d0d003ec11a0a15937eb49  z1_qwen.py
5a4636f22caaa551e6a726f02bb49a79ba73f23097c6bfae4f8ccb577a005298  z1_score.py
ff4bb6881aa47ebf92660f4fbc193ddaa07c4be7a9583f8563ba630f8f302a6b  z1_sum.py
d2819a6b3f730b5a6d5d5874a802640e326f1510adf95dcf24541ab095ee873d  z1_fake.py
d1dac34d9d0e8cc62992cedd3e58e5f9823984a1b33d8f5930a70352b3d88be1  z1_test.py
8efbd48be109f4d4236873d798082e52d47a57b119a9fc1cacb9b94526c14196  kiem_that.py
517cd39491f7fc149831093840e0213b1092b3512a2fb5aee1e1b37a82f4dd81  kaggle_b/make_nb.py
1d6f7aded907de3243c5e54c136b50cb920a58de7908848b2e100e4113c40871  chan_doan_raster.py
41b6af40861920e47c2ad4fe889e65aeab64befa8682d5058a96cb494d7d6e91  kiem_raster_that.py
052ae51d6712870c7bfaee11466da465319f0cb39d59edd82825dab0a4f3cbbb  doc_lap_b.py
```

## Phụ lục B. Mã nguyên văn

### reference_z1.py

````python
from pathlib import Path
from collections import Counter
import sys, hashlib
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(root/'_scripts/rw1_2712'))
import rw1_data as d
x=d.load_all(root); T,K,E=x['T'],x['K'],x['E']
tr,ht=d.read(root/'runs/rw1/probe_v1/trace_greedy.jsonl')
assert set(tr)==set(T) and len(T)==1000 and len(K)==622
assert all(r['mode']=='greedy' and r['text']==x['M'][k]['greedy'] for k,r in tr.items())
assert {k for k,r in tr.items() if r.get('hong') is not None}=={(638,0)}
print('trace sha256',ht)
def cells(k,b):
    t,h,m=tr[k]['grid']; assert t==1 and h%2==m%2==0
    h//=2; m//=2; W,H=T[k]['w'],T[k]['h']
    if not d.box_ok(b,W,H):return set()
    a,c,e,f=b
    return {(i,j) for i in range(m) for j in range(h) if i*W<e*m and (i+1)*W>a*m and j*H<f*h and (j+1)*H>c*h}
A={k:cells(k,e['box']) for k,e in E.items() if cells(k,e['box'])}
P={k for k in A if T[k]['action']['action_type']=='click' and tr[k]['hong'] is None}
C={k for k,g in A.items() if (b:=cells(k,E[k].get('box_neg'))) and g.isdisjoint(b) and E[k]['role']==E[k]['role_neg']}
J={k for k in C if T[k]['action']['action_type']=='click' and E[k]['area_share']<.5 and E[k]['area_share_neg']<.5 and (d.words(T[k]['target_instruction'])+[''])[0] in d.OPEN}
name=lambda s:' '.join(d.words(s)); bad={'','no name'}
D={k for k in J if name(E[k]['name']) not in bad and name(E[k]['name_neg']) not in bad and name(E[k]['name'])!=name(E[k]['name_neg'])}
terms=d.make_terms(3,'the and for from with that this are you your button icon screen top bottom right left center corner menu tap click select press option page located'.split(),'')
L={k for k in D if (u:=d.only(E[k],terms)) and set(u[0])&set(terms(T[k]['target_instruction'])) and not set(u[1])&set(terms(T[k]['target_instruction']))}
assert L<=P
area=lambda b:(b[2]-b[0])*(b[3]-b[1])
S={k for k in L if .5<=area(E[k]['box'])/area(E[k]['box_neg'])<=2}
def hint(k):
    t=set(terms(T[k]['goal']));a,b=[len(set(terms(E[k][f]))&t) for f in ('name','name_neg')]
    return (a>b)-(a<b)
H={k for k in L if hint(k)<=0};fo=d.folds(T)
def sig(s):return hashlib.sha256(''.join(f'{i}:{j}\n' for i,j in sorted(s)).encode('ascii')).hexdigest()
for n,s in [('T',T),('A',A),('P',P),('C',C),('J',J),('D',D),('L',L),('S',S),('H',H)]:
    print(n,len(s),len({T[k]['package'] for k in s}),[sum(fo[T[k]['package']]==i for k in s) for i in range(5)],sig(s))
print(Counter(map(hint,L)))
````

### z1.py

````python
# -*- coding: utf-8 -*-
"""Z1-2712-v1 · CLI. Không đối số thì chỉ in trợ giúp; không lệnh nào tự nối sang pha kế.

  audit      --repo R --out O                       đối chiếu §2 (thư viện chuẩn)
  selftest   --device cpu [--repo R]                kiểm thử §4
  pilot      --fixture --device cpu --out O         đường B trên dữ liệu giả
  pilot      --stage probe|extract|train|gen ...    đường B thật, cần cờ --approved-probe hoặc --approved-b
  score      ... --approved-score                   gọi UGround trên cặp (ảnh, câu) duy nhất
  summarize  [--fixture] --run O                    PairHit, KTC, trạng thái
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import z1_data as D
from z1_data import Stop


def a_audit(a):
    out = D.outside(a.out, a.repo)
    rows, xuat, _ = D.audit(a.repo)
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(xuat, ensure_ascii=False, indent=1), encoding="utf-8")
    for t, e, r, st in rows:
        print(f"{st:14} {t}: {r}" + ("" if st == "PASS" else f" · kỳ vọng {e}"))
    n = sum(r[3] != "PASS" for r in rows)
    print(f"[audit] {len(rows) - n}/{len(rows)} PASS · {out / 'audit.json'}")
    if n:
        raise Stop("DATA_MISMATCH: chỉ được chạy tiếp fixture, không chạy B")


def that(repo):
    """Tác vụ thật từ REPO; cấu trúc giống z1_fake.fixture()."""
    rows, xuat, x = D.audit(repo)
    if any(r[3] != "PASS" for r in rows):
        raise Stop("DATA_MISMATCH: không chạy B")
    T, E, tr, s, L = x["T"], x["E"], x["tr"], x["s"], sorted(x["s"]["L"])
    P = sorted(s["P"])
    t = dict(P=P, giu=set(L), splits=x["splits"], pkg=x["pkg"], view={k: dict(image=T[k]["image"], goal=T[k]["goal"], history=list(T[k].get("history") or [])) for k in P},
             grid={k: tr[k]["grid"] for k in P}, G={k: x["info"]["G"][k] for k in P}, D={k: x["info"]["N"][k] for k in L},
             gold={k: T[k]["target_instruction"].strip() for k in P}, base={k: tr[k]["text"] for k in P}, base_ids={k: tr[k]["ids"] for k in P},
             pos={k: tr[k]["pos"] for k in P}, box={k: (E[k]["box"], E[k]["box_neg"]) for k in L}, wh={k: (T[k]["w"], T[k]["h"]) for k in P}, Q=x["Q"],
             nhom=dict(L=L, S=sorted(s["S"]), H=sorted(s["H"]), **{f"fold {f}": he for f, (_, he) in enumerate(x["splits"])},
                       **{"hint G": [k for k in L if x["info"]["hint"][k] > 0], "nền không đạt Exec cũ": [k for k in L if not x["ex"][k]]}))
    return t, xuat["dau_kiem"], xuat["hash_vao"]


def a_pilot(a):
    import torch
    import z1_model as M
    torch.manual_seed(D.SEED)
    out = Path(a.out)
    if a.fixture:
        import z1_fake
        R, task = z1_fake.fixture()
        cfg = dict(M.CFG, lr=.02, epoch=40)                            # riêng cho dữ liệu giả
        ver, tap, gd = dict(fixture=True, torch=torch.__version__), {}, ["extract", "train", "gen"]
    else:
        co = a.approved_probe if a.stage == "probe" else a.approved_b
        if not co:
            raise Stop("CHƯA DUYỆT: nạp nền thật cần người dùng duyệt rồi mới thêm " + ("--approved-probe" if a.stage == "probe" else "--approved-b"))
        for n in ("repo", "data", "processor", "merged", "stage"):
            if not getattr(a, n):
                raise Stop(f"thiếu --{n}")
        D.outside(out, a.repo)
        import z1_qwen as Q
        task, tap, vao = that(a.repo)
        R, ver = Q.load_qwen(a, {task["view"][k]["image"] for k in task["P"]})
        cfg, gd = dict(M.CFG), [a.stage]
        ver["vao"] = vao
        if a.stage == "probe":
            Q.probe(R, task, lambda R: M.Head(R.W.shape[1], R.W.shape[1], "VIS").to(R.dev))
            print("[xong] probe đạt; dừng ở đây", flush=True)
            return
    sp = [[[list(k) for k in s] for s in f] for f in task["splits"]]
    ms = M.manifest(out, dict(ma="Z1-2712-v1", cfg=cfg, tap=tap, splits=sp, code=M.code_sha(), **ver), a.resume)
    print("[cấu hình] " + json.dumps(dict(cfg=cfg, stage=gd, device=a.device, P=len(task["P"]), L=len(task["giu"]))), flush=True)
    cp = out / "cache.pt"
    if "extract" in gd:
        if cp.exists():
            raise Stop(f"ĐÃ CÓ {cp}")
        torch.save(dict(manifest=ms, x=M.extract(R, task)), cp)
        print(f"[trích] {cp.stat().st_size / 2**20:.1f} MiB", flush=True)
    c = torch.load(cp, map_location="cpu", weights_only=True)
    if c["manifest"] != ms or set(c["x"]) != set(task["P"]):
        raise Stop("CACHE của lượt khác")
    if "train" in gd:
        M.train_all(R, c["x"], task, cfg, out, ms, a.device)
    if "gen" in gd:
        i, n = (int(v) for v in a.shard.split("/"))
        print("[sinh] cũ, mới =", M.gen_all(R, c["x"], task, cfg, out, ms, a.device, (i, n)), flush=True)
    if a.device.startswith("cuda"):
        print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)


def gom(run, fixture, repo):
    import z1_model as M
    if fixture:
        import z1_fake
        R, task = z1_fake.fixture()
    else:
        R, (task, *_) = None, that(repo)
    if not (Path(run) / "train.json").exists():
        raise Stop("INCOMPLETE: chưa có train.json")
    tj = json.loads((Path(run) / "train.json").read_text(encoding="utf-8"))
    ms = M.sha(Path(run) / "manifest.json")
    for f in range(D.NFOLD):
        for w in ("VIS", "XY"):
            if tj.get(f"{w}_{f}", {}).get("manifest") != ms:
                raise Stop(f"INCOMPLETE: {w}_{f} không thuộc manifest này")
    rows = M.read_gen(run, tj, task)
    return R, task, tj, rows, {k: r["text"] for k, r in rows.items()}


def a_score(a):
    if not a.approved_score:
        raise Stop("CHƯA DUYỆT: gọi UGround cần người dùng duyệt rồi mới thêm --approved-score")
    from PIL import Image
    import z1_score as C
    _, task, _, _, gen = gom(a.run, False, a.repo)
    L = task["nhom"]["L"]
    if len(gen) != 6 * len(L):
        raise Stop(f"INCOMPLETE: {len(gen)}/{6 * len(L)} câu")
    viec = C.cap(gen, task["base"], L)
    old = C.cu(task["Q"], set(viec))
    i, n = (int(v) for v in a.shard.split("/"))
    print(f"[chấm] cặp duy nhất {len(viec)} · có điểm cũ {len(old)} · phải gọi mới {len(viec) - len(old)}", flush=True)
    if a.count_only:
        return
    C.cham(C.uground(a.repo, a.uground), lambda k: Image.open(Path(a.data) / task["view"][k]["image"]).convert("RGB"), task["wh"], viec[i::n], old,
           Path(a.run) / f"diem_{i}of{n}.jsonl")


def a_sum(a):
    import z1_score as C
    import z1_sum as S
    R, task, tj, rows, gen = gom(a.run, a.fixture, a.repo)
    L = task["nhom"]["L"]
    if a.fixture:
        import z1_fake
        pts = {(k, s): z1_fake.fake_point(R, task["view"][k]["image"], s) for k, s in C.cap(gen, task["base"], L)}
        loai = lambda s: s.split()[0]
    else:
        pts = C.doc_diem(a.run)
        sys.path.insert(0, str(Path(a.repo) / "harness"))
        from metric_exec import canon_action
        loai = lambda s: canon_action(s, strict_back=True)
    r = S.report(S.table(L, gen, task["base"], pts, task["box"], loai), task["nhom"], task["pkg"], a.boot)
    r["trao_khong_doi_vector"] = sum(v["lech_trao"] == 0 for (n, _, _), v in rows.items() if n == "SHUFFLE")
    r["het_do_dai"] = {n: sum(v["het"] != "eos" for (m, _, _), v in rows.items() if m == n) for n in S.ARMS}
    r["hoc"] = {k: {f: v[f] for f in ("buoc", "n_hoc", "tham_so", "tham_so_nhan_gradient", "ce_tf_giu_lai", "sha")} |
                dict(loss=[v["log"][0]["loss"], v["log"][-1]["loss"]], ti_le_dh=v["log"][-1]["dh"] / v["log"][-1]["h"]) for k, v in tj.items()}
    (Path(a.run) / "tong_ket.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DỮ LIỆU GIẢ: chỉ kiểm bộ đếm" if a.fixture else "TRAIN-v3, ngoài fold của đầu mới; vùng bị ÉP, không phải kết quả tự chọn vùng")
    print(f"{'nhóm':24}{'n':>4} " + " ".join(f"{x:>16}" for x in ("BASE", "XY", "VIS", "SHUFFLE")) + "   VIS−XY [KTC95]        VIS−SHUFFLE [KTC95]")
    for n in task["nhom"]:
        if n in r:
            o = r[n]
            print(f"{n:24}{o['n']:>4} " + " ".join(f"{o['nhanh'][x]['pair']:>16.2f}" for x in ("BASE", "XY", "VIS", "SHUFFLE")) +
                  f"   {o['VIS-XY'][0]:+.2f} [{o['VIS-XY'][1]:+.2f}; {o['VIS-XY'][2]:+.2f}]   {o['VIS-SHUFFLE'][0]:+.2f} [{o['VIS-SHUFFLE'][1]:+.2f}; {o['VIS-SHUFFLE'][2]:+.2f}]")
    print("Trên L (%): " + " · ".join(f"{x}: " + " ".join(f"{f}={r['L']['nhanh'][x][f]:.1f}" for f in S.LOP) for x in ("BASE", "XY", "VIS", "SHUFFLE")))
    print("ĐỌC:", *r["doc_ket_qua"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lenh", nargs="?", choices=["audit", "selftest", "pilot", "score", "summarize"])
    for n in ("repo", "out", "run", "data", "processor", "merged", "adapter", "uground"):
        p.add_argument(f"--{n}")
    p.add_argument("--stage", choices=["probe", "extract", "train", "gen"])
    p.add_argument("--device", default="cpu")
    p.add_argument("--shard", default="0/1")
    p.add_argument("--boot", type=int, default=10000)
    for n in ("fixture", "resume", "approved-probe", "approved-b", "approved-score", "count-only"):
        p.add_argument(f"--{n}", action="store_true")
    a = p.parse_args()
    if a.lenh is None:
        return p.print_help()
    if a.lenh == "selftest":
        import z1_test
        return z1_test.main(a.repo)
    can = {"audit": ("repo", "out"), "pilot": ("out",), "score": ("repo", "data", "run", "uground"), "summarize": ("run",)}[a.lenh]
    if a.lenh == "summarize" and not a.fixture:
        can += ("repo",)
    for n in can:
        if not getattr(a, n) and not (a.lenh == "score" and a.count_only and n in ("data", "uground")):
            raise Stop(f"thiếu --{n}")
    {"audit": a_audit, "pilot": a_pilot, "score": a_score, "summarize": a_sum}[a.lenh](a)


if __name__ == "__main__":
    main()
````

### z1_data.py

````python
# -*- coding: utf-8 -*-
"""Z1 · dữ liệu, ánh xạ ô, chia fold, audit §2. Chỉ thư viện chuẩn + rw1_data.py (chỉ đọc) trong REPO.

Cài lại độc lập với reference_z1.py: ô ảnh tính bằng số hữu tỉ và làm tròn, không quét từng ô.
"""
import hashlib, json, math, sys
from collections import Counter, OrderedDict
from fractions import Fraction
from pathlib import Path

TRACE = "runs/rw1/probe_v1/trace_greedy.jsonl"
SHA = dict(
    trace="52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5",
    T="87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f",
    A="0235c831dc2fcdaa47f00177bcbbbc673bda391a590d501a3f947cba993089a4",
    P="36c1a37ba6566913f01c0324521e9a05709ece03faf6f4437e7b39c169d54ff6",
    C="99a4a56e227247ebbc5044c91ecf522882f9b15c6027ae158c19a35f98ccf31c",
    J="01d8b715f85a0c5354b53ae47b70f246e5fe90103f1c26bd1d7187d8d59eaead",
    D="4b642ea32831bda89a48b160a28a90d13ba22bdff4ffaf967008e613e5c22121",
    L="5ecf9679c3cc90704cf6da68f1e880decd2f1ff86f44fade1d7e31b160ef02fd",
    S="79059be7814379509fc84132906583a9cbeb41b861dc5fed54d7e44b0af2f835",
    H="8a11592e6a3311673728843d00e729cce82806b8b0f466a96f763d8a03c50636")
WANT = OrderedDict(                                                    # tập: (bước, package, theo fold)
    T=(1000, 369, [174, 216, 233, 202, 175]), A=(617, 261, [105, 141, 136, 131, 104]), P=(610, 260, [104, 140, 134, 129, 103]),
    C=(366, 181, [60, 82, 85, 82, 57]), J=(338, 171, [54, 76, 80, 75, 53]), D=(199, 124, [31, 37, 55, 48, 28]),
    L=(142, 97, [23, 25, 40, 33, 21]), S=(108, 73, [22, 19, 26, 24, 17]), H=(59, 46, [9, 11, 16, 15, 8]))
TRAIN_N, HELD_N = [506, 470, 476, 481, 507], [23, 25, 40, 33, 21]
STOP_WORDS = ("the and for from with that this are you your button icon screen top bottom right left center corner menu tap click select "
              "press option page located").split()
SEED, NFOLD = 101, 5


class Stop(SystemExit):
    """Dừng có lý do."""


def rw1(repo):
    """Nạp rw1_data.py của REPO (chỉ đọc)."""
    p = str(Path(repo).resolve() / "_scripts/rw1_2712")
    if p not in sys.path:
        sys.path.insert(0, p)
    import rw1_data
    if Path(rw1_data.__file__).resolve().parent != Path(p):
        raise Stop(f"rw1_data.py nạp sai chỗ: {rw1_data.__file__}")
    return rw1_data


def outside(path, repo):
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


def sig(keys):
    return hashlib.sha256("".join(f"{i}:{j}\n" for i, j in sorted(keys)).encode("ascii")).hexdigest()


def fold_of(packages):
    """Sắp package theo SHA-256('101:<package>'), đánh số từ 0, lấy i mod 5."""
    o = sorted(set(packages), key=lambda p: hashlib.sha256(f"{SEED}:{p}".encode("utf-8")).hexdigest())
    return {p: i % NFOLD for i, p in enumerate(o)}


def box_ok(b, w, h):
    try:
        x1, y1, x2, y2 = (float(v) for v in b)
    except (TypeError, ValueError):
        return False
    return 0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h


def cells(grid, box, w, h):
    """Chỉ số ô phẳng j·(gw/2)+i của các ô GIAO phần trong của hộp, trên lưới sau gộp 2×2. Hộp hỏng ⇒ danh sách rỗng."""
    t, gh, gw = (int(v) for v in grid)
    if t != 1 or gh % 2 or gw % 2:
        raise Stop(f"LƯỚI SAI {grid}")
    if not box_ok(box, w, h):
        return []
    nx, ny = gw // 2, gh // 2
    x1, y1, x2, y2 = (Fraction(v) for v in box)
    i0, i1 = math.floor(x1 * nx / w), math.ceil(x2 * nx / w)
    j0, j1 = math.floor(y1 * ny / h), math.ceil(y2 * ny / h)
    return [j * nx + i for j in range(j0, j1) for i in range(i0, i1)]


def in_box(pt, b):
    """Điểm trong hộp thuần, tính cả đường biên."""
    return pt is not None and b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3]


def shuffle_perm(k, n):
    """Hoán vị SHUFFLE: chỉ số ô sắp theo SHA-256 của '101:episode:step:z'."""
    return sorted(range(n), key=lambda z: hashlib.sha256(f"{SEED}:{k[0]}:{k[1]}:{z}".encode("ascii")).hexdigest())


def load(repo, trace=None, trace_sha=SHA["trace"]):
    """Đọc TRAIN-v3, câu/điểm cũ, descriptor chạm TRAIN và trace RW1. Lệch hash, trùng hay thiếu khoá thì dừng."""
    d = rw1(repo)
    x = d.load_all(Path(repo))
    tr, h = d.read(trace or Path(repo) / TRACE, want=trace_sha)
    if set(tr) != set(x["T"]):
        raise Stop(f"MẤT TRACE hoặc thừa khoá: {len(set(x['T']) ^ set(tr))} khoá lệch")
    for k, r in tr.items():
        if r["mode"] != "greedy" or r["text"] != x["M"][k]["greedy"]:
            raise Stop(f"TRACE LỆCH câu đã lưu tại {k}")
    x.update(tr=tr, trace_sha=h, d=d)
    return x


def sets(x):
    """Chín tập của §2 và lý do loại (theo khoá)."""
    T, E, tr, d = x["T"], x["E"], x["tr"], x["d"]
    words = d.words
    G = {k: cells(tr[k]["grid"], e["box"], T[k]["w"], T[k]["h"]) for k, e in E.items()}
    N = {k: cells(tr[k]["grid"], e.get("box_neg"), T[k]["w"], T[k]["h"]) for k, e in E.items()}
    ly = {}
    A, P, C, J, D, L, S, H, hint = set(), set(), set(), set(), set(), set(), set(), set(), {}
    stop = set(STOP_WORDS)
    tm = lambda s: [w for w in words(s) if len(w) >= 3 and w not in stop]
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    for k, r in T.items():
        loai = r["action"]["action_type"]
        if k not in E:
            ly[k] = "không phải bước chạm" if k not in x["K"] else "chạm, không có descriptor"
            continue
        if not G[k]:
            ly[k] = "hộp G hỏng"
            continue
        A.add(k)
        e, gold = E[k], r["target_instruction"]
        if loai == "click" and tr[k].get("hong") is None:
            P.add(k)
        else:
            ly[k] = "chạm giữ" if loai != "click" else "NaN nền FP16"
        if not (N[k] and not set(G[k]) & set(N[k]) and e["role"] == e["role_neg"]):
            continue
        C.add(k)
        if not (loai == "click" and e["area_share"] < .5 and e["area_share_neg"] < .5 and words(gold)[:1] and words(gold)[0] in d.OPEN):
            continue
        J.add(k)
        g, n = " ".join(words(e["name"])), " ".join(words(e["name_neg"]))
        if g in ("", "no name") or n in ("", "no name") or g == n:
            continue
        D.add(k)
        tg, tn, c = set(tm(e["name"])), set(tm(e["name_neg"])), set(tm(gold))
        if not (tg - tn and tn - tg and (tg - tn) & c and not (tn - tg) & c):
            continue
        L.add(k)
        if .5 <= area(e["box"]) / area(e["box_neg"]) <= 2:
            S.add(k)
        goal = set(tm(r["goal"]))
        a, b = len(tg & goal), len(tn & goal)
        hint[k] = (a > b) - (a < b)
        if hint[k] <= 0:
            H.add(k)
    return dict(T=set(T), A=A, P=P, C=C, J=J, D=D, L=L, S=S, H=H), dict(G=G, N=N, ly=ly, hint=hint)


def splits(s, fo, pkg):
    """[(khoá học, khoá giữ lại L)] cho từng fold, kiểm không trùng package/episode/khoá."""
    out = []
    for f in range(NFOLD):
        tr = sorted(k for k in s["P"] if fo[pkg[k]] != f)
        he = sorted(k for k in s["L"] if fo[pkg[k]] == f)
        for ten, a, b in (("khoá", set(tr), set(he)), ("episode", {k[0] for k in tr}, {k[0] for k in he}),
                          ("package", {pkg[k] for k in tr}, {pkg[k] for k in he})):
            if a & b:
                raise Stop(f"RÒ {ten} giữa học và giữ lại ở fold {f}")
        out.append((tr, he))
    if sorted(k for _, he in out for k in he) != sorted(s["L"]):
        raise Stop("L không phủ đúng một lần qua các fold")
    return out


def audit(repo, trace=None, trace_sha=SHA["trace"]):
    """→ (dòng kiểm, dict xuất, dữ liệu). Không in hay xuất văn bản của bản ghi."""
    x = load(repo, trace, trace_sha)
    s, info = sets(x)
    pkg = {k: r["package"] for k, r in x["T"].items()}
    fo = fold_of(pkg.values())
    rows = []

    def row(ten, exp, act):
        rows.append((ten, exp, act, "PASS" if exp == act else "DATA_MISMATCH"))
    row("trace sha256", SHA["trace"], x["trace_sha"])
    for n, w in WANT.items():
        c = Counter(fo[pkg[k]] for k in s[n])
        row(f"{n} bước/package/fold", w, (len(s[n]), len({pkg[k] for k in s[n]}), [c[i] for i in range(NFOLD)]))
        row(f"{n} dấu kiểm", SHA[n], sig(s[n]))
    row("hint trên L (G, hoà, D)", (83, 53, 6), tuple(Counter(info["hint"].values())[v] for v in (1, 0, -1)))
    row("khoá NaN nền", [(638, 0)], sorted(k for k, r in x["tr"].items() if r.get("hong") is not None))
    row("L ⊆ P", True, s["L"] <= s["P"])
    sp = splits(s, fo, pkg)
    row("học từ P còn lại", TRAIN_N, [len(a) for a, _ in sp])
    row("đo cặp L giữ lại", HELD_N, [len(b) for _, b in sp])
    ex = {k: x["d"].exec_of(x["Q"][0][k]) for k in x["K"]}
    row("bước không đạt Exec cũ trong P / L", (232, 34), (sum(not ex[k] for k in s["P"]), sum(not ex[k] for k in s["L"])))
    trong = sum(in_box((x["T"][k]["action"].get("x"), x["T"][k]["action"].get("y")), x["E"][k]["box"]) for k in s["P"]) \
        if all("x" in x["T"][k]["action"] for k in s["P"]) else sum(in_box(x["Q"][0][k]["gold_xy"], x["E"][k]["box"]) for k in s["P"])
    row("click trong P có điểm ghi nhận nằm trong G", 610, trong)
    row("G và D rời nhau theo ô trên L", True, all(not set(info["G"][k]) & set(info["N"][k]) for k in s["L"]))
    lst = lambda ks: [list(k) for k in sorted(ks)]
    out = dict(hash_vao={**x["hs"], TRACE: x["trace_sha"]}, dau_kiem={n: sig(s[n]) for n in WANT}, tap={n: lst(s[n]) for n in WANT},
               fold={str(f): dict(hoc=lst(a), giu_lai=lst(b), package_hoc=len({pkg[k] for k in a}), package_giu=len({pkg[k] for k in b}))
                     for f, (a, b) in enumerate(sp)},
               ly_do_loai_khoi_P=dict(Counter(info["ly"].values())), khoa_loai_khoi_A={f"{k[0]}:{k[1]}": v for k, v in sorted(info["ly"].items())
                                                                                     if v != "không phải bước chạm"},
               kiem=[[a, repr(b), repr(c), t] for a, b, c, t in rows])
    x.update(s=s, info=info, fo=fo, pkg=pkg, splits=sp, ex=ex)
    return rows, out, x
````

### z1_model.py

````python
# -*- coding: utf-8 -*-
"""Z1 · đặc trưng vùng, đầu phần dư hạng 16, huấn luyện CE toàn câu và sinh tự do. Dùng chung cho Qwen thật và mô hình giả.

Giao diện bộ chạy R (không biết G/D, câu chuẩn, tên phần tử hay fold):
  prompt(view) → ctx · grid(ctx) → [1, gh, gw] · vis(ctx) → V[Z, Hv] FP32 thứ tự raster
  teacher(ctx, ids) → h[T, H] FP32, hàng t là hidden sau chuẩn hoá cuối tại vị trí DỰ ĐOÁN ids[t]
  generate(ctx, fn) → ids; fn(h FP32) → delta_h, None là nền; xử lý logits của generation chạy SAU phần dư, một lần
  W[Vocab, H] FP32 · b hoặc None · gold_ids(câu) → ids gồm EOS · text(ids)
"""
import hashlib, json, random, time
from pathlib import Path
import torch
import torch.nn.functional as F
from z1_data import NFOLD, SEED, Stop, shuffle_perm

R16 = 16
CFG = dict(r=R16, seed=SEED, lr=3e-4, wd=.01, batch=16, clip=1.0, epoch=3)
HERE = Path(__file__).resolve().parent


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def code_sha():
    return {p.name: sha(p) for p in sorted(HERE.glob("z1*.py"))}


# ── đặc trưng ────────────────────────────────────────────────────────────────────────
def feats(V, grid):
    """[V_z ; m_z ; a_z] cho mọi ô, thứ tự raster. m_z: trung bình lân cận 3×3 gồm z, chỉ ô trong lưới."""
    _, gh, gw = grid
    ny, nx = gh // 2, gw // 2
    V = V.float()
    if V.shape[0] != ny * nx:
        raise Stop(f"SỐ Ô {V.shape[0]} ≠ {ny}×{nx}")
    if not torch.isfinite(V).all():
        raise Stop("ĐẶC TRƯNG ẢNH NaN/Inf")
    x = V.T.reshape(1, -1, ny, nx)
    m = F.avg_pool2d(x, 3, 1, 1, count_include_pad=False).reshape(V.shape[1], -1).T
    j, i = torch.meshgrid(torch.arange(ny), torch.arange(nx), indexing="ij")
    a = torch.stack([(i.flatten() + .5) / nx, (j.flatten() + .5) / ny], 1).to(V)
    return torch.cat([V, m, a], 1)


def shuffled(f, k):
    """SHUFFLE: hoán vị cặp (V_z, m_z) cùng nhau trên chính ảnh, giữ nguyên a_z."""
    p = torch.tensor(shuffle_perm(k, len(f)), device=f.device)
    return torch.cat([f[p, :-2], f[:, -2:]], 1)


def gop(f, R):
    """mean_{z∈R} − mean_{z trên màn}. Wv tuyến tính nên c_R = Wv·gop. Mặt nạ rỗng thì dừng, không trả NaN."""
    if not R:
        raise Stop("MẶT NẠ RỖNG")
    f = f.double()
    return (f[torch.tensor(sorted(R), device=f.device)].mean(0) - f.mean(0)).float()


# ── đầu phần dư ──────────────────────────────────────────────────────────────────────
class Head(torch.nn.Module):
    def __init__(self, Hv, H, arm, r=R16, seed=SEED):
        super().__init__()
        assert arm in ("VIS", "XY")
        self.arm, self.Hv = arm, Hv
        g = torch.Generator().manual_seed(seed)
        xa = lambda n, m: torch.nn.init.xavier_uniform_(torch.empty(n, m), generator=g)
        self.Wv = torch.nn.Parameter(xa(r, 2 * Hv + 2))
        self.Wh = torch.nn.Parameter(xa(r, H))
        self.U = torch.nn.Parameter(torch.zeros(H, r))

    def forward(self, h, d):
        """h[..., H]; d[2Hv+2] hoặc [..., 2Hv+2] là vector gộp của mặt nạ. → delta_h"""
        if self.arm == "XY":
            d = torch.cat([torch.zeros_like(d[..., :-2]), d[..., -2:]], -1)
        c = d @ self.Wv.T
        return (c * torch.tanh(h @ self.Wh.T)) @ self.U.T


def logits(R, h, dh):
    """LM_head(h + delta_h), bias gốc cộng đúng một lần."""
    return F.linear(h + dh, R.W, R.b)


def ce(lg, y, sent, n):
    """Trung bình theo token hợp lệ của từng câu, rồi trung bình câu."""
    l = F.cross_entropy(lg, y, reduction="none")
    s = torch.zeros(n, device=l.device).index_add(0, sent, l)
    c = torch.zeros(n, device=l.device).index_add(0, sent, torch.ones_like(l))
    return (s / c).mean()


# ── trích đặc trưng ──────────────────────────────────────────────────────────────────
def extract(R, task, log=print):
    """{khoá: h theo tiền tố chuẩn, ids, vector gộp G; khoá L thêm D và hai bản SHUFFLE}. h ở đây chỉ dùng để học, không dùng để sinh."""
    out, t0 = {}, time.time()
    for n, k in enumerate(task["P"], 1):
        ctx = R.prompt(task["view"][k])
        if list(R.grid(ctx)) != list(task["grid"][k]):
            raise Stop(f"LƯỚI LỆCH trace tại {k}: {R.grid(ctx)}")
        f = feats(R.vis(ctx), R.grid(ctx))
        ids = R.gold_ids(task["gold"][k])
        h = R.teacher(ctx, ids)
        if not torch.isfinite(h).all():
            raise Stop(f"HIDDEN NaN/Inf tại {k}")
        o = dict(ids=ids, h=h.cpu(), G=gop(f, task["G"][k]).cpu())
        if k in task["giu"]:
            s = shuffled(f, k)
            o.update(D=gop(f, task["D"][k]).cpu(), sG=gop(s, task["G"][k]).cpu(), sD=gop(s, task["D"][k]).cpu())
        out[k] = o
        if n % 25 == 0 or n == len(task["P"]):
            s = (time.time() - t0) / n
            log(f"  trích {n}/{len(task['P'])} · {s:.2f} s/bước · còn ~{s * (len(task['P']) - n) / 60:.1f} phút", flush=True)
    return out


# ── huấn luyện ───────────────────────────────────────────────────────────────────────
def batch(cache, ks, dev, mat="G"):
    n = [len(cache[k]["ids"]) for k in ks]
    sent = torch.repeat_interleave(torch.arange(len(ks)), torch.tensor(n)).to(dev)
    return (torch.cat([cache[k]["h"] for k in ks]).to(dev), torch.tensor([i for k in ks for i in cache[k]["ids"]], device=dev), sent,
            torch.stack([cache[k][mat] for k in ks]).to(dev))


def train(R, cache, ks, arm, cfg, dev):
    """Học trên đúng danh sách ks với mặt nạ G. Thứ tự xáo và khởi tạo chỉ phụ thuộc seed ⇒ VIS và XY giống nhau."""
    k0 = ks[0]
    hd = Head((len(cache[k0]["G"]) - 2) // 2, cache[k0]["h"].shape[1], arm, cfg["r"], cfg["seed"]).to(dev)
    opt = torch.optim.AdamW(hd.parameters(), lr=cfg["lr"], weight_decay=cfg["wd"])
    rng, log, nhan = random.Random(cfg["seed"]), [], {n: torch.zeros_like(p, dtype=torch.bool) for n, p in hd.named_parameters()}
    for ep in range(cfg["epoch"]):
        o = list(ks)
        rng.shuffle(o)
        for a in range(0, len(o), cfg["batch"]):
            b = o[a:a + cfg["batch"]]
            h, y, s, d = batch(cache, b, dev)
            dh = hd(h, d[s])
            loss = ce(logits(R, h, dh), y, s, len(b))
            if not torch.isfinite(loss):
                raise Stop(f"LOSS NaN/Inf ({arm}, epoch {ep})")
            opt.zero_grad()
            loss.backward()
            for n, p in hd.named_parameters():
                nhan[n] |= p.grad != 0
            gn = {n: float(p.grad.norm()) for n, p in hd.named_parameters()}
            torch.nn.utils.clip_grad_norm_(hd.parameters(), cfg["clip"])
            opt.step()
            log.append(dict(ep=ep, n=len(b), loss=float(loss.detach()), grad=gn, dh=float(dh.detach().norm(dim=1).mean()), h=float(h.norm(dim=1).mean())))
    return hd, dict(buoc=len(log), n_hoc=len(ks), tham_so=sum(p.numel() for p in hd.parameters()),
                    tham_so_nhan_gradient={n: int(v.sum()) for n, v in nhan.items()}, log=log)


@torch.no_grad()
def ce_tf(R, cache, ks, hd, mat, dev):
    """CE của câu chuẩn khi đưa sẵn tiền tố (teacher forcing), chẩn đoán sau khi chốt trọng số; hd None = nền."""
    v = []
    for a in range(0, len(ks), 16):
        b = ks[a:a + 16]
        h, y, s, d = batch(cache, b, dev, mat)
        dh = torch.zeros_like(h) if hd is None else hd(h, d[s])
        v.append(float(ce(logits(R, h, dh), y, s, len(b))) * len(b))
    return sum(v) / len(ks)


# ── ghi/nối tiếp ─────────────────────────────────────────────────────────────────────
def js(o):
    return json.loads(json.dumps(o))


def manifest(out, man, resume):
    """Tạo manifest, hoặc so từng trường với bản đã có. Lệch thì từ chối nối tiếp."""
    p, man = Path(out) / "manifest.json", js(man)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
        return sha(p)
    if not resume:
        raise Stop(f"ĐÃ CÓ {p}: dùng --resume hoặc thư mục khác")
    cu = json.loads(p.read_text(encoding="utf-8"))
    l = [k for k in sorted(set(cu) | set(man)) if cu.get(k) != man.get(k)]
    if l:
        raise Stop(f"MANIFEST LỆCH ở {l}: không nối tiếp")
    return sha(p)


def read_rows(path, kf):
    out = {}
    if not Path(path).exists():
        return out
    raw = Path(path).read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise Stop(f"TỆP DỞ DANG: {path}")
    for l in raw.splitlines():
        r = json.loads(l)
        if kf(r) in out:
            raise Stop(f"KHOÁ TRÙNG {kf(r)} trong {path}")
        out[kf(r)] = r
    return out


def train_all(R, cache, task, cfg, out, ms, dev, log=print):
    ck = Path(out) / "ck"
    ck.mkdir(parents=True, exist_ok=True)
    fp = Path(out) / "train.json"
    if fp.exists():
        raise Stop(f"ĐÃ CÓ {fp}: không học đè")
    tj = {}
    for f, (hoc, giu) in enumerate(task["splits"]):
        if {task["pkg"][k] for k in hoc} & {task["pkg"][k] for k in giu}:
            raise Stop(f"RÒ package ở fold {f}")
        for arm in ("VIS", "XY"):
            t0 = time.time()
            hd, info = train(R, cache, hoc, arm, cfg, dev)
            p = ck / f"{arm}_{f}.pt"
            torch.save(dict(sd={n: v.cpu() for n, v in hd.state_dict().items()}, arm=arm, fold=f, manifest=ms), p)
            info.update(sha=sha(p), manifest=ms, giay=round(time.time() - t0, 1), ce_tf_giu_lai=dict(
                nen=ce_tf(R, cache, giu, None, "G", dev), G=ce_tf(R, cache, giu, hd, "G", dev), D=ce_tf(R, cache, giu, hd, "D", dev),
                **({"SHUFFLE_G": ce_tf(R, cache, giu, hd, "sG", dev)} if arm == "VIS" else {})))
            tj[f"{arm}_{f}"] = info
            log(f"  [{arm} fold {f}] {info['buoc']} bước cập nhật · loss {info['log'][0]['loss']:.3f} → {info['log'][-1]['loss']:.3f} · "
                f"|dh|/|h| {info['log'][-1]['dh'] / info['log'][-1]['h']:.4f} · CE giữ lại nền/G/D "
                f"{info['ce_tf_giu_lai']['nen']:.3f}/{info['ce_tf_giu_lai']['G']:.3f}/{info['ce_tf_giu_lai']['D']:.3f} · {info['giay']} s", flush=True)
    fp.write_text(json.dumps(tj, ensure_ascii=False, indent=1), encoding="utf-8")
    return tj


def load_head(out, arm, f, ms, Hv, H, cfg, dev):
    tj = json.loads((Path(out) / "train.json").read_text(encoding="utf-8"))
    p = Path(out) / "ck" / f"{arm}_{f}.pt"
    if sha(p) != tj[f"{arm}_{f}"]["sha"]:
        raise Stop(f"CHECKPOINT LỆCH HASH: {p.name}")
    c = torch.load(p, map_location="cpu", weights_only=True)
    if (c["arm"], c["fold"], c["manifest"]) != (arm, f, ms):
        raise Stop(f"CHECKPOINT SAI nhánh/fold/manifest: {p.name}")
    hd = Head(Hv, H, arm, cfg["r"], cfg["seed"])
    hd.load_state_dict(c["sd"])
    return hd.to(dev).eval().requires_grad_(False), tj[f"{arm}_{f}"]["sha"]


# ── sinh tự do ───────────────────────────────────────────────────────────────────────
def sinh(R, view, hd, d):
    """Một đường sinh từ đầu. Chỉ thấy view (ảnh, mục tiêu, lịch sử), trọng số đầu và vector gộp của mặt nạ."""
    if hd is None:
        return R.generate(R.prompt(view), None)
    d = d.to(hd.U.device)
    return R.generate(R.prompt(view), lambda h: hd(h, d))


NHANH = (("VIS", "VIS", "G", "D"), ("XY", "XY", "G", "D"), ("SHUFFLE", "VIS", "sG", "sD"))


def gen_all(R, cache, task, cfg, out, ms, dev, shard=(0, 1), log=print):
    fp = Path(out) / f"gen_{shard[0]}of{shard[1]}.jsonl"
    kf = lambda r: (r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"])
    old = read_rows(fp, kf)
    viec = sorted((k, f) for f, (_, giu) in enumerate(task["splits"]) for k in giu)[shard[0]::shard[1]]
    if set(old) - {(a, k, h) for k, _ in viec for a, *_ in NHANH for h in "GD"}:
        raise Stop("KHOÁ LẠ trong tệp sinh")
    hs, n, moi, t0 = {}, 0, 0, time.time()
    with open(fp, "a", encoding="utf-8") as fo:
        for k, f in viec:
            for ten, w, g, d in NHANH:
                if (w, f) not in hs:
                    hs[w, f] = load_head(out, w, f, ms, (len(cache[k]["G"]) - 2) // 2, cache[k]["h"].shape[1], cfg, dev)
                hd, cs = hs[w, f]
                for h, m in (("G", g), ("D", d)):
                    if (ten, k, h) in old:
                        if old[ten, k, h]["ck"] != cs:
                            raise Stop(f"CÂU CŨ sinh từ checkpoint khác: {ten} {k}")
                        continue
                    ids = sinh(R, task["view"][k], hd, cache[k][m])
                    fo.write(json.dumps(dict(episode_id=k[0], step_id=k[1], nhanh=ten, huong=h, fold=f, ck=cs, ids=ids, text=R.text(ids),
                                             het="eos" if ids and ids[-1] in R.eos else "độ dài",
                                             lech_trao=float((cache[k][m] - cache[k][h]).norm() / cache[k][h].norm())), ensure_ascii=False) + "\n")
                    fo.flush()
                    moi += 1
            n += 1
            if n % 5 == 0 or n == len(viec):
                s = (time.time() - t0) / n
                log(f"  sinh {n}/{len(viec)} khoá · {s:.1f} s/khoá · còn ~{s * (len(viec) - n) / 60:.1f} phút", flush=True)
    return len(old), moi


def read_gen(out, tj, task):
    """Gộp các shard; câu phải đến từ đúng checkpoint của fold giữ lại khoá đó."""
    f_of = {k: f for f, (_, giu) in enumerate(task["splits"]) for k in giu}
    g = {}
    for p in sorted(Path(out).glob("gen_*of*.jsonl")):
        for kk, r in read_rows(p, lambda r: (r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"])).items():
            if kk in g:
                raise Stop(f"KHOÁ TRÙNG giữa hai shard: {kk}")
            k = kk[1]
            w = "XY" if kk[0] == "XY" else "VIS"
            if k not in f_of or r["fold"] != f_of[k] or r["ck"] != tj[f"{w}_{f_of[k]}"]["sha"]:
                raise Stop(f"INCOMPLETE: sai fold hoặc checkpoint ở {kk}")
            g[kk] = r
    return g
````

### z1_qwen.py

````python
# -*- coding: utf-8 -*-
"""Z1 · bộ chạy Qwen2.5-VL đóng băng, probe nền B1 và nạp tài sản. Chỉ gọi mô hình 3B khi có cờ duyệt."""
import hashlib, json, os, sys, time
from pathlib import Path
import torch
import torch.nn.functional as F
from z1_data import Stop

MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
GEN = dict(max_new_tokens=96, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)
PIX = dict(min_pixels=200704, max_pixels=1003520)


class QwenRunner:
    def __init__(self, model, proc, data, body, sys_text, ocr):
        self.m, self.p, self.data, self.body, self.sys, self.ocr = model.eval().requires_grad_(False), proc, Path(data), body, sys_text, ocr
        e = model.generation_config.eos_token_id
        self.eos = set(e if isinstance(e, (list, tuple)) else [e]) | {proc.tokenizer.eos_token_id}
        self.end = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")
        if self.end not in self.eos:
            raise Stop("<|im_end|> không phải EOS của generation_config")
        self.dev = next(model.parameters()).device
        self.lm = model.lm_head
        self.W = self.lm.weight.detach().float()                      # một bản FP32 dùng cho học và cho phần dư
        self.b = None if self.lm.bias is None else self.lm.bias.detach().float()

    def chat(self, v):
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr.get(v["image"]))}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def prompt(self, v):
        from PIL import Image
        img = Image.open(self.data / v["image"]).convert("RGB")
        return self.p(text=[self.chat(v)], images=[img], return_tensors="pt").to(self.dev)

    def grid(self, ctx):
        return ctx["image_grid_thw"][0].tolist()

    def text(self, ids):
        return self.p.decode(ids, skip_special_tokens=True).strip()

    def gold_ids(self, s):
        """Câu chuẩn (strip như dữ liệu SFT) + <|im_end|>; ký tự xuống dòng sau im_end không phải nhãn."""
        return self.p.tokenizer(s.strip(), add_special_tokens=False)["input_ids"] + [self.end]

    @torch.no_grad()
    def vis(self, ctx, pixel=None):
        """Đầu ra tháp ảnh sau gộp 2×2 và chiếu về chiều mô hình, đã hoàn nguyên cửa sổ (raster), trước khi trộn chữ."""
        v = self.m.model.visual
        o = v(ctx["pixel_values"].to(v.dtype) if pixel is None else pixel.to(v.dtype), grid_thw=ctx["image_grid_thw"])
        V = o if torch.is_tensor(o) else o.pooler_output
        t, gh, gw = self.grid(ctx)
        n = int((ctx["input_ids"] == self.m.config.image_token_id).sum())
        if not V.shape[0] == t * gh * gw // 4 == n:
            raise Stop(f"SỐ Ô {V.shape[0]} ≠ lưới {t * gh * gw // 4} hoặc số token ảnh {n}")
        return V.float()

    def _forward(self, ctx, ids):
        """→ (h đầu vào LM head FP32, logits thô) tại T vị trí dự đoán ids[0..T-1]."""
        x = dict(ctx)
        if len(ids) > 1:
            add = torch.tensor([ids[:-1]], device=self.dev)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for k, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                if k in x:
                    x[k] = torch.cat([x[k], torch.full_like(add, v)], 1)
        got = {}
        hk = self.lm.register_forward_pre_hook(lambda _, a: got.update(h=a[0]))
        try:
            with torch.no_grad():
                lg = self.m(**x, logits_to_keep=len(ids), use_cache=False).logits
        finally:
            hk.remove()
        if got["h"].shape[1] != len(ids):
            raise Stop("LỆCH VỊ TRÍ hidden")
        return got["h"][0], lg[0]

    def teacher(self, ctx, ids):
        return self._forward(ctx, ids)[0].float()

    def generate(self, ctx, fn, **kw):
        """fn(h FP32) → delta_h. Phần dư vào logits THÔ ngay tại LM head; repetition penalty của generate chạy sau, một lần."""
        def hk(_, a, out):
            if fn is not None:
                out = out.float() + F.linear(fn(a[0].float()), self.W)
            if not torch.isfinite(out[:, -1]).all():
                raise Stop("LOGIT NaN/Inf khi sinh")
            return out
        h = self.lm.register_forward_hook(hk)
        try:
            with torch.no_grad():
                g = self.m.generate(**ctx, **{**GEN, **kw})
        finally:
            h.remove()
        if kw.get("return_dict_in_generate"):
            return g
        return g[0][ctx["input_ids"].shape[1]:].tolist()


def penal(R, ctx, ids, lg):
    """Áp xử lý logits của generation lên logits thô tại từng vị trí (tiền tố thật)."""
    from transformers import RepetitionPenaltyLogitsProcessor
    rp = R.m.generation_config.repetition_penalty
    if not rp or rp == 1:
        return lg.float()
    pr = RepetitionPenaltyLogitsProcessor(rp)
    p = ctx["input_ids"][0].tolist()
    return torch.stack([pr(torch.tensor([p + ids[:t]], device=lg.device), lg[t][None].float().clone())[0] for t in range(len(ids))])


def raster(R, ctx, ny, nx, zs, img=None):
    """Thứ tự ô. Bỏ tạm các khối attention/MLP của tháp ảnh: khi đó vector một ô chỉ phụ thuộc pixel của đúng một ô, nên thứ tự kiểm được chính xác.
    → (số ô trong zs mà đổi pixel thì chỉ chính nó đổi, sai lệch tương đối khi hoán vị ngẫu nhiên MỌI ô, tương quan độ sáng ô với ảnh gốc).
    Bản 27/12 giữ nguyên các khối và đòi ô bị đổi pixel phải đổi mạnh nhất; điều đó sai trên mô hình thật vì attention lan sang ô khác."""
    px, tower = ctx["pixel_values"], R.m.model.visual
    n, dung, bl = ny * nx, 0, tower.blocks
    tower.blocks = torch.nn.ModuleList()
    try:
        V0 = R.vis(ctx)
        for z in zs:
            q = px.clone()
            q[4 * z:4 * z + 4] = -q[4 * z:4 * z + 4] + .7             # processor xếp patch theo khối gộp 2×2, khối theo raster
            d = (R.vis(ctx, q) - V0).norm(dim=1)
            khac = torch.cat([d[:z], d[z + 1:]]).max()
            dung += bool(d[z] > 0 and khac <= 1e-3 * d[z])
        pi = torch.randperm(n, generator=torch.Generator().manual_seed(101)).to(px.device)
        lech = float((R.vis(ctx, px[(pi[:, None] * 4 + torch.arange(4, device=px.device)).reshape(-1)]) - V0[pi]).norm(dim=1).max() / V0.norm(dim=1).median())
    finally:
        tower.blocks = bl
    r = 1.
    if img is not None:
        import numpy as np
        a = torch.tensor(np.asarray(img.convert("RGB").resize((nx * 28, ny * 28), 3))[..., 0].copy()).float()
        a = a.view(ny, 28, nx, 28).mean((1, 3)).flatten()              # độ sáng kênh đỏ từng ô, tính thẳng từ ảnh theo raster
        b = px.view(n, 4, -1)[..., :px.shape[1] // 3].float().mean((1, 2)).cpu()
        r = float(torch.corrcoef(torch.stack([a, b]))[0, 1])
    return dung, lech, r


def load_qwen(a, need):
    """Nạp s1_merged + sft_final (hoà một lần, FP16) hoặc bản đã hoà. Chỉ dùng tài sản cục bộ."""
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import transformers
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    ocr = {o["image"]: o for o in map(json.loads, open(Path(a.data) / "ocr.jsonl", encoding="utf-8")) if o["image"] in need}
    thieu = [i for i in need if i not in ocr or not (Path(a.data) / i).exists()]
    if thieu:
        raise Stop(f"THIẾU ảnh/OCR: {len(thieu)}")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    proc = AutoProcessor.from_pretrained(a.processor, local_files_only=True, **PIX)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt).eval()
    if a.adapter:
        from peft import PeftModel
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        m = PeftModel.from_pretrained(m, a.adapter).merge_and_unload().eval()
    from z1_model import sha
    ver = dict(torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0) if a.device != "cpu" else "cpu",
               dtype="float16", adapter=MD5_SFT if a.adapter else None, merged={p.name: sha(p) for p in sorted(Path(a.merged).glob("*.safetensors"))},
               tokenizer=sha(Path(a.processor) / "tokenizer.json"), ocr=sha(Path(a.data) / "ocr.jsonl"), gen=GEN, pix=PIX,
               repetition_penalty=m.generation_config.repetition_penalty, eos=m.generation_config.eos_token_id)
    return QwenRunner(m, proc, a.data, prompt_body, SYS, ocr), ver


def probe(R, task, Hv_head):
    """B1: 8 khoá P đầu theo thứ tự số + khoá P có prompt dài nhất. Bất kỳ lệch nào ⇒ dừng."""
    P = sorted(task["P"])
    dai = max(P, key=lambda k: task["grid"][k][1] * task["grid"][k][2] // 4 + len(R.p.tokenizer(R.chat(task["view"][k]))["input_ids"]))
    ks = P[:8] + ([dai] if dai not in P[:8] else [])
    rp = R.m.generation_config.repetition_penalty
    print(f"[probe] {len(ks)} khoá · repetition_penalty {rp} · EOS {sorted(R.eos)} · bias LM head {R.b is not None}", flush=True)
    if rp != 1.05:
        raise Stop(f"repetition_penalty {rp} ≠ 1,05 của trace cũ")
    for k in ks:
        ctx = R.prompt(task["view"][k])
        g, cu = R.grid(ctx), task["base_ids"][k]
        if list(g) != list(task["grid"][k]):
            raise Stop(f"LƯỚI LỆCH {k}: {g}")
        t0 = time.time()
        a = R.generate(ctx, None)
        t1 = time.time()
        hd = Hv_head(R)
        d = torch.ones(2 * R.W.shape[1] + 2, device=R.dev)
        b = R.generate(ctx, lambda h: hd(h, d))
        if not a == b == cu:
            raise Stop(f"SAI ID tại {k}: thường=trace {a == cu} · đầu tắt=trace {b == cu}")
        h, lg = R._forward(ctx, cu)
        lai = (F.linear(h, R.lm.weight, R.lm.bias).float() - lg.float()).abs().max().item()
        s = penal(R, ctx, cu, lg)
        am = s.argmax(-1)
        y = torch.tensor(cu, device=s.device)
        hut = (s.max(-1).values - s.gather(1, y[:, None])[:, 0]).max().item()          # 0 nếu argmax = ID đã sinh
        lech = max(abs(dict(map(tuple, p["top"])).get(i, 1e9) - float(s[t, i])) for t, p in enumerate(task["pos"][k]) for i in [p["argmax"]])
        ny, nx = g[1] // 2, g[2] // 2
        zs = [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1]
        from PIL import Image
        ra, hv, tq = raster(R, ctx, ny, nx, zs, Image.open(R.data / task["view"][k]["image"]))
        print(f"  {k} · lưới {g} · prompt {ctx['input_ids'].shape[1]} · {len(cu)} ID · {t1 - t0:.2f} s · ID thường = đầu tắt = trace · "
              f"LM_head(h) lệch {lai:.2g} · argmax trùng {int((am == y).sum())}/{len(cu)} (hụt lớn nhất {hut:.3f}) · điểm so trace lệch {lech:.3f} · "
              f"raster {ra}/{len(zs)}, hoán vị mọi ô lệch {hv:.2g}, tương quan với ảnh {tq:.4f}", flush=True)
        if lai > 1e-3 or hut > .3 or ra < len(zs) or not hv <= 1e-2 or not tq >= .99:
            raise Stop(f"INVALID_BASELINE tại {k}: LM_head/căn vị trí/thứ tự ô")
    if R.dev.type == "cuda":
        print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated(R.dev) / 2**30:.2f} GiB", flush=True)
````

### z1_score.py

````python
# -*- coding: utf-8 -*-
"""Z1 · gọi bộ trỏ UGround-V1-2B trên cặp (ảnh, câu) duy nhất. Bộ trỏ chỉ thấy ảnh gốc và câu; không thấy log, hộp hay hướng ép."""
import json, sys, time
from pathlib import Path
from z1_data import Stop


def cap(gen_text, base, L):
    """Cặp (khoá, câu) duy nhất cần điểm; câu rỗng không gọi."""
    return sorted({(k, s) for (_, k, _), s in gen_text.items() if s} | {(k, base[k]) for k in L if base[k]})


def cu(Q, can):
    """Điểm cũ (UGround-V1-2B, cùng ảnh, trùng câu từng ký tự): {(khoá, câu): [x, y] đã làm tròn 0,1 px}."""
    out = {}
    for q in Q:
        for k, r in q.items():
            if "sent" in r and (k, r["sent"]) in can:
                p = r.get("pred_xy")
                if out.setdefault((k, r["sent"]), p) != p:
                    raise Stop(f"ĐIỂM CŨ TỰ MÂU THUẪN tại {k}")
    return out


def quy(p, img_wh, wh):
    """Toạ độ trên ảnh → hệ toạ độ của hộp (w×h trong bản ghi)."""
    return None if p is None else [p[0] * wh[0] / img_wh[0], p[1] * wh[1] / img_wh[1]]


def cham(point, mo_anh, wh, viec, old, fp, n_kiem=20, log=print):
    """point(img, câu) → toạ độ trên ảnh hoặc None. Gọi lại n_kiem cặp cũ trước; trùng hết mới dùng lại điểm cũ."""
    from z1_model import read_rows
    kf = lambda r: ((r["episode_id"], r["step_id"]), r["sent"])
    da = read_rows(fp, kf)
    chung = [v for v in viec if v in old]
    lech = 0
    for k, s in chung[:n_kiem]:
        im = mo_anh(k)
        p, c = point(im, s), old[k, s]
        lech += (p is None) != (c is None) or (p is not None and max(abs(p[0] - c[0]), abs(p[1] - c[1])) > .11)
    dung = bool(chung) and lech == 0
    log(f"[điểm cũ] trùng cặp {len(chung)} · gọi lại {min(n_kiem, len(chung))} · lệch {lech} · dùng lại {dung}", flush=True)
    t0, n = time.time(), 0
    with open(fp, "a", encoding="utf-8") as f:
        for i, v in enumerate(viec, 1):
            if v in da:
                continue
            k, s = v
            im = mo_anh(k)
            la = dung and v in old
            p = old[v] if la else point(im, s)
            f.write(json.dumps(dict(episode_id=k[0], step_id=k[1], sent=s, diem=quy(p, im.size, wh[k]), nguon="cũ" if la else "mới"), ensure_ascii=False) + "\n")
            f.flush()
            n += not la
            if i % 25 == 0 or i == len(viec):
                g = (time.time() - t0) / max(n, 1)
                log(f"  chấm {i}/{len(viec)} · {g:.2f} s/lần gọi", flush=True)


def doc_diem(out):
    from z1_model import read_rows
    pts = {}
    for p in sorted(Path(out).glob("diem_*of*.jsonl")):
        for v, r in read_rows(p, lambda r: ((r["episode_id"], r["step_id"]), r["sent"])).items():
            if v in pts:
                raise Stop("CẶP TRÙNG giữa hai shard điểm")
            pts[v] = r["diem"]
    return pts


def uground(repo, path):
    sys.path.insert(0, str(Path(repo) / "harness"))
    import score_run
    return score_run.UGround(path).point
````

### z1_sum.py

````python
# -*- coding: utf-8 -*-
"""Z1 · bộ đếm §5 và quy tắc đọc kết quả. Chỉ thư viện chuẩn; không gọi mô hình, không đọc câu chuẩn."""
import random
from z1_data import Stop, in_box

ARMS = ("VIS", "XY", "SHUFFLE")
LOP = ("g", "d", "pair", "dao", "ngoai", "doi_cau", "doi_loai")


def one(tg, td, pg, pd, G, D, loai):
    """Một khoá, một nhánh. tg/td: câu ép G/D; pg/pd: điểm bộ trỏ trong hệ toạ độ của hộp, None nếu không có toạ độ."""
    g, d = int(in_box(pg, G)), int(in_box(pd, D))
    if tg == td and g and d:
        raise Stop("HAI CÂU GIỐNG HỆT mà pair=1: hộp chồng nhau hoặc điểm sai")
    ngoai = lambda p: int(not in_box(p, G) and not in_box(p, D))
    return dict(g=g, d=d, pair=g * d, dao=int(in_box(pg, D) and in_box(pd, G)), ngoai=int(ngoai(pg) and ngoai(pd)), doi_cau=int(tg != td),
                doi_loai=int(loai(tg) != loai(td)), rong=int(not tg) + int(not td), khong_diem=int(pg is None) + int(pd is None))


def table(L, gen, base, pts, box, loai):
    """gen[(nhánh, khoá, 'G'|'D')] = câu; base[khoá] = câu nền; pts[(khoá, câu)] = điểm hoặc None (đã gọi mà không có toạ độ).
    Câu rỗng tính 0 và không cần gọi bộ trỏ. Thiếu bất kỳ mục nào ⇒ INCOMPLETE."""
    thieu = [(a, k, h) for a in ARMS for k in L for h in "GD" if (a, k, h) not in gen] + [("BASE", k, "") for k in L if k not in base]
    if thieu:
        raise Stop(f"INCOMPLETE: thiếu {len(thieu)} câu, ví dụ {thieu[0]}")
    cau = lambda a, k, h: base[k] if a == "BASE" else gen[a, k, h]
    can = {(k, cau(a, k, h)) for a in ("BASE",) + ARMS for k in L for h in "GD" if cau(a, k, h)}
    chua = sorted(can - set(pts))
    if chua:
        raise Stop(f"INCOMPLETE: {len(chua)} cặp (ảnh, câu) chưa có điểm, ví dụ khoá {chua[0][0]}")
    p = lambda k, s: pts[k, s] if s else None
    return {a: {k: one(cau(a, k, "G"), cau(a, k, "D"), p(k, cau(a, k, "G")), p(k, cau(a, k, "D")), *box[k], loai) for k in sorted(L)}
            for a in ("BASE",) + ARMS}


def rate(t, ks, f="pair"):
    return 100 * sum(t[k][f] for k in ks) / len(ks)


def quant(v, q):
    v = sorted(v)
    i = q * (len(v) - 1)
    a = int(i)
    return v[a] + (v[min(a + 1, len(v) - 1)] - v[a]) * (i - a)


def boot(ta, tb, ks, pkg, B=10000, seed=2712, f="pair"):
    """KTC95 của chênh lệch, rút package có hoàn lại, cộng toàn bộ bước trong cụm rồi chia tổng số bước của lần rút."""
    cum = {}
    for k in sorted(ks):
        c = cum.setdefault(pkg[k], [0, 0])
        c[0] += ta[k][f] - tb[k][f]
        c[1] += 1
    c = [cum[p] for p in sorted(cum)]
    rng, v = random.Random(seed), []
    for _ in range(B):
        r = rng.choices(c, k=len(c))
        v.append(100 * sum(a for a, _ in r) / sum(b for _, b in r))
    return 100 * sum(a for a, _ in c) / sum(b for _, b in c), quant(v, .025), quant(v, .975), len(c)


def verdict(vis, xy, shuf, lo):
    """Quy tắc sàng của §5, đọc trên toàn bộ L."""
    thua = [n for n, v in (("XY", xy), ("SHUFFLE", shuf)) if vis <= v]
    if thua:
        return "NO_VISUAL_EVIDENCE", "chưa vượt " + ", ".join(thua)
    return ("REVIEW_PLANNER", "cận dưới VIS−XY > 0 và VIS > SHUFFLE") if lo > 0 else ("INCONCLUSIVE", "điểm tăng nhưng KTC của VIS−XY phủ 0")


def report(t, groups, pkg, B=10000):
    """groups: {tên: khoá}; nhóm 'L' bắt buộc và là nhóm quyết định."""
    out = {}
    for n, ks in groups.items():
        if not ks:
            continue
        o = dict(n=len(ks), nhanh={a: {f: round(rate(t[a], ks, f), 2) for f in LOP} for a in t},
                 dem={a: {f: sum(t[a][k][f] for k in ks) for f in LOP + ("rong", "khong_diem")} for a in t})
        for b in ("XY", "SHUFFLE"):
            o[f"VIS-{b}"] = [round(v, 2) for v in boot(t["VIS"], t[b], ks, pkg, B)]
            o[f"VIS-{b} được/mất"] = [sum(t["VIS"][k]["pair"] > t[b][k]["pair"] for k in ks), sum(t["VIS"][k]["pair"] < t[b][k]["pair"] for k in ks)]
        out[n] = o
    L = groups["L"]
    lo = boot(t["VIS"], t["XY"], L, pkg, B)[1]
    out["doc_ket_qua"] = verdict(rate(t["VIS"], L), rate(t["XY"], L), rate(t["SHUFFLE"], L), lo)
    return out
````

### z1_fake.py

````python
# -*- coding: utf-8 -*-
"""Z1 · mô hình, ảnh và bộ trỏ GIẢ cho fixture CPU. Số ở đây chỉ kiểm đường ống, không nói gì về hiệu quả trên Qwen."""
import random
import torch
from z1_data import NFOLD, cells, fold_of

TEN = ["Alpha", "Bravo", "Coral", "Delta", "Ember", "Frost", "Grove", "Haven", "Ivory", "Jolly", "Karma", "Lunar"]
PIECES = ["<eos>", "<pad>", "Click", " on", " the"] + [" " + t for t in TEN] + [" tab", " icon"]
NV, N0, HV = len(PIECES), 5, 16
H = NV + 6
GRID, W, HH = [1, 8, 6], 300, 400                                    # 3 cột × 4 hàng ô, mỗi ô 100×100


class FakeRunner:
    """h_t chỉ phụ thuộc trạng thái tích luỹ từng ID (như cache KV): đổi token đầu thì phần đuôi đổi theo."""
    eos, rep = {0}, 1.05

    def __init__(self, imgs):
        self.imgs = imgs                                              # tên ảnh → tên phần tử theo ô (raster)
        g = torch.Generator().manual_seed(7)
        self.emb = torch.randn(len(TEN), HV, generator=g)
        self.W = torch.cat([torch.eye(NV), torch.zeros(NV, H - NV)], 1)
        self.b = .1 * torch.randn(NV, generator=g)
        self.n_state = 0

    def prompt(self, v):
        return dict(o=self.imgs[v["image"]], nen=sum(map(ord, v["goal"] + "".join(v["history"]))) % len(TEN), ids=[1])

    def grid(self, ctx):
        return GRID

    def vis(self, ctx):
        return self.emb[torch.tensor(ctx["o"])]

    def new(self, ctx):
        self.n_state += 1
        return dict(t=0, ten=None, nen=ctx["nen"])

    def step(self, st, i):
        st["t"] += 1
        if N0 <= i < N0 + len(TEN) and st["ten"] is None:
            st["ten"] = i - N0

    def hidden(self, st):
        h, t = torch.zeros(H), st["t"]
        if t < 3:
            h[2 + t] = 8
        elif st["ten"] is None:
            h[N0:N0 + len(TEN)] = 3.0
            h[N0 + st["nen"]] = 3.6
        else:
            h[N0 + len(TEN) + st["ten"] % 2 if t == 4 else 0] = 8
        h[NV + min(t, 5)] = 3
        return h

    def teacher(self, ctx, ids):
        st, o = self.new(ctx), []
        for i in ids:
            o.append(self.hidden(st))
            self.step(st, i)
        return torch.stack(o)

    def generate(self, ctx, fn):
        st, ids = self.new(ctx), []
        while len(ids) < 12:
            h = self.hidden(st)
            s = self.W @ (h if fn is None else h + fn(h)) + self.b
            seen = torch.tensor(sorted(set(ctx["ids"] + ids)))
            s[seen] = torch.where(s[seen] < 0, s[seen] * self.rep, s[seen] / self.rep)
            ids.append(int(s.argmax()))
            self.step(st, ids[-1])
            if ids[-1] in self.eos:
                break
        return ids

    def text(self, ids):
        return "".join(PIECES[i] for i in ids if i > 1).strip()

    def gold_ids(self, s):
        w = s.split()
        return [PIECES.index(w[0])] + [PIECES.index(" " + x) for x in w[1:]] + [0]


def cau(t):
    return f"Click on the {TEN[t]} {'icon' if t % 2 else 'tab'}"


def o_hop(z):
    x, y = z % 3 * 100, z // 3 * 100
    return [x + 5, y + 5, x + 95, y + 95]


def fixture(n=100):
    """n bản ghi, 25 package, mọi khoá chẵn vào tập giữ lại L. Vị trí từng tên đổi theo ảnh nên toạ độ một mình không đủ."""
    rng, imgs, t = random.Random(3), {}, dict(view={}, grid={}, G={}, D={}, gold={}, base={}, base_ids={}, box={}, pkg={})
    ks = [(i, i % 3) for i in range(n)]
    for k in ks:
        im = f"gia_{k[0]}.png"
        imgs[im] = rng.sample(range(len(TEN)), len(TEN))
        zg, zd = rng.sample(range(12), 2)
        t["view"][k] = dict(image=im, goal=f"muc tieu {k[0]}", history=["buoc truoc"])
        t["grid"][k], t["box"][k], t["pkg"][k] = GRID, (o_hop(zg), o_hop(zd)), f"p{k[0] % 25}"
        t["G"][k], t["D"][k] = (cells(GRID, b, W, HH) for b in t["box"][k])
        t["gold"][k] = cau(imgs[im][zg])
    R = FakeRunner(imgs)
    for k in ks:
        ids = R.generate(R.prompt(t["view"][k]), None)
        t["base_ids"][k], t["base"][k] = ids, R.text(ids)
    fo = fold_of(t["pkg"].values())
    L = [k for k in ks if k[0] % 2 == 0]
    t.update(P=ks, giu=set(L), splits=[([k for k in ks if fo[t["pkg"][k]] != f], [k for k in L if fo[t["pkg"][k]] == f]) for f in range(NFOLD)],
             nhom=dict(L=L, S=L[::2], H=L[1::3], **{f"fold {f}": [k for k in L if fo[t["pkg"][k]] == f] for f in range(NFOLD)}))
    return R, t


def fake_point(R, image, sent):
    """Bộ trỏ giả: tâm của ô mang đúng tên có trong câu; không thấy tên thì không có toạ độ."""
    z = [i for i, x in enumerate(R.imgs[image]) if TEN[x] in sent.split()]
    return (z[0] % 3 * 100 + 50, z[0] // 3 * 100 + 50) if len(z) == 1 else None
````

### z1_test.py

````python
# -*- coding: utf-8 -*-
"""Z1 · kiểm thử §4. Mỗi ca in PASS/FAIL/BLOCKED; có FAIL thì thoát mã 1."""
import contextlib, io, itertools, json, math, os, random, shutil, sys, tempfile, time
from pathlib import Path
import z1_data as D
import z1_sum as S
from z1_data import Stop
CA = []
TAM = tempfile.TemporaryDirectory()


def ca(muc, ten, repo=False):
    def w(f):
        CA.append((muc, ten, f, repo))
        return f
    return w


def dung(f, chu=""):
    """f phải dừng bằng Stop và lời báo chứa `chu`."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return
    raise AssertionError(f"KHÔNG dừng (mong đợi: {chu})")


def gan(a, b, e):
    assert abs(a - b) <= e, (a, b)


class Blocked(Exception):
    pass


# ── 1 · audit ───────────────────────────────────────────────────────────────────────
@ca(1, "audit khớp mọi số và dấu kiểm; fold không trùng package/episode/khoá", True)
def _(repo):
    rows, x, _ = D.audit(repo)
    assert all(r[3] == "PASS" for r in rows)
    s = json.dumps(x)
    assert "Click on" not in s and "goal" not in s.replace("hint", "")


@ca(1, "trace trùng khoá, mất khoá, sai lưới, lệch hash, lệch câu: đều dừng", True)
def _(repo):
    g = [l for l in open(Path(repo) / D.TRACE, encoding="utf-8")]
    d = D.rw1(repo)
    goc, x0 = d.load_all, d.load_all(Path(repo))                       # dữ liệu ngoài trace không đổi: đọc và băm một lần
    d.load_all = lambda _: dict(x0)
    try:
        _trace_hong(repo, g)
    finally:
        d.load_all = goc


def _trace_hong(repo, g):
    with tempfile.TemporaryDirectory() as t:
        def thu(ls, chu, sha=None):
            p = Path(t) / "t.jsonl"
            p.write_text("".join(ls), encoding="utf-8")
            dung(lambda: D.audit(repo, p, sha), chu)
        sua = lambda **kw: [json.dumps({**json.loads(g[0]), **kw}, ensure_ascii=False) + "\n"] + g[1:]
        thu(g + g[:1], "KHOÁ TRÙNG")
        thu(g[1:], "MẤT TRACE")
        thu(sua(text="x"), "TRACE LỆCH")
        thu(sua(text="x"), "HASH LỆCH", D.SHA["trace"])
        i = next(i for i, l in enumerate(g) if "\"grid\": [1, " in l and json.loads(l)["episode_id"] in {k[0] for k in D.audit(repo)[2]["s"]["L"]})
        thu(g[:i] + [json.dumps({**json.loads(g[i]), "grid": [1, 7, 6]}) + "\n"] + g[i + 1:], "LƯỚI SAI")
        # lưới hợp lệ nhưng sai cỡ: số tập đổi hoặc không, dấu trace vẫn báo lệch
        p = Path(t) / "u.jsonl"
        p.write_text("".join(g[:i] + [json.dumps({**json.loads(g[i]), "grid": [1, 2, 2]}) + "\n"] + g[i + 1:]), encoding="utf-8")
        assert any(r[3] == "DATA_MISMATCH" for r in D.audit(repo, p, None)[0])


@ca(1, "rò package giữa học và giữ lại thì dừng; không ghi vào REPO")
def _():
    s = dict(P={(1, 0), (2, 0)}, L={(2, 0)})
    dung(lambda: D.splits(dict(P={(1, 0), (1, 1)}, L={(1, 1)}), {"a": 0, "b": 1}, {(1, 0): "a", (1, 1): "b"}), "RÒ episode")
    assert D.splits(s, {"a": 0, "b": 1}, {(1, 0): "a", (2, 0): "b"})[1] == ([(1, 0)], [(2, 0)])
    dung(lambda: D.outside("/tmp/r/x", "/tmp/r"), "KHÔNG ghi")


# ── 2 · ánh xạ ô ────────────────────────────────────────────────────────────────────
@ca(2, "ánh xạ hộp → ô: chạm biên, nhiều ô, chung ô, resize, đảo x/y, đối chiếu quét từng ô")
def _():
    g = [1, 8, 6]                                                     # 3 cột × 4 hàng, ảnh 300×400
    c = lambda b, w=300, h=400: D.cells(g, b, w, h)
    assert c([100, 100, 200, 200]) == [4]                             # biên trùng mép ô không lan sang ô bên
    assert c([99, 100, 201, 200]) == [3, 4, 5]
    assert c([0, 0, 300, 400]) == list(range(12))
    assert c([210, 10, 290, 90]) == [2] and c([10, 210, 90, 290]) == [6]   # đảo x/y sẽ ra kết quả khác
    a, b = c([10, 10, 40, 90]), c([60, 10, 90, 90])
    assert a == b == [0]                                              # hai hộp rời nhau nhưng chung ô
    assert D.cells(g, [360, 720, 720, 1080], 1080, 1440) == [7]        # ảnh gốc khác cỡ, cùng tỉ lệ ⇒ cùng ô
    assert c([5, 5, 5, 9]) == c(None) == c([-1, 0, 9, 9]) == c([0, 0, 301, 9]) == c([9, 9, 1, 1]) == []
    dung(lambda: D.cells([1, 7, 6], [0, 0, 9, 9], 300, 400), "LƯỚI SAI")
    r = random.Random(1)
    for _ in range(300):
        gh, gw, W, H = 2 * r.randint(1, 40), 2 * r.randint(1, 40), r.randint(50, 1500), r.randint(50, 3000)
        x1, y1 = r.randrange(W), r.randrange(H)
        b = [x1, y1, r.randint(x1 + 1, W), r.randint(y1 + 1, H)]
        nx, ny = gw // 2, gh // 2
        assert D.cells([1, gh, gw], b, W, H) == [j * nx + i for j in range(ny) for i in range(nx)
                                                 if i * W < b[2] * nx and (i + 1) * W > b[0] * nx and j * H < b[3] * ny and (j + 1) * H > b[1] * ny]


@ca(2, "ô của 610 hộp G và 142 hộp D thật trùng patch_target của harness/pata_model.py", True)
def _(repo):
    sys.path.insert(0, str(Path(repo) / "harness"))
    from pata_model import patch_target
    _, _, x = D.audit(repo)
    for ks, m, b in ((x["s"]["P"], "G", "box"), (x["s"]["L"], "N", "box_neg")):
        for k in ks:
            r = x["T"][k]
            p = patch_target(x["E"][k][b], r["w"], r["h"], r["w"], r["h"], x["tr"][k]["grid"])
            assert p.nonzero()[:, 0].tolist() == x["info"][m][k], k


@ca(2, "thứ tự raster: a_z, m_z ở góc/cạnh/giữa so tính tay trên ảnh có giá trị ô phân biệt; mặt nạ rỗng dừng")
def _():
    import torch
    import z1_model as M
    ny, nx = 4, 3
    V = torch.arange(12.)[:, None] * torch.tensor([[1., 100.]])
    f = M.feats(V, [1, 8, 6])
    for z in range(12):
        j, i = divmod(z, nx)
        ng = [b * nx + a for b in range(max(0, j - 1), min(ny, j + 2)) for a in range(max(0, i - 1), min(nx, i + 2))]
        assert len(ng) == (4 if z in (0, 2, 9, 11) else 9 if z in (4, 7) else 6)
        m = sum(ng) / len(ng)
        assert torch.allclose(f[z], torch.tensor([z, 100. * z, m, 100 * m, (i + .5) / nx, (j + .5) / ny]), atol=1e-4)
    dung(lambda: M.gop(f, []), "MẶT NẠ RỖNG")
    dung(lambda: M.feats(V[:-1], [1, 8, 6]), "SỐ Ô")
    dung(lambda: M.feats(V * float("nan"), [1, 8, 6]), "NaN")


@ca(2, "SHUFFLE: hoán vị xác định theo SHA-256, cặp (V, m) đi cùng nhau, a_z giữ nguyên, trung bình toàn màn không đổi")
def _():
    import hashlib, torch
    import z1_model as M
    p = D.shuffle_perm((12, 3), 12)
    assert sorted(p) == list(range(12)) and p != list(range(12)) and p != D.shuffle_perm((12, 4), 12)
    assert p[0] == min(range(12), key=lambda z: hashlib.sha256(f"101:12:3:{z}".encode()).hexdigest())
    f = M.feats(torch.randn(12, 5, generator=torch.Generator().manual_seed(0)), [1, 8, 6])
    s = M.shuffled(f, (12, 3))
    assert torch.equal(s[:, -2:], f[:, -2:]) and all(torch.equal(s[z, :-2], f[p[z], :-2]) for z in range(12))
    assert torch.allclose(s.mean(0), f.mean(0), atol=1e-6) and not torch.allclose(M.gop(s, [4]), M.gop(f, [4]))


# ── 3 · đầu phần dư ─────────────────────────────────────────────────────────────────
def _hoc(arm="VIS", epoch=2):
    import z1_fake, z1_model as M
    R, t = z1_fake.fixture(40)
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd, info = M.train(R, c, t["P"], arm, dict(M.CFG, lr=.02, epoch=epoch), "cpu")
    return R, t, c, hd, info


@ca(3, "U=0: logits trùng nền ≤ 1e-5 và greedy trùng ID; bias LM head chỉ cộng một lần")
def _():
    import torch, z1_fake, z1_model as M
    R, t = z1_fake.fixture(20)
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd = M.Head(z1_fake.HV, z1_fake.H, "VIS")
    for k in t["P"]:
        h = c[k]["h"]
        nen = torch.stack([R.W @ x for x in h]) + R.b
        assert (M.logits(R, h, hd(h, c[k]["G"])) - nen).abs().max() <= 1e-5
        assert M.sinh(R, t["view"][k], hd, c[k]["G"]) == M.sinh(R, t["view"][k], None, None) == t["base_ids"][k]


@ca(3, "gradient: bước đầu chỉ U nhận, sau khi U đổi cả Wv và Wh nhận; XY chỉ nhận ở hai cột toạ độ; nền không đổi")
def _():
    import torch, z1_model as M, z1_fake
    R, t, c, hd, info = _hoc()
    W0, b0, e0 = R.W.clone(), R.b.clone(), R.emb.clone()
    g = info["log"]
    assert g[0]["grad"]["U"] > 0 == g[0]["grad"]["Wv"] == g[0]["grad"]["Wh"] and g[1]["grad"]["Wv"] > 0 < g[1]["grad"]["Wh"]
    assert info["tham_so"] == 16 * (2 * z1_fake.HV + 2) + 2 * 16 * z1_fake.H
    M.train(R, c, t["P"], "XY", dict(M.CFG, lr=.02), "cpu")
    x = M.train(R, c, t["P"], "XY", dict(M.CFG, lr=.02), "cpu")[1]
    assert x["tham_so_nhan_gradient"]["Wv"] == 32 and info["tham_so_nhan_gradient"]["Wv"] > 32
    assert torch.equal(W0, R.W) and torch.equal(b0, R.b) and torch.equal(e0, R.emb) and not R.W.requires_grad
    assert x["buoc"] == 3 * math.ceil(40 / 16) and [l["n"] for l in x["log"][:3]] == [16, 16, 8]     # giữ batch cuối
    a, b = M.Head(4, 5, "VIS"), M.Head(4, 5, "XY")
    assert all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters())) and not a.U.any()


@ca(3, "công thức trực tiếp từng ô = tính từ hai vector gộp; mọi f_z bằng nhau thì phần dư bằng 0")
def _():
    import torch, z1_model as M
    g = torch.Generator().manual_seed(5)
    V, h = torch.randn(12, 7, generator=g), torch.randn(3, 9, generator=g)
    hd = M.Head(7, 9, "VIS")
    hd.U.data = torch.randn(9, 16, generator=g)
    f = M.feats(V, [1, 8, 6])
    for Rm in ([4], [0, 1, 3], list(range(12))):
        fz = torch.stack([hd.Wv @ x for x in f])
        cR = fz[Rm].mean(0) - fz.mean(0)
        tay = torch.stack([hd.U @ (cR * torch.tanh(hd.Wh @ x)) for x in h])
        assert torch.allclose(tay, hd(h, M.gop(f, Rm)), atol=1e-5)
    assert hd(h, M.gop(torch.ones(12, 16) * 3.7, [2, 5])).abs().max() == 0


@ca(3, "chiều dịch token với trọng số đặt tay: vùng trái đẩy token A, vùng phải đẩy token B")
def _():
    import torch, z1_model as M
    hd = M.Head(1, 2, "XY", r=1)
    hd.Wv.data = torch.tensor([[0., 0., 1., 0.]])                      # c = lệch ngang so với giữa màn
    hd.Wh.data, hd.U.data = torch.tensor([[1., 1.]]), torch.tensor([[-3.], [3.]])
    f = M.feats(torch.zeros(12, 1), [1, 8, 6])
    h = torch.tensor([[1., 1.]])
    tr, ph = (h + hd(h, M.gop(f, z)) for z in ([0, 3], [2, 5]))        # W = I: logit = h + dh
    assert tr[0, 0] > tr[0, 1] and ph[0, 0] < ph[0, 1]
    gan(float(ph[0, 1].detach() - 1), 3 * (1 / 3) * math.tanh(2), 1e-5)


@ca(3, "CE: trung bình token của từng câu rồi trung bình câu, gồm EOS; NaN thì dừng")
def _():
    import torch, z1_model as M, z1_fake
    lg = torch.randn(5, 4, generator=torch.Generator().manual_seed(1))
    y = torch.tensor([0, 1, 2, 3, 0])
    l = -torch.log_softmax(lg, 1)[range(5), y]
    gan(float(M.ce(lg, y, torch.tensor([0, 0, 0, 0, 1]), 2)), float((l[:4].mean() + l[4]) / 2), 1e-6)
    R, t = z1_fake.fixture(10)
    assert all(R.gold_ids(s)[-1] in R.eos for s in t["gold"].values())


# ── 4 · không rò, đảo hướng, reset cache ─────────────────────────────────────────────
@ca(4, "thay câu chuẩn, mã log, tên thật và cờ G/D bằng bẫy: câu sinh không đổi")
def _():
    import inspect, z1_model as M
    R, t, c, hd, _ = _hoc(epoch=10)
    k = t["P"][0]
    a = [M.sinh(R, t["view"][k], hd, c[k][m]) for m in "GD"]
    v = {**t["view"][k], "target_instruction": "BẪY", "action": {"x": -1}, "name": "BẪY", "co": "G"}
    t["gold"][k] = "BẪY"
    assert [M.sinh(R, v, hd, c[k][m]) for m in "GD"] == a and a[0] != a[1]
    assert list(inspect.signature(M.sinh).parameters) == ["R", "view", "hd", "d"]


@ca(4, "tráo G/D rồi chạy lại từ đầu: kết quả hoán đổi tương ứng")
def _():
    import z1_model as M
    R, t, c, hd, _ = _hoc(epoch=10)
    ks = sorted(t["giu"])[:10]
    a = {(k, m): M.sinh(R, t["view"][k], hd, c[k][m]) for k in ks for m in "GD"}
    t2 = dict(t, G=t["D"], D=t["G"], giu=set(t["P"]))
    c2 = M.extract(R, t2, log=lambda *x, **y: None)
    b = {(k, m): M.sinh(R, t["view"][k], hd, c2[k][m]) for k in ks if "D" in c[k] for m in "GD"}
    assert len(b) == 20 and all(b[k, m] == a[k, "D" if m == "G" else "G"] for k, m in b)


@ca(4, "trạng thái sinh mới cho mỗi hướng/câu; đổi token đầu thì phần đuôi đổi theo; không trùng teacher forcing giả")
def _():
    import torch, z1_model as M, z1_fake
    R, t, c, hd, _ = _hoc(epoch=40)
    n0 = R.n_state
    khac = 0
    for k in t["P"]:
        if "D" not in c[k]:
            continue
        a, b = (M.sinh(R, t["view"][k], hd, c[k][m]) for m in "GD")
        assert a == M.sinh(R, t["view"][k], hd, c[k]["G"])             # chạy sau hướng D vẫn như lúc đầu
        khac += a[3] != b[3] and a[4] != b[4]                          # đuôi (tab/icon) theo đúng tên đã sinh
        for ids, m in ((a, "G"), (b, "D")):                            # sinh có trạng thái = tính lại đầy đủ theo chính ID của nó
            ctx = R.prompt(t["view"][k])
            h = R.teacher(ctx, ids)
            s = M.logits(R, h, hd(h, c[k][m]))
            for i in range(len(ids)):
                q = torch.tensor(sorted({1, *ids[:i]}))
                s[i, q] = torch.where(s[i, q] < 0, s[i, q] * R.rep, s[i, q] / R.rep)
            assert s.argmax(1).tolist() == ids
    assert khac > 3 and R.n_state - n0 >= 3 * sum("D" in c[k] for k in t["P"])


# ── 5 · bộ đếm và nối tiếp ──────────────────────────────────────────────────────────
@ca(5, "bộ đếm §5 so tổng thủ công: trúng cả hai, chỉ G, chỉ D, đảo ngược, ngoài cả hai, câu rỗng, không có điểm")
def _():
    G, N = [0, 0, 10, 10], [20, 20, 30, 30]
    g, d, o = (10, 10), (20, 25), (15, 15)                             # g, d nằm đúng trên biên
    ca_ = [("a", "b", g, d), ("a", "b", g, o), ("a", "b", o, d), ("a", "b", d, g), ("a", "b", o, o), ("", "b", None, d), ("a", "b", None, None), ("a", "a", g, g)]
    L = [(i, 0) for i in range(len(ca_))]
    gen, pts = {}, {}
    for k, (x, y, p, q) in zip(L, ca_):
        for a in S.ARMS:
            gen[a, k, "G"], gen[a, k, "D"] = x, y
        for s, v in ((x, p), (y, q)):
            if s:
                pts[k, s] = v
        pts[k, "nen"] = o
    t = S.table(L, gen, {k: "nen" for k in L}, pts, {k: (G, N) for k in L}, lambda s: s)
    v = t["VIS"]
    assert [sum(v[k][f] for k in L) for f in ("g", "d", "pair", "dao", "ngoai", "doi_cau", "rong", "khong_diem")] == [3, 3, 1, 1, 2, 7, 1, 3]
    assert S.rate(v, L) == 12.5 and S.rate(t["BASE"], L) == 0
    dung(lambda: S.table(L, {k: v for k, v in gen.items() if k != ("XY", L[0], "D")}, {k: "nen" for k in L}, pts, {k: (G, N) for k in L}, len), "INCOMPLETE")
    dung(lambda: S.table(L, gen, {k: "nen" for k in L}, {k: v for k, v in pts.items() if k != (L[1], "a")}, {k: (G, N) for k in L}, len), "INCOMPLETE")
    dung(lambda: S.one("a", "a", (5, 5), (5, 5), [0, 0, 9, 9], [0, 0, 9, 9], len), "GIỐNG HỆT")


@ca(5, "KTC theo cụm package: điểm = tổng/tổng, đúng seed, một cụm thì suy biến; quy tắc đọc kết quả")
def _():
    ks = [(i, 0) for i in range(6)]
    a = {k: dict(pair=int(k[0] < 4)) for k in ks}
    b = {k: dict(pair=int(k[0] == 5)) for k in ks}
    p = {k: "x" if k[0] < 4 else "y" for k in ks}
    d, lo, hi, n = S.boot(a, b, ks, p, 2000)
    gan(d, 50, 1e-9)
    assert (lo, hi, n) == (-50, 100, 2) and S.boot(a, b, ks, p, 2000) == (d, lo, hi, n)
    d, lo, hi, _ = S.boot(a, b, ks, dict.fromkeys(ks, "x"), 50)
    assert d == lo == hi
    assert S.quant([3, 1, 2], .5) == 2 and S.quant([0, 10], .025) == .25
    assert [S.verdict(*v)[0] for v in ((50, 40, 45, 1), (50, 40, 45, -1), (50, 50, 1, 1), (50, 40, 50, 1), (30, 40, 50, -9))] == \
        ["REVIEW_PLANNER", "INCONCLUSIVE"] + ["NO_VISUAL_EVIDENCE"] * 3


@ca(5, "nối tiếp: chạy nốt đúng phần thiếu; sai manifest, checkpoint, fold, tệp dở dang đều bị từ chối")
def _():
    import z1_fake, z1_model as M
    im = lambda *a, **k: None
    R, t = z1_fake.fixture(40)
    cfg = dict(M.CFG, lr=.02, epoch=1)
    with tempfile.TemporaryDirectory() as o:
        ms = M.manifest(o, dict(model="m", fold=[1], cfg=cfg), False)
        dung(lambda: M.manifest(o, dict(model="m", fold=[1], cfg=cfg), False), "ĐÃ CÓ")
        for x in (dict(model="khác", fold=[1], cfg=cfg), dict(model="m", fold=[2], cfg=cfg), dict(model="m", fold=[1], cfg=dict(cfg, lr=1))):
            dung(lambda: M.manifest(o, x, True), "MANIFEST LỆCH")
        assert M.manifest(o, dict(model="m", fold=[1], cfg=cfg), True) == ms
        c = M.extract(R, t, log=im)
        tj = M.train_all(R, c, t, cfg, o, ms, "cpu", im)
        dung(lambda: M.train_all(R, c, t, cfg, o, ms, "cpu", im), "ĐÃ CÓ")
        n = M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im)
        assert n == (0, 120)
        fp = Path(o) / "gen_0of1.jsonl"
        full = fp.read_bytes()
        ls = full.splitlines(keepends=True)
        fp.write_bytes(b"".join(ls[:50]))
        assert M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im) == (50, 70) and fp.read_bytes() == full
        assert len(M.read_gen(o, tj, t)) == 120
        fp.write_bytes(full[:-9])
        dung(lambda: M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im), "DỞ DANG")
        r = json.loads(ls[0])
        fp.write_bytes(json.dumps({**r, "fold": (r["fold"] + 1) % 5}).encode() + b"\n" + b"".join(ls[1:]))
        dung(lambda: M.read_gen(o, tj, t), "sai fold")
        fp.write_bytes(json.dumps({**r, "ck": "0"}).encode() + b"\n" + b"".join(ls[1:]))
        dung(lambda: M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im), "checkpoint khác")
        fp.write_bytes(full)
        dung(lambda: M.load_head(o, "VIS", 0, "khac", z1_fake.HV, z1_fake.H, cfg, "cpu"), "CHECKPOINT SAI")
        a, b = Path(o) / "ck/VIS_0.pt", Path(o) / "ck/VIS_1.pt"
        shutil.copy(b, a)
        dung(lambda: M.load_head(o, "VIS", 0, ms, z1_fake.HV, z1_fake.H, cfg, "cpu"), "CHECKPOINT LỆCH")


@ca(5, "chấm: chỉ gọi cặp duy nhất; điểm cũ chỉ dùng lại khi gọi lại trùng hết; quy toạ độ ảnh → hộp")
def _():
    import z1_score as C
    from types import SimpleNamespace as NS
    k = (1, 0)
    viec = C.cap({("VIS", k, "G"): "a", ("VIS", k, "D"): "b", ("XY", k, "G"): "a", ("XY", k, "D"): ""}, {k: "a"}, [k])
    assert viec == [(k, "a"), (k, "b")]
    old = C.cu([{k: dict(sent="a", pred_xy=[5, 6])}, {k: dict(bo_qua="câu rỗng")}, {k: dict(sent="z", pred_xy=[0, 0])}], set(viec))
    assert old == {(k, "a"): [5, 6]}
    for diem, goi, nguon in ((5, 2, "cũ"), (9, 3, "mới")):            # 1 lần gọi kiểm + phần còn phải gọi
        with tempfile.TemporaryDirectory() as o:
            dem = []
            C.cham(lambda im, s: (dem.append(s), (diem, 6))[1], lambda k: NS(size=(100, 200)), {k: (200, 400)}, viec, old, Path(o) / "diem_0of1.jsonl", log=lambda *a, **b: None)
            p = C.doc_diem(o)
            assert len(dem) == goi and p[k, "a"] == [2 * (5 if nguon == "cũ" else 9), 12]
            assert nguon in (Path(o) / "diem_0of1.jsonl").read_text(encoding="utf-8").splitlines()[0]


@ca(5, "lệnh thật thiếu cờ duyệt thì dừng trước khi nạp bất cứ gì")
def _():
    import z1
    from argparse import Namespace as N
    n = dict(fixture=False, approved_probe=False, approved_b=False, approved_score=False, out="/tmp/khong", repo="/tmp/khong2")
    for s in ("probe", "extract", "train", "gen"):
        dung(lambda: z1.a_pilot(N(stage=s, **n)), "CHƯA DUYỆT")
    dung(lambda: z1.a_pilot(N(stage="extract", **{**n, "approved_probe": True})), "CHƯA DUYỆT")
    dung(lambda: z1.a_score(N(**n)), "CHƯA DUYỆT")


# ── 6 · số học §6 ───────────────────────────────────────────────────────────────────
def seq(w0, pz, ids, reset=False):
    """pz(z, tiền tố) → phân phối. Cập nhật theo tiền tố: p_t = Σ w p_z; w ← w p_z(y_t) / p_t(y_t)."""
    w, p = list(w0), 1.0
    for t, y in enumerate(ids):
        q = [pz(z, ids[:t])[y] for z in range(len(w0))]
        pt = sum(a * b for a, b in zip(w, q))
        p *= pt
        if not reset:
            w = [a * b / pt for a, b in zip(w, q)]
    return p


@ca(6, "SEQ/RESET hai vùng: 0,41/0,25 khi cùng hướng; 0,09/0,25 khi ngược hướng")
def _():
    cung = lambda z, u: [.9, .1] if z == 0 else [.1, .9]
    for ids, s in (((0, 0), .41), ((0, 1), .09)):
        gan(seq([.5, .5], cung, ids), s, 1e-12)
        gan(seq([.5, .5], cung, ids, True), .25, 1e-12)


@ca(6, "SEQ cập nhật theo tiền tố = cộng trực tiếp trên mô hình giả có trạng thái nền ∅ và EOS; tổng xác suất mọi chuỗi bằng 1 (FP64 ≤ 1e-10)")
def _():
    r = random.Random(4)
    bang = {}

    def pz(z, u):
        if (z, u) not in bang:
            v = [math.exp(r.gauss(0, 1.5)) for _ in range(4)]          # id 0 = EOS
            bang[z, u] = [x / sum(v) for x in v]
        return bang[z, u]
    g, pi = .7, [.5, .2, .2, .1]
    w0 = [1 - g] + [g * p for p in pi]                                 # z = 0 là ∅ (giữ nền)
    T = 5
    chuoi = [u + (0,) for n in range(T) for u in itertools.product((1, 2, 3), repeat=n)] + list(itertools.product((1, 2, 3), repeat=T))
    tong = 0
    for y in chuoi:
        tt = sum(w * math.prod(pz(z, y[:t])[y[t]] for t in range(len(y))) for z, w in enumerate(w0))
        gan(seq(w0, pz, y), tt, 1e-10)
        tong += tt
    gan(tong, 1, 1e-10)


# ── 7 · đường Qwen thật trên mô hình tí hon ngẫu nhiên có sẵn trong máy ──────────────
def _ti_hon():
    import torch
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    try:
        from huggingface_hub import snapshot_download
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration, logging
        logging.set_verbosity_error()
        logging.disable_progress_bar()
        torch.manual_seed(0)                                          # lm_head không có trong checkpoint tí hon: khởi tạo cố định
        p = snapshot_download("trl-internal-testing/tiny-Qwen2_5_VLForConditionalGeneration", local_files_only=True)
        proc = AutoProcessor.from_pretrained(p, local_files_only=True, min_pixels=56 * 56, max_pixels=28 * 28 * 120)
        m = Qwen2_5_VLForConditionalGeneration.from_pretrained(p, local_files_only=True, dtype=torch.float32)
    except Exception as e:
        raise Blocked(f"BLOCKED_DEPENDENCY: {type(e).__name__}")
    from PIL import Image
    import z1_qwen as Q
    m.generation_config.repetition_penalty = 1.05
    e = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")
    m.generation_config.eos_token_id = [e]
    proc.tokenizer.eos_token = "<|im_end|>"
    R = Q.QwenRunner(m, proc, TAM.name, lambda r, o: r["goal"], "sys", {})
    r = random.Random(2)
    im = Image.new("RGB", (224, 336))
    for y in range(0, 336, 28):
        for x in range(0, 224, 28):
            im.paste(tuple(r.randrange(256) for _ in range(3)), (x, y, x + 28, y + 28))
    im.save(Path(TAM.name) / "gia.png")
    return R, dict(image="gia.png", goal="open the settings", history=[])


@ca(7, "Qwen tí hon: số ô, thứ tự raster sau hoàn nguyên cửa sổ, hidden = đầu vào LM head, đầu tắt trùng ID, gỡ sạch hook")
def _():
    import torch, torch.nn.functional as F, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    ctx = R.prompt(v)
    g = R.grid(ctx)
    ny, nx = g[1] // 2, g[2] // 2
    V = R.vis(ctx)
    assert V.shape == (ny * nx, R.W.shape[1]) and ny != nx
    from PIL import Image
    im, n = Image.open(R.data / v["image"]), ny * nx
    kq = Q.raster(R, ctx, ny, nx, range(n), im)
    assert kq[0] == n and kq[1] <= 1e-4 and kq[2] >= .99, kq
    assert len(R.m.model.visual.blocks) > 0 and torch.equal(R.vis(ctx), V)                  # đã trả lại các khối
    that_, sai = R.vis, torch.randperm(n, generator=torch.Generator().manual_seed(3))
    R.vis = lambda c, p=None: that_(c, p)[sai]                                              # thứ tự đầu ra sai ⇒ phải bị bắt
    kq = Q.raster(R, ctx, ny, nx, range(n), im)
    R.vis = that_
    assert kq[0] < n // 4 and kq[1] > .1, kq
    c2 = dict(ctx, pixel_values=ctx["pixel_values"].view(ny, nx, 4, -1).transpose(0, 1).reshape(n * 4, -1))   # processor xếp theo cột ⇒ phải bị bắt
    assert Q.raster(R, c2, ny, nx, [0], im)[2] < .9
    a = R.generate(ctx, None, max_new_tokens=8)
    hd = M.Head(V.shape[1], R.W.shape[1], "VIS")
    d = M.gop(M.feats(V, g), [0, 1])
    assert R.generate(ctx, lambda h: hd(h, d), max_new_tokens=8) == a
    h, lg = R._forward(ctx, a)
    assert (F.linear(h, R.W, R.b) - lg).abs().max() <= 1e-5
    full = R.m(**ctx).logits[0, -1]
    assert (full - lg[0]).abs().max() <= 1e-4 and Q.penal(R, ctx, a, lg).argmax(-1).tolist() == a
    assert not R.lm._forward_hooks and not R.lm._forward_pre_hooks
    assert R.gold_ids(" Click on ")[-1] == R.end and R.gold_ids(" Click on ") == R.gold_ids("Click on")


@ca(7, "Qwen tí hon: có phần dư, sinh dùng cache = tính lại đầy đủ từng bước, repetition penalty chạy sau phần dư đúng một lần")
def _():
    import torch, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    ctx = R.prompt(v)
    V, g = R.vis(ctx), R.grid(ctx)
    hd = M.Head(V.shape[1], R.W.shape[1], "VIS")
    f = M.feats(V, g)
    nen, khac = R.generate(ctx, None, max_new_tokens=8), 0
    for s, ma in ((1, [0, 1]), (1, [40, 41]), (2, [7])):
        hd.U.data = 40 * torch.randn(hd.U.shape, generator=torch.Generator().manual_seed(s)) / (R.W.norm(dim=1).mean() * 4)
        hd.requires_grad_(False)
        d = M.gop(f, ma)
        a = R.generate(ctx, lambda h: hd(h, d), max_new_tokens=8)
        h = R.teacher(ctx, a)
        lg = M.logits(R, h, hd(h, d))
        assert Q.penal(R, ctx, a, lg).argmax(-1).tolist() == a
        khac += a != nen
    assert khac >= 2


@ca(7, "Qwen tí hon: chạy trọn hàm probe B1 với trace tự tạo; trace lệch một ID, lệch lưới hay đổi repetition penalty thì dừng")
def _():
    import torch, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    R.generate = (lambda g: lambda c, f, **k: g(c, f, **{"max_new_tokens": 8, **k}))(R.generate)
    ctx = R.prompt(v)
    o = R.generate(ctx, None, output_scores=True, return_dict_in_generate=True)
    ids = o.sequences[0][ctx["input_ids"].shape[1]:].tolist()
    pos = [dict(argmax=int(s[0].argmax()), top=[[int(s[0].argmax()), float(s[0].max())]]) for s in o.scores]
    k = (1, 0)
    t = dict(P=[k], grid={k: R.grid(ctx)}, view={k: v}, base_ids={k: ids}, pos={k: pos})
    f = lambda R: M.Head(R.W.shape[1], R.W.shape[1], "VIS")
    with contextlib.redirect_stdout(io.StringIO()) as s:
        Q.probe(R, t, f)
    assert "raster 5/5" in s.getvalue() and f"argmax trùng {len(ids)}/{len(ids)}" in s.getvalue(), s.getvalue()
    dung(lambda: Q.probe(R, dict(t, base_ids={k: ids[:-1] + [ids[-1] + 1]}), f), "SAI ID")
    dung(lambda: Q.probe(R, dict(t, grid={k: [1, 2, 2]}), f), "LƯỚI LỆCH")
    R.m.generation_config.repetition_penalty = 1.0
    dung(lambda: Q.probe(R, t, f), "repetition_penalty")


@ca(7, "Qwen tí hon: học được bằng cùng hàm train/extract, trọng số nền không đổi")
def _():
    import torch, z1_model as M
    R, v = _ti_hon()
    g = R.grid(R.prompt(v))
    t = dict(P=[(1, 0), (2, 0)], giu={(1, 0)}, view={(1, 0): v, (2, 0): v}, grid={(1, 0): g, (2, 0): g}, G={(1, 0): [0, 1], (2, 0): [20]},
             D={(1, 0): [30]}, gold={(1, 0): "Click on the menu", (2, 0): "Tap search"})
    w0 = {n: p.clone() for n, p in R.m.named_parameters()}
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd, i = M.train(R, c, t["P"], "VIS", dict(M.CFG, lr=.02, epoch=60), "cpu")
    assert i["log"][-1]["loss"] < i["log"][0]["loss"] - .5
    assert all(torch.equal(w0[n], p) and p.grad is None for n, p in R.m.named_parameters())


def main(repo=None):
    import torch
    torch.set_num_threads(4)
    n = dict(PASS=0, FAIL=0, BLOCKED=0)
    for muc, ten, f, can in CA:
        t0 = time.time()
        try:
            if can and not repo:
                raise Blocked("BLOCKED_INPUT: thiếu --repo")
            f(repo) if can else f()
            st, w = "PASS", ""
        except Blocked as e:
            st, w = "BLOCKED", f" · {e}"
        except BaseException as e:
            st, w = "FAIL", f" · {type(e).__name__}: {e}"
        n[st] += 1
        print(f"{st:7} §4.{muc} {ten} · {time.time() - t0:.1f} s{w}", flush=True)
    print(f"[selftest] {n}")
    if n["FAIL"]:
        raise Stop(1)
````

### kiem_that.py

````python
# -*- coding: utf-8 -*-
"""Kiểm đường dữ liệu thật trên CPU, không nạp mô hình: tokenizer cục bộ, độ dài, bộ đếm trên câu nền, số cặp phải chấm.
Chạy: python -B kiem_that.py REPO SNAPSHOT_QWEN"""
import os, statistics as st, sys, time
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import z1, z1_score as C, z1_sum as S
repo, snap = sys.argv[1:3]
t, *_ = z1.that(repo)
sys.path.insert(0, repo + "/harness")
from metric_exec import canon_action
L = t["nhom"]["L"]
gen = {(a, k, h): t["base"][k] for a in S.ARMS for k in L for h in "GD"}
viec = C.cap(gen, t["base"], L)
old = C.cu(t["Q"], set(viec))
print(f"câu nền L: {len(viec)} cặp duy nhất, {len(old)} cặp đã có điểm cũ, {sum(v is None for v in old.values())} không có toạ độ")
r = S.report(S.table(L, gen, t["base"], old, t["box"], lambda s: canon_action(s, strict_back=True)), t["nhom"], t["pkg"], 200)
n = r["L"]["dem"]["BASE"]
print(f"BASE trên L (điểm cũ, điểm trong hộp thuần): trúng G {n['g']}/142 · trúng D {n['d']}/142 · ngoài cả hai {n['ngoai']} · PairHit {n['pair']}")
assert all(r["L"]["dem"][a] == n for a in S.ARMS) and n["pair"] == n["doi_cau"] == 0
nG, nD = [len(t["G"][k]) for k in t["P"]], [len(t["D"][k]) for k in L]
print(f"ô mỗi hộp, trung vị: G trên P {st.median(nG)} · G trên L {st.median(len(t['G'][k]) for k in L)} · D trên L {st.median(nD)} · tỉ lệ ô G/toàn màn trung vị "
      f"{st.median(len(t['G'][k]) * 4 / t['grid'][k][1] / t['grid'][k][2] for k in t['P']):.4f}")
from transformers import AutoTokenizer
tk = AutoTokenizer.from_pretrained(snap, local_files_only=True)
enc = lambda s: tk(s, add_special_tokens=False)["input_ids"]
dau = "<|im_start|>assistant\n"
ids = {k: enc(t["gold"][k]) + [tk.convert_tokens_to_ids("<|im_end|>")] for k in t["P"]}
gop = sum(enc(dau + t["gold"][k] + "<|im_end|>") == enc(dau) + ids[k] for k in t["P"])
d = [len(v) for v in ids.values()]
print(f"tokenizer {tk.vocab_size} · câu chuẩn P gồm EOS: tổng {sum(d)} token, trung vị {st.median(d)}, dài nhất {max(d)} · mã hoá riêng = mã hoá trong template {gop}/610")
Z = [t["grid"][k][1] * t["grid"][k][2] // 4 for k in t["P"]]
print(f"ô mỗi ảnh: trung vị {st.median(Z)}, lớn nhất {max(Z)} · cache dự kiến {(sum(d) * 2048 + (610 + 3 * 142) * 4098) * 4 / 2**20:.0f} MiB (H = Hv = 2048, FP32)")
print("token câu nền L: trung vị", st.median(len(t["base_ids"][k]) for k in L))
````

### kaggle_b/make_nb.py

````python
# -*- coding: utf-8 -*-
"""Dựng gói Kaggle cho Z1 pha B. CHỈ dựng tệp trên máy, không đẩy lên. Chạy: python make_nb.py REPO probe|full"""
import hashlib, json, shutil, sys
from pathlib import Path
H = Path(__file__).resolve().parent
REPO, DEN = Path(sys.argv[1]).resolve(), sys.argv[2]
assert DEN in ("probe", "full")
sys.path.insert(0, str(H.parent))
import z1_data as D
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
TEP = list(D.rw1(REPO).HASH) + [D.TRACE, "_scripts/rw1_2712/rw1_data.py", "harness/build_branch_data.py", "harness/score_run.py", "harness/metric_exec.py",
                               "harness/a11y_inventory.py"]
ds, kn = H / "ds", H / f"k_{DEN}"
for d in (ds, kn):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
M = {}                                                                # tên phẳng trong dataset → đường dẫn trong REPO rút gọn
for t in TEP:
    n = t.replace("/", "__")
    shutil.copyfile(REPO / t, ds / n)
    M[n] = t
for p in sorted(H.parent.glob("z1*.py")):
    shutil.copyfile(p, ds / p.name)
HS = {p.name: sha(p) for p in sorted(ds.iterdir())}
U = "trangphuongngoc"
(ds / "dataset-metadata.json").write_text(json.dumps({"title": "z1-b-ds", "id": f"{U}/z1-b-ds", "licenses": [{"name": "other"}], "isPrivate": True}, indent=1))
BASE = {"model-00001-of-00002.safetensors": "41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8",
        "model-00002-of-00002.safetensors": "365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4",
        "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "preprocessor_config.json": "f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0",
        "chat_template.json": "ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96",
        "generation_config.json": "533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9"}
c0 = '''import subprocess, sys, os, time, glob, json, shutil, hashlib, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import transformers, peft, torch; print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), torch.cuda.get_device_name(0)); assert (transformers.__version__, peft.__version__) == ('5.20.2', '0.21.2')" \'\'\') == 0, "DUNG: moi truong"
import torch; NGPU = torch.cuda.device_count(); assert NGPU >= 1
'''
c1 = f'''W = "/kaggle/working"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/sa3_mau.py", recursive=True) if "/notebooks/" not in p]; assert len(D) == 1, D; D = D[0]
G = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/z1_model.py", recursive=True) if "/notebooks/" not in p]; assert len(G) == 1, G; G = G[0]
R = "/kaggle/temp/repo"; C = "/kaggle/temp/z1"; os.makedirs(C, exist_ok=True)
for f, h in {HS!r}.items():
    assert sha(f"{{G}}/{{f}}") == h, f"DUNG: {{f}} lech hash"
for f, t in {M!r}.items():
    os.makedirs(os.path.dirname(f"{{R}}/{{t}}"), exist_ok=True); shutil.copyfile(f"{{G}}/{{f}}", f"{{R}}/{{t}}")
for p in glob.glob(f"{{G}}/z1*.py"): shutil.copy(p, C)
assert len(glob.glob(f"{{D}}/images/*.png")) == 1000
print("goi du lieu OK", flush=True)
from huggingface_hub import snapshot_download
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
Q = snapshot_download("Qwen/Qwen2.5-VL-3B-Instruct", revision="66285546d2b821cf421d4f5eb2576359d3770cd3")
for f, h in {BASE!r}.items():
    assert sha(f"{{Q}}/{{f}}") == h, f"DUNG: {{f}} lech ban tren may"
ENV = {{**os.environ, "TQDM_DISABLE": "1", "PYTHONUNBUFFERED": "1", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}}
M = "/kaggle/temp/s1_merged"
r = subprocess.run([sys.executable, f"{{D}}/grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", M], cwd=W, capture_output=True, text=True, env={{**ENV, "CUDA_VISIBLE_DEVICES": "0"}})
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa S1 loi"
def chay(viec):
    """viec: [(ten log, gpu, doi so z1.py)], chay song song; tra ve True neu moi tien trinh thoat 0."""
    P = [(n, subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/z1.py", *a], cwd=W, stdout=open(f"{{W}}/{{n}}.log", "a"), stderr=subprocess.STDOUT, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(g)}})) for n, g, a in viec]
    while any(p.poll() is None for _, p in P):
        time.sleep(60)
        for n, _ in P:
            L = [l.strip() for l in open(f"{{W}}/{{n}}.log", errors="ignore") if l.strip()]
            print(f"{{(time.time()-T_NB)/60:6.1f}} phut · {{n}} · {{L[-1][:160] if L else 'chua co dong'}}", flush=True)
        if time.time() - T_NB > 5 * 3600: [p.terminate() for _, p in P]
    for n, p in P:
        print(f"--- {{n}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/{{n}}.log", errors="ignore").read()[-5000:], flush=True)
    return all(p.returncode == 0 for _, p in P)
O = f"{{W}}/z1_b"
NEN = ["--repo", R, "--data", D, "--processor", Q, "--merged", M, "--adapter", f"{{D}}/sft_final", "--device", "cuda:0", "--out", O]
'''
c2 = '''OK = chay([("audit", 0, ["audit", "--repo", R, "--out", f"{W}/audit"])]) and chay([("probe", 0, ["pilot", "--stage", "probe", "--approved-probe", *NEN])])
print("probe", OK, flush=True)
'''
c3 = '''OK = OK and chay([("extract", 0, ["pilot", "--stage", "extract", "--approved-b", *NEN])])
OK = OK and chay([("train", 0, ["pilot", "--stage", "train", "--approved-b", "--resume", *NEN])])
OK = OK and chay([(f"gen_{i}", i, ["pilot", "--stage", "gen", "--approved-b", "--resume", "--shard", f"{i}/{NGPU}", *NEN]) for i in range(NGPU)])
print("sinh", OK, flush=True)
'''
c4 = '''if OK:
    UG = snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
    OK = chay([(f"score_{i}", i, ["score", "--approved-score", "--repo", R, "--data", D, "--run", O, "--uground", UG, "--shard", f"{i}/{NGPU}"]) for i in range(NGPU)])
OK = OK and chay([("summarize", 0, ["summarize", "--repo", R, "--run", O])])
'''
c5 = '''with zipfile.ZipFile(f"{W}/z1_b_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{O}/**", recursive=True) + glob.glob(f"{W}/*.log") + glob.glob(f"{W}/audit/*"):
        if os.path.isfile(p) and not p.endswith("cache.pt"): z.write(p, os.path.relpath(p, W))
if os.path.exists(f"{O}/cache.pt"): os.remove(f"{O}/cache.pt")
print("zip", os.path.getsize(f"{W}/z1_b_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem log"
'''
cs = (c0, c1, c2, c5) if DEN == "probe" else (c0, c1, c2, c3, c4, c5)
for i, c in enumerate(cs):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cs)]}
T = f"z1-b-{DEN}-27-12"
(kn / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
(kn / "kernel-metadata.json").write_text(json.dumps({"id": f"{U}/{T}", "title": T, "code_file": f"{T}.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{U}/sa3-mau-train-v3", f"{U}/z1-b-ds"], "competition_sources": [], "kernel_sources": []}, indent=1))
print("ok", len(HS), "tệp", sum(p.stat().st_size for p in ds.iterdir()) // 2**20, "MiB")
````

### chan_doan_raster.py

````python
# -*- coding: utf-8 -*-
"""Chẩn đoán lỗi probe raster 2/5 tại (99, 2): thứ tự ô sai thật hay phép kiểm sai. CPU, chỉ tháp ảnh gốc, chỉ đọc."""
import json, sys, time, glob, torch
from pathlib import Path
from PIL import Image
from safetensors import safe_open
from transformers import AutoProcessor, AutoConfig
from transformers.models.qwen2_5_vl.modeling_qwen2_5_vl import Qwen2_5_VisionTransformerPretrainedModel as VT
torch.set_num_threads(8)
S = glob.glob(str(Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/*"))[0]
cfg = AutoConfig.from_pretrained(S).vision_config
v = VT._from_config(cfg, dtype=torch.float32).eval()
sd = {}
with safe_open(S + "/model-00001-of-00002.safetensors", "pt") as f:
    for k in f.keys():
        if k.startswith("visual."): sd[k[7:]] = f.get_tensor(k).float()
print("nạp:", v.load_state_dict(sd, strict=False), "· full-attention ở lớp", v.fullatt_block_indexes, flush=True)
proc = AutoProcessor.from_pretrained(S, min_pixels=200704, max_pixels=1003520)
img = Image.open(sys.argv[1]).convert("RGB")
x = proc.image_processor(images=[img], return_tensors="pt")
px, thw = x["pixel_values"], x["image_grid_thw"]
ny, nx = int(thw[0, 1]) // 2, int(thw[0, 2]) // 2; n = ny * nx
print("ô", ny, "×", nx, "· ảnh", img.size, flush=True)
def vis(p):
    with torch.no_grad(): o = v(p, grid_thw=thw)
    return o if torch.is_tensor(o) else o.pooler_output
def doi(z):
    q = px.clone(); q[4*z:4*z+4] = -q[4*z:4*z+4] + .7; return q
# --- 1. bỏ mọi khối attention/MLP: mỗi ô đầu ra chỉ phụ thuộc pixel của một ô ⇒ kiểm chính xác thứ tự cho mọi ô
bl = v.blocks; v.blocks = torch.nn.ModuleList()
V = vis(px)
g = torch.Generator().manual_seed(0); pi = torch.randperm(n, generator=g)
idx = (pi[:, None] * 4 + torch.arange(4)).reshape(-1)
print("1a. hoán vị ngẫu nhiên các ô đầu vào ⇒ đầu ra hoán vị y hệt: lệch lớn nhất", float((vis(px[idx]) - V[pi]).abs().max()))
dung = 0
for z in range(0, n, 7):
    d = (vis(doi(z)) - V).norm(dim=1); dung += int(d.argmax()) == z and int((d > 0).sum()) == 1
print(f"1b. đổi một ô ⇒ đúng một ô đầu ra đổi và là chính nó: {dung}/{len(range(0, n, 7))}", flush=True)
v.blocks = bl
# 1c. ô z trong pixel_values có phải ô raster z của ảnh: dựng lại từ ảnh đã resize
R = torch.arange(n).view(ny, nx).float()
im2 = Image.fromarray((R / n * 255).byte().numpy()).resize((nx * 28, ny * 28), 0).convert("RGB")
p2 = proc.image_processor(images=[im2], return_tensors="pt"); m = p2["pixel_values"].view(n, 4, -1).mean((1, 2))
print("1c. processor xếp ô theo raster: lưới", p2["image_grid_thw"].tolist(), "· độ sáng tăng dần theo z:", bool((m[1:] >= m[:-1] - 1e-4).all()), flush=True)
# --- 2. tháp đầy đủ, đúng năm ô của probe
t = time.time(); V = vis(px); nm = V.norm(dim=1)
print(f"2. chuẩn vector ô: trung vị {nm.median():.1f} · lớn nhất {nm.max():.1f} · {time.time()-t:.0f} s/lượt", flush=True)
yx = lambda z: (z // nx, z % nx)
ds = {}
for z in [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1]:
    d = (vis(doi(z)) - V).norm(dim=1); ds[z] = d; a = int(d.argmax()); r = d / nm
    print(f"  ô {yx(z)}: |ΔV| tại ô {d[z]:.1f}, hạng {int((d > d[z]).sum()) + 1}/{n} · lớn nhất ở {yx(a)} = {d[a]:.1f} (chuẩn gốc {nm[a]:.1f}) · "
          f"tương đối: tại ô {r[z]:.2f}, hạng {int((r > r[z]).sum()) + 1} · đạt argmax: {a == z} · pixel ô gốc lệch chuẩn {px[4*z:4*z+4].std():.3f}", flush=True)
torch.save(dict(V=V, ds=ds, ny=ny, nx=nx), sys.argv[2])
````

### kiem_raster_that.py

````python
# -*- coding: utf-8 -*-
"""Chạy đúng hàm z1_qwen.raster mới trên tháp ảnh thật (trọng số gốc, CPU) với chín ảnh của probe."""
import glob, json, sys, types, torch
from pathlib import Path
from PIL import Image
from safetensors import safe_open
from transformers import AutoProcessor, AutoConfig
from transformers.models.qwen2_5_vl.modeling_qwen2_5_vl import Qwen2_5_VisionTransformerPretrainedModel as VT
import z1_qwen as Q
S = glob.glob(str(Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/*"))[0]
v = VT._from_config(AutoConfig.from_pretrained(S).vision_config, dtype=torch.float32).eval()
with safe_open(S + "/model-00001-of-00002.safetensors", "pt") as f:
    v.load_state_dict({k[7:]: f.get_tensor(k).float() for k in f.keys() if k.startswith("visual.")})
pr = AutoProcessor.from_pretrained(S, **Q.PIX)
def vis(ctx, p=None):
    with torch.no_grad(): o = v(ctx["pixel_values"] if p is None else p, grid_thw=ctx["image_grid_thw"])
    return o.pooler_output if not torch.is_tensor(o) else o
R = types.SimpleNamespace(m=types.SimpleNamespace(model=types.SimpleNamespace(visual=v)), vis=vis)
for p in sys.argv[1:]:
    im = Image.open(p); c = pr.image_processor(images=[im.convert("RGB")], return_tensors="pt")
    g = c["image_grid_thw"][0].tolist(); ny, nx = g[1] // 2, g[2] // 2
    print(Path(p).name, g, Q.raster(R, c, ny, nx, [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1], im), "· số khối trả lại", len(v.blocks), flush=True)
````

### doc_lap_b.py

````python
# -*- coding: utf-8 -*-
"""Tính lại kết quả Z1 B từ tệp thô, không dùng z1_sum/z1_model. Thêm chẩn đoán học. Chỉ đọc."""
import json, sys, statistics as st
from pathlib import Path
from collections import Counter, defaultdict
R = Path(sys.argv[1]); REPO = Path(sys.argv[2]); sys.path.insert(0, str(Path(__file__).parent))
import z1; import z1_data as D
task, tap, vao = z1.that(str(REPO))
L, box, base = task["nhom"]["L"], task["box"], task["base"]
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
gen = [r for i in "01" for r in J(R / f"gen_{i}of2.jsonl")]
diem = {((r["episode_id"], r["step_id"]), r["sent"]): r["diem"] for i in "01" for r in J(R / f"diem_{i}of2.jsonl")}
print("câu", len(gen), "· bộ ba khoá duy nhất", len({(r['nhanh'], r['episode_id'], r['step_id'], r['huong']) for r in gen}), "· cặp điểm", len(diem), "· nguồn điểm", Counter(r["nguon"] for i in "01" for r in J(R / f"diem_{i}of2.jsonl")))
print("kết thúc", Counter(r["het"] for r in gen), "· câu rỗng", sum(not r["text"] for r in gen))
print("kiểu box:", type(box), str(next(iter(box.items())))[:200])
T = {(r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"]): r["text"] for r in gen}
def trong(p, b): return p is not None and b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]
def hop(k, h):
    b = box[k]; return b[h] if isinstance(b, dict) else b["GD".index(h)]
for a in ("BASE", "XY", "VIS", "SHUFFLE"):
    c = Counter()
    for k in L:
        s = {h: base[k] if a == "BASE" else T[a, k, h] for h in "GD"}
        p = {h: diem.get((k, s[h])) for h in "GD"}
        c["G→G"] += trong(p["G"], hop(k, "G")); c["D→D"] += trong(p["D"], hop(k, "D")); c["cả hai"] += trong(p["G"], hop(k, "G")) and trong(p["D"], hop(k, "D"))
        c["G→D"] += trong(p["G"], hop(k, "D")); c["D→G"] += trong(p["D"], hop(k, "G"))
        c["câu G≠D"] += s["G"] != s["D"]; c["câu G≠nền"] += s["G"] != base[k]; c["câu D≠nền"] += s["D"] != base[k]
    print(a, dict(c))
print("\nVIS, các bước câu D khác câu nền:")
for k in L:
    s = T["VIS", k, "D"]
    if s != base[k]:
        p = diem.get((k, s)); print(" ", k, "→D" if trong(p, hop(k, "D")) else ("→G" if trong(p, hop(k, "G")) else "ngoài"), "|", len(base[k].split()), "→", len(s.split()), "từ")
tj = json.loads((R / "train.json").read_text(encoding="utf-8"))
print("\nloss trung bình theo epoch · chuẩn dh/h epoch cuối · chuẩn gradient trước clip")
n = {k: 0 for k in ("nen", "G", "D", "SHUFFLE_G")}; N = 0
for w, v in tj.items():
    e = defaultdict(list)
    for l in v["log"]: e[l["ep"]].append(l)
    print(w, [round(sum(x["loss"] * x["n"] for x in e[i]) / sum(x["n"] for x in e[i]), 4) for i in sorted(e)], "·", round(st.mean(x["dh"] / x["h"] for x in e[2]), 5), "·",
          {g: round(st.median(x["grad"][g] for x in v["log"]), 3) for g in v["log"][0]["grad"]}, "· CE giữ lại", {a: round(b, 4) for a, b in v["ce_tf_giu_lai"].items()})
for arm in ("VIS", "XY"):
    m = [len(task["splits"][f][1]) for f in range(5)]
    print(arm, "CE giữ lại gộp trên L:", {q: round(sum(tj[f"{arm}_{f}"]["ce_tf_giu_lai"][q] * m[f] for f in range(5)) / sum(m), 4) for q in tj[f"{arm}_0"]["ce_tf_giu_lai"]})
print("lệch tráo:", {h: round(st.median(r["lech_trao"] for r in gen if r["nhanh"] == "SHUFFLE" and r["huong"] == h), 3) for h in "GD"})
````

END-OUTPUT-Z1-2712-v1
