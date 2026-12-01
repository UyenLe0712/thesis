# Tình trạng Kaggle đợt B5 + trục thưởng — cập nhật 21/11/2026 07:00 VN

Đọc file này trước khi đẩy kernel mới hoặc nối tiếp. Runbook lệnh: `_bundles/luoi/CHAY_B5.md`.
Thiết kế: `slides/ACTION_4_THUAT_TOAN_RL_2025_SO_VOI_GRPO_20_11_2026.md` mục 12. Danh sách việc: `report/336`.
Mọi lượt: seed 101, xuất phát S1 hoà + LoRA mới, 1.000 câu nhắc ck500, G 8, lr 1e-5, β 0,04.
⚠️ Mọi mã/kernel ở đây **chưa commit git** (`harness/grpo_moi_b5.py`, `harness/grpo_dapo_ds.py`, `_bundles/luoi/k_luoi-*`, `make_nb.py`, `make_kit.py`).

## 1. Kernel theo tài khoản

| tài khoản (`kg …`) | kernel | GPU0 · GPU1 | trạng thái 21/11 06:47 | dự kiến dừng |
|---|---|---|---|---|
| uyenle (`uyenle0712`) | `luoi-rw-u-1` | GRPO + chrF · GRPO + BLEU-4 | ✅ COMPLETE | — |
| trang (`trangphngngc`) | `luoi-rw-t-1` | GRPO + SPIDEr · GRPO + BERTScore | ✅ COMPLETE | — |
| trang | `luoi-b5-t-1` | 6a Dr.GRPO đầy đủ · 6b DAPO lấy mẫu động (eps 0,28) | ▶️ RUNNING | ~08:50 |
| trang2 (`trangphuongngoc`) | `luoi-b5-t2-1` | 3 GRPO μ=2 (`mu2g`) · 4 GSPO (`s1000g`), 1.000 bước | ▶️ RUNNING | ~08:50 |
| trang2 | `luoi-dpoon-t2-1` | DPO trực tuyến | ▶️ RUNNING | ~09:15 |

Đã chết / huỷ (không có điểm lưu, đừng chạy lại nguyên trạng):
- `luoi-b5-pb-t2` (probe DAPO): user bảo huỷ, đã `kernels delete`.
- `luoi-b5-pb-u`, `luoi-b5-u-1`, `luoi-b5p8-t-1`, `luoi-b5g-u-1`, `luoi-b5r-t-1` (lô lớn grpo_lon / rpp): **chết RAM (-9)** 6–8 phút sau khi bắt đầu, kể cả khi chạy một tiến trình. Xem mục 3.

## 2. Kết quả hai kernel đã xong (log ở `runs/luoi/20_11/<kernel>/`)

| lượt | điểm lưu cuối | thưởng TB 25 bước đầu → cuối | KL TB / max |
|---|---|---|---|
| GRPO + chrF (`grpo_chrf_101`) | ck175 | 0,591 → 0,625 | 0,012 / 0,098 |
| GRPO + BLEU-4 (`grpo_bleu4_101`) | ck200 | 0,474 → 0,571 | 0,010 / 0,147 |
| GRPO + SPIDEr (`grpo_spider_101`) | ck125 | 0,464 → 0,453 (phẳng) | 0,001 / 0,006 |
| GRPO + BERTScore (`grpo_bertscore_101`) | ck125 | 0,646 → 0,659 | 0,002 / 0,014 |

Dừng do trần giờ, không lỗi. Chưa lượt nào tới 500 bước ⇒ phải nối tiếp. SPIDEr chậm nhất (~125 bước / 5,8 h).

## 3. Lỗi RAM của lô lớn (B5: grpo_lon, rpp) — đã sửa mã 29/11 (§17), chưa chạy lại

TRL tiền xử lý cả lô sinh 128 ảnh một lần. Đo máy nhà (Qwen2VLImageProcessorPil, ảnh 1080×2400):
16 ảnh 1,52 GB · 64 ảnh 4,83 GB / 108 s · 128 ảnh 9,83 GB / 342 s.
Hướng sửa (chưa làm, **user chưa đồng ý**): sinh theo lô nhỏ rồi gộp nhiều lô vào một bước tối ưu; rpp cần std trên cả lô 128 nên phải tự giữ đệm thưởng. Hoặc giảm RAM bước tiền xử lý.

## 4. Việc kế

1. **Sau 07:00 21/11 (hạn mức đã làm mới):** đẩy nối tiếp
   - uyenle: `luoi-rw-u-2` (chrF + BLEU-4) trỏ `uyenle0712/luoi-rw-u-1`;
   - trang: `luoi-rw-t-2` (SPIDEr + BERTScore) trỏ `trangphngngc/luoi-rw-t-1` — trang chỉ còn 1 suất vì `luoi-b5-t-1` đang chạy.
   - uyenle còn 1 suất trống: chưa có việc (B5 lô lớn chờ sửa mã).
2. Khi `luoi-b5-t-1`, `luoi-b5-t2-1`, `luoi-dpoon-t2-1` dừng: tải log về `runs/luoi/20_11/<kernel>`, kiểm tốc độ, thưởng, KL; DAPO: số lần bù > 0, tỉ lệ nhóm hoà trong (0; 1). Rồi nối tiếp `…-2` theo CHAY_B5.md.
3. Mọi lượt nối tiếp: log **phải** có `[tiếp từ] …/checkpoint-N` và `[nạp default] … |lora_B| 0.0000 → x>0`. Thiếu là quay về S1: dừng.
4. Xong train: chấm test, thêm số vào `harness/bang_tong_hop.py` (report/334), cập nhật `report/HUONG_DA_THU.md` và `report/320`.

## 5. Luật vận hành nhắc lại

- Tối đa 2 phiên GPU/tài khoản; notebook T4×2 chạy 2 lượt (mỗi GPU một lượt); hạn mức tính theo giờ phiên; làm mới 00:00 UTC = 07:00 VN.
- Không có lệnh huỷ kernel (chỉ `kernels delete -y`, mất log). `kernels logs` rỗng khi đang chạy; log/output chỉ lấy được sau khi dừng.
- Đọc giờ bằng `TZ='Asia/Ho_Chi_Minh' date`. Không in khoá Kaggle.

## 6. Cập nhật 21/11 ~07:15 VN

- Sửa `harness/grpo_moi_b5.py` (md5 nay `bb57daf6…`): ép `dataloader_num_workers=0` qua `CD.OVERRIDE` cho grpo_lon/rpp. Selftest công thức đạt. Kit uyenle đã đẩy version mới (kit trang/trang2 CHƯA dựng lại).
- Đẩy `uyenle0712/luoi-b5rp8-u-1`: **REINFORCE++ lô 64** (`rpp:spice:101:b5p=8,tag=p8`, 125 bước, một lượt/notebook, CAT_H 10,8). Đánh đổi: std tính trên 64 câu, phải khai. Đối chứng `grpo_lon:spice:101:b5p=8,tag=p8` chưa đẩy (chờ suất trống sau ~08:50).
- Đẩy nối tiếp `uyenle0712/luoi-rw-u-2` (chrF + BLEU-4, trỏ rw-u-1) và `trangphngngc/luoi-rw-t-2` (SPIDEr + BERTScore, trỏ rw-t-1), CAT_H 10,8. Khi xong kiểm `[nạp default] … → x>0`.
- Đang chạy đủ 6 phiên: uyenle (b5rp8-u-1, rw-u-2) · trang (b5-t-1, rw-t-2) · trang2 (b5-t2-1, dpoon-t2-1).

## 7. Cập nhật 21/11 ~10:00 VN — kết quả phiên 1 của bốn thuật toán + DPO trực tuyến

Log ở `runs/luoi/20_11/<kernel>/`. Thưởng = TB 25 bước đầu → 25 bước cuối (SPICE).

| lượt | kernel | điểm lưu cuối | thưởng | KL TB / max | ghi chú |
|---|---|---|---|---|---|
| Dr.GRPO đầy đủ | b5-t-1 | ck250/500 | 0,467 → 0,512 | 0,005 / 0,043 | |
| DAPO lấy mẫu động | b5-t-1 | ck200/500 | 0,465 → 0,521 | 0,004 / 0,028 | nhóm hoà bị loại 118/568 = 20,8% (trong dải 0,15–0,35), lấy bù 84 lần ⇒ bộ lọc chạy đúng |
| GRPO μ=2 | b5-t2-1 | ck300/1.000 | 0,500 → 0,511 | 0,010 / 0,072 | clip 0 (bình thường với μ=2) |
| GSPO | b5-t2-1 | ck275/1.000 | 0,496 → 0,465 | 0,005 / 0,033 | clip_ratio vùng 0,19 → 0,36 (> 0, khoảng cắt hẹp hoạt động); thưởng chưa tăng |
| DPO trực tuyến | dpoon-t2-1 | ck225/500 | 0,486 → 0,504 | — | margin 0,006 → 0,116; ~170 s/bước |
| REINFORCE++ lô 64 | b5rp8-u-1 | ck6/125 | (6 bước) | — | **qua lỗi RAM** nhưng **OOM GPU** ở bước 7 (prefill khúc 8 chuỗi, 14,2/14,56 GiB); ~13 phút/bước ⇒ 125 bước ≈ 27 h |

grad_norm NaN lẻ tẻ (0–3 bước/lượt), thưởng không bị ảnh hưởng.

Đẩy tiếp ~09:50–10:00 (GIU_CK 3, CAT_H 10,8): `trangphngngc/luoi-b5-t-2` · `trangphuongngoc/luoi-b5-t2-2` · `trangphuongngoc/luoi-dpoon-t2-2` · `uyenle0712/luoi-b5rp8-u-2` (REINFORCE++ nối tiếp từ ck6, sau khi sửa `grpo_moi_b5.py` ép `--gen-chunk 4`, md5 `2d5e4ce2…`, kit uyenle đã đẩy lại). Khi xong kiểm `[tiếp từ]` + `[nạp default] … → x>0`.
Đang chạy đủ 6 phiên: uyenle (rw-u-2, b5rp8-u-2) · trang (rw-t-2, b5-t-2) · trang2 (b5-t2-2, dpoon-t2-2). Đối chứng GRPO lô lớn 64 (`grpo_lon:spice:101:b5p=8,tag=p8`) chưa có suất.

## 8. Cập nhật 21/11 ~21:30 VN — phiên 2 xong, đẩy phiên 3

Sáu kernel phiên 2 COMPLETE lúc ~18:00 (rw) và ~20:59 (còn lại). Mọi lượt có `[tiếp từ]` + `|lora_B| 0 → x>0`.

| lượt | điểm lưu cuối | còn |
|---|---|---|
| Dr.GRPO đầy đủ | **ck500/500 — xong train** | chấm test |
| DPO trực tuyến | ck450/500 | 50 bước |
| GRPO + BLEU-4 · + chrF | ck475 · ck450 /500 | 25 · 50 bước |
| GRPO + SPIDEr · + BERTScore | ck350 · ck375 /500 | 150 · 125 bước |
| DAPO lấy mẫu động | ck400/500 | 100 bước |
| GRPO μ=2 · GSPO | ck625 · ck600 /1.000 | ~400 bước |
| REINFORCE++ lô 64 | ck70/125 | 55 bước (~13 phút/bước) |

Hạn mức tới 28/11 (đo 21:10): uyenle 7,04 h · trang 8,33 h · trang2 8,35 h ⇒ không đủ cho mọi lượt + test (~50–60 h).
Ưu tiên tuần này: chạy nốt lượt ngắn rồi sinh câu test. Đẩy 21:30 (GIU_CK 3):
- `uyenle0712/luoi-rw-u-3` (chrF + BLEU-4, trỏ rw-u-2, CAT_H 3,5) → sau đó test hai lượt này trên uyenle (`make_test_nb2.py`, nối tiếp tuần sau nếu thiếu giờ).
- `trangphngngc/luoi-rw-t-3` (SPIDEr + BERTScore, trỏ rw-t-2, CAT_H 7,5).
- `trangphuongngoc/luoi-dpoon-t2-3` (DPO trực tuyến, trỏ dpoon-t2-2, CAT_H 3,5) → sau đó test DPO + Dr.GRPO trên trang2 (adapter Dr.GRPO ck500 phải upload thành dataset của trang2, notebook test tìm theo md5).
- Tuần 28/11: DAPO (trang), μ=2 + GSPO (trang2), REINFORCE++ (uyenle), test các lượt còn lại, rồi độ đo văn bản (kernel CPU).

Log + điểm lưu cuối ở `runs/luoi/20_11/<kernel>/`; thư mục phiên 1 đã xoá điểm lưu, giữ log + `trainer_state_last.json`.
⚠️ 21/11 lỡ xoá điểm lưu cuối của rw-t-2 ở máy nhà (lỗi sắp xếp đường dẫn có dấu `-`), đã tải lại từ output Kaggle. Script dọn đúng: `scratchpad/don.py` (đối chiếu `global_step`).

### 8b. Thưởng và KL sau phiên 2 (từ `trainer_state.json` điểm lưu cuối, gồm cả lịch sử phiên 1)

Thưởng = TB 25 bước đầu → 25 bước cuối (theo thước thưởng của từng lượt, không so được giữa các thước). KL = TB / max.

| lượt | điểm lưu | thưởng | KL TB / max |
|---|---|---|---|
| Dr.GRPO đầy đủ | ck500 | 0,467 → 0,520 | 0,014 / 0,095 |
| DAPO lấy mẫu động | ck400 | 0,465 → 0,486 | 0,021 / 0,211 |
| GRPO μ=2 | ck625 | 0,500 → 0,500 | 0,030 / **0,592** |
| GSPO | ck600 | 0,496 → 0,455 (giảm) | 0,010 / 0,083 |
| REINFORCE++ lô 64 | ck70 | 0,470 → 0,472 | 0,001 / 0,006 |
| DPO trực tuyến | ck450 | 0,486 → 0,511 | — (log không có KL) |
| GRPO + chrF | ck450 | 0,591 → 0,656 | 0,044 / **0,923** |
| GRPO + BLEU-4 | ck475 | 0,474 → 0,618 | 0,032 / 0,311 |
| GRPO + SPIDEr | ck350 | 0,464 → 0,500 | 0,018 / 0,158 |
| GRPO + BERTScore | ck375 | 0,646 → 0,685 | 0,021 / 0,236 |

⚠️ KL max của chrF (0,923) và μ=2 (0,592) cao hơn hẳn các lượt cũ (0,002–0,05); trước đây GRPO + chrF từ SFT-cont cũng trượt tiêu chí không chạm vì KL > 0,10 (report/333). Khi có số test, đọc kèm bước không chạm. GSPO thưởng giảm sau 600 bước. Chưa có số test nào.

## 9. Cập nhật 22/11 ~08:00 VN — phiên 3 xong

- `luoi-rw-u-3`, `luoi-rw-t-3`, `luoi-dpoon-t2-3` COMPLETE. Cả 5 lượt tới **ck500/500** (có `[tiếp từ]` đúng điểm lưu trước + `|lora_B| 0 → x>0`). Đã tải về `runs/luoi/20_11/<kernel>/`, chỉ giữ checkpoint-500.
- ⛔ `luoi-test-u-5` (bản 1) **ERROR sau 1 phút**: dataset `b5-ck-21-11` upload phẳng (mất thư mục con `drgrpo_full_spice_101/`), notebook tìm theo tên thư mục nên không thấy adapter. Tốn ~1 phút GPU. Đã vá `make_test_nb2.py`: không thấy theo tên thì tìm theo md5 trên mọi `adapter_model.safetensors`. Đẩy lại bản 2 lúc 07:55, CAT_H 4,4 (uyenle còn 4,99 h) ⇒ nhiều khả năng chưa đủ 4.463 bước, nối tiếp sau 28/11 bằng `PREV=uyenle0712/luoi-test-u-5`.
- 07:57 đẩy `trangphuongngoc/luoi-b5-t2-3` (μ=2 + GSPO, trỏ b5-t2-2, GIU_CK 3, CAT_H 5,4; notebook chỉ khác b5-t2-2 ở CAT_H). Nhịp phiên 2 ~30 bước/h ⇒ dự kiến tới ~ck775/750.
- trang còn 1,8 h: không đẩy DAPO (nhịp ~18 bước/h, lưu mỗi 25 bước ⇒ dễ không kịp lưu điểm nào).

| lượt | điểm lưu | thưởng (TB 25 đầu → 25 cuối) | KL TB / max |
|---|---|---|---|
| GRPO + chrF | ck500 | 0,591 → 0,708 | 0,048 / **0,923** |
| GRPO + BLEU-4 | ck500 | 0,474 → 0,578 | 0,033 / 0,311 |
| GRPO + SPIDEr | ck500 | 0,464 → 0,547 | 0,029 / 0,353 |
| GRPO + BERTScore | ck500 | 0,646 → 0,716 | 0,032 / **0,496** |
| DPO trực tuyến | ck500 | 0,486 → 0,510 | — |

Chờ test (6 lượt xong train: Dr.GRPO, DPO trực tuyến, chrF, BLEU-4, SPIDEr, BERTScore). Hạn mức không đủ tuần này; test các lượt này sau 28/11 (adapter phải upload thành dataset, nhớ `--dir-mode zip` hoặc dựa vào tìm theo md5).

## 10. 22/11 ~12:15 — `luoi-test-u-5` COMPLETE: Dr.GRPO có số test đủ 4.463

exec **60,00** · − ck500 **−0,65 [−1,11; −0,18]** p = 0,009 · − A/A +0,27 (ns) · − S1 +0,90 p = 0,006. Chi tiết report/320 §30, đã thêm vào `harness/bang_tong_hop.py` (report/334). Kịp đủ 4.463 bước trong trần 4,4 h (2,78 s/bước). Chưa chấm độ đo văn bản/không chạm.
`luoi-b5-t2-3` (μ=2 + GSPO) vẫn RUNNING, dự kiến ~13:30.
- 12:37 đẩy `trangphngngc/chu-drgrpo-22-11-cpu` (kernel CPU, không tốn giờ GPU): độ đo văn bản tập kiểm cho Dr.GRPO, kèm tính lại A/A để so cùng mã. Bundle `_bundles/chu_drgrpo_22_11/` (dataset `trangphngngc/chu-drgrpo-22-11`), script `chu_drgrpo_22_11.py` dựa trên `chu_match_17_11.py`; S1/ck500/SFT tiếp nạp cache điểm từng bước của chu-match-17-11 (đã chạy thử máy nhà: tái lập số đã lưu, ck500 − S1 SPICE +1,42). Ước ~1–1,5 h. Kết quả về `runs/luoi/20_11/chu_drgrpo/`.

## 11. 22/11 ~17:20 — chu-drgrpo và b5-t2-3 COMPLETE

- `chu-drgrpo-22-11-cpu`: độ đo văn bản Dr.GRPO xong, tự kiểm đạt; Dr.GRPO ngang ck500 ở cả 6 cột (KTC phủ 0), BLEU-4 thấp hơn A/A −0,88. Ghi report/320 §30, `bang_tong_hop.py`.
- `luoi-b5-t2-3`: μ=2 và GSPO đều tới **ck750/1.000** (`[tiếp từ]` ck625 / ck600, `|lora_B| 0 → 10,10 / 14,31`). Thưởng μ=2 0,500 → 0,496 (KL TB/max 0,034/0,592), GSPO 0,496 → 0,485 (0,014/0,130) — cả hai không tăng. Còn 250 bước mỗi lượt (~8,5 h, sau 28/11, PREV=`trangphuongngoc/luoi-b5-t2-3`).
- Tuần này hết việc GPU: uyenle ~0,5 h · trang 1,8 h · trang2 ~0 h.
- 22/11 tối: dựng sẵn (CHƯA chạy, user dặn) notebook Colab test 5 lượt B5 xong ck500: `_bundles/luoi/k_luoi-test-c-b5/luoi-test-c-b5_colab.ipynb`, runbook `harness/runbook/colab_test_b5_22_11.md`. Dataset adapter `uyenle0712/b5-ck-22-11` **chưa upload** (`_bundles/luoi/ck_b5_22_11/`, gitignore). `colab_tu_kaggle.py` thêm: GPU < 30 GB thì chạy một lượt một lúc.
- 22/11 21:23 VN chạy **test DPO trực tuyến ck500 trên Colab T4** (user chọn; chỉ lượt so thuật toán RL, các lượt thưởng để sau): phiên CLI `dpo`, 1,15 unit/giờ (L4 xin máy bị treo phía Google, không được cấp), notebook `_bundles/luoi/k_luoi-test-c-dpo/luoi-test-c-dpo_colab.ipynb`, dataset adapter `uyenle0712/b5-dpo-22-11` (md5 `b91a83ae…`). Kiểm hoà 16/20 · **kiểm bộ chấm 9/10** (Kaggle thường 10/10 — lệch 1 bước do GPU/ảnh Colab, phải khai). Sinh 2,31 s/bước ⇒ dự kiến xong ~01:00 VN 23/11, ~4 unit. Drive `MyDrive/thesis/colab_kaggle/luoi-test-c-dpo/` (có cả s1_merged ~7 GB, xoá sau khi xong).

## 12. 22/11 ~22:00 VN — smoke test 5 lượt B5 (trước khi test thật sau 28/11)

- Upload dataset `uyenle0712/b5-ck-22-11` (`--dir-mode zip`, giữ đủ 5 thư mục con chrF · BLEU-4 · SPIDEr · BERTScore · DPO trực tuyến, md5 ở `_bundles/luoi/ck_b5_22_11/spec.txt`).
- Đẩy `uyenle0712/luoi-test-u-b5smoke` (`make_test_nb2.py … smoke`, DS_THEM = b5-ck-22-11, trần 0,42 h): mỗi lượt sinh 20 câu + chấm 20 bước, chỉ để kiểm đường chạy (tìm adapter, kiểm hoà, kiểm bộ chấm), KHÔNG dùng số.
- Hạn mức trước khi đẩy: uyenle 1,27 h · trang 1,80 h · trang2 0,61 h (làm mới 28/11 07:00 VN).

**Kết quả smoke (22/11, 22:04 VN): ĐẠT.** Chạy 827 s (~0,23 h GPU), cả hai T4 dùng song song.
- `✅ moi truong`; 5/5 lượt tìm đúng adapter trong `uyenle0712/b5-ck-22-11/<lượt>`.
- `[kiểm hoà] 16/20` (đúng ngưỡng ≥16) · `[kiem bo cham] 10/10`.
- Mỗi lượt sinh 20 câu, 0 câu rỗng, chấm đủ 20 bước; kiểm dùng lại trùng tuyệt đối ở cả 5 lượt; `xong 5/5`.
- Câu sinh khác nhau giữa các lượt (10–16/20 trùng từng cặp) ⇒ adapter nạp thật, không rơi về S1.
- Số exec smoke (15–16/20) **không dùng**. Output: `runs/luoi/20_11/luoi-test-u-b5smoke/`.
- Ước lượng lượt đầy đủ: sinh ~0,02 h/20 câu/lượt/GPU ⇒ 4.463 câu ~4–5 h/lượt trên một T4 (đối chiếu Dr.GRPO đã chạy).
- 22/11 22:26 VN lượt Colab DPO **dừng giữa chừng do lỗi của tôi**: Colab CLI mất kết nối (`RuntimeError: Connection was lost`) khi máy vẫn sinh câu bình thường (2,51 s/bước), script canh `_bundles/luoi/k_luoi-test-c-dpo/canh_tat_may.sh` coi đó là lỗi nên tắt máy. Đã sinh **1.163/4.463 câu**, tải về `runs/luoi/20_11/luoi-test-c-dpo/` và có bản đồng bộ trên Drive; chạy lại thì notebook nối tiếp. Tốn ~1,2 unit (còn 63,12). Script đã vá: mất kết nối CLI thì kiểm máy còn chạy rồi canh từ xa, không tắt. Chạy lại cần user bấm link drivemount.
- **23/11 19:05–22:04 VN: lượt Colab T4 DPO chạy lại, XONG.** Nối tiếp từ 1.163 câu (bản máy nhà, ghi đè bản Drive 1.096), sinh 3.300 câu ở 2,54 s/bước, chấm 295 câu mới (4.168 dùng lại). Kết quả **exec 59,44**, − ck500 −1,21 [−1,73; −0,71] (`report/320` §31). Kiểm hoà 16/20, kiểm bộ chấm 9/10, kiểm dùng lại 40/40. Script canh tải zip về `runs/luoi/20_11/luoi-test-c-dpo/` rồi tắt máy lúc 22:04 (`DA TAT MAY (xong)`). Tốn ~3,5 unit (còn 59,60); thêm ~0,1 unit do lần `colab new` đầu báo hết giờ nhưng vẫn tạo máy thừa (đã tắt bằng cách thêm tạm phiên vào `~/.config/colab-cli/sessions.json` rồi `colab stop`). ⇒ Sau `colab new` lỗi phải kiểm `colab usage` (Active assignments).
- 23/11 ~22:20 VN đẩy kernel CPU `trangphngngc/chu-dpo-23-11-cpu` (dataset `trangphngngc/chu-dpo-23-11`, bundle `_bundles/chu_dpo_23_11/`): độ đo văn bản DPO, nạp cache 5 nhánh từ `chu-drgrpo-22-11-cpu` (chạy thử máy nhà: 5/5 tái lập số đã lưu). Output về `runs/luoi/20_11/chu_dpo/`.
- 24/11 01:20 VN kernel `chu-dpo-23-11-cpu` XONG, tự kiểm đạt (6 nhánh tái lập). DPO: BLEU-4 51,93 · METEOR 37,40 · ROUGE-L 67,78 · CIDEr-D 424,90 · SPICE 45,42 · chrF 62,24 · BERTScore 66,61; thua ck500 có ý nghĩa ở ROUGE-L/CIDEr-D/chrF/BERTScore, thua A/A 5/6 cột, hơn S1 ở CIDEr-D/SPICE/chrF (`report/320` §31). Không còn kernel hay máy Colab nào chạy.

## 13. 24/11 — DAPO xong train + test trên Colab T4 (hạn mức Kaggle cạn tới 28/11)

- Train: nối tiếp ck400 → ck500 trên Colab T4 qua Colab CLI + tmux (`_bundles/luoi/k_luoi-b5-dapo-c/`). Sáng 24/11 mất máy một lần (phiên Claude Code bị ngắt kéo `colab exec` chết theo) ⇒ chuyển sang tmux, ghi vào CLAUDE.md. Xong 16:15, tải zip, tắt máy 16:18.
- Script canh có lỗi `pgrep -f "colab exec …"` khớp nhầm dòng lệnh tmux ⇒ không tự tắt máy; bắt kịp tay, đã sửa (`exec_song` trong `canh_tat_may.sh`).
- Test: Colab T4 16:28 → 20:07 (`_bundles/luoi/k_luoi-test-c-dapo/`), một máy, ~4,2 unit. **exec 60,03; − ck500 −0,63 [−1,14; −0,12]; − S1 +0,92 [+0,09; +1,75]** (report/320 §32). Kiểm bộ chấm 9/10, kiểm hoà 16/20.
- Còn: độ đo văn bản DAPO (kernel CPU); GSPO, GRPO μ=2, REINFORCE++ lô 64 chờ 28/11; test 4 lượt thưởng chờ 28/11.
- Drive: `colab_kaggle/luoi-b5-dapo-c/s1_merged` (7 GB) còn, đề xuất xoá (chưa được user đồng ý).

## 14. 28/11 sáng — trang2 có dataset test; CISPO + SAPO qua kiểm CPU

- Chép `thesis-score`, `sft-colab-kit`, `b5-ck-22-11` của uyenle sang trang2 (`trangphuongngoc/…`, `--dir-mode zip`, cả ba `ready`) ⇒ trang2 chạy test được.
- Thêm `cispo` (MiniMax-M1, arXiv 2506.13585; `loss_type="cispo"`, ε_max 5,0 theo ScaleRL 2510.13786) và `sapo` (Qwen, arXiv 2511.20347; `loss_type="sapo"`, nhiệt độ 1,0/1,05) vào `harness/grpo_moi_b1.py` (bí danh, μ=2, dùng sẵn TRL 0.29.1); thêm vào B1 của `make_nb.py`, `make_cpu_nb.py`. Kit `trangphuongngoc/luoi-kit` lên bản mới (md5 `grpo_moi_b1.py` 50799e03…) ⇒ notebook GPU phải dựng lại.
- Kernel CPU `trangphuongngoc/luoi-cpu-cispo-sapo` (Qwen2.5-VL tí hon, thưởng SPICE thật, 2 bước): **4/4 ĐẠT** (cispo · sapo · gspo · grpo μ=2); GRPOConfig in đúng `loss_type` cispo/sapo, TRL ghi `cispo_clip_ratio`. Kết quả `runs/luoi/28_11/luoi-cpu-cispo-sapo/`. Không bắt được: OOM T4, tốc độ.
- [đo] GRPO μ=2 (b5-t2-3, 750 bước): phép cắt kích hoạt ở 11/750 bước, TB 0,014% token ⇒ tỉ số gần như luôn trong [0,8; 1,2]. [suy] CISPO (ngưỡng 5,0 không chạm) và SAPO (cổng mềm dốc ≈ 1 tại r=1) gần trùng GRPO μ=2; khác thật: SAPO gộp mất mát theo câu. Kỳ vọng số test nằm trong dải GRPO.
- **28/11 07:42 VN đẩy 5 kernel GPU** (user duyệt; hạn mức mỗi tài khoản 30 h, làm mới 5/12 07:00):
  - `uyenle0712/luoi-test-u-6`: test chrF + BLEU-4 ck500 (dataset b5-ck-22-11, CAT_H 6).
  - `uyenle0712/luoi-b5rp8-u-3`: REINFORCE++ lô 64 nối tiếp từ ck70 (PREV b5rp8-u-2, CAT_H 10,8; còn 55 bước ~12 h ⇒ có thể cần u-4).
  - `trangphuongngoc/luoi-test-t2-1`: test SPIDEr + BERTScore ck500 (dataset trang2 mới chép, CAT_H 6).
  - `trangphuongngoc/luoi-b5-t2-4`: GRPO μ=2 + GSPO nối tiếp từ ck750 (PREV b5-t2-3, CAT_H 10,8; còn 250 bước ~8,5 h).
  - `trangphngngc/luoi-b5cs-t-1`: **CISPO + SAPO** μ=2, 1.000 bước, từ S1 (CAT_H 10,8; cần ~3 phiên). Lượt so sánh khớp: GRPO μ=2 (`loss=grpo`). Khác gộp mất mát phải khai: SAPO gộp theo câu (= μ=2), CISPO gộp theo token (= ck500).
  - Kit `luoi-kit` cả ba tài khoản lên bản có `grpo_moi_b1.py` 50799e03….

## 15. 28/11 20:06 — cả 5 kernel 07:42 COMPLETE; đẩy đợt 2

- Test 4 lượt thưởng XONG (kiểm bộ chấm 10/10, kiểm hoà 16/20): exec chrF **60,68** · BLEU-4 60,41 · BERTScore 60,27 · SPIDEr 59,74 (report/320 §33).
- `luoi-b5rp8-u-3`: REINFORCE++ **xong ck125** (`[tiếp từ] ck70`, `lora_B 0 → 4,14`, 583 s/bước, VRAM 12,98 GiB; thưởng 0,478 → 0,535, KL TB/max 0,004/0,028). md5 ck125 `dd846ee2…`.
- `luoi-b5-t2-4`: GRPO μ=2 và GSPO **xong ck1.000** (`[tiếp từ] ck750`, `lora_B → 15,44 / 11,36`; 125 / 129 s/bước). md5 ck1000 μ=2 `c5fa69a5…`, GSPO `7aebb91c…`.
- `luoi-b5cs-t-1`: CISPO, SAPO tới **ck300/1.000** (~28 bước/h); thưởng 0,526 → 0,504 / 0,529 → 0,513, KL TB/max 0,011/0,126 và 0,013/0,126; **`cispo_clip_ratio` = 0 ở cả 150 lượt sinh** [đo] ⇒ ngưỡng 5,0 không chạm.
- 20:16 đẩy: `trangphuongngoc/luoi-test-t2-2` (test μ=2 + GSPO ck1000, BUOC 1000, adapter lấy từ output `luoi-b5-t2-4`) · `uyenle0712/luoi-test-u-7` (test REINFORCE++ ck125, BUOC 125) · `trangphngngc/luoi-b5cs-t-2` (CISPO + SAPO phiên 2, PREV b5cs-t-1, CAT_H 10,8).
- Hạn mức lúc 20:06: uyenle 16,5 h · trang 19,2 h · trang2 16,9 h. CISPO/SAPO còn 700 bước ≈ 25 h ⇒ trang đủ phiên 2 (10,8 h) + phiên 3 (~8 h) ≈ ck830; ~170 bước cuối cần tài khoản khác (chép điểm lưu thành dataset) hoặc chờ 5/12.

## 16. 29/11 20:38 — CISPO + SAPO phiên 3 trên trang

- `luoi-b5cs-t-2` COMPLETE: cả hai lượt dừng ở **ck575/1.000** (mã thoát −15 do chạm trần 10,8 h, ~25 bước/h). Bản tải về: `runs/luoi/28_11/luoi-b5cs-t-2/` (giữ ck525/550/575 mỗi lượt, 721 MB/lượt).
- 20:38 đẩy `trangphngngc/luoi-b5cs-t-3` (PREV `trangphngngc/luoi-b5cs-t-2`, **CAT_H 7,7** vì trang chỉ còn 8,37 h, GIU_CK 3). Notebook chỉ khác phiên 2 ở trần giờ. Dự kiến tới khoảng ck750–770.
- Phiên 4 (phần còn lại tới ck1000, ~9–10 h): tải output t-3 → tạo dataset điểm lưu trên trang2 (12,48 h) → dựng notebook với `CAN_CK=1 DS_THEM=<dataset>` (PREV bỏ trống). uyenle (12,46 h) để dành cho test CISPO/SAPO ck1000.

## 17. 29/11 tối — sửa lỗi RAM lô 128 (grpo_lon, rpp), sẵn sàng chạy

User duyệt: sửa mã trước, chạy Kaggle sau.

**Chẩn đoán (đọc mã TRL 0.29.1):** mỗi lô sinh, TRL tiền xử lý cả 128 ảnh **hai lần**: `_tokenize_prompts` (apply_chat_template, ra numpy) và `_generate_and_score_completions` (processor, ra tensor). Nhưng 128 câu chỉ có 16 ảnh khác nhau, mỗi ảnh lặp G = 8 lần. `pixel_values` fp32 của 128 ảnh chiếm 3,06 GB và nằm trên GPU suốt 32 micro-lô.

**Sửa trong `harness/grpo_moi_b5.py`** (md5 `f13ea810…`; không đụng tệp nào khác):
- Vá `preprocess` của bộ xử lý ảnh qua lớp con cùng tên. Ảnh trùng nội dung (khoá md5 của byte ảnh) chỉ xử lý một lần rồi chép khối patch; chạy được cả đường numpy lẫn tensor. Gán vào instance thì làm hỏng `save_pretrained`, bài kiểm VL bắt được lỗi này.
- Ép `pixel_values` sang dtype của tháp thị giác (fp16 trên T4) ngay lúc tiền xử lý. Mô hình vốn gọi `pixel_values.type(visual.dtype)` trước mọi phép tính, nên ép sớm cho ra đúng cùng số.
- Tắt bản vá bằng `B5_KHONG_VA=1` (chỉ để kiểm).

**Kiểm trên máy nhà** (transformers 5.14.1, TRL 0.29.1 cài tạm):
- Đầu ra processor trên ảnh màn hình thật: có vá và không vá **trùng từng phần tử** ở cả hai đường, cả bộ xử lý PIL lẫn bộ xử lý nhanh, fp32 và fp16.
- 128 ảnh (16 × 8), bộ PIL, đủ hai lần gọi như TRL: đỉnh RSS **11,78 → 5,38 GB**, thời gian **103 → 16 s**. `pixel_values` **3,06 → 1,53 GB**, bằng lô 64 đang chạy được (đỉnh VRAM 12,98 GiB).
- `--selftest-vl` (mới): Qwen2.5-VL tí hon, rpp 2 bước, mỗi câu nhắc một ảnh. Loss, thưởng, lợi thế, std lô và |lora_B| **trùng tới chữ số cuối** giữa có vá và không vá, ở fp32 và ở bf16 (bf16 để kiểm đường ép dtype; fp16 trên CPU ra NaN ngay cả khi không vá). Điểm lưu ghi đúng `image_processor_type` = `Qwen2VLImageProcessor`.
- `--selftest-algo` và `--selftest-cpu` cũ vẫn đạt.

**Chưa kiểm được trên máy nhà:** đỉnh VRAM T4 của lô 128 và tốc độ. [suy] Mỗi bước bớt ~2 × 3–5 phút tiền xử lý, nên lô 128 có thể ~13–15 phút/bước, tức 62 bước ≈ 14–16 h, cần 2 phiên.

**Sẵn sàng:**
- Kit `luoi-kit` của cả ba tài khoản đã lên bản mới, trạng thái `ready`.
- Notebook dựng sẵn, **chưa đẩy**:
  - `_bundles/luoi/k_luoi-b5l-pb-u` (probe 2 bước, PROBE_H 2): kiểm dòng `[b5 ảnh] 128 ảnh → xử lý 16 ảnh duy nhất … float16` và đỉnh VRAM;
  - `_bundles/luoi/k_luoi-b5l-u-1` (train, CAT_H 10,8, GIU_CK 3): `grpo_lon:spice:101` + `rpp:spice:101`, P 16 × G 8.
- Đẩy: `kg uyenle kernels push -p k_luoi-b5l-pb-u`. Probe đạt thì đẩy `k_luoi-b5l-u-1`. Sang tài khoản khác thì dựng lại notebook bằng `make_nb.py` với tên tài khoản đó.

## 18. 30/11 06:44 — CISPO + SAPO phiên 4 trên trang2

- `luoi-b5cs-t-3` COMPLETE (chạm trần 7,7 h, mã thoát −15): CISPO **ck800**, SAPO **ck775**. `[nạp default] |lora_B| 0 → 14,02 / 14,11`. Bản tải về: `runs/luoi/28_11/luoi-b5cs-t-3/`.
- Dataset `trangphuongngoc/b5cs-ck-30-11` (ck800 CISPO + ck775 SAPO, 481 MB, thư mục máy nhà `_bundles/luoi/ds_b5cs_ck_30_11/` đã gitignore).
- 06:44 đẩy `trangphuongngoc/luoi-b5cs-t2-4` (CAN_CK=1, DS_THEM dataset trên, CAT_H 10,8, GIU_CK 3). Còn 200 / 225 bước ≈ 8–9 h ⇒ dự kiến tới ck1000 khoảng 15–16 h 30/11. Khi xong kiểm `[tiếp từ] checkpoint-800/775` và `[nạp default] … → x>0`, rồi test trên uyenle.
- Kiểm CPU lô 128 (`uyenle0712/luoi-cpu-b5l`): 13/15 đạt; hai mục lệch chỉ ở `grad_norm` (loss/thưởng/lợi thế trùng tới chữ số cuối). Kernel `luoi-cpu-b5l-2` đang kiểm có phải bất định CPU không (không vá × 2; một luồng vá vs không vá). Kết quả lần 1: `runs/luoi/29_11/luoi-cpu-b5l/`.

## 19. Kết quả 30/11: CISPO/SAPO tới ck1000, kiểm grad_norm lô 128, đẩy test

**Phiên 4 `trangphuongngoc/luoi-b5cs-t2-4` COMPLETE** (output: `runs/luoi/28_11/luoi-b5cs-t2-4/`):
- Log in `[tiếp từ] …/checkpoint-800` (CISPO) và `…/checkpoint-775` (SAPO); `[nạp default] 504 tensor · |lora_B| 0 → 15,78 / 15,70`, khoá lạ 0 ⇒ nối tiếp đúng, không về lại S1.
- Cả hai tới **ck1000** (có `checkpoint-1000` + `final`, md5 adapter trùng nhau). SAPO 225 bước trong 446 phút (119 s/bước), đỉnh VRAM 12,95 GiB.
- Thưởng train (trung bình các bước sinh trong cửa sổ): CISPO 0,494 (1–50) → 0,525 (451–500) → 0,441 (751–800) → 0,532 (951–1000); SAPO 0,497 → 0,533 → 0,442 → 0,526. Cửa sổ 751–800 tụt ở cả hai lượt (cùng thứ tự câu nhắc). KL TB/max: CISPO 0,038/0,465 · SAPO 0,044/0,609 (gần GRPO μ=2, max 0,592).

**Kiểm grad_norm lô 128 `uyenle0712/luoi-cpu-b5l-2` COMPLETE** (`runs/luoi/29_11/luoi-cpu-b5l-2/`):
- (a) không vá chạy hai lần, lô 128: `grad_norm` vẫn khác ([0,00718; 0,00769] vs [0,00781; 0,00805]).
- (b) một luồng, lô 32: gốc vs gốc khác ở `grad_norm` ([0,01540; 0,01171] vs [0,01515; 0,01292]); vá vs gốc cũng chỉ khác `grad_norm` ([0,01611; 0,01241]), cùng biên độ.
- ⇒ lệch `grad_norm` 3–20% ở §17 là **nhiễu sẵn có của phép tính trên CPU** (hai lượt không vá cũng lệch như vậy), không do bản vá. Bản vá ảnh trùng coi như đạt; probe GPU `k_luoi-b5l-pb-u` sẵn sàng, vẫn chờ user cho đẩy.

**Test CISPO + SAPO ck1000:** dataset `uyenle0712/b5cs-ck1000` (adapter + trainer_state của `checkpoint-1000`, md5 CISPO `d80ad69a…`, SAPO `add56e7c…`); đẩy `uyenle0712/luoi-test-u-8` lúc 20:28 30/11 (`make_test_nb2.py … full`, BUOC 1000, CAT_H 11). Xong thì: kiểm bộ chấm, so ck500/A/A/μ=2, độ đo văn bản (kernel CPU), ghi `report/320` §34, `334`, `HUONG_DA_THU`.

**1/12 07:56:** `luoi-test-u-8` COMPLETE (4,8 h; kiểm bộ chấm trùng từng dòng kernel 28/11). CISPO exec **60,21** · SAPO **58,79**. Phép so: `harness/doc_cispo_sapo_1_12.py` → `runs/luoi/30_11/so_ghep_cap_cispo_sapo.json`; ghi `report/320` §35. Độ đo văn bản: đẩy `trangphngngc/chu-cispo-1-12-cpu` lúc 08:02 (dataset `trangphngngc/chu-cispo-1-12`, dùng lại cache 29/11, bundle `_bundles/chu_cispo_1_12/`). Dataset thừa `uyenle0712/chu-cispo-1-12` (tạo nhầm tài khoản, uyenle không có jar CoreNLP).

**1/12 ~10:00:** `trangphngngc/chu-cispo-1-12-cpu` COMPLETE, tải về `runs/luoi/30_11/chu-cispo-1-12-cpu/`. Log `✅ AndroidControl: 13 nhánh tái lập số đã lưu`. Số ghi `report/320` §35a, `harness/bang_tong_hop.py`. Dataset `uyenle0712/chu-cispo-1-12` đã xoá rồi tạo lại làm bản dự phòng (cùng `trangphuongngoc/chu-cispo-1-12`); jar CoreNLP `corenlp-360-jars` nay có trên cả ba tài khoản.
