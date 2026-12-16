# Đóng góp mô hình vòng 4: lịch sử tự sinh

Ngày 13/12/2026. Script ở `research_notes/Đóng góp mô hình vòng 4/scripts/` (01 đến 06), chạy trên CPU máy nhà, chưa dùng GPU.

Nhãn: **[đo]** tính từ tệp thô trên tập kiểm; **[nguồn]** tự mở bài gốc đọc; **[trích đoạn]** chỉ đọc phần tìm kiếm trả về, phải mở lại trước khi trích; **[suy]** ước tính. "Toàn bộ bước" là 6.958 bước: bước chạm tính exec, bước không chạm tính đúng loại thao tác.

## 1. Kết luận

Ba vòng trước tìm cách tăng exec ở bước chạm khi ô lịch sử là **câu chuẩn**, và chỗ đó đã gần trần. Vòng này đo ba chỗ khác. Hai chỗ không còn dư địa, một chỗ còn.

| chỗ đo | dư địa | quyết định |
|---|---|---|
| Đúng loại thao tác | bỏ phiếu 22 nhánh 90,82, ck500 90,79 [đo] | loại |
| Biết khi nào không chắc | đồng thuận giữa 22 nhánh tách câu đúng/sai với AUC 0,62; đã có SafeGround, HyperClick, Mobile-Aptus [trích đoạn] | loại |
| **Lịch sử là câu mô hình tự viết** | ck500 mất 5,38 điểm trên toàn bộ bước, 4,70 điểm nằm ở các bước có câu lịch sử sai [đo] | **đề xuất** |

**Hướng đề xuất (gọi tắt H2):** thêm một bộ phận đọc hai màn hình liền nhau và viết lại thao tác vừa diễn ra, rồi dùng câu đó làm lịch sử thay cho câu mô hình tự viết ở bước trước.

Hướng này **không làm tăng 60,65**. Nó tăng điểm ở chế độ lịch sử tự sinh, là chế độ khi dùng thật vì lúc đó không có câu chuẩn.

## 2. Số đo làm căn cứ

### 2.1. Phần hụt nằm ở đâu

| | S1 | ck500 |
|---|---|---|
| toàn bộ bước, lịch sử chuẩn | 68,74 | 69,13 |
| toàn bộ bước, lịch sử tự sinh | 64,42 | 63,75 |
| phần hụt [KTC95] | −4,33 [−5,23; −3,43] | −5,38 [−6,38; −4,40] |
| câu lịch sử tự sinh đúng | 68,3% | 67,7% |
| lấy lại được nếu riêng câu cuối luôn đúng | +3,39 [+2,65; +4,15] | +4,30 [+3,46; +5,18] |
| lấy lại được nếu mọi câu sai trong ba câu cuối được viết lại đúng | +3,85 [+3,06; +4,66] | +4,70 [+3,80; +5,64] |

Câu lịch sử được tính là đúng khi đạt exec hoặc trùng từ với câu chuẩn từ 0,75 F1 trở lên (bước chạm), hoặc đúng loại thao tác và đúng nội dung (bước không chạm). Cách tính này coi là sai cả một số câu đúng mà bộ trỏ không nhận.

### 2.2. Vì sao mất điểm

Xét các bước có câu lịch sử cuối sai và mất điểm so với lịch sử chuẩn: S1 có 318 bước, ck500 có 367 bước. Mô hình **lặp lại chính câu sai nó vừa viết** ở 213/318 (67%) và 258/367 (70%) số bước [đo].

Cổng H0 (12/12) kết luận không nên chạy vì lịch sử rỗng còn tệ hơn lịch sử tự sinh. Phép so đó chỉ cho biết lịch sử có ích, chưa tách được phần bị câu sai dẫn lệch. Số ở trên cho thấy dẫn lệch là nguồn chính. H0 cũng ghi điều kiện để thử lại: "phải có cách làm câu lịch sử tự sinh đúng hơn". H2 làm đúng việc đó.

### 2.3. Hai màn hình có đủ thông tin không

Ở 74% số bước mất điểm của ck500 (S1 76%), hai màn liền nhau khác nhau trên 3% điểm ảnh [đo]. Khoảng một phần tư còn lại gần như không đổi, nên bộ phận đọc màn hình khó giúp ở đó.

### 2.4. Một điểm yếu mới của ck500 phải khai

Với lịch sử tự sinh, ck500 **không hơn S1** trên toàn bộ bước: −0,66 [−1,56; +0,24] [đo]. Ở riêng bước chạm ck500 vẫn hơn (+1,48 [+0,54; +2,43]), nhưng bước không chạm mất nhiều hơn phần được.

## 3. Cách làm

1. **Bộ phận đọc lại thao tác.** Cùng nền Qwen2.5-VL-3B, một LoRA riêng. Đầu vào: mục tiêu, màn t−1, màn t. Đích: câu chuẩn của bước t−1. Dữ liệu: khoảng 4.000 cặp màn liền nhau từ tập dạy, đã có sẵn ảnh và câu.
2. **Lúc chạy.** Ở bước t, viết lại câu của các bước trước từ các cặp màn đã thấy, đưa vào ô lịch sử, rồi S1 hoặc ck500 sinh câu như thường. Không dùng câu chuẩn, tọa độ chạm hay màn tương lai.
3. **Câu hướng dẫn trả cho người dùng không đổi vai trò:** câu viết lại chỉ dùng làm ngữ cảnh.

Nhánh so sánh cần có:

| nhánh | trả lời câu hỏi |
|---|---|
| lịch sử tự sinh (đã có) | mốc dưới |
| lịch sử chuẩn (đã có) | mốc trên |
| H1: SFT tiếp với lịch sử tự sinh | dạy mô hình chịu lỗi có đủ không, hay cần bộ phận riêng |
| luật chống lặp: câu trùng câu trước mà màn đã đổi thì lấy mẫu câu khác | có cần train gì không |
| H2 trên S1 và trên ck500 | phần chính |

## 4. Kỳ vọng và cổng dừng

Kỳ vọng **+1,5 đến +2,5 điểm** trên toàn bộ bước ở chế độ lịch sử tự sinh [suy]: lấy phần hụt nhân với tỉ lệ câu sai giảm được, giả định bộ phận đọc lại sai 16 đến 20% so với 32% của câu tự sinh. Nửa độ rộng KTC của phép so này khoảng 0,9 đến 1,0 nên mức đó đo ra được. Xác suất có ý nghĩa thống kê khoảng 60% [suy].

Căn cứ cho giả định sai 16 đến 20% còn yếu. Watch & Learn (CVPR 2026) đạt 91,7% đúng thao tác kèm tham số trên 600 chuyển màn web và máy tính [nguồn]. GUITrans2Act (preprint) dùng nền 8B đã tinh chỉnh, đúng trọn câu 58,8% trên AitZ và 43,0% trên GUIOdyssey, chấm theo khớp từ khá chặt [nguồn]. Vì vậy phải đo trước bằng cổng.

| bước | việc | GPU-giờ T4 [suy] | dừng khi |
|---|---|---|---|
| G1 | train bộ phận đọc lại, đo trên DEV-v3 | ~15 | sửa đúng dưới 50% số câu tự sinh sai, hoặc làm hỏng trên 10% số câu đang đúng |
| G2 | test H2 với S1 và ck500 | ~17 | H2 − lịch sử tự sinh có KTC chứa 0 |
| G3 | nhánh H1 và luật chống lặp | ~9 | không có, chạy để so |

Tổng khoảng 40 GPU-giờ, tức khoảng 20 giờ phiên T4 ×2.

## 5. Tiền lệ và cách phát biểu

- **UI-S1** (preprint 2509.11543) giữ câu tự sinh trong lịch sử khi huấn luyện; khi lệch thì **chèn thao tác vàng**. Bài này cũng đánh giá trên AndroidControl với lịch sử tự sinh, và báo rằng cách đánh giá đó tương quan với kết quả chạy thật (R² = 0,934) tốt hơn hẳn cách dùng lịch sử chuẩn (R² = 0,470) [nguồn]. Đây là căn cứ tốt để báo chế độ lịch sử tự sinh. Khác H2 ở chỗ H2 không cần thao tác vàng.
- **GUITrans2Act** (preprint 2606.12817) viết câu mô tả thao tác từ hai màn hình, nhưng dùng làm tài liệu tham khảo cho agent, không dùng để sửa lịch sử [nguồn].
- **UI-TARS** (preprint 2501.12326) có tác vụ mô tả chuyển màn khi huấn luyện [nguồn]. **GUI-Shift** (2505.12493) học đoán thao tác từ hai màn bằng học tăng cường [nguồn].
- **MGA** (2510.24168) và **TSR** (2607.00502) so màn trước và sau để cập nhật bộ nhớ, bằng câu nhắc chứ không huấn luyện [nguồn]. TSR bỏ phần này thì MobileWorld giảm 55 xuống 48, nhưng AndroidWorld lại tăng 57,8 lên 63,8 [nguồn], tức không phải lúc nào cũng có lợi.
- **Phát hiện sai sót trong video quy trình** (2411.02570) có cấu trúc gần giống: một nhánh nhận ra bước đã làm, một nhánh đoán bước kế tiếp từ các bước nhận ra [trích đoạn].

Không được viết "đầu tiên". Câu phát biểu hẹp nếu đạt:

> Khi không có câu chuẩn của các bước trước, mô hình sinh chỉ dẫn mất khoảng 5 điểm, phần lớn do lặp lại câu sai của chính mình. Chúng tôi huấn luyện thêm một bộ phận viết lại thao tác vừa diễn ra từ hai màn hình liền nhau và dùng kết quả làm lịch sử, nhờ đó lấy lại được X điểm mà không cần câu chuẩn hay tọa độ chạm.

## 6. Phản biện dự kiến

1. **"Sao không ghi lại chỗ người dùng chạm?"** Nếu ứng dụng đọc được tọa độ chạm thì bài toán dễ hơn. H2 dành cho trường hợp chỉ có ảnh màn hình, như chia sẻ màn hình hoặc ảnh chụp. Phải nêu rõ phạm vi này.
2. **"Màn hình trong dữ liệu luôn đi theo thao tác đúng."** Đúng. Phép đo mô phỏng người dùng tự làm đúng dù câu hướng dẫn sai. Phải khai.
3. **"Chỉ lấy lại phần đã mất."** Đúng, mốc trên là điểm với lịch sử chuẩn. Đóng góp là thu hẹp khoảng cách giữa số đo trong phòng thí nghiệm và lúc dùng thật.

## 7. Tiêu chí chính: exec hay D.3

User hỏi 13/12 có nên bỏ exec vì tiêu chí này chưa được công bố. Số liệu [đo]:

| | exec (Voronoi) | D.3 | AitW đầy đủ |
|---|---|---|---|
| câu chuẩn | 75,73 | 83,82 | 92,14 |
| ck500 | 60,65 | 67,02 | 76,25 |
| SFT tiếp | 60,16 | 66,64 | 75,71 |
| S1/101 | 59,11 | 65,49 | 74,37 |
| Base | 47,59 | 53,60 | 63,39 |
| ck500 − S1/101 | +1,55 [+0,80; +2,33] | +1,52 [+0,77; +2,29] | +1,88 [+1,17; +2,63] |
| ck500 − SFT tiếp | +0,49 [−0,09; +1,07] | +0,38 [−0,19; +0,96] | +0,54 [−0,02; +1,13] |

- Phần tự đặt của exec chỉ là điều kiện Voronoi.
- Bài SOICT (GUIStep, đã trình bày 4–5/12) định nghĩa "executability" bằng **D.3**, không phải Voronoi. Luận văn đang dùng cùng tên cho một tiêu chí khác, nên hội đồng đọc cả hai sẽ hỏi.
- Đề nghị: giữ tên executability, đổi điều kiện vị trí sang D.3 cho khớp bài SOICT; Voronoi và AitW đầy đủ báo kèm. Mọi kết luận chính giữ nguyên dưới cả ba.
- Không nên bỏ hẳn cách chấm qua bộ trỏ: phần thưởng là SPICE nên chỉ còn độ đo văn bản thì phép so thành tự chấm chính mình.
- Phải khai việc đổi: Voronoi từng là tiêu chí chính, và D.3 được áp lên điểm do bộ trỏ suy ra từ câu, không phải tọa độ mô hình tự đoán như trong AndroidControl.

Chưa sửa `thesis/`, chờ user quyết.

## 8. Việc cần quyết

1. Có chạy G1 của H2 không (khoảng 15 GPU-giờ)?
2. Có đổi tiêu chí chính của luận văn sang D.3 không?

## Nguồn

- UI-S1: https://arxiv.org/abs/2509.11543
- GUITrans2Act: https://arxiv.org/abs/2606.12817
- Watch and Learn, CVPR 2026: https://arxiv.org/abs/2510.04673
- UI-TARS: https://arxiv.org/abs/2501.12326
- GUI-Shift: https://arxiv.org/abs/2505.12493
- MGA: https://arxiv.org/abs/2510.24168
- TSR: https://arxiv.org/abs/2607.00502
- Phát hiện sai sót trong video quy trình: https://arxiv.org/abs/2411.02570
- SafeGround: https://arxiv.org/abs/2602.02419 · HyperClick: https://arxiv.org/abs/2510.27266
