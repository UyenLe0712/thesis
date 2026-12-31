# Train quy trình ba bước trên AitZ (30/12/2026)

User 30/12, khoảng 21:25: "Làm việc 1 với 2 luôn nha" (việc 1 = train và chấm trên AitZ, việc 2 = chấm GUIOdyssey, `report/ACTION_GUIODYSSEY_30_12_2026.md`).

## 1. Câu hỏi

Quy trình SFT → SFT tiếp → GRPO + SA-SPICE-v3 có đem lại mức tăng khi làm lại từ đầu trên một bộ dữ liệu khác AndroidControl không. Lượt 26/10 chỉ chấm thẳng mô hình học từ AndroidControl, nên không trả lời được câu này (ck500 − S1 −0,51, KTC chứa 0; report/320 §6).

## 2. Dữ liệu

- Train: `runs/aitz/build_train_30_12/out/train.jsonl`, 1.996 tác vụ, 13.915 bước, 7.727 bước chạm. So với test (506 tác vụ, 2.736 bước chạm): 0 tác vụ trùng, 0 mục tiêu trùng, 4 ảnh trùng.
- Hai tác vụ nhóm `single` bị bỏ vì mã tác vụ có dấu "/" (tên tệp hỏng).
- OCR: bản dựng train dùng rapidocr **1.2.3** [đo, `tom_tat.txt`]; bản dựng test 25/10 cài không ghim. OCR lại cả hai bằng **1.4.4** (`trangphuongngoc/aitz-ocr144-0/1/2`, CPU), cùng bản với AndroidControl. Số chấm thẳng AitZ ngày 26/10 dùng OCR cũ, không đặt chung hàng với bảng này.
- Câu chuẩn do GPT-4V sinh, ba chuyên gia sửa. 1.996 bước "stop and set the query as completed" vẫn giữ, vì đó là dữ liệu gốc.

## 3. Bốn mô hình (hạt 101)

| ký hiệu | cách train | xuất phát |
|---|---|---|
| **Z1** | SFT, công thức S1: QLoRA r 8, 2 lượt duyệt, lô 16, lr 1e-4 cosine | Qwen2.5-VL-3B gốc |
| **Z2** | SFT tiếp 500 bước trên tập câu nhắc **P1** | Z1 đã hoà |
| **Z3** | GRPO + SA-SPICE-v3 trên tập **P2**, chấm bước 400 | Z2 đã hoà |
| **Z4** | SFT trên đúng P2, chấm bước 400 (đối chiếu của Z3, như SFT-v3 trên AndroidControl) | Z2 đã hoà |

- **P2**: 1.000 tác vụ lấy ngẫu nhiên (hạt 101), mỗi tác vụ một bước ngẫu nhiên, như TRAIN-v3. **P1**: 1.000 bước ngẫu nhiên từ 996 tác vụ còn lại.
- Không dùng tập kiểm định nào. Bước 400 và mọi hệ số thưởng lấy y nguyên từ AndroidControl, không chỉnh theo AitZ.
- Z4 thêm so với bản đã nói với user (ba mô hình), tốn khoảng 2 h train và 2–3 h chấm; thiếu nó thì không tách được phần tăng do RL với phần tăng do học thêm 1.000 câu nhắc.

Khác S1, phải khai: Z1 train bằng `harness/sft_aitz.py` ở fp16 trên hai T4, S1 train bằng LLaMA-Factory ở bf16 trên A100.

## 4. Cách đọc, chốt trước khi có số

Executability trên 2.736 bước chạm của test AitZ, UGround, bootstrap ghép cặp theo tác vụ.

1. Phép so chính: **Z3 − Z4**. KTC trên 0 ⇒ được viết "trên AitZ, phần tăng đến từ RL".
2. **Z3 − Z1**: quy trình đầy đủ so với SFT thường. KTC trên 0 ⇒ được viết "quy trình có tác dụng trên bộ dữ liệu thứ hai".
3. KTC chứa 0 hoặc dưới 0 ⇒ viết đúng như vậy; luận văn chỉ nói quy trình hiệu quả trên AndroidControl.
4. Báo kèm câu chuẩn (66,26 ở lượt 26/10, chấm lại không cần vì câu và ảnh không đổi), Qwen gốc, và bảy độ đo văn bản.

UGround có 8K phần tử AitZ trong tập train của nó (Bảng 1, arXiv 2410.05243): phải khai.

## 5. Các bước

- [x] Dựng tập train (`aitz-train-build-cpu` v2, 4,2 h CPU).
- [ ] OCR lại 1.4.4 (CPU, ba mảnh).
- [x] Mã SFT: chạy tiếp giữa chừng trùng tuyệt đối với chạy liền (lệch 0); một và hai tiến trình lệch 2e-8 (mô hình tí hon, CPU).
- [ ] Đo VRAM và tốc độ trên T4×2 (`uyenle0712/aitz-sft-pb`).
- [ ] Z1 → Z2 → Z3 → Z4 → chấm test → độ đo văn bản (CPU) → ghi report/320, 334, HUONG_DA_THU.
