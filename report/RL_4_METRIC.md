# Các cấu hình RL chấm theo 4 nhóm metric

> Sinh tự động trên Kaggle CPU ngày 23/12/2026 bằng mã ở phụ lục, theo `report/ACTION_RL_4_METRIC_23_12_2026.md`. Chỉ dùng tệp có sẵn: không GPU, không train, không sinh câu mới.

**Cách đọc.** Exec-Voronoi là metric chính đã chọn trước khi chạy. GA và F1 thao tác được thêm sau khi đã xem kết quả, Exec-Box cũng mới đề xuất, nên các cột này chỉ là phân tích thăm dò. Báo cáo không kết luận phương pháp nào "tốt nhất".

Tập test có 4.463 bước chạm. Mỗi cấu hình trong bảng là một lượt train (hạt giống 101). Các lượt RL cùng dùng phần thưởng SPICE; hai mốc S1 và SFT-cont không dùng RL.

## Tóm tắt kết quả

(Mục này và mục "Bảng so với GRPO lượt gốc" được thêm sau khi chạy, mọi con số lấy từ các bảng bên dưới. Phần còn lại do script sinh.)

Mốc so chính là GRPO chạy lại cùng công thức (A/A), Exec-Voronoi 59,74.

| Metric | Cấu hình còn khác A/A có ý nghĩa sau hiệu chỉnh Holm |
|---|---|
| Exec-Voronoi (chính) | GRPO lượt gốc 60,65 (+0,92); SCST 60,54 (+0,81) |
| GA (thăm dò) | SAPO 66,37 (−1,05) |
| Exec-Box (thăm dò) | không có |

- **Chưa tách được các thuật toán RL.** Exec-Voronoi của 15 lượt RL nằm trong khoảng 58,79 đến 60,65. Hai lượt GRPO cùng công thức đã lệch nhau 0,92, nên chênh lệch dưới một điểm chưa quy được cho thuật toán.
- **Mốc không RL (SFT-cont) đạt 60,16.** Chênh +0,43 so với A/A và −0,49 so với GRPO lượt gốc, cả hai đều không có ý nghĩa thống kê.
- **Đúng thao tác.** F1 của lớp chạm từ 95,61 đến 97,16 ở các lượt RL, gần như không phân biệt được các lượt. Macro-F1 phụ thuộc vào 17 bước long_press nên không dùng để xếp hạng.
- **Lời văn.** Trong các lượt RL, BLEU-4 từ 50,67 đến 52,97, ROUGE-L từ 67,00 đến 68,70, BERTScore từ 65,90 đến 67,25. Số chép từ `report/334`, không có KTC.
- **Chưa có số** cho bước Back, scroll, nhập chữ ở 6 cấu hình: GRPO A/A, REINFORCE-EMA, SCST, RLOO, PPO λ = 1, PPO λ = 0,95. Muốn có phải sinh câu bằng GPU.
- **Lỗi đã thấy của bộ phân loại thao tác:** câu "Long press on the back space key" bị nhận thành navigate_back vì có chữ "back" (bảng b7, dòng 47 đến 49). 50 câu ở b7 còn chờ người dùng duyệt.

## Bảng so với GRPO lượt gốc

Xếp theo Exec-Voronoi. **Đậm** là số cao nhất cột trong 17 cấu hình, không phải so với công trình khác. Trong ngoặc là chênh so với GRPO lượt gốc; `*` là KTC 95% của chênh lệch không chứa 0. p là McNemar chính xác, chưa hiệu chỉnh Holm. Số lấy từ các bảng b1 đến b6.

| Cấu hình | Exec-Voronoi (chính) | Chênh so lượt gốc [KTC 95%] | p | GA | Exec-Box | F1 chạm | BLEU-4 | ROUGE-L | BERTScore |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| GRPO lượt gốc | **60,65** | mốc so | - | **67,94** | **67,02** | 96,91 | 52,36 | 68,36 | 67,07 |
| SCST | 60,54 | −0,11 [−0,55; +0,33] | 0,694 | 67,76 (−0,18) | 66,88 (−0,13) | 96,82 | 51,97 | **68,70** | **67,25** |
| CISPO | 60,21 | −0,45 [−1,03; +0,13] | 0,154 | 67,65 (−0,29) | 66,73 (−0,29) | 96,89 | 52,41 | 68,21 | 67,10 |
| SFT-cont (mốc, không RL) | 60,16 | −0,49 [−1,06; +0,09] | 0,109 | 67,58 (−0,36) | 66,64 (−0,38) | 97,00 | 52,07 | 68,55 | 67,05 |
| PPO λ=1 | 60,07 | −0,58* [−1,14; −0,02] | 0,058 | 67,76 (−0,18) | 66,77 (−0,25) | 97,04 | 50,70 | 68,25 | 66,78 |
| DAPO | 60,03 | −0,63* [−1,14; −0,12] | 0,020 | 67,22 (−0,72*) | 66,32 (−0,69*) | **97,16** | 52,45 | 68,49 | 67,00 |
| REINFORCE-EMA | 60,00 | −0,65* [−1,13; −0,18] | 0,009 | 67,38 (−0,56*) | 66,41 (−0,60*) | 96,65 | 52,52 | 67,97 | 66,76 |
| Dr.GRPO | 60,00 | −0,65* [−1,12; −0,19] | 0,009 | 67,44 (−0,49*) | 66,48 (−0,54*) | 96,65 | 52,10 | 68,24 | 66,96 |
| PPO λ=0,95 | 59,98 | −0,67* [−1,23; −0,09] | 0,026 | 67,35 (−0,58) | 66,26 (−0,76*) | 96,70 | 50,67 | 67,96 | 66,54 |
| REINFORCE++ | 59,89 | −0,76* [−1,25; −0,28] | 0,003 | 67,29 (−0,65*) | 66,30 (−0,72*) | 96,78 | 51,85 | 68,26 | 66,85 |
| GRPO chạy lại (A/A) | 59,74 | −0,92* [−1,36; −0,48] | 5,5e-05 | 67,42 (−0,52*) | 66,41 (−0,60*) | 96,71 | **52,97** | 68,44 | 67,09 |
| GRPO μ=2 | 59,71 | −0,94* [−1,50; −0,37] | 0,001 | 67,15 (−0,78*) | 65,74 (−1,28*) | 95,61 | 50,84 | 67,00 | 65,90 |
| GSPO | 59,49 | −1,17* [−1,66; −0,67] | 5,9e-06 | 66,97 (−0,96*) | 65,83 (−1,19*) | 95,90 | 51,15 | 67,39 | 66,26 |
| RLOO | 59,44 | −1,21* [−1,74; −0,71] | 4,2e-06 | 67,06 (−0,87*) | 65,81 (−1,21*) | 95,86 | 52,00 | 67,33 | 66,31 |
| DPO trực tuyến | 59,44 | −1,21* [−1,73; −0,71] | 3,5e-06 | 66,77 (−1,17*) | 65,70 (−1,32*) | 95,99 | 51,93 | 67,78 | 66,61 |
| S1 (mốc, không RL) | 59,11 | −1,55* [−2,33; −0,80] | 1,5e-05 | 66,79 (−1,14*) | 65,49 (−1,52*) | 95,86 | 51,56 | 67,35 | 66,33 |
| SAPO | 58,79 | −1,86* [−2,53; −1,19] | 1,1e-07 | 66,37 (−1,57*) | 65,38 (−1,64*) | 96,89 | 51,12 | 67,54 | 66,08 |

- GRPO lượt gốc có số cao nhất ở cả ba metric vị trí. SCST, CISPO và SFT-cont không khác lượt gốc có ý nghĩa ở cả ba metric này.
- Lượt GRPO chạy lại cùng công thức vẫn thấp hơn lượt gốc 0,92 điểm Exec-Voronoi. Lượt gốc chạy bằng mã và thư viện khác, nên một phần khoảng cách với các thuật toán khác có thể đến từ đó chứ không từ thuật toán.

## (a) Bảng ngắn

| Phương pháp | Exec-Voronoi (chính) | Chênh so GRPO chạy lại | Đúng chỗ (GA) | Exec-Box | Đúng thao tác: F1 chạm | BLEU-4 | ROUGE-L | BERTScore |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| S1: chỉ học theo câu mẫu (mốc) | 59,11 | −0,63 | 66,79 | 65,49 | 95,86 | 51,56 | 67,35 | 66,33 |
| S1 học tiếp theo câu mẫu, không RL (mốc) | 60,16 | +0,43 | 67,58 | 66,64 | 97,00 | 52,07 | 68,55 | 67,05 |
| GRPO, lượt gốc | 60,65 | +0,92† | 67,94 | 67,02 | 96,91 | 52,36 | 68,36 | 67,07 |
| GRPO, chạy lại cùng công thức (A/A) | 59,74 | 0 (mốc so) | 67,42 | 66,41 | 96,71 | 52,97 | 68,44 | 67,09 |
| GRPO, học hai lượt trên mỗi lô câu | 59,71 | −0,02 | 67,15 | 65,74 | 95,61 | 50,84 | 67,00 | 65,90 |
| REINFORCE, mốc là trung bình trượt | 60,00 | +0,27 | 67,38 | 66,41 | 96,65 | 52,52 | 67,97 | 66,76 |
| SCST, mốc là câu viết khi không lấy mẫu | 60,54 | +0,81† | 67,76 | 66,88 | 96,82 | 51,97 | 68,70 | 67,25 |
| RLOO, mốc là trung bình các câu còn lại | 59,44 | −0,29 | 67,06 | 65,81 | 95,86 | 52,00 | 67,33 | 66,31 |
| PPO, λ = 1 | 60,07 | +0,34 | 67,76 | 66,77 | 97,04 | 50,70 | 68,25 | 66,78 |
| PPO, λ = 0,95 | 59,98 | +0,25 | 67,35 | 66,26 | 96,70 | 50,67 | 67,96 | 66,54 |
| Dr.GRPO, bỏ chuẩn hoá độ lệch và độ dài | 60,00 | +0,27 | 67,44 | 66,48 | 96,65 | 52,10 | 68,24 | 66,96 |
| DAPO, bỏ các nhóm câu bằng điểm | 60,03 | +0,29 | 67,22 | 66,32 | 97,16 | 52,45 | 68,49 | 67,00 |
| REINFORCE++, chuẩn hoá trên cả lô 64 | 59,89 | +0,16 | 67,29 | 66,30 | 96,78 | 51,85 | 68,26 | 66,85 |
| GSPO, tính tỉ số trên cả câu | 59,49 | −0,25 | 66,97 | 65,83 | 95,90 | 51,15 | 67,39 | 66,26 |
| CISPO, kẹp trọng số | 60,21 | +0,47 | 67,65 | 66,73 | 96,89 | 52,41 | 68,21 | 67,10 |
| SAPO, cổng mềm thay cho kẹp | 58,79 | −0,94* | 66,37 | 65,38 | 96,89 | 51,12 | 67,54 | 66,08 |
| DPO trực tuyến, học từ cặp câu tốt và kém | 59,44 | −0,29 | 66,77 | 65,70 | 95,99 | 51,93 | 67,78 | 66,61 |

Đơn vị: %. `*` là khoảng tin cậy 95% không chứa 0; `†` là vẫn còn ý nghĩa sau hiệu chỉnh Holm trên 16 phép so.

- **Exec-Voronoi**: câu đúng loại thao tác, không ngược trạng thái bật/tắt, và điểm bộ trỏ chọn lệch điểm chạm chuẩn không quá 14% mỗi cạnh màn hình, đồng thời gần phần tử đích hơn mọi phần tử khác.
- **Đúng chỗ (GA)**: điểm bộ trỏ rơi vào trong hộp của phần tử đích, chưa xét câu chữ.
- **Exec-Box**: như GA nhưng câu còn phải đúng loại thao tác và không ngược trạng thái.
- **F1 chạm**: câu có được nhận ra là câu bảo chạm hay không. Gần như mọi bước ở đây đều là chạm nên cột này luôn cao và ít phân biệt các phương pháp.
- **BLEU-4, ROUGE-L, BERTScore**: câu giống câu chuẩn tới đâu.

Hai lượt GRPO cùng công thức (lượt gốc và lượt chạy lại) đã lệch nhau 0,92 điểm Exec-Voronoi. Hai lượt này khác mã chạy và phiên bản thư viện. Vì vậy chênh lệch cỡ dưới một điểm, đo trên một lượt train, chưa đủ để quy cho thuật toán.

- GA: còn ý nghĩa sau Holm khi so với GRPO chạy lại: SAPO (−1,05).
- Exec-Box: còn ý nghĩa sau Holm khi so với GRPO chạy lại: không có cấu hình nào.
- Exec-Voronoi: còn ý nghĩa sau Holm khi so với GRPO chạy lại: GRPO lượt gốc (+0,92); SCST (+0,81).

## (b) Bảng đầy đủ

### b1. Điểm ba metric theo vị trí (4.463 bước chạm, %)

| Cấu hình | GA | Exec-Box | Exec-Voronoi | Tệp thô |
|---|:---:|:---:|:---:|---|
| S1 | 66,79 | 65,49 | 59,11 | `runs/score_s1_seed101_raw.jsonl` |
| SFT-cont | 67,58 | 66,64 | 60,16 | `runs/luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl` |
| GRPO lượt gốc | 67,94 | 67,02 | 60,65 | `_bundles/chu_thuong_28_11/ds/runs/score_ck500_test_raw.jsonl` |
| GRPO A/A | 67,42 | 66,41 | 59,74 | `_bundles/chu_thuong_28_11/ds/runs/score_grpo_spice_aa_101_test_raw.jsonl` |
| GRPO mu=2 | 67,15 | 65,74 | 59,71 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_grpo_spice_101_mu2g_test_raw.jsonl` |
| REINFORCE-EMA | 67,38 | 66,41 | 60,00 | `runs/luoi/7_11/test_u_3/score_reinforce_spice_101_test_raw.jsonl` |
| SCST | 67,76 | 66,88 | 60,54 | `runs/luoi/test_2_11/score_scst_spice_101_test_raw.jsonl` |
| RLOO | 67,06 | 65,81 | 59,44 | `runs/luoi/7_11/test_u_3/score_rloo_spice_101_test_raw.jsonl` |
| PPO lambda=1 | 67,76 | 66,77 | 60,07 | `runs/luoi/14_11/test_c_ppo/score_ppo_l1_101_test_raw.jsonl` |
| PPO lambda=0.95 | 67,35 | 66,26 | 59,98 | `runs/luoi/14_11/test_c_ppo/score_ppo_l95_101_test_raw.jsonl` |
| Dr.GRPO | 67,44 | 66,48 | 60,00 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_drgrpo_full_spice_101_test_raw.jsonl` |
| DAPO | 67,22 | 66,32 | 60,03 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_dapo_ds_spice_101_test_raw.jsonl` |
| REINFORCE++ | 67,29 | 66,30 | 59,89 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_rpp_spice_101_p8_test_raw.jsonl` |
| GSPO | 66,97 | 65,83 | 59,49 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_gspo_spice_101_s1000g_test_raw.jsonl` |
| CISPO | 67,65 | 66,73 | 60,21 | `runs/luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl` |
| SAPO | 66,37 | 65,38 | 58,79 | `runs/luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl` |
| DPO trực tuyến | 66,77 | 65,70 | 59,44 | `_bundles/chu_thuat_toan_29_11/ds/runs/score_dpo_on_spice_101_test_raw.jsonl` |

15 bước không có hộp phần tử nên luôn tính không đạt ở GA và Exec-Box; mẫu số vẫn là 4.463. Exec-Voronoi và Exec-Box khớp cột exec và D.3 ở `report/334` mục 3 cho cả 17 cấu hình.

Các ô ở b2 đến b4 ghi: chênh lệch [KTC 95%] (số bước hơn/số bước kém) p McNemar chính xác. KTC lấy bằng bootstrap ghép cặp theo cụm app, B = 10.000, seed 20260805. `*` là KTC không chứa 0. Holm tính riêng cho từng metric, trên 16 phép so với A/A.

### b2. Exec-Voronoi (metric chính)

| Cấu hình | So GRPO A/A (chính) | p Holm | So GRPO lượt gốc (phụ) |
|---|:---:|:---:|:---:|
| S1 | −0,63 [−1,37; +0,12] (109/137) p=0,085 | 1,000 | −1,55* [−2,33; −0,80] (90/159) p=1,5e-05 |
| SFT-cont | +0,43 [−0,13; +0,99] (97/78) p=0,173 | 1,000 | −0,49 [−1,06; +0,09] (75/97) p=0,109 |
| GRPO lượt gốc | +0,92* [+0,49; +1,37] (71/30) p=5,5e-05 | 0,00089 | - |
| GRPO A/A | - | - | −0,92* [−1,36; −0,48] (30/71) p=5,5e-05 |
| GRPO mu=2 | −0,02 [−0,59; +0,55] (91/92) p=1,000 | 1,000 | −0,94* [−1,50; −0,37] (61/103) p=0,001 |
| REINFORCE-EMA | +0,27 [−0,21; +0,74] (66/54) p=0,315 | 1,000 | −0,65* [−1,13; −0,18] (43/72) p=0,009 |
| SCST | +0,81* [+0,34; +1,28] (78/42) p=0,001 | 0,019 | −0,11 [−0,55; +0,33] (49/54) p=0,694 |
| RLOO | −0,29 [−0,80; +0,19] (63/76) p=0,309 | 1,000 | −1,21* [−1,74; −0,71] (41/95) p=4,2e-06 |
| PPO lambda=1 | +0,34 [−0,23; +0,93] (95/80) p=0,290 | 1,000 | −0,58* [−1,14; −0,02] (74/100) p=0,058 |
| PPO lambda=0.95 | +0,25 [−0,33; +0,84] (101/90) p=0,469 | 1,000 | −0,67* [−1,23; −0,09] (70/100) p=0,026 |
| Dr.GRPO | +0,27 [−0,17; +0,70] (59/47) p=0,285 | 1,000 | −0,65* [−1,12; −0,19] (43/72) p=0,009 |
| DAPO | +0,29 [−0,21; +0,79] (78/65) p=0,316 | 1,000 | −0,63* [−1,14; −0,12] (54/82) p=0,020 |
| REINFORCE++ | +0,16 [−0,35; +0,66] (67/60) p=0,595 | 1,000 | −0,76* [−1,25; −0,28] (45/79) p=0,003 |
| GSPO | −0,25 [−0,74; +0,25] (58/69) p=0,375 | 1,000 | −1,17* [−1,66; −0,67] (39/91) p=5,9e-06 |
| CISPO | +0,47 [−0,16; +1,10] (105/84) p=0,146 | 1,000 | −0,45 [−1,03; +0,13] (79/99) p=0,154 |
| SAPO | −0,94* [−1,59; −0,29] (90/132) p=0,006 | 0,081 | −1,86* [−2,53; −1,19] (80/163) p=1,1e-07 |
| DPO trực tuyến | −0,29 [−0,79; +0,18] (60/73) p=0,298 | 1,000 | −1,21* [−1,73; −0,71] (40/94) p=3,5e-06 |

### b3. GA (thăm dò)

| Cấu hình | So GRPO A/A (chính) | p Holm | So GRPO lượt gốc (phụ) |
|---|:---:|:---:|:---:|
| S1 | −0,63 [−1,39; +0,14] (112/140) p=0,089 | 1,000 | −1,14* [−1,91; −0,39] (101/152) p=0,002 |
| SFT-cont | +0,16 [−0,41; +0,73] (92/85) p=0,652 | 1,000 | −0,36 [−0,93; +0,22] (82/98) p=0,263 |
| GRPO lượt gốc | +0,52* [+0,09; +0,95] (60/37) p=0,025 | 0,350 | - |
| GRPO A/A | - | - | −0,52* [−0,95; −0,09] (37/60) p=0,025 |
| GRPO mu=2 | −0,27 [−0,85; +0,32] (86/98) p=0,417 | 1,000 | −0,78* [−1,35; −0,21] (64/99) p=0,008 |
| REINFORCE-EMA | −0,04 [−0,51; +0,42] (57/59) p=0,926 | 1,000 | −0,56* [−1,05; −0,09] (45/70) p=0,025 |
| SCST | +0,34 [−0,14; +0,81] (67/52) p=0,199 | 1,000 | −0,18 [−0,63; +0,27] (50/58) p=0,501 |
| RLOO | −0,36 [−0,88; +0,14] (62/78) p=0,205 | 1,000 | −0,87* [−1,40; −0,36] (49/88) p=0,001 |
| PPO lambda=1 | +0,34 [−0,24; +0,93] (99/84) p=0,301 | 1,000 | −0,18 [−0,76; +0,39] (87/95) p=0,604 |
| PPO lambda=0.95 | −0,07 [−0,66; +0,52] (95/98) p=0,886 | 1,000 | −0,58 [−1,16; 0,00] (74/100) p=0,058 |
| Dr.GRPO | +0,02 [−0,44; +0,47] (55/54) p=1,000 | 1,000 | −0,49* [−0,96; −0,02] (49/71) p=0,055 |
| DAPO | −0,20 [−0,68; +0,27] (65/74) p=0,498 | 1,000 | −0,72* [−1,23; −0,22] (56/88) p=0,010 |
| REINFORCE++ | −0,13 [−0,66; +0,39] (62/68) p=0,661 | 1,000 | −0,65* [−1,16; −0,15] (51/80) p=0,014 |
| GSPO | −0,45 [−0,95; +0,05] (57/77) p=0,100 | 1,000 | −0,96* [−1,46; −0,48] (46/89) p=0,00027 |
| CISPO | +0,22 [−0,40; +0,84] (99/89) p=0,512 | 1,000 | −0,29 [−0,91; +0,31] (86/99) p=0,378 |
| SAPO | −1,05* [−1,74; −0,38] (93/140) p=0,003 | 0,040 | −1,57* [−2,28; −0,86] (92/162) p=1,3e-05 |
| DPO trực tuyến | −0,65* [−1,16; −0,17] (51/80) p=0,014 | 0,212 | −1,17* [−1,70; −0,65] (43/95) p=1,1e-05 |

### b4. Exec-Box (thăm dò)

| Cấu hình | So GRPO A/A (chính) | p Holm | So GRPO lượt gốc (phụ) |
|---|:---:|:---:|:---:|
| S1 | −0,92* [−1,69; −0,14] (109/150) p=0,013 | 0,166 | −1,52* [−2,29; −0,77] (97/165) p=3,2e-05 |
| SFT-cont | +0,22 [−0,35; +0,80] (94/84) p=0,500 | 1,000 | −0,38 [−0,94; +0,19] (80/97) p=0,229 |
| GRPO lượt gốc | +0,60* [+0,17; +1,05] (63/36) p=0,009 | 0,121 | - |
| GRPO A/A | - | - | −0,60* [−1,05; −0,16] (36/63) p=0,009 |
| GRPO mu=2 | −0,67* [−1,27; −0,05] (83/113) p=0,038 | 0,380 | −1,28* [−1,87; −0,70] (59/116) p=2e-05 |
| REINFORCE-EMA | 0,00 [−0,49; +0,48] (61/61) p=1,000 | 1,000 | −0,60* [−1,09; −0,13] (44/71) p=0,015 |
| SCST | +0,47 [−0,02; +0,96] (71/50) p=0,069 | 0,617 | −0,13 [−0,58; +0,32] (50/56) p=0,627 |
| RLOO | −0,60* [−1,14; −0,09] (60/87) p=0,032 | 0,380 | −1,21* [−1,74; −0,69] (46/100) p=9,2e-06 |
| PPO lambda=1 | +0,36 [−0,22; +0,96] (100/84) p=0,269 | 1,000 | −0,25 [−0,83; +0,33] (86/97) p=0,460 |
| PPO lambda=0.95 | −0,16 [−0,75; +0,44] (97/104) p=0,672 | 1,000 | −0,76* [−1,35; −0,17] (73/107) p=0,014 |
| Dr.GRPO | +0,07 [−0,39; +0,52] (57/54) p=0,850 | 1,000 | −0,54* [−1,01; −0,07] (47/71) p=0,034 |
| DAPO | −0,09 [−0,58; +0,40] (70/74) p=0,803 | 1,000 | −0,69* [−1,21; −0,18] (57/88) p=0,012 |
| REINFORCE++ | −0,11 [−0,64; +0,41] (64/69) p=0,729 | 1,000 | −0,72* [−1,21; −0,23] (49/81) p=0,006 |
| GSPO | −0,58* [−1,10; −0,07] (57/83) p=0,034 | 0,380 | −1,19* [−1,69; −0,70] (44/97) p=9,5e-06 |
| CISPO | +0,31 [−0,33; +0,96] (104/90) p=0,351 | 1,000 | −0,29 [−0,91; +0,31] (87/100) p=0,380 |
| SAPO | −1,03* [−1,72; −0,36] (95/141) p=0,003 | 0,053 | −1,64* [−2,35; −0,92] (93/166) p=6,7e-06 |
| DPO trực tuyến | −0,72* [−1,24; −0,22] (52/84) p=0,008 | 0,114 | −1,32* [−1,87; −0,80] (42/101) p=8,7e-07 |

Với Exec-Voronoi, chênh lệch, KTC và p khớp từng ký tự với `report/334` bảng 1.3. Cột p Holm có thể khác vì `report/334` hiệu chỉnh trên 18 phép so (có thêm hai lượt lô 128), ở đây là 16.

### b5. Đúng thao tác trên bước chạm (thăm dò)

| Cấu hình | click: P | click: R | click: F1 | long_press: số câu dự đoán (đúng) | long_press: P | long_press: R | long_press: F1 | Macro-F1 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| S1 | 99,76 | 92,26 | 95,86 | 10 (3) | 30,00 | 17,65 | 22,22 | 59,04 |
| SFT-cont | 99,74 | 94,40 | 97,00 | 6 (2) | 33,33 | 11,76 | 17,39 | 57,19 |
| GRPO lượt gốc | 99,74 | 94,24 | 96,91 | 8 (2) | 25,00 | 11,76 | 16,00 | 56,46 |
| GRPO A/A | 99,76 | 93,84 | 96,71 | 13 (3) | 23,08 | 17,65 | 20,00 | 58,35 |
| GRPO mu=2 | 99,76 | 91,79 | 95,61 | 9 (3) | 33,33 | 17,65 | 23,08 | 59,34 |
| REINFORCE-EMA | 99,74 | 93,75 | 96,65 | 7 (2) | 28,57 | 11,76 | 16,67 | 56,66 |
| SCST | 99,74 | 94,06 | 96,82 | 9 (2) | 22,22 | 11,76 | 15,38 | 56,10 |
| RLOO | 99,78 | 92,24 | 95,86 | 13 (4) | 30,77 | 23,53 | 26,67 | 61,26 |
| PPO lambda=1 | 99,76 | 94,47 | 97,04 | 13 (3) | 23,08 | 17,65 | 20,00 | 58,52 |
| PPO lambda=0.95 | 99,74 | 93,84 | 96,70 | 9 (2) | 22,22 | 11,76 | 15,38 | 56,04 |
| Dr.GRPO | 99,74 | 93,75 | 96,65 | 9 (2) | 22,22 | 11,76 | 15,38 | 56,02 |
| DAPO | 99,74 | 94,71 | 97,16 | 4 (2) | 50,00 | 11,76 | 19,05 | 58,10 |
| REINFORCE++ | 99,74 | 93,99 | 96,78 | 8 (2) | 25,00 | 11,76 | 16,00 | 56,39 |
| GSPO | 99,76 | 92,33 | 95,90 | 10 (3) | 30,00 | 17,65 | 22,22 | 59,06 |
| CISPO | 99,76 | 94,17 | 96,89 | 11 (3) | 27,27 | 17,65 | 21,43 | 59,16 |
| SAPO | 99,74 | 94,20 | 96,89 | 5 (2) | 40,00 | 11,76 | 18,18 | 57,54 |
| DPO trực tuyến | 99,73 | 92,51 | 95,99 | 8 (2) | 25,00 | 11,76 | 16,00 | 55,99 |
| *Câu chuẩn (để đối chiếu)* | 100,00 | 98,70 | 99,34 | 12 (12) | 100,00 | 70,59 | 82,76 | 91,05 |

Số mẫu: 4.446 click và 17 long_press. **Macro-F1 rất bấp bênh**: một nửa giá trị của nó đến từ 17 bước long_press, đúng thêm hay sai thêm một câu là Macro-F1 đổi khoảng vài điểm. Không nên dùng cột này để xếp hạng. Precision của click cũng gần 100% theo cấu tạo của dữ liệu, vì chỉ có 17 bước không phải click. `-` là không dự đoán câu nào.

Số lần câu bị nhận thành thao tác khác trên bước chạm (mọi lần đều là sai):

| Cấu hình | type | scroll | navigate_back | Tổng | Không có câu |
|---|:---:|:---:|:---:|:---:|:---:|
| S1 | 82 | 174 | 84 | 340 | 1 |
| SFT-cont | 73 | 101 | 74 | 248 | 1 |
| GRPO lượt gốc | 84 | 100 | 69 | 253 | 1 |
| GRPO A/A | 86 | 109 | 72 | 267 | 1 |
| GRPO mu=2 | 80 | 198 | 84 | 362 | 1 |
| REINFORCE-EMA | 89 | 103 | 84 | 276 | 1 |
| SCST | 83 | 97 | 80 | 260 | 1 |
| RLOO | 87 | 139 | 113 | 339 | 1 |
| PPO lambda=1 | 79 | 81 | 79 | 239 | 1 |
| PPO lambda=0.95 | 89 | 116 | 65 | 270 | 1 |
| Dr.GRPO | 84 | 110 | 80 | 274 | 1 |
| DAPO | 82 | 92 | 62 | 236 | 1 |
| REINFORCE++ | 78 | 107 | 79 | 264 | 1 |
| GSPO | 88 | 159 | 90 | 337 | 1 |
| CISPO | 84 | 92 | 78 | 254 | 1 |
| SAPO | 91 | 103 | 64 | 258 | 1 |
| DPO trực tuyến | 79 | 137 | 114 | 330 | 1 |
| *Câu chuẩn (để đối chiếu)* | 31 | 1 | 31 | 63 | 0 |

Ba lớp type, scroll, navigate_back không có nhãn nào trên bước chạm: precision bằng 0, recall và F1 không xác định, nên không đưa vào Macro-F1. Bước không có câu tính là sai cho lớp nhãn, không gán cho lớp nào.

**Bộ phân loại chưa được kiểm định.** `canon_action` là bảng từ khoá: dừng ở động từ đầu tiên nhận ra được, câu không có từ nào trong bảng thì mặc định là chạm, câu có chữ "back" ở bất kỳ đâu thì thành navigate_back. Hàng câu chuẩn cho biết chính câu chuẩn cũng bị nhận sai bao nhiêu lần.

### b6. Lời văn (chép từ `report/334` mục 4, không tính lại)

| Cấu hình | BLEU-4 | ROUGE-L | BERTScore | METEOR | CIDEr-D | SPICE | chrF |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| S1 | 51,56 | 67,35 | 66,33 | 36,79 | 416,12 | 44,37 | 61,26 |
| SFT-cont | 52,07 | 68,55 | 67,05 | 37,75 | 425,79 | 45,33 | 62,64 |
| GRPO lượt gốc | 52,36 | 68,36 | 67,07 | 37,92 | 430,05 | 45,79 | 62,87 |
| GRPO A/A | 52,97 | 68,44 | 67,09 | 37,55 | 430,92 | 46,00 | 62,39 |
| GRPO mu=2 | 50,84 | 67,00 | 65,90 | 37,13 | 416,91 | 44,47 | 61,87 |
| REINFORCE-EMA | 52,52 | 67,97 | 66,76 | 37,37 | 426,11 | 45,27 | 62,06 |
| SCST | 51,97 | 68,70 | 67,25 | 38,15 | 430,89 | 45,93 | 63,31 |
| RLOO | 52,00 | 67,33 | 66,31 | 37,00 | 422,10 | 45,26 | 61,65 |
| PPO lambda=1 | 50,70 | 68,25 | 66,78 | 37,86 | 420,72 | 44,98 | 63,00 |
| PPO lambda=0.95 | 50,67 | 67,96 | 66,54 | 37,89 | 419,53 | 44,81 | 62,85 |
| Dr.GRPO | 52,10 | 68,24 | 66,96 | 37,66 | 428,84 | 45,60 | 62,56 |
| DAPO | 52,45 | 68,49 | 67,00 | 37,75 | 427,17 | 45,50 | 62,63 |
| REINFORCE++ | 51,85 | 68,26 | 66,85 | 37,67 | 427,05 | 45,24 | 62,59 |
| GSPO | 51,15 | 67,39 | 66,26 | 37,33 | 420,61 | 45,24 | 62,22 |
| CISPO | 52,41 | 68,21 | 67,10 | 37,26 | 424,97 | 45,31 | 62,02 |
| SAPO | 51,12 | 67,54 | 66,08 | 37,19 | 415,61 | 43,85 | 61,88 |
| DPO trực tuyến | 51,93 | 67,78 | 66,61 | 37,40 | 424,90 | 45,42 | 62,24 |

Bảng này không có KTC vì chỉ chép điểm. SPICE là phần thưởng lúc train nên không phải thước độc lập với các lượt RL.

### b7. 50 câu lệch nhãn để người dùng duyệt (thăm dò)

Có 820 cặp (bước, câu) lệch nhãn khác nhau trên 17 cấu hình. Danh sách lấy lần lượt từng nhóm (nhãn, dự đoán), ưu tiên câu xuất hiện ở nhiều cấu hình, mỗi bước một câu trong một nhóm. Đây không phải mẫu ngẫu nhiên nên không dùng để ước lượng tỉ lệ sai. Cột cuối để trống cho người duyệt.

| # | Bước (episode, step) | Nhãn | Bộ phân loại | Câu mô hình | Câu chuẩn | Số cấu hình | Bộ phân loại đúng? |
|---|---|---|---|---|---|:---:|---|
| 1 | 19215, 1 | click | long_press | Long press on the Natalie Larson chat. | Open the Natalie Larson chat. | 17 | |
| 2 | 19093, 0 | click | long_press | Long press on the mail from Glow. | Click on the first message from the glow. | 11 | |
| 3 | 19307, 0 | click | long_press | Long press on the MakeMyTrip mail | click on MakeMyTrip mail to open | 11 | |
| 4 | 18226, 0 | click | long_press | Long press on the latest email from Cerebra Research. | Click on the cerebra research email | 9 | |
| 5 | 19942, 0 | click | long_press | Long press on the Cerebra Research mail | Click on the Cerebra Research Mail with the Image | 9 | |
| 6 | 19027, 1 | click | long_press | Long press on the Natalie Larson chat. | Open the Natalie larson chat. | 7 | |
| 7 | 19547, 0 | click | long_press | Long press on Cerebra Research Business meeting with the Clients email | Click on the Cerebra Research Business meeting with the Clients email | 6 | |
| 8 | 19669, 1 | click | long_press | Long press on the How are you, Natalie? message to view the details of this message. | Click on the How are you, Natalie? message to view the details and status of this message. | 4 | |
| 9 | 18493, 0 | click | long_press | Long press on the photo icon. | Click on the image icon on the Right side of the Chat box. | 2 | |
| 10 | 19091, 1 | click | long_press | Long press on Amelia Miller's chat. | Click on the chat of Amelia Miller. | 2 | |
| 11 | 18232, 1 | click | navigate_back | Go back to the previous screen | Click on the drop down next to train details | 17 | |
| 12 | 18249, 2 | click | navigate_back | Go back to the screen | Click on the Refine button | 17 | |
| 13 | 18262, 2 | click | navigate_back | Go back to the previous page to view the search option. | Click on the cross icon of the search bar to clear the search bar. | 17 | |
| 14 | 18291, 1 | click | navigate_back | Go back to the previous screen | Click on Search bar at the top of the screen | 17 | |
| 15 | 18311, 2 | click | navigate_back | go back to the previous page | click on the direct arrow downward button | 17 | |
| 16 | 18510, 0 | click | navigate_back | Go back to the screen | Click on the three dots icon at the top right of the screen | 17 | |
| 17 | 18615, 2 | click | navigate_back | Go back to the previous page | Click on the share icon at the top right corner of the screen | 17 | |
| 18 | 18678, 1 | click | navigate_back | go back again | click on close | 17 | |
| 19 | 18744, 0 | click | navigate_back | Go back to the previous page. | Click on the back icon on the top left corner of the screen. | 17 | |
| 20 | 18243, 6 | click | scroll | Swipe up to view other products | Click on the centre table Bronze tempered | 17 | |
| 21 | 18302, 4 | click | scroll | Scroll up on the screen. | Click on the 'like an oven'. | 17 | |
| 22 | 18358, 2 | click | scroll | Swipe up | Click on what are you grateful for? option | 17 | |
| 23 | 18406, 1 | click | scroll | scroll up | click on the second product | 17 | |
| 24 | 18427, 7 | click | scroll | swipe up for recipe | click on the start cooking button | 17 | |
| 25 | 18485, 5 | click | scroll | Swipe up to view the product details | Click on the view product details | 17 | |
| 26 | 18566, 8 | click | scroll | Swipe up the Dates up to 30th June | Set the Date as Fri, June 30 | 17 | |
| 27 | 18566, 13 | click | scroll | Swipe up the minutes up to 30 | Set the minutes to 30 | 17 | |
| 28 | 18621, 3 | click | scroll | Swipe up for the progress report | Click on the Streak column | 17 | |
| 29 | 18423, 3 | click | type | Type H&M relaxed printed t-shirts for men | Click on the Tick icon at the bottom right corner of the screen. | 17 | |
| 30 | 18470, 5 | click | type | Enter I will add the strawberries on the top of the cake | Click on the tick icon at the top left of the screen | 17 | |
| 31 | 18471, 7 | click | type | Type Rahul as the first name. | Click on the Arrow icon at the bottom right corner of the keypad. | 17 | |
| 32 | 18481, 8 | click | type | enter the value 8 | enter the second value | 17 | |
| 33 | 18481, 9 | click | type | enter the second value | click on tick icon at the bottom | 17 | |
| 34 | 18552, 4 | click | type | enter the value 90 | enter the value 90 | 17 | |
| 35 | 18800, 8 | click | type | Enter the 4500 value in the second unit | Enter the 4500 value in the second unit | 17 | |
| 36 | 18800, 9 | click | type | Enter the 4500 value in the second unit | Enter the 4500 value in the second unit | 17 | |
| 37 | 18804, 6 | click | type | Type No in the Second Answer choice input box. | Click on the Second Answer Choices Input box. | 17 | |
| 38 | 18377, 1 | long_press | click | Click on the Feel Good playlist. | Long press on the feel good playlist. | 17 | |
| 39 | 19261, 3 | long_press | click | Click on the Popular-YogaPoses.pdf file | Long press on the Popular-YogaPoses.pdf file | 17 | |
| 40 | 19147, 0 | long_press | click | Click on the Kid 1 audio recording | long press on Kid 1 recording | 15 | |
| 41 | 18384, 4 | long_press | click | Click on the title section to add title of this document. | Long press on the back space key to clear the title section. | 14 | |
| 42 | 20089, 2 | long_press | click | Click on the three dots icon of the second file. | Long press the duplicate folder of Yerma. | 14 | |
| 43 | 18344, 0 | long_press | click | Click on the Google Community Team mail | long press on the google community team mail | 11 | |
| 44 | 19931, 2 | long_press | click | Click on the three dots icon of the file The Red and the Black. | Long press on the file with the name The red and the black to select it. | 11 | |
| 45 | 18211, 0 | long_press | click | Click on the three dots icon of the folder My Favorite Book | Long press on the folder My Favorite book. | 10 | |
| 46 | 18534, 0 | long_press | click | Click on the Scribd, me 2 email | long press on the scribd email | 9 | |
| 47 | 18384, 5 | long_press | navigate_back | Long press on the back space key to clear the title section. | Long press on the back space key to clear the title section. | 17 | |
| 48 | 20117, 5 | long_press | navigate_back | Long press on the back space key of key board to clear the title section. | Long press on the back space key of key board to clear the title section. | 17 | |
| 49 | 20117, 6 | long_press | navigate_back | Long press on the back space key of key board to clear the title section. | Long press on the back space key of key board to clear the title section. | 17 | |
| 50 | 20117, 4 | long_press | type | Type First Try of Clara in the title bar to add title on this audio. | Long press on the back space key of key board to clear the title section. | 17 | |

## (c) Phần chưa chấm được và vì sao

1. **Recall của Back, scroll, nhập chữ ở 6 cấu hình: chưa có, cần GPU.** GRPO A/A, REINFORCE-EMA, SCST, RLOO, PPO lambda=1, PPO lambda=0.95 chưa sinh câu trên 2.495 bước không chạm. Không tự chạy.
2. **11 cấu hình còn lại đã có số ở `report/334` mục 5.** Chỉ dẫn ghi các cấu hình RL chưa sinh câu trên bước không chạm; điều này đã cũ với các cấu hình trong bảng dưới. Số được chép lại, không tính lại. Đây là tỉ lệ câu mô hình cùng loại thao tác với câu chuẩn, theo từng loại bước, nên gần với recall nhưng không trùng định nghĩa ở b5 (b5 so với nhãn thao tác).

| Cấu hình | scroll (n=755) | input_text (n=494) | navigate_back (n=270) |
|---|:---:|:---:|:---:|
| S1 | 83,97 | 81,58 | 72,96 |
| SFT-cont | 76,82 | 80,36 | 71,11 |
| GRPO lượt gốc | 77,75 | 79,55 | 67,04 |
| GRPO A/A | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| GRPO mu=2 | 82,91 | 76,11 | 70,74 |
| REINFORCE-EMA | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| SCST | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| RLOO | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| PPO lambda=1 | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| PPO lambda=0.95 | chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU |
| Dr.GRPO | 77,22 | 79,15 | 71,11 |
| DAPO | 75,89 | 79,15 | 67,78 |
| REINFORCE++ | 77,35 | 80,16 | 68,89 |
| GSPO | 81,85 | 79,96 | 71,85 |
| CISPO | 76,16 | 82,19 | 69,63 |
| SAPO | 75,89 | 81,38 | 68,52 |
| DPO trực tuyến | 79,47 | 80,16 | 76,30 |

3. **Precision, F1 của Back, scroll, nhập chữ: chưa có** cho mọi cấu hình. Cần gộp câu trên cả bước chạm và không chạm rồi chấm bằng một bộ phân loại đã kiểm định.
4. **Lớp wait và open_app: chưa có.** `canon_action` không có hai lớp này; câu "open ..." bị gộp vào chạm.
5. **Độ chính xác của bộ phân loại thao tác: chưa có.** Cần người duyệt danh sách b7 và một mẫu ngẫu nhiên.
6. **KTC cho F1 thao tác và cho lời văn: chưa có.** Chỉ dẫn chỉ yêu cầu KTC cho GA, Exec-Box và Exec-Voronoi.
7. **Dao động giữa các hạt giống: chưa có cho các thuật toán so với GRPO.** Riêng S1 và GRPO lượt gốc có thêm hạt giống 202 ở `report/334` mục 3 (Exec-Voronoi 59,62 và 59,94), không nằm trong danh sách 17 cấu hình này. KTC ở trên chỉ phản ánh việc chọn bước test, không phản ánh việc train lại.

## (d) Phụ lục: mã script nguyên văn

Chạy: `python3 rl_4_metric.py --root <gốc kho> --out RL_4_METRIC.md`. Bản trong kho: `_bundles/rl_4_metric_23_12/rl_4_metric.py`.

~~~~python
# -*- coding: utf-8 -*-
"""Chấm lại 17 cấu hình (2 mốc + 15 lượt RL) theo 4 nhóm metric, chỉ từ tệp có sẵn. Không GPU, không mạng.

    python3 rl_4_metric.py --root <gốc kho> --out RL_4_METRIC.md

Chỉ dẫn: report/ACTION_RL_4_METRIC_23_12_2026.md. Hàm so(), holm(), fp() lấy thẳng từ harness/bang_tong_hop.py,
canon_action() từ harness/metric_exec.py; mã trong harness/ giữ nguyên. Lệch số neo hoặc lệch report/334 thì dừng, không ghi tệp.
"""
import argparse, collections, json, os, re, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
ROOT = os.path.abspath(a.root)
sys.argv = sys.argv[:1]                       # bang_tong_hop đọc sys.argv để chọn B
sys.path.insert(0, os.path.join(ROOT, "harness"))
import bang_tong_hop as T                     # so(), holm(), fp(), v(), sg()
import metric_exec as M
import score_run as S

assert T.B == 10000, T.B
T0 = time.time()
log = lambda *x: print(f"[{time.time() - T0:6.1f}s]", *x, flush=True)
log(f"[cấu hình] root={ROOT} · B={T.B} · seed={S.SEED}")

B1, B2 = "_bundles/chu_thuong_28_11/ds/runs/", "_bundles/chu_thuat_toan_29_11/ds/runs/"
# (mã, tên dễ hiểu, tệp, tên ở report/334 mục 3-4, nhãn ở bảng 1.3, tên ở mục 5 hoặc None)
CH = [
    ("S1", "S1: chỉ học theo câu mẫu (mốc)", "runs/score_s1_seed101_raw.jsonl", "S1/101", "điểm xuất phát", "S1/101"),
    ("SFT-cont", "S1 học tiếp theo câu mẫu, không RL (mốc)", "runs/luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl", "SFT tiếp (= SFT-cont)", "SFT tiếp", "SFT-cont (= SFT tiếp)"),
    ("GRPO lượt gốc", "GRPO, lượt gốc", B1 + "score_ck500_test_raw.jsonl", "ck500 (GRPO + SPICE)", "GRPO (lượt gốc)", "ck500 (GRPO + SPICE)"),
    ("GRPO A/A", "GRPO, chạy lại cùng công thức (A/A)", B1 + "score_grpo_spice_aa_101_test_raw.jsonl", "GRPO + SPICE chạy lại (A/A)", "GRPO (A/A)", None),
    ("GRPO mu=2", "GRPO, học hai lượt trên mỗi lô câu", B2 + "score_grpo_spice_101_mu2g_test_raw.jsonl", "GRPO μ=2 (1000 bước)", "GRPO μ = 2", "GRPO μ=2"),
    ("REINFORCE-EMA", "REINFORCE, mốc là trung bình trượt", "runs/luoi/7_11/test_u_3/score_reinforce_spice_101_test_raw.jsonl", "REINFORCE + SPICE", "REINFORCE (mốc EMA)", None),
    ("SCST", "SCST, mốc là câu viết khi không lấy mẫu", "runs/luoi/test_2_11/score_scst_spice_101_test_raw.jsonl", "SCST + SPICE", "SCST", None),
    ("RLOO", "RLOO, mốc là trung bình các câu còn lại", "runs/luoi/7_11/test_u_3/score_rloo_spice_101_test_raw.jsonl", "RLOO + SPICE", "RLOO", None),
    ("PPO lambda=1", "PPO, λ = 1", "runs/luoi/14_11/test_c_ppo/score_ppo_l1_101_test_raw.jsonl", "PPO λ=1 (1000 bước)", "PPO, GAE λ = 1", None),
    ("PPO lambda=0.95", "PPO, λ = 0,95", "runs/luoi/14_11/test_c_ppo/score_ppo_l95_101_test_raw.jsonl", "PPO λ=0,95 (1000 bước)", "PPO, GAE λ = 0,95", None),
    ("Dr.GRPO", "Dr.GRPO, bỏ chuẩn hoá độ lệch và độ dài", B2 + "score_drgrpo_full_spice_101_test_raw.jsonl", "Dr.GRPO đầy đủ + SPICE", "Dr.GRPO", "Dr.GRPO"),
    ("DAPO", "DAPO, bỏ các nhóm câu bằng điểm", B2 + "score_dapo_ds_spice_101_test_raw.jsonl", "DAPO + SPICE", "DAPO", "DAPO"),
    ("REINFORCE++", "REINFORCE++, chuẩn hoá trên cả lô 64", B2 + "score_rpp_spice_101_p8_test_raw.jsonl", "REINFORCE++ lô 64 + SPICE", "REINFORCE++ (chuẩn hoá", "REINFORCE++ lô 64"),
    ("GSPO", "GSPO, tính tỉ số trên cả câu", B2 + "score_gspo_spice_101_s1000g_test_raw.jsonl", "GSPO + SPICE (1000 bước)", "GSPO", "GSPO"),
    ("CISPO", "CISPO, kẹp trọng số", "runs/luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl", "CISPO + SPICE (1000 bước)", "CISPO", "CISPO"),
    ("SAPO", "SAPO, cổng mềm thay cho kẹp", "runs/luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl", "SAPO + SPICE (1000 bước)", "SAPO", "SAPO"),
    ("DPO trực tuyến", "DPO trực tuyến, học từ cặp câu tốt và kém", B2 + "score_dpo_on_spice_101_test_raw.jsonl", "DPO trực tuyến + SPICE", "DPO trực tuyến", "DPO trực tuyến"),
]
TEN = [c[0] for c in CH]
AA, GOC = "GRPO A/A", "GRPO lượt gốc"
NEO = {"S1": (66.79, 65.49, 59.11), "SFT-cont": (67.58, 66.64, 60.16), "GRPO lượt gốc": (67.94, 67.02, 60.65),
       "GRPO A/A": (67.42, 66.41, 59.74), "SCST": (67.76, 66.88, 60.54)}
COT = (("ga", "GA"), ("box", "Exec-Box"), ("vor", "Exec-Voronoi"))


def dung(cau):
    log("⛔ DỪNG:", cau)
    sys.exit(1)


# ───────── nạp ─────────
def jl(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return [json.loads(l) for l in f]


kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))
BOX = {kh(d): d["box"] for d in jl("harness/dg1_cache/test_ac/descriptors.jsonl") if d.get("box")}
CHAM = {kh(r): r for r in jl("harness/dg1_cache/test_ac/test.jsonl") if r["action"]["action_type"] in ("click", "long_press")}
NHAN = {k: r["action"]["action_type"] for k, r in CHAM.items()}
dem = collections.Counter(NHAN.values())
log("[dữ liệu] bước chạm", len(CHAM), dict(dem), "· có box", sum(k in BOX for k in CHAM))
if len(CHAM) != 4463 or dem["click"] != 4446 or dem["long_press"] != 17:
    dung("số bước chạm khác 4.446 click + 17 long_press")

KHONG_CAU = "(không có câu)"
D, RAW = {}, {}
for ten, _, tep, *_r in CH:
    rows = jl(tep)
    X = {}
    for r in rows:
        k = kh(r)
        p, b = r.get("pred_xy"), BOX.get(k)
        ga = int(bool(p and b) and b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3])
        dk = int(bool(r.get("action_ok", 0) and r.get("toggle_ok", 0)))
        sent = r.get("sent")
        lop = M.canon_action(sent, strict_back=True) if sent else KHONG_CAU
        X[k] = dict(ga=ga, box=dk * ga, vor=int(r.get("executable", 0)), cum=r.get("app") or f"ep{r['episode_id']}",
                    lop="click" if lop == "tap" else lop, sent=sent or "")
    if len(rows) != 4463 or set(X) != set(CHAM):
        dung(f"{ten}: {len(rows)} dòng, tập khoá khác tập bước chạm")
    D[ten] = X
    log(f"[nạp] {ten:16s} {len(X)} bước · không có câu {sum(x['lop'] == KHONG_CAU for x in X.values())} · {tep}")
DIEM = {t: {c: T.tb(D[t], c) for c, _ in COT} for t in TEN}

# ───────── số neo ─────────
for t, neo in NEO.items():
    ra = tuple(DIEM[t][c] for c, _ in COT)
    log(f"[neo] {t:14s} cần {neo} · ra " + " / ".join(f"{x:.2f}" for x in ra))
    if any(abs(x - y) > 0.02 for x, y in zip(ra, neo)):
        dung(f"số neo {t} lệch quá 0,02")
log("✅ 5 số neo khớp")

# ───────── report/334 ─────────
MD = open(os.path.join(ROOT, "report/334_BANG_KET_QUA_TONG_HOP.md"), encoding="utf-8").read()


def muc(dau, cuoi):
    i = MD.index(dau)
    return MD[i:MD.index(cuoi, i + 5)]


def bang(doan):
    out = {}
    for l in doan.splitlines():
        if l.startswith("|"):
            o = [re.sub(r"\*\*|</?u>|<sup>.*?</sup>", "", x).strip() for x in l.strip("|").split("|")]
            out[o[0].strip("*").strip()] = o
    return out


so334 = lambda s: float(s.strip("*").replace("−", "-").replace(",", "."))
B3 = {l[1]: l for l in ([re.sub(r"\*|</?u>", "", x).strip() for x in d.strip("|").split("|")]
                        for d in muc("## 3. Tập kiểm", "### 3b.").splitlines() if d.startswith("|")) if len(l) > 5}
B4, B5 = bang(muc("## 4. Tập kiểm", "## 5. Tập kiểm")), bang(muc("## 5. Tập kiểm", "## 6. DEV-v3"))
B13 = bang(muc("**Bảng 1.3", "a: PPO một câu nhắc"))
for ten, _, _, t3, *_r in CH:
    e, d3 = so334(B3[t3][3]), so334(B3[t3][4])
    if abs(e - DIEM[ten]["vor"]) > 0.0051 or abs(d3 - DIEM[ten]["box"]) > 0.0051:
        dung(f"{ten}: report/334 mục 3 ghi {e} / {d3}, tính ra {DIEM[ten]['vor']:.2f} / {DIEM[ten]['box']:.2f}")
log("✅ Exec-Voronoi và Exec-Box của 17 cấu hình khớp report/334 mục 3 (cột exec và D.3)")
CHU_COT = ["BLEU-4", "METEOR", "ROUGE-L", "CIDEr-D", "SPICE", "chrF", "BERTScore"]
dau4 = [x.replace(" ↑", "") for x in B4["nhánh"][1:8]]
if dau4 != CHU_COT:
    dung(f"thứ tự cột mục 4 đổi: {dau4}")
CHU = {ten: dict(zip(CHU_COT, [x.strip("*") for x in B4[t3][1:8]])) for ten, _, _, t3, *_r in CH}

# ───────── so ghép cặp ─────────
SO = {}
for c, tc in COT:
    for moc in (AA, GOC):
        for t in TEN:
            if t != moc:
                SO[t, moc, c] = T.so(D[t], D[moc], c)
        log(f"[bootstrap] {tc} so {moc}: xong {len(TEN) - 1} phép")
HOLM = {c: T.holm({t: SO[t, AA, c]["p"] for t in TEN if t != AA}) for c, _ in COT}


def o_so(r):
    st = "*" if r["lo"] > 0 or r["hi"] < 0 else ""
    return f"{T.sg(r['d'])}{st} [{T.sg(r['lo'])}; {T.sg(r['hi'])}] ({r['cu']}/{r['ph']}) p={T.fp(r['p'])}"


for ten, _, _, _, n13, _5 in CH:
    hang = [o for k, o in B13.items() if k.startswith(n13)]
    if len(hang) != 1:
        dung(f"{ten}: tìm thấy {len(hang)} hàng ở bảng 1.3")
    for moc, cot in ((AA, 1), (GOC, 2)):
        if ten != moc and o_so(SO[ten, moc, "vor"]) != hang[0][cot]:
            dung(f"{ten} so {moc}: 334 ghi «{hang[0][cot]}», tính ra «{o_so(SO[ten, moc, 'vor'])}»")
log("✅ Δ, KTC, số bước hơn/kém và p của Exec-Voronoi khớp từng ký tự với report/334 bảng 1.3 (32 phép so)")


# ───────── đúng thao tác ─────────
def prf(lop):
    """lop: {khoá: lớp dự đoán} → từng lớp nhãn (n, P, R, F1), Macro-F1 trên hai lớp có nhãn."""
    out = {}
    for c in ("click", "long_press"):
        tp = sum(lop[k] == c and NHAN[k] == c for k in NHAN)
        du = sum(x == c for x in lop.values())
        P = tp / du if du else 0.0
        R = tp / dem[c]
        out[c] = dict(n=dem[c], tp=tp, du=du, P=100 * P, R=100 * R, F=100 * (2 * P * R / (P + R) if P + R else 0.0))
    out["macro"] = (out["click"]["F"] + out["long_press"]["F"]) / 2
    out["sai"] = collections.Counter(x for x in lop.values() if x not in ("click", "long_press"))
    return out


F = {t: prf({k: x["lop"] for k, x in D[t].items()}) for t in TEN}
LG = {k: M.canon_action(r["gold_instruction"], strict_back=True) for k, r in CHAM.items()}
FG = prf({k: "click" if x == "tap" else x for k, x in LG.items()})
if set().union(*(set(F[t]["sai"]) for t in TEN)) - {"type", "scroll", "navigate_back", KHONG_CAU}:
    dung("có lớp dự đoán lạ")
LECH = collections.defaultdict(list)                       # (nhãn, dự đoán) → câu duy nhất
gom = collections.defaultdict(list)
for t in TEN:
    for k, x in D[t].items():
        if x["lop"] not in (NHAN[k], KHONG_CAU):
            gom[NHAN[k], x["lop"], k, x["sent"]].append(t)
for (n, l, k, s), ts in sorted(gom.items(), key=lambda z: (-len(z[1]), z[0][2], z[0][3])):
    if not any(k == kk for kk, _, _ in LECH[n, l]):        # mỗi bước một câu trong từng nhóm
        LECH[n, l].append((k, s, ts))
CAU50, i = [], 0
while len(CAU50) < 50 and any(len(x) > i for x in LECH.values()):   # lấy lần lượt từng nhóm
    for nl in sorted(LECH):
        if len(LECH[nl]) > i and len(CAU50) < 50:
            CAU50.append((nl, *LECH[nl][i]))
    i += 1
CAU50.sort(key=lambda z: z[0])
log(f"[thao tác] {len(gom)} cặp (bước, câu) lệch nhãn khác nhau; xuất {len(CAU50)} câu")

# ───────── ghi báo cáo ─────────
W = []
w = W.append
v, sg = T.v, T.sg
nua = SO[GOC, AA, "vor"]
sao = lambda t, c: "" if t == AA else ("†" if HOLM[c][t] < 0.05 else ("*" if SO[t, AA, c]["lo"] > 0 or SO[t, AA, c]["hi"] < 0 else ""))
con = {c: [t for t in TEN if t != AA and HOLM[c][t] < 0.05] for c, _ in COT}
w("# Các cấu hình RL chấm theo 4 nhóm metric\n")
w("> Sinh tự động trên Kaggle CPU ngày " + time.strftime("%d/%m/%Y", time.gmtime(time.time() + 7 * 3600)) +
  " bằng mã ở phụ lục, theo `report/ACTION_RL_4_METRIC_23_12_2026.md`. Chỉ dùng tệp có sẵn: không GPU, không train, không sinh câu mới.\n")
w("**Cách đọc.** Exec-Voronoi là metric chính đã chọn trước khi chạy. GA và F1 thao tác được thêm sau khi đã xem kết quả, "
  "Exec-Box cũng mới đề xuất, nên các cột này chỉ là phân tích thăm dò. Báo cáo không kết luận phương pháp nào \"tốt nhất\".\n")
w("Tập test có 4.463 bước chạm. Mỗi cấu hình trong bảng là một lượt train (hạt giống 101). Các lượt RL cùng dùng phần thưởng SPICE; hai mốc S1 và SFT-cont không dùng RL.\n")

w("## (a) Bảng ngắn\n")
w("| Phương pháp | Exec-Voronoi (chính) | Chênh so GRPO chạy lại | Đúng chỗ (GA) | Exec-Box | Đúng thao tác: F1 chạm | BLEU-4 | ROUGE-L | BERTScore |")
w("|---|" + ":---:|" * 8)
for t, d, *_r in CH:
    ch = "0 (mốc so)" if t == AA else sg(SO[t, AA, "vor"]["d"]) + sao(t, "vor")
    w(f"| {d} | {v(DIEM[t]['vor'])} | {ch} | {v(DIEM[t]['ga'])} | {v(DIEM[t]['box'])} | {v(F[t]['click']['F'])} | "
      f"{CHU[t]['BLEU-4']} | {CHU[t]['ROUGE-L']} | {CHU[t]['BERTScore']} |")
w("")
w("Đơn vị: %. `*` là khoảng tin cậy 95% không chứa 0; `†` là vẫn còn ý nghĩa sau hiệu chỉnh Holm trên 16 phép so.\n")
w("- **Exec-Voronoi**: câu đúng loại thao tác, không ngược trạng thái bật/tắt, và điểm bộ trỏ chọn lệch điểm chạm chuẩn không quá 14% mỗi cạnh màn hình, đồng thời gần phần tử đích hơn mọi phần tử khác.")
w("- **Đúng chỗ (GA)**: điểm bộ trỏ rơi vào trong hộp của phần tử đích, chưa xét câu chữ.")
w("- **Exec-Box**: như GA nhưng câu còn phải đúng loại thao tác và không ngược trạng thái.")
w("- **F1 chạm**: câu có được nhận ra là câu bảo chạm hay không. Gần như mọi bước ở đây đều là chạm nên cột này luôn cao và ít phân biệt các phương pháp.")
w("- **BLEU-4, ROUGE-L, BERTScore**: câu giống câu chuẩn tới đâu.\n")
w(f"Hai lượt GRPO cùng công thức (lượt gốc và lượt chạy lại) đã lệch nhau {v(abs(nua['d']))} điểm Exec-Voronoi. "
  "Hai lượt này khác mã chạy và phiên bản thư viện. Vì vậy chênh lệch cỡ dưới một điểm, đo trên một lượt train, chưa đủ để quy cho thuật toán.\n")
for c, tc in COT:
    w(f"- {tc}: còn ý nghĩa sau Holm khi so với GRPO chạy lại: " +
      ("; ".join(f"{t} ({sg(SO[t, AA, c]['d'])})" for t in con[c]) if con[c] else "không có cấu hình nào") + ".")
w("")

w("## (b) Bảng đầy đủ\n")
w("### b1. Điểm ba metric theo vị trí (4.463 bước chạm, %)\n")
w("| Cấu hình | GA | Exec-Box | Exec-Voronoi | Tệp thô |\n|---|:---:|:---:|:---:|---|")
for t, _, tep, *_r in CH:
    w(f"| {t} | {v(DIEM[t]['ga'])} | {v(DIEM[t]['box'])} | {v(DIEM[t]['vor'])} | `{tep}` |")
w("")
co_box = sum(k in BOX for k in CHAM)
w(f"{len(CHAM) - co_box} bước không có hộp phần tử nên luôn tính không đạt ở GA và Exec-Box; mẫu số vẫn là 4.463. "
  "Exec-Voronoi và Exec-Box khớp cột exec và D.3 ở `report/334` mục 3 cho cả 17 cấu hình.\n")
w("Các ô ở b2 đến b4 ghi: chênh lệch [KTC 95%] (số bước hơn/số bước kém) p McNemar chính xác. KTC lấy bằng bootstrap ghép cặp theo cụm app, "
  f"B = 10.000, seed {S.SEED}. `*` là KTC không chứa 0. Holm tính riêng cho từng metric, trên 16 phép so với A/A.\n")
for n, (c, tc) in zip(("b2", "b3", "b4"), (COT[2], COT[0], COT[1])):
    w(f"### {n}. {tc}{' (metric chính)' if c == 'vor' else ' (thăm dò)'}\n")
    w("| Cấu hình | So GRPO A/A (chính) | p Holm | So GRPO lượt gốc (phụ) |\n|---|:---:|:---:|:---:|")
    for t in TEN:
        w(f"| {t} | {'-' if t == AA else o_so(SO[t, AA, c])} | {'-' if t == AA else T.fp(HOLM[c][t])} | {'-' if t == GOC else o_so(SO[t, GOC, c])} |")
    w("")
w("Với Exec-Voronoi, chênh lệch, KTC và p khớp từng ký tự với `report/334` bảng 1.3. Cột p Holm có thể khác vì "
  "`report/334` hiệu chỉnh trên 18 phép so (có thêm hai lượt lô 128), ở đây là 16.\n")

w("### b5. Đúng thao tác trên bước chạm (thăm dò)\n")
w("| Cấu hình | click: P | click: R | click: F1 | long_press: số câu dự đoán (đúng) | long_press: P | long_press: R | long_press: F1 | Macro-F1 |")
w("|---|" + ":---:|" * 8)
for t, f in [(t, F[t]) for t in TEN] + [("*Câu chuẩn (để đối chiếu)*", FG)]:
    c, l = f["click"], f["long_press"]
    w(f"| {t} | {v(c['P'])} | {v(c['R'])} | {v(c['F'])} | {l['du']} ({l['tp']}) | {v(l['P']) if l['du'] else '-'} | {v(l['R'])} | {v(l['F'])} | {v(f['macro'])} |")
w("")
w("Số mẫu: 4.446 click và 17 long_press. **Macro-F1 rất bấp bênh**: một nửa giá trị của nó đến từ 17 bước long_press, "
  "đúng thêm hay sai thêm một câu là Macro-F1 đổi khoảng vài điểm. Không nên dùng cột này để xếp hạng. "
  "Precision của click cũng gần 100% theo cấu tạo của dữ liệu, vì chỉ có 17 bước không phải click. `-` là không dự đoán câu nào.\n")
w("Số lần câu bị nhận thành thao tác khác trên bước chạm (mọi lần đều là sai):\n")
w("| Cấu hình | type | scroll | navigate_back | Tổng | Không có câu |\n|---|:---:|:---:|:---:|:---:|:---:|")
for t, f in [(t, F[t]) for t in TEN] + [("*Câu chuẩn (để đối chiếu)*", FG)]:
    s = f["sai"]
    w(f"| {t} | {s['type']} | {s['scroll']} | {s['navigate_back']} | {s['type'] + s['scroll'] + s['navigate_back']} | {s[KHONG_CAU]} |")
w("")
w("Ba lớp type, scroll, navigate_back không có nhãn nào trên bước chạm: precision bằng 0, recall và F1 không xác định, nên không đưa vào Macro-F1. "
  "Bước không có câu tính là sai cho lớp nhãn, không gán cho lớp nào.\n")
w("**Bộ phân loại chưa được kiểm định.** `canon_action` là bảng từ khoá: dừng ở động từ đầu tiên nhận ra được, câu không có từ nào trong bảng thì mặc định là chạm, "
  "câu có chữ \"back\" ở bất kỳ đâu thì thành navigate_back. Hàng câu chuẩn cho biết chính câu chuẩn cũng bị nhận sai bao nhiêu lần.\n")

w("### b6. Lời văn (chép từ `report/334` mục 4, không tính lại)\n")
w("| Cấu hình | BLEU-4 | ROUGE-L | BERTScore | METEOR | CIDEr-D | SPICE | chrF |\n|---|" + ":---:|" * 7)
for t in TEN:
    w(f"| {t} | " + " | ".join(CHU[t][x] for x in ("BLEU-4", "ROUGE-L", "BERTScore", "METEOR", "CIDEr-D", "SPICE", "chrF")) + " |")
w("")
w("Bảng này không có KTC vì chỉ chép điểm. SPICE là phần thưởng lúc train nên không phải thước độc lập với các lượt RL.\n")

w(f"### b7. {len(CAU50)} câu lệch nhãn để người dùng duyệt (thăm dò)\n")
w(f"Có {len(gom)} cặp (bước, câu) lệch nhãn khác nhau trên 17 cấu hình. Danh sách lấy lần lượt từng nhóm (nhãn, dự đoán), "
  "ưu tiên câu xuất hiện ở nhiều cấu hình, mỗi bước một câu trong một nhóm. Đây không phải mẫu ngẫu nhiên nên không dùng để ước lượng tỉ lệ sai. Cột cuối để trống cho người duyệt.\n")
w("| # | Bước (episode, step) | Nhãn | Bộ phân loại | Câu mô hình | Câu chuẩn | Số cấu hình | Bộ phân loại đúng? |\n|---|---|---|---|---|---|:---:|---|")
sach = lambda s: re.sub(r"\s+", " ", s).replace("|", "\\|").strip()
for i, ((n, l), k, s, ts) in enumerate(CAU50, 1):
    w(f"| {i} | {k[0]}, {k[1]} | {n} | {l} | {sach(s)} | {sach(CHAM[k]['gold_instruction'])} | {len(ts)} | |")
w("")

w("## (c) Phần chưa chấm được và vì sao\n")
thieu = [c for c in CH if c[5] is None]
co5 = [c for c in CH if c[5] is not None]
w(f"1. **Recall của Back, scroll, nhập chữ ở {len(thieu)} cấu hình: chưa có, cần GPU.** " + ", ".join(c[0] for c in thieu) +
  " chưa sinh câu trên 2.495 bước không chạm. Không tự chạy.")
w(f"2. **{len(co5)} cấu hình còn lại đã có số ở `report/334` mục 5.** Chỉ dẫn ghi các cấu hình RL chưa sinh câu trên bước không chạm; "
  "điều này đã cũ với các cấu hình trong bảng dưới. Số được chép lại, không tính lại. Đây là tỉ lệ câu mô hình cùng loại thao tác với câu chuẩn, "
  "theo từng loại bước, nên gần với recall nhưng không trùng định nghĩa ở b5 (b5 so với nhãn thao tác).\n")
w("| Cấu hình | scroll (n=755) | input_text (n=494) | navigate_back (n=270) |\n|---|:---:|:---:|:---:|")
if [x.split(" ")[0] for x in B5["nhánh"][2:7]] != ["scroll", "wait", "input_text", "open_app", "navigate_back"]:
    dung("thứ tự cột mục 5 đổi")
for c in CH:
    w(f"| {c[0]} | " + (" | ".join(B5[c[5]][j] for j in (2, 4, 6)) if c[5] else "chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU") + " |")
w("")
w("3. **Precision, F1 của Back, scroll, nhập chữ: chưa có** cho mọi cấu hình. Cần gộp câu trên cả bước chạm và không chạm rồi chấm bằng một bộ phân loại đã kiểm định.")
w("4. **Lớp wait và open_app: chưa có.** `canon_action` không có hai lớp này; câu \"open ...\" bị gộp vào chạm.")
w("5. **Độ chính xác của bộ phân loại thao tác: chưa có.** Cần người duyệt danh sách b7 và một mẫu ngẫu nhiên.")
w("6. **KTC cho F1 thao tác và cho lời văn: chưa có.** Chỉ dẫn chỉ yêu cầu KTC cho GA, Exec-Box và Exec-Voronoi.")
w("7. **Dao động giữa các hạt giống: chưa có cho các thuật toán so với GRPO.** Riêng S1 và GRPO lượt gốc có thêm hạt giống 202 ở `report/334` mục 3 (Exec-Voronoi 59,62 và 59,94), không nằm trong danh sách 17 cấu hình này. KTC ở trên chỉ phản ánh việc chọn bước test, không phản ánh việc train lại.\n")

w("## (d) Phụ lục: mã script nguyên văn\n")
w("Chạy: `python3 rl_4_metric.py --root <gốc kho> --out RL_4_METRIC.md`. Bản trong kho: `_bundles/rl_4_metric_23_12/rl_4_metric.py`.\n")
w("~~~~python\n" + open(os.path.abspath(__file__), encoding="utf-8").read().rstrip("\n") + "\n~~~~")
with open(a.out, "w", encoding="utf-8") as f:
    f.write("\n".join(W) + "\n")
log("✅ XONG →", a.out, os.path.getsize(a.out), "byte")
~~~~
