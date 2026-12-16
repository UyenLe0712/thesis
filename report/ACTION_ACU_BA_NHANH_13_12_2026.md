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

Kernel xong sáng 14/12 (4,51 giờ phiên). Ba phép kiểm đạt: S1 hoà 16/20, ck500 ACU 20/20, bộ trỏ 10/10. Tệp ở `runs/acu/ba_nhanh_13_12/out/`,
đọc bằng `harness/doc_acu.py` → `runs/acu/ket_qua_acu.json` (số của các nhánh cũ giữ nguyên).

| nhánh | exec ACU [KTC95] | − S1/101 | phần sửa loại | phần đổi phần tử | đúng loại thao tác |
|---|---|---|---|---|---|
| ck500 | 56,74 [53,98; 59,49] | +4,58 [+3,17; +6,05] | +3,84 | +0,74 | 90,90 |
| A/A | 56,27 [53,51; 59,02] | +4,11 [+2,86; +5,43] | +3,44 | +0,67 | 90,43 |
| ck500/202 | 56,20 [53,47; 58,91] | +4,04 [+2,66; +5,48] | +3,84 | +0,20 | 90,36 |
| **SFT tiếp** | **55,66 [52,94; 58,40]** | **+3,50 [+2,37; +4,68]** | +3,57 | −0,07 | 91,37 |
| S1/101 | 52,16 [49,33; 54,99] | - | - | - | 84,64 |
| xao101 | 51,48 [48,64; 54,33] | −0,67 [−1,28; −0,13] | −0,61 | −0,07 | 83,69 |

| phép so với SFT tiếp | Δ exec [KTC95] | cứu/phá | p McNemar | loại | phần tử |
|---|---|---|---|---|---|
| ck500 | +1,08 [0,00; +2,13] | 42/26 | 0,068 | −2 bước | +18 bước |
| A/A | +0,61 [−0,34; +1,59] | 32/23 | 0,28 | −6 | +15 |
| ck500/202 | +0,54 [−0,54; +1,65] | 40/32 | 0,41 | −2 | +10 |

**Phán quyết theo §3**

1. RL so với SFT tiếp: cận dưới của ck500 − SFT tiếp đúng bằng 0 (kiểm lại 6 hạt bootstrap, B = 20.000, hạt nào cũng 0,000), p = 0,068 ⇒ KTC
   **không loại 0** ⇒ áp dòng thứ ba: **không dùng +4,58 làm bằng chứng cho RL**. Viết rằng huấn luyện tiếp trên 1.000 câu nhắc giúp nhiều ở
   tác vụ chưa thấy. Ba lượt GRPO + SPICE đều cao hơn SFT tiếp về điểm ước lượng, không lượt nào có ý nghĩa.
2. Phần thưởng: ck500 − xao101 **+5,26 [+3,81; +6,79]** p = 7e−13; A/A − xao101 +4,78*, ck500/202 − xao101 +4,72* ⇒ mức tăng trên ACU đến từ nội
   dung phần thưởng, không đến từ việc chạy vòng lặp GRPO.

Đọc thêm: 3,50 trong 4,58 điểm (76%) có được chỉ bằng SFT tiếp, gần như toàn bộ là sửa loại thao tác. Phần GRPO + SPICE thêm vào nằm ở đổi phần
tử (+10 đến +18 bước ở cả ba lượt), cùng chiều với tập kiểm chính nhưng nhỏ.

**Ngoài luật (tính sau khi thấy số, chỉ để tham khảo).** Gộp ACU với tập kiểm chính, 5.947 bước: ck500 − SFT tiếp +0,64 [+0,13; +1,15] p = 0,017,
nhưng hai lượt kia không lặp lại: ck500/202 −0,03 [−0,60; +0,54], A/A −0,17 [−0,64; +0,32]. Không được chỉ nêu riêng số của ck500.
