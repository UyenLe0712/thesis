# -*- coding: utf-8 -*-
"""Lắp OUTPUT từ nhật ký thật và mã nguyên văn. Chạy: python -B lap_bao_cao.py"""
import hashlib
from pathlib import Path
W = Path(__file__).resolve().parent
log = lambda n: (W / "log" / n).read_text(encoding="utf-8").strip()
MA = ["reference_ah1.py", "reference_math.py", "ah1.py", "ah1_data.py", "ah1_math.py", "ah1_moc.py", "ah1_chay.py", "ah1_sum.py", "ah1_qwen.py", "ah1_gia.py", "ah1_test.py",
      "kiem_that.py", "kiem_fp16.py", "doc_b1.py", "doc_b2.py", "kaggle_b1/make_nb.py", "kaggle_b1/make_nb_b2.py"]
sha = lambda p: hashlib.sha256((W / p).read_bytes()).hexdigest()
st = "\n".join(l for i in range(3) for l in log(f"st_{i}.log").splitlines())
assert st.count("\nPASS") == 21 and "FAIL §" not in st and "BLOCKED_" not in st
fp = log("fp16.log").splitlines()
B1 = W / "kaggle_b1/out_v2"
pb = "\n".join(l for l in (B1 / "probe.log").read_text(encoding="utf-8").strip().splitlines() if "Warning" not in l and "warnings.warn" not in l)
assert "PASS 21 · FAIL 0 · BLOCKED 0" in (B1 / "selftest.log").read_text(encoding="utf-8")
o = f"""AH1-2812-v1 | pha B2 (gồm cả A, B1) | XONG B2, DỪNG HẲN: d ngoài fold âm; không chạy B3 | Kaggle T4, khoảng 0,60 h hạn mức cho B1 và B2, 0 đồng | số khoá thật đã qua mô hình: 999 | cập nhật trọng số: không | DEV/test/CONFIRM: không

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
{log("doc_b2.log")}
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
{pb}
```

`python -B doc_b1.py probe.json`

```
{log("doc_b1.log")}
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
{log("reference.log").split(chr(10) + chr(10) + "real")[0]}
```

`python -B ah1.py audit --repo REPO --out WORK/audit`

```
{log("audit.log")}
```

`python -B -I reference_math.py`

```
{log("reference_math.log")}
```

## 4. Kiểm thử §4

`python -B ah1.py selftest --device cpu --repo REPO --phan i/3`, ba phần chạy song song. Bỏ `--phan` thì chạy cả bộ trong một tiến trình.

```
{st}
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
{log("summarize.log")}
```

Ở FP16 (`kiem_fp16.py`, 30 khoá giả) đường chạy cũng thông, mọi ngưỡng dừng của probe đều đạt:

```
{chr(10).join(l for l in fp if l.startswith(("[probe]", "ĐỌC", "Δghép")))}
```

Ở FP16, chênh OWN − COMMON của một khoá có thể lệch khỏi dự đoán bậc một khoảng 1e-3 nat/token do làm tròn. B1 đã đo mức nhiễu này trên Qwen thật, xem mục 1b.

## 6. Đường vào thật, không nạp mô hình

`python -B kiem_that.py REPO THƯ_MỤC_ẢNH_OCR SNAPSHOT_QWEN`

```
{log("kiem_that.log").split(chr(10) + chr(10) + "real")[0]}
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
{chr(10).join(sha(m) + "  " + m for m in MA)}
```

## Phụ lục B. Mã nguyên văn

""" + "\n".join(f"### {m}\n\n````python\n{(W / m).read_text(encoding='utf-8').rstrip()}\n````\n" for m in MA) + "\nEND-OUTPUT-AH1-2812-v1\n"
p = W.parent / "OUTPUT_GHEP_DAU_ATTENTION_28_12_2026.md"
p.write_text(o, encoding="utf-8")
print(p, len(o.splitlines()), "dòng", p.stat().st_size // 1024, "KB")
