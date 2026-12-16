# ACTION GV: GRPO + SPICE có câu chuẩn trong nhóm (13/12/2026)

Hạng 2 trong `reports/Đóng góp mô hình sau L1.md` (deep research 12–13/12). User 13/12: "Rồi thôi cứ thử đi", sau khi nghe
mức đóng góp (vừa, không phải thuật toán mới), xác suất (hơn ck500 có ý nghĩa ~20%, hơn SFT tiếp ~40–50% [suy]) và vướng nhiễu
giữa các lượt train (0,5–0,9 điểm).

## 1. Ý tưởng và khác gì các lượt đã chạy

GRPO của ck500 lấy 8 câu tự sinh mỗi câu nhắc, lợi thế A = (r − TB nhóm) / (độ lệch chuẩn nhóm). Khi cả 8 câu cùng gọi sai phần tử,
mọi lợi thế dương đều rơi vào câu sai: GRPO chỉ xếp lại các câu sai với nhau, SPICE gần như không phân biệt phần tử. Bản này thay
**1 trong 8 câu bằng câu chuẩn** (7 tự sinh + 1 chuẩn), mọi thứ khác giữ như ck500. Câu chuẩn có SPICE ≈ 1 nên luôn nhận lợi thế
dương; nếu 7 câu kia sụp về cùng một câu thì lợi thế câu chuẩn là 7√8/8 ≈ 2,47, lớn nhất có thể (TRL chia std không chệch).

Tiền lệ: LUFFY (NeurIPS 2025; thay một mẫu bằng vết ngoài chính sách, "1 off-policy and 7 on-policy rollouts"), CHORD (ICLR 2026).
Với num_iterations = 1, tỉ số π_mới/π_cũ của GRPO bằng 1 tại thời điểm tính gradient, nên gradient của câu chuẩn là A·∇log π(câu chuẩn):
không cần trọng số quan trọng hay hàm định hình như LUFFY; phép cắt không kích hoạt.

Khác hướng đã dừng: ck500/A/A/lưới RL chỉ có câu tự sinh; DAPO bỏ 27,3% nhóm hoà (đúng các nhóm sụp); DPO trực tuyến ghép câu
tốt nhất – kém nhất tự sinh; RAFT và L1 SFT trên câu tự sinh tốt nhất (L1 bỏ 174/624 câu nhắc chạm không câu nào trúng); SFT tiếp có
câu chuẩn nhưng không có tín hiệu đẩy câu sai xuống và mọi câu nhắc nặng như nhau.

Không nhận mới ở thuật toán. Câu phát biểu hẹp nếu thắng: *"GRPO + SPICE có neo câu chuẩn trong nhóm, theo LUFFY/CHORD, nhắm vào
lỗi mô hình sụp về cùng một phần tử sai"*.

## 2. Các bước

| bước | việc | máy | đi tiếp khi |
|---|---|---|---|
| A0 | mô phỏng lợi thế trên mẫu L1 (`harness/gv_a0.py`) | máy nhà | luật §3.A0 |
| A1 | cờ `--vang 1` trong bản chép `harness/grpo_vang.py` của `grpo_luoi.py`; tự kiểm CPU (nhóm có đúng 1 câu chuẩn, thưởng, lợi thế, gradient) | Kaggle CPU | qua hết |
| A2 | smoke 20 bước: s/bước, VRAM, log lợi thế câu chuẩn | Kaggle T4 | không lỗi, ≤ ~170 s/bước |
| A3 | train 500 bước, cấu hình ck500 (G = 8, KL 0,04, lr 1e-5, hạt 101, 1.000 câu nhắc ck500) | Kaggle T4, 2–3 phiên nối tiếp | — |
| A4 | test chạm, không chạm, độ đo văn bản, phân rã loại / phần tử | Kaggle | luật §3.A4 |

## 3. Luật quyết định (ghi trước khi có số)

**A0** (trên 630 câu nhắc chạm của L1, nhóm = 7 câu tự sinh đầu + câu chuẩn; thưởng như ck500 = SPICE − 0,02·max(0, số từ − số từ
chuẩn − 3); A chuẩn hoá theo nhóm như TRL). Nhóm câu nhắc "không câu trúng" = người nghe L1 không trỏ trúng đích ở câu nào cùng loại
thao tác (cộng câu nhắc không có câu nào đúng loại thao tác); còn lại là "có câu trúng".
- **ĐẠT** khi cả hai: (i) lợi thế trung bình của câu chuẩn ở nhóm "không câu trúng" ≥ 1,1 lần nhóm "có câu trúng"; (ii) ở nhóm
  "không câu trúng", tổng lợi thế dương rơi vào câu tự sinh giảm ≥ 50% so với nhóm 8 câu tự sinh kiểu ck500.
- Không đạt: câu chuẩn được thưởng đều mọi nơi ⇒ hướng này chỉ là SFT tiếp có trọng số ⇒ báo user, không viết mã A1.
- Lưu ý: người nghe Qwen-3B chỉ trúng khoảng 2/3 ngay trên câu chuẩn [val] nên nhóm "không câu trúng" có lẫn lỗi người nghe.

**A4** (4.463 bước chạm, bootstrap cụm app B = 10.000, McNemar):
- **ĐẠT** khi GV − SFT tiếp > 0 với KTC95 loại 0, GV − ck500 ≥ 0 (điểm ước lượng), và phần đổi phần tử của GV − ck500 > 0 bước.
- "Thành phương pháp đề xuất" chỉ khi GV − ck500 > 0 với KTC95 loại 0 **và** có lượt thứ hai (hạt khác) cùng chiều; một lượt không
  đủ vì hai lượt cùng công thức đã lệch 0,91 (A/A 59,74 so với ck500 60,65).
- Báo kèm GV − A/A (nhánh so sánh sạch nhất: cùng mã, cùng phiên bản thư viện, cùng hạt, chỉ khác câu thứ 8; thêm 13/12 trước khi train), GV − S1, bước không chạm (scroll, back) và độ đo văn bản.

## 4. Kết quả

### 4.1. A0 (13/12, `harness/gv_a0.py` → `runs/gv/a0.json`): ĐẠT sát ngưỡng

630 câu nhắc chạm; 180 thuộc nhóm "không câu trúng".

| nhóm câu nhắc | n | lợi thế câu chuẩn TB [P10; P50; P90] | lợi thế dương cho câu tự sinh, GV | kiểu ck500 | nhóm hoà điểm ck500 / GV |
|---|---|---|---|---|---|
| không câu trúng | 180 | **1,643** [0,540; 1,838; 2,474] | 1,150 | 2,443 | 39 / 9 |
| có câu trúng | 450 | 1,445 [0,498; 1,493; 2,385] | 1,515 | 2,934 | 25 / 16 |
| tất cả | 630 | 1,501 | 1,411 | 2,794 | 64 / 25 |

- (i) 1,643 / 1,445 = **1,137** ≥ 1,1; (ii) lợi thế dương cho câu tự sinh ở nhóm không câu trúng giảm **52,9%** ≥ 50% ⇒ ĐẠT, cả hai
  đều sát ngưỡng.
- Phần có lợi chắc chắn: 39 nhóm hoà điểm kiểu ck500 (mọi lợi thế bằng 0, không học gì) chỉ còn 9 nhóm hoà khi có câu chuẩn.
- Phần yếu: tín hiệu câu chuẩn cao hơn ở câu nhắc sai phần tử chỉ 14%, tức khá gần "SFT có trọng số". Phân loại nhiễu: ở 49/180 câu
  nhắc "không câu trúng" có ít nhất một câu tự sinh trùng nguyên văn câu chuẩn, nghĩa là người nghe đọc sai chính câu chuẩn.

### 4.2. A1 (13/12): mã và tự kiểm

`harness/grpo_vang.py` kế thừa trainer của `grpo_luoi.py` (không sửa tệp cũ). Mỗi câu nhắc vẫn lấy mẫu đủ 8 câu rồi thay câu thứ 8
bằng câu chuẩn + `<|im_end|>`, nên 7 câu đầu của bước 1 lấy từ cùng chuỗi ngẫu nhiên với lượt A/A cùng hạt.

Hai lựa chọn phải khai:
- **Thưởng câu chuẩn đặt bằng 1,0**, không lấy SPICE(chuẩn, chuẩn): câu không có bộ ba ngữ nghĩa ("Swipe up", "go back") cho SPICE
  = 0 ngay cả khi so với chính nó [đo trên mẫu L1: 18/245 câu không chạm và 4/224 câu chạm trùng nguyên văn câu chuẩn bị điểm 0].
- Câu tự sinh trùng câu chuẩn ở các bước đó vẫn nhận 0 như ck500. Khi cả 7 câu trùng câu chuẩn, gradient cộng lại đúng bằng 0
  (2,47 − 7 × 0,35), giống nhóm hoà của ck500, nên không gây hại.

Với `num_iterations = 1`, tỉ số π/π_cũ = 1 lúc tính gradient, nên gradient câu chuẩn là A·∇log π(chuẩn); không cần trọng số quan trọng
hay hàm định hình của LUFFY.

Kế hoạch chạy: A/A đo 152,8 s/bước ⇒ 500 bước ≈ 21,2 h. Smoke A2 chạy luôn bằng chế độ train thật trong ~1,6 h (25 bước đầu, lưu điểm),
đạt thì phiên sau nối tiếp từ điểm lưu đó, không phí giờ máy.

Tự kiểm Kaggle CPU `trangphngngc/luoi-cpu-gv` (13/12): ĐẠT. 1.000/1.000 câu chuẩn của câu nhắc ck500 mã hoá rồi giải mã lại y nguyên
(trung vị 8 token, dài nhất 29); 29/1.000 câu chuẩn có SPICE với chính nó bằng 0 (gần hết là "Swipe/Scroll up/down"); mỗi nhóm đúng một
câu chuẩn ở vị trí 8; log π(câu chuẩn) tăng sau 3 bước trên mô hình tí hon; lượt `grpo` thường chạy cùng mã vẫn đạt.

Smoke A2 `trangphngngc/luoi-gv-t-1` đẩy 07:47 VN 13/12 (trần 1,6 h, chế độ train thật).

### 4.3. A4 (test 16/12/2026): KHÔNG ĐẠT

Train xong ck500 qua ba phiên (`luoi-gv-t-1..3`, phiên 3 nối tiếp từ ck300, `[nạp default] |lora_B| 0 → 7,30`, 146 s/bước, KL max 0,057; thưởng
0,533 ở bước 1–50 lên 0,559 ở bước 401–500). Test: `trangphuongngoc/luoi-test-gv-t2` (bước chạm, kiểm bộ chấm 10/10, kiểm hoà 16/20) và
`trangphngngc/luoi-nt-gv-t` (bước không chạm). Đọc bằng `harness/doc_gv_test.py` → `runs/gv/doc_test_gv.json`.

- GV exec **59,74**. GV − SFT tiếp **−0,43 [−0,78; −0,09]** p = 0,027 (luật cần > 0 có ý nghĩa) · GV − ck500 **−0,92 [−1,46; −0,40]** (cần ≥ 0) ·
  phần đổi phần tử GV − ck500 **−31 bước** (cần > 0) ⇒ không đạt cả ba điều kiện.
- Báo kèm: GV − A/A +0,00 [−0,53; +0,53] (72 hơn / 72 kém, phần tử +2) · GV − S1 +0,63 [+0,07; +1,21].
- Bước không chạm: 85,69, ngang S1 (−0,28), hơn ck500 +1,40* và SFT tiếp +1,20*; scroll − S1 −2,91*.
- Kết luận: câu chuẩn trong nhóm không biến GRPO thành bộ chọn phần tử tốt hơn; kết quả ngang lượt A/A cùng mã. Dừng hướng này, không chạy hạt
  thứ hai. Muốn thử lại phải có tín hiệu riêng cho phần tử (A0 đã cho thấy lợi thế câu chuẩn ở câu nhắc sai phần tử chỉ cao hơn 14%).

