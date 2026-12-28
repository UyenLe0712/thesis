# Z1 (đích ẩn một vùng), pha A và B, 27–28/12/2026

Đọc trước: `report/OUTPUT_DICH_AN_CA_CAU_THU_MOT_VUNG_27_12_2026.md` (kết quả, giới hạn, mã nguyên văn). Mã chạy: `_scripts/z1_2712/`.
Mọi số đo trên TRAIN-v3 với SFT-cont đóng băng, ngoài fold của đầu mới. Không DEV, không test. Đây là số nội bộ, không trích vào bài.

**Kết quả: `NO_VISUAL_EVIDENCE`.** Trên 142 cặp, PairHit (ép G trúng G và ép D trúng D) bằng 0 ở cả BASE, XY, VIS, SHUFFLE. Ép D thì câu của VIS vẫn trỏ vào G ở 125/142 cặp, trúng D 2/142, bằng câu nền. Dừng hướng này ngày 28/12.

| tệp | nội dung |
|---|---|
| `gen_*of2.jsonl` | 852 câu sinh tự do: 142 cặp × ép G/D × VIS, XY, SHUFFLE |
| `diem_*of2.jsonl` | điểm UGround của 209 cặp (ảnh, câu) duy nhất; `nguon` ghi điểm cũ hay mới |
| `train.json` | nhật ký học 10 đầu (5 fold × VIS, XY), CE giữ lại |
| `tong_ket.json` | bảng L, S, H, từng fold, KTC |
| `manifest.json` | cấu hình, tập khoá, fold, hash, phiên bản thư viện |
| `log/kaggle_v1_dung_probe.txt` | lượt đầu, dừng vì phép kiểm thứ tự ô tự thêm bị sai |
| `log/chan_doan_raster.txt` | chẩn đoán lỗi đó trên tháp ảnh thật |

Mười điểm lưu của đầu mới (5,3 MB) không đưa lên, chỉ giữ trên máy ở `/mnt/d/Master/_z1_2712/kaggle_b/out_v2/z1_b/ck/`; SHA-256 nằm trong `train.json`.

Hai điều cần nhớ khi đọc: `XY` gần như không học (|delta_h|/|h| khoảng 0,01%) nên là nhánh so sánh yếu; đầu mới chỉ học với G, nên chưa loại được khả năng học chưa đủ.
