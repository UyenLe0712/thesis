AH1-2812-v1 | pha B2 (gồm cả A, B1) | XONG B2, DỪNG HẲN: d ngoài fold âm; không chạy B3 | Kaggle T4, khoảng 0,60 h hạn mức cho B1 và B2, 0 đồng | số khoá thật đã qua mô hình: 999 | cập nhật trọng số: không | DEV/test/CONFIRM: không

# Kết quả AH1 pha A, B1 và B2: ghép đầu attention lúc đọc yêu cầu với đầu viết câu

## 1. Tóm tắt

- **W chọn ngoài fold không cho tín hiệu dương.** Trên 999 khoá, d = -3,54e-4, KTC [-6,82e-4; -1,64e-5]. Kết quả này trái với giả thuyết của ACTION.
- **Bản chọn thật chỉ hơn 1 trong 100 hoán vị.** Bỏ lần lượt từng fold thì d vẫn âm cả năm lần.
- **W không ổn định:** không đầu nhận nào trong 16 đầu chọn cùng một nguồn ở cả 5 fold. Trong tập chọn d dương (6,2e-4 đến 7,8e-4), ra ngoài thì mất.
- **Đề nghị không chạy B3.** Ba điều kiện nêu sau B1 đều không đạt. Theo quy tắc §5, d âm thì B3 ra số nào cũng không thể đạt `REVIEW_ONLY`.
- Δghép và Δnền chưa đo, nên nhãn chính thức của §5 chưa có. Các số ở đây là đạo hàm tại λ = 0 trên câu chuẩn, không phải độ chính xác hay định vị.

| phần | trạng thái |
|---|---|
| test giả, đại số, đạo hàm, fold | đã chạy, 21/21 PASS trên Transformers 5.14.1 và 5.20.2 |
| tokenizer/processor thật trên CPU | đã chạy, khớp trace |
| probe Qwen thật (B1) | đã chạy, 9 khoá, `NUMERICALLY_UNRESOLVED` ở λ = 0,05 |
| M và gradient (B2) | đã chạy, 999/999 khoá |
| chọn W ngoài fold, hoán vị (B2) | đã chạy |
| kết quả theo token nội dung (B2 mục 5) | CHƯA ĐO, cần thêm lượt gradient riêng chưa được duyệt |
| replay λ = 0,05 (B3) | CHƯA ĐO |
| sinh câu tự do, định vị | CHƯA ĐO, ngoài phạm vi ACTION |

## 1a. Kết quả B2

Kernel `trangphuongngoc/ah1-b2-28-12` v1, hai T4, mỗi T4 một nửa tập B, cùng mã, dataset và manifest với B1. Mã dùng `--resume` nên chỉ chạy khi mọi trường manifest trùng B1. W được chốt trong kernel và tính lại trên máy nhà ra đúng như vậy.

`python -B doc_b2.py REPO RUN`

```
999 khoá · W tái lập từ M: đúng · J_OFF trung bình -0.5625
cảnh báo: nguồn thay 0, hàng bỏ 0, không nguồn 0 · O lệch lớn nhất 4.26e-04 · tổng cột lớn nhất 1.5e-08 · TV của P trung bình 0.412 · 2.13 s/khoá
cả tập B   n=999  package=368  d -3.536e-04 [-6.822e-04; -1.641e-05] · trung vị -5.321e-05 · dương/âm/0 432/567/0
chạm       n=621  package=262  d -2.482e-04 [-6.817e-04; +1.926e-04] · trung vị -3.341e-04 · dương/âm/0 279/342/0
không chạm n=378  package=216  d -5.267e-04 [-1.039e-03; -5.676e-05] · trung vị -8.387e-06 · dương/âm/0 153/225/0
fold 0     n=174  package=74   d -6.201e-04 [-1.702e-03; +5.606e-04] · trung vị -3.501e-05 · dương/âm/0 78/96/0
fold 1     n=216  package=74   d -1.957e-04 [-7.290e-04; +3.193e-04] · trung vị -1.794e-04 · dương/âm/0 82/134/0
fold 2     n=233  package=74   d -3.308e-04 [-7.969e-04; +2.440e-04] · trung vị -1.777e-05 · dương/âm/0 110/123/0
fold 3     n=202  package=74   d +5.512e-05 [-4.881e-04; +6.392e-04] · trung vị -2.079e-05 · dương/âm/0 92/110/0
fold 4     n=174  package=72   d -7.882e-04 [-1.658e-03; +1.208e-04] · trung vị -5.707e-05 · dương/âm/0 70/104/0
hoán vị 100: min -4.350e-04, trung vị +2.428e-06, p95 +2.238e-04, max +3.379e-04 · bản thật lớn hơn 1/100
d khi bỏ từng fold: -2.974e-04 -3.972e-04 -3.606e-04 -4.572e-04 -2.620e-04
d trong tập chọn (lạc quan, không dùng để kết luận): +7.811e-04 +7.749e-04 +6.246e-04 +6.351e-04 +7.771e-04
d khi mỗi khoá tự chọn W (cận trên, không dùng để kết luận): +1.343e-02 · ngoài fold bằng -2.6% mức này
0,05·d ngoài fold = -1.768e-05 nat/token = 0.0031% của |J_OFF| · ngưỡng nhiễu trung bình ở B3 8.05e-05 · tỉ số 0.22
W fold 0: 18.14 12.8 18.14 12.9 18.14 18.14 12.1 18.2 12.13 12.13 12.8 18.8 12.7 12.4 12.8 12.13 · 9 nguồn khác nhau
W fold 1: 18.15 12.8 18.13 12.9 18.7 18.2 12.13 18.2 18.15 12.6 12.8 18.15 12.13 12.3 12.8 12.13 · 9 nguồn khác nhau
W fold 2: 18.14 12.12 12.15 18.6 18.1 18.2 12.15 18.2 18.10 12.12 12.15 18.14 12.6 12.15 12.6 18.10 · 8 nguồn khác nhau
W fold 3: 18.15 12.12 12.15 18.8 18.7 18.2 18.1 18.2 18.15 12.6 18.2 12.2 12.13 12.15 12.8 12.13 · 11 nguồn khác nhau
W fold 4: 18.13 12.8 18.13 12.9 18.15 18.14 12.7 12.15 18.10 12.6 12.8 18.8 12.13 12.4 12.8 18.10 · 12 nguồn khác nhau
đầu nhận chọn cùng nguồn ở cả 5 fold: 0 / 16
J_OFF của 9 khoá probe, B2 so với B1, lệch lớn nhất: 0.0
```

Đơn vị của d là nat/token trên một đơn vị λ. Trong dòng W, `18.14` là tầng 18, đầu 14.

### Kỹ thuật

- Đủ 999 khoá, không lỗi mới, không nguồn bị thay, không hàng bị bỏ, không NaN/Inf.
- J_OFF của 9 khoá probe trùng tuyệt đối giữa B1 và B2.
- Phần đầu vào của `o_proj` tái tạo lệch tối đa 0,043%. Tổng cột của M tối đa 1,5e-8.
- 2,13 giây mỗi khoá. Kernel chạy khoảng 23 phút, tốn 0,39 h hạn mức. VRAM đỉnh không ghi riêng ở B2; cùng phép tính ở B1 là 11,57 GiB.

### Đọc số

- **Chạm và không chạm đều âm:** -2,48e-4 (KTC phủ 0) và -5,27e-4 (KTC không phủ 0). Bốn trong năm fold âm, fold 3 gần 0.
- **Cỡ hiệu ứng:** 0,05·d = -1,8e-5 nat/token, khoảng 0,003% của |J_OFF|, bằng 0,22 lần ngưỡng nhiễu trung bình của B3 (8,05e-5).
- **Lợi ích không dùng chung được:** nếu mỗi khoá tự chọn W bằng chính câu chuẩn của mình, d trung bình là 1,34e-2. W dùng chung không giữ được phần nào của mức đó. Con số 1,34e-2 bị thổi lên do lấy giá trị lớn nhất, không dùng để kết luận.
- **Không nên đọc thành "ghép riêng gây hại".** KTC coi W đã cố định, chưa gồm dao động do chọn lại W, và cận trên chỉ cách 0 một khoảng nhỏ. 100 hoán vị không phải 100 kiểm định độc lập. Kết luận vững là không có lợi ích dương.

### Phạm vi của kết luận

- Chỉ nói về cấu hình này: nguồn tầng 12 và 18, nhận tầng 24, W one-hot chung cho mọi câu, hàng cuối của prompt, SFT-cont, tiền tố chuẩn.
- Đạo hàm chỉ mô tả λ rất nhỏ. Hiệu ứng ở λ = 0,05 chưa đo.
- J lấy trung bình trên mọi token, gồm từ phụ trợ và EOS. Phần riêng token nội dung chưa đo.
- Công thức M được xác nhận bằng sai phân trên Qwen tí hon FP64. Trên Qwen thật, phép đối chiếu này không phân giải được vì nhiễu FP16 (mục 1b).

## 1b. Kết quả B1

Tesla T4, FP16, Transformers 5.20.2, PEFT 0.21.2, Torch 2.11.0+cu130, backend `sdpa`. N = 36, nguồn tầng 12 và 18, nhận tầng 24, 16 query head, 2 KV head.

```
[cấu hình] {"cfg": {"lam": 0.05, "he_so": 1024, "he_so_2": 8192, "lam_probe": [0.0125, 0.025, 0.05], "rung": [1, 2, 3, 4]}, "lenh": "probe", "fixture": false, "device": "cuda:0", "B": 999, "manifest": "33f9339ad0af"}
[kiến trúc] {"N": 36, "tang_nguon": [12, 18], "tang_nhan": 24, "query_heads": 16, "kv_heads": 2, "head_dim": 128, "backend": "sdpa", "S": 32}
  (23, 0) lưới [1, 106, 48] L=1564 T=7 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.0078 · O lệch 0.00037 · M hai hệ số lệch 0.0013 · cột 1.8e-07 · rung 0.00041 · OWN−COMMON -3.33e-06 (bậc một +0.000383) · sinh 7.21s sinh_moc 1.83s forward 1.51s grad 1.99s forward_moc 1.61s
  (99, 2) lưới [1, 106, 48] L=1534 T=15 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.031 · O lệch 0.00039 · M hai hệ số lệch 0.0014 · cột 1.9e-07 · rung 0.0012 · OWN−COMMON -0.000175 (bậc một +0.000757) · sinh 2.33s sinh_moc 2.38s forward 1.67s grad 2.12s forward_moc 1.64s
  (102, 2) lưới [1, 106, 48] L=1512 T=8 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.0078 · O lệch 0.00029 · M hai hệ số lệch 0.0016 · cột 2.2e-07 · rung 3.7e-06 · OWN−COMMON +3.2e-05 (bậc một +1.95e-05) · sinh 1.98s sinh_moc 2.03s forward 1.60s grad 1.96s forward_moc 1.64s
  (115, 1) lưới [1, 106, 48] L=1472 T=10 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.0078 · O lệch 0.0003 · M hai hệ số lệch 0.0015 · cột 3.4e-07 · rung 0.00057 · OWN−COMMON -0.000245 (bậc một +0.000138) · sinh 1.89s sinh_moc 1.90s forward 1.62s grad 1.97s forward_moc 1.62s
  (118, 1) lưới [1, 106, 48] L=1488 T=7 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.016 · O lệch 0.00026 · M hai hệ số lệch 0.0031 · cột 2.5e-07 · rung 0.00065 · OWN−COMMON +0.00081 (bậc một +0.000721) · sinh 1.69s sinh_moc 1.69s forward 1.60s grad 1.97s forward_moc 1.63s
  (154, 0) lưới [1, 106, 48] L=1536 T=7 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.035 · O lệch 0.00028 · M hai hệ số lệch 0.0029 · cột 1.8e-07 · rung 0.00089 · OWN−COMMON +0.00347 (bậc một +0.00151) · sinh 1.92s sinh_moc 1.96s forward 1.66s grad 2.04s forward_moc 1.66s
  (186, 0) lưới [1, 106, 48] L=1430 T=5 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.0078 · O lệch 0.00033 · M hai hệ số lệch 0.00042 · cột 1.4e-07 · rung 0.0019 · OWN−COMMON -0.00143 (bậc một +0.00287) · sinh 1.70s sinh_moc 1.72s forward 1.56s grad 1.89s forward_moc 1.57s
  (198, 5) lưới [1, 106, 48] L=1502 T=12 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.016 · O lệch 0.00034 · M hai hệ số lệch 0.0027 · cột 1.1e-07 · rung 0.00055 · OWN−COMMON +0.00111 (bậc một +0.000697) · sinh 1.89s sinh_moc 1.91s forward 1.64s grad 2.01s forward_moc 1.64s
  (8357, 1) lưới [1, 106, 48] L=1745 T=9 · ID = móc λ=0 = trace · lặp 0 · tiền tố 0.0078 · O lệch 0.00026 · M hai hệ số lệch 0.0012 · cột 1.8e-07 · rung 0.00025 · OWN−COMMON -0.000333 (bậc một +0.000241) · sinh 2.32s sinh_moc 2.34s forward 1.87s grad 2.32s forward_moc 1.88s
[probe] NUMERICALLY_UNRESOLVED · σ_J 0.0009 · |OWN−COMMON| trung vị 0.000333 · đỉnh VRAM 11.56877326965332 GiB · ước tính B2 0.56 h, B3 0.92 h trên một GPU (chưa tính nạp ảnh)
[xong] dừng ở đây
```

`python -B doc_b1.py probe.json`

```
9 khoá · nhãn NUMERICALLY_UNRESOLVED · σ_J 9.000e-04 · nhiễu của một chênh √2σ 1.273e-03 · ngưỡng một khoá 2√2σ 2.546e-03 · ngưỡng trung bình 999 khoá 8.054e-05 · VRAM 11.57 GiB
J_OFF: -0.5327 -0.4327 -0.1738 -0.5009 -1.4328 -0.7779 -0.6728 -0.2971 -0.4655 · trung bình -0.5874
lượt có gradient lệch lượt thường: 0.0 · nguồn thay thế 0 · hàng bỏ 0 · gradient bằng 0: 0.01%
m tổng chú ý ảnh, phân vị 0/25/50/75/100 (trung vị theo khoá): 0.0002 0.0043 0.0197 0.0551 0.6053 · TV của P so trung bình 0.412 0.411 0.407 0.420 0.420 0.400 0.424 0.421 0.414
W cố định
  λ=0.0125: chênh đo trung bình +1.77e-04, trung vị |chênh| 4.84e-04 · bậc một trung bình +1.07e-05, lớn nhất |.| 1.20e-04 · cùng dấu 3/9 · căn trung bình bình phương phần dư 6.28e-04 · số khoá |chênh| > 2√2σ: 0 · OWN−OFF trung bình +1.09e-04
  λ=0.025: chênh đo trung bình +4.46e-05, trung vị |chênh| 5.87e-04 · bậc một trung bình +2.14e-05, lớn nhất |.| 2.40e-04 · cùng dấu 5/9 · căn trung bình bình phương phần dư 8.83e-04 · số khoá |chênh| > 2√2σ: 0 · OWN−OFF trung bình +1.48e-04
  λ=0.05: chênh đo trung bình +3.87e-04, trung vị |chênh| 6.95e-04 · bậc một trung bình +4.28e-05, lớn nhất |.| 4.81e-04 · cùng dấu 5/9 · căn trung bình bình phương phần dư 1.25e-03 · số khoá |chênh| > 2√2σ: 1 · OWN−OFF trung bình -4.04e-04
W khớp M của khoá (chỉ kiểm số)
  λ=0.0125: chênh đo trung bình +1.59e-04, trung vị |chênh| 7.83e-04 · bậc một trung bình +2.04e-04, lớn nhất |.| 7.18e-04 · cùng dấu 5/9 · căn trung bình bình phương phần dư 1.04e-03 · số khoá |chênh| > 2√2σ: 0 · OWN−OFF trung bình +1.86e-04
  λ=0.025: chênh đo trung bình +4.38e-04, trung vị |chênh| 6.94e-04 · bậc một trung bình +4.08e-04, lớn nhất |.| 1.44e-03 · cùng dấu 5/9 · căn trung bình bình phương phần dư 8.07e-04 · số khoá |chênh| > 2√2σ: 1 · OWN−OFF trung bình +4.86e-04
  λ=0.05: chênh đo trung bình +3.60e-04, trung vị |chênh| 3.33e-04 · bậc một trung bình +8.15e-04, lớn nhất |.| 2.87e-03 · cùng dấu 4/9 · căn trung bình bình phương phần dư 1.63e-03 · số khoá |chênh| > 2√2σ: 1 · OWN−OFF trung bình +4.03e-04
giây/khoá (nhỏ nhất mỗi khoá, trung bình): {'sinh': 2.55, 'sinh_moc': 1.97, 'forward': 1.64, 'grad': 2.03, 'forward_moc': 1.65} · B2 0.56 h · B3 hai nhánh 0.92 h
```

### Phần đạt

| phép kiểm | ngưỡng đặt trước | giá trị xấu nhất trên 9 khoá |
|---|---|---|
| ID sinh thường = móc λ = 0 = trace RW1 | trùng | trùng 9/9 |
| forward lặp lại, lệch logit | 0 | 0 |
| λ = 0 so với không móc, lệch logit | 0 | 0 |
| forward đúng tiền tố, lệch logit | 0,5 | 0,035 |
| O tái tạo từ attention tính lại | 1% | 0,039% |
| M với hai hệ số nhân loss | 5% | 0,31% |
| tổng cột của M so với giá trị lớn nhất | 1% | dưới 0,0001% |

J của lượt có gradient trùng tuyệt đối J của lượt thường, nên B3 được dùng lại J_OFF từ B2. Không nguồn nào bị thay, không hàng nào bị bỏ. Đỉnh VRAM 11,57 GiB.

### Phần chưa phân giải được

- **Nhiễu:** rung 1 ulp FP16 ở O làm J đổi cỡ σ = 9,0e-4 nat/token. Chênh của một khoá phải vượt 2,5e-3 mới tách được; trung vị đo được là 3,3e-4.
- **Đối chiếu gradient với sai phân trên Qwen thật chưa xác nhận được.** Ở λ = 0,05 với W khớp M của khoá, dấu chỉ trùng 4/9. Phần dư có căn trung bình bình phương 1,6e-3, cùng cỡ với nhiễu 1,3e-3 của một chênh. Số này hợp với giải thích do làm tròn, nhưng 9 khoá không đủ để loại nguyên nhân khác. Công thức M hiện chỉ được xác nhận trên Qwen tí hon FP64.
- **Tín hiệu rất nhỏ:** với W tốt nhất cho riêng từng khoá, dự đoán bậc một ở λ = 0,05 trung bình 8,2e-4 nat/token, khoảng 0,14% của |J_OFF| = 0,587. Đây là mức cao nhất có thể ở bậc một trên 9 khoá này với W one-hot; W chọn ngoài fold sẽ không vượt được mức đó.

### Ý nghĩa cho B2 và B3 [suy, viết trước khi có số B2]

- Nhiễu làm tròn nếu độc lập giữa các khoá thì giảm theo √n. Trên 999 khoá, ngưỡng nhiễu của trung bình là 8,1e-5, bằng khoảng 10% mức 8,2e-4 ở trên. Vậy B3 chỉ đọc được nếu W dùng chung giữ được cỡ 10% lợi ích của W riêng từng khoá.
- B2 không dính nhiễu của phép trừ hai lượt forward, vì d tính thẳng từ gradient. B2 cho biết d ngoài fold và vị trí so với hoán vị trước khi phải chạy B3.

### Lượt v1 hỏng và phần đã sửa

Kernel v1 dừng ở selftest với 9 FAIL, trước khi nạp mô hình, nên không sinh số nào. Hai lỗi đều của tôi:

1. Transformers 5.20.2 bỏ `apply_multimodal_rotary_pos_emb` ở mô-đun này: ba trục được ghép sẵn trong `rotary_emb`, rồi áp bằng `apply_rotary_pos_emb`. Mã nay hỗ trợ cả hai bản.
2. Một ca kiểm thử viết cứng tên thư mục `Thesis`.

Tôi cũng siết kernel để chỉ nạp mô hình khi đủ 21 PASS, không BLOCKED. Trước khi đẩy v2, đường nạp mô hình được thử với Qwen tí hon có từ vựng thật, trên ảnh và câu nhắc thật. Công thức, λ, tầng và ngưỡng dừng không đổi.

## 2. Môi trường

Máy nhà: Python 3.12.3, Torch 2.8.0+cpu, Transformers 5.14.1 và 5.20.2, WSL2. REPO `/mnt/d/Master/Thesis`, WORK `/mnt/d/Master/_ah1_2812`. Không chạy `git` hay `gh`. Không sửa tệp nào trong REPO.

## 3. Đối chiếu §2

`python -B -I reference_ah1.py REPO`

```
runs/sa_spice_v3/split/train_v3.jsonl 1000 aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa
runs/rw1/probe_v1/trace_greedy.jsonl 1000 52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5
T 1000 369 [174, 216, 233, 202, 175] 87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f
B 999 368 [174, 216, 233, 202, 174] d212394191e5ed53b6827527fe5c2ea12075ad733f225479d3ad1b44481448fa
touch 621 262 [105, 142, 136, 134, 104] e9a77db25c097e7698ac928562aa2dd54f02203e0f5e620cd4a5d7dd1f1b249c
other 378 216 [69, 74, 97, 68, 70] 8bdfa94cd51072d61b3e922e2c496f52ce828e44167d01e0d0b85007fe50c446
bad fold 4 blank 0 types Counter({'click': 616, 'scroll': 135, 'open_app': 85, 'wait': 70, 'input_text': 49, 'navigate_back': 39, 'long_press': 6})
```

`python -B ah1.py audit --repo REPO --out WORK/audit`

```
PASS           SHA-256 train_v3.jsonl: aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa
PASS           SHA-256 trace_greedy.jsonl: 52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5
PASS           T: số bước, package, fold: (1000, 369, [174, 216, 233, 202, 175])
PASS           T: hash khoá: 87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f
PASS           B: số bước, package, fold: (999, 368, [174, 216, 233, 202, 174])
PASS           B: hash khoá: d212394191e5ed53b6827527fe5c2ea12075ad733f225479d3ad1b44481448fa
PASS           touch: số bước, package, fold: (621, 262, [105, 142, 136, 134, 104])
PASS           touch: hash khoá: e9a77db25c097e7698ac928562aa2dd54f02203e0f5e620cd4a5d7dd1f1b249c
PASS           other: số bước, package, fold: (378, 216, [69, 74, 97, 68, 70])
PASS           other: hash khoá: 8bdfa94cd51072d61b3e922e2c496f52ce828e44167d01e0d0b85007fe50c446
PASS           số mẫu để chọn nguồn từng fold: [825, 783, 766, 797, 825]
PASS           mỗi episode một bước: 1000
PASS           trace toàn greedy: True
PASS           khoá lỗi số có sẵn (PREEXISTING_NUMERIC_ERROR), fold: ([(638, 0)], 4)
PASS           câu chuẩn trống: 0
PASS           loại thao tác: {'wait': 70, 'click': 616, 'open_app': 85, 'scroll': 135, 'long_press': 6, 'input_text': 49, 'navigate_back': 39}
PASS           package không nằm ở hai fold: True
[audit] 17/17 PASS
```

`python -B -I reference_math.py`

```
row, column, gradient, pre-activation [2.220446049250313e-16, 4.440892098500626e-16, 2.207644744095516e-11, 3.1051550219984847e-16]
```

## 4. Kiểm thử §4

`python -B ah1.py selftest --device cpu --repo REPO --phan i/3`, ba phần chạy song song. Bỏ `--phan` thì chạy cả bộ trong một tiến trình.

```
[selftest] phần 0/3 · torch 2.8.0+cpu · transformers 5.14.1
PASS §4.1 ví dụ số λ=1: C, OWN, COMMON, tổng ô, đầu ra 0,26 và 0,14 · 0.0 s
PASS §4.2 bản cố ý sai (C lấy trung bình đều theo đầu) bị bất biến tổng ô bắt; NaN/Inf thì dừng, không thành 0 · 0.0 s
PASS §4.4 A tính lại = attention thật (eager) ở ba tầng, có và không có padding trái, sdpa lẫn eager; phần O tái tạo khớp · lệch lớn nhất 2.5e-06 · 0.7 s
PASS §4.4 tháo móc sau lượt thường và sau ngoại lệ; hai ảnh liên tiếp trên cùng một móc không lẫn P · 0.4 s
PASS §4.5 nhiễu thuần: trong tập chọn dương rõ nhưng ngoài fold không; tín hiệu cài sẵn: REVIEW_ONLY · nhiễu thuần: trong tập chọn nhỏ nhất +0.52, ngoài fold trung bình -0.002 · 2.0 s
PASS §4.5 nhật ký: trùng khoá, dòng cụt, sai manifest, dòng hỏng; resume khác cấu hình; thiếu khoá ⇒ INCOMPLETE; W sửa tay ⇒ INVALID · 0.1 s
PASS §4.6 OFF và λ=0 trùng tuyệt đối đường không móc (FP32, sdpa và eager); W mọi hàng giống nhau ⇒ OWN = COMMON; nguồn tắt hết ⇒ về nền · 0.5 s
[selftest] phần 0/3: PASS 7 · FAIL 0 · BLOCKED 0
[selftest] phần 1/3 · torch 2.8.0+cpu · transformers 5.14.1
PASS §4.2 1.000 ca FP64 + FP32 seed 2812: GQA, khoá chữ, padding, suy biến; hai bất biến, phần chữ, công thức cộng chênh O · lệch lớn nhất FP64 1.3e-15, FP32 8.9e-07 · ca suy biến {'m0': 286, 'hang0': 96, 'nguon0': 200, 'het_nguon': 20, 'pad': 390} · 5.0 s
PASS §4.3 M so với autograd theo λ và sai phân trung tâm trên mạng phi tuyến (hai đường không dùng hàm tính M) · lệch lớn nhất 5.6e-11, |d| nhỏ nhất 1.3e-04 · 0.3 s
PASS §4.4 y₁ không đổi, y₂ đổi; thay hậu tố không đổi P hay logits hàng trước; mỗi hàng teacher = forward đúng tiền tố, cả khi có can thiệp · 0.4 s
PASS §4.4 sai số ô ảnh, padding phải, cửa sổ trượt, N quá nhỏ: đều dừng · 0.1 s
PASS §4.5 hoán vị: đúng seed 2812+1000f+j, giữ trong tầng, tái lập được; W mọi hàng cùng nguồn thì mọi hoán vị cho 0 · 0.1 s
PASS §4.5 CLI: không đối số chỉ in trợ giúp; lệnh B thật không có cờ duyệt thì từ chối; nhầm giả với thật thì dừng; không ghi vào REPO · 0.0 s
PASS §4.6 hoán vị query head trong nhóm KV ở tầng nguồn và tầng nhận: logits không đổi, M hoán vị theo, OWN với W hoán vị theo cũng không đổi · 0.1 s
[selftest] phần 1/3: PASS 7 · FAIL 0 · BLOCKED 0
[selftest] phần 2/3 · torch 2.8.0+cpu · transformers 5.14.1
PASS §4.2 d = 0 khi mọi P giống nhau, mọi hàng W giống nhau, hoặc B giống nhau theo đầu; Σ_r M = 0; đổi thứ tự đầu/ô nhất quán · 0.3 s
PASS §4.3 Qwen tí hon FP64 qua toàn bộ móc: d từ gradient ở o_proj = sai phân trung tâm của J_OWN − J_COMMON; tham số không có grad · lệch lớn nhất 6.9e-11, |d| nhỏ nhất 1.2e-02 · 1.3 s
PASS §4.4 sinh có bộ nhớ đệm KV dưới OWN/COMMON khớp teacher forcing trên chính chuỗi đó; token đầu không đổi · 8/12 chuỗi khác nền · 2.7 s
PASS §4.5 đổi M và nhãn của fold giữ lại: W của fold đó bất biến, W fold khác đổi; mỗi khoá đúng một lần ngoài fold · 0.1 s
PASS §4.5 quy tắc đọc §5: từng nhánh nhãn; KTC theo package khớp cách tính trực tiếp · 0.0 s
PASS §4.5 audit thật 17/17; sửa một byte, trùng khoá, mất khoá, đổi package đều bị bắt · 3.0 s
PASS §4.6 đường B1→B2→B3→tổng kết trên mô hình giả: chia hai shard, cắt giữa chừng rồi resume cho đúng số của lượt liền mạch · 3.9 s
[selftest] phần 2/3: PASS 7 · FAIL 0 · BLOCKED 0
```

Mấy điểm nên biết khi đọc bảng trên:

- **Đạo hàm được kiểm bằng ba đường khác nhau:** công thức M, autograd trực tiếp theo λ, và sai phân trung tâm. Trên Qwen tí hon, sai phân đi qua toàn bộ móc và mọi tầng phía trên.
- **Chọn và đo trên cùng tập cho số dương giả:** với M toàn nhiễu, d trong tập chọn luôn dương rõ, còn ngoài fold quanh 0. Phép thử này xác nhận bộ đếm không để lọt thiên vị chọn.
- **Bộ đếm báo dương được khi có tín hiệu:** M có tín hiệu cài sẵn cho `REVIEW_ONLY` và vượt cả 100 hoán vị.

### Lỗi tìm thấy trong lúc kiểm, đã sửa

1. Móc bị sót lại khi việc gắn móc dừng giữa chừng (tầng nhận không hợp lệ). Đã sửa, có ca kiểm.
2. Nhánh "đo lại OFF" ở B3 lỗi biến chưa gán. Selftest ban đầu không phủ nhánh này; đã sửa và thêm ca kiểm.
3. Hai ca FP64 lệch lúc đầu do thư viện, không phải do công thức: `RMSNorm` của Qwen ép về FP32, và `generate` trả logits đã ép FP32. Mô hình giả FP64 nay dùng `RMSNorm` FP64, ca bộ nhớ đệm đọc logits thẳng ở `lm_head`. Ngưỡng 1e-7 của đạo hàm giữ nguyên.
4. Ca so attention với eager ban đầu tôi đặt ngưỡng 2e-6, lệch 2,5e-6. Nay dùng đúng ngưỡng FP32 1e-5 của ACTION.

## 5. Đường B trên mô hình giả

`python -B ah1.py probe --fixture --device cpu --out WORK/fixture` rồi `python -B ah1.py summarize --fixture --run WORK/fixture`. Trọng số ngẫu nhiên nên kết quả "không có tín hiệu" là điều nên thấy, **không nói gì về Qwen**.

```
DỮ LIỆU GIẢ: chỉ kiểm đường ống, không nói gì về Qwen
cả tập B     n=60   package=25  Δghép -1.687e-04 [-5.894e-04; +2.630e-04] 23/37/0 · Δnền -7.313e-04 [-1.704e-03; +2.846e-04] 30/30/0 · Δchung -5.626e-04 [-1.344e-03; +2.451e-04] 27/33/0
chạm         n=36   package=15  Δghép -3.405e-04 [-9.290e-04; +2.566e-04] 14/22/0 · Δnền -1.139e-03 [-2.528e-03; +3.133e-04] 19/17/0 · Δchung -7.981e-04 [-1.999e-03; +4.634e-04] 17/19/0
không chạm   n=24   package=10  Δghép +8.893e-05 [-4.745e-04; +6.480e-04] 9/15/0 · Δnền -1.205e-04 [-1.421e-03; +1.009e-03] 11/13/0 · Δchung -2.094e-04 [-1.055e-03; +5.371e-04] 10/14/0
fold 0       n=11   package=5   Δghép -7.376e-04 [-2.071e-03; +8.630e-04] 4/7/0 · Δnền -2.465e-03 [-5.194e-03; +3.138e-04] 5/6/0 · Δchung -1.728e-03 [-4.256e-03; +3.812e-04] 4/7/0
fold 1       n=12   package=5   Δghép -5.966e-05 [-8.471e-04; +1.043e-03] 5/7/0 · Δnền -5.436e-04 [-1.796e-03; +1.209e-03] 8/4/0 · Δchung -4.839e-04 [-1.089e-03; +4.402e-04] 7/5/0
fold 2       n=11   package=5   Δghép -2.026e-04 [-1.016e-03; +7.737e-04] 5/6/0 · Δnền -3.480e-04 [-3.281e-03; +3.147e-03] 5/6/0 · Δchung -1.453e-04 [-2.616e-03; +3.232e-03] 5/6/0
fold 3       n=13   package=5   Δghép -1.622e-04 [-8.091e-04; +6.285e-04] 6/7/0 · Δnền -7.735e-04 [-2.745e-03; +1.170e-03] 5/8/0 · Δchung -6.113e-04 [-1.935e-03; +6.571e-04] 3/10/0
fold 4       n=13   package=5   Δghép +2.340e-04 [-1.450e-04; +5.589e-04] 3/10/0 · Δnền +2.804e-04 [-2.832e-04; +9.630e-04] 7/6/0 · Δchung +4.644e-05 [-7.176e-04; +8.824e-04] 8/5/0
d ngoài fold -3.406e-03 · hoán vị: trung vị -1.403e-04, p95 +7.338e-03, thật lớn hơn 24/100 · d trong tập chọn (lạc quan) +1.194e-02 +1.241e-02 +1.477e-02 +1.411e-02 +1.271e-02
Δghép khi bỏ từng fold: -4.105e-05 -1.960e-04 -1.611e-04 -1.705e-04 -2.801e-04 · ngưỡng nhiễu 6.21e-05 · OWN trùng COMMON 0 khoá · cùng dấu bậc một 60
ĐỌC: NO_PILOT_SIGNAL | không dương: Δghép, Δnền
```

Ở FP16 (`kiem_fp16.py`, 30 khoá giả) đường chạy cũng thông, mọi ngưỡng dừng của probe đều đạt:

```
[probe] PROBE_OK · σ_J 0.000615 · |OWN−COMMON| trung vị 0.0051 · đỉnh VRAM None GiB · ước tính B2 0.00 h, B3 0.00 h trên một GPU (chưa tính nạp ảnh)
Δghép khi bỏ từng fold: -3.790e-04 -1.733e-04 -6.970e-04 -1.893e-04 -4.985e-04 · ngưỡng nhiễu 3.17e-04 · OWN trùng COMMON 0 khoá · cùng dấu bậc một 26
ĐỌC: NO_PILOT_SIGNAL | không dương: Δghép, Δnền
```

Ở FP16, chênh OWN − COMMON của một khoá có thể lệch khỏi dự đoán bậc một khoảng 1e-3 nat/token do làm tròn. B1 đã đo mức nhiễu này trên Qwen thật, xem mục 1b.

## 6. Đường vào thật, không nạp mô hình

`python -B kiem_that.py REPO THƯ_MỤC_ẢNH_OCR SNAPSHOT_QWEN`

```
config: N=36 · nguồn (12, 18) · nhận 24 · query heads 16 · KV heads 2 · head_dim 128 · use_sliding_window False · M cỡ 16×32
prompt đã nở token ảnh: nhỏ nhất 1339, trung vị 1477, lớn nhất 1745
token câu chuẩn gồm EOS: nhỏ nhất 3, trung vị 8, lớn nhất 40, tổng 9474
token ảnh: nhỏ nhất 1248, trung vị 1272, lớn nhất 1272 · hàng can thiệp tổng 8475
khoá probe: 8 khoá đầu [(23, 0), (99, 2), (102, 2), (115, 1), (118, 1), (154, 0), (186, 0), (198, 5)] + khoá nặng nhất (8357, 1) (L 1745, T 9, lưới [1, 106, 48])
ảnh có trên máy: 999/999 · OCR đủ 999
processor thật trên 9 khoá probe: lưới = trace, độ dài và số token ảnh khớp cách tính
```

Câu chuẩn có trung vị 8 token gồm EOS, và token đầu không can thiệp. Vậy mỗi câu thường chỉ có khoảng 7 hàng được sửa.

## 7. Quyết định khi cài, cần người phân tích biết

1. **Đọc attention:** lấy Q/K/V từ chính `q_proj`, `k_proj`, `v_proj` của backbone, RoPE bằng hàm của thư viện, rồi tính lại softmax FP32 cho những hàng cần. Backend giữ nguyên `sdpa`. Phép tính lại được so với phần đầu vào thật của `o_proj` ở cả ba tầng, trên từng khoá của B1 và B2.
2. **Ngưỡng dừng kỹ thuật của B1 do tôi đặt, trước khi có số thật:** forward lặp lại lệch 0; λ = 0 không đổi một bit logit nào; forward đúng tiền tố lệch logit tối đa 0,5; O tái tạo lệch tối đa 1%; M ở hai hệ số nhân loss (1.024 và 8.192) lệch tối đa 5%; tổng cột của M tối đa 1% giá trị lớn nhất.
3. **Mức nhiễu số:** forward lặp lại và đường λ = 0 nhiều khả năng cho lệch đúng 0 nên không đủ để ước lượng nhiễu. Tôi thêm một phép đo: rung đầu vào `o_proj` đúng 1 ulp FP16 với 4 seed, lấy độ lệch của J làm σ. Ngưỡng nhiễu của trung bình chênh là 2·√2·σ/√n.
4. **Thứ tự nhãn khi hai điều kiện của §5 chồng nhau:** âm rõ quá ngưỡng nhiễu thì `NO_PILOT_SIGNAL`; nằm trong ngưỡng nhiễu thì `NUMERICALLY_UNRESOLVED`; sau đó mới xét `INCONCLUSIVE` và `REVIEW_ONLY`. ACTION không nói rõ chỗ chồng này.
5. **"Tập trung một fold"** được hiểu là: bỏ một fold bất kỳ mà Δghép không còn dương.
6. **Hoán vị** dùng `random.Random(2812 + 1000*f + j).shuffle` trên 16 đầu của tầng 12 rồi tầng 18. Mỗi j gộp cả 5 fold thành một trung bình.
7. **Probe dùng thêm một W chọn trên chính khoá đang xét**, chỉ để đối chiếu gradient với sai phân ở chênh lớn nhất có thể. W này không ghi vào B2 hay B3 và không phải bằng chứng.
8. **J_OFF ở B3** chỉ dùng lại từ B2 khi probe cho thấy lượt có gradient trùng tuyệt đối lượt thường; nếu không thì đo lại.
9. **Trong B2, lỗi mới làm dừng ngay**, giữ các dòng đã ghi, không thay bằng 0. Nhãn khi đó là `INCOMPLETE`.
10. **Khối mã §2 và §8 chép từ ảnh chụp.** Mọi hash và số khớp, nên coi như đúng nguyên văn về kết quả.

### Giới hạn cần nhớ khi đọc B sau này

- B chỉ đo nat/token trên câu chuẩn cho sẵn, không đo câu tự sinh hay độ chính xác vị trí.
- SFT-cont đã học trên chính 1.000 câu nhắc này. "Ngoài fold" chỉ đúng với việc chọn W.
- M cho biết hiệu OWN − COMMON, không cho biết OWN có hơn OFF. Δnền ở B3 trả lời câu đó.
- Nếu mọi đầu nhận chọn cùng một nguồn thì OWN trùng COMMON và d = 0 theo cấu trúc. Bảng tổng kết có đếm số khoá trùng.
- Hướng gần trong danh sách đã dừng: PATA-C1, FGRB, TFVF, Z1 (đưa vị trí vào câu) và giám sát chú ý. AH1 khác ở chỗ sửa phân phối chú ý bên trong một tầng decoder, không dùng nhãn vị trí, và so với nhánh có cùng tổng chú ý.

## 8. Lệnh và tài sản của B1, B2

```
ah1.py audit --repo REPO --out WORK/audit
ah1.py selftest --device cpu --repo REPO
ah1.py probe --approved-b1 --repo REPO --data DỮ_LIỆU --processor QWEN --merged S1_MERGED --adapter sft_final --device cuda:0 --out ah1_b
```

- Kernel riêng tư `trangphuongngoc/ah1-b1-28-12` v2, dataset riêng tư `ah1-b-ds` (mã, TRAIN-v3, trace RW1) và `sa3-mau-train-v3` có sẵn (ảnh, OCR, adapter).
- Người dùng đã duyệt B1, việc tạo dataset và việc tải `Qwen/Qwen2.5-VL-3B-Instruct` trong kernel (khoá revision, sáu tệp khớp hash).
- `sft_final` đúng MD5 `113e2a3e6a0781fd5121acda99962d1b`.
- Hạn mức GPU của tài khoản tăng từ 2,33 lên 2,54 giờ cho cả v1 và v2.

B2, mỗi GPU một tiến trình (i = 0, 1), rồi chọn W trên CPU:

```
ah1.py measure --approved-b2 --resume --shard i/2 --repo REPO --data DỮ_LIỆU --processor QWEN --merged S1_MERGED --adapter sft_final --device cuda:0 --out ah1_b
ah1.py select --repo REPO --run ah1_b
```

- Kernel riêng tư `trangphuongngoc/ah1-b2-28-12` v1, cùng hai dataset của B1. Người dùng duyệt riêng B2. Hạn mức tăng từ 2,54 lên 2,93 giờ.
- Nhật ký M ở `_ah1_2812/kaggle_b1/out_b2/ah1_b/` (khoảng 13 MB), không có ảnh, câu chữ, attention đầy đủ hay hidden state.

## 9. Cần người dùng quyết

**Đã quyết 28/12: dừng AH1, không chạy B3.** Phần dưới giữ nguyên để tra lý do.

Điều kiện tôi nêu sau B1 để xin B3, đặt trước khi có số B2:

| điều kiện | kết quả |
|---|---|
| d ngoài fold dương | không đạt: -3,54e-4 |
| vượt phân vị 95% của hoán vị (+2,24e-4) | không đạt: hơn 1/100 |
| 0,05·d vượt 8,1e-5 | không đạt: -1,8e-5 |

1. **Dừng AH1, không chạy B3 (đề nghị).**
2. **Vẫn chạy B3** cho đủ ACTION: 1.998 forward, khoảng 0,92 giờ GPU tính toán, chia hai T4 thì khoảng nửa giờ, 0 đồng. Kết quả tốt nhất có thể là `INCONCLUSIVE`; khả năng cao là `NUMERICALLY_UNRESOLVED` hoặc `NO_PILOT_SIGNAL` [suy].

Không thiếu dữ liệu hay tài sản nào. Tôi không tự dò thêm tầng, λ hay cách chọn nguồn khác.

## Phụ lục A. SHA-256 của mã

```
5cb303ca2be54b1c21aba28d8a0079c388ae38a5a3719be3ab4e288856eeb252  reference_ah1.py
4262ebd153b18a8ee86c0b854f9ecc46f5fff5c2f4f6c996bfef86a200ceb2a7  reference_math.py
c925dabb6160ede52b3e9f16377d2fc8fd451403550d6eb8fc6933427c5d2143  ah1.py
d1952ab51aadfa9b0b78bbaa4d557945306dd0fd62662c269781f6c6a83bd838  ah1_data.py
e329a8b77ed53bbd150ee0d903015dce297c867ec34d77e6f3927249417e7c56  ah1_math.py
a825e102030f17989fb13c056471e598443c20c578d88006a30ee0f04c3a66fd  ah1_moc.py
4138b750c6253ed33a3da1a7c80c37447fcd5c42454465d8946433e1abc5489c  ah1_chay.py
ea9e5a09f00303459a39ee440afdb982cbcb63dbf1e018beed5452d69f4ad65f  ah1_sum.py
60babc2fcf0cb691ab9232a81bfce0624a34fa4badc8fd491b6d142d9b7cdd88  ah1_qwen.py
01fdbcb19f90722ed0e587868742633fe7bd147c865810c5c428ff8c41bd5d45  ah1_gia.py
489f6f8f2ce1f042fed03cd9f674e7b6cb4b35f1b6ab3213b33a73f101ddc98d  ah1_test.py
411db4771d25ac8252b2b77e8f35913c870ab7a87a0b3202b628b4f050bb0946  kiem_that.py
6d5da39ab4e89b02439104864c652c0f25b3e4f752b4e33b78a672fc1ba24679  kiem_fp16.py
483edd03d74515d32fd6c0395e272573fd5d3ca0079ae119100076e3c21d7e88  doc_b1.py
82dfefc5bc2f362d078323fbd0ac77f85c6782357aad0dddf52c5d41d366422b  doc_b2.py
c0337c4e0ef45f5283f49f1098bdfc05fb970e94409864770f32fdb3ec53c7a9  kaggle_b1/make_nb.py
331ec53e259a43d613214f1ddb983cb322c26c6371568b130cb665a7051c4c01  kaggle_b1/make_nb_b2.py
```

## Phụ lục B. Mã nguyên văn

### reference_ah1.py

````python
import json,hashlib,sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def load(rel):
    out={}; h=hashlib.sha256()
    with (root/rel).open('rb') as f:
        for ln in f:
            h.update(ln); r=json.loads(ln); k=r['episode_id'],r['step_id']
            assert k not in out; out[k]=r
    print(rel,len(out),h.hexdigest());return out
T=load('runs/sa_spice_v3/split/train_v3.jsonl')
G=load('runs/rw1/probe_v1/trace_greedy.jsonl')
assert len(T)==len({k[0] for k in T})==1000 and T.keys()==G.keys()
assert all(r['mode']=='greedy' for r in G.values())
err={k for k,r in G.items() if r.get('hong') is not None};assert err=={(638,0)}
pack=sorted({r['package'] for r in T.values()},key=lambda p:hashlib.sha256(('101:'+p).encode()).digest())
assert len(pack)==369
fold={k:pack.index(T[k]['package'])%5 for k in T}
K={k for k,r in T.items() if r['action']['action_type'] in ('click','long_press')}
for name,ks in [('T',set(T)),('B',set(T)-err),('touch',K-err),('other',set(T)-K)]:
    sig=hashlib.sha256(''.join(f'{i}:{j}\n' for i,j in sorted(ks)).encode('ascii')).hexdigest()
    print(name,len(ks),len({T[k]['package'] for k in ks}),[sum(fold[k]==j for k in ks) for j in range(5)],sig)
print('bad fold',fold[638,0],'blank',sum(not r['target_instruction'].strip() for r in T.values()),'types',Counter(r['action']['action_type'] for r in T.values()))
````

### reference_math.py

````python
import math,random
rng=random.Random(2812)
def dot(u,v):return sum(a*b for a,b in zip(u,v))
def dist(n):
    x=[rng.random() for _ in range(n)];return [v/sum(x) for v in x]
def run(a,b,m,F,U,t):
    return [(1-t)*dot(x,v)+t*w*dot(y,v) for x,y,w,v in zip(a,b,m,F)]
err=[0.]*4
for _ in range(1000):
    n=rng.randint(2,8);s=rng.randint(2,6);z=rng.randint(2,34)
    m=[rng.random() for _ in range(n)]
    A=[[w*t for t in dist(z)] for w in m];P=[dist(z) for _ in range(s)];W=[dist(s) for _ in range(n)]
    D=[[dot(w,col) for col in zip(*P)] for w in W];C=[dot(m,col)/sum(m) for col in zip(*D)];B=[C]*n
    F=[[rng.uniform(-2,2) for i in range(z)] for j in range(n)]; U=[rng.uniform(-1,1) for _ in m]
    def update(X):return [[.6*a+.4*w*t for a,t in zip(row,x)] for row,x,w in zip(A,X,m)]
    a,b=update(D),update(B)
    err[0]=max(err[0],max(abs(sum(x)-w) for x,w in zip(a,m)))
    err[1]=max(err[1],max(abs(sum(x)-sum(y)) for x,y in zip(zip(*a),zip(*b))))
    center=[dot(m,[u*f for u,f in zip(U,col)])/sum(m) for col in zip(*F)]
    rhs=sum(w*dot(y,[u*f-c for f,c in zip(v,center)]) for w,y,u,v in zip(m,D,U,F))
    def val(X,t):return math.tanh(dot(U,run(A,X,m,F,U,t)))
    g=(1-val(B,0)**2)*rhs
    eps=1e-5;fd=(val(D,eps)-val(D,-eps)-val(B,eps)+val(B,-eps))/(2*eps)
    err[2]=max(err[2],abs(fd-g))
    err[3]=max(err[3],abs(dot(U,run(A,D,m,F,U,.4))-dot(U,run(A,B,m,F,U,.4))-.4*rhs))
print('row, column, gradient, pre-activation',err);assert max(err)<1e-7
````

### ah1.py

````python
# -*- coding: utf-8 -*-
"""AH1-2812-v1 · CLI. Không đối số thì chỉ in trợ giúp; không lệnh nào tự nối sang pha kế.

  audit      --repo R --out O                     đối chiếu §2 (thư viện chuẩn)
  selftest   --device cpu [--repo R] [--phan i/n] kiểm thử §4
  probe      --fixture --device cpu --out O       cả đường B1→B2→B3 trên mô hình giả
  probe      ... --approved-b1                    B1 thật: tối đa 9 khoá rồi dừng
  measure    ... --approved-b2                    B2 thật: M trên 999 khoá
  select     --repo R --run O                     B2: chốt W từng fold (CPU)
  replay     ... --approved-b3                    B3 thật: OWN và COMMON_MATCHED
  summarize  [--fixture] [--repo R] --run O       bảng và nhãn đọc kết quả
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ah1_data as D
from ah1_data import Stop

# Ngưỡng dừng kỹ thuật của B1, đặt trước khi có số thật. "tien_to" là logit thô, FP16.
GIOI_HAN = dict(lap_lai=0., tien_to=.5, lech_O=.01, he_so_lech=.05, cot=.01)


def viet(p, o):
    Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def a_audit(a):
    out = D.outside(a.out, a.repo)
    x = D.load(a.repo)
    rows = D.audit(x)
    out.mkdir(parents=True, exist_ok=True)
    viet(out / "audit.json", dict(hash=x["hash"], kiem=[dict(ten=t, ky_vong=e, thuc=r, kq=s) for t, e, r, s in rows], khoa={n: sorted(v) for n, v in x["tap"].items()},
                                  fold={f"{k[0]}_{k[1]}": f for k, f in sorted(x["fold"].items())}))
    for t, e, r, s in rows:
        print(f"{s:14} {t}: {r}" + ("" if s == "PASS" else f" · kỳ vọng {e}"))
    n = sum(r[3] != "PASS" for r in rows)
    print(f"[audit] {len(rows) - n}/{len(rows)} PASS")
    if n:
        raise Stop("DATA_MISMATCH: không chạy B; vẫn được chạy test giả độc lập")


def chuan_bi(a):
    """→ (R, task, manifest hash, cfg, out)"""
    import torch
    import ah1_chay as C
    cfg, out = dict(C.CFG), Path(a.out)
    if a.fixture:
        import ah1_gia
        torch.manual_seed(0)
        R = ah1_gia.RGia()
        task, ver = ah1_gia.tac_vu(R), dict(torch=torch.__version__)
    else:
        for n in ("repo", "data", "processor", "merged"):
            if not getattr(a, n):
                raise Stop(f"thiếu --{n}")
        D.outside(out, a.repo)
        import ah1_qwen
        task = D.task(a.repo)
        R, ver = ah1_qwen.nap(a, task)
    ms = D.manifest(out, dict(ma="AH1-2812-v1", fixture=bool(a.fixture), cfg=cfg, gioi_han=GIOI_HAN, kien_truc=C.kich_thuoc(R), khoa_B=D.sig(task["B"]), vao=task["hash"],
                              code=D.code_sha(), **ver), a.resume)
    print("[cấu hình] " + json.dumps(dict(cfg=cfg, lenh=a.lenh, fixture=bool(a.fixture), device=a.device, B=len(task["B"]), manifest=ms[:12])), flush=True)
    return R, task, ms, cfg, out


def shard(a, ks):
    i, n = (int(v) for v in a.shard.split("/"))
    return ks[i::n], f"{i}of{n}"


def b1(R, task, ms, cfg, out):
    import ah1_chay as C
    q = C.probe(R, task, cfg, out, GIOI_HAN)
    q["ms"] = ms
    viet(out / "probe.json", q)


def b2(a, R, task, ms, cfg, out):
    import ah1_chay as C
    ks, t = shard(a, task["B"])
    p = out / f"b2_{t}.jsonl"
    C.do_M(R, task, ks, p, ms, cfg, D.doc_nk([p] if p.exists() else [], ms, True))


def b_chon(task, ms, out):
    import ah1_sum as S
    r = D.doc_nk(out.glob("b2_*.jsonl"), ms)
    if set(r) != set(task["B"]):
        raise Stop(f"INCOMPLETE: B2 có {len(r)}/{len(task['B'])} khoá")
    if list(out.glob("b3_*.jsonl")):
        raise Stop("đã có B3; không chốt lại W")
    W = S.ngoai_fold({k: v["M"] for k, v in r.items()}, task["fold"])
    viet(out / "W.json", dict(ms=ms, fold=W))
    for f, v in W.items():
        print(f"[W] fold {f}: chọn trên {v['n_chon']} khoá ({v['hash_khoa_chon'][:12]}) · nguồn " + " ".join(map(str, v["W"])), flush=True)


def doc_W(out, ms):
    p = out / "W.json"
    if not p.exists():
        raise Stop("INCOMPLETE: chưa chốt W")
    w = json.loads(p.read_text(encoding="utf-8"))
    if w["ms"] != ms:
        raise Stop("INVALID: W thuộc manifest khác")
    return {int(f): v for f, v in w["fold"].items()}


def doc_probe(out, ms):
    p = out / "probe.json"
    if not p.exists():
        raise Stop("INCOMPLETE: chưa có probe.json")
    q = json.loads(p.read_text(encoding="utf-8"))
    if q.get("ms") != ms:
        raise Stop("INVALID: probe thuộc manifest khác")
    return q


def b3(a, R, task, ms, cfg, out):
    import ah1_chay as C
    Wf, q = doc_W(out, ms), doc_probe(out, ms)
    trung = all(r["J_grad_lech"] == 0 for r in q["khoa"])
    J = {k: v["J"] for k, v in D.doc_nk(out.glob("b2_*.jsonl"), ms).items()} if trung else None
    print(f"[B3] J_OFF {'dùng lại từ B2 (probe trùng tuyệt đối)' if trung else 'đo lại'}", flush=True)
    ks, t = shard(a, task["B"])
    p = out / f"b3_{t}.jsonl"
    C.replay(R, task, ks, {f: v["W"] for f, v in Wf.items()}, J, p, ms, cfg, D.doc_nk([p] if p.exists() else [], ms, True))


def a_b(a):
    co = dict(probe="approved_b1", measure="approved_b2", replay="approved_b3")[a.lenh]
    if a.fixture:
        if a.lenh != "probe":
            raise Stop("--fixture chỉ đi với probe và summarize")
    elif not getattr(a, co):
        raise Stop(f"CHƯA DUYỆT: nạp nền thật cần người dùng duyệt rồi mới thêm --{co.replace('_', '-')}")
    x = chuan_bi(a)
    if a.lenh == "probe":
        b1(*x)
    if a.lenh == "measure" or a.fixture:
        b2(a, *x)
    if a.fixture:
        b_chon(x[1], x[2], x[4])
    if a.lenh == "replay" or a.fixture:
        b3(a, *x)
    print("[xong] dừng ở đây", flush=True)


def mo_run(a):
    out = Path(a.run)
    m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    if m["fixture"] != bool(a.fixture):
        raise Stop("INVALID: nhầm dữ liệu giả với dữ liệu thật")
    if a.fixture:
        import ah1_gia
        return out, m, ah1_gia.tac_vu(ah1_gia.RGia())
    D.outside(out, a.repo)
    return out, m, D.task(a.repo)


def a_select(a):
    out, m, task = mo_run(a)
    b_chon(task, D.sha_file(out / "manifest.json"), out)


def a_sum(a):
    import ah1_sum as S
    out, m, task = mo_run(a)
    ms = D.sha_file(out / "manifest.json")
    q = doc_probe(out, ms)
    o = S.tong_ket(D.doc_nk(out.glob("b2_*.jsonl"), ms), doc_W(out, ms), D.doc_nk(out.glob("b3_*.jsonl"), ms), task, m["cfg"]["lam"], m["kien_truc"]["query_heads"], q["sigma_J"], a.boot)
    viet(out / "tong_ket.json", o)
    print("DỮ LIỆU GIẢ: chỉ kiểm đường ống, không nói gì về Qwen" if a.fixture else "TRAIN-v3, W chọn ngoài fold, tiền tố chuẩn; đơn vị nat/token, KHÔNG phải độ chính xác hay định vị")
    S.in_ra(o)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lenh", nargs="?", choices=["audit", "selftest", "probe", "measure", "select", "replay", "summarize"])
    for n in ("repo", "out", "run", "data", "processor", "merged", "merged-sha", "adapter"):
        p.add_argument(f"--{n}")
    p.add_argument("--device", default="cpu")
    p.add_argument("--shard", default="0/1")
    p.add_argument("--phan", default="0/1")
    p.add_argument("--boot", type=int, default=10000)
    for n in ("fixture", "resume", "approved-b1", "approved-b2", "approved-b3"):
        p.add_argument(f"--{n}", action="store_true")
    a = p.parse_args()
    if a.lenh is None:
        return p.print_help()
    if a.lenh == "selftest":
        import ah1_test
        return ah1_test.main(a.repo, a.phan)
    can = dict(audit=("repo", "out"), select=("run",), summarize=("run",)).get(a.lenh, ("out",)) + (("repo",) if a.lenh in ("select", "summarize") and not a.fixture else ())
    for n in can:
        if not getattr(a, n):
            raise Stop(f"thiếu --{n}")
    {"audit": a_audit, "select": a_select, "summarize": a_sum}.get(a.lenh, a_b)(a)


if __name__ == "__main__":
    main()
````

### ah1_data.py

````python
# -*- coding: utf-8 -*-
"""AH1 · dữ liệu, chia fold, audit §2, đọc/ghi nhật ký. Chỉ thư viện chuẩn; cài lại độc lập với reference_ah1.py.

Chỉ mở hai tệp của REPO: train_v3.jsonl và trace_greedy.jsonl. Loại thao tác chỉ dùng để chia nhóm báo cáo."""
import hashlib, json
from collections import Counter
from pathlib import Path

TRAIN, TRACE = "runs/sa_spice_v3/split/train_v3.jsonl", "runs/rw1/probe_v1/trace_greedy.jsonl"
SHA = {TRAIN: "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
       TRACE: "52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5"}
KHOA = dict(T="87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f",
            B="d212394191e5ed53b6827527fe5c2ea12075ad733f225479d3ad1b44481448fa",
            touch="e9a77db25c097e7698ac928562aa2dd54f02203e0f5e620cd4a5d7dd1f1b249c",
            other="8bdfa94cd51072d61b3e922e2c496f52ce828e44167d01e0d0b85007fe50c446")
WANT = dict(T=(1000, 369, [174, 216, 233, 202, 175]), B=(999, 368, [174, 216, 233, 202, 174]),
            touch=(621, 262, [105, 142, 136, 134, 104]), other=(378, 216, [69, 74, 97, 68, 70]))
CHON = [825, 783, 766, 797, 825]
LOAI = dict(click=616, long_press=6, scroll=135, input_text=49, open_app=85, navigate_back=39, wait=70)
LOI_CU, SEED, NFOLD = (638, 0), 101, 5


class Stop(SystemExit):
    """Dừng có lý do."""


def outside(path, repo):
    """Đường ghi phải nằm ngoài REPO (sau khi giải liên kết)."""
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


def sig(keys):
    h = hashlib.sha256()
    for a, b in sorted(keys):
        h.update(b"%d:%d\n" % (a, b))
    return h.hexdigest()


def fold_of(packages):
    """package → fold: sắp theo SHA-256('101:<package>'), lấy thứ hạng mod 5."""
    o = sorted((hashlib.sha256(f"{SEED}:{p}".encode()).hexdigest(), p) for p in set(packages))
    return {p: i % NFOLD for i, (_, p) in enumerate(o)}


def read(path):
    """(bản ghi theo khoá, SHA-256 theo byte). Trùng khoá thì dừng."""
    raw = Path(path).read_bytes()
    out = {}
    for ln in raw.splitlines():
        r = json.loads(ln)
        k = r["episode_id"], r["step_id"]
        if k in out:
            raise Stop(f"DATA_MISMATCH: trùng khoá {k}")
        out[k] = r
    return out, hashlib.sha256(raw).hexdigest()


def load(repo, train=None, trace=None):
    T, h1 = read(train or Path(repo) / TRAIN)
    G, h2 = read(trace or Path(repo) / TRACE)
    if set(T) != set(G):
        raise Stop(f"DATA_MISMATCH: hai tệp lệch {len(set(T) ^ set(G))} khoá")
    pkg = {k: r["package"] for k, r in T.items()}
    fo = fold_of(pkg.values())                                        # chia trên đủ package TRƯỚC khi bỏ khoá lỗi
    fold = {k: fo[p] for k, p in pkg.items()}
    hong = {k for k, r in G.items() if r.get("hong") is not None}
    cham = {k for k, r in T.items() if r["action"]["action_type"] in ("click", "long_press")}
    tap = dict(T=set(T), B=set(T) - hong, touch=cham - hong, other=set(T) - cham - hong)
    return dict(T=T, G=G, pkg=pkg, fold=fold, hong=hong, tap=tap, hash={TRAIN: h1, TRACE: h2})


def audit(x):
    """[(tên, kỳ vọng, thực, PASS|DATA_MISMATCH)]"""
    row = lambda t, e, a: (t, e, a, "PASS" if e == a else "DATA_MISMATCH")
    T, fold, pkg, tap = x["T"], x["fold"], x["pkg"], x["tap"]
    dem = lambda ks: [sum(fold[k] == f for k in ks) for f in range(NFOLD)]
    o = [row(f"SHA-256 {Path(p).name}", SHA[p], x["hash"][p]) for p in SHA]
    for n, ks in tap.items():
        o.append(row(f"{n}: số bước, package, fold", WANT[n], (len(ks), len({pkg[k] for k in ks}), dem(ks))))
        o.append(row(f"{n}: hash khoá", KHOA[n], sig(ks)))
    b = dem(tap["B"])
    o += [row("số mẫu để chọn nguồn từng fold", CHON, [len(tap["B"]) - v for v in b]),
          row("mỗi episode một bước", 1000, len({k[0] for k in T})),
          row("trace toàn greedy", True, all(r["mode"] == "greedy" for r in x["G"].values())),
          row("khoá lỗi số có sẵn (PREEXISTING_NUMERIC_ERROR), fold", ([LOI_CU], 4), (sorted(x["hong"]), fold.get(LOI_CU))),
          row("câu chuẩn trống", 0, sum(not r["target_instruction"].strip() for r in T.values())),
          row("loại thao tác", LOAI, dict(Counter(r["action"]["action_type"] for r in T.values()))),
          row("package không nằm ở hai fold", True, all(len({fold[k] for k in T if pkg[k] == p}) == 1 for p in set(pkg.values())))]
    return o


def task(repo):
    """Tác vụ B thật. Không đưa loại thao tác, package hay toạ độ vào phần mô hình thấy."""
    x = load(repo)
    bad = [r for r in audit(x) if r[3] != "PASS"]
    if bad:
        raise Stop(f"DATA_MISMATCH: {bad[0][0]}; không chạy B")
    T, G, B = x["T"], x["G"], sorted(x["tap"]["B"])
    return dict(B=B, fold={k: x["fold"][k] for k in B}, pkg={k: x["pkg"][k] for k in B}, touch=x["tap"]["touch"], hash=x["hash"],
                view={k: dict(image=T[k]["image"], goal=T[k]["goal"], history=list(T[k].get("history") or [])) for k in B},
                gold={k: T[k]["target_instruction"].strip() for k in B}, grid={k: list(G[k]["grid"]) for k in B},
                base={k: list(G[k]["ids"]) for k in B})


# ── nhật ký jsonl, manifest ────────────────────────────────────────────────────────
def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def code_sha():
    return {p.name: sha_file(p) for p in sorted(Path(__file__).resolve().parent.glob("ah1*.py"))}


def manifest(out, m, resume):
    """Ghi manifest nếu thư mục mới; nếu đã có thì phải trùng hoàn toàn VÀ có --resume. Trả về hash."""
    p, s = Path(out) / "manifest.json", json.dumps(m, ensure_ascii=False, sort_keys=True, indent=1)
    if p.exists():
        cu = json.loads(p.read_text(encoding="utf-8"))
        moi = json.loads(s)
        if cu != moi:
            raise Stop("MANIFEST KHÁC lượt cũ ở: " + ", ".join(k for k in sorted(set(cu) | set(moi)) if cu.get(k) != moi.get(k)))
        if not resume:
            raise Stop(f"ĐÃ CÓ {p}; chạy tiếp thì thêm --resume")
    else:
        Path(out).mkdir(parents=True, exist_ok=True)
        p.write_text(s, encoding="utf-8")
    return sha_file(p)


def doc_nk(paths, ms, cat_duoi=False):
    """Đọc nhật ký; mỗi dòng phải mang đúng hash manifest. Dòng cuối bị cắt: dừng, hoặc bỏ dòng đó khi cat_duoi."""
    out = {}
    for p in sorted(paths):
        raw = Path(p).read_bytes()
        if raw and not raw.endswith(b"\n"):
            if not cat_duoi:
                raise Stop(f"INCOMPLETE: {Path(p).name} bị cắt ở dòng cuối")
            raw = raw[:raw.rfind(b"\n") + 1]
            Path(p).write_bytes(raw)
            print(f"[nhật ký] bỏ dòng cuối bị cắt của {Path(p).name}", flush=True)
        for i, ln in enumerate(raw.splitlines()):
            try:
                r = json.loads(ln)
            except ValueError:
                raise Stop(f"INVALID: {Path(p).name} dòng {i + 1} hỏng")
            k = tuple(r["k"])
            if r["ms"] != ms:
                raise Stop(f"INVALID: {Path(p).name} dòng {i + 1} thuộc manifest khác")
            if k in out:
                raise Stop(f"INVALID: trùng khoá {k} trong nhật ký")
            out[k] = r
    return out
````

### ah1_math.py

````python
# -*- coding: utf-8 -*-
"""AH1 · phép toán §3 trên tensor. Chỉ số: r đầu nhận, s đầu nguồn, i ô ảnh, t hàng can thiệp."""
import torch
from ah1_data import Stop

EPS = 1e-6
NHANH = ("OFF", "OWN", "COMMON_MATCHED")


def huu_han(ten, *xs):
    for x in xs:
        if not torch.isfinite(x).all():
            raise Stop(f"NaN/Inf ở {ten}")


def attn_rows(q, k, allow, scale):
    """q [H,R,d], k [H,K,d] (đã lặp KV theo đầu truy vấn), allow bool [R,K] → softmax [H,R,K], tối thiểu FP32."""
    q, k = (x if x.dtype == torch.float64 else x.float() for x in (q, k))
    s = (q @ k.transpose(1, 2)) * scale
    return s.masked_fill(~allow[None], float("-inf")).softmax(-1)


def nguon(a):
    """a [S,|I|]: phần ảnh của hàng cuối prompt ở từng đầu nguồn → (P chuẩn hoá theo hàng, cờ hàng thay thế).
    Hàng có tổng < 1e-6 lấy trung bình các hàng hợp lệ của cùng mẫu; không hàng nào hợp lệ ⇒ P None."""
    huu_han("attention nguồn", a)
    t = a.sum(1)
    xau = t < EPS
    if xau.all():
        return None, xau
    P = a / t.clamp_min(EPS)[:, None]
    if xau.any():
        P[xau] = P[~xau].mean(0)
    return P / P.sum(1, keepdim=True), xau


def tron(A, W, P):
    """A [t,r,i], W [r,s], P [s,i] → m [t,r], D [r,i], C [t,i], cờ hàng dùng được [t]. C tính lại ở từng t, cân theo m."""
    huu_han("attention nhận", A)
    m = A.sum(-1)
    D = W @ P
    tong = m.sum(1)
    ok = tong >= EPS
    C = (m @ D) / torch.where(ok, tong, torch.ones_like(tong))[:, None]
    return m, D, C, ok


def doi(A, W, P, nhanh, lam):
    """A' của nhánh; hàng có tổng m < 1e-6 giữ nguyên ở cả hai nhánh."""
    if nhanh == "OFF":
        return A.clone()
    m, D, C, ok = tron(A, W, P)
    X = D[None] if nhanh == "OWN" else C[:, None]
    A2 = (1 - lam) * A + lam * m[..., None] * X
    return torch.where(ok[:, None, None], A2, A)


def cong_O(A, A2, V):
    """Phần cộng vào O ngay trước o_proj: Σ_i (A' − A)[t,r,i] V[r,i,:] → [t,r,d]."""
    return torch.einsum("tri,rid->trd", A2 - A, V)


def ma_tran_M(g, V, A, P):
    """g = ∂J/∂O [t,r,d]; V [r,i,d]; A [t,r,i]; P [s,i] hoặc None → M [r,s]. J đã là trung bình câu nên không chia thêm."""
    huu_han("gradient", g)
    if P is None:
        return None
    m = A.sum(-1)
    tong = m.sum(1)
    ok = tong >= EPS
    B = torch.einsum("trd,rid->tri", g, V)
    Bg = torch.einsum("tr,tri->ti", m, B) / torch.where(ok, tong, torch.ones_like(tong))[:, None]
    H = torch.einsum("tr,tri->ri", m * ok[:, None], B - Bg[:, None])
    M = H @ P.T
    huu_han("M", M)
    return M


def d_cua(M, W):
    return (W * M).sum()


def onehot(idx, S, like=None):
    W = torch.zeros(len(idx), S, dtype=torch.float32 if like is None else like.dtype, device=None if like is None else like.device)
    W[torch.arange(len(idx)), torch.as_tensor(idx)] = 1
    return W
````

### ah1_moc.py

````python
# -*- coding: utf-8 -*-
"""AH1 · móc vào decoder Qwen2.5-VL: đọc P ở hai tầng nguồn, đọc A/V và sửa O ở một tầng nhận.

Q/K/V lấy từ chính q_proj/k_proj/v_proj của backbone (hoặc bộ nhớ đệm KV), RoPE đa chiều bằng hàm của transformers,
softmax tính lại FP32 chỉ cho hàng cần. Không đổi backend attention, không xuất ma trận L×L."""
import sys
import torch
from ah1_data import Stop
import ah1_math as T


def lm_of(model):
    return model.model.language_model


def tang(N):
    s, r = (N // 3, N // 2), 2 * N // 3
    if len({*s, r}) != 3 or max(s) >= r:
        raise Stop(f"N={N}: ba tầng không phân biệt hoặc nguồn không sớm hơn tầng nhận")
    return s, r


def xoay(at, q, k, cos, sin):
    """RoPE đa chiều bằng hàm của chính thư viện. Bản cũ (5.14) ghép ba trục trong hàm áp; bản mới (5.20) ghép sẵn trong rotary_emb."""
    md = sys.modules[type(at).__module__]
    if hasattr(md, "apply_multimodal_rotary_pos_emb"):
        return md.apply_multimodal_rotary_pos_emb(q, k, cos, sin, at.config.rope_parameters["mrope_section"])
    if cos.dim() != 3:
        raise Stop(f"dạng RoPE lạ {tuple(cos.shape)}")
    return md.apply_rotary_pos_emb(q, k, cos, sin)


class Moc:
    """Một mẫu, batch 1. L: độ dài prompt (tính cả padding trái); I: vị trí token ảnh trong chuỗi.
    nhanh None: chỉ đọc. OWN/COMMON_MATCHED: sửa mọi hàng ≥ L; hàng L−1 (dự đoán y₁) và hàng prompt không đổi."""

    def __init__(self, model, I, L, nhanh=None, W=None, lam=0., grad=False, rung=None, kiem=False, cho_am=False):
        if lam < 0 and not cho_am:
            raise Stop("λ âm chỉ dùng trong kiểm thử")
        if nhanh not in (None, *T.NHANH):
            raise Stop(f"nhánh lạ {nhanh}")
        self.lm, self.I, self.L = lm_of(model), I, L
        self.src, self.rec = tang(len(self.lm.layers))
        self.nhanh, self.W, self.lam, self.grad, self.rung, self.kiem = nhanh, W, lam, grad, rung, kiem
        self.h, self.tam = [], {}
        self.xoa()

    def xoa(self):
        self.a_src, self.P, self.xau, self.co_P = {}, None, None, False
        self.A, self.V, self.leaf, self.n_sua, self.n_bo, self.lech_O, self.khac = None, None, None, 0, 0, {}, []

    def __enter__(self):
        try:
            return self.gan()
        except BaseException:                                         # lỗi giữa chừng khi gắn thì __exit__ không được gọi
            self.__exit__()
            raise

    def gan(self):
        for i in (*self.src, self.rec):
            at = self.lm.layers[i].self_attn
            if at.sliding_window is not None:
                raise Stop(f"tầng {i} dùng cửa sổ trượt: phần hỗ trợ của ba tầng có thể khác nhau")
            self.h.append(at.register_forward_pre_hook(lambda m, a, kw, i=i: self.tam.__setitem__(i, {"kw": kw}), with_kwargs=True))
            for n in ("q_proj", "k_proj", "v_proj"):
                self.h.append(getattr(at, n).register_forward_hook(lambda m, a, o, i=i, n=n: self.tam[i].__setitem__(n, o.detach())))
            self.h.append(at.o_proj.register_forward_pre_hook(lambda m, a, i=i: self.o(i, a[0])))
        return self

    def __exit__(self, *_):
        for h in self.h:
            h.remove()
        self.h, self.tam = [], {}

    def hang(self, i, x, chon):
        """Hàng attention tuyệt đối thoả `chon` ở tầng i → (chỉ số trong khúc, a [H,R,K], V [H,K,d])."""
        at, t = self.lm.layers[i].self_attn, self.tam.pop(i)
        if x.shape[0] != 1:
            raise Stop("chỉ hỗ trợ batch 1")
        kw, n, hd = t["kw"], x.shape[1], at.head_dim
        nho, mask = kw.get("past_key_values"), kw.get("attention_mask")
        tach = lambda z: z.view(1, n, -1, hd).transpose(1, 2)
        with torch.no_grad():
            q, k = xoay(at, tach(t["q_proj"]), tach(t["k_proj"]), *kw["position_embeddings"])
            v = tach(t["v_proj"])
            if nho is not None:                                       # o_proj chạy sau khi bộ nhớ đệm đã nhận khúc này
                k, v = nho.layers[i].keys, nho.layers[i].values
            K = k.shape[2]
            off = K - n
            if off == 0 and i == self.src[0]:
                self.xoa()                                            # prefill mới ⇒ bỏ P của ảnh trước
            r = [j for j in range(n) if chon(off + j)]
            if not r:
                return r, None, None
            cot = torch.arange(K, device=x.device)
            if mask is None:
                allow = cot[None] <= torch.tensor([off + j for j in r], device=x.device)[:, None]
            elif torch.is_tensor(mask) and mask.dim() == 4:
                mk = mask[0, 0, r, :K]
                allow = mk if mk.dtype == torch.bool else mk == 0
            else:
                raise Stop(f"mặt nạ attention dạng lạ ở tầng {i}")
            if not allow[:, self.I].all():
                raise Stop(f"tầng {i}: có ô ảnh bị che")
            k, v = (z[0].repeat_interleave(at.num_key_value_groups, 0) for z in (k, v))
            a = T.attn_rows(q[0][:, r], k, allow, at.scaling)
            T.huu_han(f"attention tầng {i}", a)
            v = v if v.dtype == torch.float64 else v.float()
            if self.kiem:
                O = x[0, r].view(len(r), -1, hd).to(v.dtype)
                e = (torch.einsum("hrk,hkd->rhd", a, v) - O).norm(dim=-1) / O.norm(dim=-1).clamp_min(1e-12)
                self.lech_O[i] = max(self.lech_O.get(i, 0.), float(e.max()))
            return r, a, v

    def o(self, i, x):
        if i != self.rec:
            r, a, _ = self.hang(i, x, lambda j: j == self.L - 1)
            if r:
                self.a_src[i] = a[:, 0, self.I]
            return None
        r, a, v = self.hang(i, x, lambda j: j >= self.L)
        if not self.co_P:
            if set(self.a_src) != set(self.src):
                raise Stop("chưa đọc đủ hai tầng nguồn trước tầng nhận")
            self.P, self.xau = T.nguon(torch.cat([self.a_src[s] for s in self.src]))
            self.co_P = True
        if r:
            self.A, self.V = a[:, :, self.I].transpose(0, 1), v[:, self.I]
        if self.grad:
            self.leaf = x.detach().requires_grad_(True)
            return (self.leaf,)
        if self.rung is not None and r:                               # nhiễu ±1 ulp FP16 vào O, chỉ để đo sai số làm tròn
            g = torch.Generator().manual_seed(self.rung)
            e = torch.randint(0, 2, (len(r), x.shape[2]), generator=g).to(x.device).float() * 2 - 1
            x = x.clone()
            x[0, r] = (x[0, r].float() * (1 + e * 2 ** -10)).to(x.dtype)
            return (x,)
        if self.nhanh in (None, "OFF") or not r or self.P is None:
            return None
        A2 = T.doi(self.A, self.W, self.P, self.nhanh, self.lam)
        _, D, C, ok = T.tron(self.A, self.W, self.P)
        self.n_sua += len(r)
        self.n_bo += int((~ok).sum())
        m = self.A.sum(-1)
        self.khac.append(float((m[..., None] * (D[None] - C[:, None]).abs()).sum() / 2 / m.sum().clamp_min(T.EPS)))
        dO = T.cong_O(self.A, A2, self.V)
        T.huu_han("phần cộng vào O", dO)
        x = x.clone()
        x[0, r] = x[0, r] + dO.reshape(len(r), -1).to(x.dtype)
        return (x,)
````

### ah1_chay.py

````python
# -*- coding: utf-8 -*-
"""AH1 · probe B1, đo M (B2), replay (B3). Dùng chung cho Qwen thật và mô hình giả; không optimizer, không cập nhật tham số."""
import contextlib, json, math, time
from pathlib import Path
import torch
from ah1_data import Stop
import ah1_math as T
from ah1_moc import Moc, lm_of, tang

CFG = dict(lam=.05, he_so=1024, he_so_2=8192, lam_probe=[.0125, .025, .05], rung=[1, 2, 3, 4])


class Mau:
    """Một khoá: đầu vào teacher = prompt + y₁…y_{T−1}."""

    def __init__(self, R, k):
        self.R, self.k, self.ids = R, k, R.gold_ids(k)
        c = self.ctx = R.prompt(k)
        ip = c["input_ids"]
        am = c.get("attention_mask")
        if ip.shape[0] != 1 or (am is not None and not am[0, -1]):
            raise Stop("cần batch 1, không padding phải")
        self.L, self.I = ip.shape[1], (ip[0] == R.img_id).nonzero()[:, 0]
        g = c["image_grid_thw"]
        if len(g) != 1 or len(self.I) != int(g[0].prod()) // R.merge ** 2:
            raise Stop(f"{k}: số token ảnh {len(self.I)} ≠ lưới {g.tolist()}")
        self.grid = g[0].tolist()
        if len(self.ids) < 2:
            raise Stop(f"{k}: câu chuẩn trống")

    def moc(self, **kw):
        return Moc(self.R.model, self.I, self.L, **kw)

    def logits(self, moc=None, n=None):
        """Logits thô tại n vị trí dự đoán y₁…y_n (mặc định cả câu). Không dùng bộ nhớ đệm, không repetition penalty."""
        n = n or len(self.ids)
        x = dict(self.ctx)
        if n > 1:
            add = torch.tensor([self.ids[:n - 1]], device=x["input_ids"].device)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for a, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                if a in x:
                    x[a] = torch.cat([x[a], torch.full_like(x[a][:, :1], v).expand(-1, n - 1)], 1)
        with torch.set_grad_enabled(moc is not None and moc.grad), (moc or contextlib.nullcontext()):
            lg = self.R.model(**x, logits_to_keep=n, use_cache=False).logits[0]
        if lg.shape[0] != n:
            raise Stop("LỆCH VỊ TRÍ logits")
        return lg

    def lp(self, lg):
        y = torch.tensor(self.ids, device=lg.device)
        v = (lg if lg.dtype == torch.float64 else lg.float()).log_softmax(-1).gather(1, y[:, None])[:, 0]
        T.huu_han("log-prob", v)
        return v

    def J(self, **kw):
        """(J, log-prob từng token, móc) của một lượt không gradient."""
        mo = self.moc(**kw)
        v = self.lp(self.logits(mo))
        return float(v.double().mean()), v, mo

    def grad(self, he_so):
        """OFF kèm M [r,s]. Gradient theo đúng leaf đã dùng trong forward; J nhân he_so rồi chia lại một lần."""
        mo = self.moc(grad=True, kiem=True)
        v = self.lp(self.logits(mo))
        g, = torch.autograd.grad(v.mean() * he_so, mo.leaf)
        if any(p.grad is not None or p.requires_grad for p in self.R.model.parameters()):
            raise Stop("tham số nền có gradient")
        r = g[0, self.L:]
        r = (r if r.dtype == torch.float64 else r.float()) / he_so
        g = r.view(r.shape[0], mo.A.shape[1], -1)
        return float(v.detach().double().mean()), v.detach(), T.ma_tran_M(g, mo.V, mo.A, mo.P), mo, g


def cuda_cho(R):
    if R.model.device.type == "cuda":
        torch.cuda.synchronize()
    return time.time()


def kich_thuoc(R):
    c = lm_of(R.model).config
    s, r = tang(c.num_hidden_layers)
    return dict(N=c.num_hidden_layers, tang_nguon=list(s), tang_nhan=r, query_heads=c.num_attention_heads, kv_heads=c.num_key_value_heads,
                head_dim=c.hidden_size // c.num_attention_heads, backend=c._attn_implementation, S=2 * c.num_attention_heads)


def ghi(f, r):
    f.write(json.dumps(r, ensure_ascii=False) + "\n")
    f.flush()


def do_M(R, task, ks, path, ms, cfg, xong=()):
    """B2: mỗi khoá một lượt forward + gradient. NaN/Inf hay lệch lưới: dừng ngay, không ghi số thay thế."""
    t0, n = time.time(), 0
    with open(path, "a", encoding="utf-8") as f:
        for k in ks:
            if k in xong:
                continue
            a = cuda_cho(R)
            u = Mau(R, k)
            if u.grid != task["grid"][k]:
                raise Stop(f"INCOMPLETE: lưới lệch ở {k}")
            J, v, M, mo, g = u.grad(cfg["he_so"])
            b = cuda_cho(R)
            m, S = mo.A.sum(-1), 2 * mo.A.shape[1]
            P = mo.P
            r = dict(k=list(k), ms=ms, T=len(u.ids), L=u.L, nI=len(u.I), J=J, lp=v.double().tolist(),
                     M=(torch.zeros(mo.A.shape[1], S) if M is None else M).double().tolist(), khong_nguon=M is None,
                     nguon_thay=int(mo.xau.sum()), hang_bo=int((m.sum(1) < T.EPS).sum()), m_q=torch.quantile(m.flatten().float(), torch.tensor([0., .25, .5, .75, 1.], device=m.device)).tolist(),
                     P_tv=None if P is None else float((P - P.mean(0)).abs().sum(1).mean() / 2), lech_O=max(mo.lech_O.values()),
                     cot=None if M is None else float(M.sum(0).abs().max()), g_max=float(g.abs().max()), giay=b - a)
            if M is not None and not float(g.abs().max()) > 0:
                raise Stop(f"INCOMPLETE: gradient bằng 0 ở {k}")
            ghi(f, r)
            n += 1
            if n % 25 == 0 or time.time() - t0 > 120 * (1 + n // 25):
                print(f"[B2] {n + len(xong)}/{len(ks)} · {(time.time() - t0) / n:.2f} s/khoá", flush=True)
    return n


def replay(R, task, ks, Wf, J_off, path, ms, cfg, xong=()):
    """B3: OWN và COMMON_MATCHED ở cùng tiền tố chuẩn với W của fold giữ lại chính khoá đó.
    J_off: J của OFF từ B2, hoặc None để đo lại OFF (khi probe thấy lượt có gradient lệch lượt thường)."""
    t0, n = time.time(), 0
    dt = next(R.model.parameters()).dtype
    dt = torch.float64 if dt == torch.float64 else torch.float32
    with open(path, "a", encoding="utf-8") as f:
        for k in ks:
            if k in xong:
                continue
            u = Mau(R, k)
            r = dict(k=list(k), ms=ms, J=dict(OFF=u.J()[0] if J_off is None else J_off[k]), lp={})
            W = T.onehot(Wf[task["fold"][k]], kich_thuoc(R)["S"]).to(R.model.device, dt)
            for a in T.NHANH[1:]:
                J, v, mo = u.J(nhanh=a, W=W, lam=cfg["lam"])
                if mo.P is not None and mo.n_sua != len(u.ids) - 1:
                    raise Stop(f"INVALID: móc sửa {mo.n_sua} hàng, cần {len(u.ids) - 1}")
                r["J"][a], r["lp"][a], r["khac"] = J, v.double().tolist(), max(mo.khac, default=0.)
            ghi(f, r)
            n += 1
            if n % 50 == 0:
                print(f"[B3] {n + len(xong)}/{len(ks)} · {(time.time() - t0) / n:.2f} s/khoá", flush=True)
    return n


def khoa_probe(R, task):
    """8 khoá đầu của B theo thứ tự số + khoá có prompt đã xử lý cộng đáp án dài nhất (hoà: khoá nhỏ nhất)."""
    B = sorted(task["B"])
    nang = max(B, key=lambda k: (R.do_dai(k), [-v for v in k]))
    return B[:8] + ([nang] if nang not in B[:8] else [])


def probe(R, task, cfg, out, gioi_han):
    """B1. gioi_han: ngưỡng dừng kỹ thuật, đặt trước khi chạy. Không chọn λ hay W từ đây để dùng cho B2/B3."""
    kt = kich_thuoc(R)
    print("[kiến trúc] " + json.dumps(kt), flush=True)
    H, S = kt["query_heads"], kt["S"]
    dev, fl = R.model.device, torch.float64 if next(R.model.parameters()).dtype == torch.float64 else torch.float32
    Wc = T.onehot([r * 5 % S for r in range(H)], S).to(dev, fl)       # W cố định, định trước, không nhìn số
    ra = []
    for k in khoa_probe(R, task):
        gi, u = {}, Mau(R, k)
        def do(ten, fn):
            a = cuda_cho(R)
            x = fn()
            gi.setdefault(ten, []).append(cuda_cho(R) - a)
            return x
        if u.grid != task["grid"][k]:
            raise Stop(f"LƯỚI LỆCH {k}: {u.grid}")
        g0 = do("sinh", lambda: R.sinh(u.ctx))
        mo = u.moc(nhanh="OWN", W=Wc, lam=0.)
        with mo:
            g1 = do("sinh_moc", lambda: R.sinh(u.ctx))
        if not g0 == g1 == task["base"][k]:
            raise Stop(f"SAI NỀN {k}: không móc=trace {g0 == task['base'][k]}, móc λ=0=trace {g1 == task['base'][k]}")
        if mo.P is not None and mo.n_sua != len(g1) - 1:
            raise Stop(f"MÓC KHÔNG TÁC DỤNG {k}: {mo.n_sua} hàng, cần {len(g1) - 1}")
        l0, l1 = do("forward", lambda: u.logits()), do("forward", lambda: u.logits())
        l2 = u.logits(u.moc(nhanh="OWN", W=Wc, lam=0.))
        if not torch.equal(l0, l2):
            raise Stop(f"λ=0 LÀM ĐỔI LOGIT {k}: {float((l0 - l2).abs().max()):.3g}")
        J0 = float(u.lp(l0).double().mean())
        tt = 0.
        for n in sorted({1, (len(u.ids) + 1) // 2, len(u.ids)}):
            tt = max(tt, float((u.logits(n=n)[-1].float() - l0[n - 1].float()).abs().max()))
        J, _, M, mo, g = do("grad", lambda: u.grad(cfg["he_so"]))
        _, _, M2, _, _ = u.grad(cfg["he_so_2"])
        if M is None:
            raise Stop(f"{k}: không nguồn nào hợp lệ")
        r = dict(k=list(k), T=len(u.ids), L=u.L, nI=len(u.I), luoi=u.grid, J_OFF=J0, lap_lai=float((l0 - l1).abs().max()), tien_to=tt,
                 J_grad_lech=abs(J - J0), lech_O=mo.lech_O, he_so_lech=float((M - M2).norm() / M.norm()), cot=float(M.sum(0).abs().max() / M.abs().max()),
                 g=[float(g.abs().max()), float((g == 0).double().mean())], nguon_thay=int(mo.xau.sum()), hang_bo=int((mo.A.sum((1, 2)) < T.EPS).sum()),
                 m_q=torch.quantile(mo.A.sum(-1).flatten().float(), torch.tensor([0., .25, .5, .75, 1.], device=dev)).tolist(),
                 P_tv=float((mo.P - mo.P.mean(0)).abs().sum(1).mean() / 2))
        Jr = [u.J(rung=s)[0] - J0 for s in cfg["rung"]]
        r["rung"] = math.sqrt(sum(v * v for v in Jr) / len(Jr))        # nhiễu làm tròn 1 ulp ở O, đơn vị nat/token
        Wm = T.onehot(M.argmax(1).tolist(), S).to(dev, fl)             # chọn trên chính khoá này: CHỈ để đối chiếu số học
        r["sai_phan"] = {}
        for ten, W in (("W cố định", Wc), ("W khớp M của khoá (chỉ kiểm số)", Wm)):
            d = float(T.d_cua(M, W))
            o = dict(d=d)
            for lam in cfg["lam_probe"]:
                a, b = (do("forward_moc", lambda: u.J(nhanh=x, W=W, lam=lam))[0] for x in T.NHANH[1:])
                o[str(lam)] = dict(OWN_COMMON=a - b, bac_mot=lam * d, OWN_OFF=a - J0)
            r["sai_phan"][ten] = o
        r["giay"] = {a: min(b) for a, b in gi.items()}
        ra.append(r)
        s = r["sai_phan"]["W khớp M của khoá (chỉ kiểm số)"][str(cfg["lam"])]
        print(f"  {k} lưới {u.grid} L={u.L} T={len(u.ids)} · ID = móc λ=0 = trace · lặp {r['lap_lai']:.2g} · tiền tố {tt:.2g} · O lệch {max(mo.lech_O.values()):.2g} · "
              f"M hai hệ số lệch {r['he_so_lech']:.2g} · cột {r['cot']:.2g} · rung {r['rung']:.2g} · OWN−COMMON {s['OWN_COMMON']:+.3g} (bậc một {s['bac_mot']:+.3g}) · "
              + " ".join(f"{a} {b:.2f}s" for a, b in r["giay"].items()), flush=True)
        for ten, v in (("lap_lai", r["lap_lai"]), ("tien_to", tt), ("lech_O", max(mo.lech_O.values())), ("he_so_lech", r["he_so_lech"]), ("cot", r["cot"])):
            if not v <= gioi_han[ten]:
                raise Stop(f"PROBE DỪNG tại {k}: {ten} = {v:.3g} > {gioi_han[ten]}")
    sig = math.sqrt(sum(r["rung"] ** 2 for r in ra) / len(ra))
    ch = sorted(abs(r["sai_phan"]["W khớp M của khoá (chỉ kiểm số)"][str(cfg["lam"])]["OWN_COMMON"]) for r in ra)
    med = ch[len(ch) // 2]
    q = dict(kien_truc=kt, gioi_han=gioi_han, khoa=ra, sigma_J=sig, ket_luan="PROBE_OK" if med > 2 * math.sqrt(2) * sig else "NUMERICALLY_UNRESOLVED",
             vram_GiB=torch.cuda.max_memory_allocated() / 2 ** 30 if dev.type == "cuda" else None)
    (Path(out) / "probe.json").write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(task["B"])
    tb = lambda x: sum(r["giay"][x] for r in ra) / len(ra)
    print(f"[probe] {q['ket_luan']} · σ_J {sig:.3g} · |OWN−COMMON| trung vị {med:.3g} · đỉnh VRAM {q['vram_GiB']} GiB · ước tính B2 {n * tb('grad') / 3600:.2f} h, "
          f"B3 {n * 2 * tb('forward_moc') / 3600:.2f} h trên một GPU (chưa tính nạp ảnh)", flush=True)
    return q
````

### ah1_sum.py

````python
# -*- coding: utf-8 -*-
"""AH1 · chọn W ngoài fold, hoán vị, KTC và quy tắc đọc §5. Chỉ thư viện chuẩn, không gọi mô hình."""
import math, random
from ah1_data import NFOLD, Stop, sig


def tb(v):
    return math.fsum(v) / len(v)


def chon(Ms):
    """Trung bình theo bước rồi argmax từng hàng, hoà lấy chỉ số nhỏ nhất → danh sách nguồn theo đầu nhận."""
    R, S, W = len(Ms[0]), len(Ms[0][0]), []
    for r in range(R):
        c = [sum(col) for col in zip(*(M[r] for M in Ms))]
        W.append(c.index(max(c)))
    return W


def d_cua(M, W):
    return math.fsum(M[r][s] for r, s in enumerate(W))


def ngoai_fold(M, fold):
    """M[khoá], fold[khoá] → W từng fold chỉ từ bốn fold còn lại, kèm hash danh sách khoá đã dùng để chọn."""
    o = {}
    for f in range(NFOLD):
        ks = sorted(k for k in M if fold[k] != f)
        W = chon([M[k] for k in ks])
        o[f] = dict(W=W, n_chon=len(ks), hash_khoa_chon=sig(ks), d_trong_tap_chon=tb([d_cua(M[k], W) for k in ks]))
    return o


def hoan_vi(M, fold, Wf, H, n=100, seed=2812):
    """n trung bình ngoài fold khi hoán vị cột nguồn trong từng tầng (H đầu mỗi tầng), một hoán vị chung cho mọi hàng."""
    tong = [[] for _ in range(n)]
    for f in range(NFOLD):
        ks = [k for k in sorted(M) if fold[k] == f]
        R = len(Wf[f])
        cong = [[math.fsum(M[k][r][s] for k in ks) for s in range(2 * H)] for r in range(R)]
        for j in range(n):
            rng, p = random.Random(seed + 1000 * f + j), []
            for t in range(2):
                q = list(range(H))
                rng.shuffle(q)
                p += [t * H + v for v in q]
            tong[j].append(math.fsum(cong[r][p[s]] for r, s in enumerate(Wf[f])))
    return [math.fsum(v) / len(M) for v in tong]


def quant(v, q):
    v = sorted(v)
    i = q * (len(v) - 1)
    a = int(i)
    return v[a] + (v[min(a + 1, len(v) - 1)] - v[a]) * (i - a)


def ktc(X, ks, pkg, B=10000, seed=2812):
    """X {tên: {khoá: chênh}}; rút package có hoàn lại, cộng bước rồi chia tổng số bước được rút. Cùng lượt rút cho mọi đại lượng."""
    cum = {}
    for k in sorted(ks):
        cum.setdefault(pkg[k], []).append(k)
    c = [(len(v), *(math.fsum(X[t][k] for k in v) for t in X)) for _, v in sorted(cum.items())]
    rng, o = random.Random(seed), [[] for _ in X]
    for _ in range(B):
        cot = list(zip(*rng.choices(c, k=len(c))))
        n = sum(cot[0])
        for i, v in enumerate(o):
            v.append(sum(cot[i + 1]) / n)
    return {t: (quant(v, .025), quant(v, .975)) for t, v in zip(X, o)}, len(c)


def nhom(X, ks, pkg, B):
    kt, npk = ktc(X, ks, pkg, B)
    o = dict(n=len(ks), package=npk)
    for t in X:
        v = [X[t][k] for k in ks]
        o[t] = dict(tb=tb(v), ktc=kt[t], trung_vi=quant(v, .5), tang=sum(a > 0 for a in v), giam=sum(a < 0 for a in v), bang=sum(a == 0 for a in v))
    return o


def doc(ghep, nen, d, lo_ghep, lo_nen, p95, bo_fold, nhieu):
    """Quy tắc §5 → (nhãn, lý do). nhieu: ngưỡng nhiễu số của một trung bình chênh. Thứ tự: âm rõ → lẫn nhiễu → điều kiện phụ."""
    v = (("Δghép", ghep), ("Δnền", nen))
    am = [n for n, x in v if x < -nhieu]
    if am:
        return "NO_PILOT_SIGNAL", ["không dương: " + ", ".join(am)]
    lan = [n for n, x in v if not x > nhieu]
    if lan:
        return "NUMERICALLY_UNRESOLVED", ["không tách khỏi nhiễu số: " + ", ".join(lan)]
    ly = [t for t, x in (("tín hiệu dựa vào một fold", min(bo_fold) <= 0), ("trái dấu với bậc một", d <= 0), ("không vượt phân vị 95% của hoán vị", d <= p95),
                         ("KTC Δghép phủ 0", lo_ghep <= 0), ("KTC Δnền phủ 0", lo_nen <= 0)) if x]
    return ("INCONCLUSIVE", ly) if ly else ("REVIEW_ONLY", ["mọi quy ước ưu tiên thảo luận đều đạt; không phải kiểm định xác nhận"])


def tong_ket(B2, Wf, B3, task, lam, H, sigma, B=10000):
    ks = sorted(task["B"])
    for ten, o in (("B2", B2), ("B3", B3)):
        if set(o) != set(ks):
            raise Stop(f"INCOMPLETE: {ten} có {len(set(o) & set(ks))}/{len(ks)} khoá")
    M, fold, pkg = {k: B2[k]["M"] for k in ks}, task["fold"], task["pkg"]
    lai = ngoai_fold(M, fold)
    if any(lai[f]["W"] != Wf[f]["W"] or lai[f]["hash_khoa_chon"] != Wf[f]["hash_khoa_chon"] for f in lai):
        raise Stop("INVALID: W đã lưu không tái lập được từ B2")
    J = {k: B3[k]["J"] for k in ks}
    lech_off = max(abs(J[k]["OFF"] - B2[k]["J"]) for k in ks)
    if lech_off > 1e-2:
        raise Stop(f"INVALID: J_OFF của B3 lệch B2 {lech_off:.3g}")
    d = {k: d_cua(M[k], Wf[fold[k]]["W"]) for k in ks}
    X = {"Δghép": {k: J[k]["OWN"] - J[k]["COMMON_MATCHED"] for k in ks}, "Δnền": {k: J[k]["OWN"] - J[k]["OFF"] for k in ks},
         "Δchung": {k: J[k]["COMMON_MATCHED"] - J[k]["OFF"] for k in ks}, "Δdự đoán bậc một": {k: lam * d[k] for k in ks}}
    cham = [k for k in ks if k in task["touch"]]
    nh = {"cả tập B": ks, "chạm": cham, "không chạm": [k for k in ks if k not in task["touch"]], **{f"fold {f}": [k for k in ks if fold[k] == f] for f in range(NFOLD)}}
    o = dict(nhom={n: nhom(X, v, pkg, B) for n, v in nh.items() if v})
    hv, that = hoan_vi(M, fold, {f: Wf[f]["W"] for f in Wf}, H), tb(list(d.values()))
    bo = [tb([X["Δghép"][k] for k in ks if fold[k] != f]) for f in range(NFOLD)]
    a = o["nhom"]["cả tập B"]
    nhieu = 2 * math.sqrt(2) * sigma / math.sqrt(len(ks))
    dau = sum((X["Δghép"][k] > 0) == (d[k] > 0) for k in ks)
    o.update(d_ngoai_fold=that, d_trong_tap_chon=[Wf[f]["d_trong_tap_chon"] for f in range(NFOLD)], hoan_vi=dict(min=min(hv), tv=quant(hv, .5), p95=quant(hv, .95), max=max(hv), so_duoi=sum(v < that for v in hv)),
             bo_tung_fold=bo, nhieu=nhieu, sigma_J=sigma, cung_dau_bac_mot=dau, OWN_trung_COMMON=sum(B3[k]["khac"] < 1e-6 for k in ks),
             nguon_moi_fold={f: len(set(Wf[f]["W"])) for f in Wf}, token_noi_dung="CHƯA ĐO", lech_off=lech_off,
             doc_ket_qua=doc(a["Δghép"]["tb"], a["Δnền"]["tb"], that, a["Δghép"]["ktc"][0], a["Δnền"]["ktc"][0], quant(hv, .95), bo, nhieu))
    return o


def in_ra(o):
    g = lambda x: f"{x:+.3e}"
    for n, v in o["nhom"].items():
        print(f"{n:12} n={v['n']:<4} package={v['package']:<4}" + " · ".join(f"{t} {g(v[t]['tb'])} [{g(v[t]['ktc'][0])}; {g(v[t]['ktc'][1])}] {v[t]['tang']}/{v[t]['giam']}/{v[t]['bang']}" for t in ("Δghép", "Δnền", "Δchung")))
    h = o["hoan_vi"]
    print(f"d ngoài fold {g(o['d_ngoai_fold'])} · hoán vị: trung vị {g(h['tv'])}, p95 {g(h['p95'])}, thật lớn hơn {h['so_duoi']}/100 · d trong tập chọn (lạc quan) " + " ".join(g(x) for x in o["d_trong_tap_chon"]))
    print("Δghép khi bỏ từng fold: " + " ".join(g(x) for x in o["bo_tung_fold"]) + f" · ngưỡng nhiễu {o['nhieu']:.2e} · OWN trùng COMMON {o['OWN_trung_COMMON']} khoá · cùng dấu bậc một {o['cung_dau_bac_mot']}")
    print("ĐỌC:", o["doc_ket_qua"][0], "|", "; ".join(o["doc_ket_qua"][1]))
````

### ah1_qwen.py

````python
# -*- coding: utf-8 -*-
"""AH1 · nạp SFT-cont thật (chỉ khi có cờ duyệt). Prompt, EOS và cách nạp theo _scripts/z1_2712/z1_qwen.py, chỉ dùng tệp cục bộ."""
import hashlib, json, os, sys
from pathlib import Path
import torch
from ah1_data import Stop, sha_file

MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
PIX = dict(min_pixels=200704, max_pixels=1003520)
GEN = dict(max_new_tokens=96, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)


class ChuVe:
    """Phần chữ: SYS + ảnh + '\\n' + prompt_body. Tách riêng để kiểm độ dài trên CPU mà không nạp mô hình."""

    def __init__(self, repo, data, proc, task):
        sys.path.insert(0, str(Path(repo) / "harness"))
        from build_branch_data import SYS, prompt_body
        self.sys, self.body, self.p, self.task, self.data = SYS, prompt_body, proc, task, Path(data)
        can = {v["image"] for v in task["view"].values()}
        with open(self.data / "ocr.jsonl", encoding="utf-8") as f:
            self.ocr = {o["image"]: o for o in map(json.loads, f) if o["image"] in can}
        if can - set(self.ocr):
            raise Stop(f"THIẾU OCR: {len(can - set(self.ocr))}")
        self.end = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")

    def chat(self, k):
        v = self.task["view"][k]
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr[v["image"]])}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def gold_ids(self, k):
        return self.p.tokenizer(self.task["gold"][k], add_special_tokens=False)["input_ids"] + [self.end]

    def do_dai_prompt(self, k):
        _, h, w = self.task["grid"][k]
        return len(self.p.tokenizer(self.chat(k))["input_ids"]) - 1 + h * w // 4   # một <|image_pad|> nở thành h·w/4

    def do_dai(self, k):
        return self.do_dai_prompt(k) + len(self.gold_ids(k))


class RQwen(ChuVe):
    def __init__(self, model, *a):
        super().__init__(*a)
        self.model = model.eval().requires_grad_(False)
        self.img_id, self.merge = model.config.image_token_id, model.config.vision_config.spatial_merge_size
        e = model.generation_config.eos_token_id
        if self.end not in (e if isinstance(e, (list, tuple)) else [e]):
            raise Stop("<|im_end|> không phải EOS")
        if model.generation_config.repetition_penalty != 1.05:
            raise Stop("repetition_penalty khác 1,05 của trace cũ")

    def prompt(self, k):
        from PIL import Image
        with Image.open(self.data / self.task["view"][k]["image"]) as im:
            return dict(self.p(text=[self.chat(k)], images=[im.convert("RGB")], return_tensors="pt").to(self.model.device))

    def sinh(self, ctx):
        with torch.no_grad():
            g = self.model.generate(**ctx, **GEN)
        return g[0, ctx["input_ids"].shape[1]:].tolist()


def bo_xu_ly(path):
    from transformers import AutoProcessor
    return AutoProcessor.from_pretrained(path, local_files_only=True, **PIX)


def nap(a, task):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import transformers
    from transformers import Qwen2_5_VLForConditionalGeneration
    thieu = [v["image"] for v in task["view"].values() if not (Path(a.data) / v["image"]).exists()]
    if thieu:
        raise Stop(f"THIẾU ẢNH: {len(thieu)}")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt)
    if a.adapter:
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        from peft import PeftModel
        m = PeftModel.from_pretrained(m, a.adapter).merge_and_unload()
    elif not a.merged_sha or sha_dir(a.merged) != a.merged_sha:
        raise Stop("không có --adapter thì phải khai --merged-sha của sft_cont_merged đã kiểm")
    R = RQwen(m, a.repo, a.data, bo_xu_ly(a.processor), task)
    ver = dict(torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0) if a.device != "cpu" else "cpu", dtype="float16",
               backend=m.config._attn_implementation, adapter=MD5_SFT if a.adapter else None, merged=sha_dir(a.merged), tokenizer=sha_file(Path(a.processor) / "tokenizer.json"),
               ocr=sha_file(Path(a.data) / "ocr.jsonl"), pix=PIX, gen={k: v for k, v in GEN.items()})
    return R, ver


def sha_dir(d):
    h = hashlib.sha256()
    for p in sorted(Path(d).glob("*.safetensors")):
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
    return h.hexdigest()
````

### ah1_gia.py

````python
# -*- coding: utf-8 -*-
"""AH1 · Qwen2.5-VL tí hon trọng số ngẫu nhiên dựng từ config (không tải gì) và tác vụ giả. Số ở đây chỉ kiểm đường ống."""
import random
import torch
from ah1_data import fold_of

V, ANH, VS, VE, EOS = 64, 60, 61, 62, 1
LUOI = [[1, 4, 6], [1, 4, 8], [1, 6, 4]]


def qwen(seed=0, dtype=torch.float32, backend="sdpa", N=6):
    from transformers import Qwen2_5_VLConfig, Qwen2_5_VLForConditionalGeneration
    c = Qwen2_5_VLConfig(
        text_config=dict(vocab_size=V, hidden_size=32, intermediate_size=48, num_hidden_layers=N, num_attention_heads=4, num_key_value_heads=2, rms_norm_eps=1e-6,
                         rope_parameters=dict(rope_type="default", rope_theta=1e4, mrope_section=[1, 1, 2]), bos_token_id=None, eos_token_id=EOS, pad_token_id=0),
        vision_config=dict(depth=2, hidden_size=16, intermediate_size=24, num_heads=2, out_hidden_size=32, fullatt_block_indexes=[1], window_size=56),
        image_token_id=ANH, video_token_id=63, vision_start_token_id=VS, vision_end_token_id=VE, tie_word_embeddings=False)
    c._attn_implementation = backend
    torch.manual_seed(seed)
    m = Qwen2_5_VLForConditionalGeneration(c)
    g = torch.Generator().manual_seed(seed + 1)
    for n, p in m.named_parameters():                                 # trọng số lớn hơn mặc định để attention không phẳng
        if p.dim() > 1:
            p.data = torch.randn(p.shape, generator=g) * (1.5 / p.shape[-1] ** .5 if "visual" not in n else .2)
    m.set_attn_implementation(backend)
    if dtype == torch.float64:                                        # RMSNorm của thư viện ép về FP32, làm hỏng sai phân h=1e-5
        for x in m.modules():
            if type(x).__name__ == "Qwen2_5_VLRMSNorm":
                x.forward = lambda h, x=x: x.weight * h * torch.rsqrt(h.pow(2).mean(-1, keepdim=True) + x.variance_epsilon)
    return m.to(dtype).eval().requires_grad_(False)


def dau_vao(rng, luoi, dtype=torch.float32, trai=0, chu=(6, 14)):
    """ctx như processor trả về; trai: số token padding trái."""
    n = luoi[0] * luoi[1] * luoi[2]
    ids = [rng.randrange(2, 58) for _ in range(3)] + [VS] + [ANH] * (n // 4) + [VE] + [rng.randrange(2, 58) for _ in range(rng.randint(*chu))]
    g = torch.Generator().manual_seed(rng.randrange(10 ** 6))
    x = torch.tensor([[0] * trai + ids])
    return dict(input_ids=x, attention_mask=torch.tensor([[0] * trai + [1] * len(ids)]), mm_token_type_ids=(x == ANH).long(),
                pixel_values=torch.randn(n, 1176, generator=g).to(dtype), image_grid_thw=torch.tensor([luoi]))


class RGia:
    img_id, merge = ANH, 2

    def __init__(self, n=60, dtype=torch.float32, backend="sdpa", seed=0):
        self.model = qwen(seed, dtype, backend)
        rng = random.Random(2812)
        self.ks = [(i + 1, i % 3) for i in range(n)]
        self.x = {k: dau_vao(rng, LUOI[k[0] % 3], dtype) for k in self.ks}
        self.y = {k: [rng.randrange(2, 58) for _ in range(rng.randint(2, 6))] + [EOS] for k in self.ks}

    def prompt(self, k):
        return self.x[k]

    def gold_ids(self, k):
        return self.y[k]

    def do_dai(self, k):
        return self.x[k]["input_ids"].shape[1] + len(self.y[k])

    def sinh(self, ctx):
        with torch.no_grad():
            g = self.model.generate(**ctx, max_new_tokens=8, do_sample=False, use_cache=True, repetition_penalty=1.05, pad_token_id=0)
        return g[0, ctx["input_ids"].shape[1]:].tolist()


def tac_vu(R, so_package=25):
    pkg = {k: f"goi{k[0] % so_package}" for k in R.ks}
    fo = fold_of(pkg.values())
    return dict(B=sorted(R.ks), pkg=pkg, fold={k: fo[pkg[k]] for k in R.ks}, touch={k for k in R.ks if k[0] % 5 < 3}, hash={"giả": "-"},
                grid={k: R.x[k]["image_grid_thw"][0].tolist() for k in R.ks}, base={k: R.sinh(R.x[k]) for k in R.ks})
````

### ah1_test.py

````python
# -*- coding: utf-8 -*-
"""AH1 · kiểm thử §4. Mỗi ca in PASS/FAIL/BLOCKED_*; có FAIL thì thoát mã 1. --phan i/n để chạy song song."""
import contextlib, io, json, math, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import ah1_data as D
import ah1_sum as S
from ah1_data import Stop
CA = []


def ca(muc, ten, can=""):
    def w(f):
        CA.append((muc, ten, f, can))
        return f
    return w


def dung(f, chu):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return
    raise AssertionError(f"KHÔNG dừng (mong đợi: {chu})")


def gan(a, b, e):
    x = float((a - b).abs().max()) if hasattr(a, "abs") else abs(a - b)
    assert x <= e, f"lệch {x:.3g} > {e}"
    return x


# ── 1 · ví dụ số ────────────────────────────────────────────────────────────────────
@ca(1, "ví dụ số λ=1: C, OWN, COMMON, tổng ô, đầu ra 0,26 và 0,14", "torch")
def _():
    import torch
    import ah1_math as T
    f = lambda x: torch.tensor(x, dtype=torch.float64)
    A, P, W = f([[[.2, .1], [.04, .06]]]), f([[.9, .1], [.1, .9]]), torch.eye(2, dtype=torch.float64)
    m, Dm, C, _ = T.tron(A, W, P)
    own, com = (T.doi(A, W, P, n, 1.) for n in T.NHANH[1:])
    gan(m, f([[.3, .1]]), 1e-15), gan(C, f([[.7, .3]]), 1e-15), gan(own, f([[[.27, .03], [.01, .09]]]), 1e-15), gan(com, f([[[.21, .09], [.07, .03]]]), 1e-15)
    gan(own.sum(1), f([[.28, .12]]), 1e-15), gan(com.sum(1), f([[.28, .12]]), 1e-15)
    V = f([[1, 0], [-1, 0]])[..., None]
    nen = torch.einsum("tri,rid->", A, V)
    gan(nen + T.cong_O(A, own, V).sum(), f(.26), 1e-15), gan(nen + T.cong_O(A, com, V).sum(), f(.14), 1e-15)


# ── 2 · đại số ngẫu nhiên ───────────────────────────────────────────────────────────
@ca(2, "1.000 ca FP64 + FP32 seed 2812: GQA, khoá chữ, padding, suy biến; hai bất biến, phần chữ, công thức cộng chênh O", "torch")
def _():
    import torch
    import ah1_math as T
    rng, g = random.Random(2812), torch.Generator().manual_seed(2812)
    te = {torch.float64: 0., torch.float32: 0.}
    dem = dict(m0=0, hang0=0, nguon0=0, het_nguon=0, pad=0)
    for c in range(1000):
        kv, nhom, d, R, nI, nC = rng.randint(1, 3), rng.randint(1, 3), rng.randint(2, 6), rng.randint(1, 4), rng.randint(2, 20), rng.randint(1, 9)
        H, K, Sn = kv * nhom, nI + nC, rng.randint(2, 6)
        rd = lambda *s: torch.randn(*s, generator=g, dtype=torch.float64)
        q, k, V = rd(H, R, d) * 2, rd(kv, K, d), rd(kv, K, d)
        vt = torch.randperm(K, generator=g)
        I, chu = vt[:nI].sort().values, vt[nI:]
        allow = torch.ones(R, K, dtype=torch.bool)
        if nC > 1 and c % 2:
            allow[:, chu[1:][torch.rand(nC - 1, generator=g) < .5]] = False
            dem["pad"] += int((~allow).any())
        a_s = torch.rand(Sn, nI, generator=g, dtype=torch.float64)
        if c % 5 == 0:
            a_s[0] = 1e-9
            dem["nguon0"] += 1
        het = c % 50 == 0
        if het:
            a_s[:] = 0
            dem["het_nguon"] += 1
        W = torch.rand(H, Sn, generator=g, dtype=torch.float64)
        W = W / W.sum(1, keepdim=True)
        lam = rng.random()
        for dt in te:
            k2, V2 = (x.to(dt).repeat_interleave(nhom, 0) for x in (k, V))
            full = T.attn_rows(q.to(dt), k2, allow, d ** -.5).transpose(0, 1).clone()     # [R,H,K]
            if c % 7 == 0:                                            # đầu không nhìn ảnh; c%21: cả hàng không nhìn ảnh
                o = slice(0, 1) if c % 21 else slice(None)
                t = full[0, o][:, I].sum(-1)
                full[0, o] = full[0, o].index_fill(-1, I, 0.)
                full[0, o, chu[0]] += t
                dem["m0"] += 1
                dem["hang0"] += c % 21 == 0
            A, P = full[:, :, I], T.nguon(a_s.to(dt))[0]
            if P is None:
                assert het
                continue
            m = A.sum(-1)
            e = [float((P.sum(1) - 1).abs().max())]
            ra = {}
            for n in T.NHANH[1:]:
                A2 = ra[n] = T.doi(A, W.to(dt), P, n, lam)
                moi = full.clone()
                moi[:, :, I] = A2
                assert (moi >= 0).all() and torch.equal(moi[:, :, chu], full[:, :, chu])
                O = lambda z: torch.einsum("rhk,hkd->rhd", z, V2)
                e += [float((moi.sum(-1) - 1).abs().max()), float((A2.sum(-1) - m).abs().max()), float((O(full) + T.cong_O(A, A2, V2[:, I]) - O(moi)).abs().max())]
            e.append(float((ra["OWN"].sum(1) - ra["COMMON_MATCHED"].sum(1)).abs().max()))
            te[dt] = max(te[dt], *e)
            if c % 21 == 0:
                assert torch.equal(ra["OWN"][0], A[0]) and torch.equal(ra["COMMON_MATCHED"][0], A[0])
    assert te[torch.float64] <= 1e-10 and te[torch.float32] <= 1e-5, te
    assert min(dem.values()) > 0, dem
    return f"lệch lớn nhất FP64 {te[torch.float64]:.1e}, FP32 {te[torch.float32]:.1e} · ca suy biến {dem}"


def ngau(g, H=6, S_=8, t=4, i=11, d=5):
    import torch
    r = lambda *s: torch.rand(*s, generator=g, dtype=torch.float64)
    A = r(t, H, i)
    A = A / A.sum(-1, keepdim=True) * r(t, H, 1) * .9
    P, W = r(S_, i) ** 3, r(H, S_) ** 3
    return A, P / P.sum(1, keepdim=True), W / W.sum(1, keepdim=True), r(H, i, d) * 4 - 2, r(t, H, d) * 2 - 1


@ca(2, "d = 0 khi mọi P giống nhau, mọi hàng W giống nhau, hoặc B giống nhau theo đầu; Σ_r M = 0; đổi thứ tự đầu/ô nhất quán", "torch")
def _():
    import torch
    import ah1_math as T
    for sd in range(50):
        g = torch.Generator().manual_seed(sd)
        A, P, W, V, G = ngau(g)
        M = T.ma_tran_M(G, V, A, P)
        assert M.abs().max() > 1e-3 and abs(T.d_cua(M, W)) > 1e-6
        gan(M.sum(0), 0 * M[0], 1e-12)
        gan(T.d_cua(T.ma_tran_M(G, V, A, P[:1].expand_as(P)), W), torch.zeros(()), 1e-12)
        W1 = W[:1].expand_as(W)
        gan(T.d_cua(M, W1), torch.zeros(()), 1e-12)
        gan(T.doi(A, W1, P, "OWN", .7), T.doi(A, W1, P, "COMMON_MATCHED", .7), 1e-15)
        gan(T.d_cua(T.ma_tran_M(G[:, :1].expand_as(G), V[:1].expand_as(V), A, P), W), torch.zeros(()), 1e-12)
        pr, ps, pi = (torch.randperm(n, generator=g) for n in (A.shape[1], P.shape[0], A.shape[2]))
        gan(T.ma_tran_M(G[:, pr], V[pr][:, pi], A[:, pr][..., pi], P[ps][:, pi]), M[pr][:, ps], 1e-12)
        for n in T.NHANH[1:]:
            gan(T.doi(A[:, pr][..., pi], W[pr][:, ps], P[ps][:, pi], n, .3), T.doi(A, W, P, n, .3)[:, pr][..., pi], 1e-14)


@ca(2, "bản cố ý sai (C lấy trung bình đều theo đầu) bị bất biến tổng ô bắt; NaN/Inf thì dừng, không thành 0", "torch")
def _():
    import torch
    import ah1_math as T
    A, P, W, V, G = ngau(torch.Generator().manual_seed(1))
    m, Dm, C, _ = T.tron(A, W, P)
    sai = m[..., None] * Dm.mean(0)
    assert (sai.sum(1) - (m[..., None] * Dm).sum(1)).abs().max() > 1e-3
    gan((m[..., None] * C[:, None]).sum(1), (m[..., None] * Dm).sum(1), 1e-14)
    for x in (float("nan"), float("inf")):
        A2, G2, a = A.clone(), G.clone(), torch.ones(3, 4)
        A2[0, 0, 0] = G2[0, 0, 0] = a[0, 0] = x
        dung(lambda: T.doi(A2, W, P, "OWN", .1), "NaN/Inf")
        dung(lambda: T.ma_tran_M(G2, V, A, P), "NaN/Inf")
        dung(lambda: T.nguon(a), "NaN/Inf")


# ── 3 · đạo hàm ─────────────────────────────────────────────────────────────────────
@ca(3, "M so với autograd theo λ và sai phân trung tâm trên mạng phi tuyến (hai đường không dùng hàm tính M)", "torch")
def _():
    import torch
    import ah1_math as T
    te, nho = 0., 1e9
    for sd in range(40):
        g = torch.Generator().manual_seed(100 + sd)
        A, P, W, V, G = ngau(g)
        if sd % 4 == 0:
            A[1] = 0                                                  # hàng bị bỏ qua: đạo hàm 0
        O0 = torch.einsum("tri,rid->trd", A, V)
        X, Y = (torch.randn(a, b, generator=g, dtype=torch.float64) for a, b in ((O0[0].numel(), 7), (7, 9)))
        y = torch.randint(0, 9, (A.shape[0],), generator=g)
        J = lambda O: (torch.tanh(O.flatten(1) @ X / 4) @ Y).log_softmax(-1).gather(1, y[:, None]).mean()
        nh = lambda n, l: J(O0 + T.cong_O(A, T.doi(A, W, P, n, l), V))
        l = torch.zeros((), dtype=torch.float64, requires_grad=True)
        ag, = torch.autograd.grad(nh("OWN", l) - nh("COMMON_MATCHED", l), l)
        h = 1e-5
        fd = (nh("OWN", h) - nh("COMMON_MATCHED", h) - nh("OWN", -h) + nh("COMMON_MATCHED", -h)) / (2 * h)
        O = O0.clone().requires_grad_(True)
        gr, = torch.autograd.grad(J(O), O)
        d = T.d_cua(T.ma_tran_M(gr, V, A, P), W)
        te, nho = max(te, gan(d, ag, 1e-7), gan(d, fd, 1e-7)), min(nho, abs(float(d)))
    assert nho > 1e-6
    return f"lệch lớn nhất {te:.1e}, |d| nhỏ nhất {nho:.1e}"


@ca(3, "Qwen tí hon FP64 qua toàn bộ móc: d từ gradient ở o_proj = sai phân trung tâm của J_OWN − J_COMMON; tham số không có grad", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    R, te, nho = G.RGia(6, torch.float64), 0., 1e9
    for j, k in enumerate(R.ks):
        u = C.Mau(R, k)
        J, _, M, mo, g = u.grad(1.)
        assert g.shape == (len(u.ids) - 1, 4, 8) and all(p.grad is None for p in R.model.parameters())
        gan(M, u.grad(1024.)[2], 1e-12)
        gan(J, u.J()[0], 0)
        W = T.onehot([(r * 3 + j) % 8 for r in range(4)], 8).double()
        h = 1e-5
        f = lambda n, l: u.J(nhanh=n, W=W, lam=l, cho_am=True)[0]
        fd = (f("OWN", h) - f("COMMON_MATCHED", h) - f("OWN", -h) + f("COMMON_MATCHED", -h)) / (2 * h)
        d = float(T.d_cua(M, W))
        te, nho = max(te, gan(d, fd, 1e-7)), min(nho, abs(d))
    assert nho > 1e-5
    dung(lambda: u.J(nhanh="OWN", W=W, lam=-.1), "λ âm")
    return f"lệch lớn nhất {te:.1e}, |d| nhỏ nhất {nho:.1e}"


# ── 4 · chuỗi, mặt nạ, móc ──────────────────────────────────────────────────────────
def mau(G, C, rng, luoi, dt, trai=0, backend="sdpa", model=None):
    class R:
        pass
    r = R()
    r.model, r.img_id, r.merge = model or G.qwen(3, dt, backend), G.ANH, 2
    x, y = G.dau_vao(rng, luoi, dt, trai), [5, 9, 11, 7, G.EOS]
    r.prompt, r.gold_ids = lambda k: x, lambda k: y
    return C.Mau(r, (0, 0)), x


@ca(4, "A tính lại = attention thật (eager) ở ba tầng, có và không có padding trái, sdpa lẫn eager; phần O tái tạo khớp", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    from ah1_moc import Moc
    te = 0.
    for trai in (0, 5):
        for be in ("sdpa", "eager"):
            u, x = mau(G, C, random.Random(4), [1, 6, 4], torch.float32, trai, be)
            m, giu = u.moc(kiem=True), {}
            cu = Moc.hang
            Moc.hang = lambda s, i, z, c: giu.setdefault(i, cu(s, i, z, c))
            try:
                u.logits(m)
            finally:
                Moc.hang = cu
            u2, _ = mau(G, C, random.Random(4), [1, 6, 4], torch.float32, trai, "eager")
            full = dict(x, input_ids=torch.cat([x["input_ids"], torch.tensor([u.ids[:-1]])], 1))
            for a, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                full[a] = torch.cat([x[a], torch.full((1, len(u.ids) - 1), v)], 1)
            with torch.no_grad():
                at = u2.R.model(**full, output_attentions=True, use_cache=False).attentions
            for i in (2, 3, 4):
                r, a, _ = giu[i]
                assert r == ([u.L - 1] if i < 4 else list(range(u.L, u.L + len(u.ids) - 1)))
                te = max(te, gan(a, at[i][0][:, r], 1e-5))
                if trai:
                    assert a[..., :trai].abs().max() == 0
            assert set(m.lech_O) == {2, 3, 4} and max(m.lech_O.values()) < 1e-5
            gan(m.P.sum(1), torch.ones(8), 1e-6)
    return f"lệch lớn nhất {te:.1e}"


@ca(4, "y₁ không đổi, y₂ đổi; thay hậu tố không đổi P hay logits hàng trước; mỗi hàng teacher = forward đúng tiền tố, cả khi có can thiệp", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, _ = mau(G, C, random.Random(8), [1, 4, 8], torch.float64)
    W = T.onehot([0, 5, 2, 7], 8).double()
    nen = u.logits()
    for n in T.NHANH[1:]:
        mo = u.moc(nhanh=n, W=W, lam=.6)
        l = u.logits(mo)
        assert torch.equal(l[0], nen[0]) and (l[1:] - nen[1:]).abs().amax(1).min() > 1e-6 and mo.n_sua == len(u.ids) - 1
        for t in range(1, len(u.ids) + 1):
            gan(u.logits(u.moc(nhanh=n, W=W, lam=.6), n=t)[-1], l[t - 1], 1e-9)
        cu, P = u.ids, mo.P
        u.ids = cu[:2] + [33, 44, 2]
        mo2 = u.moc(nhanh=n, W=W, lam=.6)
        l2 = u.logits(mo2)
        u.ids = cu
        gan(mo2.P, P, 1e-12), gan(l2[:3], l[:3], 1e-9)
        assert (l2[3] - l[3]).abs().max() > 1e-6


@ca(4, "sinh có bộ nhớ đệm KV dưới OWN/COMMON khớp teacher forcing trên chính chuỗi đó; token đầu không đổi", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    khac = 0
    for sd in range(6):
        u, x = mau(G, C, random.Random(sd), G.LUOI[sd % 3], torch.float64)
        W = T.onehot([sd % 8, 3, 6, 1], 8).double()
        kw = dict(max_new_tokens=6, min_new_tokens=6, do_sample=False, use_cache=True, repetition_penalty=1., pad_token_id=0, return_dict_in_generate=True)
        with torch.no_grad():
            goc = u.R.model.generate(**x, **kw).sequences[0, u.L:].tolist()
            for n in T.NHANH[1:]:
                mo = u.moc(nhanh=n, W=W, lam=.9)
                tho = []                                              # logits thô tại lm_head; generate trả bản đã ép FP32
                h = u.R.model.lm_head.register_forward_hook(lambda _, i, o: tho.append(o[0, -1:]))
                with mo:
                    o = u.R.model.generate(**x, **kw)
                h.remove()
                s = o.sequences[0, u.L:].tolist()
                assert mo.n_sua == 5 and s[0] == goc[0]
                khac += s != goc
                u.ids = s
                gan(torch.cat(tho), u.logits(u.moc(nhanh=n, W=W, lam=.9)), 1e-8)
    return f"{khac}/12 chuỗi khác nền"


@ca(4, "tháo móc sau lượt thường và sau ngoại lệ; hai ảnh liên tiếp trên cùng một móc không lẫn P", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    dem = lambda: sum(len(m._forward_hooks) + len(m._forward_pre_hooks) for m in u.R.model.modules())
    truoc, nen = dem(), u.logits()
    u.logits(u.moc(nhanh="OWN", W=T.onehot([0] * 4, 8), lam=.5))
    assert dem() == truoc
    try:
        u.logits(u.moc(nhanh="OWN", W=torch.full((4, 8), float("nan")), lam=.5))
        raise AssertionError("không dừng")
    except SystemExit as e:
        assert "NaN/Inf" in str(e)
    assert dem() == truoc and torch.equal(u.logits(), nen)
    a, b = (G.dau_vao(random.Random(s), [1, 4, 6], chu=(9, 9)) for s in (11, 12))
    I, L = (a["input_ids"][0] == G.ANH).nonzero()[:, 0], a["input_ids"].shape[1]
    from ah1_moc import Moc
    P = []
    with torch.no_grad(), Moc(u.R.model, I, L) as mo:
        for z in (a, b, a):
            u.R.model.generate(**z, max_new_tokens=3, min_new_tokens=3, do_sample=False, pad_token_id=0)
            P.append(mo.P.clone())
    with torch.no_grad(), Moc(u.R.model, I, L) as mo:
        u.R.model.generate(**b, max_new_tokens=3, min_new_tokens=3, do_sample=False, pad_token_id=0)
    assert torch.equal(P[0], P[2]) and (P[0] - P[1]).abs().max() > 1e-4 and torch.equal(P[1], mo.P)


@ca(4, "sai số ô ảnh, padding phải, cửa sổ trượt, N quá nhỏ: đều dừng", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    from ah1_moc import tang
    assert tang(36) == ((12, 18), 24) and tang(6) == ((2, 3), 4)
    dung(lambda: tang(2), "tầng")
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    x["attention_mask"][0, -1] = 0
    dung(lambda: C.Mau(u.R, (0, 0)), "padding phải")
    x["attention_mask"][0, -1] = 1
    x["input_ids"][0, 5] = 9
    dung(lambda: C.Mau(u.R, (0, 0)), "≠ lưới")
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    u.R.model.model.language_model.layers[4].self_attn.sliding_window = 8
    dung(lambda: u.logits(u.moc()), "cửa sổ trượt")
    u.R.model.model.language_model.layers[4].self_attn.sliding_window = None
    assert not any(m._forward_hooks or m._forward_pre_hooks for m in u.R.model.model.language_model.layers.modules())


# ── 5 · fold, nhật ký, quy tắc đọc ──────────────────────────────────────────────────
def bo(tin=0., nhieu=1., n=300, R=6, H=8, seed=5, rieng=0.):
    """M giả: nhiễu theo khoá + tín hiệu chung ở nguồn (r·3 mod 2H); cột nào cũng có tổng 0 theo đầu nhận."""
    rng = random.Random(seed)
    ks = [(i, 0) for i in range(n)]
    pkg = {k: f"g{k[0] % 60}" for k in ks}
    fo = D.fold_of(pkg.values())
    M = {}
    for k in ks:
        m = [[rng.gauss(0, nhieu) + (tin if s == r * 3 % (2 * H) else 0) for s in range(2 * H)] for r in range(R)]
        tb = [sum(c) / R for c in zip(*m)]
        M[k] = [[v - t for v, t in zip(h, tb)] for h in m]
    task = dict(B=ks, pkg=pkg, fold={k: fo[pkg[k]] for k in ks}, touch={k for k in ks if k[0] % 2})
    Wf = S.ngoai_fold(M, task["fold"])
    B2 = {k: dict(M=M[k], J=-1.) for k in ks}
    B3 = {}
    for k in ks:
        d = .05 * S.d_cua(M[k], Wf[task["fold"][k]]["W"])
        B3[k] = dict(J=dict(OFF=-1., OWN=-1 + d + rieng, COMMON_MATCHED=-1. + rieng), khac=.5)
    return M, task, Wf, B2, B3, H


@ca(5, "đổi M và nhãn của fold giữ lại: W của fold đó bất biến, W fold khác đổi; mỗi khoá đúng một lần ngoài fold")
def _():
    M, t, Wf, *_ = bo()
    assert sum(300 - Wf[f]["n_chon"] for f in Wf) == 300
    for f in range(5):
        M2 = {k: ([[1e3 * (s == 1) for s in range(16)] for _ in v] if t["fold"][k] == f else v) for k, v in M.items()}
        W2 = S.ngoai_fold(M2, t["fold"])
        assert W2[f]["W"] == Wf[f]["W"] and W2[f]["hash_khoa_chon"] == Wf[f]["hash_khoa_chon"] and W2[f]["d_trong_tap_chon"] == Wf[f]["d_trong_tap_chon"]
        assert all(W2[g]["W"] != Wf[g]["W"] for g in range(5) if g != f)
    assert S.chon([[[1., 2., 2.], [0., 0., 0.]]]) == [1, 0]


@ca(5, "nhiễu thuần: trong tập chọn dương rõ nhưng ngoài fold không; tín hiệu cài sẵn: REVIEW_ONLY")
def _():
    trong, ngoai = [], []
    for sd in range(12):
        M, t, Wf, B2, B3, H = bo(seed=sd)
        o = S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 400)
        trong += o["d_trong_tap_chon"]
        ngoai.append(o["d_ngoai_fold"])
        assert o["doc_ket_qua"][0] != "REVIEW_ONLY", (sd, o["doc_ket_qua"])
    assert min(trong) > .2 and abs(sum(ngoai) / 12) < .1, (min(trong), ngoai)
    M, t, Wf, B2, B3, H = bo(tin=.5)
    o = S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 400)
    assert o["doc_ket_qua"][0] == "REVIEW_ONLY" and o["hoan_vi"]["so_duoi"] == 100, o["doc_ket_qua"]
    assert abs(o["nhom"]["cả tập B"]["Δghép"]["tb"] - o["nhom"]["cả tập B"]["Δdự đoán bậc một"]["tb"]) < 1e-12
    assert S.tong_ket(B2, Wf, B3, t, .05, H, 10., 50)["doc_ket_qua"][0] == "NUMERICALLY_UNRESOLVED"
    _, t, Wf, B2, B3, H = bo(tin=.5, rieng=-.5)
    assert S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 50)["doc_ket_qua"][0] == "NO_PILOT_SIGNAL"
    return f"nhiễu thuần: trong tập chọn nhỏ nhất {min(trong):+.2f}, ngoài fold trung bình {sum(ngoai) / 12:+.3f}"


@ca(5, "hoán vị: đúng seed 2812+1000f+j, giữ trong tầng, tái lập được; W mọi hàng cùng nguồn thì mọi hoán vị cho 0")
def _():
    M, t, Wf, *_, H = bo(tin=.5)
    W = {f: Wf[f]["W"] for f in Wf}
    a = S.hoan_vi(M, t["fold"], W, H)
    assert a == S.hoan_vi(M, t["fold"], W, H) and len(set(a)) > 90
    j, tong = 17, 0.
    for f in range(5):
        r = random.Random(2812 + 1000 * f + j)
        p = list(range(H))
        r.shuffle(p)
        p2 = list(range(H))
        r.shuffle(p2)
        for k in M:
            if t["fold"][k] == f:
                tong += sum(M[k][i][p[s] if s < H else H + p2[s - H]] for i, s in enumerate(W[f]))
    gan(a[j], tong / len(M), 1e-12)
    assert max(map(abs, S.hoan_vi(M, t["fold"], {f: [3] * 6 for f in range(5)}, H))) < 1e-12


@ca(5, "quy tắc đọc §5: từng nhánh nhãn; KTC theo package khớp cách tính trực tiếp")
def _():
    tot = dict(ghep=1., nen=1., d=1., lo_ghep=.1, lo_nen=.1, p95=.5, bo_fold=[1.] * 5, nhieu=.01)
    g = lambda **k: S.doc(**{**tot, **k})[0]
    assert g() == "REVIEW_ONLY"
    assert {g(lo_ghep=-.1), g(lo_nen=0.), g(d=-1.), g(d=.4), g(bo_fold=[1, 1, -.1, 1, 1])} == {"INCONCLUSIVE"}
    assert {g(ghep=.005), g(nen=.005), g(ghep=-.005)} == {"NUMERICALLY_UNRESOLVED"}
    assert {g(ghep=-1.), g(nen=-1.), g(ghep=.005, nen=-1.)} == {"NO_PILOT_SIGNAL"}
    ks = [(i, 0) for i in range(30)]
    X, pkg = {"a": {k: float(k[0] % 7) for k in ks}}, {k: str(k[0] % 4) for k in ks}
    r, npk = S.ktc(X, ks, pkg, 300)
    rng, v, cum = random.Random(2812), [], {}
    for k in ks:
        cum.setdefault(pkg[k], []).append(X["a"][k])
    for _ in range(300):
        z = [cum[p] for p in rng.choices(sorted(cum), k=4)]
        v.append(sum(map(sum, z)) / sum(map(len, z)))
    v.sort()
    assert npk == 4 and v[7] <= r["a"][0] <= v[8] and v[291] <= r["a"][1] <= v[292]


@ca(5, "nhật ký: trùng khoá, dòng cụt, sai manifest, dòng hỏng; resume khác cấu hình; thiếu khoá ⇒ INCOMPLETE; W sửa tay ⇒ INVALID")
def _():
    with tempfile.TemporaryDirectory() as t:
        p, r = Path(t) / "b2_0of1.jsonl", lambda i, ms="a": json.dumps(dict(k=[i, 0], ms=ms)) + "\n"
        p.write_text(r(1) + r(2))
        assert set(D.doc_nk([p], "a")) == {(1, 0), (2, 0)}
        for nd, chu in ((r(1) + r(1), "trùng khoá"), (r(1) + r(2)[:9], "bị cắt"), (r(1) + r(2, "b"), "manifest khác"), (r(1) + "{x\n" + r(2), "hỏng")):
            p.write_text(nd)
            dung(lambda: D.doc_nk([p], "a"), chu)
        p.write_text(r(1) + r(2)[:9])
        with contextlib.redirect_stdout(io.StringIO()):
            assert set(D.doc_nk([p], "a", True)) == {(1, 0)}
        assert p.read_text() == r(1)
        o = Path(t) / "x"
        h = D.manifest(o, dict(a=1, b=[1]), False)
        dung(lambda: D.manifest(o, dict(a=1, b=[1]), False), "ĐÃ CÓ")
        dung(lambda: D.manifest(o, dict(a=2, b=[1]), True), "MANIFEST KHÁC lượt cũ ở: a")
        assert D.manifest(o, dict(a=1, b=[1]), True) == h
    M, t, Wf, B2, B3, H = bo()
    k = next(iter(B3))
    dung(lambda: S.tong_ket(B2, Wf, {a: b for a, b in B3.items() if a != k}, t, .05, H, 0, 10), "INCOMPLETE")
    W2 = json.loads(json.dumps(Wf))
    W2 = {int(a): b for a, b in W2.items()}
    W2[0]["W"][0] ^= 1
    dung(lambda: S.tong_ket(B2, W2, B3, t, .05, H, 0, 10), "INVALID")


@ca(5, "CLI: không đối số chỉ in trợ giúp; lệnh B thật không có cờ duyệt thì từ chối; nhầm giả với thật thì dừng; không ghi vào REPO", "repo")
def _(repo):
    import ah1
    def chay(*a):
        cu, sys.argv = sys.argv, ["ah1.py", *a]
        o = io.StringIO()
        try:
            with contextlib.redirect_stdout(o):
                ah1.main()
        finally:
            sys.argv = cu
        return o.getvalue()
    assert "usage" in chay()
    with tempfile.TemporaryDirectory() as t:
        for n in ("probe", "measure", "replay"):
            dung(lambda: chay(n, "--repo", repo, "--out", t + "/r"), "CHƯA DUYỆT")
        dung(lambda: chay("measure", "--fixture", "--out", t + "/r"), "--fixture chỉ đi với")
        assert not (Path(t) / "r").exists()
        Path(t, "manifest.json").write_text(json.dumps(dict(fixture=True)))
        dung(lambda: chay("summarize", "--repo", repo, "--run", t), "nhầm dữ liệu giả")
    dung(lambda: chay("audit", "--repo", repo, "--out", repo + "/runs/x"), "KHÔNG ghi vào REPO")
    dung(lambda: D.outside(Path(repo) / ".." / Path(repo).resolve().name / "x", repo), "KHÔNG ghi vào REPO")


@ca(5, "audit thật 17/17; sửa một byte, trùng khoá, mất khoá, đổi package đều bị bắt", "repo")
def _(repo):
    x = D.load(repo)
    assert len(D.audit(x)) == 17 and all(r[3] == "PASS" for r in D.audit(x))
    ln = (Path(repo) / D.TRAIN).read_text(encoding="utf-8").splitlines(True)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "t.jsonl"
        def thu(v):
            p.write_text("".join(v), encoding="utf-8")
            return [r[0] for r in D.audit(D.load(repo, train=p)) if r[3] != "PASS"]
        assert thu(ln) == []
        assert thu([ln[0].replace('"goal": "', '"goal": "x', 1)] + ln[1:]) == ["SHA-256 train_v3.jsonl"]
        r = json.loads(ln[0])
        r["package"] = "goi.moi"
        assert "T: số bước, package, fold" in thu([json.dumps(r) + "\n"] + ln[1:])
        dung(lambda: thu(ln + ln[:1]), "trùng khoá")
        dung(lambda: thu(ln[1:]), "lệch 1 khoá")
    t = D.task(repo)
    assert len(t["B"]) == 999 and (638, 0) not in t["B"] and set(t["view"][t["B"][0]]) == {"image", "goal", "history"}


# ── 6 · Qwen tí hon ─────────────────────────────────────────────────────────────────
@ca(6, "OFF và λ=0 trùng tuyệt đối đường không móc (FP32, sdpa và eager); W mọi hàng giống nhau ⇒ OWN = COMMON; nguồn tắt hết ⇒ về nền", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    for be in ("sdpa", "eager"):
        u, _ = mau(G, C, random.Random(2), [1, 4, 8], torch.float32, 0, be)
        nen, W = u.logits(), T.onehot([1, 2, 3, 4], 8)
        for kw in (dict(), dict(nhanh="OFF"), dict(nhanh="OWN", W=W, lam=0.), dict(nhanh="COMMON_MATCHED", W=W, lam=0.)):
            assert torch.equal(u.logits(u.moc(**kw)), nen), kw
        assert torch.equal(u.logits(u.moc(grad=True)).detach(), nen)
    u, _ = mau(G, C, random.Random(2), [1, 4, 8], torch.float64)
    nen = u.logits()
    a, b = (u.logits(u.moc(nhanh=n, W=T.onehot([5] * 4, 8).double(), lam=.8)) for n in T.NHANH[1:])
    gan(a, b, 1e-10)
    assert (a - nen).abs().max() > 1e-4
    cu = T.nguon
    T.nguon = lambda a: cu(a * 0)
    try:
        assert torch.equal(u.logits(u.moc(nhanh="OWN", W=T.onehot([5] * 4, 8).double(), lam=.8)), nen) and u.grad(1.)[2] is None
    finally:
        T.nguon = cu


@ca(6, "hoán vị query head trong nhóm KV ở tầng nguồn và tầng nhận: logits không đổi, M hoán vị theo, OWN với W hoán vị theo cũng không đổi", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, _ = mau(G, C, random.Random(6), [1, 6, 4], torch.float64)
    W = T.onehot([0, 3, 5, 6], 8).double()
    ld = lambda: [u.logits(), u.logits(u.moc(nhanh="OWN", W=W2, lam=.5)), u.grad(1.)[2]]
    W2 = W
    a = ld()
    ph = {2: [1, 0, 2, 3], 3: [0, 1, 3, 2], 4: [1, 0, 3, 2]}
    for i, p in ph.items():
        at, c = u.R.model.model.language_model.layers[i].self_attn, torch.cat([torch.arange(8) + 8 * h for h in p])
        at.q_proj.weight.data, at.q_proj.bias.data, at.o_proj.weight.data = at.q_proj.weight.data[c], at.q_proj.bias.data[c], at.o_proj.weight.data[:, c]
    cot = ph[2] + [4 + v for v in ph[3]]
    W2 = W[ph[4]][:, cot]
    b = ld()
    gan(a[0], b[0], 1e-10), gan(a[1], b[1], 1e-10), gan(a[2][ph[4]][:, cot], b[2], 1e-10)
    assert (a[2] - b[2]).abs().max() > 1e-4


@ca(6, "đường B1→B2→B3→tổng kết trên mô hình giả: chia hai shard, cắt giữa chừng rồi resume cho đúng số của lượt liền mạch", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    R = G.RGia(20)
    t = G.tac_vu(R, 12)
    bo_giay = lambda d: {k: {a: b for a, b in v.items() if a != "giay"} for k, v in d.items()}
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
        p = [Path(td) / f"b2_{i}.jsonl" for i in range(4)]
        C.do_M(R, t, t["B"], p[0], "m", C.CFG)
        for i in range(2):
            C.do_M(R, t, t["B"][i::2], p[1 + i], "m", C.CFG)
        a = D.doc_nk(p[:1], "m")
        assert bo_giay(a) == bo_giay(D.doc_nk(p[1:3], "m"))
        raw = p[0].read_bytes()
        p[3].write_bytes(raw[:len(raw) // 2])
        xong = D.doc_nk([p[3]], "m", True)
        assert 0 < len(xong) < 20
        assert C.do_M(R, t, t["B"], p[3], "m", C.CFG, xong) == 20 - len(xong)
        assert bo_giay(D.doc_nk([p[3]], "m")) == bo_giay(a)
        assert all(a[k]["cot"] < 1e-6 and a[k]["g_max"] > 0 for k in a)
        W = {f: v["W"] for f, v in S.ngoai_fold({k: v["M"] for k, v in a.items()}, t["fold"]).items()}
        C.replay(R, t, t["B"], W, {k: a[k]["J"] for k in a}, Path(td) / "b3_a.jsonl", "m", C.CFG)
        C.replay(R, t, t["B"], W, None, Path(td) / "b3_b.jsonl", "m", C.CFG)
        x, y = (D.doc_nk([Path(td) / f"b3_{i}.jsonl"], "m") for i in "ab")
        assert x == y and all(v["J"]["OWN"] != v["J"]["COMMON_MATCHED"] for v in x.values())
        t["grid"][t["B"][3]] = [1, 2, 2]
        dung(lambda: C.do_M(R, t, t["B"], Path(td) / "z.jsonl", "m", C.CFG), "INCOMPLETE: lưới lệch")
    q = C.khoa_probe(R, t)
    dai = max(R.do_dai(k) for k in t["B"])
    assert q[:8] == t["B"][:8] and (len(q) == 8 or q[8] == min(k for k in t["B"] if R.do_dai(k) == dai))


def main(repo, phan="0/1"):
    i, n = (int(v) for v in phan.split("/"))
    co = {"": True, "repo": bool(repo)}
    try:
        import torch
        torch.set_num_threads(2)
        co["torch"] = True
        import transformers.models.qwen2_5_vl.modeling_qwen2_5_vl
        co["qwen"] = True
        print(f"[selftest] phần {phan} · torch {torch.__version__} · transformers {transformers.__version__}", flush=True)
    except ImportError as e:
        print(f"[selftest] thiếu thư viện: {e}", flush=True)
    dem = dict(PASS=0, FAIL=0, BLOCKED=0)
    for muc, ten, f, can in CA[i::n]:
        t = time.time()
        if not co.get(can):
            kq, chu = "BLOCKED_REPO" if can == "repo" else "BLOCKED_DEPENDENCY", ""
        else:
            try:
                chu = f(repo) if can == "repo" else f()
                kq = "PASS"
            except (Exception, SystemExit) as e:
                kq, chu = "FAIL", f"{type(e).__name__}: {e}"
        dem[kq.split("_")[0]] += 1
        print(f"{kq} §4.{muc} {ten}" + (f" · {chu}" if chu else "") + f" · {time.time() - t:.1f} s", flush=True)
    print(f"[selftest] phần {phan}: " + " · ".join(f"{a} {b}" for a, b in dem.items()), flush=True)
    if dem["FAIL"]:
        raise SystemExit(1)
````

### kiem_that.py

````python
# -*- coding: utf-8 -*-
"""Đối chiếu đường vào thật trên CPU, KHÔNG nạp mô hình 3B: tokenizer/processor cục bộ, độ dài, số token ảnh, khoá probe.
Chạy: python -B kiem_that.py REPO THƯ_MỤC_ẢNH_OCR SNAPSHOT_QWEN"""
import json, os, statistics as st, sys
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ah1_data as D, ah1_qwen as Q
from ah1_moc import tang
repo, data, snap = sys.argv[1:4]
t = D.task(repo)
c = json.load(open(Path(snap) / "config.json"))
s, r = tang(c["num_hidden_layers"])
print(f"config: N={c['num_hidden_layers']} · nguồn {s} · nhận {r} · query heads {c['num_attention_heads']} · KV heads {c['num_key_value_heads']} · head_dim {c['hidden_size'] // c['num_attention_heads']} "
      f"· use_sliding_window {c['use_sliding_window']} · M cỡ {c['num_attention_heads']}×{2 * c['num_attention_heads']}")
V = Q.ChuVe(repo, data, Q.bo_xu_ly(snap), t)
B = t["B"]
L, T = {k: V.do_dai_prompt(k) for k in B}, {k: len(V.gold_ids(k)) for k in B}
I = {k: t["grid"][k][1] * t["grid"][k][2] // 4 for k in B}
f = lambda d: f"nhỏ nhất {min(d.values())}, trung vị {st.median(d.values())}, lớn nhất {max(d.values())}"
print(f"prompt đã nở token ảnh: {f(L)}\ntoken câu chuẩn gồm EOS: {f(T)}, tổng {sum(T.values())}\ntoken ảnh: {f(I)} · hàng can thiệp tổng {sum(T.values()) - len(B)}")
nang = max(B, key=lambda k: (L[k] + T[k], [-v for v in k]))
print(f"khoá probe: 8 khoá đầu {B[:8]} + khoá nặng nhất {nang} (L {L[nang]}, T {T[nang]}, lưới {t['grid'][nang]})")
co = [k for k in B if (Path(data) / t["view"][k]["image"]).exists()]
print(f"ảnh có trên máy: {len(co)}/{len(B)} · OCR đủ {len(V.ocr)}")
from PIL import Image
n = 0
for k in [k for k in dict.fromkeys(B[:8] + [nang]) if k in co]:
    x = V.p(text=[V.chat(k)], images=[Image.open(Path(data) / t["view"][k]["image"]).convert("RGB")], return_tensors="pt")
    assert x["image_grid_thw"][0].tolist() == t["grid"][k] and x["input_ids"].shape[1] == L[k] and int((x["input_ids"] == c["image_token_id"]).sum()) == I[k], k
    n += 1
print(f"processor thật trên {n} khoá probe: lưới = trace, độ dài và số token ảnh khớp cách tính")
````

### kiem_fp16.py

````python
# -*- coding: utf-8 -*-
"""Đường B1→B2→B3 trên Qwen tí hon ở FP16 (CPU): bắt lỗi kiểu số và xem các ngưỡng dừng của probe có hợp lý không. Không nói gì về Qwen thật."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch
import ah1, ah1_chay as C, ah1_data as D, ah1_gia as G, ah1_sum as S
R = G.RGia(30, torch.float16)
t = G.tac_vu(R)
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    q = C.probe(R, t, C.CFG, td, dict(ah1.GIOI_HAN))
    C.do_M(R, t, t["B"], td / "b2.jsonl", "m", C.CFG)
    r = D.doc_nk([td / "b2.jsonl"], "m")
    W = S.ngoai_fold({k: v["M"] for k, v in r.items()}, t["fold"])
    C.replay(R, t, t["B"], {f: v["W"] for f, v in W.items()}, None, td / "b3.jsonl", "m", C.CFG)
    S.in_ra(S.tong_ket(r, W, D.doc_nk([td / "b3.jsonl"], "m"), t, .05, 4, q["sigma_J"], 500))
````

### doc_b1.py

````python
# -*- coding: utf-8 -*-
"""Đọc lại probe.json của B1, chỉ thư viện chuẩn. Chạy: python -B doc_b1.py PROBE_JSON"""
import json, math, sys
q = json.load(open(sys.argv[1], encoding="utf-8"))
K, sig = q["khoa"], q["sigma_J"]
tb = lambda v: sum(v) / len(v)
print(f"{len(K)} khoá · nhãn {q['ket_luan']} · σ_J {sig:.3e} · nhiễu của một chênh √2σ {math.sqrt(2) * sig:.3e} · ngưỡng một khoá 2√2σ {2 * math.sqrt(2) * sig:.3e} · ngưỡng trung bình 999 khoá {2 * math.sqrt(2) * sig / math.sqrt(999):.3e} · VRAM {q['vram_GiB']:.2f} GiB")
print("J_OFF:", " ".join(f"{r['J_OFF']:.4f}" for r in K), "· trung bình", f"{tb([r['J_OFF'] for r in K]):.4f}")
print("lượt có gradient lệch lượt thường:", max(r["J_grad_lech"] for r in K), "· nguồn thay thế", sum(r["nguon_thay"] for r in K), "· hàng bỏ", sum(r["hang_bo"] for r in K), "· gradient bằng 0:", f"{max(r['g'][1] for r in K):.2%}")
print("m tổng chú ý ảnh, phân vị 0/25/50/75/100 (trung vị theo khoá):", " ".join(f"{sorted(r['m_q'][i] for r in K)[len(K) // 2]:.4f}" for i in range(5)), "· TV của P so trung bình", " ".join(f"{r['P_tv']:.3f}" for r in K))
for ten in K[0]["sai_phan"]:
    print(ten)
    for lam in ("0.0125", "0.025", "0.05"):
        o = [r["sai_phan"][ten][lam] for r in K]
        d, b = [x["OWN_COMMON"] for x in o], [x["bac_mot"] for x in o]
        print(f"  λ={lam}: chênh đo trung bình {tb(d):+.2e}, trung vị |chênh| {sorted(map(abs, d))[len(d) // 2]:.2e} · bậc một trung bình {tb(b):+.2e}, lớn nhất |.| {max(map(abs, b)):.2e} · cùng dấu {sum((x > 0) == (y > 0) for x, y in zip(d, b))}/{len(d)} · "
              f"căn trung bình bình phương phần dư {math.sqrt(tb([(x - y) ** 2 for x, y in zip(d, b)])):.2e} · số khoá |chênh| > 2√2σ: {sum(abs(x) > 2 * math.sqrt(2) * sig for x in d)} · OWN−OFF trung bình {tb([x['OWN_OFF'] for x in o]):+.2e}")
g = {a: tb([r["giay"][a] for r in K]) for a in K[0]["giay"]}
print("giây/khoá (nhỏ nhất mỗi khoá, trung bình):", {a: round(b, 2) for a, b in g.items()}, f"· B2 {999 * g['grad'] / 3600:.2f} h · B3 hai nhánh {999 * 2 * g['forward_moc'] / 3600:.2f} h")
````

### doc_b2.py

````python
# -*- coding: utf-8 -*-
"""Đọc B2: d ngoài fold, hoán vị, nhóm, KTC, so với mức B3 đọc được. Chỉ thư viện chuẩn. Chạy: python -B doc_b2.py REPO RUN"""
import json, math, sys
from pathlib import Path
import ah1_data as D, ah1_sum as S
repo, run = sys.argv[1], Path(sys.argv[2])
t, ms = D.task(repo), D.sha_file(run / "manifest.json")
B = D.doc_nk(run.glob("b2_*.jsonl"), ms)
ks = sorted(t["B"])
assert set(B) == set(ks), f"INCOMPLETE {len(B)}/{len(ks)}"
w = json.loads((run / "W.json").read_text(encoding="utf-8")); assert w["ms"] == ms
Wf = {int(f): v for f, v in w["fold"].items()}
M, fold, pkg = {k: B[k]["M"] for k in ks}, t["fold"], t["pkg"]
lai = S.ngoai_fold(M, fold)
assert all(lai[f]["W"] == Wf[f]["W"] and lai[f]["hash_khoa_chon"] == Wf[f]["hash_khoa_chon"] for f in lai), "W không tái lập"
H = len(Wf[0]["W"]); sig = json.loads((run / "probe.json").read_text(encoding="utf-8"))["sigma_J"]
d = {k: S.d_cua(M[k], Wf[fold[k]]["W"]) for k in ks}
g = lambda x: f"{x:+.3e}"
print(f"{len(ks)} khoá · W tái lập từ M: đúng · J_OFF trung bình {S.tb([B[k]['J'] for k in ks]):.4f}")
print(f"cảnh báo: nguồn thay {sum(B[k]['nguon_thay'] for k in ks)}, hàng bỏ {sum(B[k]['hang_bo'] for k in ks)}, không nguồn {sum(B[k]['khong_nguon'] for k in ks)} · O lệch lớn nhất {max(B[k]['lech_O'] for k in ks):.2e} · tổng cột lớn nhất {max(B[k]['cot'] for k in ks):.1e} · TV của P trung bình {S.tb([B[k]['P_tv'] for k in ks]):.3f} · {S.tb([B[k]['giay'] for k in ks]):.2f} s/khoá")
cham = [k for k in ks if k in t["touch"]]
nh = {"cả tập B": ks, "chạm": cham, "không chạm": [k for k in ks if k not in t["touch"]], **{f"fold {f}": [k for k in ks if fold[k] == f] for f in range(5)}}
for n, v in nh.items():
    r = S.nhom({"d": d}, v, pkg, 10000); x = r["d"]
    print(f"{n:10} n={len(v):<4} package={r['package']:<4} d {g(x['tb'])} [{g(x['ktc'][0])}; {g(x['ktc'][1])}] · trung vị {g(x['trung_vi'])} · dương/âm/0 {x['tang']}/{x['giam']}/{x['bang']}")
that = S.tb(list(d.values())); hv = S.hoan_vi(M, fold, {f: Wf[f]["W"] for f in Wf}, H)
print(f"hoán vị 100: min {g(min(hv))}, trung vị {g(S.quant(hv, .5))}, p95 {g(S.quant(hv, .95))}, max {g(max(hv))} · bản thật lớn hơn {sum(v < that for v in hv)}/100")
print("d khi bỏ từng fold: " + " ".join(g(S.tb([d[k] for k in ks if fold[k] != f])) for f in range(5)))
print("d trong tập chọn (lạc quan, không dùng để kết luận): " + " ".join(g(Wf[f]["d_trong_tap_chon"]) for f in range(5)))
rieng = S.tb([S.d_cua(M[k], S.chon([M[k]])) for k in ks])
print(f"d khi mỗi khoá tự chọn W (cận trên, không dùng để kết luận): {g(rieng)} · ngoài fold bằng {that / rieng:.1%} mức này")
nhieu = 2 * math.sqrt(2) * sig / math.sqrt(len(ks))
print(f"0,05·d ngoài fold = {g(.05 * that)} nat/token = {abs(.05 * that / S.tb([B[k]['J'] for k in ks])):.4%} của |J_OFF| · ngưỡng nhiễu trung bình ở B3 {nhieu:.2e} · tỉ số {abs(.05 * that) / nhieu:.2f}")
for f in range(5):
    print(f"W fold {f}: " + " ".join(f"{12 if s < H else 18}.{s % H}" for s in Wf[f]["W"]) + f" · {len(set(Wf[f]['W']))} nguồn khác nhau")
print("đầu nhận chọn cùng nguồn ở cả 5 fold:", sum(len({Wf[f]['W'][r] for f in range(5)}) == 1 for r in range(H)), "/", H)
pr = {tuple(r["k"]): r for r in json.loads((run / "probe.json").read_text(encoding="utf-8"))["khoa"]}
print("J_OFF của 9 khoá probe, B2 so với B1, lệch lớn nhất:", max(abs(B[k]["J"] - pr[k]["J_OFF"]) for k in pr))
````

### kaggle_b1/make_nb.py

````python
# -*- coding: utf-8 -*-
"""Dựng gói Kaggle cho AH1 pha B1 (probe ≤ 9 khoá). CHỈ dựng tệp trên máy, không đẩy lên. Chạy: python -B make_nb.py REPO"""
import hashlib, json, shutil, sys
from pathlib import Path
H, REPO = Path(__file__).resolve().parent, Path(sys.argv[1]).resolve()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
TEP = ["runs/sa_spice_v3/split/train_v3.jsonl", "runs/rw1/probe_v1/trace_greedy.jsonl", "harness/build_branch_data.py"]
ds, kn = H / "ds", H / "k_b1"
for d in (ds, kn):
    d.mkdir(exist_ok=True)
    for p in d.iterdir():
        p.unlink()
M = {t.replace("/", "__"): t for t in TEP}
for n, t in M.items():
    shutil.copyfile(REPO / t, ds / n)
for p in sorted(H.parent.glob("ah1*.py")):
    shutil.copyfile(p, ds / p.name)
HS = {p.name: sha(p) for p in sorted(ds.iterdir())}
U = "trangphuongngoc"
(ds / "dataset-metadata.json").write_text(json.dumps({"title": "ah1-b-ds", "id": f"{U}/ah1-b-ds", "licenses": [{"name": "other"}], "isPrivate": True}, indent=1))
BASE = {"model-00001-of-00002.safetensors": "41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8",
        "model-00002-of-00002.safetensors": "365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4",
        "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "preprocessor_config.json": "f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0",
        "chat_template.json": "ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96",
        "generation_config.json": "533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9"}
c0 = '''import subprocess, sys, os, time, glob, shutil, hashlib, zipfile
T_NB = time.time(); W = "/kaggle/working"
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import transformers, peft, torch; print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.get_device_name(0)); assert (transformers.__version__, peft.__version__) == ('5.20.2', '0.21.2')" \'\'\') == 0, "DUNG: moi truong"
'''
c1 = f'''def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
def mot(ten):
    L = [os.path.dirname(p) for p in glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True) if "/notebooks/" not in p]; assert len(L) == 1, L; return L[0]
D, G = mot("sa3_mau.py"), mot("ah1_moc.py")
R, C = "/kaggle/temp/repo", "/kaggle/temp/ah1"; os.makedirs(C, exist_ok=True)
for f, h in {HS!r}.items():
    assert sha(f"{{G}}/{{f}}") == h, f"DUNG: {{f}} lech hash"
for f, t in {M!r}.items():
    os.makedirs(os.path.dirname(f"{{R}}/{{t}}"), exist_ok=True); shutil.copyfile(f"{{G}}/{{f}}", f"{{R}}/{{t}}")
for p in glob.glob(f"{{G}}/ah1*.py"): shutil.copy(p, C)
print("goi du lieu OK", flush=True)
ENV = {{**os.environ, "TQDM_DISABLE": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTORCH_ALLOC_CONF": "expandable_segments:True", "CUDA_VISIBLE_DEVICES": "0"}}
def chay(ten, *a, tran=2700):
    """Mot tien trinh, nhip song moi phut, dung khi qua tran giay."""
    t0 = time.time(); p = subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/ah1.py", *a], cwd=W, stdout=open(f"{{W}}/{{ten}}.log", "w"), stderr=subprocess.STDOUT, env=ENV)
    while p.poll() is None:
        time.sleep(10)
        if int(time.time() - t0) % 60 < 10:
            L = [l.strip() for l in open(f"{{W}}/{{ten}}.log", errors="ignore") if l.strip()]
            print(f"{{(time.time()-T_NB)/60:5.1f}} phut · {{ten}} · {{L[-1][:200] if L else 'chua co dong'}}", flush=True)
        if time.time() - t0 > tran: p.terminate(); print("QUA TRAN GIO", flush=True)
    print(f"--- {{ten}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/{{ten}}.log", errors="ignore").read()[-9000:], flush=True)
    return p.returncode == 0
OK = chay("audit", "audit", "--repo", R, "--out", f"{{W}}/audit") and chay("selftest", "selftest", "--device", "cpu", "--repo", R)
assert OK and "PASS 21 · FAIL 0 · BLOCKED 0" in open(f"{{W}}/selftest.log", encoding="utf-8").read(), "DUNG truoc khi nap mo hinh"
'''
c2 = f'''from huggingface_hub import snapshot_download
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
Q = snapshot_download("Qwen/Qwen2.5-VL-3B-Instruct", revision="66285546d2b821cf421d4f5eb2576359d3770cd3")
for f, h in {BASE!r}.items():
    assert sha(f"{{Q}}/{{f}}") == h, f"DUNG: {{f}} lech ban tren may"
M = "/kaggle/temp/s1_merged"
r = subprocess.run([sys.executable, f"{{D}}/grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", M], cwd=W, capture_output=True, text=True, env=ENV)
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa S1 loi"
'''
c3 = '''OK = chay("probe", "probe", "--approved-b1", "--repo", R, "--data", D, "--processor", Q, "--merged", M, "--adapter", f"{D}/sft_final", "--device", "cuda:0", "--out", f"{W}/ah1_b")
with zipfile.ZipFile(f"{W}/ah1_b1_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{W}/ah1_b/*") + glob.glob(f"{W}/*.log") + glob.glob(f"{W}/audit/*"): z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/ah1_b1_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem probe.log"
'''
cs = (c0, c1, c2, c3)
for i, c in enumerate(cs):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cs)]}
T = "ah1-b1-28-12"
(kn / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
(kn / "kernel-metadata.json").write_text(json.dumps({"id": f"{U}/{T}", "title": T, "code_file": f"{T}.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{U}/sa3-mau-train-v3", f"{U}/ah1-b-ds"], "competition_sources": [], "kernel_sources": []}, indent=1))
print("ok", len(HS), "tệp", round(sum(p.stat().st_size for p in ds.iterdir()) / 2**20, 1), "MiB · chưa đẩy")
````

### kaggle_b1/make_nb_b2.py

````python
# -*- coding: utf-8 -*-
"""Dựng kernel Kaggle cho AH1 pha B2: ba ô đầu lấy nguyên từ kernel B1 v2 (cùng dataset, cùng mã), ô cuối chạy measure rồi select. CHỈ dựng tệp, không đẩy."""
import base64, hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
nb = json.loads((H / "k_b1/ah1-b1-28-12.ipynb").read_text(encoding="utf-8"))
B1 = H / "out_v2/ah1_b"
ms = hashlib.sha256((B1 / "manifest.json").read_bytes()).hexdigest()
assert json.loads((B1 / "probe.json").read_text(encoding="utf-8"))["ms"] == ms
code = json.loads((B1 / "manifest.json").read_text(encoding="utf-8"))["code"]
for n, h in code.items():
    assert hashlib.sha256((H / "ds" / n).read_bytes()).hexdigest() == h == hashlib.sha256((H.parent / n).read_bytes()).hexdigest(), n
TEP = {n: base64.b64encode((B1 / n).read_bytes()).decode() for n in ("manifest.json", "probe.json")}
c3 = f'''import base64
O = f"{{W}}/ah1_b"; os.makedirs(O, exist_ok=True)
for f, b in {TEP!r}.items(): open(f"{{O}}/{{f}}", "wb").write(base64.b64decode(b))
assert sha(f"{{O}}/manifest.json") == "{ms}"
def song_song(n, tran=7200):
    """Moi GPU mot nua tap B. Mot tien trinh loi thi dung ca hai."""
    t0, P, moc = time.time(), [], 0
    for i in range(n):
        P.append(subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/ah1.py", "measure", "--approved-b2", "--resume", "--shard", f"{{i}}/{{n}}", "--repo", R, "--data", D, "--processor", Q,
            "--merged", M, "--adapter", f"{{D}}/sft_final", "--device", "cuda:0", "--out", O], cwd=W, stdout=open(f"{{W}}/b2_{{i}}.log", "w"), stderr=subprocess.STDOUT, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(i)}}))
    while any(p.poll() is None for p in P):
        time.sleep(5)
        if time.time() - moc > 60:
            moc = time.time()
            for i in range(n):
                L = [l.strip() for l in open(f"{{W}}/b2_{{i}}.log", errors="ignore") if l.strip()]
                print(f"{{(time.time()-T_NB)/60:5.1f}} phut · GPU {{i}} · {{L[-1][:200] if L else 'chua co dong'}}", flush=True)
        if any(p.poll() not in (None, 0) for p in P) or time.time() - t0 > tran:
            print("DUNG CA HAI: loi hoac qua tran gio", flush=True)
            for p in P:
                if p.poll() is None: p.terminate()
            for p in P: p.wait()
    for i, p in enumerate(P): print(f"--- b2_{{i}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/b2_{{i}}.log", errors="ignore").read()[-3000:], flush=True)
    return all(p.returncode == 0 for p in P)
import torch
N = min(2, torch.cuda.device_count()); print("so GPU", N, flush=True)
OK = song_song(N) and chay("select", "select", "--repo", R, "--run", O)
with zipfile.ZipFile(f"{{W}}/ah1_b2_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{{O}}/*") + glob.glob(f"{{W}}/*.log") + glob.glob(f"{{W}}/audit/*"): z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{{W}}/ah1_b2_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem b2_*.log, select.log"
'''
compile(c3, "o3", "exec")
nb["cells"][3]["source"] = c3.splitlines(keepends=True)
K, T = H / "k_b2", "ah1-b2-28-12"
K.mkdir(exist_ok=True)
(K / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
m = json.loads((H / "k_b1/kernel-metadata.json").read_text())
m.update(id=m["id"].split("/")[0] + "/" + T, title=T, code_file=f"{T}.ipynb")
(K / "kernel-metadata.json").write_text(json.dumps(m, indent=1))
print("ok", T, "· manifest", ms[:12], "· chưa đẩy")
````

END-OUTPUT-AH1-2812-v1
