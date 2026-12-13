# ACTION H0: cổng chẩn đoán cho hướng huấn luyện với lịch sử tự sinh (12/12/2026)

Hướng thứ hai trong `report/338` §4, chạy sau khi cổng L1 của hướng người nghe không đạt (12/12, `report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md` §6.2).
User 12/12: "Vậy thôi cứ chạy trước đi" (sau khi nghe ước lượng xác suất và cách bảo vệ).

## 1. Câu hỏi

Ô `history` trong câu nhắc là câu chuẩn của các bước trước. Khi thay bằng câu mô hình tự viết (26/10, `report/320` §7,
`runs/tuantu/`), exec tụt S1 59,11 → 54,96 (−4,15 [−5,35; −2,99]) và ck500 60,65 → 56,44 (−4,21). Phần hụt này có hai nguồn:
- **mất thông tin**: câu tự sinh không cho biết đúng bước trước đã làm gì;
- **dẫn lệch**: câu tự sinh sai kéo mô hình đi sai (mô hình tin lịch sử hơn màn hình).

Train với lịch sử tự sinh (scheduled sampling, Bengio et al. NIPS 2015; DAgger, Ross et al. AISTATS 2011) chủ yếu chữa được
phần thứ hai: mô hình học bớt tin lịch sử khi lịch sử không khớp màn hình. H0 đo phần thứ hai bằng một phép so rẻ, chỉ suy luận:
chấm lại mô hình với **lịch sử rỗng**. Mô hình không nhìn lịch sử thì không bị lịch sử sai dẫn lệch, nên
**D = exec(lịch sử rỗng) − exec(lịch sử tự sinh)** là phần tối thiểu mô hình lấy lại được chỉ bằng cách học bỏ qua lịch sử sai.

## 2. Thiết kế

- 4.463 bước chạm của tập kiểm, exec chấm UGround như mọi lượt test (gieo tệp thô cũ → `score_run.py` → kiểm tái lập).
- Mã: `harness/gen_h0.py` = bản chép `gen_test_grpo.py` thêm `--history gold|rong|k1` và `--part i/n` (chia một lượt cho hai GPU).
  Tự kiểm máy nhà: câu nhắc `gold` khớp `gen_test_grpo.py` 4.463/4.463; `rong` đổi 3.870 câu nhắc (593 bước không có lịch
  sử); `k1` đổi 3.021 (`prompt_body` vốn chỉ đọc 3 câu cuối). Trên Kaggle thêm phép kiểm `gen_h0 --history gold --n 20` trùng S1 ≥ 16/20.
- Builder `_bundles/h0/make_h0.py` (chép phần môi trường, kit, kiểm bộ chấm, kiểm hoà của `make_test_nb2.py`).

| lượt | mô hình | lịch sử | kernel |
|---|---|---|---|
| s1_rong | S1/101 | rỗng | `trangphuongngoc/h0-t2-a` (trang2, đẩy 04:18 12/12, chia 2 GPU, trần 3,3 h) |
| ck500_rong | ck500 | rỗng | `uyenle0712/h0-u-b` (đẩy sau 07:00 12/12, mỗi lượt một GPU, trần 6 h) |
| s1_k1 | S1/101 | chỉ câu chuẩn cuối | như trên |

Số đã có, không chạy lại: lịch sử chuẩn (`runs/score_s1_seed101_raw.jsonl`, `runs/grpo_spice/score_ck500_test_raw.jsonl`) và lịch sử
tự sinh (`runs/tuantu/cham/out/score_moi_{s1,ck500}_raw.jsonl`).

## 3. Luật quyết định (ghi trước khi có số)

So ghép cặp trên 4.463 bước chạm, KTC95 bootstrap cụm app (B = 10.000). Phép so chính là của S1, vì bước train kế tiếp (H1) đi từ S1.

- **ĐẠT (đi tiếp H1)**: D_S1 = exec(S1 rỗng) − exec(S1 tự sinh) ≥ +1,0 và KTC95 loại 0. Khi đó lịch sử sai đang dẫn lệch ít nhất
  1 điểm, H1 có phần chắc chắn lấy lại được.
- **Không đạt**: D_S1 < +1,0 hoặc KTC phủ 0. Phần hụt chủ yếu là mất thông tin; H1 chỉ còn trông vào việc mô hình học dùng phần
  đúng của lịch sử nhiễu, kỳ vọng thấp ⇒ ghi kết quả, báo user, không tự chạy H1.
- Báo kèm (không dùng để quyết): exec(S1 rỗng) − exec(S1 chuẩn) = giá trị thông tin của lịch sử; exec(S1 k1) − exec(S1 chuẩn) =
  phần thông tin nằm ngoài câu cuối (định hướng H1 nên làm nhiễu vị trí nào); cùng các phép so cho ck500; tách theo vị trí bước.

## 4. Thiết kế H1 dự kiến (chỉ chạy khi H0 đạt và user đồng ý)

SFT tiếp từ S1 trên đúng 1.000 câu nhắc ck500, công thức SFT tiếp, khác duy nhất: ô lịch sử thay bằng câu S1 tự sinh (lấy mẫu
nhiệt độ hoặc điểm lưu sớm để tỉ lệ lỗi gần mức trên test) với xác suất tăng từ 0 lên 0,5; đích luôn là câu chuẩn bước hiện tại.
Nhánh so sánh có sẵn: SFT tiếp (lịch sử chuẩn), test 60,16. Chấm cả lịch sử chuẩn lẫn lịch sử tự sinh, báo cạnh nhau.

## 5. Kết quả

### 5.1. Chạy (12–13/12/2026)

| lượt | kernel | sinh | chấm |
|---|---|---|---|
| s1_rong | `trangphuongngoc/h0-t2-a` (trần 3,3 h) + `trangphuongngoc/h0-t2-cn` (chấm nốt 1.716 bước, `_bundles/h0/make_cham_not.py`) | 4.463 câu, 20 câu rỗng | 2.747 + 1.716 bước, kiểm dùng lại 40/40 |
| s1_k1 | `uyenle0712/h0-u-b` | 4.463 câu, 1 câu rỗng | dùng lại 3.299 bước, kiểm dùng lại 40/40 |
| ck500_rong | `uyenle0712/h0-u-b` (cắt ở trần 6 h, chấm 3.557) + `uyenle0712/h0-u-cn` (chấm nốt 906 bước) | 4.463 câu, 6 câu rỗng | đang chấm nốt (13/12) |

Mọi kernel: kiểm bộ chấm 10/10; kiểm hoà 16/20 ở cả `gen_test_grpo` lẫn `gen_h0 --history gold`, hai đường trùng nhau 20/20 (smoke `uyenle0712/h0-u-smoke`). Log ghi đúng `lịch sử rong` / `lịch sử k1` và đúng điểm lưu. Lượt tự sinh 26/10 chỉ chấm bước có câu đổi (S1 2.672, ck500 2.603 dòng); `harness/doc_h0.py` gộp với tệp thô lượt chuẩn và tái lập đúng 54,96 / 56,44, cùng ck500 − S1 = +1,55 [+0,80; +2,33].

### 5.2. Kết quả (4.463 bước chạm, bootstrap cụm app B = 10.000; `runs/h0/doc_h0.json`)

| S1/101 | exec | action_ok | − lịch sử chuẩn | − lịch sử tự sinh |
|---|---|---|---|---|
| lịch sử chuẩn (3 câu cuối) | 59,11 | 94,35 | - | +4,15 [+2,99; +5,35] |
| chỉ câu chuẩn cuối (k1) | 57,47 | 93,95 | −1,64 [−2,45; −0,84] | +2,51 [+1,35; +3,72] |
| lịch sử tự sinh | 54,96 | 91,22 | −4,15 [−5,35; −2,99] | - |
| lịch sử rỗng | 39,95 | 96,68 | −19,16 [−21,12; −17,14] | **−15,01 [−16,88; −13,08]** |

**Luật §3: KHÔNG ĐẠT.** D_S1 = exec(S1 rỗng) − exec(S1 tự sinh) = **−15,01 [−16,88; −13,08]** (hơn/kém 190/860 bước, p = 3e−102), xa dưới ngưỡng +1,0.

Tách theo số câu lịch sử của bước (exec S1 rỗng / tự sinh / chuẩn):

| số câu lịch sử | n | rỗng | tự sinh | k1 | chuẩn |
|---|---|---|---|---|---|
| 0 | 593 | 56,3 | 56,3 | 56,3 | 56,3 |
| 1 | 849 | 46,9 | 58,1 | 60,2 | 60,4 |
| 2 | 703 | 43,0 | 56,5 | 59,0 | 59,0 |
| 3 | 589 | 36,7 | 54,2 | 58,1 | 58,9 |
| ≥ 4 | 1.729 | 30,8 | 52,6 | 55,7 | 59,5 |

Đọc:
- Lịch sử là nguồn thông tin lớn nhất của câu nhắc sau màn hình: bỏ hẳn lịch sử mất 19 điểm, mất càng nhiều khi bước càng sâu (≥ 4 câu: 59,5 → 30,8). Phần mất này gần như toàn bộ là chọn sai phần tử (−861 bước, loại thao tác +6 bước): không có lịch sử, mô hình không biết đã làm tới đâu và quay lại bước đầu: trên 3.870 bước chạm có lịch sử, câu bắt đầu bằng "Open" chiếm 30,3% (1.173 câu) khi lịch sử rỗng, so với 0,7% (29) khi lịch sử chuẩn và 0,7% (28) khi k1.
- Câu tự sinh giữ được phần lớn thông tin đó: tự sinh hơn rỗng 15 điểm. Số đo chỉ cho thấy lịch sử tự sinh vẫn tốt hơn hẳn không có lịch sử, nên dạy mô hình bỏ qua lịch sử không gỡ được phần hụt; không tách được bao nhiêu trong 4,15 điểm là mất thông tin, bao nhiêu là bị câu sai dẫn lệch (tự sinh đúng loại thao tác 91,22, thấp hơn rỗng 96,68, nên có phần dẫn lệch ở cổng loại). Theo luật §3, H1 (train với lịch sử tự sinh) chỉ còn trông vào việc mô hình học dùng phần đúng của lịch sử nhiễu ⇒ kỳ vọng thấp, **không tự chạy H1**.
- Riêng câu cuối mang phần lớn thông tin: k1 chỉ thấp hơn lịch sử chuẩn 1,64, và chỉ rõ ở bước ≥ 4 (55,7 so với 59,5). Chỉ đưa câu chuẩn cuối vẫn hơn đưa ba câu tự sinh +2,51 ⇒ chất lượng câu gần nhất quan trọng hơn độ dài lịch sử.
- Vì bước 0 không đổi (56,3 ở mọi lượt), đây là kiểm chéo tự nhiên: câu nhắc không có lịch sử thì bốn lượt cho cùng số.
- Lịch sử rỗng làm action_ok bước chạm **tăng** (96,68 so với 94,35, +47 bước loại so với tự sinh): khi không có lịch sử mô hình nghiêng về câu chạm. Không dùng được, vì phần tử sai nặng.

### 5.3. ck500

Chấm nốt ở `uyenle0712/h0-u-cn` (13/12, kiểm bộ chấm 10/10, đủ 4.463 bước; tệp thô `runs/h0/ck500_rong_cn/`).

| ck500 | exec | − lịch sử chuẩn | − lịch sử tự sinh | ck500 − S1 cùng lịch sử |
|---|---|---|---|---|
| lịch sử chuẩn | 60,65 | - | +4,21 [+3,13; +5,33] | +1,55 [+0,80; +2,33] |
| lịch sử tự sinh | 56,44 | −4,21 [−5,33; −3,13] | - | +1,48 [+0,54; +2,43] |
| lịch sử rỗng | 41,03 | −19,63 [−21,70; −17,56] | −15,42 [−17,38; −13,46] | **+1,08 [+0,33; +1,85]** p = 0,003 |

- ck500 chịu ảnh hưởng của lịch sử y như S1 (mất 19,6 điểm khi bỏ lịch sử, S1 mất 19,2). Kết luận H0 không đổi vì luật dựa trên S1.
- ck500 hơn S1 có ý nghĩa ở cả ba kiểu lịch sử. Khi lịch sử rỗng: hơn/kém 146/98 bước, loại thao tác +21, phần tử +27.
- Bước đầu tác vụ (593 bước) của ck500 lệch nhẹ giữa các lượt (59,2 so với 59,4) vì câu nhắc như nhau nhưng kiểm hoà chỉ 16/20; S1 thì trùng.

