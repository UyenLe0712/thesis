# AR-SPICE giai đoạn 1 (GRPO + AR-SPICE ± cân bằng advantage), arm `AR+B` và `MATCH`, seed 101

Đặc tả: `report/ACTION_AR_SPICE_GRPO_9_12_2026.md` (công thức `ar-spice-1`).
Mã: `harness/ar_grpo.py` · builder train `_bundles/ar_grpo/make_k4.py` · builder chấm DEV `_bundles/ar_dev/make_k.py`.

## Phép thử chấp nhận (CPU, 9/12/2026)

- `python -B harness/sa3_grpo.py --selftest`: ĐẠT.
- `python -B harness/ar_grpo.py --selftest`: ĐẠT.
- `python -B harness/ar_grpo.py --replay --repo .`: ĐẠT, khớp mọi số mục 5.2 (script tự so từng số với khối "Phải ra").

## Kernel

| phiên | tài khoản | kernel | ngày đẩy | tới bước | ghi chú |
|---|---|---|---|---|---|
| train 1 | trang2 (`trangphuongngoc`) | `ar-spice-g1-t2-1` v1 | 9/12/2026 18:21 VN | ck250 (dừng vì trần giờ ở bước ~260, ~150 s/bước) | `CAT_H` 11; dataset `trangphuongngoc/ar-spice-v1` + `grpo-luoi-script`; chọn trang2 vì còn 30 h GPU (uyenle để dành phiên 2 lô 128) |
| train 2 | trang2 | `ar-spice-g1-t2-2` v1 | 10/12/2026 21:13 VN | ck500 xong 11/12 ~10:20 VN, mã thoát 0 cả hai arm (AR+B 614 phút, 147 s/bước; MATCH 671 phút, 161 s/bước); điểm lưu 300, 400, 475, 500 + final
| DEV a | uyenle (`uyenle0712`) | `ar-dev-g1-a` v1 | 11/12/2026 14:01 VN | | `arpb_ck300`, `arpb_ck400`; builder `_bundles/ar_dev/make_k.py`, `CK_AR=runs/ar_spice/g1/ar-spice-g1-t2-2`; dataset `uyenle0712/ar-dev-v3` |
| DEV b | trang (`trangphngngc`) | `ar-dev-g1-b` v1 | 11/12/2026 10:56 VN | | `arpb_ck500`, `m0t4_ck400`; dataset `trangphngngc/ar-dev-v3` (cùng nội dung, 4 adapter) |

## Chỗ lệch so với đặc tả

1. **Mục 5.2, nhóm "đúng/khác loại":** "khác loại" hiểu là *mọi câu không đúng loại* (t < 1), kể cả câu rỗng và câu
   không phân loại được. Chỉ cách hiểu này ra đúng các số 22/66/23/16 nhóm; bản chỉ lấy t = 0 ra 18/64/20/9.
2. **Mục 5.1 ý 4:** "Scroll up" so với "Scroll down to view more" có chrF thật 0,222, không phải 0,3. Selftest dùng
   c = 0,3 như đặc tả ghi, và kiểm thêm với chrF thật (vẫn > 0). Ý 3: chrF thật của "Go back to the previous screen" là
   0,79, khớp.
3. **Mục 4.2:** builder gốc chép `images/`, `adapter_s1_seed101/`, `sft_final/`, `ocr.jsonl` từ `_bundles/sa3_mau/ds`,
   nhưng thư mục đó đã dọn ba thư mục con. Bản mới lấy từ `_bundles/sa3_grpo/ds` (dataset lượt SA đã dùng); `ocr.jsonl`
   hai nơi cùng md5 `f934eede…`. md5 `train_v3.jsonl` và `sft_final` vẫn được assert như bản gốc.
4. Thêm `_bundles/ar_grpo/.gitignore` và `_bundles/ar_dev/.gitignore` (một dòng `ds/`) để thư mục dataset ~646 MB không
   rơi vào git; không sửa `.gitignore` gốc (mục 4: không sửa tệp có sẵn).

5. Kit dựng cho tài khoản trang2 thay vì uyenle (đặc tả không ghi tài khoản).

## Phải khai khi viết về bước không chạm

Thưởng AR nhận loại thao tác bằng `sa3_action_verify.classify` (regex). Phép chấm bước không chạm dùng
`metric_exec.canon_action(strict_back=True)` (bảng từ khoá). Hai bộ luật khác nhau nhưng cùng ý nhận loại qua động từ
⇒ cải thiện ở bước không chạm có một phần là tối ưu thẳng vào thước; nên kiểm thêm bằng một cách chấm độc lập.

## Kiểm log phiên 2 (11/12/2026)

Output tải về `runs/ar_spice/g1/ar-spice-g1-t2-2/` (điểm lưu gitignore). Cả hai arm:
- `[tiếp từ] /kaggle/working/ar_<arm>_101/checkpoint-250`; `[nạp default] 504 tensor · |lora_B| 0.0000 → 6.9513` (AR+B) / `→ 6.7463` (MATCH) · khoá lạ 0.
- `[trọng số]` BẬT ở AR+B, tắt ở MATCH; `[LoRA mới] 14,966,784`; `[chặn NaN]` có.
- `log_history.json` đủ bước 1 → 500; không Traceback/OOM.
- md5 adapter: AR+B ck300 `38be06de…` · ck400 `b664b6bc…` · ck500 `744a3106…`; MATCH ck300 `121ac74e…` · ck400 `1f0cb9f4…` · ck500 `d62d5a54…`.
- Trọng số ck300/400/500 cả hai arm: 504 tensor, 0 giá trị không hữu hạn (đọc bằng safetensors trên máy nhà).

Thưởng train theo đoạn (trung bình) · KL max:

| đoạn | AR+B thưởng · KL max | MATCH thưởng · KL max |
|---|---|---|
| 251–300 | 0,492 · 0,055 | 0,435 · 0,045 |
| 301–400 | 0,561 · 0,129 | 0,515 · 0,061 |
| 401–500 | 0,521 · 0,255 | 0,477 · 0,112 |

## Sự cố / chạy lại

- **`grad_norm` NaN ở vài bước** (không phải loss): AR+B bước 4, 8, 131, 416; MATCH bước 57, 399, 416. Ở bước 416 cả hai arm `loss` 0, một nửa câu sinh chạm độ dài tối đa 96 token (cùng câu nhắc vì cùng hạt giống). [suy] Bộ co giãn gradient fp16 bỏ qua bước có gradient không hữu hạn, nên trọng số không nhiễm NaN; đã kiểm trực tiếp trọng số ở trên. Đặc tả §6.2 chỉ yêu cầu chạy lại khi "có NaN/Inf" ⇒ đọc là NaN trong trọng số hoặc loss; không chạy lại.
- **`ar/adv_share_navigate_back` thấp hơn đặc tả:** trung bình theo đoạn 0,042 · 0,033 · 0,039 ở AR+B (đặc tả §6.2 dự kiến 0,06–0,09). Không phải điều kiện chạy lại trong đặc tả; phải khai.
- KL của AR+B tăng tới 0,255 ở đoạn 401–500 (MATCH 0,112).

## Đọc DEV-v3 (11/12/2026, user yêu cầu phân tích)

`python3 -I harness/ar_dev_doc.py` → `dev/doc_dev_ar.json`. Số DEV, một seed (101), cấm trích ra bài. Mốc SFT-cont, SA ck400,
MATCH ck400/ck500 (Colab L4) lấy từ `runs/sa_spice_v3/dev/` (report/333 §12, §15). `m0t4_ck400` = MATCH chạy lại trên Kaggle T4.

| nhánh | exec (1.338 chạm) | Δ − SFT-cont | action_ok chạm | không chạm đúng loại verifier (/667) | canon strict_back (/885) | back /104 | scroll /283 |
|---|---|---|---|---|---|---|---|
| SFT-cont | 62,93 | | 1.299 | 560 | 764 | 84 | 227 |
| SA ck400 | 64,28 | +1,35* | | 544 | 750 | 60 | 237 |
| MATCH ck400 (L4) | 64,65 | +1,72* | | 535 | 744 | 56 | 234 |
| MATCH ck400 (T4, m0t4) | 63,60 | +0,67 [−0,29; +1,65] | 1.296 | 545 | 752 | 72 | 229 |
| AR+B ck300 | 62,56 | −0,37 [−1,38; +0,63] | 1.270 | **582** | 778 | 82 | 250 |
| AR+B ck400 | 61,43 | **−1,49 [−2,64; −0,38]** | 1.273 | **583** | 776 | 86 | 249 |
| AR+B ck500 | 61,58 | −1,35 [−2,58; −0,15] | 1.266 | 574 | 763 | 82 | 252 |

- AR+B ck400 − MATCH T4 ck400: exec **−2,17 [−3,13; −1,26]** (cứu 7 phá 36); không chạm verifier **+5,70 [+3,88; +7,64]**, canon +2,71 [+1,09; +4,36].
- AR+B − SFT-cont ở bước không chạm: verifier +3,30* / +3,45* / +2,10* (ck300/400/500); canon (độc lập với thưởng) +1,58 / +1,36 / −0,11, đều phủ 0.
- Cơ chế mất exec: 29 bước chạm SFT-cont đúng loại thì AR+B nói "Swipe up to view more…" (25–26 scroll, 3–4 type) ⇒ trọng số B
  (scroll × 2,15) đẩy động từ cuộn tràn sang bước chạm, ảnh gương của ck500 (scroll → chạm). Phân rã ck400: −20 bước exec = −15 do loại + −5 do phần tử.
- MATCH T4 thấp hơn MATCH L4 cùng ck400 −1,05 [−1,85; −0,29] ⇒ chạy lại cùng công thức lệch ~1 điểm (như A/A của ck500).
- KL (bước cuối / max lịch sử): AR+B ck300 0,015/0,064 · ck400 0,078/0,129 · ck500 0,054/0,255; MATCH ck400 0,013/0,061.
- Đọc: AR+B sửa được back/scroll (back 84–86/104, hơn mọi nhánh GRPO) nhưng trả bằng exec bước chạm; không điểm lưu nào hơn SFT-cont ở exec.
