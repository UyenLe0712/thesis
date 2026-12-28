# AH1 (28/12/2026): ghép đầu attention lúc đọc yêu cầu với đầu viết câu

Mã việc `AH1-2812-v1`. Báo cáo đầy đủ: `report/OUTPUT_GHEP_DAU_ATTENTION_28_12_2026.md` · mã: `_scripts/ah1_2812/`.
Nền SFT-cont, chỉ TRAIN-v3, không cập nhật trọng số, không gọi bộ trỏ. **Đã dừng 28/12, không chạy B3.**

| pha | kết quả |
|---|---|
| B1, 9 khoá | kỹ thuật đạt; `NUMERICALLY_UNRESOLVED`: chênh OWN − COMMON ở λ = 0,05 nhỏ hơn nhiễu FP16 (σ của J 9,0e-4 nat/token) |
| B2, 999 khoá | d ngoài fold −3,54e-4 [−6,82e-4; −1,64e-5], hơn 1/100 hoán vị; 0/16 đầu nhận chọn cùng nguồn ở cả 5 fold |
| B3, token nội dung | CHƯA ĐO |

Số là đạo hàm của log-prob câu chuẩn tại λ = 0, không phải độ chính xác hay định vị.

- `manifest.json`, `probe.json` (B1), `W.json`, `b2_*of2.jsonl.gz` (M cỡ 16×32 cho từng khoá), `log/`.
- `log/selftest_v1_loi.txt`: kernel B1 v1 hỏng vì Transformers 5.20.2 đổi tên hàm RoPE; dừng trước khi nạp mô hình, không có số.
- Đọc lại: giải nén hai tệp `.gz` cạnh các tệp `.json`, rồi `python -B _scripts/ah1_2812/doc_b2.py <gốc repo> runs/ah1`.
- Kernel: `trangphuongngoc/ah1-b1-28-12` v2, `trangphuongngoc/ah1-b2-28-12` v1. Đừng đẩy lại.
