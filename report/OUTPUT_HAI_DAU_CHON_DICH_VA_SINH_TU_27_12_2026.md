PHA = B | TRẠNG THÁI = trace đủ 1.000 bước xong, U = 66; cặp G/D đếm bằng bộ lọc `terms` TỰ VIẾT, không phải nguyên văn phụ lục | GPU đã dùng = Kaggle T4, khoảng 1,2 giờ, 0 đồng | TRAIN thật = không | DEV = không | CONFIRM = không

# OUTPUT · RW1 (`region_word_v1`) · pha A và B, 27/12/2026

"TRAIN thật = không" nghĩa là không huấn luyện: không cập nhật trọng số nào. Pha B có nạp mô hình 3B để suy luận. Dữ liệu TRAIN-v3 thật **có** được đọc để đếm.

| việc | trạng thái |
|---|---|
| Viết mã | xong cả A và đường đo B; phần huấn luyện C và D chưa viết (chỉ có hai đầu, loss, `d_simple`) |
| Chạy fixture | xong, 23/23 ca tự kiểm đạt |
| Chạy trên dữ liệu thật (đếm, tokenizer thật) | 14/18 dòng đối chiếu đạt, 4 dòng `BLOCKED_TERMS`, 0 dòng trượt |
| Chạy SFT-cont thật (pha B) | 1.000/1.000 bước, chỉ greedy; 1 bước logit nền hỏng |
| Cập nhật trọng số | không |

## 0. Pha B: kết quả

Người dùng duyệt B và cho phép tải Hugging Face trong chat ngày 27/12. Kernel riêng tư `trangphuongngoc/rw1-b-27-12`, bản 2, một T4, FP16, torch 2.11.0+cu130, transformers 5.20.2, peft 0.21.2. Qwen gốc đúng revision `66285546…`, hash trùng bản trên máy.

```
Hàng | Tổng | Chạm đạt | Chạm sai | Không chạm | Back | Số package
Tất cả khoá có đầu ra hợp lệ | 999 | 382 | 239 | 378 | 39 | 368
Có mở đầu đủ điều kiện chữ | 655 | 368 | 204 | 83 | 2 | 284
Có ít nhất một vị trí đúng cửa sổ | 655 | 368 | 204 | 83 | 2 | 284
Có argmax nền và ≥2 ứng viên trong C | 653 | 368 | 202 | 83 | 2 | 283
Đạt biên theo hạng 1/2 toàn từ vựng và điều kiện trên | 185 | 106 | 66 | 13 | 2 | 123
Đạt biên với đối thủ trong C và điều kiện trên | 183 | 104 | 66 | 13 | 2 | 122
U = 66 · cận trên 10.61 điểm trên 622 bước chạm · bước đúng có thể bị đổi 104
  cặp pair_token CHƯA ĐO CHƯA ĐO None
  cặp pair_grid CHƯA ĐO CHƯA ĐO None
  cặp pair_teacher_top16 CHƯA ĐO CHƯA ĐO None
  cặp pair_greedy_top16 CHƯA ĐO CHƯA ĐO None
  cặp pair_greedy_top16 và đạt biên CHƯA ĐO CHƯA ĐO None
CẢNH BÁO: BASE_NUMERIC_ERROR: 1 bước logit nền hỏng, RW1 trả nền nên không tính vào U; BLOCKED_TERMS: số cặp là CHƯA ĐO · lệch cache 0
```

**Trạng thái theo B3:** `NO_REACHABLE_ERROR` và `BELOW_1PP_CEILING` không xảy ra (U = 66 ≥ 7). Với bộ lọc tự viết, `NO_SWAP_SUPPORT` và `NO_MATCHED_GREEDY_PAIR` cũng không xảy ra (20 cặp). Theo đúng chữ của ACTION thì trạng thái là `FEASIBLE_TO_REVIEW`, nhưng số cặp quá ít, xem dưới. Log ở trên ghi CHƯA ĐO vì lệnh `summarize` chạy không kèm bộ lọc.

- **U = 66/622 bước**, cận trên 10,61 điểm trên TRAIN-v3. Cận này giả sử sửa đúng hết và không làm hỏng câu nào. Không ngoại suy sang DEV hay test.
- **104 bước đang đúng cũng có thể bị đổi**, nhiều hơn số bước sai đổi được. Đổi ngẫu nhiên sẽ lỗ.
- Bước không chạm có thể bị đổi: 13/378, trong đó Back 2/39.

**Chẩn đoán thêm, làm sau khi đóng trace.** Tại các chỗ đổi được, tôi xem trong 8 mẫu đã lưu có mẫu nào bắt đầu bằng đúng tiền tố nối ID đối thủ không, và mẫu đó đạt hay không:

| | Bước đổi được | Có mẫu đi qua chỗ đổi | Có mẫu đạt | Có mẫu không đạt |
|---|---|---|---|---|
| Đang sai | 66 | 57 | 13 | 49 |
| Đang đúng | 104 | 85 | 74 | 13 |

- Trong 57 bước sai có mẫu để xem, chỉ 13 bước có ít nhất một mẫu đạt. Nếu 13 bước đó là toàn bộ phần sửa được thì mức tăng tối đa khoảng 2,1 điểm trên TRAIN-v3. Phần lớn chỗ đổi được dẫn tới một câu khác nhưng vẫn không đạt.
- Đây là chỉ báo, không phải cận: đuôi câu do lấy mẫu chứ không phải greedy sau khi đổi ID, và 9 bước không có mẫu nào để xem.

**Hao hụt cặp G/D** (bộ lọc `terms_tu_viet.json`, trace và lưới ảnh thật, CPU):

| Bước lọc | Số cặp | Package | Fold 0 đến 4 |
|---|---|---|---|
| Nhãn sớm (A2) | 183 | 118 | 28 / 36 / 45 / 44 / 30 |
| `pair_text` | 183 | 118 | 28 / 36 / 45 / 44 / 30 |
| `pair_token` | 177 | 113 | 27 / 34 / 45 / 41 / 30 |
| `pair_grid` | 117 | 88 | 20 / 21 / 30 / 29 / 17 |
| Cùng tiền tố với greedy | 101 | 76 | 16 / 19 / 28 / 22 / 16 |
| `pair_greedy_top16` | 20 | 20 | 4 / 0 / 10 / 5 / 1 |
| và đạt biên | 4 | 4 | 0 / 0 / 3 / 1 / 0 |

- **Chỗ mất chính:** từ của D không nằm trong top 16 ở 80/101 cặp, G và D trùng ô ảnh sau gộp ở 60/177 cặp.
- **`pair_teacher_top16` nằm trong khoảng 20 đến 36.** Khi tiền tố trùng greedy thì điểm teacher chính là điểm greedy (20 cặp). 16 cặp khác tiền tố chưa đo; nếu đạt hết cũng chỉ thêm 16.
- **Không cặp nào trong 20 cặp thuộc 66 bước sai đổi được.** Bốn cặp đạt biên đều là bước đang đúng.
- Kết luận không phụ thuộc bộ lọc. Hai bộ lọc khác cho 22 và 20 cặp `pair_greedy_top16`, 3 và 4 cặp đạt biên, đều 0 cặp thuộc 66 bước.

**Phân tích thêm cho người thiết kế** (`phan_tich_them.py`, làm sau khi đóng trace):

```
1) Bước chạm sai, lý do không đổi được (một bước một nhóm):
   {'câu không mở như chạm': 35, 'cách biệt vượt ln(5/3)': 136, 'ĐỔI ĐƯỢC': 66, 'không đủ ứng viên': 2, 'logit nền hỏng': 1}
2) Độ nhạy theo rho (K=16 giữ nguyên; chỉ để thiết kế lại, ACTION cấm tự nới):
   rho 0.1  biên 0.201: sai 23 · đúng 44 · không chạm 8 · tỉ lệ sai trong nhóm chạm đổi được 0.343
   rho 0.25 biên 0.511: sai 66 · đúng 104 · không chạm 13 · tỉ lệ sai trong nhóm chạm đổi được 0.388
   rho 0.4  biên 0.847: sai 98 · đúng 158 · không chạm 20 · tỉ lệ sai trong nhóm chạm đổi được 0.383
   rho 0.5  biên 1.099: sai 114 · đúng 197 · không chạm 23 · tỉ lệ sai trong nhóm chạm đổi được 0.367
   rho 0.6  biên 1.386: sai 133 · đúng 226 · không chạm 30 · tỉ lệ sai trong nhóm chạm đổi được 0.370
   rho 0.75 biên 1.946: sai 161 · đúng 267 · không chạm 35 · tỉ lệ sai trong nhóm chạm đổi được 0.376
   rho 0.9  biên 2.944: sai 196 · đúng 331 · không chạm 43 · tỉ lệ sai trong nhóm chạm đổi được 0.372
   (tỉ lệ sai trong nhóm mở như chạm: 0.354)
3) Tại chỗ đổi được (biên ln(5/3)), so từ nền và từ đối thủ với câu chuẩn:
   đang sai {'bước': 66, 'có đối thủ là từ nội dung': 64, 'có đối thủ nội dung trong câu chuẩn, nền thì không': 19, 'mọi chỗ đổi: nền trong câu chuẩn, đối thủ thì không': 8}
   đang đúng {'bước': 104, 'có đối thủ là từ nội dung': 99, 'có đối thủ nội dung trong câu chuẩn, nền thì không': 4, 'mọi chỗ đổi: nền trong câu chuẩn, đối thủ thì không': 18}
```

- **Khoảng cách logit không phân biệt được bước sai với bước đúng.** Tỉ lệ bước sai trong nhóm đổi được là 0,34 đến 0,39 ở mọi rho đã xét, gần bằng tỉ lệ 0,354 của cả nhóm mở như chạm. Nới rho tăng số bước chạm tới được nhưng tăng cả hai phía theo cùng tỉ lệ. Toàn bộ khả năng phân biệt phải đến từ P và A.
- **19/66 bước sai** có từ đối thủ nằm trong câu chuẩn trong khi từ nền thì không; ở phía đang đúng con số này là 4/104. So từ ở đây là khớp phần đầu của từ, nên chỉ là ước lượng thô.
- **136/240 bước sai** có mở đầu phù hợp nhưng nền quá tự tin (cách biệt vượt ln(5/3)); 35 bước không mở như chạm.
- **37/240 bước sai có câu nền trùng từng từ với câu chuẩn** (4 bước trong số 66 bước đổi được). Ở các bước này câu đã đúng chữ nhưng bộ trỏ vẫn không đạt, nên đổi từ không phải cách sửa đúng.
- `runs/rw1/buoc_doi_duoc.jsonl` liệt kê cả 170 bước chạm đổi được: câu nền, câu chuẩn, vị trí, từ nền, từ đối thủ, khoảng cách logit, số mẫu đi qua và số mẫu đạt.

**Độ tin cậy.** Hoà adapter: max|Δlogit| 0,0898 (ngưỡng 0,15), greedy trùng 8/8. Greedy có trace trùng greedy thường từng ID ở 9/9 bước kiểm. Câu greedy trùng câu đã lưu 1.000/1.000. 312 bước đầu trùng tuyệt đối với lượt chạy trước, cả ID lẫn điểm. Đỉnh bộ nhớ 7,63 GiB, trace 5,0 MiB, phần trace đủ gồm hoà và kiểm nền mất 46 phút.

**Lượt đầu và chỗ nới quy tắc.** Bản 1 của kernel dừng ở bước `638_0` vì logit nền NaN dưới FP16. Đây là lỗi có sẵn của SFT-cont: câu đã lưu từ 11/11 của bước này là 96 dấu `!`. ACTION yêu cầu dừng khi logit nền hỏng. Người dùng đồng ý nới thành: đánh dấu bước đó, giữ nguyên ID nền, không tính vào U, báo `BASE_NUMERIC_ERROR`, quá 5 bước thì dừng. Bản 2 chỉ gặp đúng một bước này.

**Vị trí trong repo sau khi commit:** báo cáo này ở `report/`, mã ở `_scripts/rw1_2712/`, trace và log ở `runs/rw1/`. Các đường dẫn `/mnt/d/Master/_region_word_2712` trong log là chỗ chạy gốc.

## 1. Kết quả pha A

**RW1 chưa có số nào về hiệu quả.** Pha A cho biết mã làm đúng đặc tả và dữ liệu khớp mốc.

**Cận trên đọc được ngay từ câu đã lưu.** Bảng B3 cần trace thật, riêng hàng "mở đầu đủ điều kiện chữ" tính được từ chữ:

| | Tổng | Chạm đạt | Chạm sai | Không chạm | Back | Số package |
|---|---|---|---|---|---|---|
| Số bước | 1.000 | 382 | 240 | 378 | 39 | 369 |
| Có mở đầu đủ điều kiện chữ | 655 | 368 | 204 | 83 | 2 | 284 |
| và câu có từ thứ 3 trở đi | 653 | 368 | 202 | 83 | 2 | CHƯA ĐO |

- U không thể vượt 204 trên 622 bước. Đây là cận rất lỏng: chưa lọc theo top 16, theo C và theo biên ln(5/3). Xem §0 cho số đo trên trace thật.
- 368/382 bước chạm đang đúng cũng nằm trong vùng can thiệp, nên RW1 có thể làm hỏng câu đúng. Chỉ 2/39 bước Back bị ảnh hưởng.

**Bão hoà có thể làm `L_swap` mất tác dụng.** Khi C có đúng hai ứng viên và cả hai lần ép G, D đều chạm rho, Δ = 0,8473 nhưng gradient theo A bằng 0 (2,5e−18, sau khi chiếu lên hướng giữ chuẩn hoá). Với ba ứng viên, cùng tình huống cho gradient khác 0 (0,0268). Đúng như A8 cảnh báo; khi chạy C phải báo tỉ lệ này.

## 2. Phần bị chặn: bộ lọc `terms`

Tôi nhận ACTION dưới dạng 9 ảnh chụp màn hình. Ảnh cuối cắt mã phụ lục ngay sau dòng `K={k for k,r in T.items() ...}`, dòng kế tiếp (`E=rows(...descriptors_trueD...)`) chỉ thấy một nửa. Phần sau, gồm định nghĩa `terms`, không có trong ảnh. Vì thế:

- `reference_audit.py` nguyên văn **chưa chạy**. Thay vào đó có `doi_chieu_doc_lap.py`, mã đếm viết riêng, không import RW1; nó cho cùng kết quả ở bảy dòng đếm chính không cần `terms`.
- Tôi đã thử dựng lại `terms` bằng các danh sách từ dừng thường gặp và các danh sách có sẵn trong repo. Không cấu hình nào ra đủ 286 / 216 / 176 / 7 / 32. Gần nhất: 286 / 215 / 182 / 8 / 32. Tôi dừng ở đó, vì chỉnh tiếp là ép số cho khớp.
- Mã đọc `terms` từ một tệp JSON (`--terms`). Không có tệp thì các dòng phụ thuộc ghi `BLOCKED_TERMS`.

Theo yêu cầu của người dùng, việc đếm cặp dùng bộ lọc tự viết: từ dài từ 3 ký tự, không chứa chữ số, không thuộc {button, icon, option, tab, text, image}. Tôi chọn bản này vì nó gần các số kỳ vọng nhất trong những bản đã thử, tức là có nhìn vào số kỳ vọng. Hai bộ lọc khác được đếm kèm để xem độ nhạy (`dem_cap.py`). Bốn dòng A2 vẫn không khớp hoàn toàn nên giữ `BLOCKED_TERMS`, không ghi PASS.

```
== bộ lọc: tự viết
nhãn sớm (A2): 183 · package 118 · fold [28, 36, 45, 44, 30] · đang đúng/sai 134/49 · thuộc 66 sai đổi được 11 · thuộc 104 đúng đổi được 41
pair_text: 183 · package 118 · fold [28, 36, 45, 44, 30] · đang đúng/sai 134/49 · thuộc 66 sai đổi được 11 · thuộc 104 đúng đổi được 41
pair_token: 177 · package 113 · fold [27, 34, 45, 41, 30] · đang đúng/sai 129/48 · thuộc 66 sai đổi được 10 · thuộc 104 đúng đổi được 39
pair_grid: 117 · package 88 · fold [20, 21, 30, 29, 17] · đang đúng/sai 88/29 · thuộc 66 sai đổi được 5 · thuộc 104 đúng đổi được 23
cùng tiền tố với greedy: 101 · package 76 · fold [16, 19, 28, 22, 16] · đang đúng/sai 80/21 · thuộc 66 sai đổi được 2 · thuộc 104 đúng đổi được 18
pair_greedy_top16: 20 · package 20 · fold [4, 0, 10, 5, 1] · đang đúng/sai 15/5 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 4
  và đạt biên: 4 · package 4 · fold [0, 0, 3, 1, 0] · đang đúng/sai 4/0 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 4
loại: {'greedy: chỉ D ngoài C': 80, 'lưới: trùng ô': 60, 'greedy: khác tiền tố (cần teacher)': 16, 'token: cửa sổ: không mở như chạm': 6, 'greedy: G ngoài C': 1}

== bộ lọc: chỉ bỏ mạo từ và giới từ
nhãn sớm (A2): 207 · package 129 · fold [29, 42, 57, 48, 31] · đang đúng/sai 151/56 · thuộc 66 sai đổi được 13 · thuộc 104 đúng đổi được 43
pair_text: 207 · package 129 · fold [29, 42, 57, 48, 31] · đang đúng/sai 151/56 · thuộc 66 sai đổi được 13 · thuộc 104 đúng đổi được 43
pair_token: 187 · package 115 · fold [26, 37, 54, 40, 30] · đang đúng/sai 140/47 · thuộc 66 sai đổi được 10 · thuộc 104 đúng đổi được 40
pair_grid: 129 · package 93 · fold [20, 24, 40, 28, 17] · đang đúng/sai 99/30 · thuộc 66 sai đổi được 5 · thuộc 104 đúng đổi được 25
cùng tiền tố với greedy: 108 · package 79 · fold [16, 20, 34, 22, 16] · đang đúng/sai 86/22 · thuộc 66 sai đổi được 2 · thuộc 104 đúng đổi được 19
pair_greedy_top16: 22 · package 21 · fold [4, 0, 12, 5, 1] · đang đúng/sai 17/5 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 3
  và đạt biên: 3 · package 3 · fold [0, 0, 2, 1, 0] · đang đúng/sai 3/0 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 3
loại: {'greedy: chỉ D ngoài C': 85, 'lưới: trùng ô': 58, 'greedy: khác tiền tố (cần teacher)': 21, 'token: khác biệt ngoài từ thay': 13, 'token: cửa sổ: không mở như chạm': 7, 'greedy: G ngoài C': 1}

== bộ lọc: chặt: thêm từ thao tác, vị trí
nhãn sớm (A2): 184 · package 117 · fold [28, 36, 46, 44, 30] · đang đúng/sai 136/48 · thuộc 66 sai đổi được 11 · thuộc 104 đúng đổi được 40
pair_text: 184 · package 117 · fold [28, 36, 46, 44, 30] · đang đúng/sai 136/48 · thuộc 66 sai đổi được 11 · thuộc 104 đúng đổi được 40
pair_token: 178 · package 112 · fold [27, 34, 46, 41, 30] · đang đúng/sai 131/47 · thuộc 66 sai đổi được 10 · thuộc 104 đúng đổi được 38
pair_grid: 120 · package 87 · fold [20, 22, 32, 29, 17] · đang đúng/sai 91/29 · thuộc 66 sai đổi được 5 · thuộc 104 đúng đổi được 23
cùng tiền tố với greedy: 103 · package 75 · fold [16, 19, 30, 22, 16] · đang đúng/sai 82/21 · thuộc 66 sai đổi được 2 · thuộc 104 đúng đổi được 18
pair_greedy_top16: 20 · package 20 · fold [4, 0, 10, 5, 1] · đang đúng/sai 15/5 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 4
  và đạt biên: 4 · package 4 · fold [0, 0, 3, 1, 0] · đang đúng/sai 4/0 · thuộc 66 sai đổi được 0 · thuộc 104 đúng đổi được 4
loại: {'greedy: chỉ D ngoài C': 82, 'lưới: trùng ô': 58, 'greedy: khác tiền tố (cần teacher)': 17, 'token: cửa sổ: không mở như chạm': 6, 'greedy: G ngoài C': 1}
```

## 3. Đối chiếu dữ liệu (A2)

```
$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py audit --repo /mnt/d/Master/Thesis --out audit
PASS               bước / episode / package: kỳ vọng (1000, 1000, 369) · thực (1000, 1000, 369)
PASS               số bước từng loại: kỳ vọng {'click': 616, 'long_press': 6, 'scroll': 135, 'input_text': 49, 'open_app': 85, 'navigate_back': 39, 'wait': 70} · thực {'wait': 70, 'click': 616, 'open_app': 85, 'scroll': 135, 'long_press': 6, 'input_text': 49, 'navigate_back': 39}
PASS               hai shard câu: kỳ vọng (500, 500, 1000) · thực (500, 500, 1000)
PASS               khoá câu = khoá TRAIN-v3: kỳ vọng True · thực True
PASS               khoá mỗi tệp điểm = khoá chạm: kỳ vọng [622, 622, 622, 622, 622, 622, 622, 622, 622] · thực [622, 622, 622, 622, 622, 622, 622, 622, 622]
PASS               câu chuẩn trong tệp câu = TRAIN-v3: kỳ vọng True · thực True
PASS               câu chấm = câu sinh từng ký tự (hoặc bo_qua): kỳ vọng 5598 · thực 5598
PASS               greedy đạt / ≥1 mẫu trong 8 đạt: kỳ vọng (382, 456) · thực (382, 456)
PASS               dòng bo_qua trong 9×622: kỳ vọng 19 · thực 19
PASS               có descriptor: kỳ vọng 618 · thực 618
PASS               greedy mở bằng click/tap/select/press, ≥2 từ: kỳ vọng 572 · thực 572
PASS               có mẫu khác, cùng hai từ đầu: kỳ vọng 557 · thực 557
PASS               greedy sai có mẫu đúng / đúng có mẫu sai: kỳ vọng (52, 130) · thực (52, 130)
PASS               như trên và khác ở từ 3 hoặc 4: kỳ vọng (46, 118) · thực (46, 118)
BLOCKED_TERMS      cặp cùng vai trò có từ riêng: kỳ vọng 286 · thực CHƯA ĐO
BLOCKED_TERMS      câu chuẩn nhắc từ riêng G, không nhắc D: kỳ vọng 216 · thực CHƯA ĐO
BLOCKED_TERMS      có từ riêng G ở vị trí 3 hoặc 4: kỳ vọng 176 · thực CHƯA ĐO
BLOCKED_TERMS      giao 52/130 với nhãn sớm: kỳ vọng (7, 32) · thực CHƯA ĐO
fold (bước / chạm / package): [174, 216, 233, 202, 175] [105, 142, 136, 134, 105] [74, 74, 74, 74, 73]
TỔNG: {'PASS': 14, 'BLOCKED_TERMS': 4}
exit 0
```

Mã đếm độc lập:

```
$ /home/uyenle/.venvs/thesis/bin/python -B -I doi_chieu_doc_lap.py /mnt/d/Master/Thesis
greedy / any 382 456 | bo_qua 19 | descriptor 618 | mở 572 | mẫu khác 557 | 52/130: 52 130 | 46/118: 46 118
exit 0
```

SHA-256 trên byte gốc, cả 13 tệp đều khớp ACTION (`descriptors_trueD` là toàn tệp nguồn, không phải bản cắt):

```
aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa  runs/sa_spice_v3/split/train_v3.jsonl
4c835f3e0ec88dea3396183148f4ea817c823e17d29e21e99a54a9d6ed2eb482  runs/sa_spice_v3/mau_k1/mau_0.jsonl
f56f30544e5b8c59e614e8e43aea29cd644b9162c0cef2c5858e1edc70da934d  runs/sa_spice_v3/mau_k1/mau_1.jsonl
e773612f729ca143d9a5df157fbc74ab198d3504f42c460ce8892bf376e72b9c  runs/sa_spice_v3/cham_k2/k0123/out/score_k0_raw.jsonl
684f966c14e1744be671e4c961b9ade9b1b6b6fc1bd3985e46d99150699e3d93  runs/sa_spice_v3/cham_k2/k0123/out/score_k1_raw.jsonl
8d1908fc79a503ed664bf0020ae8fb6a6ce60077074bd0cc7cab61203d851929  runs/sa_spice_v3/cham_k2/k0123/out/score_k2_raw.jsonl
2cc7fa7a10bba0b9d60c57f55c0908d3549a1782c36337eab12e68ca923b49fb  runs/sa_spice_v3/cham_k2/k0123/out/score_k3_raw.jsonl
51fb7e1df1943158dfca054bb39d83749fbdf97d11be3ef985f12d8e61a30d47  runs/sa_spice_v3/cham_k2/k45678/out/score_k4_raw.jsonl
a32111740e336f343e166ba9ded3a2eb878f9f95a4e83923bb633f94c4bae410  runs/sa_spice_v3/cham_k2/k45678/out/score_k5_raw.jsonl
a3e9983e75fd5a256ec6649b1aa19690f416d44bc99cbe03afe0982fbb85ca7f  runs/sa_spice_v3/cham_k2/k45678/out/score_k6_raw.jsonl
ecce909eee993f286d35b48292d4d62e862e4ad02a38ae5fc64c363dc88cdafe  runs/sa_spice_v3/cham_k2/k45678/out/score_k7_raw.jsonl
8ee2d9f2a720e28936835cf325af033fc8d690882e46ed0810c5ab0f6c48aa8f  runs/sa_spice_v3/cham_k2/k45678/out/score_k8_raw.jsonl
f90d0f957b9cd356a65a5362ef03c28f3ac63f5c0ff282a5027a1cd9a130f3ca  harness/dg1_cache/train_ac/descriptors_trueD.jsonl
```

## 4. Tokenizer thật

Processor Qwen2.5-VL-3B-Instruct có sẵn trên máy, snapshot `66285546…`, không tải gì. Câu greedy được **mã hoá lại từ chữ**, nên đây không phải ID greedy thật. Prompt trong phép kiểm này không có OCR vì `ocr.jsonl` không nằm trong danh sách đọc của A; điều này không ảnh hưởng tới cách tách token của câu trả lời, do prompt luôn là tiền tố ID đúng ở 1.000/1.000 bước.

```
$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py tokenizer-check --repo /mnt/d/Master/Thesis --processor /mnt/d/Ubuntu_data/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/66285546d2b821cf421d4f5eb2576359d3770cd3 --out tokens
PASS ' the' mở từ 3 None None
PASS nối vào từ 2 đổi hai từ đầu đổi hai từ đầu
PASS subword nối từ 3 None None
PASS từ 5 chạm từ 5 chạm từ 5
PASS dấu câu không chữ/số không chữ/số
PASS dấu cách không chữ/số không chữ/số
PASS EOS eos eos
PASS token đặc biệt đặc biệt đặc biệt
PASS byte dở byte byte
câu greedy đã lưu, mã hoá lại: {'bước': 1000, 'prompt là tiền tố ID': 1000, 'giải mã lại đúng câu': 1000, 'có vị trí mở cửa sổ': 655, 'có token kế tiếp được nhận': 653, 'từ 3–4 gồm nhiều token': 127}
token kế tiếp tại vị trí mở: {'nhận': 1373, 'không chữ/số': 60, 'chạm từ 5': 612, 'eos': 43, 'đổi hai từ đầu': 1}
cặp G/D: CHƯA ĐO (BLOCKED_TERMS)
exit 0
```

## 5. Tự kiểm A8

Nhóm "Qwen tí hon" dùng mô hình `tiny-Qwen2_5_VL` trọng số ngẫu nhiên có sẵn trên máy, chỉ để thử đường mã của transformers. Nó **không** thay cho Qwen thật.

```
Loading weights:   0%|          | 0/56 [00:00<?, ?it/s]
Loading weights:  86%|████████▌ | 48/56 [00:00<00:00, 478.57it/s]
Loading weights: 100%|██████████| 56/56 [00:00<00:00, 539.44it/s]
[transformers] [1mQwen2_5_VLForConditionalGeneration LOAD REPORT[0m from: /mnt/d/Ubuntu_data/huggingface/hub/models--trl-internal-testing--tiny-Qwen2_5_VLForConditionalGeneration/snapshots/62f13fe1c31492fb4195c72ec52cbb736f72fefb
Key            | Status  | 
---------------+---------+-
lm_head.weight | MISSING | 

Notes:
- MISSING:	those params were newly initialized because missing from the checkpoint. Consider training on your downstream task.
PASS [toán] ví dụ số của A8 (0.0s)
     [[0.4375, 0.5625, 'ID 2'], [0.55, 0.45, 'ID 1'], [0.6625, 0.3375, 'ID 1']] · M=0.800 → [0.35, 0.45, 0.2]
PASS [toán] 1.200 ca ngẫu nhiên so đáp án FP64 độc lập, seed 101 (1.9s)
     sai số max 9.54e-08 · |tổng−1| 1.19e-07 · |tỉ số−1| max 0.249834 · hoán vị ô 5.96e-08 · g=0 120 · rho=0 120 · lệch 312 · ô vô hiệu 240 · hàng A giống nhau 120 · chạm giới hạn 836
PASS [toán] logit ngoài C không đổi, C rỗng/một ID, hoà điểm, lỗi số, mặt nạ (0.0s)
     lỗi được ghi và trả nền: ['A không hữu hạn', 'π không hữu hạn', 'g không hữu hạn', 'M bằng 0 hoặc ứng viên bị mặt nạ'] · 3 dạng logit nền hỏng bị dừng · FP16 bị từ chối
PASS [toán] biên đổi ID ln(5/3): giữ ca đúng ngưỡng, không ca nào vượt biên đổi được (4.3s)
     436/4000 ca đổi ID, 0 ca có khoảng cách > 0.510825624
PASS [toán] vùng ô theo hộp, tâm ô (0.0s)
     4 hộp hợp lệ, 4 hộp hỏng bị loại, raster theo hàng
PASS [tách thông tin] đổi goal: A không đổi, P đổi; A không có tham số h/goal/π (0.0s)
     |ΔA| 0 · max|Δlog π| 1.557 · g 0.303 → 0.661 · tham số A ['state', 'E_cand', 'V', 'xy'] · trạng thái không bị ứng viên cập nhật
PASS [tách thông tin] nhãn bẫy trong bản ghi không đổi đường sinh; không chèn <TARGET> (0.1s)
     9/9 trace trùng tuyệt đối
PASS [đường sinh giả] tắt mô-đun khớp ID nền; g=0 khớp nền (0.1s)
     9 câu, 44 ID trùng
PASS [đường sinh giả] ép đổi đúng một lần, token sau theo tiền tố mới, reset giữa hai câu (0.0s)
     ['Click on the Notifications tab tab tab', 'Click on the Notifications tab tab tab', 'Click on the Notifications tab tab tab', 'Click on the Security tab', 'Click on the Security tab']
PASS [tokenizer giả] các ca biên của cửa sổ và ứng viên (0.0s)
     12 ca loại/nhận, 7 ca cửa sổ, không bù hạng 17
PASS [tokenizer giả] cặp G/D mức chữ và token, nhãn L_read (0.0s)
     swap 'Click on the Notifications tab' · loại ['hộp', 'từ riêng', 'từ riêng', 'vị trí 3–4'] · nhãn đọc [(' Sec', 'G'), ('urity', 'G'), (' Notifications', 'D')]
/mnt/d/Master/_region_word_2712/rw1_test.py:360: UserWarning: Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.
Consider using tensor.detach() first. (Triggered internally at /pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:835.)
  assert float(d2) < 0 and float(l2) > float(l)                   # đảo vùng thì Δ đổi dấu, loss tăng
PASS [gradient] L_swap chưa chạm giới hạn: giảm khi Δ tăng, A có gradient, π nhãn không có (0.0s)
     Δ 0.3207, loss 0.5456, |grad A| max 0.4644; đảo vùng Δ -0.3207; (Δ, loss) [(0.08, 0.654), (0.24, 0.58), (0.401, 0.512)]; sai phân -0.914149 ≈ -0.914149
PASS [gradient] bão hoà: hai ứng viên, cả G và D chạm rho thì gradient bằng 0 dù Δ khác 0 (0.0s)
     (số ứng viên, chạm giới hạn, Δ, |grad| max) [(2, True, 0.8473, 2.4936649967166602e-18), (3, True, 0.8473, 0.026785714285714295)]
PASS [gradient] loss tổng tới P và A; L_swap không tới P; nền không nhận; batch thiếu nhãn ra N/A (0.0s)
     grad tổng (P, A) = (95.293, 64.844) · chỉ L_swap = (0, 28.8107) · N/A {'không hộp': ['L_plan'], 'không cặp': ['L_swap'], 'không chạm': ['L_plan', 'L_read', 'L_swap']} · trọng số không đổi
PASS [gradient] nhánh so sánh d_simple: Σ b·d = 0 (0.0s)
     d = [-0.0687, 0.0841, 0.0455]
PASS [lỗi giả lập] dữ liệu: khoá trùng, shard giao, hash lệch, sent lệch, thiếu executable, ghi vào repo (0.0s)
     6 lỗi bị chặn (symlink trỏ vào repo cũng bị chặn)
PASS [lỗi giả lập] trace: nối tiếp đúng, manifest lệch, dòng dở, thiếu khoá, lẫn teacher/greedy, lệch cache (0.1s)
     6 lỗi bị chặn · nối tiếp 5 cũ + 4 mới ra tệp trùng từng byte · lệch một dấu cách → INVALID_BASELINE
PASS [lỗi giả lập] bảng B3 trên fixture so đáp án tính tay; logit hỏng; chưa duyệt (0.0s)
     bảng 6×6 khớp · U=1 · cặp [2, 2, 2, 1, 1]
PASS [lỗi giả lập] logit nền NaN giữa câu: mặc định dừng; --ghi-hong thì đánh dấu, giữ ID nền, không vào U; quá 5 bước thì dừng (0.1s)
     1 bước hỏng được đánh dấu, U 1 → 0; 6 bước hỏng thì dừng
PASS [Qwen tí hon] greedy thường = greedy có trace; argmax(scores) = ID; teacher = greedy tại cùng tiền tố (5.4s)
     96 ID trùng · lưới [1, 106, 48] · teacher lệch max 1.4e-07 · điểm khác logit thô 0.011
PASS [Qwen tí hon] can thiệp qua LogitsProcessor: tắt thì trùng ID, ép một lần thì token sau theo tiền tố mới (4.7s)
     đổi ID tại vị trí 2: 78454 → 146597; 3 token sau khớp lượt tính lại từ tiền tố mới
PASS [Qwen tí hon] h, V: số ô, chiều ẩn, thứ tự raster sau merge (4.4s)
     V (1272, 16) · lưới ô 53×24 · 5/5 ô sửa đúng vị trí raster
PASS [Qwen tí hon] region() trùng patch_target của harness/pata_model.py (0.2s)
     500/500 hộp ngẫu nhiên

TỔNG theo nhóm (đạt, trượt): {'toán': [5, 0], 'tách thông tin': [2, 0], 'đường sinh giả': [2, 0], 'tokenizer giả': [2, 0], 'gradient': [4, 0], 'lỗi giả lập': [4, 0], 'Qwen tí hon': [4, 0]}
CHƯA THỬ: Qwen2.5-VL-3B thật, SFT-cont, GPU, FP16; tokenizer thật ở lệnh tokenizer-check
```

Lượt đầu của pha A trượt 2/22 ca. Cả hai là lỗi trong mã test, không phải trong RW1: một biểu thức generator đọc biến `e` sau khi vòng lặp đã xong, và một lời gọi `dict(**...)` với khoá là tuple. Đã sửa và chạy lại toàn bộ.

Fixture của `probe` và `summarize` (số của mô hình giả, đáp án đã tính tay):

```
$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py probe --fixture --device cpu --out fixture
[greedy] bước cũ 0 · bước mới 9 · cần 9
[teacher] bước cũ 0 · bước mới 2 · cần 2
{'greedy': (0, 9), 'teacher': (0, 2)}
exit 0

$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py summarize --trace fixture --fixture
Hàng | Tổng | Chạm đạt | Chạm sai | Không chạm | Back | Số package
Tất cả khoá có đầu ra hợp lệ | 9 | 2 | 4 | 3 | 1 | 4
Có mở đầu đủ điều kiện chữ | 6 | 1 | 3 | 2 | 1 | 4
Có ít nhất một vị trí đúng cửa sổ | 6 | 1 | 3 | 2 | 1 | 4
Có argmax nền và ≥2 ứng viên trong C | 5 | 1 | 3 | 1 | 0 | 4
Đạt biên theo hạng 1/2 toàn từ vựng và điều kiện trên | 4 | 1 | 2 | 1 | 0 | 3
Đạt biên với đối thủ trong C và điều kiện trên | 3 | 1 | 1 | 1 | 0 | 2
U = 1 · cận trên 16.67 điểm trên 6 bước chạm · bước đúng có thể bị đổi 1
  cặp pair_token 2 2 [0, 0, 1, 1, 0]
  cặp pair_grid 2 2 [0, 0, 1, 1, 0]
  cặp pair_teacher_top16 2 2 [0, 0, 1, 1, 0]
  cặp pair_greedy_top16 1 1 [0, 0, 0, 1, 0]
  cặp pair_greedy_top16 và đạt biên 1 1 [0, 0, 0, 1, 0]
CẢNH BÁO: BELOW_1PP_CEILING · lệch cache 0
exit 0
```

Chốt an toàn:

```
$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py probe --repo /mnt/d/Master/Thesis --out x --device cuda:0
CHƯA DUYỆT: đo trên mô hình thật cần người dùng duyệt, rồi mới thêm --approved-probe
exit 1

$ /home/uyenle/.venvs/thesis/bin/python -B rw1.py audit --repo /mnt/d/Master/Thesis --out /mnt/d/Master/Thesis/x
KHÔNG ghi vào REPO: /mnt/d/Master/Thesis/x
exit 1
```

Chạy khô `gpu_probe` trên CPU (mô hình tí hon, giả lập `torch.cuda`, bỏ qua so cache, tối đa 4 token): lượt một 9 mẫu kiểm nền trùng ID và 12 trace greedy, không bước nào có cặp; lượt hai 3 bước có cặp (bộ lọc tự viết) ra 3 trace greedy, 3 trace teacher, nối tiếp nhận đủ 3 cũ + 0 mới. Chỉ chứng minh đường mã chạy hết.

## 6. Lựa chọn khi đặc tả để ngỏ

- `Wq`, `Wk` không có bias; hai lớp chiếu của A có bias.
- Quyết định cuối tính bằng FP64 từ logit FP32. Hai điểm lệch không quá 1e−9 coi là hoà, và hoà thì giữ nền.
- Từ của D lấy đúng mặt chữ trong `name_neg`, không đổi hoa thường theo từ bị thay.
- Tiền tố có ký tự mà lowercase làm đổi độ dài thì bị bỏ qua, có ghi lý do.
- Điểm teacher lấy bằng cách nối tiền tố chung vào prompt rồi xin đúng một token, nên đi qua cùng xử lý logit với greedy. `generation_config` của Qwen có `repetition_penalty = 1.05`; logit thô vì thế khác điểm quyết định.
- `summarize` tính biên với dung sai 1e−6 để không loại nhầm ca đúng ngưỡng.

## 7. Giới hạn và chỗ lệch chỉ dẫn

- Trước khi đọc hết ACTION, tôi đã chạy `git log` và `git status` (chỉ đọc). Trong lúc đo không chạy lệnh git hay gh nào khác. Sau khi đo xong, người dùng yêu cầu commit và push nên kết quả được chép vào repo.
- Tôi đọc tốc độ sinh câu trong log của lượt DEV-v3 cũ để dự toán; không đọc dữ liệu hay điểm DEV.
- Không mở CONFIRM-v3. Trong lúc đo, trong repo chỉ xoá tệp zip chứa 9 ảnh ACTION, theo yêu cầu của người dùng.
- Đường teacher trên Qwen thật là CHƯA ĐO.
- Các cặp chữ–vùng là nhãn yếu; D là từ của phần tử gây nhiễu, không phải chỉ dẫn đúng.

## 8. Môi trường và lệnh tái lập

WSL2, 8 nhân, 12 GB RAM, không GPU · Python 3.12.3 · torch 2.8.0+cpu · transformers 5.14.1 · peft 0.21.0 · seed 101.
REPO = `/mnt/d/Master/Thesis` (bản mốc `2d4d0b6`), WORK = `/mnt/d/Master/_region_word_2712`. Lệnh đầy đủ nằm ở dòng `$` đầu mỗi khối log phía trên, chạy từ WORK.

## 9. Tài sản và dự toán cho B

| cần cho B | trên máy | ghi chú |
|---|---|---|
| Ảnh TRAIN-v3 | đủ 1.000/1.000 (552 MB) | `harness/dg1_cache/train_ac/images` |
| `ocr.jsonl` | có (130 MB) | chỉ kiểm có mặt, chưa kiểm nội dung |
| Adapter `sft_final` | có, MD5 khớp `113e2a3e…` | |
| Adapter S1 hạt 101 | có | để dựng `s1_merged` |
| Trọng số Qwen2.5-VL-3B gốc | có đủ 2 phần (7,5 GB) | chưa băm, chưa nạp |
| `sft_cont_merged` | không có sẵn | dựng trong phiên GPU rồi kiểm hoà như `sa3_mau.py` |
| GPU | không có | |

Các tài sản trên đã đủ cho B. Pha C cần thêm đặc trưng `h`, `V` của 1.000 bước (chưa trích, cần duyệt riêng).

## 10. Cần người dùng quyết

**Có dừng RW1 ở đây không.** Đề nghị của người chạy: dừng, không làm C. Lý do:

1. `L_swap` chỉ có 20 đến 36 cặp trên 1.000 bước, chia 5 fold; một fold không có cặp greedy nào.
2. Không cặp nào rơi vào 66 bước sai đổi được, nên tín hiệu học không chạm tới chỗ cần sửa.
3. 104 bước đúng có thể bị hỏng, so với 66 bước sai có thể đổi; chỉ 13 trong 66 bước có mẫu đạt đi qua chỗ đổi.

Nới K, rho hay cửa sổ để có thêm cặp là điều ACTION cấm tự làm. Nếu người viết ACTION muốn đi tiếp thì cần sửa thiết kế, không phải chỉ chạy C.

## Phụ lục. Mã nguyên văn

`terms_tu_viet.json` (bộ lọc tự viết, không phải nguyên văn phụ lục):

```json
{
 "status": "TU_VIET",
 "min_len": 3,
 "drop_digit": "any",
 "stop": [
  "button",
  "icon",
  "option",
  "tab",
  "text",
  "image"
 ]
}
```

### chan_doan_B.py

SHA-256 `ae8b98b70bf6b9951ebd5705296ee482ee0e566c2fc29f6ef8faac9fee0dc2ca`

```python
# -*- coding: utf-8 -*-
"""Chẩn đoán sau khi đóng trace B: tại vị trí đổi được, có mẫu nào trong 8 mẫu đã lưu đi qua đúng ID đối thủ không, và mẫu đó đạt hay không.
Không phải kết quả của RW1: phần đuôi câu mẫu do lấy mẫu sinh ra, không phải greedy sau khi đổi ID."""
import json, sys
from collections import Counter
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from transformers import AutoTokenizer
repo, trace, proc = sys.argv[1:4]
d = D.load_all(repo)
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
tok = AutoTokenizer.from_pretrained(proc, local_files_only=True)
dec = lambda i: tok.decode(i, skip_special_tokens=False, clean_up_tokenization_spaces=False)
kq, vd, loai = Counter(), [], Counter()
for k in d["K"]:
    r = G[k]
    if not S.levels(r)[5]:
        continue
    dung = D.exec_of(d["Q"][0][k])
    kq["đạt" if dung else "sai", "bước đổi được"] += 1
    co = set()
    n_doi = 0
    for t, p in enumerate(r["pos"]):
        if p["argmax"] not in p["C"] or len(p["C"]) < 2:
            continue
        s = dict(map(tuple, p["top"]))
        for v in p["C"]:
            if v != p["argmax"] and S.in_margin(p["s1"] - s[v]):
                n_doi += 1
                x = dec(r["ids"][:t] + [v])
                for i, m in enumerate(d["M"][k]["mau"], 1):
                    if m.startswith(x):
                        co.add(D.exec_of(d["Q"][i][k]))
    ten = "đạt" if dung else "sai"
    kq[ten, "có mẫu đi qua chỗ đổi"] += bool(co)
    kq[ten, "có mẫu ĐẠT đi qua chỗ đổi"] += 1 in co
    kq[ten, "có mẫu KHÔNG ĐẠT đi qua chỗ đổi"] += 0 in co
    kq[ten, "chỉ có đúng một phương án đổi"] += n_doi == 1
for a, b in sorted(kq.items()):
    print(*a, b)
```

### dem_cap.py

SHA-256 `6095a1080188982f0b75c6c4ad30db30dbf1f354f33de7f04e534d7c70fe984c`

```python
# -*- coding: utf-8 -*-
"""Đếm hao hụt cặp G/D (A6) trên trace B thật, CPU. Bộ lọc terms là bản TỰ VIẾT, kèm hai bản khác để xem độ nhạy."""
import json, sys
from collections import Counter
from pathlib import Path
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from rw1_core import region
from transformers import AutoProcessor
repo, trace, procp = sys.argv[1:4]
sys.path.insert(0, repo + "/harness")
from build_branch_data import SYS, prompt_body
d = D.load_all(repo)
T, E = d["T"], d["E"]
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
proc = AutoProcessor.from_pretrained(procp, local_files_only=True)
tok = proc.tokenizer
enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
dec = lambda i: tok.decode(list(i), skip_special_tokens=False, clean_up_tokenization_spaces=False)
eos, spe = {tok.eos_token_id, 151643}, set(tok.all_special_ids) | set(tok.get_added_vocab().values())
chat = lambda r: proc.apply_chat_template([{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "image"}, {"type": "text",
       "text": "\n" + prompt_body(dict(goal=r["goal"], history=r["history"]), None)}]}], tokenize=False, add_generation_prompt=True)
fo = D.folds(T)
ex = {k: D.exec_of(d["Q"][0][k]) for k in d["K"]}
doi = {k for k in d["K"] if S.levels(G[k])[5]}
mao = "the a an of to on in at for and or by with from".split()
c = json.load(open(Path(__file__).with_name("terms_tu_viet.json"), encoding="utf-8"))
BO = {"tự viết": D.make_terms(c["min_len"], c["stop"], c["drop_digit"]), "chỉ bỏ mạo từ và giới từ": D.make_terms(1, mao, ""),
      "chặt: thêm từ thao tác, vị trí": D.make_terms(3, mao + "button icon option tab text image item menu screen page app bar click tap select press open top bottom left right".split(), "any")}
for ten, tm in BO.items():
    _, som = D.audit(d, tm, "TU_VIET")
    text, token, grid, tt, gr, bien, ly = set(), {}, set(), set(), set(), set(), Counter()
    for k in sorted(som):
        p, why = D.pair_text(T[k], E[k], tm)
        if not p:
            ly["chữ: " + why] += 1
            continue
        text.add(k)
        q, why = P.pair_token(enc, dec, chat(T[k]), p, spe, eos)
        if not q:
            ly["token: " + why] += 1
            continue
        token[k] = q
        a, b = (region(E[k][x], T[k]["w"], T[k]["h"], G[k]["grid"]) > 0 for x in ("box", "box_neg"))
        if (a & b).any():
            ly["lưới: trùng ô"] += 1
            continue
        grid.add(k)
        n = len(q["prefix"])
        if G[k]["ids"][:n] != q["prefix"] or n >= len(G[k]["pos"]):
            ly["greedy: khác tiền tố (cần teacher)"] += 1
            continue
        tt.add(k)
        pos = G[k]["pos"][n]
        if not {q["id_g"], q["id_d"]} <= set(pos["C"]):
            ly["greedy: G ngoài C" if q["id_g"] not in pos["C"] else "greedy: chỉ D ngoài C"] += 1
            continue
        gr.add(k)
        s = dict(map(tuple, pos["top"]))
        if pos["argmax"] in pos["C"] and S.in_margin(pos["s1"] - max(s[v] for v in pos["C"] if v != pos["argmax"])):
            bien.add(k)
    print(f"\n== bộ lọc: {ten}")
    for n, ks in (("nhãn sớm (A2)", som), ("pair_text", text), ("pair_token", set(token)), ("pair_grid", grid), ("cùng tiền tố với greedy", tt),
                  ("pair_greedy_top16", gr), ("  và đạt biên", bien)):
        print(f"{n}: {len(ks)} · package {len({T[k]['package'] for k in ks})} · fold {[sum(fo[T[k]['package']] == i for k in ks) for i in range(5)]}"
              f" · đang đúng/sai {sum(ex[k] for k in ks)}/{sum(1 - ex[k] for k in ks)} · thuộc 66 sai đổi được {len({k for k in ks if k in doi and not ex[k]})}"
              f" · thuộc 104 đúng đổi được {len({k for k in ks if k in doi and ex[k]})}")
    print("loại:", dict(ly))
```

### doi_chieu_doc_lap.py

SHA-256 `fc9f5462d49a58a76a7724b3019de4d0191b83a81464d13f99046863909d3e47`

```python
# -*- coding: utf-8 -*-
"""Đếm lại A2 bằng mã viết riêng, không import rw1. KHÔNG phải nguyên văn phụ lục của ACTION (ảnh chụp bị cắt).
Bốn dòng phụ thuộc bộ lọc `terms` không có ở đây."""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
s = root / "runs/sa_spice_v3"


def rows(p):
    o = {}
    for l in open(p, "rb"):
        r = json.loads(l)
        k = (r["episode_id"], r["step_id"])
        assert k not in o, (p, k)
        o[k] = r
    return o


T = rows(s / "split/train_v3.jsonl")
K = {k for k, r in T.items() if r["action"]["action_type"] in ("click", "long_press")}
E = sum(1 for k in rows(root / "harness/dg1_cache/train_ac/descriptors_trueD.jsonl") if k in K)
M = {**rows(s / "mau_k1/mau_0.jsonl"), **rows(s / "mau_k1/mau_1.jsonl")}
Q = [rows(s / ("cham_k2/k0123/out" if i < 4 else "cham_k2/k45678/out") / f"score_k{i}_raw.jsonl") for i in range(9)]
ok = [{k: int(q[k].get("executable", 0) or 0) for k in K} for q in Q]
W = lambda x: re.findall("[a-z0-9]+", x.lower())
O = {k for k in K if (w := W(M[k]["greedy"])) and len(w) >= 2 and w[0] in {"click", "tap", "select", "press"}}


def co(k, win=False, flip=None):
    g = W(M[k]["greedy"])
    for i, m in enumerate(M[k]["mau"]):
        w = W(m)
        if w[:2] != g[:2] or w == g or (win and w[2:4] == g[2:4]) or (flip is not None and ok[i + 1][k] != flip):
            continue
        return True
    return False


R = {k for k in O if not ok[0][k] and co(k, flip=1)}
P = {k for k in O if ok[0][k] and co(k, flip=0)}
print("greedy / any", sum(ok[0].values()), sum(any(ok[i][k] for i in range(1, 9)) for k in K), "| bo_qua", sum("bo_qua" in q[k] for q in Q for k in K),
      "| descriptor", E, "| mở", len(O), "| mẫu khác", sum(co(k) for k in O), "| 52/130:", len(R), len(P), "| 46/118:", sum(co(k, True, 1) for k in R), sum(co(k, True, 0) for k in P))
```

### phan_tich_them.py

SHA-256 `26708e5e204cd4553c2778ed0ddfbe2d335cfba94f66182f8f437d39fd033179`

```python
# -*- coding: utf-8 -*-
"""Phân tích thêm từ trace B (CPU): vì sao bước sai không đổi được, độ nhạy theo rho, từ đối thủ có khớp câu chuẩn không.
Ghi buoc_doi_duoc.jsonl. Câu chuẩn và điểm chỉ được nối sau khi trace đã đóng; đây là chẩn đoán, không phải kết quả của RW1."""
import json, math, sys
from collections import Counter
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from transformers import AutoTokenizer
repo, trace, proc, out = sys.argv[1:5]
d = D.load_all(repo)
T, M, Q = d["T"], d["M"], d["Q"]
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
tok = AutoTokenizer.from_pretrained(proc, local_files_only=True)
dec = lambda i: tok.decode(i, skip_special_tokens=False, clean_up_tokenization_spaces=False)
CHUC = set("the a an of to on in at for and or by with from".split())
ex = {k: D.exec_of(Q[0][k]) for k in d["K"]}


def cho_doi(k):
    """[(khoảng cách logit, t, id nền, id đối thủ)] tại mọi vị trí hợp lệ, trong top 16."""
    r = []
    for t, p in enumerate(G[k]["pos"]):
        if p["argmax"] in p["C"] and len(p["C"]) >= 2:
            s = dict(map(tuple, p["top"]))
            r += [(p["s1"] - s[v], t, p["argmax"], v) for v in p["C"] if v != p["argmax"]]
    return r


CD = {k: cho_doi(k) for k in G}
print("1) Bước chạm sai, lý do không đổi được (một bước một nhóm):")
ly = Counter()
for k in d["K"]:
    if ex[k]:
        continue
    L = S.levels(G[k])
    ly["logit nền hỏng" if not L[0] else "câu không mở như chạm" if not L[1] else "không đủ ứng viên" if not L[3] else "cách biệt vượt ln(5/3)" if not L[5] else "ĐỔI ĐƯỢC"] += 1
print("  ", dict(ly))
print("2) Độ nhạy theo rho (K=16 giữ nguyên; chỉ để thiết kế lại, ACTION cấm tự nới):")
for rho in (.1, .25, .4, .5, .6, .75, .9):
    b = math.log((1 + rho) / (1 - rho)) + 1e-6
    n = [sum(1 for k in d["K"] if ex[k] == e and any(g <= b for g, *_ in CD[k])) for e in (0, 1)]
    nt = sum(1 for k in G if k not in d["K"] and any(g <= b for g, *_ in CD[k]))
    print(f"   rho {rho:<4} biên {b:.3f}: sai {n[0]} · đúng {n[1]} · không chạm {nt} · tỉ lệ sai trong nhóm chạm đổi được {n[0] / sum(n):.3f}")
print(f"   (tỉ lệ sai trong nhóm mở như chạm: {sum(1 for k in d['K'] if S.levels(G[k])[3] and not ex[k]) / sum(1 for k in d['K'] if S.levels(G[k])[3]):.3f})")


def tu(k, t, v):
    """Từ mà token v đang viết: từ cuối của tiền tố nối token."""
    w = D.words(dec(G[k]["ids"][:t] + [v]))
    return w[-1] if w else ""


def hop(w, gold):
    """Từ (có thể mới viết dở) là phần đầu của một từ trong câu chuẩn."""
    return bool(w) and any(g.startswith(w) for g in gold)


print("3) Tại chỗ đổi được (biên ln(5/3)), so từ nền và từ đối thủ với câu chuẩn:")
with open(out, "w", encoding="utf-8") as f:
    tong = {0: Counter(), 1: Counter()}
    for k in sorted(d["K"]):
        x = sorted(c for c in CD[k] if S.in_margin(c[0]))
        if not x:
            continue
        gold = D.words(T[k]["target_instruction"])
        ds = []
        for g, t, a, v in x:
            wa, wv = tu(k, t, a), tu(k, t, v)
            pre = dec(G[k]["ids"][:t] + [v])
            mau = [D.exec_of(Q[i][k]) for i, m in enumerate(M[k]["mau"], 1) if m.startswith(pre)]
            ds.append(dict(vi_tri=t, khoang_cach=round(g, 4), nen=wa, doi_thu=wv, nen_trong_cau_chuan=hop(wa, gold), doi_thu_trong_cau_chuan=hop(wv, gold), mau_di_qua=len(mau), mau_dat=sum(mau)))
        c = tong[ex[k]]
        c["bước"] += 1
        nd = [y for y in ds if y["doi_thu"] not in CHUC]
        c["có đối thủ là từ nội dung"] += bool(nd)
        c["có đối thủ nội dung trong câu chuẩn, nền thì không"] += any(y["doi_thu_trong_cau_chuan"] and not y["nen_trong_cau_chuan"] for y in nd)
        c["mọi chỗ đổi: nền trong câu chuẩn, đối thủ thì không"] += all(y["nen_trong_cau_chuan"] and not y["doi_thu_trong_cau_chuan"] for y in ds)
        f.write(json.dumps(dict(episode_id=k[0], step_id=k[1], package=T[k]["package"], exec_nen=ex[k], cau_nen=G[k]["text"], cau_chuan=T[k]["target_instruction"], cho_doi=ds), ensure_ascii=False) + "\n")
for e, c in tong.items():
    print("  ", "đang đúng" if e else "đang sai", dict(c))
```

### rw1.py

SHA-256 `409b77f95ce3ffc3aba898f3b5fb65262d3f957c467a38aadc2176a7b2c2ce61`

```python
# -*- coding: utf-8 -*-
"""region_word_v1 (RW1) · CLI. Không đối số thì in trợ giúp. Lệnh `audit` không cần PyTorch."""
import argparse, json, os, sys
from collections import Counter
from pathlib import Path

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rw1_data as D


def cmd_audit(a):
    out = D.outside(a.out, a.repo)
    d = D.load_all(a.repo)
    tm, st = D.load_terms(a.terms)
    rows, early = D.audit(d, tm, st)
    for r in rows:
        print(f"{r[3]:<18} {r[0]}: kỳ vọng {r[1]} · thực {r[2]}")
    fo = D.folds(d["T"])
    f = lambda ks: [sum(fo[d["T"][k]["package"]] == i for k in ks) for i in range(5)]
    print("fold (bước / chạm / package):", f(d["T"]), f(d["K"]), [sum(v == i for v in fo.values()) for i in range(5)])
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(dict(bang=rows, terms=st, hash=d["hs"], fold=fo), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    te = Counter(r[3] for r in rows)
    print("TỔNG:", dict(te))
    return 1 if te["FAIL"] else 0


def cmd_tok(a):
    """Tokenizer thật, không trọng số. Câu lấy từ tệp đã lưu rồi mã hoá lại ⇒ KHÔNG phải ID greedy thật."""
    out = D.outside(a.out, a.repo)
    if not (a.processor and (Path(a.processor) / "tokenizer.json").exists()):
        print("BLOCKED_TOKENIZER")
        return 2
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    from transformers import AutoProcessor
    from rw1_window import is_open, reject
    from rw1_probe import pair_token, sha, view
    proc = AutoProcessor.from_pretrained(a.processor, local_files_only=True)
    tok = proc.tokenizer
    enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
    dec = lambda i: tok.decode(list(i), skip_special_tokens=False, clean_up_tokenization_spaces=False)
    eos, spe = {tok.eos_token_id, 151643}, set(tok.all_special_ids) | set(tok.get_added_vocab().values())
    one = lambda s: (enc(s)[0] if len(enc(s)) == 1 else None)
    # ca đơn lẻ
    ca = []

    def c(ten, pre, tok_s, want):
        p, v = enc(pre), tok_s if isinstance(tok_s, int) else one(tok_s)
        got = "không phải 1 token" if v is None else reject(dec(p), dec(p + [v]), v, spe, eos)
        ca.append((ten, want, got, got == want))
    c("' the' mở từ 3", "Click on", " the", None)
    c("nối vào từ 2", "Click on", "ion", "đổi hai từ đầu")
    c("subword nối từ 3", "Click on Sec", "urity", None)
    c("từ 5", "Click on the Search", " bar", "chạm từ 5")
    c("dấu câu", "Click on the", ".", "không chữ/số")
    c("dấu cách", "Click on the", " ", "không chữ/số")
    c("EOS", "Click on the", tok.eos_token_id, "eos")
    c("token đặc biệt", "Click on the", tok.convert_tokens_to_ids("<|vision_start|>"), "đặc biệt")
    gear = enc(" ⚙")
    c("byte dở", "Click on the", gear[0] if len(gear) > 1 else enc("🛠")[0], "byte")
    for x in ca:
        print("PASS" if x[3] else "FAIL", *x[:3])
    d = D.load_all(a.repo)
    tm, st = D.load_terms(a.terms)
    _, early = D.audit(d, tm, st)
    chat = lambda r: proc.apply_chat_template([{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "image"}, {"type": "text",
           "text": "\n" + prompt_body(dict(goal=r["goal"], history=r["history"]), None)}]}], tokenize=False, add_generation_prompt=True)
    n = Counter()
    ly = Counter()
    for k, r in d["T"].items():
        s, p = d["M"][k]["greedy"], chat(r)
        b, x = enc(p), enc(p + s)
        n["bước"] += 1
        n["prompt là tiền tố ID"] += x[:len(b)] == b
        x = x[len(b):]
        n["giải mã lại đúng câu"] += dec(x) == s
        mo = nhan = False
        for t in range(len(x) + 1):
            pre = dec(x[:t])
            if not is_open(pre)[0]:
                continue
            mo = True
            v = x[t] if t < len(x) else tok.eos_token_id
            why = reject(pre, dec(x[:t] + [v]), v, spe, eos)
            ly[why or "nhận"] += 1
            nhan |= why is None
        n["có vị trí mở cửa sổ"] += mo
        n["có token kế tiếp được nhận"] += nhan
        n["từ 3–4 gồm nhiều token"] += (lambda w: any(len(enc(" " + q)) > 1 for q in w))(D.words(s)[2:4])
    print("câu greedy đã lưu, mã hoá lại:", dict(n))
    print("token kế tiếp tại vị trí mở:", dict(ly))
    cap = None
    if early is None:
        print("cặp G/D: CHƯA ĐO (BLOCKED_TERMS)")
    else:
        ct, tk, bo = 0, {}, Counter()
        for k in sorted(early):
            p, why = D.pair_text(d["T"][k], d["E"][k], tm)
            if not p:
                bo["chữ: " + why] += 1
                continue
            ct += 1
            q, why = pair_token(enc, dec, chat(d["T"][k]), p, spe, eos)
            if q:
                tk[k] = q
            else:
                bo["token: " + why] += 1
        fo = D.folds(d["T"])
        cap = dict(terms=st, nhan_som=len(early), pair_text=ct, pair_token=len(tk), pair_grid="PENDING_GRID", package=len({d["T"][k]["package"] for k in tk}),
                   fold=[sum(fo[d["T"][k]["package"]] == i for k in tk) for i in range(5)], loai=dict(bo))
        print("cặp G/D:", cap)
    out.mkdir(parents=True, exist_ok=True)
    (out / "tokens.json").write_text(json.dumps(dict(ca=ca, dem=n, ly_do=ly, cap=cap, tokenizer=sha(Path(a.processor) / "tokenizer.json")),
                                                ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if all(x[3] for x in ca) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sp = ap.add_subparsers(dest="cmd")
    p = sp.add_parser("selftest"); p.add_argument("--device", default="cpu", choices=["cpu"]); p.add_argument("--tiny"); p.add_argument("--repo")
    p = sp.add_parser("audit"); p.add_argument("--repo", required=True); p.add_argument("--out", required=True); p.add_argument("--terms")
    p = sp.add_parser("tokenizer-check"); p.add_argument("--repo", required=True); p.add_argument("--processor"); p.add_argument("--out", required=True); p.add_argument("--terms")
    p = sp.add_parser("probe")
    for x in ("--repo", "--data", "--processor", "--merged", "--adapter", "--terms"):
        p.add_argument(x)
    p.add_argument("--out", required=True); p.add_argument("--device", default="cpu"); p.add_argument("--limit", type=int, default=0)
    for x in ("--fixture", "--approved-probe", "--resume", "--small", "--greedy-only", "--ghi-hong"):
        p.add_argument(x, action="store_true")
    p = sp.add_parser("summarize"); p.add_argument("--trace", required=True); p.add_argument("--repo"); p.add_argument("--fixture", action="store_true"); p.add_argument("--terms")
    a = ap.parse_args()
    if not a.cmd:
        ap.print_help()
        return 0
    if a.cmd == "audit":
        return cmd_audit(a)
    if a.cmd == "tokenizer-check":
        return cmd_tok(a)
    if a.cmd == "selftest":
        from rw1_test import main as t
        return t(a)
    if a.cmd == "probe":
        if a.fixture:
            from rw1_fake import probe_fixture
            print(probe_fixture(a.out, a.resume))
        else:
            from rw1_probe import gpu_probe
            gpu_probe(a)
        return 0
    from rw1_sum import real_truth, show, summarize
    man = json.loads((Path(a.trace) / "manifest.json").read_text(encoding="utf-8"))
    if bool(man.get("fixture")) != a.fixture:
        raise D.Stop("LẪN fixture với trace thật")
    if a.fixture:
        from rw1_fake import fixture
        s = summarize(a.trace, fixture()[2])
    else:
        if not a.repo:
            raise D.Stop("thiếu --repo")
        s = summarize(a.trace, *real_truth(a.repo, a.terms))
    show(s)
    (Path(a.trace) / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### rw1_core.py

SHA-256 `d3e1e21ee8f09d65be5522e1038313c6c712641f10ffd37c54a5a99ec2c85789`

```python
# -*- coding: utf-8 -*-
"""RW1 · A4, A5, A7: hai đầu P/A, tầng ghép có giới hạn, loss. Cần PyTorch."""
import math
import torch
import torch.nn as nn
import torch.nn.functional as tF
from rw1_data import box_ok
from rw1_window import EPS_MIX, RHO, WIDTH, choose


class NumErr(ValueError):
    """Lỗi số ở đầu mới: ghi lại và trả nguyên quyết định nền."""


class BaseLogitErr(RuntimeError):
    """Logit nền hỏng (NaN/+inf/toàn -inf): dừng, không làm sạch."""


# ── lưới ảnh ─────────────────────────────────────────────────────────────────────────
def grid_hw(thw, merge=2):
    t, gh, gw = [int(x) for x in thw]
    if t != 1 or gh % merge or gw % merge:
        raise ValueError(f"lưới không hợp lệ {thw}")
    return gh // merge, gw // merge


def centers(thw, merge=2):
    """Tâm ô chuẩn hoá [0,1], raster theo hàng. → [Z,2] (x, y)."""
    mh, mw = grid_hw(thw, merge)
    y, x = torch.meshgrid((torch.arange(mh) + .5) / mh, (torch.arange(mw) + .5) / mw, indexing="ij")
    return torch.stack([x.flatten(), y.flatten()], 1)


def region(box, w, h, thw, merge=2):
    """Phân phối đều trên các ô có diện tích giao dương với hộp (cùng quy tắc patch_target của PATA)."""
    if not box_ok(box, w, h):
        raise ValueError(f"hộp sai/suy biến {box}")
    mh, mw = grid_hw(thw, merge)
    x1, x2 = box[0] * mw / w, box[2] * mw / w
    y1, y2 = box[1] * mh / h, box[3] * mh / h
    c, r = torch.arange(mw, dtype=torch.float64), torch.arange(mh, dtype=torch.float64)
    m = (((r < y2) & (r + 1 > y1))[:, None] & ((c < x2) & (c + 1 > x1))[None]).flatten().float()
    return m / m.sum()


# ── hai đầu ──────────────────────────────────────────────────────────────────────────
class PHead(nn.Module):
    """h (có mục tiêu) + V → logit cần chạm, log π trên ô. Không nhận nhãn."""

    def __init__(self, H, width=WIDTH):
        super().__init__()
        self.touch = nn.Linear(H, 1)
        self.q, self.k = nn.Linear(H, width, bias=False), nn.Linear(H, width, bias=False)
        self.width = width

    def forward(self, h, V):
        h, V = h.detach().float(), V.detach().float()
        return self.touch(h).squeeze(-1), tF.log_softmax(self.k(V) @ self.q(h) / math.sqrt(self.width), -1)


class AHead(nn.Module):
    """Ảnh + các ID đã sinh → phân phối ô cho từng ứng viên. Chữ ký không có h, goal, lịch sử, OCR, π."""

    def __init__(self, H, width=WIDTH):
        super().__init__()
        self.emb, self.gru, self.key = nn.Linear(H, width), nn.GRUCell(width, width), nn.Linear(H + 2, width)
        self.width = width

    def start(self):
        return self.key.weight.new_zeros(1, self.width)

    def step(self, state, e):
        return self.gru(self.emb(e.detach().float()).view(1, -1), state)

    def prefix(self, E):
        s = self.start()
        for e in E:
            s = self.step(s, e)
        return s

    def forward(self, state, E_cand, V, xy):
        """state [1,32] sau tiền tố; E_cand [n,H]; → log A [n,Z]. Không cập nhật state."""
        n = E_cand.shape[0]
        s = self.gru(self.emb(E_cand.detach().float()), state.expand(n, -1))
        k = self.key(torch.cat([V.detach().float(), xy.to(V.device).float()], 1))
        return tF.log_softmax(s @ k.T / math.sqrt(self.width), -1)


# ── A5 ───────────────────────────────────────────────────────────────────────────────
def fuse(b, A, pi, g, rho=RHO, eps_mix=EPS_MIX, valid=None):
    """b [n] (Σ=1), A [n,Z], π [Z] → dict(mult = 1+η·d, d, η, q, cap). Tính ở kiểu ≥ FP32 của đầu vào.
    max|d| ≤ 1e-7 ⇒ mult = 1 đúng tuyệt đối."""
    if valid is not None:
        A, pi = A[:, valid], pi[valid]
    Z = A.shape[1] if A.dim() == 2 else 0
    if b.numel() == 0 or Z == 0:
        raise NumErr("hỗ trợ rỗng")
    for n, x in (("b", b), ("A", A), ("π", pi), ("g", torch.as_tensor(g))):
        if x.is_floating_point() and torch.finfo(x.dtype).bits < 32:
            raise NumErr(f"{n} dưới FP32")
        if not torch.isfinite(x).all():
            raise NumErr(f"{n} không hữu hạn")
    for n, s in (("b", b.sum()), ("A", A.sum(1)), ("π", pi.sum())):
        if ((s - 1).abs() > 1e-4).any():
            raise NumErr(f"{n} không chuẩn hoá trên ô hợp lệ")
    A = (1 - eps_mix) * A + eps_mix / Z
    q = b @ A
    if (q <= 0).any():
        raise NumErr("q có ô bằng 0")
    d = A @ (pi / q - 1)
    m = d.abs().max()
    if m <= 1e-7:
        return dict(mult=torch.ones_like(b), d=d, eta=d.new_zeros(()), q=q, cap=False)
    r = rho / m
    eta = g * torch.clamp(r, max=1.0)
    return dict(mult=1 + eta * d, d=d, eta=eta, q=q, cap=bool(r < 1))


def simple_d(b, A, pi):
    """Nhánh so sánh ở C: d_simple[v] = s[v]/Σ_j b[j]s[j] − 1, s = A·π."""
    s = A @ pi
    return s / (b @ s) - 1


def split_logits(scores, C):
    """scores [V] → (b [n] FP64, M, logit C FP64, logit lớn nhất ngoài C). -inf là mặt nạ hợp lệ."""
    s = scores.detach().double()
    if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
        raise BaseLogitErr("logit nền NaN/+inf hoặc toàn -inf")
    idx = torch.tensor(C, dtype=torch.long, device=s.device)
    lc = s[idx]
    if not torch.isfinite(lc).all():
        raise NumErr("M bằng 0 hoặc ứng viên bị mặt nạ")
    M = (torch.logsumexp(lc, 0) - torch.logsumexp(s, 0)).exp()
    rest = s.clone()
    rest[idx] = -math.inf
    return torch.softmax(lc, 0), M, lc, rest.max().item()


def decide(scores, C, logA, logpi, g, rho=RHO):
    """Một quyết định greedy. → (ID, thông tin). Lỗi số ở đầu mới ⇒ trả nền + 'loi'; logit nền hỏng ⇒ BaseLogitErr."""
    base = int(torch.argmax(scores))
    if len(C) < 2 or base not in C:
        s = scores.detach()
        if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
            raise BaseLogitErr("logit nền NaN/+inf hoặc toàn -inf")
        return base, dict(ly_do="C không đủ")
    try:
        b, M, lc, rest = split_logits(scores, C)
        A, pi = (torch.softmax(x.detach().double(), -1).to(b.device) for x in (logA, logpi))
        f = fuse(b, A, pi, torch.as_tensor(float(g), dtype=torch.float64, device=b.device), rho)
        new = lc + torch.log(f["mult"])
        if not torch.isfinite(new).all():
            raise NumErr("logit mới không hữu hạn")
    except NumErr as e:
        return base, dict(loi=str(e))
    v = choose(base, C, {c: x for c, x in zip(C, new.tolist())}, rest)
    return v, dict(M=float(M), eta=float(f["eta"]), cap=f["cap"], doi=v != base)


# ── A7 ───────────────────────────────────────────────────────────────────────────────
def soft_ce(logq, t):
    return -(t.to(logq) * logq).sum(-1)


def swap_loss(b, logA, piG, piD, iG, iD, rho=RHO):
    """Giữ ảnh, tiền tố, b, A, C; đặt g=1; thay π bằng nhãn G rồi D. → (loss, Δ, cả hai chạm giới hạn?)."""
    b, A = b.detach(), logA.exp()
    fG, fD = (fuse(b, A, p.detach().to(A), 1.0, rho) for p in (piG, piD))
    lg, ld = torch.log(fG["mult"]), torch.log(fD["mult"])
    delta = (lg[iG] - lg[iD]) - (ld[iG] - ld[iD])
    return tF.softplus(-delta), delta, fG["cap"] and fD["cap"]


def total_loss(steps, P, A):
    """steps: mỗi bước một dict
       h, V, xy, touch(0/1), region (hoặc None),
       read: [(khoá, E_prefix, e_id, vùng)], khoá = (tiền tố, ID, tên vùng), trùng thì tính một lần
       swap: None | dict(E_prefix, E_cand, b, piG, piD, iG, iD)
    → (tổng hoặc None, {thành phần: (giá trị hoặc None = N/A, mẫu số)}). L_swap không đi qua P."""
    t, p, r, s = [], [], [], []
    for x in steps:
        lt, lpi = P(x["h"], x["V"])
        t.append(tF.binary_cross_entropy_with_logits(lt, lt.new_tensor(float(x["touch"]))))
        if x["touch"] and x.get("region") is not None:
            p.append(soft_ce(lpi, x["region"]))
        seen, one = set(), []
        for kh, Ep, e, reg in x.get("read") or []:
            if kh in seen:
                continue
            seen.add(kh)
            one.append(soft_ce(A(A.prefix(Ep), e[None], x["V"], x["xy"])[0], reg))
        if one:
            r.append(torch.stack(one).mean())
        w = x.get("swap")
        if w:
            la = A(A.prefix(w["E_prefix"]), w["E_cand"], x["V"], x["xy"])
            s.append(swap_loss(w["b"], la, w["piG"], w["piD"], w["iG"], w["iD"])[0])
    part = {n: (torch.stack(v).mean() if v else None, len(v)) for n, v in
            (("L_touch", t), ("L_plan", p), ("L_read", r), ("L_swap", s))}
    use = [v for v, _ in part.values() if v is not None]
    return (sum(use) if use else None), part


def read_tokens(decode, ids, terms):
    """Chỉ số token nằm trong từ 3–4 của câu và từ đó qua bộ lọc `terms` (mạo từ bị bỏ)."""
    from rw1_data import spans
    out, prev = [], ""
    for i in range(len(ids)):
        cur = decode(ids[: i + 1])
        sp = spans(cur)
        full = spans(decode(ids))
        if sp and full and cur.startswith(prev):
            hit = [j for j, (_, a, e) in enumerate(full) if a < len(cur) and e > len(prev)]
            if hit and all(j in (2, 3) for j in hit) and any(terms(full[j][0]) for j in hit):
                out.append(i)
        prev = cur
    return out


def build_read(decode, gold_ids, terms, regG, pair=None, regD=None):
    """Nhãn L_read của một bước: token nội dung từ 3–4 câu chuẩn → vùng G; cặp hợp lệ thêm ID phân biệt → vùng D.
    → [((tiền tố, ID, tên vùng), vị trí, vùng)] không trùng khoá."""
    out, seen = [], set()

    def add(pre, v, name, reg):
        k = (tuple(pre), v, name)
        if k not in seen:
            seen.add(k)
            out.append((k, len(pre), reg))
    for i in read_tokens(decode, gold_ids, terms):
        add(gold_ids[:i], gold_ids[i], "G", regG)
    if pair is not None:
        add(pair["prefix"], pair["id_d"], "D", regD)
    return out
```

### rw1_data.py

SHA-256 `71841bb85eba281eeddab9d1418e68706249f133d1955acdd4917b1557eedd9c`

```python
# -*- coding: utf-8 -*-
"""RW1 · dữ liệu: đọc, kiểm hash, đếm A2, fold, cặp G/D ở mức chữ. Chỉ dùng thư viện chuẩn."""
import hashlib, json, re
from collections import Counter
from pathlib import Path

HASH = {
    "runs/sa_spice_v3/split/train_v3.jsonl": "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
    "runs/sa_spice_v3/mau_k1/mau_0.jsonl": "4c835f3e0ec88dea3396183148f4ea817c823e17d29e21e99a54a9d6ed2eb482",
    "runs/sa_spice_v3/mau_k1/mau_1.jsonl": "f56f30544e5b8c59e614e8e43aea29cd644b9162c0cef2c5858e1edc70da934d",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k0_raw.jsonl": "e773612f729ca143d9a5df157fbc74ab198d3504f42c460ce8892bf376e72b9c",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k1_raw.jsonl": "684f966c14e1744be671e4c961b9ade9b1b6b6fc1bd3985e46d99150699e3d93",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k2_raw.jsonl": "8d1908fc79a503ed664bf0020ae8fb6a6ce60077074bd0cc7cab61203d851929",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k3_raw.jsonl": "2cc7fa7a10bba0b9d60c57f55c0908d3549a1782c36337eab12e68ca923b49fb",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k4_raw.jsonl": "51fb7e1df1943158dfca054bb39d83749fbdf97d11be3ef985f12d8e61a30d47",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k5_raw.jsonl": "a32111740e336f343e166ba9ded3a2eb878f9f95a4e83923bb633f94c4bae410",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k6_raw.jsonl": "a3e9983e75fd5a256ec6649b1aa19690f416d44bc99cbe03afe0982fbb85ca7f",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k7_raw.jsonl": "ecce909eee993f286d35b48292d4d62e862e4ad02a38ae5fc64c363dc88cdafe",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k8_raw.jsonl": "8ee2d9f2a720e28936835cf325af033fc8d690882e46ed0810c5ab0f6c48aa8f",
    "harness/dg1_cache/train_ac/descriptors_trueD.jsonl": "f90d0f957b9cd356a65a5362ef03c28f3ac63f5c0ff282a5027a1cd9a130f3ca",
}
F = list(HASH)
TRAIN, MAU, SCORE, DESC = F[0], F[1:3], F[3:12], F[12]
TOUCH = ("click", "long_press")
OPEN = {"click", "tap", "select", "press"}
ACT = {"click": 616, "long_press": 6, "scroll": 135, "input_text": 49, "open_app": 85, "navigate_back": 39, "wait": 70}
WORD = re.compile("[a-z0-9]+")


class Stop(SystemExit):
    """Dừng có lý do; không ghi kết quả."""


def words(s):
    return WORD.findall((s or "").lower())


def spans(s):
    """[(từ, đầu, cuối)] trên chuỗi gốc; None nếu lowercase làm đổi độ dài (không ánh xạ được vị trí)."""
    low = (s or "").lower()
    if len(low) != len(s or ""):
        return None
    return [(m.group(), m.start(), m.end()) for m in WORD.finditer(low)]


def key(r):
    return (r["episode_id"], r["step_id"])


def read(path, allow=None, want=None):
    """Đọc jsonl theo khoá; sai hash hay khoá trùng thì dừng trước khi trả dict."""
    out, h = {}, hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            h.update(line)
            r = json.loads(line)
            k = key(r)
            if allow is not None and k not in allow:
                continue
            if k in out:
                raise Stop(f"KHOÁ TRÙNG {k} trong {path}")
            out[k] = r
    if want and h.hexdigest() != want:
        raise Stop(f"HASH LỆCH {path}: {h.hexdigest()} ≠ {want}")
    return out, h.hexdigest()


def merge(a, b):
    chung = set(a) & set(b)
    if chung:
        raise Stop(f"KHOÁ GIAO giữa hai shard: {sorted(chung)[:3]}")
    return {**a, **b}


def exec_of(row):
    """Điểm Exec-Voronoi đã lưu; thiếu `executable` chỉ hợp lệ khi có `bo_qua`, tính 0."""
    if "executable" in row:
        return int(row["executable"])
    if "bo_qua" not in row:
        raise Stop(f"THIẾU executable mà không có bo_qua: {key(row)}")
    return 0


def check_sent(row, text):
    """Câu trong tệp điểm phải trùng từng ký tự với câu đã sinh (kể cả khoảng trắng)."""
    if "sent" in row:
        if row["sent"] != text:
            raise Stop(f"SENT LỆCH {key(row)}: {row['sent']!r} ≠ {text!r}")
    elif "bo_qua" not in row:
        raise Stop(f"THIẾU sent mà không có bo_qua: {key(row)}")


def outside(path, repo):
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


# ── bộ lọc `terms` của phụ lục: chưa có nguyên văn ⇒ không có mặc định ──────────────
def load_terms(path):
    """Đọc quy tắc từ JSON {"status","min_len","stop","drop_digit"}. Không có tệp ⇒ None (BLOCKED_TERMS)."""
    if not path:
        return None, "BLOCKED_TERMS"
    c = json.load(open(path, encoding="utf-8"))
    return make_terms(c["min_len"], c["stop"], c["drop_digit"]), c["status"]


def make_terms(min_len, stop, drop_digit):
    """drop_digit: "" giữ số · "all" bỏ từ toàn số · "any" bỏ từ có chữ số."""
    stop = set(stop)

    def terms(s):
        return [w for w in words(s) if len(w) >= min_len and w not in stop
                and not (drop_digit == "all" and w.isdigit()) and not (drop_digit == "any" and re.search("[0-9]", w))]
    return terms


def only(e, terms):
    """(từ riêng G, từ riêng D) giữ thứ tự xuất hiện; None nếu khác vai trò hoặc một bên không có từ riêng."""
    if e["role"] != e["role_neg"]:
        return None
    g, d = terms(e["name"]), terms(e["name_neg"])
    ug, ud = [w for w in g if w not in d], [w for w in d if w not in g]
    return (ug, ud) if ug and ud else None


# ── A2 ───────────────────────────────────────────────────────────────────────────────
def load_all(repo):
    repo = Path(repo)
    T, h = read(repo / TRAIN, want=HASH[TRAIN])
    hs = {TRAIN: h}
    K = {k for k, r in T.items() if r["action"]["action_type"] in TOUCH}
    m = []
    for p in MAU:
        x, hs[p] = read(repo / p, want=HASH[p])
        m.append(x)
    M = merge(*m)
    Q = []
    for p in SCORE:
        x, hs[p] = read(repo / p, want=HASH[p])
        Q.append(x)
    E, hs[DESC] = read(repo / DESC, allow=K, want=HASH[DESC])
    return dict(T=T, K=K, M=M, m=m, Q=Q, E=E, hs=hs)


def audit(d, terms, status):
    """Trả danh sách (tên, kỳ vọng, thực, trạng thái). Số thực luôn tính từ dữ liệu."""
    T, K, M, Q, E = d["T"], d["K"], d["M"], d["Q"], d["E"]
    out = []

    def row(name, exp, act):
        out.append((name, exp, act, "PASS" if exp == act else "FAIL"))
    row("bước / episode / package", (1000, 1000, 369), (len(T), len({k[0] for k in T}), len({r["package"] for r in T.values()})))
    row("số bước từng loại", ACT, dict(Counter(r["action"]["action_type"] for r in T.values())))
    row("hai shard câu", (500, 500, 1000), (len(d["m"][0]), len(d["m"][1]), len(M)))
    row("khoá câu = khoá TRAIN-v3", True, set(M) == set(T))
    row("khoá mỗi tệp điểm = khoá chạm", [622] * 9, [len(q) if set(q) == K else -1 for q in Q])
    row("câu chuẩn trong tệp câu = TRAIN-v3", True, all(M[k]["gold"] == T[k]["target_instruction"] for k in T))
    txt = lambda k, i: M[k]["greedy"] if i == 0 else M[k]["mau"][i - 1]
    khop = sum(q[k]["sent"] == txt(k, i) if "sent" in q[k] else "bo_qua" in q[k] for i, q in enumerate(Q) for k in K)
    row("câu chấm = câu sinh từng ký tự (hoặc bo_qua)", 9 * 622, khop)
    ok = [{k: exec_of(q[k]) for k in K} for q in Q]
    row("greedy đạt / ≥1 mẫu trong 8 đạt", (382, 456), (sum(ok[0].values()), sum(any(o[k] for o in ok[1:]) for k in K)))
    row("dòng bo_qua trong 9×622", 19, sum("bo_qua" in q[k] for q in Q for k in K))
    row("có descriptor", 618, len(E))
    O = {k for k in K if len(w := words(M[k]["greedy"])) >= 2 and w[0] in OPEN}
    row("greedy mở bằng click/tap/select/press, ≥2 từ", 572, len(O))

    def alt(k, flip=None, win=False):
        g = words(M[k]["greedy"])
        for i, s in enumerate(M[k]["mau"], 1):
            w = words(s)
            if w[:2] == g[:2] and w != g and (flip is None or ok[i][k] == flip) and (not win or w[2:4] != g[2:4]):
                return True
        return False
    row("có mẫu khác, cùng hai từ đầu", 557, sum(alt(k) for k in O))
    R = {k for k in O if not ok[0][k] and alt(k, 1)}
    P = {k for k in O if ok[0][k] and alt(k, 0)}
    row("greedy sai có mẫu đúng / đúng có mẫu sai", (52, 130), (len(R), len(P)))
    row("như trên và khác ở từ 3 hoặc 4", (46, 118), (sum(alt(k, 1, True) for k in R), sum(alt(k, 0, True) for k in P)))
    early = None
    if terms is None:
        for n, e in (("cặp cùng vai trò có từ riêng", 286), ("câu chuẩn nhắc từ riêng G, không nhắc D", 216),
                     ("có từ riêng G ở vị trí 3 hoặc 4", 176), ("giao 52/130 với nhãn sớm", (7, 32))):
            out.append((n, e, "CHƯA ĐO", "BLOCKED_TERMS"))
    else:
        pr = {k: u for k, e in E.items() if (u := only(e, terms))}
        gold = {k: words(T[k]["target_instruction"]) for k in pr}
        men = {k for k, (g, x) in pr.items() if set(g) & set(gold[k]) and not set(x) & set(gold[k])}
        early = {k for k in men if set(pr[k][0]) & set(gold[k][2:4])}
        n0 = len(out)
        row("cặp cùng vai trò có từ riêng", 286, len(pr))
        row("câu chuẩn nhắc từ riêng G, không nhắc D", 216, len(men))
        row("có từ riêng G ở vị trí 3 hoặc 4", 176, len(early))
        row("giao 52/130 với nhãn sớm", (7, 32), (len(R & early), len(P & early)))
        if status != "NGUYEN_VAN":
            out[n0:] = [(a, b, c, "TẠM, KHÔNG DÙNG") for a, b, c, _ in out[n0:]]
    return out, early


def folds(T, n=5):
    """5 fold theo package: sắp theo SHA-256 của '101:<package>' rồi chia i mod 5."""
    ps = sorted({r["package"] for r in T.values()}, key=lambda p: hashlib.sha256(f"101:{p}".encode("utf-8")).hexdigest())
    return {p: i % n for i, p in enumerate(ps)}


# ── A6 bước 1–2, mức chữ ─────────────────────────────────────────────────────────────
def box_ok(b, w, h):
    try:
        x1, y1, x2, y2 = [float(v) for v in b]
    except (TypeError, ValueError):
        return False
    return 0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h


def pair_text(rec, e, terms):
    """→ (dict | None, lý do). Thay từ riêng G sớm nhất ở vị trí 3–4 bằng từ riêng D đầu tiên trong name_neg."""
    if not (box_ok(e.get("box"), rec["w"], rec["h"]) and box_ok(e.get("box_neg"), rec["w"], rec["h"])):
        return None, "hộp"
    u = only(e, terms)
    if not u:
        return None, "từ riêng"
    gold = rec["target_instruction"]
    sp, sn = spans(gold), spans(e["name_neg"])
    if sp is None or sn is None:
        return None, "unicode"
    hit = next((s for s in sp[2:4] if s[0] in u[0]), None)
    if hit is None:
        return None, "vị trí 3–4"
    d = next(s for s in sn if s[0] == u[1][0])
    wd = e["name_neg"][d[1]:d[2]]                                   # giữ mặt chữ của D như trên màn
    return dict(gold=gold, swap=gold[:hit[1]] + wd + gold[hit[2]:], start=hit[1], end_g=hit[2],
                end_d=hit[1] + len(wd), word_g=hit[0], word_d=d[0]), None
```

### rw1_fake.py

SHA-256 `1b22fa7bbb25a92b41fe0b72a7ea4cd642bca5b4f6a43564704edc432ca88622`

```python
# -*- coding: utf-8 -*-
"""RW1 · mô hình và tokenizer GIẢ cho fixture CPU. Không phải Qwen; số ở đây không nói gì về hiệu quả."""
import hashlib, math
import torch
from rw1_probe import CFG, code_sha, run

PIECES = ["<eos>", "<pad>", "Click", "Tap", "Swipe", "Press", " on", " the", " Sec", "urity", " Notifications", " Settings", " tab", " button",
          ".", " ", b"\xe2\x9a", b"\x99", " up", "ification", " icon", " back", " a", " Menu", " Not", "ifications", " the Menu tab", ","]
ID = {p: i for i, p in enumerate(PIECES)}
H = 24


def seed_of(*x):
    return int(hashlib.sha256(repr(x).encode()).hexdigest()[:12], 16)


def rnd(shape, *x):
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed_of(*x)))


class FakeRunner:
    eos, special = {0}, {0, 1}
    grid = [1, 8, 6]                                                # 4×3 ô sau gộp

    def __init__(self, scripts):
        self.scripts, self.table = scripts, rnd((len(PIECES), H), "emb")

    def decode(self, ids):
        return b"".join(p if isinstance(p, bytes) else p.encode() for p in (PIECES[i] for i in ids)).decode("utf-8", "replace")

    def text(self, ids):
        return self.decode([i for i in ids if i not in self.special]).strip()

    def encode(self, s):
        """Tham lam dài nhất; cho phép một từ nhiều token."""
        b, out = s.encode(), []
        ps = sorted(((p if isinstance(p, bytes) else p.encode(), i) for p, i in ID.items()), key=lambda x: -len(x[0]))
        while b:
            p, i = next((p, i) for p, i in ps if b.startswith(p))
            out.append(i)
            b = b[len(p):]
        return out

    def prompt(self, v):
        return dict(img=v["image"], h=rnd((H,), "h", v["goal"], tuple(v["history"])), V=rnd((12, H), "V", v["image"]))

    def logits(self, ctx, prefix):
        ids, riv = self.scripts[ctx["img"]]
        s = -3 + .5 * torch.tanh(rnd((len(PIECES),), "n", tuple(prefix)))
        t = len(prefix)
        if list(prefix) == ids[:t] and t < len(ids):
            s[ids[t]] = 10.0
            for v, gap in riv.get(t, []):
                s[v] = 10.0 - gap
        else:                                                        # ngoài kịch bản: phụ thuộc đúng tiền tố mới
            s[0 if t >= len(ids) else 12 + seed_of("x", tuple(prefix)) % 2] = 10.0
        return s

    def greedy(self, ctx, hook=None):
        ids, sc = [], []
        while len(ids) < CFG["max_new_tokens"]:
            s = self.logits(ctx, ids)
            sc.append(s)
            ids.append(int(s.argmax()) if hook is None else hook(list(ids), s))
            if ids[-1] in self.eos:
                break
        return ids, sc, self.grid

    def teacher(self, ctx, prefix):
        return self.logits(ctx, prefix)


def fixture():
    c, on, the, sec, ur, noti, st, tab, e = (ID[x] for x in ("Click", " on", " the", " Sec", "urity", " Notifications", " Settings", " tab", "<eos>"))
    base = [c, on, the, sec, ur, tab, e]
    S = {  # khoá: (loại, exec, câu, đối thủ {vị trí: [(id, khoảng cách logit)]})
        1: ("click", 0, base, {3: [(noti, .3)]}), 2: ("click", 0, base, {3: [(noti, 2.0)]}), 3: ("click", 1, base, {3: [(noti, .2)]}),
        4: ("click", 0, base, {3: [(ID["."], .1), (noti, 1.0)]}), 5: ("long_press", 0, [ID["Swipe"], ID[" up"], e], {}),
        6: ("navigate_back", None, [ID["Press"], ID[" back"], e], {}), 7: ("scroll", None, [ID["Swipe"], ID[" up"], e], {}),
        8: ("click", 1, [c, e], {}), 9: ("input_text", None, [ID["Tap"], on, the, st, e], {3: [(sec, .3)]})}
    recs, truth, scr = [], {}, {}
    for k, (loai, ex, ids, riv) in S.items():
        im = f"gia_{k}.png"
        scr[im] = (ids, riv)
        recs.append(dict(episode_id=k, step_id=0, image=im, goal=f"mục tiêu {k}", history=[], action=dict(action_type=loai), package=f"p{k % 4}", w=300, h=400,
                         target_instruction="BẪY"))
        truth[(k, 0)] = dict(loai=loai, exec=ex, package=f"p{k % 4}", w=300, h=400, box=[0, 0, 90, 90], box_neg=[200, 200, 290, 290])
    R = FakeRunner(scr)
    for r in recs:
        truth[(r["episode_id"], 0)]["cache"] = R.text(S[r["episode_id"]][2])
    pairs = {(1, 0): dict(prefix=[c, on, the], id_g=sec, id_d=noti), (3, 0): dict(prefix=[ID["Tap"], on, the], id_g=sec, id_d=noti)}
    return R, recs, truth, pairs


def manifest():
    return dict(cfg=CFG, fixture=True, terms="FIXTURE", code=code_sha(), torch=torch.__version__)


def probe_fixture(out, resume=False):
    R, recs, truth, pairs = fixture()
    return run(R, recs, pairs, out, manifest(), resume)
```

### rw1_probe.py

SHA-256 `f7af69cdac27f1e49158dd0b14bf7391633a475dc23b9507d6100838767a6531`

```python
# -*- coding: utf-8 -*-
"""RW1 · thu trace greedy/teacher trên mô hình đóng băng. Một giao diện cho Qwen thật và mô hình giả."""
import hashlib, json, math, os, platform, sys, time
from pathlib import Path
import torch
from rw1_data import DESC, HASH, TOUCH, TRAIN, Stop, folds, key, load_terms, outside, pair_text, read
from rw1_window import EPS_MIX, K, LN53, MAX_NEW, RHO, SEED, WIDTH, candidates, reject
from rw1_core import decide

HERE = Path(__file__).resolve().parent
CFG = dict(K=K, rho=RHO, width=WIDTH, eps_mix=EPS_MIX, seed=SEED, max_new_tokens=MAX_NEW)
MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
GEN = dict(max_new_tokens=MAX_NEW, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def code_sha():
    return {p.name: sha(p) for p in sorted(HERE.glob("rw1*.py"))}


def view(rec):
    """Phần duy nhất của bản ghi mà đường sinh được thấy: ảnh, mục tiêu, lịch sử."""
    return dict(image=rec["image"], goal=rec["goal"], history=list(rec.get("history") or []))


# ── một vị trí ───────────────────────────────────────────────────────────────────────
def position(R, prefix, scores):
    s = scores.detach().float()
    if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
        raise Stop("LOGIT NỀN HỎNG (NaN/+inf/toàn -inf)")
    val, idx = torch.topk(s, min(K, s.numel()))
    top = list(zip(idx.tolist(), val.tolist()))
    am = int(torch.argmax(s))
    C, bad, why = candidates(R.decode, prefix, top, R.special, R.eos)
    second = next((v, x) for v, x in top if v != am)
    return dict(top=top, lse=float(torch.logsumexp(s.double(), 0)), argmax=am, s1=float(s[am]), id2=second[0], s2=second[1],
                C=C, loai={str(k): v for k, v in bad.items()}, dong=why)


MAX_HONG = 5                                                        # quá số này thì coi như hỏng hệ thống, dừng cả lượt


def broken(s):
    return bool(torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any())


def greedy_row(R, rec, ghi_hong=False):
    """ghi_hong: gặp logit nền hỏng thì đánh dấu `hong` và giữ nguyên ID nền (không làm sạch, không can thiệp được);
    mặc định vẫn dừng cả lượt."""
    ids, scores, thw = R.greedy(R.prompt(view(rec)))
    pos, hong = [], None
    for t, s in enumerate(scores):
        if ghi_hong and broken(s):
            hong = t
            break
        p = position(R, ids[:t], s)
        if p["argmax"] != ids[t]:
            raise Stop(f"ARGMAX ≠ ID đã sinh tại {key(rec)} vị trí {t}")
        pos.append(p)
    return dict(episode_id=rec["episode_id"], step_id=rec["step_id"], mode="greedy", ids=ids, text=R.text(ids), pos=pos,
                grid=thw, hong=hong, het="eos" if ids and ids[-1] in R.eos else ("độ dài" if len(ids) >= MAX_NEW else "khác"))


def teacher_row(R, rec, pr):
    s = R.teacher(R.prompt(view(rec)), pr["prefix"])
    return dict(episode_id=rec["episode_id"], step_id=rec["step_id"], mode="teacher", prefix=pr["prefix"], id_g=pr["id_g"],
                id_d=pr["id_d"], pos=position(R, pr["prefix"], s))


# ── can thiệp (chỉ dùng trong fixture ở A; dành cho C/D) ─────────────────────────────
class Rewriter:
    """Một đối tượng cho MỘT câu: tắt sau lần đổi ID đầu tiên."""

    def __init__(self, R, heads):
        self.R, self.heads, self.done, self.log = R, heads, False, []

    def __call__(self, prefix, scores):
        am = int(torch.argmax(scores))
        if self.done:
            return am
        p = position(self.R, prefix, scores)
        if len(p["C"]) < 2 or am not in p["C"]:
            return am
        logA, logpi, g = self.heads(prefix, p["C"])
        v, info = decide(scores.float(), p["C"], logA, logpi, g)
        self.log.append(dict(t=len(prefix), nen=am, moi=v, **info))
        self.done = v != am
        return v


# ── cặp ở mức token (A6 bước 3) ──────────────────────────────────────────────────────
def pair_token(encode, decode, prompt, p, special, eos):
    """Mã hoá hai câu trong đúng ngữ cảnh prompt/assistant, tìm ID khác đầu tiên. → (dict | None, lý do)."""
    base = encode(prompt)
    a, b = encode(prompt + p["gold"]), encode(prompt + p["swap"])
    n = len(base)
    if a[:n] != base or b[:n] != base:
        return None, "prompt đổi token"
    a, b = a[n:], b[n:]
    i = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), None)
    if i is None:
        return None, "không có ID khác"
    pre = a[:i]
    t0 = decode(pre)
    for ids, end in ((a, p["end_g"]), (b, p["end_d"])):
        if len(decode(ids[: i + 1])) <= p["start"] or len(t0) >= end:
            return None, "khác biệt ngoài từ thay"
        r = reject(t0, decode(ids[: i + 1]), ids[i], special, eos)
        if r:
            return None, "A3: " + r
    from rw1_window import is_open
    ok, why = is_open(t0)
    if not ok:
        return None, "cửa sổ: " + why
    return dict(prefix=pre, id_g=a[i], id_d=b[i]), None


# ── ghi/nối tiếp ─────────────────────────────────────────────────────────────────────
def load_trace(path, mode):
    """Đọc tệp trace; dòng dở, sai mode hay trùng khoá đều bị từ chối."""
    out = {}
    if not Path(path).exists():
        return out
    raw = Path(path).read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise Stop(f"TRACE DỞ DANG: dòng cuối bị cắt trong {path}")
    for i, l in enumerate(raw.splitlines()):
        try:
            r = json.loads(l)
        except ValueError:
            raise Stop(f"TRACE DỞ DANG: dòng {i + 1} không đọc được trong {path}")
        if r.get("mode") != mode:
            raise Stop(f"LẪN MODE: {r.get('mode')} trong tệp {mode}")
        if key(r) in out:
            raise Stop(f"KHOÁ TRÙNG {key(r)} trong {path}")
        out[key(r)] = r
    return out


def run(R, recs, pairs, out, man, resume=False, ghi_hong=False):
    out = Path(out)
    man = json.loads(json.dumps(dict(man, khoa=[list(key(r)) for r in recs], khoa_teacher=[list(k) for k in pairs])))
    mp = out / "manifest.json"
    if mp.exists():
        if not resume:
            raise Stop(f"ĐÃ CÓ {mp}: dùng --resume hoặc thư mục khác (không ghi đè)")
        cu = json.loads(mp.read_text(encoding="utf-8"))
        lech = [k for k in sorted(set(cu) | set(man)) if cu.get(k) != man.get(k)]
        if lech:
            raise Stop(f"MANIFEST LỆCH ở {lech}: không nối tiếp")
    else:
        out.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    dem = {}
    for mode, todo in (("greedy", [(r, None) for r in recs]), ("teacher", [(r, pairs[key(r)]) for r in recs if key(r) in pairs])):
        fp = out / f"trace_{mode}.jsonl"
        old = load_trace(fp, mode)
        la = set(old) - {key(r) for r, _ in todo}
        if la:
            raise Stop(f"KHOÁ LẠ trong {fp}: {sorted(la)[:3]}")
        moi, t0, n_hong = 0, time.time(), sum(v.get('hong') is not None for v in old.values())
        with open(fp, "a", encoding="utf-8") as f:
            for r, p in todo:
                if key(r) in old:
                    continue
                row = greedy_row(R, r, ghi_hong) if mode == "greedy" else teacher_row(R, r, p)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                moi += 1
                if row.get("hong") is not None:
                    n_hong += 1
                    print(f"  ⚠️ LOGIT NỀN HỎNG {key(r)} từ vị trí {row['hong']}: ghi dấu, giữ ID nền", flush=True)
                    if n_hong > MAX_HONG:
                        raise Stop(f"LOGIT NỀN HỎNG ở hơn {MAX_HONG} bước")
                if moi % 25 == 0:
                    s = (time.time() - t0) / moi
                    print(f"  {mode} {len(old) + moi}/{len(todo)} · {s:.2f} s/bước · còn ~{s * (len(todo) - len(old) - moi) / 60:.1f} phút", flush=True)
        dem[mode] = (len(old), moi)
        print(f"[{mode}] bước cũ {len(old)} · bước mới {moi} · cần {len(todo)}", flush=True)
    return dem


# ── Qwen ─────────────────────────────────────────────────────────────────────────────
class QwenRunner:
    def __init__(self, model, proc, data, prompt_body, sys_text, ocr):
        self.m, self.p, self.data, self.body, self.sys, self.ocr = model, proc, Path(data), prompt_body, sys_text, ocr
        tok = proc.tokenizer
        e = model.generation_config.eos_token_id
        self.eos = set(e if isinstance(e, (list, tuple)) else [e]) | {tok.eos_token_id}
        self.special = set(tok.all_special_ids) | set(tok.get_added_vocab().values())
        self.dev = next(model.parameters()).device

    def decode(self, ids):
        return self.p.tokenizer.decode(list(ids), skip_special_tokens=False, clean_up_tokenization_spaces=False)

    def text(self, ids):
        return self.p.decode(ids, skip_special_tokens=True).strip()

    def chat(self, v):
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr.get(v["image"]))}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def prompt(self, v):
        from PIL import Image
        img = Image.open(self.data / v["image"]).convert("RGB")
        return self.p(text=[self.chat(v)], images=[img], return_tensors="pt").to(self.dev)

    def _gen(self, inp, **kw):
        with torch.no_grad():
            return self.m.generate(**inp, **{**GEN, **kw})

    def plain(self, inp):
        return self._gen(inp)[0][inp["input_ids"].shape[1]:].tolist()

    def greedy(self, inp, hook=None):
        L = inp["input_ids"].shape[1]
        kw = {}
        if hook is not None:
            from transformers import LogitsProcessor, LogitsProcessorList

            class Proc(LogitsProcessor):
                def __call__(s_, ids, sc):
                    v = hook(ids[0][L:].tolist(), sc[0])
                    if v != int(sc[0].argmax()):
                        sc = torch.full_like(sc, -math.inf)
                        sc[0, v] = 0.0
                    return sc
            kw = dict(logits_processor=LogitsProcessorList([Proc()]))
        g = self._gen(inp, output_scores=True, return_dict_in_generate=True, **kw)
        return g.sequences[0][L:].tolist(), [s[0].float().cpu() for s in g.scores], inp["image_grid_thw"][0].tolist()

    def teacher(self, inp, prefix):
        """Điểm quyết định ngay trước ID phân biệt: nối tiền tố vào prompt rồi xin đúng một token, cùng xử lý logit."""
        x = dict(inp)
        if prefix:
            add = torch.tensor([prefix], device=self.dev)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for k in ("attention_mask", "mm_token_type_ids"):
                if k in x:
                    x[k] = torch.cat([x[k], torch.full_like(add, 1 if k == "attention_mask" else 0)], 1)
        g = self._gen(x, output_scores=True, return_dict_in_generate=True, max_new_tokens=1)
        return g.scores[0][0].float().cpu()

    def features(self, inp):
        """h tại token cuối của prompt sau prefill; V = đầu ra tháp ảnh đã chiếu về chiều văn bản, trước khi trộn chữ."""
        got = {}
        vis = self.m.model.visual if hasattr(self.m.model, "visual") else self.m.visual

        def hk(_, __, o):
            got["V"] = o if torch.is_tensor(o) else (o.pooler_output if getattr(o, "pooler_output", None) is not None else o[0])
        hd = vis.register_forward_hook(hk)
        try:
            with torch.no_grad():
                o = self.m(**inp, output_hidden_states=True, use_cache=True)
        finally:
            hd.remove()
        t, gh, gw = inp["image_grid_thw"][0].tolist()
        Z = t * gh * gw // vis.config.spatial_merge_size ** 2
        if got["V"].shape[0] != Z:
            raise Stop(f"SỐ Ô {got['V'].shape[0]} ≠ {Z}")
        return o.hidden_states[-1][0, -1].float(), got["V"].float()


def gpu_probe(a):
    """Đường B. Chỉ chạy sau khi người dùng duyệt trong chat và có --approved-probe."""
    if not a.approved_probe:
        raise Stop("CHƯA DUYỆT: đo trên mô hình thật cần người dùng duyệt, rồi mới thêm --approved-probe")
    for n in ("repo", "data", "processor", "merged", "out"):
        if not getattr(a, n):
            raise Stop(f"thiếu --{n}")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    out = outside(a.out, a.repo)
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import transformers
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    T, _ = read(Path(a.repo) / TRAIN, want=HASH[TRAIN])
    rows = list(T.values())
    need = {r["image"] for r in rows}
    ocr = {o["image"]: o for o in map(json.loads, open(Path(a.data) / "ocr.jsonl", encoding="utf-8")) if o["image"] in need}
    thieu = [r["image"] for r in rows if r["image"] not in ocr or not (Path(a.data) / r["image"]).exists()]
    if thieu:
        raise Stop(f"THIẾU ảnh/OCR: {len(thieu)}")
    tm, st = load_terms(a.terms)
    if tm is None and not a.greedy_only:
        raise Stop("BLOCKED_TERMS: chưa có quy tắc terms nên không dựng được cặp teacher; thêm --terms hoặc --greedy-only")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    proc = AutoProcessor.from_pretrained(a.processor, min_pixels=200704, max_pixels=1003520, local_files_only=True)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt).eval()
    mk = lambda mm: QwenRunner(mm, proc, a.data, prompt_body, SYS, ocr)
    dau = rows[0::2][:8]                                              # 8 câu đầu shard 0 của sa3_mau.py
    if a.adapter:                                                     # s1_merged + sft_final → hoà, kiểm trước/sau
        from peft import PeftModel
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        m = PeftModel.from_pretrained(m, a.adapter).eval()
        R0 = mk(m)
        with torch.no_grad():
            truoc = [(m(**(x := R0.prompt(view(r)))).logits[0, -1].float().cpu(), R0.text(R0.plain(x))) for r in dau]
        m = m.merge_and_unload().eval()
        R0 = mk(m)
        with torch.no_grad():
            lech = [((m(**(x := R0.prompt(view(r)))).logits[0, -1].float().cpu() - l).abs().max().item(), R0.text(R0.plain(x)) == g)
                    for r, (l, g) in zip(dau, truoc)]
        print(f"[hoà] max|Δlogit| {max(d for d, _ in lech):.4f} · greedy trùng {sum(s for _, s in lech)}/8", flush=True)
        if max(d for d, _ in lech) > .15 or not all(s for _, s in lech):
            raise Stop("INVALID_BASELINE: hoà adapter lệch")
    m.requires_grad_(False)
    R = mk(m)
    # mẫu nặng nhất: số ô ảnh (theo processor) + chiều dài prompt
    from PIL import Image
    from transformers.models.qwen2_vl.image_processing_qwen2_vl import smart_resize

    def nang(r):
        w, h = Image.open(Path(a.data) / r["image"]).size
        rh, rw = smart_resize(h, w, factor=28, min_pixels=200704, max_pixels=1003520)
        return rh * rw // 784 + len(proc.tokenizer(R.chat(view(r)))["input_ids"])
    top = max(rows, key=nang)
    torch.cuda.reset_peak_memory_stats()
    from rw1_data import MAU, merge
    cache = merge(*(read(Path(a.repo) / p, want=HASH[p])[0] for p in MAU))
    for r in dau + [top]:
        x = R.prompt(view(r))
        p0 = R.plain(x)
        t0 = time.time()
        ids, sc, thw = R.greedy(x)
        ok = ids == p0 and [int(s.argmax()) for s in sc] == ids
        print(f"[nền] {key(r)} · lưới {thw} · prompt {x['input_ids'].shape[1]} · {len(ids)} ID · {time.time() - t0:.2f} s · ID trùng {ok} · "
              f"câu trùng cache {R.text(ids) == cache[key(r)]['greedy']}", flush=True)
        if not ok or R.text(ids) != cache[key(r)]["greedy"]:
            raise Stop("INVALID_BASELINE")
    print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
    recs = rows[: a.limit] if a.limit else rows
    if a.small:
        recs = dau + ([top] if top not in dau else [])
    pairs = {}
    if tm is not None and not a.greedy_only:
        from rw1_data import audit, load_all
        d = load_all(a.repo)
        _, early = audit(d, tm, st)
        enc = lambda s: proc.tokenizer(s, add_special_tokens=False)["input_ids"]
        for r in recs:
            if key(r) in early:
                p, _ = pair_text(r, d["E"][key(r)], tm)
                q = pair_token(enc, R.decode, R.chat(view(r)), p, R.special, R.eos)[0] if p else None
                if q:
                    pairs[key(r)] = q
    man = dict(cfg=CFG, gen={k: v for k, v in GEN.items()}, generation_config=m.generation_config.to_dict(), fixture=False, terms=st,
               code=code_sha(), torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0),
               dtype="float16", tokenizer=sha(Path(a.processor) / "tokenizer.json"),
               ghi_hong=a.ghi_hong, model={p.name: sha(p) for p in sorted(Path(a.merged).glob("*.safetensors"))}, adapter=MD5_SFT if a.adapter else None,
               data={TRAIN: HASH[TRAIN], "ocr.jsonl": sha(Path(a.data) / "ocr.jsonl")}, limit=a.limit, small=a.small,
               python=platform.python_version())
    print("[cấu hình] " + json.dumps({k: man[k] for k in ("cfg", "gen", "torch", "transformers", "may", "dtype")}, ensure_ascii=False), flush=True)
    dem = run(R, recs, pairs, out, man, a.resume, a.ghi_hong)
    print(f"[xong] {dem} · trace {sum(p.stat().st_size for p in out.glob('trace_*')) / 2**20:.1f} MiB · đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
```

### rw1_sum.py

SHA-256 `74d81e241ff21f440ecc625c33fda9b63d93bc93a5d0c9e5b1ddaeb90ee78954`

```python
# -*- coding: utf-8 -*-
"""RW1 · B3: bảng cận trên, hao hụt cặp, cảnh báo. Điểm đã lưu chỉ nối SAU khi trace đã đóng."""
import json
from pathlib import Path
from rw1_data import OPEN, SCORE, TOUCH, HASH, Stop, audit, check_sent, exec_of, folds, key, load_all, load_terms, pair_text, words
from rw1_window import LN53
from rw1_probe import load_trace

TOL = 1e-6                                                          # giữ ca đúng ngưỡng
HANG = ["Tất cả khoá có đầu ra hợp lệ", "Có mở đầu đủ điều kiện chữ", "Có ít nhất một vị trí đúng cửa sổ",
        "Có argmax nền và ≥2 ứng viên trong C", "Đạt biên theo hạng 1/2 toàn từ vựng và điều kiện trên",
        "Đạt biên với đối thủ trong C và điều kiện trên"]


def in_margin(gap, bound=LN53):
    return gap <= bound + TOL


def levels(r):
    """Sáu điều kiện của một bước, theo bước riêng biệt (chỉ cần một vị trí)."""
    w = words(r["text"])
    f = [bool(r["ids"]) and len(r["pos"]) == len(r["ids"]), len(w) >= 2 and w[0] in OPEN, False, False, False, False]
    for p in r["pos"]:
        if not p["C"]:
            continue
        f[2] = True
        if p["argmax"] in p["C"] and len(p["C"]) >= 2:
            f[3] = True
            s = dict(map(tuple, p["top"]))
            f[4] |= in_margin(p["s1"] - p["s2"])
            f[5] |= in_margin(p["s1"] - max(s[v] for v in p["C"] if v != p["argmax"]))
    return f


def summarize(trace, truth, stage_text=None):
    """truth: {khoá: dict(loai, exec (None nếu không chạm), cache, package, w, h, box, box_neg)}."""
    trace = Path(trace)
    man = json.loads((trace / "manifest.json").read_text(encoding="utf-8"))
    G, TE = load_trace(trace / "trace_greedy.jsonl", "greedy"), load_trace(trace / "trace_teacher.jsonl", "teacher")
    for n, t, ks in (("greedy", G, man["khoa"]), ("teacher", TE, man["khoa_teacher"])):
        ks = {tuple(k) for k in ks}
        if set(t) != ks:
            raise Stop(f"TRACE THIẾU/THỪA ({n}): có {len(t)}, cần {len(ks)}")
    canh, dung = [], []
    lech = [k for k, r in G.items() if r["text"] != truth[k]["cache"]]
    if lech:
        canh.append("INVALID_BASELINE")
    du = set(G) == set(truth)
    if not du:
        canh.append("PARTIAL: không đủ mọi khoá, không kết luận về U")
    nhom = {"Tổng": lambda t: True, "Chạm đạt": lambda t: t["exec"] == 1, "Chạm sai": lambda t: t["exec"] == 0,
            "Không chạm": lambda t: t["loai"] not in TOUCH, "Back": lambda t: t["loai"] == "navigate_back"}
    L = {k: levels(r) for k, r in G.items()}
    bang = []
    for i, ten in enumerate(HANG):
        ks = [k for k in G if L[k][i]]
        bang.append([ten] + [sum(f(truth[k]) for k in ks) for f in nhom.values()] + [len({truth[k]["package"] for k in ks})])
    hong = sorted(k for k, r in G.items() if r.get("hong") is not None)
    if hong:
        canh.append(f"BASE_NUMERIC_ERROR: {len(hong)} bước logit nền hỏng, RW1 trả nền nên không tính vào U")
    n_cham = sum(t["loai"] in TOUCH for t in truth.values())
    U = bang[-1][3]
    # cặp G/D
    from rw1_core import region
    grid, tch, grd, bien = set(), set(), set(), set()
    for k, r in TE.items():
        t, g = truth[k], G[k]
        a, b = (region(t[x], t["w"], t["h"], g["grid"]) > 0 for x in ("box", "box_neg"))
        if (a & b).any():
            continue
        grid.add(k)
        C = r["pos"]["C"]
        if r["id_g"] in C and r["id_d"] in C:
            tch.add(k)
        n = len(r["prefix"])
        if g["ids"][:n] == r["prefix"] and n < len(g["pos"]) and {r["id_g"], r["id_d"]} <= set(g["pos"][n]["C"]):
            grd.add(k)
            p = g["pos"][n]
            s = dict(map(tuple, p["top"]))
            if p["argmax"] in p["C"] and in_margin(p["s1"] - max(s[v] for v in p["C"] if v != p["argmax"])):
                bien.add(k)
    fo = folds(truth)
    f5 = lambda ks: [sum(fo[truth[k]["package"]] == i for k in ks) for i in range(5)]
    cap = [(n, len(ks), len({truth[k]["package"] for k in ks}), f5(ks)) for n, ks in
           (stage_text or []) + [("pair_token", set(TE)), ("pair_grid", grid), ("pair_teacher_top16", tch), ("pair_greedy_top16", grd),
                                 ("pair_greedy_top16 và đạt biên", bien)]]
    if du and not lech:
        if U == 0:
            canh.append("NO_REACHABLE_ERROR")
        if U < 7:
            canh.append("BELOW_1PP_CEILING")
    if man.get("terms") in (None, "BLOCKED_TERMS"):
        canh.append("BLOCKED_TERMS: số cặp là CHƯA ĐO")
        cap = [(n, "CHƯA ĐO", "CHƯA ĐO", None) for n, *_x in cap]
    else:
        if not tch:
            canh.append("NO_SWAP_SUPPORT")
        if not grd:
            canh.append("NO_MATCHED_GREEDY_PAIR")
    if not [c for c in canh if not c.startswith('BASE_NUMERIC_ERROR')]:
        canh.append("FEASIBLE_TO_REVIEW")
    return dict(bang=bang, cot=["Hàng"] + list(nhom) + ["Số package"], U=U, n_cham=n_cham, can_tren=100 * U / n_cham, canh_bao=canh,
                lech_cache=[list(k) for k in lech], hong=[list(k) for k in hong], cap=cap, dung_co_the_doi=bang[-1][2])


def real_truth(repo, terms_path=None):
    d = load_all(repo)
    tm, st = load_terms(terms_path)
    _, early = audit(d, tm, st)
    q0, tr = d["Q"][0], {}
    for k, r in d["T"].items():
        e = d["E"].get(k, {})
        if k in d["K"]:
            check_sent(q0[k], d["M"][k]["greedy"])
        tr[k] = dict(loai=r["action"]["action_type"], exec=exec_of(q0[k]) if k in d["K"] else None, cache=d["M"][k]["greedy"],
                     package=r["package"], w=r["w"], h=r["h"], box=e.get("box"), box_neg=e.get("box_neg"))
    st_t = None
    if early is not None:
        st_t = [("nhãn sớm (A2)", early), ("pair_text", {k for k in early if pair_text(d["T"][k], d["E"][k], tm)[0]})]
    return tr, st_t


def show(s):
    print(" | ".join(s["cot"]))
    for b in s["bang"]:
        print(" | ".join(map(str, b)))
    print(f"U = {s['U']} · cận trên {s['can_tren']:.2f} điểm trên {s['n_cham']} bước chạm · bước đúng có thể bị đổi {s['dung_co_the_doi']}")
    for c in s["cap"]:
        print("  cặp", *c)
    print("CẢNH BÁO:", "; ".join(s["canh_bao"]), "· lệch cache", len(s["lech_cache"]))
```

### rw1_test.py

SHA-256 `b0f69412b59c1c8e6e57f90817e9b4d28ebfbb88a85c3c5824c7b28e7658f386`

```python
# -*- coding: utf-8 -*-
"""RW1 · tự kiểm A8. Mỗi ca trả chuỗi số thực đã đo; ca hỏng ném AssertionError."""
import hashlib, inspect, json, math, random, shutil, sys, tempfile, time
from pathlib import Path
import torch
import rw1_core as C
import rw1_data as D
import rw1_fake as F
import rw1_probe as P
import rw1_sum as S
import rw1_window as W

T = []


def ca(nhom, ten):
    def f(g):
        T.append((nhom, ten, g))
        return g
    return f


def stops(f, chu):
    try:
        f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return str(e)[:90]
    raise AssertionError(f"KHÔNG dừng ở ca {chu}")


t64 = lambda x: torch.tensor(x, dtype=torch.float64)


# ── toán ────────────────────────────────────────────────────────────────────────────
def oracle(b, A, pi, g, rho, eps):
    """Đáp án độc lập: số thực Python, dạng Jeffrey p1 = (1−η)·b + η·Σ_z π(z)·P(v|z)."""
    n, Z = len(b), len(pi)
    A = [[(1 - eps) * x + eps / Z for x in r] for r in A]
    q = [math.fsum(b[v] * A[v][z] for v in range(n)) for z in range(Z)]
    J = [math.fsum(pi[z] * b[v] * A[v][z] / q[z] for z in range(Z)) for v in range(n)]
    m = max(abs(J[v] / b[v] - 1) for v in range(n))
    eta = 0.0 if m <= 1e-7 else g * min(1.0, rho / m)
    return [(1 - eta) * b[v] + eta * J[v] for v in range(n)]


@ca("toán", "ví dụ số của A8")
def _():
    b, A = t64([.55, .45]), t64([[.1, .9], [.9, .1]])
    out = []
    for pi, want in (([.8, .2], [.4375, .5625]), ([.46, .54], [.55, .45]), ([.2, .8], [.6625, .3375])):
        f = C.fuse(b, A, t64(pi), 1.0, eps_mix=0.0)
        p = b * f["mult"]
        assert (p - t64(want)).abs().max() < 1e-12, (pi, p)
        v, _i = C.decide(torch.log(t64([1e-30, .55, .45])), [1, 2], torch.log(A), torch.log(t64(pi)), 1.0)
        assert v == (2 if pi[0] == .8 else 1)
        out.append([round(x, 6) for x in p.tolist()] + [f"ID {v}"])
    for pi in ([.8, .2], [.01, .99], [1., 0.]):
        assert torch.equal(C.fuse(b, t64([[.5, .5]] * 2), t64(pi), 1.0, eps_mix=0.0)["mult"], torch.ones(2).double())
    s = torch.log(t64([.8 * .55, .8 * .45, .2]))
    bb, M, _lc, _r = C.split_logits(s, [0, 1])
    p = torch.cat([M * bb * C.fuse(bb, A, t64([.8, .2]), 1.0, eps_mix=0.0)["mult"], t64([.2])])
    assert (p - t64([.35, .45, .2])).abs().max() < 1e-12
    return f"{out} · M={float(M):.3f} → {[round(x, 6) for x in p.tolist()]}"


@ca("toán", "1.200 ca ngẫu nhiên so đáp án FP64 độc lập, seed 101")
def _():
    rng = random.Random(101)
    sai = tong = tile = hv = 0.0
    n_g0 = n_r0 = n_lech = n_vh = n_giong = n_cap = 0
    for i in range(1200):
        n, Z = rng.randint(2, 16), rng.randint(2, 60)

        def dist(k, a):
            x = [rng.gammavariate(a, 1) + 1e-12 for _ in range(k)]
            s = math.fsum(x)
            return [v / s for v in x]
        a = rng.choice([.05, .3, 1, 5])
        n_lech += a == .05
        b, A, pi = dist(n, rng.choice([.3, 1, 5])), [dist(Z, a) for _ in range(n)], dist(Z, a)
        if i % 10 == 3:
            A = [A[0]] * n
            n_giong += 1
        if i % 10 == 4:
            pi = [1.0 if z == Z // 2 else 0.0 for z in range(Z)]
        g, rho = (0.0 if i % 10 == 1 else rng.random()), (0.0 if i % 10 == 2 else .25)
        n_g0 += g == 0
        n_r0 += rho == 0
        want = oracle(b, A, pi, g, rho, 1e-6)
        kw = {}
        tA, tp = torch.tensor(A), torch.tensor(pi)
        if i % 5 == 0:                                               # chèn ô vô hiệu với giá trị rác
            tA, tp = torch.cat([tA, torch.full((n, 3), .7)], 1), torch.cat([tp, torch.full((3,), .9)])
            kw["valid"] = torch.tensor([True] * Z + [False] * 3)
            n_vh += 1
        tb = torch.tensor(b)
        f = C.fuse(tb, tA, tp, torch.tensor(g), rho, **kw)
        assert f["mult"].dtype == torch.float32
        p = (tb * f["mult"]).tolist()
        sai = max(sai, max(abs(x - y) for x, y in zip(p, want)))
        tong = max(tong, abs(math.fsum(p) - 1))
        tile = max(tile, float((f["mult"] - 1).abs().max()))
        n_cap += f["cap"]
        if g == 0 or rho == 0:
            assert torch.equal(f["mult"], torch.ones(n))
        if i % 10 == 3:
            assert (f["mult"] - 1).abs().max() < 1e-6
        if not kw:
            o = torch.randperm(Z, generator=torch.Generator().manual_seed(i))
            hv = max(hv, float((tb * C.fuse(tb, tA[:, o], tp[o], torch.tensor(g), rho)["mult"] - tb * f["mult"]).abs().max()))
    assert sai <= 1e-5 and tong <= 1e-5 and tile <= .25 + 1e-6 and hv <= 1e-5
    return (f"sai số max {sai:.2e} · |tổng−1| {tong:.2e} · |tỉ số−1| max {tile:.6f} · hoán vị ô {hv:.2e} · g=0 {n_g0} · rho=0 {n_r0} · "
            f"lệch {n_lech} · ô vô hiệu {n_vh} · hàng A giống nhau {n_giong} · chạm giới hạn {n_cap}")


@ca("toán", "logit ngoài C không đổi, C rỗng/một ID, hoà điểm, lỗi số, mặt nạ")
def _():
    A, pi = torch.log(t64([[.1, .9], [.9, .1]])), torch.log(t64([.8, .2]))
    s = torch.log(torch.tensor([.55, .45, 1e-9]))
    assert C.decide(s, [], A[:0], pi, 1.)[0] == 0 and C.decide(s, [0], A[:1], pi, 1.)[0] == 0
    assert C.decide(s, [0, 1], A, pi, 1.)[0] == 1
    assert C.decide(s, [1, 2], A, pi, 1.)[0] == 0                    # argmax nền ngoài C
    # ngoài C vượt lên hoặc hoà sau hiệu chỉnh → giữ nền
    x = torch.log(t64([.40, .30, .39]))
    assert C.decide(x, [0, 1], A, pi, 1.)[0] == 0
    assert W.choose(0, [0, 1], {0: 1.0, 1: 2.0}, 2.0) == 0 and W.choose(0, [0, 1], {0: 2.0, 1: 2.0}, 0.) == 0
    assert W.choose(0, [0, 1], {0: 1.0, 1: 2.0}, 1.9) == 1
    # nền vốn hoà: theo đúng argmax của nền
    h = torch.tensor([1., 1., 0.])
    assert C.decide(h, [0, 1], torch.log(t64([[.5, .5]] * 2)), pi, 1.)[0] == int(h.argmax())
    # mặt nạ -inf ngoài C hợp lệ
    assert C.decide(torch.tensor([.5, .4, -math.inf]), [0, 1], A, pi, 1.)[0] == 1
    loi = []
    for lA, lp, g in ((A * float("nan"), pi, 1.), (A, pi * float("nan"), 1.), (A, pi, float("nan"))):
        v, i = C.decide(s, [0, 1], lA, lp, g)
        assert v == 0 and "loi" in i
        loi.append(i["loi"])
    v, i = C.decide(torch.tensor([.5, -math.inf, .1]), [0, 1], A, pi, 1.)
    assert v == 0 and "loi" in i
    loi.append(i["loi"])
    for bad in ([math.nan, 1.], [math.inf, 1.], [-math.inf, -math.inf]):
        try:
            C.decide(torch.tensor(bad), [0, 1], A, pi, 1.)
            raise AssertionError("logit nền hỏng không bị chặn")
        except C.BaseLogitErr:
            pass
    try:
        C.fuse(torch.tensor([.5, .5]).half(), A.exp().half(), pi.exp().half(), 1.)
        raise AssertionError("nhận FP16")
    except C.NumErr:
        pass
    return f"lỗi được ghi và trả nền: {loi} · 3 dạng logit nền hỏng bị dừng · FP16 bị từ chối"


@ca("toán", "biên đổi ID ln(5/3): giữ ca đúng ngưỡng, không ca nào vượt biên đổi được")
def _():
    rng = torch.Generator().manual_seed(101)
    doi = vuot = 0
    for i in range(4000):
        gap = float(torch.rand(1, generator=rng)) * 1.0
        n, Z = 2 + i % 5, 6
        s = torch.full((n + 2,), -30.0).double()
        s[0], s[1] = 0., -gap
        s[2:n] = -3.0
        A = torch.randn(n, Z, generator=rng).double() * 8
        v, _i = C.decide(s, list(range(n)), A, torch.randn(Z, generator=rng).double() * 8, 1.)
        doi += v != 0
        vuot += v != 0 and gap > W.LN53
    assert vuot == 0 and doi > 0
    assert S.in_margin(W.LN53) and S.in_margin(10. - (10. - W.LN53)) and not S.in_margin(W.LN53 + 1e-4)
    return f"{doi}/4000 ca đổi ID, 0 ca có khoảng cách > {W.LN53:.9f}"


@ca("toán", "vùng ô theo hộp, tâm ô")
def _():
    g = [1, 8, 6]
    a = C.region([0, 0, 90, 90], 300, 400, g)
    assert a.nonzero().flatten().tolist() == [0] and len(a) == 12
    b = C.region([90, 90, 110, 110], 300, 400, g)
    assert b.nonzero().flatten().tolist() == [0, 1, 3, 4] and abs(float(b.sum()) - 1) < 1e-6
    c = C.region([100, 100, 200, 200], 300, 400, g)                  # chạm cạnh, diện tích giao 0 thì không tính
    assert c.nonzero().flatten().tolist() == [4]
    d = C.region([5, 5, 20, 20], 300, 400, g)
    assert torch.equal(a, d)                                         # hai hộp không giao vẫn trùng ô
    for h in ([10, 10, 10, 20], [0, 0, 301, 5], [5, 5, 1, 9], None):
        try:
            C.region(h, 300, 400, g)
            raise AssertionError(h)
        except ValueError:
            pass
    xy = C.centers(g)
    assert torch.allclose(xy[0], torch.tensor([1 / 6, 1 / 8])) and torch.allclose(xy[4], torch.tensor([.5, 3 / 8]))
    return "4 hộp hợp lệ, 4 hộp hỏng bị loại, raster theo hàng"


# ── tách thông tin, đường sinh giả ───────────────────────────────────────────────────
def heads(seed=101):
    torch.manual_seed(seed)
    return C.PHead(F.H), C.AHead(F.H)


def hook_heads(R, ctx, PH, AH):
    xy = C.centers(R.grid)

    def f(prefix, cand):
        with torch.no_grad():
            lt, lpi = PH(ctx["h"], ctx["V"])
            return AH(AH.prefix(R.table[prefix]), R.table[cand], ctx["V"], xy), lpi, float(torch.sigmoid(lt))
    return f


@ca("tách thông tin", "đổi goal: A không đổi, P đổi; A không có tham số h/goal/π")
def _():
    R, recs, *_r = F.fixture()
    PH, AH = heads()
    v = P.view(recs[0])
    c1, c2 = R.prompt(v), R.prompt(dict(v, goal="mục tiêu khác"))
    pre, cand = [2, 6, 7], [8, 10, 11]
    a1, p1, g1 = hook_heads(R, c1, PH, AH)(pre, cand)
    a2, p2, g2 = hook_heads(R, c2, PH, AH)(pre, cand)
    assert torch.equal(a1, a2) and not torch.allclose(p1, p2) and g1 != g2
    ts = list(inspect.signature(AH.forward).parameters)
    assert ts == ["state", "E_cand", "V", "xy"]
    st = AH.prefix(R.table[pre])
    s0 = st.clone()
    AH(st, R.table[cand], c1["V"], C.centers(R.grid))
    assert torch.equal(st, s0)
    one = torch.cat([AH(st, R.table[[c]], c1["V"], C.centers(R.grid)) for c in cand])
    assert torch.allclose(one, a1, atol=1e-6)
    return f"|ΔA| 0 · max|Δlog π| {float((p1 - p2).abs().max()):.3f} · g {g1:.3f} → {g2:.3f} · tham số A {ts} · trạng thái không bị ứng viên cập nhật"


@ca("tách thông tin", "nhãn bẫy trong bản ghi không đổi đường sinh; không chèn <TARGET>")
def _():
    R, recs, *_r = F.fixture()
    for r in recs:
        a = P.greedy_row(R, r)
        x = dict(r, action=dict(action_type="BẪY", x=1), box=[9, 9, 9, 9], target_instruction="Click on BẪY", desc="BẪY", exec=1)
        b = P.greedy_row(R, x)
        assert a == b
    assert set(P.view(recs[0])) == {"image", "goal", "history"}
    assert "<TARGET>" not in "".join(inspect.getsource(m) for m in (P, C, W))
    return f"{len(recs)}/{len(recs)} trace trùng tuyệt đối"


@ca("đường sinh giả", "tắt mô-đun khớp ID nền; g=0 khớp nền")
def _():
    R, recs, *_r = F.fixture()
    n = 0
    for r in recs:
        c = R.prompt(P.view(r))
        base = R.greedy(c)[0]
        off = R.greedy(c, lambda p, s: int(s.argmax()))[0]
        z = R.greedy(c, P.Rewriter(R, lambda p, cc: (torch.randn(len(cc), 12), torch.randn(12), 0.0)))[0]
        assert base == off == z
        n += len(base)
    return f"{len(recs)} câu, {n} ID trùng"


@ca("đường sinh giả", "ép đổi đúng một lần, token sau theo tiền tố mới, reset giữa hai câu")
def _():
    R, recs, *_r = F.fixture()
    goi = []

    def ep(prefix, cand):                                            # dồn vùng về phía ứng viên Notifications
        goi.append(len(prefix))
        A = torch.full((len(cand), 12), -9.)
        for i, v in enumerate(cand):
            A[i, 1 if v == F.ID[" Notifications"] else 0] = 9.
        pi = torch.full((12,), -9.)
        pi[1] = 9.
        return A, pi, 1.0
    out = []
    for i in (0, 0, 2, 1, 3):                                        # khoảng cách .3 .3 .2 đổi được; 2.0 và (1.0, ngoài C) thì không
        c = R.prompt(P.view(recs[i]))
        base = R.greedy(c)[0]
        rw = P.Rewriter(R, ep)
        new = R.greedy(c, rw)[0]
        k = sum(x["doi"] for x in rw.log)
        if i in (0, 2):
            assert k == 1 and new[:3] == base[:3] and new[3] == F.ID[" Notifications"]
            t = 4
            while t < len(new):
                assert new[t] == int(R.logits(c, new[:t]).argmax())
                t += 1
            assert new[4] != base[4] and rw.log[-1]["doi"]
        else:
            assert k == 0 and new == base
        out.append(R.text(new))
    assert out[0] == out[1]
    return f"{out}"


# ── tokenizer giả ───────────────────────────────────────────────────────────────────
@ca("tokenizer giả", "các ca biên của cửa sổ và ứng viên")
def _():
    R = F.fixture()[0]
    I = F.ID
    r = lambda pre, v: W.reject(R.decode(pre), R.decode(pre + [v]), v, R.special, R.eos)
    on = [I["Click"], I[" on"]]
    the = on + [I[" the"]]
    kq = {
        "' the' mở từ 3": (r(on, I[" the"]), None), "nối từ 2": (r(on, I["ification"]), "đổi hai từ đầu"),
        "subword từ 4": (r(the + [I[" Sec"]], I["urity"]), None), "từ 5": (r(the + [I[" Sec"], I["urity"]], I[" tab"]), "chạm từ 5"),
        "token ba từ vượt 5": (r(the, I[" the Menu tab"]), "chạm từ 5"), "dấu câu": (r(the, I["."]), "không chữ/số"),
        "dấu cách": (r(the, I[" "]), "không chữ/số"), "EOS": (r(the, 0), "eos"), "đặc biệt": (r(the, 1), "đặc biệt"),
        "byte dở": (r(the, I[b"\xe2\x9a"]), "byte"), "hồi tố": (W.reject("Click on the", "Clock on the x", 9, set(), set()), "hồi tố"),
        "unicode đổi độ dài": (W.reject("Click on the", "Click on the İx", 9, set(), set()), "unicode")}
    for k, (a, b) in kq.items():
        assert a == b, (k, a, b)
    mo = {"": "<2 từ", "Click": "<2 từ", "Swipe up": "không mở như chạm", "Click on the Sec tab x": "quá từ 4", "Click on\ufffd": "tiền tố có byte dở"}
    for k, v in mo.items():
        assert W.is_open(k) == (False, v), (k, W.is_open(k))
    assert W.is_open("TAP on")[0] and W.is_open("select the")[0]
    top = [(I[" the"], 3.), (I["."], 2.), (I[" Settings"], -math.inf)]
    C_, bad, _w = W.candidates(R.decode, on, top, R.special, R.eos)
    assert C_ == [I[" the"]] and bad[I[" Settings"]] == "mặt nạ"
    return f"{len(kq)} ca loại/nhận, {len(mo) + 2} ca cửa sổ, không bù hạng 17"


@ca("tokenizer giả", "cặp G/D mức chữ và token, nhãn L_read")
def _():
    R = F.fixture()[0]
    tm = D.make_terms(3, ["the", "tab"], "")
    rec = dict(target_instruction="Click on the Security tab", w=300, h=400)
    e = dict(role="x", role_neg="x", name="Security", name_neg="Notifications", box=[0, 0, 90, 90], box_neg=[200, 200, 290, 290])
    p, why = D.pair_text(rec, e, tm)
    assert why is None and p["swap"] == "Click on the Notifications tab"
    q, why = P.pair_token(R.encode, R.decode, "", p, R.special, R.eos)
    assert why is None and [F.PIECES[i] for i in q["prefix"]] == ["Click", " on", " the"] and (q["id_g"], q["id_d"]) == (F.ID[" Sec"], F.ID[" Notifications"])
    ly = [D.pair_text(rec, dict(e, **x), tm)[1] for x in (dict(box_neg=[5, 5, 5, 9]), dict(role_neg="y"), dict(name_neg="Security"), dict(name="Menu"))]
    assert ly == ["hộp", "từ riêng", "từ riêng", "vị trí 3–4"], ly
    ids = R.encode(rec["target_instruction"])
    rd = P.pair_token(R.encode, R.decode, "Tap", p, R.special, R.eos)
    assert rd[0] is not None                                          # tiền tố prompt không tính vào từ của câu trả lời
    nh = C.build_read(R.decode, ids, tm, "vG", q, "vD")
    ten = [(F.PIECES[k[1]], k[2]) for k, _, _ in nh]
    assert ten == [(" Sec", "G"), ("urity", "G"), (" Notifications", "D")], ten
    return f"swap {p['swap']!r} · loại {ly} · nhãn đọc {ten}"


# ── gradient ─────────────────────────────────────────────────────────────────────────
def one(z, Z=2):
    x = torch.zeros(Z)
    x[z] = 1.
    return x


@ca("gradient", "L_swap chưa chạm giới hạn: giảm khi Δ tăng, A có gradient, π nhãn không có")
def _():
    la = torch.log(torch.tensor([[.46, .54], [.54, .46]])).requires_grad_()
    b = torch.tensor([.6, .4], requires_grad=True)
    G, X = one(1), one(0)                                            # từ G gợi vùng 1, từ D gợi vùng 0
    l, d, cap = C.swap_loss(b, la, G, X, 0, 1)
    l.backward()
    g = float(la.grad.abs().max())
    assert not cap and float(d.detach()) > 0 and 0 < g < 1e3 and b.grad is None
    l2, d2, _c = C.swap_loss(b, la.detach(), X, G, 0, 1)
    assert float(d2) < 0 and float(l2) > float(l)                   # đảo vùng thì Δ đổi dấu, loss tăng
    ls = []
    for e in (.01, .03, .05):
        l_, d_, _c = C.swap_loss(b.detach(), torch.log(torch.tensor([[.5 - e, .5 + e], [.5 + e, .5 - e]])), G, X, 0, 1)
        ls.append((float(d_), float(l_)))
    assert ls[0][0] < ls[1][0] < ls[2][0] and ls[0][1] > ls[1][1] > ls[2][1]
    # đối chiếu sai phân trung tâm FP64
    f = lambda x: C.swap_loss(t64([.6, .4]), x, G.double(), X.double(), 0, 1)[0]
    x = torch.log(t64([[.46, .54], [.54, .46]])).requires_grad_()
    f(x).backward()
    e = torch.zeros(2, 2).double()
    e[0, 1] = 1e-6
    # hàng A phải chuẩn hoá: thử theo hướng giữ tổng hàng
    dirn = t64([[-.54 / .46, 1.], [0, 0]]) * 1e-6
    sp = float((f(x.detach() + dirn) - f(x.detach() - dirn)) / 2e-6)
    gt = float((x.grad * dirn / 1e-6).sum())
    assert abs(sp - gt) < 1e-5, (sp, gt)
    return f"Δ {float(d):.4f}, loss {float(l):.4f}, |grad A| max {g:.4f}; đảo vùng Δ {float(d2):.4f}; (Δ, loss) {[(round(a, 3), round(c, 3)) for a, c in ls]}; sai phân {sp:.6f} ≈ {gt:.6f}"


@ca("gradient", "bão hoà: hai ứng viên, cả G và D chạm rho thì gradient bằng 0 dù Δ khác 0")
def _():
    out = []
    for n in (2, 3):
        A = [[.1, .9], [.9, .1], [.5, .5]][:n]
        b = [.6, .4] if n == 2 else [.5, .3, .2]
        x = torch.log(t64(A)).requires_grad_()
        l, d, cap = C.swap_loss(t64(b), x, one(1).double(), one(0).double(), 0, 1)
        l.backward()
        # chiếu lên hướng giữ chuẩn hoá hàng
        gr = x.grad - x.grad.sum(1, keepdim=True) * x.detach().exp()
        out.append((n, cap, round(float(d), 4), float(gr.abs().max())))
    assert out[0][1] and out[0][2] != 0 and out[0][3] < 1e-9
    return f"(số ứng viên, chạm giới hạn, Δ, |grad| max) {out}"


def step(R, recs, i, touch, reg, read, swap):
    c = R.prompt(P.view(recs[i]))
    xy = C.centers(R.grid)
    pre = R.table[[2, 6, 7]]
    rG, rD = C.region([0, 0, 90, 90], 300, 400, R.grid), C.region([200, 200, 290, 290], 300, 400, R.grid)
    x = dict(h=c["h"].clone().requires_grad_(), V=c["V"].clone().requires_grad_(), xy=xy, touch=touch, region=rG if reg else None)
    if read:
        x["read"] = [(((2, 6, 7), 8, "G"), pre, R.table[8], rG), (((2, 6, 7), 8, "G"), pre, R.table[8], rG), (((2, 6, 7), 10, "D"), pre, R.table[10], rD)]
    if swap:
        x["swap"] = dict(E_prefix=pre, E_cand=R.table[[8, 10, 11]], b=torch.tensor([.5, .3, .2]), piG=rG, piD=rD, iG=0, iD=1)
    return x


@ca("gradient", "loss tổng tới P và A; L_swap không tới P; nền không nhận; batch thiếu nhãn ra N/A")
def _():
    R, recs, *_r = F.fixture()
    PH, AH = heads()
    gn = lambda m: sum(float(p.grad.abs().sum()) for p in m.parameters() if p.grad is not None)
    truoc = [p.clone() for m in (PH, AH) for p in m.parameters()]
    xs = [step(R, recs, 0, 1, True, True, True), step(R, recs, 6, 0, False, False, False)]
    L, part = C.total_loss(xs, PH, AH)
    L.backward()
    a = (gn(PH), gn(AH))
    assert all(math.isfinite(v) and v > 0 for v in a) and all(x["h"].grad is None and x["V"].grad is None for x in xs)
    assert {k: n for k, (_, n) in part.items()} == dict(L_touch=2, L_plan=1, L_read=1, L_swap=1)
    assert abs(float(L) - sum(float(v) for v, _ in part.values())) < 1e-5
    PH.zero_grad(set_to_none=True)
    AH.zero_grad(set_to_none=True)
    C.total_loss(xs[:1], PH, AH)[1]["L_swap"][0].backward()
    b = (gn(PH), gn(AH))
    assert b[0] == 0 and b[1] > 0
    assert all(torch.equal(p, q) for p, q in zip(truoc, [p for m in (PH, AH) for p in m.parameters()]))
    # trùng khoá chỉ tính một lần
    x1 = dict(xs[0], read=xs[0]["read"][1:])
    assert torch.equal(C.total_loss([xs[0]], PH, AH)[1]["L_read"][0], C.total_loss([x1], PH, AH)[1]["L_read"][0])
    kq = {}
    for n, x in (("không hộp", step(R, recs, 0, 1, False, True, True)), ("không cặp", step(R, recs, 0, 1, True, True, False)), ("không chạm", xs[1])):
        l, p = C.total_loss([x], PH, AH)
        assert math.isfinite(float(l))
        kq[n] = [k for k, (v, m) in p.items() if v is None and m == 0]
    assert kq == {"không hộp": ["L_plan"], "không cặp": ["L_swap"], "không chạm": ["L_plan", "L_read", "L_swap"]}
    l0, p0 = C.total_loss([], PH, AH)
    assert l0 is None
    # thiếu hộp vẫn là mẫu dương của L_touch
    y = step(R, recs, 0, 1, False, False, False)
    want = -math.log(torch.sigmoid(PH(y["h"], y["V"])[0]).item())
    assert abs(float(C.total_loss([y], PH, AH)[1]["L_touch"][0]) - want) < 1e-5
    return f"grad tổng (P, A) = ({a[0]:.3f}, {a[1]:.3f}) · chỉ L_swap = ({b[0]:.0f}, {b[1]:.4f}) · N/A {kq} · trọng số không đổi"


@ca("gradient", "nhánh so sánh d_simple: Σ b·d = 0")
def _():
    b, A, pi = t64([.5, .3, .2]), torch.softmax(torch.randn(3, 5, generator=torch.Generator().manual_seed(1)).double(), 1), t64([.1, .2, .3, .2, .2])
    d = C.simple_d(b, A, pi)
    assert abs(float(b @ d)) < 1e-12
    return f"d = {[round(x, 4) for x in d.tolist()]}"


# ── lỗi giả lập ──────────────────────────────────────────────────────────────────────
def tmp():
    return Path(tempfile.mkdtemp(prefix="rw1_"))


@ca("lỗi giả lập", "dữ liệu: khoá trùng, shard giao, hash lệch, sent lệch, thiếu executable, ghi vào repo")
def _():
    d = tmp()
    try:
        f = d / "x.jsonl"
        f.write_text('{"episode_id":1,"step_id":0}\n{"episode_id":1,"step_id":0}\n')
        kq = [stops(lambda: D.read(f), "KHOÁ TRÙNG")]
        f.write_text('{"episode_id":1,"step_id":0}\n')
        kq.append(stops(lambda: D.read(f, want="0" * 64), "HASH LỆCH"))
        kq.append(stops(lambda: D.merge({(1, 0): 1}, {(1, 0): 2}), "KHOÁ GIAO"))
        r = dict(episode_id=1, step_id=0)
        kq.append(stops(lambda: D.check_sent(dict(r, sent="Click a "), "Click a"), "SENT LỆCH"))
        kq.append(stops(lambda: D.exec_of(r), "THIẾU executable"))
        assert D.exec_of(dict(r, bo_qua="câu rỗng")) == 0
        (d / "repo" / "a").mkdir(parents=True)
        (d / "lk").symlink_to(d / "repo" / "a")
        kq.append(stops(lambda: D.outside(d / "lk" / "out", d / "repo"), "KHÔNG ghi vào REPO"))
        D.outside(d / "work", d / "repo")
        return f"{len(kq)} lỗi bị chặn (symlink trỏ vào repo cũng bị chặn)"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "trace: nối tiếp đúng, manifest lệch, dòng dở, thiếu khoá, lẫn teacher/greedy, lệch cache")
def _():
    d = tmp()
    try:
        import contextlib, io
        R, recs, truth, pairs = F.fixture()
        with contextlib.redirect_stdout(io.StringIO()):
            F.probe_fixture(d / "a")
            n1 = F.probe_fixture(d / "a", resume=True)
        assert n1 == {"greedy": (9, 0), "teacher": (2, 0)}
        kq = [stops(lambda: F.probe_fixture(d / "a"), "không ghi đè")]
        g, te = d / "a/trace_greedy.jsonl", d / "a/trace_teacher.jsonl"
        full = g.read_text(encoding="utf-8")
        ls = full.splitlines(True)
        g.write_text("".join(ls[:5]), encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "TRACE THIẾU"))
        with contextlib.redirect_stdout(io.StringIO()):
            n2 = F.probe_fixture(d / "a", resume=True)
        assert n2["greedy"] == (5, 4) and g.read_text(encoding="utf-8") == full
        g.write_text(full[:-20], encoding="utf-8")
        kq.append(stops(lambda: F.probe_fixture(d / "a", resume=True), "TRACE DỞ DANG"))
        g.write_text(full + ls[0], encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "KHOÁ TRÙNG"))
        g.write_text(te.read_text(encoding="utf-8"), encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "LẪN MODE"))
        g.write_text(full, encoding="utf-8")
        mp = d / "a/manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        mp.write_text(json.dumps(dict(m, torch="khác")), encoding="utf-8")
        kq.append(stops(lambda: F.probe_fixture(d / "a", resume=True), "MANIFEST LỆCH"))
        mp.write_text(json.dumps(m), encoding="utf-8")
        t2 = {k: dict(v) for k, v in truth.items()}
        t2[(1, 0)]["cache"] += " "
        s = S.summarize(d / "a", t2)
        assert s["canh_bao"] == ["INVALID_BASELINE"] and s["lech_cache"] == [[1, 0]]
        s = S.summarize(d / "a", {**truth, (99, 0): dict(truth[(1, 0)])})
        assert any("PARTIAL" in c for c in s["canh_bao"])
        return f"{len(kq)} lỗi bị chặn · nối tiếp 5 cũ + 4 mới ra tệp trùng từng byte · lệch một dấu cách → INVALID_BASELINE"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "bảng B3 trên fixture so đáp án tính tay; logit hỏng; chưa duyệt")
def _():
    d = tmp()
    try:
        import argparse, contextlib, io
        R, recs, truth, pairs = F.fixture()
        with contextlib.redirect_stdout(io.StringIO()):
            F.probe_fixture(d / "a")
        s = S.summarize(d / "a", truth)
        tay = [[9, 2, 4, 3, 1, 4], [6, 1, 3, 2, 1, 4], [6, 1, 3, 2, 1, 4], [5, 1, 3, 1, 0, 4], [4, 1, 2, 1, 0, 3], [3, 1, 1, 1, 0, 2]]
        assert [b[1:] for b in s["bang"]] == tay and s["U"] == 1 and s["canh_bao"] == ["BELOW_1PP_CEILING"]
        assert [c[1] for c in s["cap"]] == [2, 2, 2, 1, 1]
        stops(lambda: P.position(R, [], torch.tensor([math.nan] * 28)), "LOGIT NỀN HỎNG")
        stops(lambda: P.gpu_probe(argparse.Namespace(approved_probe=False)), "CHƯA DUYỆT")
        return f"bảng 6×6 khớp · U={s['U']} · cặp {[c[1] for c in s['cap']]}"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "logit nền NaN giữa câu: mặc định dừng; --ghi-hong thì đánh dấu, giữ ID nền, không vào U; quá 5 bước thì dừng")
def _():
    d = tmp()
    try:
        import contextlib, io
        R, recs, truth, pairs = F.fixture()
        goc = R.logits

        def nan(im):
            def f(ctx, prefix):
                s = goc(ctx, prefix)
                return torch.full_like(s, math.nan) if ctx["img"] in im and len(prefix) >= 3 else s
            return f
        R.logits = nan({"gia_1.png"})                                # bước 1 là bước duy nhất trong U của fixture
        truth[(1, 0)]["cache"] = P.greedy_row(R, recs[0], True)["text"]
        stops(lambda: P.greedy_row(R, recs[0]), "LOGIT NỀN HỎNG")
        with contextlib.redirect_stdout(io.StringIO()):
            P.run(R, recs, {}, d / "a", F.manifest(), ghi_hong=True)
        s = S.summarize(d / "a", truth)
        assert s["hong"] == [[1, 0]] and s["U"] == 0 and any("BASE_NUMERIC_ERROR" in c for c in s["canh_bao"]) and s["bang"][0][1] == 8
        R.logits = lambda c, p: torch.full((len(F.PIECES),), math.nan)
        with contextlib.redirect_stdout(io.StringIO()):
            stops(lambda: P.run(R, recs, {}, d / "b", F.manifest(), ghi_hong=True), "hơn 5 bước")
        return "1 bước hỏng được đánh dấu, U 1 → 0; 6 bước hỏng thì dừng"
    finally:
        shutil.rmtree(d)


# ── Qwen tí hon ngẫu nhiên (đường transformers thật, trọng số ngẫu nhiên) ─────────────
def tiny_tests(path, repo):
    from PIL import Image
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    sys.path.insert(0, str(Path(repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import pata_model as PM
    d = tmp()
    proc = AutoProcessor.from_pretrained(path, min_pixels=200704, max_pixels=1003520, local_files_only=True)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(path, local_files_only=True, dtype=torch.float32).eval()
    m.requires_grad_(False)
    m.generation_config.repetition_penalty = 1.05                    # như generation_config của Qwen2.5-VL-3B
    im = Image.effect_noise((1080, 2400), 60).convert("RGB")
    im.save(d / "a.png")
    R = P.QwenRunner(m, proc, d, prompt_body, SYS, {})
    v = dict(image="a.png", goal="open the settings", history=["Click on x"])
    x = R.prompt(v)

    @ca("Qwen tí hon", "greedy thường = greedy có trace; argmax(scores) = ID; teacher = greedy tại cùng tiền tố")
    def _():
        a = R.plain(x)
        ids, sc, thw = R.greedy(x)
        assert a == ids and [int(s.argmax()) for s in sc] == ids and thw == x["image_grid_thw"][0].tolist()
        lech = max(float((R.teacher(x, ids[:t]) - sc[t]).abs().max()) for t in (0, 1, 3, 6))
        assert lech < 1e-3
        raw = m(**x).logits[0, -1]
        assert float((raw - sc[0]).abs().max()) > 1e-4               # scores đã qua repetition_penalty, khác logit thô
        r = P.greedy_row(R, dict(v, episode_id=1, step_id=0))
        assert r["ids"] == ids and len(r["pos"]) == len(ids) and len(r["pos"][0]["top"]) == 16
        return f"{len(ids)} ID trùng · lưới {thw} · teacher lệch max {lech:.1e} · điểm khác logit thô {float((raw - sc[0]).abs().max()):.3f}"

    @ca("Qwen tí hon", "can thiệp qua LogitsProcessor: tắt thì trùng ID, ép một lần thì token sau theo tiền tố mới")
    def _():
        base = R.greedy(x)[0]
        assert R.greedy(x, lambda p, s: int(s.argmax()))[0] == base
        alt = int(torch.topk(R.teacher(x, base[:2]), 2).indices[1])
        new = R.greedy(x, lambda p, s: alt if len(p) == 2 else int(s.argmax()))[0]
        assert new[:2] == base[:2] and new[2] == alt
        for t in (3, 4, 5):
            assert int(R.teacher(x, new[:t]).argmax()) == new[t]
        return f"đổi ID tại vị trí 2: {base[2]} → {alt}; 3 token sau khớp lượt tính lại từ tiền tố mới"

    @ca("Qwen tí hon", "h, V: số ô, chiều ẩn, thứ tự raster sau merge")
    def _():
        h, V = R.features(x)
        mh, mw = C.grid_hw(x["image_grid_thw"][0].tolist())
        assert V.shape == (mh * mw, m.config.text_config.hidden_size) and h.shape == (V.shape[1],)
        ok = 0
        pos = [(0, 0), (3, 5), (mh // 2, mw - 1), (mh - 1, 0), (17, 9)]
        for r, c in pos:                                             # sửa đúng một ô ảnh, xem ô đặc trưng nào đổi mạnh nhất
            y = {k: q.clone() for k, q in x.items()}
            i = (r * mw + c) * 4
            y["pixel_values"][i:i + 4] = -y["pixel_values"][i:i + 4] + 1
            dv = (R.features(y)[1] - V).norm(dim=1)
            ok += int(dv.argmax()) == r * mw + c
        assert ok == len(pos)
        return f"V {tuple(V.shape)} · lưới ô {mh}×{mw} · {ok}/{len(pos)} ô sửa đúng vị trí raster"

    @ca("Qwen tí hon", "region() trùng patch_target của harness/pata_model.py")
    def _():
        rng = random.Random(101)
        thw = x["image_grid_thw"][0].tolist()
        for _i in range(500):
            x1, y1 = rng.uniform(0, 1000), rng.uniform(0, 2300)
            b = [x1, y1, x1 + rng.uniform(1, 1080 - x1), y1 + rng.uniform(1, 2400 - y1)]
            assert torch.allclose(C.region(b, 1080, 2400, thw), PM.patch_target(b, 1080, 2400, 1080, 2400, thw))
        return "500/500 hộp ngẫu nhiên"
    return d


def main(a):
    d = None
    if a.tiny:
        if not a.repo:
            raise D.Stop("--tiny cần --repo")
        d = tiny_tests(a.tiny, a.repo)
    dat, trot = {}, []
    for nhom, ten, f in T:
        t0 = time.time()
        try:
            r, ok = f(), True
        except Exception as e:
            r, ok = f"{type(e).__name__}: {e}", False
        dat.setdefault(nhom, [0, 0])[0 if ok else 1] += 1
        if not ok:
            trot.append(ten)
        print(f"{'PASS' if ok else 'FAIL'} [{nhom}] {ten} ({time.time() - t0:.1f}s)\n     {r}", flush=True)
    if d:
        shutil.rmtree(d)
    print("\nTỔNG theo nhóm (đạt, trượt):", dat)
    print("CHƯA THỬ: Qwen2.5-VL-3B thật, SFT-cont, GPU, FP16" + ("" if a.tiny else ", Qwen tí hon (thiếu --tiny)") + "; tokenizer thật ở lệnh tokenizer-check")
    return 1 if trot else 0
```

### rw1_window.py

SHA-256 `a5ece62febcba8390136d0f9e448cbefa79265e5ccf78519dad4144396153020`

```python
# -*- coding: utf-8 -*-
"""RW1 · A3: cửa sổ từ 3–4, tập ứng viên C, quyết định đổi ID. Chỉ dùng thư viện chuẩn."""
import math
from rw1_data import OPEN, spans

K, RHO, WIDTH, EPS_MIX, SEED, MAX_NEW = 16, 0.25, 32, 1e-6, 101, 96
LN53 = math.log((1 + RHO) / (1 - RHO))


def is_open(text):
    """Tiền tố đã sinh có ≥2 từ, từ thứ nhất thuộc nhóm mở, chưa vượt từ 4. → (mở?, lý do)."""
    if "\ufffd" in text:
        return False, "tiền tố có byte dở"
    s = spans(text)
    if s is None:
        return False, "unicode"
    if len(s) < 2:
        return False, "<2 từ"
    if s[0][0] not in OPEN:
        return False, "không mở như chạm"
    if len(s) > 4:
        return False, "quá từ 4"
    return True, None


def reject(base, new, vid, special, eos):
    """Lý do loại một token, None nếu nhận. `base`, `new` = giải mã tiền tố ID gốc và tiền tố nối token."""
    if vid in eos:
        return "eos"
    if vid in special:
        return "đặc biệt"
    if "\ufffd" in new:
        return "byte"
    if not new.startswith(base):
        return "hồi tố"
    sb, sn = spans(base), spans(new)
    if sb is None or sn is None:
        return "unicode"
    if not any(e > len(base) for _, _, e in sn):
        return "không chữ/số"
    if [w for w, _, _ in sn[:2]] != [w for w, _, _ in sb[:2]]:
        return "đổi hai từ đầu"
    if len(sn) > 4:
        return "chạm từ 5"
    return None


def candidates(decode, prefix, top, special, eos):
    """`top` = [(id, điểm)] đúng 16 hạng đầu sau xử lý của generation. Không bù hạng 17.
    → (C, {id: lý do}, lý do cửa sổ đóng)."""
    base = decode(prefix)
    ok, why = is_open(base)
    if not ok:
        return [], {}, why
    C, bad = [], {}
    for v, s in top:
        r = "mặt nạ" if s == -math.inf else reject(base, decode(list(prefix) + [v]), v, special, eos)
        if r:
            bad[v] = r
        else:
            C.append(v)
    return C, bad, None


def choose(base_id, C, new_in, out_max, tie=1e-9):
    """new_in: {id: logit sau hiệu chỉnh} trên C (FP64); out_max: logit lớn nhất ngoài C.
    Chỉ đổi khi có đúng một ID trong C đứng đầu, khác nền; hoà hoặc thua ngoài C thì giữ nền."""
    if len(C) < 2 or base_id not in C:
        return base_id
    m = max(new_in.values())
    win = [v for v, s in new_in.items() if s >= m - tie]
    if len(win) != 1 or out_max >= m - tie:
        return base_id
    return win[0]
```
