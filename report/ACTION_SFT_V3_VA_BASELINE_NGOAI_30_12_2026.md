# Nhánh SFT-v3 và baseline bên ngoài (30/12/2026)

User duyệt 30/12 ("Phần 4 5 bạn làm nha"); phần thêm hạt giống để sau. Luật đọc kết quả dưới đây ghi trước khi có số.

## 1. SFT-v3: tách công của RL với công của dữ liệu

SA-SPICE-v3 (61,21) hơn điểm xuất phát SFT tiếp (60,16) 1,05 điểm, nhưng nó được học thêm trên 1.000 câu nhắc TRAIN-v3 mà SFT tiếp chưa thấy. Chưa có nhánh nào học có giám sát trên đúng tập đó.

| | SA-SPICE-v3 ck400 | SFT-v3 ck400 |
|---|---|---|
| xuất phát | sft_cont_merged | như bên |
| câu nhắc | 1.000 câu TRAIN-v3 (md5 `e033ea80…`) | như bên |
| LoRA, lr, số câu nhắc mỗi bước, hạt | mới cỡ S1, 1e-5, 2, 101 | như bên |
| cách học | GRPO, thưởng SA-SPICE-v3, 8 mẫu, KL 0,04 | cross-entropy với câu chuẩn |

- Mã: `harness/sft_v3.py` bọc nguyên `sft_tiep.py` (md5 `500da31d…`). Notebook: `_bundles/sft_v3/make_k.py`, kernel `trangphuongngoc/sft-v3-t2-1`, T4×2, ước ~6 h.
- **Điểm lưu chấm test: ck400**, chốt trước, cùng số bước và số câu nhắc với SA-SPICE-v3 ck400. Không chọn theo điểm test.
- Khác biệt phải khai: thứ tự câu nhắc của hai bên khác nhau nên 800 câu đầu không trùng hết; ck400 của SA được chọn trên DEV-v3 còn ck400 của SFT-v3 thì không, nghiêng về phía SA; mỗi bên một hạt.
- **Phép so chính:** SA-SPICE-v3 − SFT-v3 trên exec, 4.463 bước chạm, bootstrap theo cụm ứng dụng.
  - KTC 95% trên 0: được viết "phần tăng đến từ học tăng cường với SA-SPICE-v3, không phải chỉ từ dữ liệu thêm" (một hạt).
  - KTC chứa 0: không được viết câu đó; SA-SPICE-v3 không đứng được làm phương pháp chính nếu không có thêm hạt giống.
  - KTC dưới 0: đổi phương pháp chính.
- Phép so phụ: SPICE-MATCH − SFT-v3; SFT-v3 − SFT tiếp; bước không chạm, nhất là quay lại (chấm ở máy với `strict_back=True`).

### 1.1 Kết quả (31/12/2026): ĐẠT

- SFT-v3 ck400: exec 59,91. **SA-SPICE-v3 − SFT-v3 = +1,30 [+0,74; +1,88]**, p = 1e−5 ⇒ được viết phần tăng ở bước chạm đến từ học tăng cường (một hạt).
- SPICE-MATCH − SFT-v3 = +0,96 [+0,50; +1,43] · SFT-v3 − SFT tiếp = −0,25 [−0,61; +0,11].
- Bước không chạm: SA-SPICE-v3 − SFT-v3 = −1,84 [−2,71; −0,99], quay lại −12,22 [−16,49; −8,17].
- Adapter ck400 md5 `90c8e979…` ở `runs/sft_v3/test_30_12/ad/`. Chi tiết `report/320` §49.

## 2. Baseline bên ngoài

Cần mô hình đã công bố, tự viết được câu thao tác kế tiếp bằng lời, không chỉ sinh toạ độ. Hiện mới có Qwen2.5-VL-7B prompting (51,51).

| mô hình | nguồn | vì sao hợp | phải khai |
|---|---|---|---|
| **Aguvis-7B-720P** | Xu et al., ICML 2025 (PMLR 267:69772–69805) | nhận mục tiêu, ảnh, các thao tác trước rồi sinh `Action: <low-level instruction>`, đúng bài toán này | **đã học AndroidControl** (13.594 chuỗi trong bảng dữ liệu của bài) và AitZ. 6.214/6.958 bước tập kiểm thuộc split train chính thức, nên nhiều khả năng đã thấy ⇒ lợi thế cho Aguvis |
| **GUI-Owl-7B** | Mobile-Agent-v3, arXiv 2508.15144, **preprint** | tác nhân Executor có mục `Description` bằng lời | câu nhắc bị rút gọn vì không có tác nhân lập kế hoạch; dữ liệu train chưa kiểm được có AndroidControl hay không |

- Mã sinh câu: `harness/bl_sinh.py`. Aguvis dùng câu nhắc gốc của kho `xlang-ai/aguvis`; lịch sử là câu chuẩn các bước trước, như mọi nhánh.
- Thử trước trên 60 bước TRAIN-v3, không đụng tập kiểm. Chọn chế độ câu nhắc **chỉ theo tỉ lệ viết được câu và tốc độ**, không theo điểm: Aguvis dùng `self` nếu ≥ 95% bước có câu, không thì `plan`, rồi `action`.
- Sau đó sinh 4.463 bước chạm và chấm UGround như cũ. Tốc độ 7B lần trước: 3,40 h sinh câu và 5,40 h chấm trên T4×2.
- Báo thêm riêng phần bước thuộc split test chính thức (670 bước trong 6.958) vì Aguvis không học phần đó.
- Nếu Aguvis cao hơn mô hình của mình thì vẫn báo nguyên số, kèm khai báo trùng dữ liệu.

### 2.1 Kết quả thử 60 bước (30/12, `bl-thu-t2-1`, TRAIN-v3, không chấm điểm)

| chế độ | có câu | từ TB | s/bước (lô 4) | lô 4 trùng lô 1 |
|---|---|---|---|---|
| Aguvis `self` | 59/60 | 7,6 | 2,76 | 16/16 |
| Aguvis `plan` | 60/60 | 9,4 | 3,81 | - |
| Aguvis `action` | 60/60 | 7,3 | 2,73 | - |
| GUI-Owl `exec` | 60/60 | 6,4 | 5,40 | - |
| GUI-Owl `cungnhac` | 60/60 | 35,4 | 3,63 | 15/16 |

- **Aguvis: `self`**, theo đúng luật (98% ≥ 95%).
- **GUI-Owl: `exec`**. Hai chế độ cùng 100% có câu và `cungnhac` nhanh hơn, nên nếu chỉ theo tốc độ thì phải chọn `cungnhac`. Chọn `exec` vì đó là định dạng gốc của mô hình và trả về đúng một câu thao tác; `cungnhac` trả về cả đoạn giải thích trung bình 35 từ. Quyết sau khi đọc câu, trước khi có bất kỳ điểm nào. Phải khai.
- Câu của Aguvis nhiều chỗ gần trùng câu chuẩn; có bước màn đang chờ mà câu ra đúng "Open Tata Neu app" như câu chuẩn. Phù hợp với việc Aguvis đã học AndroidControl [suy].
- Ước giờ [suy]: Aguvis sinh 3,4 h + chấm ~2,7 h ≈ 6,5 h; GUI-Owl sinh 6,7 h + chấm ~2,7 h ≈ 10 h. Tệp thô ở `runs/baseline/thu_30_12/`.
- Notebook test dựng sẵn bằng `_bundles/baseline/make_test.py` (chưa đẩy, chưa chạy thử trên GPU).

## 3. Tình trạng

- 30/12 17:34: user duyệt chạy. Đẩy `trangphuongngoc/sft-v3-t2-1` (train SFT-v3 rồi chấm tập kiểm, ~6 h T4×2).
- 30/12 ~17:40: đẩy `trangphuongngoc/bl-thu-t2-1` (60 bước TRAIN-v3, năm chế độ câu nhắc). Mã `harness/bl_sinh.py`, notebook `_bundles/baseline/make_thu.py`. Câu nhắc Aguvis trùng từng ký tự với bản dựng từ `constants.py` của kho gốc.
- Câu nhắc GUI-Owl bỏ cả dòng "Please prioritize the current subgoal" vì không có mục Subgoal.
- Hạn mức lúc đẩy: trang2 15,43 h; làm mới 07:00 ngày 2/1/2027.
- Chưa có số nào.
