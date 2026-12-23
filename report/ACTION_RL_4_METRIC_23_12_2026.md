# ACTION 23/12/2026: chấm lại các cấu hình RL theo 4 nhóm metric

> Chép nguyên văn từ ba ảnh chụp màn hình trong `My Documents [23-12-2026 20_10].zip` (đã xoá sau khi soát).
> Ba ảnh nối tiếp và chồng nhau ở mục "4) Exec" và "SỐ NEO", nên không thiếu đoạn nào.
> Con trỏ chuột che một dấu ngoặc ở mục THỐNG KÊ; đọc là "(B=10000, cùng seed)".
> Câu hỏi đi kèm ảnh: *"Bạn cho tôi xin 1 prompt trước để hướng dẫn chat khác chạy theo 4 metric mình đã chốt
> (chat khác ko thấy được những file khác nằm ngoài folder thesis-master mình đã clone về"*.

```text
BỐI CẢNH
Luận văn thạc sĩ: mô hình Qwen2.5-VL-3B viết một câu hướng dẫn cho bước kế tiếp trên
Android (AndroidControl). S1 = học theo câu mẫu; sau đó học tăng cường bằng GRPO với
phần thưởng SPICE. Thầy yêu cầu so GRPO với các họ RL khác. Việc của bạn: chấm lại các
cấu hình RL đã có theo 4 nhóm metric, chỉ từ file có sẵn. Workspace là thesis-master/.

RÀNG BUỘC
- Không chạy git hay gh, kể cả lệnh chỉ đọc.
- Không tải gì từ Hugging Face. Không dùng GPU, không train, không sinh câu mới.
- Không đọc CONFIRM-v3. Không sửa mã trong harness/, không sửa report/334.
- Không bịa số. Thiếu dữ liệu thì ghi "chưa có" và lý do.

4 NHÓM METRIC (4.463 bước chạm của tập test; khoá (episode_id, step_id) kiểu int)
1) Đúng chỗ, GA (Point-in-Box): pred_xy nằm trong "box" của
   harness/dg1_cache/test_ac/descriptors.jsonl (tính cả cạnh). Thiếu box hoặc pred_xy
   thì tính trượt. Không xét câu chữ. Mẫu số giữ 4.463.
2) Đúng thao tác: lớp dự đoán = canon_action(sent, strict_back=True) trong
   harness/metric_exec.py; nhãn = action.action_type trong
   harness/dg1_cache/test_ac/test.jsonl (click ứng với "tap").
   Báo số mẫu, precision, recall, F1 từng lớp và Macro-F1.
   - Bước chạm chỉ có 4.446 click và 17 long_press, nên nói rõ Macro-F1 rất bấp bênh.
   - Đếm số lần dự đoán type / scroll / navigate_back sai trên bước chạm.
   - Recall của Back, scroll, nhập chữ cần bước không chạm. Các cấu hình RL chưa sinh
     câu trên 2.495 bước đó: ghi "chưa có, cần GPU", không tự chạy.
   - canon_action không có lớp wait, open_app. Bộ phân loại CHƯA được kiểm định: xuất
     tối đa 50 câu lệch nhãn để người dùng duyệt và ghi "thăm dò".
3) Lời văn: BLEU-4, ROUGE-L, BERTScore (kèm METEOR, CIDEr-D, SPICE, chrF).
   Chép từ report/334 mục 4, không tính lại.
4) Exec trên bước chạm:
   - Exec-Voronoi (METRIC CHÍNH của các lượt đã chạy) = trường "executable".
   - Exec-Box (phụ, mới đề xuất) = action_ok và toggle_ok và điểm trong box.
   Dòng không có các trường này thì tính 0. Đối chiếu với report/334 mục 3.
   Không đổi action_ok đã lưu.

CẤU HÌNH VÀ FILE (đường dẫn trong thesis-master/)
B1 = _bundles/chu_thuong_28_11/ds/runs/
B2 = _bundles/chu_thuat_toan_29_11/ds/runs/
S1 (mốc)            runs/score_s1_seed101_raw.jsonl
SFT-cont (mốc)      runs/luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl
GRPO lượt gốc       B1 score_ck500_test_raw.jsonl
GRPO chạy lại (A/A) B1 score_grpo_spice_aa_101_test_raw.jsonl
GRPO mu=2           B2 score_grpo_spice_101_mu2g_test_raw.jsonl
REINFORCE-EMA       runs/luoi/7_11/test_u_3/score_reinforce_spice_101_test_raw.jsonl
SCST                runs/luoi/test_2_11/score_scst_spice_101_test_raw.jsonl
RLOO                runs/luoi/7_11/test_u_3/score_rloo_spice_101_test_raw.jsonl
PPO lambda=1        runs/luoi/14_11/test_c_ppo/score_ppo_l1_101_test_raw.jsonl
PPO lambda=0.95     runs/luoi/14_11/test_c_ppo/score_ppo_l95_101_test_raw.jsonl
Dr.GRPO             B2 score_drgrpo_full_spice_101_test_raw.jsonl
DAPO                B2 score_dapo_ds_spice_101_test_raw.jsonl
REINFORCE++         B2 score_rpp_spice_101_p8_test_raw.jsonl
GSPO                B2 score_gspo_spice_101_s1000g_test_raw.jsonl
CISPO               runs/luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl
SAPO                runs/luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl
DPO trực tuyến      B2 score_dpo_on_spice_101_test_raw.jsonl

SỐ NEO (phải ra đúng, lệch quá 0,02 thì dừng và báo)
                GA     Exec-Box  Exec-Voronoi
S1              66,79  65,49     59,11
SFT-cont        67,58  66,64     60,16
GRPO lượt gốc   67,94  67,02     60,65
GRPO A/A        67,42  66,41     59,74
SCST            67,76  66,88     60,54

THỐNG KÊ
Với GA, Exec-Box, Exec-Voronoi: chênh so A/A (chính) và so GRPO lượt gốc (phụ), KTC 95%
ghép cặp theo cụm app, McNemar chính xác, hiệu chỉnh Holm trong họ so với A/A. Làm đúng
như hàm so() và holm() trong harness/bang_tong_hop.py (B=10000, cùng seed). p và KTC của
Exec-Voronoi phải khớp report/334.

ĐẦU RA
Một file duy nhất: report/RL_4_METRIC.md, gồm
(a) một bảng ngắn cho thầy, tên phương pháp dễ hiểu;
(b) bảng đầy đủ có KTC;
(c) phần chưa chấm được và vì sao;
(d) mã script nhúng nguyên văn ở phụ lục.
Ghi rõ: Exec-Voronoi là metric chính đã chọn trước; GA và F1 thao tác được thêm sau khi
đã xem kết quả nên chỉ là phân tích thăm dò. Không kết luận phương pháp nào "tốt nhất".
Trả lời bằng tiếng Việt, dễ hiểu.
```
