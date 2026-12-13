# ACTION L1: lọc mẫu tự sinh bằng người nghe rồi SFT tiếp từ S1 (11/12/2026)

Cổng thứ hai của hướng "người nghe làm tín hiệu huấn luyện" (`report/338` §4). L0 đạt ngày 11/12 (`report/ACTION_L0_NGUOI_NGHE_10_12_2026.md`
§5): khi chọn câu có điểm vàng, người nghe Qwen2.5-VL-3B gốc chọn được câu tốt hơn SPICE (+4,02 [val]) nhưng chỉ ngang CIDEr-D.
L1 hỏi câu thật: train trên câu người nghe chọn có cho mô hình tốt hơn train trên câu SPICE hay CIDEr-D chọn không.

## 1. Hướng gần nhất đã thử

RAFT từ ck500 (report/314): best-of-8 theo SPICE rồi SFT tiếp, test exec −0,43 so ck500 (p=0,046), 0/7 độ đo văn bản hơn.
L1 khác ở ba điểm: (1) bộ lọc là người nghe, nhắm thẳng vào việc gọi đúng phần tử, chỗ SPICE yếu; (2) xuất phát từ S1, không
từ ck500; (3) có nhánh so sánh cùng công thức lọc bằng SPICE và CIDEr-D, nên tách được phần đóng góp của người nghe.

## 2. Thiết kế

- Câu nhắc: đúng 1.000 câu nhắc của ck500, cùng thứ tự (630 bước chạm, 370 bước không chạm).
- Ứng viên: S1/101 sinh 1 câu greedy + 8 câu lấy mẫu (nhiệt độ 1,0, như C1 và L0). Bỏ câu rỗng, câu trùng giữ k nhỏ nhất.
- Công thức SFT: **nguyên** công thức SFT tiếp (S1 hoà + LoRA mới cùng cỡ, 2 câu nhắc/bước, lr 1e-5, warmup 10, hạt 101,
  mỗi câu nhắc thấy đúng một lần). Khác duy nhất: đích là câu tự sinh đã chọn, và chỉ giữ câu nhắc có câu đích.
- Người nghe: Qwen2.5-VL-3B-Instruct gốc, đóng băng, câu nhắc `diem`, độ phân giải của policy (biến thể L0 chọn); dừng sinh
  ngay sau toạ độ (greedy nên toạ độ trùng bản chạy hết). "Trúng" = đúng tiêu chí exec (`score_step`).

## 3. Luật chọn đích (ghi trước khi có số)

Cổng chung F = đúng loại thao tác (`canon_action`, strict_back) ∧ không đảo nghĩa bật/tắt so với câu chuẩn.

| nhánh | bước chạm | bước không chạm |
|---|---|---|
| **nghe** | trong F, câu SPICE cao nhất mà người nghe trỏ trúng (đọc theo SPICE giảm dần, dừng ở câu trúng đầu tiên) | như spice |
| spice | trong F, SPICE cao nhất | trong F, SPICE cao nhất |
| cider | trong F, CIDEr-D cao nhất (df từ 4.000 câu chuẩn, như lượt GRPO + CIDEr-D) | như bước chạm |

F rỗng, hoặc ở nhánh nghe không câu nào trúng ⇒ bỏ câu nhắc khỏi nhánh đó. Hoà lấy k nhỏ. Nhánh nghe và spice chỉ khác nhau
ở bộ lọc người nghe trên bước chạm.

## 4. Luật quyết định (ghi trước khi có số test)

Chấm cả ba nhánh trên test 4.463 bước chạm (exec, UGround), không chọn trên val vì không có siêu tham số nào để chọn.
- So chính: **nghe − spice** (tách đúng phần người nghe). So phụ: nghe − cider, nghe − SFT tiếp (60,16), nghe − ck500 (60,65),
  nghe − S1/101.
- **ĐẠT** (đi tiếp L2, GRPO thưởng SPICE có cổng người nghe): nghe − spice có KTC95 loại 0 về phía dương **và** nghe − cider ≥ 0.
- **MẠNH**: ĐẠT và nghe − ck500 > 0.
- Không ĐẠT ⇒ ghi là kết quả âm, dừng hướng người nghe, chuyển sang hướng lịch sử tự sinh (report/338 §4).
- Báo kèm: độ đo văn bản 7 cột, Phi-4 SoM, bước không chạm (strict_back), số câu nhắc giữ lại mỗi nhánh.

## 5. Chạy

- Gói: `harness/l1_dung.py` (máy nhà, chỉ đọc tệp) → `_bundles/l1_loc/ds/` (dataset `trangphngngc/l1-loc`). 2/630 bước chạm
  thiếu cây trợ năng (Voronoi lùi về luật hình chữ nhật, như kit DEV-v3).
- Kernel 1 `trangphngngc/l1-loc-sft` (2 × T4, đẩy **09:21 11/12**, trần 11,3 h, `_bundles/l1_loc/make_k.py`): tự kiểm SPICE, luật
  chọn đích trên dữ liệu giả, bọc SFT → hoà S1 → sinh mẫu (`harness/l1_mau.py`) → SPICE/CIDEr-D/cổng loại → người nghe
  (`harness/l1_chon.py`) → chọn đích → SFT ba nhánh (`harness/l1_sft.py`, bọc nguyên `sft_tiep.py`). Ước [suy] 5 đến 6 h.
- Kernel 1 XONG (6,60 h, tải về `runs/l1_loc/`; số thật ở `runs/l1_loc/l1/`, còn `runs/l1_loc/thu_chon/` là dữ liệu giả của phép tự kiểm).
- Kernel 2a `trangphuongngoc/l1-test-t2` (trang2, **đẩy 20:47 11/12**, trần 7,2 h, `_bundles/luoi/k_l1-test-t2/`): nhánh nghe +
  spice (phép so chính), mỗi nhánh một GPU, ước [suy] ~3,8 h. Adapter qua dataset `trangphuongngoc/l1-adapters` (tìm theo md5);
  `thesis-score`, `sft-colab-kit` của trang2 đã có từ 27/11. Kiểm bộ chấm + kiểm hoà như lượt lưới.
- Kernel 2b `trangphngngc/l1-test-t-c` (nhánh cider, `_bundles/luoi/k_l1-test-t-c/`, đọc adapter qua `kernel_sources` l1-loc-sft,
  trần 6 h) **chưa đẩy**: trang hết hạn mức, làm mới 07:00 VN 12/12.
- Kernel 3 `uyenle0712/l1-nt-u` (bước không chạm 2.495 bước, nghe + spice, `_bundles/luoi/k_l1-nt-u/`, trần 2,45 h),
  đẩy 21:19 VN 11/12 để dùng nốt 2,72 h của uyenle trước khi làm mới. Ảnh không chạm lấy từ `harness/dg1_cache/test_ac/images`
  theo đúng luật `--non-tap` của `gen_test_grpo.py`, up ở dataset `uyenle0712/l1-nt-ds`. Nhánh cider không chạm chạy sau.

## 6. Kết quả

### 6.1 Chọn đích và train (kernel 1, [đo])

| | nghe | spice | cider |
|---|---|---|---|
| câu nhắc có đích | **811** | 985 | 985 |
| trong đó bước chạm | 450 | 624 | 624 |
| bước SFT (2 câu nhắc/bước) | **405** | 492 | 492 |
| đích là câu greedy | 60,2% | 60,7% | 52,7% |
| đích trùng câu chuẩn | 44,1% | 41,8% | 44,3% |
| SPICE TB của đích | 0,783 | 0,769 | 0,725 |
| CIDEr-D TB của đích | 6,92 | 6,64 | 7,15 |
| số từ TB (câu chuẩn 7,19) | 7,14 | 7,05 | 7,09 |
| md5 adapter | `7e2b9051…` | `a8120cf4…` | `4c3437c2…` |

- F rỗng ở 15/1.000 câu nhắc (không câu nào đúng loại thao tác) ⇒ bỏ khỏi cả ba nhánh.
- Người nghe đọc 1.592 lượt trên 624 bước chạm; **174 bước chạm không câu nào trúng** ⇒ nhánh nghe bỏ 174 câu nhắc.
  Trên 450 bước còn lại, đích nghe khác đích spice chỉ ở **47 bước**, khác đích cider ở 137 bước.
- ⇒ Nhánh nghe khác nhánh spice chủ yếu ở chỗ **bỏ 174 bước chạm khó** (đúng luật §3), không phải ở việc chọn câu khác.
  Nhánh nghe cũng train ít hơn 87 bước (405 so với 492). Hai điểm này phải khai cạnh số test.
- SFT: nghe 88,4 phút, spice 111,0, cider 109,8; 13,1–13,5 s/bước; đỉnh VRAM 10,93–10,94 GiB; dòng `[kiểm nhãn]` đúng ở cả ba.
- Một câu nhắc lẻ cuối bị bỏ ở mỗi nhánh (810 / 984 / 984 câu thật sự train).

### 6.2 Test (12/12/2026, [đo])

Kernel 2a xong (nghe 3,50 h, spice 3,53 h sinh câu; kiểm bộ chấm 10/10, kiểm hoà 16/20); kernel 3 xong (bước không chạm,
2,00 h và 1,93 h). Đọc bằng `harness/doc_l1_test.py` (máy nhà, 2 phút; tự kiểm ck500 − S1/101 tái lập +1,55 [+0,80; +2,33])
→ `runs/l1_loc/doc_test_l1.json`. KTC95 bootstrap cụm app, B = 10.000; p là McNemar chính xác.

**Bước chạm (4.463 bước, exec):**

| nhánh | exec | D.3 | AitW đầy đủ | đúng loại thao tác |
|---|---|---|---|---|
| L1 nghe | 59,42 | 65,83 | 75,15 | 94,76 |
| L1 spice | 60,00 | 66,57 | 76,07 | 96,19 |
| SFT tiếp | 60,16 | 66,64 | 75,71 | 96,15 |
| ck500 | 60,65 | 67,02 | 76,25 | 95,97 |
| S1/101 | 59,11 | 65,49 | 74,37 | 94,35 |

| phép so | Δ exec [KTC95] | hơn/kém | p | phần đổi loại thao tác | phần đổi phần tử |
|---|---|---|---|---|---|
| **nghe − spice** (so chính) | **−0,58 [−1,04; −0,14]** | 38/64 | 0,013 | −26 bước | **+0 bước** |
| nghe − S1/101 | +0,31 [−0,30; +0,92] | 93/79 | 0,32 | +6 | +8 |
| nghe − SFT tiếp | −0,74 [−1,23; −0,25] | 54/87 | 0,007 | −25 | −8 |
| nghe − ck500 | −1,23 [−1,79; −0,69] | 44/99 | 5e−6 | −21 | −34 |
| nghe − A/A | −0,31 [−0,83; +0,20] | 63/77 | 0,27 | −12 | −2 |
| spice − S1/101 | +0,90 [+0,27; +1,54] | 117/77 | 0,005 | +33 | +7 |
| spice − SFT tiếp | −0,16 [−0,60; +0,30] | 56/63 | 0,58 | +1 | −8 |
| spice − ck500 | −0,65 [−1,22; −0,09] | 61/90 | 0,022 | +5 | −34 |

**Bước không chạm (2.495 bước, đúng loại thao tác, strict_back):** nghe 85,73 · spice 84,33 · SFT tiếp 84,49 · ck500 84,29 · S1 85,97.

| phép so | toàn bộ | scroll | navigate_back |
|---|---|---|---|
| nghe − spice | +1,40 [+0,78; +2,06] | +3,44 [+2,14; +4,90] | +3,33 [+1,45; +5,56] |
| nghe − S1/101 | −0,24 [−1,02; +0,53] | −2,38 [−3,57; −1,30] | +0,74 [−1,23; +2,90] |
| nghe − ck500 | +1,44 [+0,68; +2,24] | +3,84 [+2,30; +5,46] | +6,67 [+3,76; +9,89] |
| spice − S1/101 | −1,64 [−2,63; −0,67] | −5,83 [−7,83; −4,03] | −2,59 [−5,56; +0,37] |

**Phán quyết theo §4: KHÔNG ĐẠT.** nghe − spice âm có ý nghĩa, nên kết quả nhánh cider không đổi được kết luận ⇒ không chạy
test cider (kernel 2b không đẩy). Dừng hướng người nghe làm tín hiệu huấn luyện, chuyển sang hướng lịch sử tự sinh.

Đọc cơ chế:
- Phần người nghe nhắm tới (gọi đúng phần tử) đóng góp **0 bước** vào nghe − spice. Toàn bộ −26 bước đến từ loại thao tác.
- Nghe thua loại thao tác ở bước chạm nhưng hơn ở bước không chạm (+1,40*). Cùng một nguyên nhân [suy]: nhánh nghe bỏ 174 câu
  nhắc chạm (§6.1) nên tỉ lệ câu nhắc không chạm trong dữ liệu train tăng từ 36,6% (361/985) lên 44,5% (361/811), mô hình nghiêng
  về câu không chạm. Đây là hiệu ứng trộn dữ liệu, không phải chất lượng câu người nghe chọn.
- Trên 450 bước chạm còn lại, đích nghe chỉ khác đích spice ở 47 bước ⇒ phép lọc bằng người nghe gần như không đổi dữ liệu.
  Biến thể "giữ 174 câu nhắc bằng đích spice" sẽ chỉ khác nhánh spice ở 47 câu nhắc; với phần tử +0 bước thì không đáng chạy.
- Tự sinh + lọc SPICE (nhánh spice) cho kết quả ngang SFT tiếp trên câu chuẩn (−0,16 ns) và hơn S1 +0,90*, không hơn được.
