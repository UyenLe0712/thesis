# Vòng 3: nhật ký tiến độ (13/12/2026)

Mục đích: phiên sau đọc tệp này là làm tiếp được. Script ở `scripts/`, chạy từ gốc kho, chỉ dùng CPU máy nhà.

## Đã xong
1. Đếm lại số mốc (`01_dem_test.py`): khớp hết với đề bài. 656 bước gồm 82 bước trong ±14% nhưng sai Voronoi và 574 bước lệch quá 14%. [đo]
2. Xem ảnh 81/81 bước val C1 (S1 greedy đúng loại thao tác, exec 0), nhãn ở `nhan_loi_val.json` (`02_ve_anh_val.py`, `03_nhan_loi.py`) [val]:
   A hiểu sai bước kế tiếp 16 · B đúng phần tử, gọi tên mơ hồ 3 · C nhiều phần tử hợp lý 17 · D câu đúng nhưng bộ trỏ/tiêu chí không nhận 37 · E nhãn lệch hoặc một câu cho nhiều lần chạm 8.
3. Quy về 656 bước test bằng hậu phân tầng (`04_tang_val_test.py`): A ~246 (5,5 điểm, KTC 3,5–7,6) · C ~255 (5,7; 3,6–7,8) · D ~108 (2,4; 1,5–3,5) · E ~42 (0,9; 0,1–2,1) · B ~4.
4. Bỏ phiếu 30 nhánh lưới RL (`05_bo_phieu_test.py`): 60,52 (điểm) / 60,48 (câu), ngang ck500; oracle 30 nhánh 67,69; 430/656 bước cả 30 nhánh đều trượt [đo].
5. Lặp lịch sử (`06`, `07`): ck500 viết lại câu trong 3 bước trước ở 458 bước, exec 34,1%; 233 bước lặp sai, câu chuẩn trúng 171, ck500 32, Qwen-7B prompting 92 [đo].
6. Lặp sai theo 46 nhánh (`09`), tương quan lặp sai với exec qua 30 nhánh r = −0,67 (`11`); luật thử "lặp và màn đã đổi thì lấy câu không lặp phổ biến nhất của họ S1": +26 đến +28 bước = +0,6 điểm, không train gì [đo, mô phỏng trên test, chỉ để ước trần].
7. Trong 656 bước: 110 bước câu ck500 trùng câu chuẩn bước TRƯỚC, 98 bước trùng câu chuẩn bước SAU (`08`). Ở train: `wait` lặp câu trước 94,7%, scroll 50,1%, click 4,9%.
8. Sai khác ảnh t−1/t phân biệt lặp đúng với lặp sai: AUC 0,768 (`10`).
9. Bước không chạm: `12_khong_cham.py`.
10. Bốn agent tra tài liệu (đang chạy 13/12): capacity_saturation, copycat_progress, ambiguity_multi_valid, content_planning_visual_reliance (.md cùng thư mục).

Ý tưởng ứng viên K1: tương phản bước trong cùng chuỗi (câu đúng nhưng sai thời điểm: câu của bước trước/sau làm câu âm; cặp phản thực màn t−1 / màn t với cùng lịch sử).
11. `14`, `15` [đo]: câu ck500 trùng (F1 từ >= 0,75) câu chuẩn của bước KHÁC trong cùng chuỗi ở 455/4.463 bước chạm: 274 bước trước, 181 bước sau. Ở 455 bước này ck500 trúng 78, câu chuẩn trúng 330; số bước chuẩn trúng mà ck500 trượt là 161 + 103 = 264 (5,9 điểm, gồm cả sai loại thao tác). MIN-DESC cứu 72/161 và 25/103; Qwen-7B prompting cứu 74/161 và 24/103.
12. `13_hoa_von.py`: điểm hoà vốn (chạy nền, ~vài phút).
13. Hoà vốn (`13`) [đo]: sửa 20% lỗi (157 bước) thì chỉ được phá ≤ 2,3% bước đang đúng mới hơn ck500 2,1 điểm. Riêng nhóm lặp sai (233 bước): trần +3,11 điểm, phải đạt exec 54% trên nhóm này (đang 14%) mà không phá gì mới đủ +2,1.
14. Hiệu chuẩn (`16`) [val]: tỉ lệ 8 mẫu S1 vào cụm đông nhất trung bình 0,77, cụm đó trúng 0,63; chia cho trần dụng cụ thì gần khớp.
15. Hai người cùng mục tiêu, cùng màn (`17`, train + test, dữ liệu gốc AndroidControl) [đo]: 433 cặp / 129 mục tiêu, người thứ hai chạm trong ±14% người thứ nhất 85,0% (không phải bước đầu 83,6%; cùng số bước 90,5%).
16. 13/12 01:05 hết hạn mức, ba agent dừng; 17:00 cho chạy tiếp copycat_progress và content_planning. capacity_saturation đã đủ nội dung.
17. `18` [đo]: mỗi mục tiêu một phiếu, hai người chạm trong ±14% nhau 85,6% [80,3; 90,5]; cùng câu bước trước 91,3% [84,7; 97,3]. Nhân trần dụng cụ 75,73 ⇒ người thứ hai được chấm khoảng 65 đến 69 exec [suy].
18. `19`: 1.000 câu nhắc ck500, bước chạm: 9,4% mẫu S1 là câu của bước khác (6,2% trước, 3,2% sau), 28,1% câu nhắc có ít nhất một mẫu như vậy (không chạm 13,0%).
19. `20` [val]: tín hiệu miễn phí tốt nhất xếp hạng 9 câu có AUC 0,709 nhưng chọn theo đó chỉ 154/249 < greedy 158; logistic 0,652 → 145. Mô phỏng ở `13` giả định nhiễu độc lập nên lạc quan.
20. `21` [đo]: ck500 − S1 trên ACU +4,58 gồm +3,84 sửa loại thao tác (S1 nói "swipe" ở bước chạm 172 lần, ck500 82) và +0,74 đổi phần tử. Tập kiểm chính: +0,63 và +0,92. ACU chỉ có bước chạm nên không thấy phần hại scroll.
21. `22` [đo]: toàn bộ 6.958 bước (chạm = exec, không chạm = đúng loại): ck500 − S1 +0,39 [−0,19; +1,00]; SA ck400 − S1 +0,66 [+0,04; +1,28]; S1/202 − S1/101 +0,53. Không nhánh RL nào hơn ck500.
22. `23` [đo]: hai người cùng mục tiêu, cùng màn chọn cùng LOẠI thao tác 99,3% ở bước chạm, 90,5% ở scroll (21 mục tiêu) ⇒ sai loại ở bước chạm là lỗi học được.
23. `24` [đo trên mẫu L1]: trong nhóm GRPO của ck500, câu "đúng nhưng sai thời điểm" nhận lợi thế dương ở 32,8% số mẫu; GV còn 20,1% ⇒ GV đã phạt phần lớn lỗi này.
24. `25` [đo]: MIN-DESC cứu 44,7% nhóm lặp bước trước nhưng cũng cứu 30,2% nhóm lỗi khác; phần vượt nền chỉ 17 bước (0,39 điểm); Qwen-7B 29 bước (0,66). Đây là căn cứ cho kỳ vọng của K1.
25. Tự mở nguồn đọc số (13/12): SimpAgent Table 4 (2B, LoRA hạng 8, AC-High 67,8 → 68,4 → 69,3) · ScaleCUA Table 9 (3B 70,3 / 7B 74,8 / 32B 75,9) · GUI-Libra Table 3 (3B 57,3 / 7B 59,3) · AndroidControl Table 5 (r4 65,5 / r64 70,8 trong miền; 58,7 / 58,5 app lạ) · GHD Table 4 · VeriGUI Table 4 · DAR §5.4 · GPL Table 14–15 · Wang và cs. Findings ACL 2023 Table 3–4.
26. Kết luận: không hướng nào có cơ sở vượt +1 điểm so với ck500. Viết báo cáo `reports/Đóng góp mô hình vòng 3.md`.
27. Báo cáo đã viết xong 13/12; HUONG_DA_THU §2f thêm hai dòng; memory deep-research-vong-3-13-12. Còn lại: chờ user quyết ba việc ở mục 10.
