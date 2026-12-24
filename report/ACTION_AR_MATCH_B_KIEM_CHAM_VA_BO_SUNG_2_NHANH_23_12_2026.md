> Ghi chú khi chép (không thuộc chỉ dẫn): chép nguyên văn từ 4 ảnh chụp màn hình trong `My Documents [23-12-2026 22_49].zip`, ngày 23/12/2026. Con trỏ chuột che một chữ ở A2 ("tái lập") và một dấu ở C6 ("mã"), đọc được theo ngữ cảnh.

# ACTION 23/12/2026 · Kiểm bộ chấm và bổ sung đúng hai nhánh AR, MATCH+B

**Gửi chat thi hành:** Làm phần A ngay trên CPU, chuẩn bị phần B và báo người dùng trước khi dùng GPU. Khi được duyệt, chạy đúng hai nhánh còn thiếu, chấm DEV theo phần C rồi **dừng**. Người dùng sẽ gửi kết quả cho chat phân tích quyết định tiếp. Không chỉ lập kế hoạch, không chạy lại pha 0 từ đầu.

## 0. Việc đã xong, không làm lại

Mô hình Qwen2.5-VL-3B-Instruct viết một câu hướng dẫn bước tiếp theo trên Android. Cần tách riêng tác dụng của **AR** (định tuyến thưởng theo loại thao tác) và **B** (nhân trọng số lớp vào advantage sau chuẩn hóa GRPO). Thiết kế 2×2:

| Thưởng | Không B | Có B |
|---|---|---|
| SPICE-MATCH | `MATCH` T4, đã chạy | **`MATCH+B` cần chạy** |
| AR-SPICE | **`AR` cần chạy** | `AR+B` T4, đã chạy |

**Đính chính:** MATCH T4 và AR+B đã train ngày 9–11/12, seed 101, 500 cập nhật. Báo cáo pha 0 ngày 23/12 chỉ chấm ba mô hình cũ, trong đó MATCH là bản L4. Không lấy MATCH L4 làm mốc trong 2×2. Không chạy bốn lệnh train ở cuối báo cáo pha 0. Cả bốn ô dùng **ck400** vì đây là bước có sẵn dự đoán của cả hai nhánh T4 cũ. Không chọn lại điểm lưu theo kết quả.

## A. CPU trước, không cần GPU

### A1. Xác định đúng bộ mã

`REPO` là clone có `runs/ar_spice/g1/` và `_bundles/ar_b_23_12/`, bản tham chiếu `6b1a2356167ff2a5ecc9e8069d7bbb51373d3621`. Trên máy Mac là `thesis-master-2026-12-23-2225/`, **không phải** `thesis-master/` cũ. Trên máy khác tìm theo hai thư mục trên. Mọi đường dẫn bên dưới tính từ `REPO`. Đặt `ROOT` là thư mục cha; dùng `ROOT/_ar_2x2_2312/` để làm việc, chỉ đọc clone, không ghi đè dữ liệu cũ.

Đọc `runs/ar_spice/g1/README.md`, hai manifest `runs/ar_spice/g1/train/{ar_match_101,ar_arpb_101}/ar_manifest.json`, `report/OUTPUT_AR_B_PHA_0.md` mục 1–4. Kiểm tra xem đã có lượt AR riêng hoặc MATCH+B nào do người dùng chạy sau đó chưa. Nếu có, kiểm nguồn và cấu hình, không chạy trùng. Nếu thiếu G1 hoặc sai phiên bản, báo rõ và dừng phần phụ thuộc, không thay bằng số L4.

| Đầu vào | SHA-256 cần khớp |
|---|---|
| `runs/sa_spice_v3/split/train_v3.jsonl` | `aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa` |
| `runs/sa_spice_v3/split/dev_v3.jsonl` | `58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6` |
| `_bundles/ar_b_23_12/eval_action_v1.py` | `5cc8d784b6a59f077354cb935bfcb73366ac93ad54235980bcb0cad8dde68e8b` |
| `_bundles/ar_b_23_12/cham_dev.py` | `dc72a616c2969fb663ae6f05eeff9f4aaeb6a4f0242093565c7a04a8503edf38` |

### A2. Tái lập ba mốc bằng bộ chấm hiện hành

Từ `REPO`, dùng Python có NumPy. Lệnh sau chỉ đọc dữ liệu và in kết quả; không thêm `--out` trong clone:

```bash
python -B _bundles/ar_b_23_12/eval_action_v1.py --selftest
python -B _bundles/ar_b_23_12/cham_dev.py --repo . --khong-cu \
  --nhanh SFT=runs/sa_spice_v3/dev/a/dev_sftcont.jsonl \
  --nhanh M=runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl \
  --nhanh AB=runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl \
  --so AB-M --so AB-SFT --so M-SFT
```

Với mỗi tệp `dev_X.jsonl`, bắt buộc có `score/score_dev_X_raw.jsonl` trong cùng thư mục cha. Script có thể bỏ qua raw bị thiếu; **không coi mã thoát 0 là đủ**. Kiểm đúng 2.223 khóa dự đoán, 1.338 khóa chạm, không trùng, không lệch câu chuẩn, mã log, package hoặc `sent` so với `pred` nếu có. Ghép bằng `(episode_id, step_id)`, không ghép theo thứ tự dòng.

**Số bắt buộc tái lập [DEV nội bộ, không trích vào bài].** Điểm %, khi làm tròn hai chữ số:

| Nhánh | Back TP / FP / FN | F1 Back | F1 cuộn | M5 | GA | Exec-Box | Exec-Voronoi |
|---|---|---:|---:|---:|---:|---:|---:|
| SFT-cont | 87 / 33 / 22 | 75,98 | 83,58 | 83,98 | 71,08 | 70,33 | 62,93 |
| M = MATCH T4 ck400 | 75 / 26 / 34 | 71,43 | 83,54 | 83,10 | 71,75 | 71,00 | 63,60 |
| AB = AR+B T4 ck400 | 89 / 44 / 20 | 73,55 | 83,50 | 83,37 | 69,73 | 68,68 | 61,43 |

Kiểm `AB − M`: F1 Back +2,13 [−3,59; +8,49]; FP Back/1.000 âm +8,51 [4,61; 12,99]; Exec-Box −2,32 [−3,39; −1,33]. Có 105 bước đổi lớp, 104 từ click của M; 43 bước đổi sai thành đúng, 48 đúng thành sai theo log. Chưa thể quy cho B. Sai số đếm hoặc điểm lệch quá 0,02 thì tìm nguyên nhân; chưa giải thích được thì không đẩy GPU.

### A3. Kiểm mù bộ nhận diện, không sửa `eval-action-v1`

1. Từ câu sinh DEV của SFT, M, AB, lập danh sách theo cặp (khóa bước, câu sau strip), cùng một câu tại cùng bước xuất hiện nhiều nhánh chỉ trình một lần. Tách hai phần: 60 cặp chọn ngẫu nhiên đều làm mẫu kiểm chung; tối đa 60 cặp khác để soi lỗi (10 mỗi nhóm: Back hệ thống/nút Back, cuộn/chạm, nhấn giữ, mở app, chạm/nhập, Wait/lặp lịch sử). Dùng seed 20261223, sắp khóa trước khi lấy mẫu, tránh trùng, báo thiếu nếu không đủ. Mẫu soi lỗi có cả trường hợp khớp và lệch log nếu có; không gộp mẫu này để ước lượng tỷ lệ lỗi toàn tập.
2. Trộn thứ tự, dùng ID mù. Tạo phiếu cục bộ chỉ gồm ID, câu đã che thông tin nhạy cảm, ô điền thao tác đầu tiên và cờ mơ hồ/nhiều thao tác. Không hiện nhánh, nhóm lấy mẫu, log, câu chuẩn, dự đoán của bộ chấm hay điểm. Giữ bảng đối chiếu riêng ngoài phiếu. Cho người dùng xem phiếu nếu họ đồng ý chấm; không tự nhận AI là người chấm.
3. Nhãn: `click`, `long_press`, `scroll`, `input_text`, `open_app`, `navigate_back`, `wait`, `navigate_home`, `unknown`. "Tap the back arrow" là click có cờ `back_ui`; "Go back" là Back. Không đoán theo thao tác lẽ ra phải làm. Sau khi nhận nhãn mới đối chiếu riêng **bộ chấm ↔ người đọc** và **người đọc ↔ log**. Báo số ca, độ phủ, nhầm lẫn Back/cuộn và ví dụ. Không đổi điểm riêng cho câu bị phát hiện lỗi.
4. Nếu không có người chấm, ghi `CHƯA KIỂM ĐỊNH BẰNG NGƯỜI`; vẫn làm A4. Nếu phát hiện lỗi có thể đổi kết luận, báo trước GPU. Không chỉnh parser theo thứ hạng. Mọi phiên bản khác phải được duyệt riêng và chấm lại tất cả nhánh.

### A4. Chuẩn bị chạy và dừng xin duyệt

- Tái sử dụng **đúng đường train G1 `harness/ar_grpo.py`**, đã hỗ trợ cả hai nhánh. Kiểm MD5 `d4aa9a323169160a41f4dea3ed7e65a2` theo manifest và đối chiếu các tệp dùng chung với `runs/ar_spice/g1/ar-spice-g1-t2-2/`. Chạy `python -B harness/ar_grpo.py --selftest` và `python -B harness/ar_grpo.py --replay --repo .`. Replay chỉ dùng TRAIN. Không dùng `_ar_spice_kit` ngoài repo hay chuyển sang trainer khác âm thầm.
- Kiểm tài sản: ảnh/OCR TRAIN và DEV, adapter S1, `sft_final`, Qwen2.5-VL-3B-Instruct, UGround-V1-2B, Java 8, SPICE/CoreNLP, cây trợ năng DEV. Clone có thể thiếu tệp lớn. Dùng nguồn cục bộ đã có và được phép. **Không tải từ Hugging Face**. Builder DEV cũ có `snapshot_download` và mã nạp model có thể tự tải. Dùng bản sao làm việc, buộc chế độ offline và đường dẫn model đã có; thiếu thì dừng hỏi người dùng phương án thay thế.
- Chuẩn bị bản sao builder `_bundles/ar_grpo/make_k4.py` và `_bundles/ar_dev/make_k.py` ngoài clone, điều chỉnh gốc đọc và thư mục ghi. Dựng thử cục bộ khi đủ tài sản. Đổi tên đầu ra để không ghi đè G1. **Cấm để mặc định `AR+B,MATCH`**; kiểm notebook sinh ra chỉ có `AR,MATCH+B`.
- Báo ngắn trong chat: kết quả A2–A3, phần còn thiếu, dự toán thời gian, chi phí, hạn mức và ảnh hưởng nếu khác môi trường. G1 cũ khoảng 22 giờ phiên T4×2 cho hai nhánh song song, chưa kể chấm DEV; chỉ là mốc dự trù. **Dừng xin duyệt rõ** việc sử dụng dữ liệu riêng tư, từng đợt GPU train và chấm DEV, tình trạng kiểm mù, thước chạm và giới hạn báo nhầm/giảm điểm chấp nhận được. Không tự đặt biên. Chưa duyệt thì không tạo phiên hay tải dữ liệu lên dịch vụ ngoài.

## B. Chỉ sau khi được người dùng duyệt: huấn luyện hai ô thiếu

| GPU | `--arm` | Thưởng | B | Thư mục | Tên chấm DEV |
|---|---|---|---|---|---|
| 0 | `AR` | ar-spice-1 | Tắt | `ar_ar_101` | `ar_ck400` |
| 1 | `MATCH+B` | SPICE-MATCH | Bật | `ar_matchpb_101` | `matchpb_ck400` |

- Builder train: `ARMS="AR,MATCH+B"`, `SEED=101`, `CAT_H=11`. Một tiến trình mỗi GPU T4, fp16, `--no-q4`. Dùng phiên bản G1: TRL 0.29.1, Transformers 5.20.2, PEFT 0.21.2. Ghi phiên bản thực tế cả torch, sacrebleu. Nếu chỉ đủ tài nguyên cho một nhánh, hỏi trước, không tự đổi cấu hình.
- Cùng `sft_cont_merged` đã kiểm greedy 3/3 như G1, không khởi tạo từ adapter RL cũ. TRAIN-v3 đúng 1.000 đầu vào cùng thứ tự, LoRA mới 14.966.784 tham số, G=8, bs=4, accum=4, 500 cập nhật, lr=1e-5, β=0,04, DAPO, `scale_rewards=group`, `num_iterations=1`, nhiệt độ 1, tối đa 96 token, gen-chunk 8, chặn NaN từ đầu. Giữ `checkpoint-400` và trạng thái nối tiếp; không dùng `final` thay ck400.
- AR chỉ định tuyến khi câu chuẩn đáng tin ở Back/cuộn/nhập/mở app; phần còn lại là MATCH. MATCH+B không định tuyến. B chỉ nhân sau chuẩn hóa, không chuẩn hóa lại: tap và wait 1, scroll 2,1465, open_app 2,7051, nhập và Back 3. Không thay reward, KL hoặc trọng số.
- Đối chiếu `prompt_keys.json`, manifest, nhãn nhánh, log cấu hình, cờ trọng số và định tuyến thực tế. `--resume auto` chỉ nhận checkpoint đủ tệp của **đúng nhánh mới**, kiểm nạp adapter `default`. Không lấy checkpoint G1 để nối tiếp. Lưu log từng phiên, kiểm đủ bước, KL cuối/trung bình 20 bước gần nhất/max, `grad_norm`, tỷ lệ bị cắt và trọng số hữu hạn. Ghi từng sự cố; gặp giá trị không hữu hạn, sai adapter hoặc lệch cấu hình thì giữ log, dừng kiểm và báo, không tự chạy lại. Không đồng nhất trung bình tỷ phần theo lô với tỷ phần toàn TRAIN ở replay.

## C. Chỉ khi được duyệt chấm DEV: so đủ bốn ô rồi dừng

1. Dùng bản sao builder DEV, `CK_AR` trỏ thư mục cha chứa hai thư mục checkpoint mới; truyền đúng `ar_ck400 matchpb_ck400`. Mỗi nhánh sinh greedy đủ 2.223 bước DEV, UGround cố định chấm 1.338 bước chạm. Giữ câu sinh và tọa độ thô. Dùng lại các tệp SFT, M, AB ở A2, không sinh lại. Kiểm khóa như A2.
2. Chạy lại lệnh chấm A2, **thêm vào cùng lệnh** các tham số dưới đây, đặt `NEW` là đường dẫn tuyệt đối đến thư mục chứa kết quả DEV mới và thư mục con `score/`. `A` là AR, `MB` là MATCH+B.

```bash
--nhanh "A=$NEW/dev_ar_ck400.jsonl" --nhanh "MB=$NEW/dev_matchpb_ck400.jsonl" \
--so AB-MB --so A-M --so AB-A --so MB-M --so A-SFT --so MB-SFT
```

3. **Phép so ưu tiên: `AB − MB` trên F1 Back** để xét AR khi có B. `A − M` xét AR không B; `AB − A` và `MB − M` xét B. Báo thêm tương tác `(AB − MB) − (A − M)`. Mốc SFT-cont để biết mức phục hồi. Dữ liệu đã xem ở hai ô G1; đây là phân tích DEV một hạt, không phải xác nhận độc lập.
4. Tính P/R/F1 từng lớp trên **cả 2.223 bước**, ma trận 8×9, M8 và M5 (click, cuộn, nhập, mở app, Back). M5 chỉ đổi lớp lấy trung bình; FP vẫn tính trên toàn tập. Back có 109 dương, 2.114 âm. Báo TP/FP/FN, FP/1.000 âm, độ nhạy `back_ui`, F1 cuộn, click → Back/cuộn, số sửa đúng/làm sai. Không dùng 72/104 hay 667 bước lọc. Không dùng F1 click chỉ trên bước chạm để xếp hạng.
5. Trên 1.338 bước chạm báo GA, Exec-Box và Exec-Voronoi lịch sử, số bước được/mất. `Box-log-v1` chỉ chẩn đoán, không ghi đè Exec. Giữ cả ca thiếu hộp/điểm trong mẫu số. Không đổi thước chính sau khi xem kết quả.
6. Bổ sung mã CPU ngoài clone cho các cột/chênh mà `cham_dev.py` chưa tính, nhất là tương tác. KTC 95% ghép cặp theo **275 package của split**, 10.000 lần, seed 20261223. Dùng cùng một lần rút cho cả bốn ô; tính lại từng F1 từ tổng TP/FP/FN rồi mới trừ, kể cả tương tác. Không trừ đầu mút hai KTC. Báo số lượt không xác định. Không suy "giữ điểm" chỉ vì KTC chứa 0.

## D. Bàn giao duy nhất và giới hạn

Trả `ROOT/OUTPUT_AR_MATCH_B_2X2_DEV.md`. Nếu bị chặn, ghi kết quả từng phần và cập nhật chính file này khi tiếp tục. Phiếu mù, mã, log, adapter là tài sản làm việc, không phải các báo cáo phải gửi kèm. File bàn giao phải đọc được khi không có repo:

- Bảng `ĐÃ CHẠY / CHƯA CHẠY / BỊ CHẶN`, mốc kiểm, bộ chấm và kết quả kiểm mù thực tế; phân biệt người chấm với AI.
- Bảng năm dòng `SFT, M, MB, A, AB`, bảng chênh và KTC, tương tác, nhầm lẫn, ví dụ đã che thông tin nhạy cảm. Chưa chạy thì ghi thiếu, không điền 0. Đánh dấu **DEV nội bộ, không trích vào bài**.
- Phiên bản, mã băm, lệnh tái lập, chi phí thực, sự cố và mọi khác biệt so G1. Nhúng nguyên văn mã tự viết hoặc phần sửa builder trong phụ lục. Không nhúng bí mật, trọng số hoặc dữ liệu thô.
- Mục riêng chờ người dùng và chat phân tích quyết định. Không chọn nhánh thắng, không sửa luận văn hoặc giao thức cũ.

Không chạy `git`/`gh`. **Không đọc hay chấm test hoặc CONFIRM-v3. Không train lại MATCH, AR+B; không chạy EA, RB+B, thêm seed, lưới RL hay lượt khác.** Không công khai dữ liệu. **Dừng sau khi trả file.**
