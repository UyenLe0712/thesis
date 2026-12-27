# RW1 (`region_word_v1`), pha A và B, 27/12/2026

Đọc trước: `report/OUTPUT_HAI_DAU_CHON_DICH_VA_SINH_TU_27_12_2026.md` (kết quả, giới hạn, mã nguyên văn). Mã chạy: `_scripts/rw1_2712/`.
Mọi số đo trên 1.000 bước TRAIN-v3 với SFT-cont đóng băng. Không train, không DEV, không test. Đây là số nội bộ, không trích vào bài.

| tệp | nội dung |
|---|---|
| `probe_v1/trace_greedy.jsonl` | 1.000 dòng, mỗi dòng một bước: `ids`, `text`, `grid`, và `pos` theo từng token sinh |
| `probe_v1/manifest.json`, `summary.json` | cấu hình, hash, phiên bản thư viện; tổng hợp lượt chạy |
| `probe_small/` | probe 9 câu chạy trước để kiểm nền |
| `buoc_doi_duoc.jsonl` | 170 bước chạm RW1 có thể đổi: 66 đang sai (`exec_nen` 0), 104 đang đúng (`exec_nen` 1) |
| `log/summarize_B.txt` | bảng B3 |
| `log/dem_cap.txt` | hao hụt cặp G/D với ba bộ lọc `terms` |
| `log/chan_doan_B.txt`, `log/phan_tich_them.txt` | 8 mẫu đã lưu tại chỗ đổi; độ nhạy theo rho |
| `log/kaggle_v1_dung_638_0.txt` | lượt đầu, dừng vì logit nền NaN |

Trường trong `pos`: `top` là 16 cặp (ID, logit đã qua repetition penalty); `lse` là logsumexp toàn từ vựng, nên xác suất = exp(logit − lse);
`argmax`, `s1`, `id2`, `s2` là hạng 1 và hạng 2; `C` là tập ứng viên hợp lệ; `dong` là lý do cửa sổ đóng.
`hong` khác null nghĩa là logit nền hỏng từ vị trí đó (chỉ có bước `638_0`).

Ba điều cần nhớ khi phân tích:
- Bộ lọc `terms` là bản tự viết vì phụ lục ACTION bị cắt. Bản này ra 183 nhãn sớm, ACTION ghi 176.
- Cặp teacher chưa đo. Số `pair_teacher_top16` nằm trong khoảng 20 đến 36.
- "Có mẫu đạt đi qua chỗ đổi" (13/66) là chỉ báo từ câu lấy mẫu, không phải kết quả của RW1.
