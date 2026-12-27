# AR-SPICE giai đoạn 2: hai ô còn thiếu của thiết kế 2×2 (`AR`, `MATCH+B`), seed 101, ck400

Mọi số ở đây là DEV-v3 nội bộ, không trích vào bài. Chỉ dẫn: `report/ACTION_AR_MATCH_B_KIEM_CHAM_VA_BO_SUNG_2_NHANH_23_12_2026.md`.
Bàn giao đầy đủ: `report/OUTPUT_AR_MATCH_B_2X2_DEV.md`. Tóm tắt: `report/320` §44. Hai ô `MATCH` và `AR+B` nằm ở `../g1/`.

## Kernel

| phiên | kernel | đẩy (giờ VN) | kết quả |
|---|---|---|---|
| train 1 | `trangphuongngoc/ar-spice-2x2-t2-1` v3 | 23/12 23:38 | 11,05 giờ GPU; AR tới ck275, MATCH+B tới ck250 |
| train 2 | `trangphuongngoc/ar-spice-2x2-t2-2` v1 | 24/12 13:25 | 6,7 giờ GPU; cả hai nhánh có ck400 |
| chấm DEV | `trangphngngc/ar-dev-2x2-t` v1 | 24/12 20:17 | 3,4 giờ; 2.223 câu và 1.338 bước chạm mỗi nhánh |

md5 adapter ck400: AR `f4bc5a052e557635a3f20f0034136194` · MATCH+B `a196b2cc42eb23891077363046556eed`. Trọng số không ở trong git; bản gốc ở
`/mnt/d/Master/_ar_2x2_2312/p2/` trên máy nhà và dataset riêng tư `trangphngngc/ar-dev-2x2-ad`.

## Thư mục

- `dev/`: câu sinh, điểm thô UGround (`score/*_raw.jsonl`), log.
- `train/p1`, `train/p2`: manifest, khoá câu nhắc, log train, `trainer_state` ở ck400. Mã train trùng từng byte với `../g1/ar-spice-g1-t2-2/`.
- `ma/`: mã đọc kết quả, bản sao builder, notebook đã chạy.
- `doc/`: bảng kết quả (`doc_2x2.md`, `c2_cham_dev.md`) và kiểm log train.

## Đọc lại bảng (vài giây, CPU)

```bash
python -B runs/ar_spice/g2/ma/doc_2x2.py --repo . --moi runs/ar_spice/g2/dev
```
