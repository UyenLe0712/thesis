> Chép nguyên văn từ năm ảnh chụp màn hình trong `My Documents [23-12-2026 21_54].zip` (đã xoá sau khi soát).
> Tên tệp gốc trên màn hình: `ACTION_AR_B_2X2_PHA_0_23_12_2026.md`. Năm ảnh nối tiếp và chồng nhau ở mỗi chỗ giáp, nên không thiếu đoạn nào.
> Con trỏ chuột che một chữ ở mục 4.3; đọc là "coi |A|≤1e-9 là 0". Hai mã SHA-256 ở mục 2 đã đối chiếu, khớp tệp trên máy.
> Mục 2 ghi "không đẩy dữ liệu, không tạo phiên Kaggle/Colab"; user yêu cầu chạy trên Kaggle (23/12), nên riêng điểm đó làm theo user: Kaggle CPU, dataset riêng tư. Các ràng buộc khác giữ nguyên.

# ACTION 23/12/2026 · Triển khai AR+B 2×2, kiểm bộ chấm trên DEV và trả kết quả pha 0

**Gửi chat thi hành:** Hãy viết mã và chạy các phép kiểm CPU dưới đây bằng dữ liệu có sẵn. Không chỉ lập kế hoạch. Trả đúng **một file** `OUTPUT_AR_B_PHA_0.md` để người dùng gửi lại chat phân tích. **Dừng tại đó kể cả khi mọi phép kiểm đều đạt.** Không tự quyết định chạy tiếp.

## 1. Phạm vi

Mô hình Qwen2.5-VL-3B-Instruct nhận ảnh Android, mục tiêu, lịch sử và OCR, sinh một câu tiếng Anh hướng dẫn bước tiếp theo. SFT-cont là điểm xuất phát. Cần phân biệt hai thay đổi trong GRPO: **AR** thay cách tính thưởng theo loại thao tác; **B** nhân trọng số lớp sau chuẩn hóa advantage.

Lượt này triển khai và kiểm tra bốn cấu hình dưới đây. Không ghép với lịch chạy hoặc điều kiện chọn điểm lưu trong các ACTION cũ. Chưa duyệt thay giao thức xác nhận. Không triển khai RB, EA, phép chiếu mới, chrF trên cụm, kiến trúc mới hay thêm nhánh khác.

| Tên chính xác | Thưởng | Nhân B sau chuẩn hóa | Thư mục dự kiến |
|---|---|---|---|
| `MATCH` | SPICE-MATCH | Không | `ab23_match_101` |
| `MATCH+B` | SPICE-MATCH | Có | `ab23_matchb_101` |
| `AR` | ar-spice-1 | Không | `ab23_ar_101` |
| `AR+B` | ar-spice-1 | Có | `ab23_arb_101` |

Phép so cần chuẩn bị cho **sau huấn luyện** là `AR+B − MATCH+B` trên F1 Back của **mọi bước**. So `AR+B − AR` để xét B, `AR+B − MATCH` để xét cả gói. Chưa có đầu ra của bốn mô hình mới. Không lấy điểm của các mô hình cũ hoặc điểm trước học điền thay.

## 2. Đầu vào và nơi làm việc

- Cần bản mã `thesis-master` và dữ liệu sau đây; không cần các chat cũ hay file nghiên cứu khác. Đặt `REPO` là đường dẫn tuyệt đối đến clone, `ROOT` là thư mục cha. **Chỉ đọc clone.** Tạo mã, test và log làm việc tại `ROOT/_ar_b_2312/`, không ghi đè việc có sẵn. Dùng `python -B`. File duy nhất giao người dùng ở `ROOT/OUTPUT_AR_B_PHA_0.md`. Không sửa luận văn, báo cáo cũ, bộ chấm cũ hoặc ACTION này.
- Chỉ CPU, dùng dữ liệu cục bộ. Không gọi `git`/`gh`, không tải từ Hugging Face, không đẩy dữ liệu, không tạo phiên Kaggle/Colab, không nạp trọng số, không huấn luyện, không sinh câu, không gọi lại bộ trỏ. **Không đọc, thống kê, chấm hoặc đưa vào gói chạy bất kỳ dữ liệu CONFIRM-v3 hay tập test nào.** Không chạy script quét toàn bộ split. Kiểm tra tác dụng phụ khi import: `luat_d3.py` tự mở dữ liệu test; `sa3_dev_doc.py` tự chạy và ghi tệp. Chỉ đọc mã hai tệp này làm mẫu.
- Đường dẫn dưới đây tương đối với `REPO`. Gọi `D = runs/sa_spice_v3`. Đọc trực tiếp các tệp được chỉ định, ghép bằng `(episode_id, step_id)`, kiểm trùng **trước** khi tạo từ điển. Không ghép theo thứ tự dòng. Kiểm TRAIN và DEV không chung episode.

| Tệp trong D | Bước / episode / package | SHA-256 chuẩn |
|---|---|---|
| `split/train_v3.jsonl` | 1.000 / 1.000 / 369 | `aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa` |
| `split/dev_v3.jsonl` | 2.223 / 600 / 275 | `58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6` |

| Mã log | click | long_press | scroll | input_text | open_app | navigate_back | wait | navigate_home |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TRAIN | 616 | 6 | 135 | 49 | 85 | 39 | 70 | 0 |
| DEV | 1.328 | 10 | 290 | 143 | 170 | 109 | 172 | 1 |

Thiếu tệp, sai hash, trùng hoặc lệch khóa: báo chính xác phạm vi bị chặn, không lọc bỏ để đủ số. Vẫn làm các phép kiểm độc lập còn khả thi. Không tự tìm nguồn thay thế.

## 3. Viết bộ chấm độc lập và kiểm trên DEV cũ trước

### 3.1. Phân loại câu

Viết `eval_action_v1.py` độc lập với `sa3_action_verify.py` dùng cho thưởng. Hàm dự đoán chỉ nhận **chính câu cần phân loại**. Không đọc log, câu chuẩn, tên nhánh, lịch sử hay tọa độ trong hàm này. Trả một trong tám mã ở mục 2 hoặc `unknown`, kèm mã quy tắc và cờ mơ hồ. Dùng câu chuẩn và câu ví dụ tự dựng để phát triển; lưu phiên bản, mã băm và kết quả selftest **trước** khi so các mô hình. Không chỉnh quy tắc theo thứ hạng DEV.

Quy ước chính: chấm hành động được yêu cầu đầu tiên; phân biệt từ chỉ thao tác với tên nút. Câu nhiều hành động gắn cờ `multi`; nếu không phân xử được thì `unknown`. Phân biệt chạm nút Back trên giao diện với lệnh quay lại hệ thống. Thêm cờ `back_ui` để phân tích độ nhạy. Không ép câu lạ thành click. Kiểm trạng thái bằng cụm chỉ bật/tắt rõ nghĩa, không dùng giới từ "on" làm bằng chứng bật. Không tự gộp hai bước chạm và nhập.

| Selftest tối thiểu | Kỳ vọng |
|---|---|
| `Go back.` / `Return to the previous screen.` | `navigate_back` |
| `Tap the back arrow.` / `Click on Back.` | `click`, cờ `back_ui` |
| `Tap Background.` / `Tap the pause button.` | `click`, không phải Back/Wait |
| `Press and hold the playlist.` / `Long press the playlist.` | `long_press` |
| `Scroll down.` / `Type 100 in the field.` | `scroll` / `input_text` |
| `Open the Zoom app.` / `Tap the Zoom icon.` | `open_app` / `click` |
| `Wait for the screen to load.` / `Go to the home screen.` | `wait` / `navigate_home` |
| `Tap Search, then type Paris.` | `click`, cờ `multi` |
| `Click on Off.` so với chính nó / `Turn on Wi-Fi.` so với `Turn off Wi-Fi.` | không xung đột / xung đột |
| Câu trống, khoảng trắng, `xyz ???` | `unknown` |

Viết thêm test: thay tên nhánh, nhãn log hay câu chuẩn không được đổi dự đoán cho cùng một câu. Không lấy đồng thuận giữa hai bộ luật làm nhãn người.

### 3.2. Dữ liệu DEV thật đã lưu

| Nhánh cũ | Tệp trong D | Exec-Voronoi / Exec-Box lịch sử trên 1.338 bước chạm, % [DEV] |
|---|---|---|
| `sftcont` | `dev/a/dev_sftcont.jsonl` | 62,93 / 70,33 |
| `match_ck400` | `dev/match/dev_match_ck400.jsonl` | 64,65 / 71,90 |
| `sa_ck400` | `dev/b/dev_sa_ck400.jsonl` | 64,28 / 71,52 |

Mỗi tệp dự đoán phải bao phủ đúng 2.223 khóa, kể cả 885 bước không chạm. Dùng `pred`; kiểm `gold`, `action_type`, `package` với `target_instruction`, `action.action_type`, `package` của split. Chấm riêng cả câu chuẩn như một nguồn dự đoán so với log. Không coi câu chuẩn luôn đúng log.

1. Xuất ma trận nhầm lẫn 8×9 (hàng log, cột dự đoán kể cả unknown); số mẫu, precision, recall, F1 từng lớp và Macro-F1 trung bình số học của 8 F1. Báo thêm trung bình 5 lớp click, scroll, input_text, open_app, navigate_back; FP của mỗi lớp vẫn tính trên **2.223 bước**. Báo số unknown, multi, back_ui, câu trống và `cut96`. Unknown tính FN cho lớp thật. Không dự đoán dương thì precision = NA; F1 dùng công thức đếm.
2. Bảng Back riêng: TP, FP, FN, TN, P, R, `F1=2TP/(2TP+FP+FN)`, FP/1.000 bước âm; kiểm `TP+FN=109`, `TN+FP=2.114`. Tách FP theo mã log. So độ nhạy khi chỉ thay dự đoán `back_ui` thành Back; không đổi log. Báo song song bộ cũ `metric_exec.canon_action(..., strict_back=True)` so log cho Back. **Không dùng 104 Back hoặc 667 bước được verifier tin làm mẫu số chính.**
3. Đối chứng trên cùng DEV: luôn `Tap Cancel.`, luôn `Go back.`, lặp câu cuối `history` (không có thì chuỗi trống), luôn chuỗi vô nghĩa. In F1 Back, FP, recall Wait/Open App và tỷ lệ unknown. Kiểm luôn Back phải ra TP=109, FP=2.114, FN=0; luôn Tap Cancel phải ra TP=FP=0 cho Back.
4. Từ thư mục chứa mỗi tệp dự đoán, đọc `score/score_dev_<tên nhánh>_raw.jsonl` tương ứng. Kiểm đúng 1.338 khóa click/long_press và `sent` khớp `pred` nếu có. Dùng hộp pixel từ `harness/dg1_cache/train_ac/descriptors.jsonl` chỉ cho khóa DEV. GA = điểm `pred_xy` trong `box` kể cả biên. Exec-Box cũ = GA và `action_ok` và `toggle_ok` đã lưu; Exec-Voronoi cũ = `executable` đã lưu. Câu trống, thiếu hộp hay điểm làm GA và Box bằng 0, không loại khỏi mẫu; báo từng số thiếu. So hai cột lịch sử với bảng đến hai chữ số. Không dùng bộ chấm mới ghi đè cột cũ.
5. Chẩn đoán riêng `Box-log-v1` = GA ∧ loại dự đoán mới khớp mã log ∧ không phát hiện bật/tắt trái với câu chuẩn. Báo số ca đổi hai chiều so với Exec-Box cũ, không dùng cột này để chọn thước. Chưa cần chạy lại các độ đo văn bản.
6. Với `MATCH cũ − SFT-cont`, `SA − SFT-cont`, `SA − MATCH cũ`: chênh P/R/F1 Back, FP/1.000 âm, GA và hai Exec cũ; KTC 95% bootstrap **ghép cặp theo package của split**, 10.000 lần, seed 20261223. Lấy lại đủ các hàng trong cụm, tính lại từ tổng TP/FP/FN mỗi lần, không trung bình F1 theo app. Báo số lượt không xác định. Không dùng `app` trống trong raw để gom hết vào một cụm.
7. Để chat phân tích kiểm lỗi, lấy mẫu xác định bằng seed trên: tối đa 5 ca mỗi nhóm Back bỏ sót, Back báo thừa, `back_ui`, Wait lặp lịch sử, Open App nhầm click, chạm–nhập, hai cách chấm Box bất đồng và một nhóm đồng thuận. Ghi ID, câu chuẩn, câu sinh, log, dự đoán, quy tắc và cờ; che nội dung nhạy cảm. Không tự cộng lại điểm.

## 4. Triển khai bốn nhánh và kiểm ngoại tuyến

Viết `ar_b_grpo.py` có `--selftest`, `--replay --repo ...`, `--train --arm ...`. Đường train phải có mã thật, nhưng **không gọi `--train` trong lượt này**. Tách import nặng để selftest và replay chạy không cần GPU, Java, ảnh hay trọng số. Dùng chung hàm thưởng và hàm nhân B giữa test, replay và đường train. Không viết bản tính riêng chỉ để khớp bảng.

### 4.1. Thưởng và advantage

- Dùng `harness/sa3_action_verify.py` cho **thưởng**, không cho bộ chấm mới. `s` = SPICE F1; `c` = `sacrebleu.sentence_chrf(y,[g]).score/100`; `d` = `sa3_reward_screen.penalty(y,g)` = min(0,05; 0,02 × max(0, số từ y − số từ g − 3)). `clip` kẹp [0,1]. Câu trống sau strip luôn nhận 0.
- MATCH: `clip(0.8*s + 0.1 - d)`. AR chỉ đổi nếu `trusted(g, action_type)` và `CANON[action_type]` thuộc back, scroll, type, open_app. Còn lại dùng đúng MATCH, kể cả chạm, nhấn giữ, Wait và chuẩn không đáng tin.
- `t=1` khi `classify(y)` khớp canon, hoặc canon là back và `BACK_TGT.search(toks(y))` khớp; nếu không thì `t=0.5` khi không phân loại được, `t=0` khi khác loại. Back: `clip(t-d)`. Ba loại còn lại: `clip(t*(0.5+0.5*c)-d)`. Không thêm thưởng/phạt khác. `Scroll up` và `Scroll down` cùng loại, không suy đúng hướng.
- B lấy tần suất của **câu nhắc TRAIN**, gộp click và long_press thành tap. Tap, wait giữ 1. Các lớp khác `w=min(3,sqrt(622/n_lớp))`. Scroll ≈ 2,1465; open_app ≈ 2,7051; input_text và navigate_back = 3. Nhân **một lần vào advantage sau khi TRL chuẩn hóa**, không nhân reward, không chuẩn hóa lại, không nhân KL. Không có B thì giữ nguyên.

### 4.2. Đường train cần chuẩn bị

- Kế thừa `harness/sa3_grpo.py:train`, `dung_hang_v3`, `grpo_luoi.py:lop_trainer/train`, không sửa các tệp gốc. Giữ `sft_cont_merged`, LoRA mới 14.966.784 tham số, vision đóng băng, seed 101, G=8, bs=4, accum=4, 500 update, lr=1e-5, beta=0,04, `loss_type=dapo`, `scale_rewards=group`, `num_iterations=1`, 96 token, nhiệt độ 1, gen-chunk=8, `remove_invalid_values=True`, lưu mỗi 25 bước, `--resume auto` nạp adapter default. Giữ cùng mã và thứ tự cho cả bốn nhánh. Không dùng adapter SA hoặc MATCH cũ để khởi tạo.
- Hàm thưởng nhận `completions, gold, action_type, **kw`, lấy văn bản như `grpo_spice._text`. Tính SPICE một lô cho câu không trống bằng `h4_spice_tuple_7_11.spice_chi_tiet`, kiểm đủ kết quả hữu hạn, gán `grpo_luoi.LAST["r"]` đúng bằng danh sách trả ra. Kiểm lỗi số lượng, None/NaN/Inf, nhánh lạ, thiếu nhãn; dừng rõ nguyên nhân.
- Ở lớp con trainer, gọi `super()._generate_and_score_completions(inputs)` trước; chỉ khi đang train và có B mới nhân `out["advantages"]` theo đúng `inputs[i]["action_type"]`. Kiểm số hàng, key, thứ tự nhóm, shape/device/dtype, không broadcast sai hoặc nhân lần hai. Ghi cấu hình, phiên bản, arm, cờ AR/B, trọng số, số câu định tuyến, tổng |A| theo lớp trước/sau và tổng toàn bộ. Tính tỷ phần từ tổng tích lũy, không lấy trung bình tỷ lệ mỗi lô. Không bắt lô toàn 0 chia cho 0. Chặn resume sai nhánh hoặc khác cấu hình.
- Tạo lệnh chạy dự kiến cho bốn nhánh và giao diện chấm lại đầu ra DEV theo mục 3. Không cần dựng hay phát hành notebook/dataset. Phân biệt rõ phần đã chạy CPU, phần kiểm bằng mock và phần chưa chạy được trên TRL thật.

### 4.3. Selftest và replay bắt buộc

1. Dùng SPICE giả và dữ liệu nhỏ. Kiểm cả bốn nhánh, câu trống, chuẩn không đáng tin, AR=MATCH ở tap/wait, Back đồng nghĩa, nút Back, sai loại, unknown, phạt dài, lỗi không hữu hạn. Với chuẩn `Go back to the previous page`, `Go back to the previous screen` phải nhận 1 và `Click on the close icon` nhận 0 ở AR. Kiểm cặp có B và không B trả cùng vector reward. Mock trainer bằng hai nhóm 8 mẫu khác loại, kiểm B nhân đúng một lần, tắt khi eval, không làm đổi reward hoặc KL. Thử lỗi thiếu hàng và sai key. Không tải mô hình để test.
2. Đọc `D/mau_k1/mau_0.jsonl`, `mau_1.jsonl` và `D/screen/out/sa3_screen_buoc.jsonl`. Kiểm đủ 1.000 khóa trùng TRAIN, `gold` và loại khớp split, mỗi `mau` đủ 8 mẫu. `R[0]` là greedy, **không** cho vào nhóm. Dùng `R[1:9]`, mỗi phần tử có `R["SPICE-MATCH"]`, `R["chrF"]`.
3. Chế độ tái lập lịch sử: với câu không trống dựng `s=(R_MATCH-0.1+d)/0.8`; `c=R_chrF+d` nếu `R_chrF>0`, ngược lại dùng 0 theo quy ước replay cũ. Không coi đây là xác minh độc lập Java SPICE hoặc phép đảo chính xác khi chrF bị kẹp. Khi huấn luyện dùng điểm thật. Replay dùng `A=(R-mean)/(std_quần_thể+1e-4)` trong nhóm 8, không ép TRL đổi cách chuẩn hóa. Kiểm sai số số thực 1e-8, so tỷ lệ sau làm tròn như bảng.

| Kiểm trên TRAIN-v3, cùng 8.000 câu | MATCH | MATCH+B | AR | AR+B |
|---|---:|---:|---:|---:|
| Tỷ phần tổng trị tuyệt đối advantage thuộc Back (%) | 4,1 | 8,8 | 3,1 | 6,6 |
| Nhóm không tín hiệu trước B (tổng trị tuyệt đối A dưới 1e-9) | 173 | 173 | 139 | 139 |
| Back đúng loại có A âm, bộ lọc cũ | 37/120 | 37/120 | 0/120 | 0/120 |
| Back đúng loại, bộ lọc chặt: âm / 0 / dương | 27/6/59 | 27/6/59 | 0/0/92 | 0/0/92 |

- Bộ lọc cũ: chuẩn Back đáng tin, nhóm có cả câu đúng theo t=1 và câu còn lại (kể cả unknown/trống); 22 nhóm. Bộ lọc chặt: gán nhãn tạm `None` cho câu có `BACK_TGT`, còn lại dùng `classify`; chuẩn phải được nhận là Back. Chọn nhóm có ít nhất một Back và một loại khác thuộc `ACTIVE` của verifier. Có 18 nhóm, 92 câu Back. Cả hai cách vẫn chuẩn hóa **đủ tám câu** rồi mới đếm, coi |A|≤1e-9 là 0. Bộ lọc chặt chỉ là chẩn đoán, không sửa AR.
- Kiểm thêm MATCH khớp điểm đã lưu, số nhóm chạm có reward AR khác MATCH = 0/622. In số thực tế cạnh số đích. Nếu lệch, kiểm mã và dữ liệu; không đổi công thức hoặc bảng để qua. Những số trên là kiểm tra đường tính, **không phải F1 mô hình sau train.**

## 5. File trả về và điểm dừng

Tạo đúng một file bàn giao `ROOT/OUTPUT_AR_B_PHA_0.md`, tự chứa để người đọc không cần repo. Theo thứ tự:

1. Trạng thái từng phần `PASS / FAIL / BLOCKED / CHƯA CHẠY`, lỗi còn mở, phạm vi thực sự đã chạy. Không ghi "đạt" cho GPU/TRL thật dựa trên mock.
2. Kiểm đầu vào: hash, số khóa, episode, package, từng loại, sai khác, số câu trống, thiếu điểm/hộp. In toàn bộ kết quả mục 3 với nhãn **[DEV nội bộ, không trích vào bài]**, kể cả bảng độ nhạy, KTC và ví dụ để phân xử.
3. Selftest, bảng replay mục 4, số thực tế so với đích, kiểm B hoạt động đúng và mọi sai lệch. Đính kèm log tóm tắt nguyên văn, phiên bản môi trường, lệnh tái lập, đường dẫn và SHA-256 mã mới. Nhúng nguyên văn mã nguồn các tệp tự viết và test trong phụ lục. Không nhúng dữ liệu thô toàn tập, khóa truy cập hay trọng số.
4. **Chờ chat phân tích và người dùng quyết:** bộ chấm có đủ tin cậy không, có giữ thiết kế 2×2 không, thước chạm, giới hạn báo thừa và mức giảm chấp nhận được, tiêu chí chọn điểm lưu và ngân sách. Không áp ngưỡng `72/104`, không tự đặt biên `−0,5`, không tự chọn mô hình, không tuyên bố AR+B đã thắng.

**DỪNG.** Trả liên kết đến `OUTPUT_AR_B_PHA_0.md`. Không chạy GPU, không chuyển sang pha khác, không mở tập xác nhận dù các phép kiểm đều đạt.
