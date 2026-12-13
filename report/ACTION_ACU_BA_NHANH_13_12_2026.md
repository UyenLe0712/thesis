# ACTION ACU: chấm SFT tiếp, A/A và xao101 trên phần AndroidControl S1 chưa thấy (13/12/2026)

Trợ lý đẩy kernel 13/12 do hiểu "tiếp đi" là duyệt cả GV lẫn ACU; user nói chưa yêu cầu ACU nhưng đồng ý để chạy. Không train. Nguồn đề xuất: `reports/Đóng góp mô hình vòng 3.md` §7.2.

## 1. Vì sao chạy

Trên ACU (1.484 bước chạm), ck500 hơn S1/101 +4,58 [+3,17; +6,05], gấp ba mức +1,55 ở tập kiểm chính. Hai điều chưa biết:

- SFT tiếp trên cùng 1.000 câu nhắc có đạt mức tăng tương tự không. Trong 4,58 điểm có 3,84 điểm do sửa loại thao tác, và trên tập
  kiểm chính SFT tiếp sửa loại thao tác gần bằng các nhánh RL.
- Mức tăng có đến từ nội dung phần thưởng không. xao101 chạy cùng vòng lặp GRPO nhưng điểm SPICE được ghép ngẫu nhiên giữa các mẫu.

A/A (GRPO + SPICE train lại cùng công thức) cho biết mức tăng có lặp lại qua một lượt khác không. S1/202 để lại sau, vì adapter chỉ còn trên
Drive và không trả lời hai câu hỏi trên.

## 2. Cách chạy

Kernel `trangphuongngoc/acu-3nhanh` (T4 ×2, khoảng 5 giờ phiên), mã `_bundles/acu_3nhanh/make_nb.py`. Mã sinh câu, mã chấm, OCR và phiên
bản thư viện giống lượt `acu-gen` 26/10. Trước khi chạy thật có ba phép kiểm, không đạt thì dừng:

- S1 hoà: ≥ 16/20 câu trùng tệp cũ;
- ck500 sinh lại 20 bước ACU: ≥ 16/20 câu trùng lượt 26/10;
- bộ trỏ chấm lại 10 bước ck500 ACU: ≥ 9/10 toạ độ trùng lượt 26/10.

## 3. Luật đọc (ghi trước khi có số)

exec, bootstrap cụm tác vụ (818 cụm, B = 10.000), McNemar.

| câu hỏi | điều kiện | được viết |
|---|---|---|
| RL có hơn SFT tiếp ở tác vụ chưa thấy không | ck500 − SFT tiếp > 0 với KTC95 loại 0, **và** A/A − SFT tiếp > 0, ck500/202 − SFT tiếp > 0 (điểm ước lượng) | "trên tác vụ S1 chưa thấy, GRPO + SPICE hơn huấn luyện tiếp trên cùng dữ liệu, cùng chiều ở ba lượt" |
| | chỉ ck500 loại 0, một trong hai lượt kia không dương | chỉ nêu cho lượt ck500, khai lượt kia |
| | KTC95 của ck500 − SFT tiếp chứa 0 | không dùng +4,58 làm bằng chứng cho RL; viết rằng train thêm trên 1.000 câu nhắc giúp ở tác vụ chưa thấy |
| Phần thưởng có mang thông tin không | ck500 − xao101 > 0 với KTC95 loại 0 | "mức tăng trên ACU đến từ nội dung phần thưởng" |

Báo kèm phân rã loại thao tác / đổi phần tử cho từng nhánh so với S1 và so với SFT tiếp. Chênh lệch của mọi phép so đều báo, kể cả khi bất lợi.

## 4. Kết quả

(chờ kernel)
