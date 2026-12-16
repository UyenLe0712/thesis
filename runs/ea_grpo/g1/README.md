# EA-GRPO G1′ (report/ACTION_EA_GRPO_13_12_2026.md, version `ea-1`)

Mã: `harness/ea_grpo.py` · `harness/ea_referent.py` · builder train `_bundles/ea_grpo/make_k.py` · builder chấm DEV `_bundles/ea_dev/make_k.py`.

## Pha 0 (CPU, 16/12/2026): ĐẠT

md5: `ea_grpo.py` 39134b5bc3004d06fec26262c825d37c · `ea_referent.py` 03f8d47149c8eb2be3f98aa0d7cce193.

`python -B harness/ea_grpo.py --selftest`:

```text
✅ selftest ea_grpo ĐẠT (ea-1: 12/12 phép thử · 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)
```

`python -B harness/ea_grpo.py --replay --repo .` (khớp từng ký tự với khối "Phải ra" mục 5.2, kể cả các dòng có RB):

```text
SPICE-MATCH dựng lại khớp 100% · câu nhắc tap AR ≠ MATCH: 0 · ARC ≠ chrF: 0 · EA ≠ RB (tap): 0 · EA ≠ AR (không tap): 0
tap concordance: MATCH 0.6766 · SA-SPICE-v3 0.7708 · AR 0.6766 · chrF 0.7941 · ARC 0.7941 · RB 0.7135 · EA 0.7135 · EAC 0.8179
navigate_back  MATCH 22 nhóm 37/120 · 36.9 · 0.786 | SA 36/120 · 53.3 · 0.948 | chrF 32/120 · 53.7 · 0.936 | AR 0/120 · 72.5 · 1.000
scroll         MATCH 66 nhóm 91/289 · 84.7 · 0.720 | SA 81/289 · 160.2 · 0.964 | chrF 94/289 · 128.6 · 0.871 | AR 12/289 · 205.0 · 1.000
open_app       MATCH 23 nhóm 3/137 · 70.3 · 0.996 | SA 6/137 · 70.2 · 1.000 | chrF 15/137 · 58.5 · 0.928 | AR 1/137 · 71.7 · 1.000
input_text     MATCH 16 nhóm 30/89 · 30.6 · 0.840 | SA 27/89 · 41.2 · 0.983 | chrF 29/89 · 31.2 · 0.857 | AR 5/89 · 49.4 · 1.000
tỉ phần |adv| tự nhiên→×w (std0):
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  chrF  tap 68.5→47.3 · scroll 11.0→16.3 · open_app 7.9→14.7 · wait 3.1→2.1 · input_text 5.5→11.3 · back 4.0→8.2 · std0 94
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139
  ARC   tap 69.6→48.8 · scroll 11.0→16.6 · open_app 7.9→15.0 · wait 3.2→2.2 · input_text 5.3→11.0 · back 3.0→6.3 · std0 105
  RB    tap 67.2→46.0 · scroll 12.3→18.0 · open_app 5.3→9.8 · wait 3.7→2.6 · input_text 6.8→14.0 · back 4.7→9.6 · std0 255
  EA    tap 65.0→43.5 · scroll 12.8→18.3 · open_app 8.8→16.0 · wait 3.6→2.4 · input_text 6.3→12.6 · back 3.6→7.2 · std0 221
  EAC   tap 65.1→43.7 · scroll 12.7→18.2 · open_app 9.1→16.5 · wait 3.6→2.4 · input_text 6.0→12.2 · back 3.5→7.0 · std0 196
✅ replay ea_grpo ĐẠT: khớp mọi số mục 5.2 (dòng có RB trong dung sai)
```

`python -B harness/ea_referent.py`: 25/25 ví dụ đúng.

Builder train dựng thử (chưa đẩy): `ARMS="EA,RB+B" SEED=101 CAT_H=11 python3 _bundles/ea_grpo/make_k.py trangphuongngoc ea-grpo-t2-1`
⇒ `_bundles/ea_grpo/ds` (646 MB, selftest sa3_grpo + ea_grpo qua trong thư mục dataset) + `_bundles/ea_grpo/k_ea-grpo-t2-1`.

## Chỗ lệch so với đặc tả

1. **Arm `MATCH` và `AR+B` chưa train lại.** Hai arm này trùng công thức (dòng MATCH/AR của replay ra cùng số với replay
   `ar_grpo.py` 9/12) và trùng cấu hình (sft_cont_merged, TRAIN-v3, seed 101, T4, cùng pin thư viện) với lượt AR-SPICE
   9–11/12 (`runs/ar_spice/g1`, kernel `trangphuongngoc/ar-spice-g1-t2-2`, đã chấm DEV `m0t4_ck400`, `arpb_ck300/400/500`).
   Đề xuất chỉ train `EA` và `RB+B` trong một kernel; chờ user quyết.
2. Mục 5.1 ý 4: như bản AR, "Scroll up" so với "Scroll down to view more" có chrF thật 0,222 (đặc tả ghi 0,3); selftest dùng
   0,3 và kiểm thêm với chrF thật.
3. Builder train: images/adapter/sft_final và ocr.jsonl lấy từ `_bundles/sa3_grpo/ds` (như bản AR); thêm
   `_bundles/ea_grpo/.gitignore` và `_bundles/ea_dev/.gitignore` (một dòng `ds/`).
4. Builder DEV: chép từ `_bundles/ar_dev/make_k.py` (bản đó đã là `sa3_dev/make_k.py` + bảng adapter), đổi bảng sang `CK_EA`
   7 khoá, tra bằng `rsplit("_ck", 1)` (khoá chính xác), dataset `ea-dev-v3`.
