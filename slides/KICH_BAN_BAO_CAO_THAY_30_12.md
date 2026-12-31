# Kịch bản: báo cáo tiến độ cho thầy (30/12/2026)

Đi kèm `slides/BAO_CAO_THAY_30_12.pptx`. Sinh tự động từ `slides/build/build_bao_cao_thay_30_12.js`; sửa lời ở script, không sửa tay file này.

## Cách dùng trong 20 phút

- Đọc hết 15 slide chính khoảng 16:40 (ước lượng ở tốc độ 145 tiếng mỗi phút, chưa bấm giờ thật). Phần còn lại để hỏi đáp.
- Mạch nói: hai câu hỏi còn lại từ đầu tháng 11, cách chấm, câu trả lời về GRPO, câu trả lời về SPICE, phương pháp mới, xin ý kiến.
- Nói chậm ở slide 6, 10, 12 và 13. Đây là bốn slide mang kết quả chính.
- Nếu trễ giờ thì lướt slide 5, 7, 8 và 9, mỗi slide một câu.
- Bảy slide cuối đang ẩn. Khi trình chiếu, gõ số slide rồi nhấn Enter là mở được: 16 là GRPO và SFT-cont, 17 là bước cuộn, 18 là các hướng đã thử.

## Slide 1: Bìa (0:50, xong lúc 0:50)
- Từ đầu tháng 11 còn hai câu hỏi phải trả lời: vì sao chọn GRPO mà không chọn thuật toán học tăng cường khác, và vì sao lấy SPICE làm phần thưởng.
- Hôm nay đã có số cho cả hai câu. Có 12 thuật toán và 8 phần thưởng được đem ra so, tất cả chấm trên cùng một tập kiểm tra.
- Phần đầu nói cách chấm, phần giữa là kết quả, phần cuối là phương pháp mới SA-SPICE-v3 và mấy điểm cần xin ý kiến.

## Slide 2: Công việc trong tuần (0:45, xong lúc 1:35)
- Tuần này có bốn việc. Việc chính là chấm lại toàn bộ 30 lượt học tăng cường theo bốn nhóm độ đo.
- Bốn hướng cải tiến thử thêm chưa hướng nào hơn, nên dừng lại để dồn sức cho SA-SPICE-v3. Chi tiết có ở slide dự phòng.
- Hai tên ở bảng dưới sẽ gặp suốt buổi. S1 là mô hình đã học câu mẫu. GRPO là S1 học tiếp trên 1.000 màn hình bằng phần thưởng SPICE.

## Slide 3: Các độ đo đánh giá (1:15, xong lúc 2:50)
- Muốn so cho công bằng thì phải thống nhất cách chấm trước. Bộ độ đo có bốn nhóm, mỗi nhóm nhìn một mặt của câu.
- Nhóm quan trọng nhất là Exec. Ý tưởng rất đơn giản: đưa câu cho một mô hình khác làm theo, xem có tới đúng chỗ người dùng đã chạm không.
- Ví dụ ở bảng dưới cho thấy vì sao phải có Exec. Câu đúng là chạm vào sản phẩm thứ hai, S1 lại viết là cuộn lên.
- Bộ trỏ lúc nào cũng phải chọn một điểm, và điểm đó tình cờ rơi đúng nút, nên GA tính là đạt. Người đọc câu này thì sẽ cuộn, nên Exec tính là không đạt.
- Exec-Voronoi đã được chọn từ trước khi chạy các thí nghiệm học tăng cường. GA và F1 thao tác thêm sau, dùng để tham khảo.

## Slide 4: GA và Exec (1:50, xong lúc 4:40)
- Câu hướng dẫn viết ra là để người ta làm theo, nên phải đo việc làm theo. BLEU hay ROUGE chỉ biết câu giống câu chuẩn tới đâu.
- Bộ trỏ đọc câu, nhìn màn hình rồi chọn một điểm. Nó không biết đáp án.
- Một câu được tính đạt khi đủ ba điều kiện: đúng loại thao tác, chạm đủ gần, và nút gần điểm chạm nhất phải là nút đích.
- Điều kiện thứ ba là phần Voronoi. Cần có vì hai nút sát nhau có thể cùng lọt vào khung 14%.
- Đã thử bằng cách cố ý cho chạm vào nút bên cạnh. Chỉ dùng khung 14% thì 84,3% số lần chạm nhầm vẫn được tính đúng. Thêm Voronoi thì còn 2,8%, mà chạm đúng nút chỉ lệch nhẹ thì vẫn giữ được 99,7%.
- Thước này không dễ dãi. Câu vô nghĩa kiểu “Tap the button” chỉ được khoảng 12 điểm, đo trên mẫu 800 bước.
- Chính câu chuẩn do người viết cũng chỉ được 75,73. Vì vậy điểm của mô hình nên đọc cạnh mốc này, không đọc trên thang 100.
- Exec D.3 là số đã báo ở buổi trước, lấy từ bài AndroidControl ở NeurIPS 2024. Hôm nay báo cả hai.

## Slide 5: F1 thao tác và độ đo lời văn (0:35, xong lúc 5:15)
- Hai nhóm còn lại không cần bộ trỏ nên nói nhanh.
- F1 thao tác xem câu có bảo đúng việc không: chạm, cuộn, nhập chữ, mở ứng dụng hay quay lại.
- Ba độ đo lời văn đều là độ đo quen thuộc, so câu sinh ra với câu mà người gán nhãn đã viết.

## Slide 6: Kết quả chung (1:55, xong lúc 7:10)
- Đây là kết quả chung, đọc từ trái sang phải.
- Qwen gốc được 47,59. Học câu mẫu đưa lên 59,11. Đây là phần tăng lớn nhất, hơn 11 điểm.
- Tới bước GRPO, với mỗi màn hình mô hình viết thử tám câu, mỗi câu được chấm bằng SPICE. Câu nào điểm cao hơn trung bình của nhóm thì mô hình được khuyến khích viết theo hướng đó, câu nào thấp hơn thì ngược lại.
- Cách học này đưa Exec-Voronoi lên 60,65, hơn S1 1,55 điểm. Khoảng tin cậy từ 0,80 đến 2,33, không chứa 0.
- GA và Exec D.3 cũng tăng có ý nghĩa thống kê. Ba độ đo lời văn cũng tăng. Chỉ F1 thao tác giảm nhẹ 0,31, chưa có ý nghĩa.
- Đã đổi sang hai bộ trỏ khác là UI-Venus và Phi-4 để kiểm, GRPO vẫn cao hơn S1. Như vậy kết quả này không chỉ có với một bộ trỏ.
- Số 60,65 là lượt cao nhất trong ba lượt cùng công thức. Hai lượt kia được 59,94 và 59,74.
- Tiếp theo là câu hỏi thứ nhất: GRPO so với 11 thuật toán khác thì sao.

## Slide 7: Kết quả GA (0:45, xong lúc 7:55)
- Hình này xếp 12 thuật toán theo GA, hàng cuối là S1. Dấu sao là thấp hơn GRPO có ý nghĩa thống kê. Trục bắt đầu từ 64 nên nhìn cột thấy chênh nhiều hơn thực tế, cần đọc số.
- Theo GA, GRPO cao nhất, được 67,94. SCST, PPO và CISPO đi sát phía sau. Tám thuật toán còn lại thấp hơn có ý nghĩa thống kê.

## Slide 8: Kết quả F1 thao tác (0:50, xong lúc 8:45)
- Nhóm này các thuật toán gần như bằng nhau, trung bình chỉ từ 80,57 đến 81,58, và ngang với S1.
- Đọc cùng slide trước thì thấy: GRPO giúp câu dẫn tới đúng nút hơn ở bước chạm, còn việc nói đúng loại thao tác tính trên mọi bước thì chưa tốt hơn S1.
- Riêng bước cuộn thì cả 12 thuật toán đều nói đúng ít hơn S1. Số chi tiết có ở slide dự phòng 17.

## Slide 9: Kết quả lời văn (0:35, xong lúc 9:20)
- Nhóm lời văn cũng rất sát nhau. SCST cao nhất ở ROUGE-L và BERTScore, REINFORCE cao nhất ở BLEU-4.
- GRPO cách số cao nhất chưa tới 0,4 điểm ở cả ba độ đo. Vậy GRPO chỉ nút tốt hơn mà lời văn vẫn giữ được.

## Slide 10: Kết quả Exec (1:05, xong lúc 10:25)
- Đây là slide trả lời câu hỏi thứ nhất.
- GRPO cao nhất ở cả Exec-Voronoi lẫn Exec D.3. Hai độ đo có cách tính khác nhau mà cùng cho một hướng.
- Theo Exec-Voronoi, 9 trên 11 thuật toán kia thấp hơn GRPO có ý nghĩa thống kê. PPO nằm sát ranh giới.
- Chỉ SCST và CISPO là chưa tách được khỏi GRPO. SCST kém 0,11 điểm.
- Trong số thấp hơn có cả thuật toán ra sau GRPO như DAPO, Dr.GRPO, GSPO và SAPO. Mới hơn chưa chắc hợp với bài này.

## Slide 11: Tổng hợp 12 thuật toán (0:55, xong lúc 11:20)
- Bảng này gộp cả bốn nhóm lại, xếp theo Exec-Voronoi.
- GRPO đứng đầu ở ba cột: GA, Exec-Voronoi và Exec D.3. SCST đứng đầu ở F1 thao tác, ROUGE-L và BERTScore.
- GRPO chạy ba lượt, phần lớn thuật toán khác chạy một lượt, nên lấy lượt cao nhất thì GRPO có lợi hơn.
- Vì vậy câu kết luận cho luận văn là: GRPO thuộc nhóm dẫn đầu, cùng với SCST và CISPO. Viết ở mức này thì khớp với số liệu.

## Slide 12: So sánh các phần thưởng (1:20, xong lúc 12:40)
- Câu hỏi thứ hai: vì sao lấy SPICE. Phần này giữ nguyên GRPO, chỉ đổi phần thưởng.
- Ba phần thưởng chrF, SPICE và ROUGE-L cùng đứng đầu: 60,68, 60,65 và 60,63, coi như bằng nhau.
- Nhìn thêm lời văn thì chrF kém hơn hẳn, BLEU-4 xuống 49,82, thấp nhất bảng. SPICE giữ được cả hai mặt.
- Quan trọng nhất là hàng cuối. Vẫn chạy GRPO y như cũ, nhưng điểm SPICE của câu này đem gán cho câu khác. Kết quả còn 59,11, đúng bằng S1.
- Hai lượt giống hệt nhau về cách học, chỉ khác điểm thưởng có gán đúng câu hay không, mà kết quả chênh 1,55 điểm. Vậy nội dung điểm thưởng có tác dụng.
- Kết luận cũng viết vừa phải: SPICE thuộc nhóm phần thưởng dẫn đầu.

## Slide 13: SA-SPICE-v3 (1:40, xong lúc 14:20)
- Song song với phần so sánh, đề tài có một phương pháp riêng, tên là SA-SPICE-v3.
- Lý do làm: SPICE gần như không để ý tới loại thao tác. Thử trên tập phát triển, đổi “Click” thành “Swipe up” mà điểm vẫn 0,919 trên 1. Vì vậy phần thưởng mới cộng thêm chrF và điểm đúng loại thao tác.
- Kết quả được 61,21 Exec-Voronoi và cao nhất ở GA, Exec-Voronoi, Exec D.3 trong tất cả các lượt đã chạy.
- So với điểm xuất phát thì hơn 1,05 điểm, khoảng tin cậy từ 0,46 đến 1,65. Phần tăng này đến từ việc chỉ đúng nút hơn. F1 thao tác thì gần như không đổi, 81,62 so với 81,72 ở điểm xuất phát.
- So với GRPO từ S1 thì hơn 0,56 điểm, khoảng tin cậy còn chạm qua 0, nên chưa kết luận.
- Đây là số của một hạt giống, và bước quay lại còn kém điểm xuất phát. Hai điểm này là việc phải làm tiếp.

## Slide 14: Các thí nghiệm đang chạy (1:15, xong lúc 15:35)
- Các thí nghiệm này được chọn để trả lời đúng những chỗ còn thiếu.
- Hiện chưa tách được phần tăng nào do học tăng cường, phần nào do học thêm dữ liệu. Quan trọng nhất vì vậy là SFT-v3. Lượt này học cùng dữ liệu với SA-SPICE-v3 nhưng không dùng học tăng cường. Nếu SA-SPICE-v3 vẫn hơn thì mới nói được phần tăng là nhờ học tăng cường. Lượt đầu bị lỗi lúc lưu mô hình nên đang chạy lại.
- Hai lượt GRPO ở hàng hai và hàng ba vừa huấn luyện xong hôm nay, đang chấm trên tập kiểm tra.
- Aguvis và GUI-Owl là hai mô hình 7B đã công bố, dùng để xem mô hình 3B của đề tài đứng ở đâu.
- Cách chọn đã đặt trước khi có số: SA-SPICE-v3 hơn SFT-v3 có ý nghĩa thống kê thì mới lấy làm phương pháp chính.

## Slide 15: Nội dung xin ý kiến (1:05, xong lúc 16:40)
- Tóm lại buổi hôm nay có ba ý. Một là GRPO thuộc nhóm dẫn đầu trong 12 thuật toán. Hai là SPICE thuộc nhóm dẫn đầu trong 8 phần thưởng, và nội dung điểm thưởng có tác dụng. Ba là SA-SPICE-v3 đang cho số cao nhất.
- Cần ý kiến nhất là mục đầu, phương pháp chính, vì chương phương pháp viết theo mục này.
- Mục thứ hai là câu kết luận về GRPO, viết mức “thuộc nhóm dẫn đầu” đã ổn chưa.
- Mục thứ tư tốn máy nhất. Đề xuất thêm hai hạt giống cho SA-SPICE-v3. Mỗi hạt giống của SA-SPICE-v3 mất khoảng 20 giờ máy.
- Hai mục còn lại là độ đo chính và mô hình bên ngoài, đề xuất ghi sẵn trên bảng.

## Slide 16 (ẩn): GRPO và SFT-cont
- Mở khi được hỏi học tăng cường có hơn học tiếp câu mẫu không. SFT-cont là S1 học tiếp câu mẫu trên cùng 1.000 màn hình, không dùng học tăng cường.
- Trả lời thẳng: chưa chứng minh được. Ba lượt GRPO ra 60,65, 59,94 và 59,74, trung bình 60,11, gần bằng SFT-cont.
- GRPO hơn S1 thì chắc, kể cả khi lấy trung bình ba lượt: hơn 1,00 điểm, khoảng tin cậy từ 0,28 đến 1,72.
- SFT-cont mới có một lượt nên phép so này chưa cân. Đề xuất chạy thêm hai hạt giống.
- Hạt giống 202 của GRPO học trên một bộ 1.000 màn hình khác.
- Vì bài học này nên SA-SPICE-v3 có ngay một lượt đối chiếu không dùng học tăng cường là SFT-v3.

## Slide 17 (ẩn): Kết quả ở bước cuộn
- Mở khi được hỏi về bước cuộn hoặc vì sao F1 thao tác không tăng.
- F1 thao tác không tăng, và phần kém đi rõ nhất nằm ở bước cuộn. Gặp bước cần cuộn, mô hình sau khi học thêm hay viết thành câu khác.
- SFT-cont không dùng RL mà cũng giảm, còn lượt bị gán nhầm điểm thưởng thì không giảm. Vậy phần giảm này đi cùng việc học câu mẫu của 1.000 màn hình, không riêng gì RL.
- Có thể vì 630 trên 1.000 màn hình đó là bước chạm nên mô hình nghiêng về viết câu chạm. Đây mới là phỏng đoán, chưa kiểm.
- GSPO, RLOO và DPO giảm ít nhất, nhưng Exec-Voronoi của ba thuật toán này cũng thấp.
- GRPO với μ bằng 2 giảm 1,06 điểm, khoảng tin cậy chứa 0, nhưng Exec-Voronoi chỉ được 59,71.
- Hình này đo tỉ lệ nói đúng ở bước cuộn. F1 của bước cuộn ở slide 8 còn tính cả lần nói cuộn nhầm. GRPO nói cuộn ít hơn nên nói nhầm cũng ít hơn, vì vậy F1 không giảm theo.
- Cột cuối tính trên 2.495 bước không chạm. Khi sinh lại câu để đo, 16 trên 20 câu trùng bản cũ.

## Slide 18 (ẩn): Các hướng cải tiến đã thử
- Mở khi được hỏi bốn hướng cải tiến ở slide 2.
- Tuần qua còn thử bốn cách khác, đều đi từ SFT-cont.
- Hướng đầu huấn luyện đủ bốn nhánh, chấm trên tập phát triển, mỗi nhánh một hạt giống, chưa chấm tập kiểm tra.
- Hướng thứ hai có 66 bước sửa được trên lý thuyết, nhưng chỉ 13 bước là có câu mẫu đạt đi qua đúng chỗ sửa. Phần cứu được thật còn ít hơn nữa.
- Hướng thứ ba chỉ học với vùng đúng, nên chưa loại được khả năng là do học chưa đủ.
- Nhìn chung, có vẻ mô hình đã quyết định nói về nút nào từ sớm, đưa thêm thông tin vào sau thì câu không đổi. Đây là suy đoán từ mấy phép thử này, chưa phải kết luận.

## Slide 19 (ẩn): Chênh lệch so với GRPO
- Mở khi được hỏi kết quả có đổi theo độ đo không.
- SCST, CISPO và SFT-cont không khác GRPO ở cả ba độ đo.
- SA-SPICE-v3 cao hơn GRPO ở cả ba độ đo nhưng mọi khoảng tin cậy đều chứa 0.

## Slide 20 (ẩn): F1 theo từng loại thao tác
- Câu chuẩn chỉ được 94,87, vì bộ đọc loại thao tác dựa trên từ khoá.
- Ở GRPO, F1 bước cuộn vẫn nhỉnh hơn S1 dù tỉ lệ đúng giảm, vì mô hình nói cuộn ít hơn nên ít nói nhầm hơn.

## Slide 21 (ẩn): Kết quả trên tác vụ S1 chưa gặp
- Phần dữ liệu này không có khung phần tử nên chưa tính được Exec D.3.
- Mức tăng 4,58 điểm trước đây dễ đọc thành công của RL. Khi thêm mốc SFT-cont thì thấy 3,50 điểm có được chỉ nhờ học tiếp câu mẫu.
- GRPO hơn SFT-cont 1,08 điểm, khoảng tin cậy chạm 0, p bằng 0,068, nên chưa kết luận.
- GRPO hơn lượt ghép ngẫu nhiên 5,26 điểm, khoảng tin cậy từ 3,81 đến 6,79. Điều này khớp với kết quả tráo điểm thưởng trên tập kiểm tra chính.
- Luận văn đang dùng con số 4,58 và cần sửa lại cách diễn giải.

## Slide 22 (ẩn): Bài gốc của 12 thuật toán
- Sáu thuật toán ra từ năm 2025, sau GRPO: REINFORCE++, DAPO, Dr.GRPO, CISPO, GSPO, SAPO.

## Hỏi đáp: những câu dễ bị hỏi

**Vậy học tăng cường có hơn học tiếp câu mẫu không?** (mở slide 16)
- Chưa chứng minh được. Lượt GRPO cao nhất hơn SFT-cont 0,49 điểm, khoảng tin cậy chứa 0. Lấy trung bình ba lượt GRPO thì hai bên gần bằng nhau.
- Điều đã chắc là GRPO hơn S1, và nội dung điểm thưởng có tác dụng.
- SFT-v3 đang chạy để trả lời câu này cho SA-SPICE-v3. Với GRPO thì cần thêm hạt giống cho SFT-cont.

**SCST gần bằng GRPO, sao vẫn chọn GRPO?**
- Hai thuật toán chưa tách được nhau. GRPO cao hơn một chút ở GA và cả hai Exec, SCST cao hơn một chút ở F1 thao tác, ROUGE-L và BERTScore.
- Chọn GRPO vì độ đo chính là Exec, và GRPO đã chạy lại ba lượt nên biết được mức dao động. Không nói GRPO tốt nhất.

**Lấy lượt cao nhất có phải chọn số đẹp không?**
- Bảng ghi rõ cả ba lượt: 60,65, 59,94 và 59,74. Lấy trung bình ba lượt thì vẫn hơn S1 1,00 điểm, khoảng tin cậy từ 0,28 đến 1,72.

**Tăng có 1,55 điểm thì ít quá?**
- Câu chuẩn cũng chỉ được 75,73, nên khoảng còn lại từ S1 tới câu chuẩn là hơn 16 điểm, không phải 41 điểm.
- Vẫn phải nhận là mức tăng nhỏ. Phần tăng lớn nhất đến từ bước học câu mẫu.

**Sao ở bước cuộn lại kém đi?** (mở slide 17)
- S1 nói đúng 83,97% số bước cuộn, GRPO còn 77,75%. SFT-cont không dùng học tăng cường cũng giảm, nên không riêng gì GRPO.
- Có thể do 630 trên 1.000 màn hình học tiếp là bước chạm. Đây là phỏng đoán, chưa kiểm.

## Hỏi đáp: vì sao dùng Exec

**Trả lời ngắn**

Câu hướng dẫn viết ra là để người ta làm theo, nên cần đo xem làm theo câu đó có tới đúng nút không. Các độ đo lời văn chỉ so câu với câu chuẩn nên không trả lời được. Exec đưa câu cho một mô hình khác làm theo, rồi xem có đúng thao tác và đúng nút không.

**Sao không dùng BLEU, ROUGE là đủ?**
- Cùng một nút có nhiều cách gọi. Câu gọi khác câu chuẩn vẫn có thể dẫn tới đúng nút mà bị điểm thấp.
- Ngược lại, câu chỉ sai một chữ quan trọng vẫn được điểm cao. Lấy câu chuẩn, đổi “Click” thành “Swipe up”, SPICE vẫn cho 0,919 trên thang 1. Exec tính câu này là sai. Phép thử này làm trên tập phát triển.
- Slide 12 cũng cho thấy hai loại độ đo xếp hạng khác nhau. Thưởng bằng chrF có BLEU-4 thấp nhất nhưng Exec-Voronoi cao nhất. Các mức chênh Exec ở đây nhỏ, chỉ nên dùng để minh hoạ.
- Zhao và cộng sự, EACL 2021, đã chỉ ra BLEU, ROUGE, METEOR và CIDEr đánh giá kém các câu chỉ đường. Bài đó có người thật đi theo câu, còn ở đây là mô hình làm theo.
- Lời văn vẫn được báo cáo đủ ở nhóm 3.

**Sao không dùng GA?**
- GA không xét câu nói gì. Ở ví dụ slide 3, câu bảo cuộn lên mà GA vẫn tính đúng, vì bộ trỏ lúc nào cũng phải chọn một điểm.

**Vì sao chọn Voronoi?**
- Lỗi cần bắt nhất là câu gọi nhầm sang nút bên cạnh, vì màn hình điện thoại có nhiều nút sát nhau. Khung 14% bỏ lọt lỗi này.
- Ví dụ thật trong tập kiểm tra: câu chuẩn là “Click on the product nature option”, S1 viết “Select the Gender option”. Hai mục nằm sát nhau, điểm chạm lệch 131 điểm ảnh, vẫn lọt khung 14%. Voronoi tính là sai, vì điểm chạm gần một mục khác hơn.
- Ba cách chấm đã được thử trên 250 bước, mỗi bước bốn lần, trước khi huấn luyện mô hình nào:

| Cách chấm | Chạm đúng nút, lệch 3%: vẫn tính đúng | Chạm nhầm nút bên cạnh: vẫn tính đúng |
|---|---|---|
| Khung 14% | 100,0% | 84,3% |
| Khung 14% và Voronoi | 99,7% | 2,8% |
| Khung nút gần nhất | 78,6% | 4,8% |

- Khung 14% quá dễ, khung nút gần nhất thì đánh sai oan nhiều. Voronoi là cách duy nhất làm được cả hai việc.
- Điểm yếu: hai nút có tâm cách nhau dưới khoảng 63 điểm ảnh được gộp làm một, nên nhầm giữa hai nút rất sát thì không bắt được.

**So với Exec D.3 thì sao?**
- Exec D.3 dựa vào khung của nút. Khung nào quá rộng thì chạm lệch xa vẫn được tính đúng.
- Cần khai rõ: phần Voronoi là do đề tài đặt ra, còn D.3 lấy từ bài AndroidControl, NeurIPS 2024. Vì vậy luôn báo cả hai. Hai độ đo cho cùng hướng ở các phép so chính.

**Exec có dễ dãi không?**
- Không. Câu vô nghĩa “Tap the button.” chỉ được 12,0. Lấy câu đúng của một màn hình khác chỉ được 6,1. Hai số này đo trên mẫu 800 bước.
- Nếu chỉ dùng khung 14% thì câu vô nghĩa được tới 20,5. Đây là lý do thêm điều kiện nút gần nhất.

**Sao điểm chỉ khoảng 60?**
- Câu chuẩn do người viết cũng chỉ được 75,73, vì bộ trỏ có lúc chạm sai dù câu đúng. Vì vậy nên đọc 60,65 cạnh mốc 75,73, không đọc trên thang 100.

**Bộ trỏ có đáng tin không?**
- Có hai điểm yếu phải nói thật: UGround từng học AndroidControl và cùng họ Qwen với mô hình viết câu.
- Đã đổi sang bộ trỏ khác để kiểm. GRPO vẫn hơn S1: 1,55 điểm với UGround, 1,55 với UI-Venus, 0,69 với Phi-4. Phi-4 không thuộc họ Qwen.
- Chưa có người thật làm theo câu để đối chiếu. Đây là giới hạn còn lại.

**Exec tốt vậy sao không dùng làm phần thưởng luôn?**
- Dùng cùng một bộ trỏ để thưởng rồi để chấm thì mô hình có thể học cách chiều bộ trỏ, điểm tăng mà câu không tốt hơn. Vì vậy phần thưởng là SPICE, còn bộ trỏ chỉ dùng lúc chấm.
