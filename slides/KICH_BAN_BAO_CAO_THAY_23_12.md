# Kịch bản: báo cáo tiến độ cho thầy (23/12/2026)

Đi kèm `slides/BAO_CAO_THAY_23_12.pptx`. Sinh tự động từ `slides/build/build_bao_cao_thay_23_12.js`; sửa lời ở script, không sửa tay file này.

## Slide 1: Bìa
- Buổi này báo cáo hai việc thầy giao: so GRPO với các thuật toán RL khác, và so SPICE với các phần thưởng khác.
- Phần cuối là các câu cần thầy cho ý kiến.

## Slide 2: Hai lưới so sánh đã có đủ số trên tập kiểm tra
- Bảng này trả lời trước ba câu thầy hỏi hôm đầu tháng 11. Các slide sau đi vào từng hàng.
- Điểm yếu cần nói sớm: mỗi thuật toán mới học một lần, nên khoảng cách nhỏ chưa kết luận được.
- 12 thuật toán là GRPO, SCST, CISPO, PPO, DAPO, REINFORCE, Dr.GRPO, REINFORCE++, GSPO, RLOO, DPO trực tuyến và SAPO.

## Slide 3: Các lượt học dùng chung mô hình, dữ liệu và phần thưởng
- Mọi lượt đi từ cùng mô hình S1, cùng 1.000 màn hình, cùng phần thưởng.
- Số lần cập nhật khác nhau tuỳ thuật toán. Phần lớn là 500 lần. GSPO, CISPO, SAPO và GRPO μ bằng 2 cần 1.000 lần vì mỗi lô câu được dùng hai lần. PPO cũng 1.000 lần vì mỗi lần chỉ lấy một màn hình. REINFORCE++ dùng lô 64 câu nên 125 lần. Tổng số màn hình vẫn như nhau.
- Lượt gốc khác bộ mã, phiên bản thư viện và máy so với lưới. Vì vậy có thêm một lượt GRPO chạy lại bằng đúng bộ mã của lưới để kiểm tra.
- DAPO học nốt phần cuối trên Colab. DAPO và DPO trực tuyến chấm trên Colab, ở đó phép kiểm bộ chấm trùng 9 trên 10 bước, còn trên Kaggle trùng 10 trên 10.

## Slide 4: 12 thuật toán đã so được công bố từ năm 1992 đến tháng 11/2025
- Các thuật toán trải từ REINFORCE năm 1992 tới SAPO tháng 11 năm 2025.
- GRPO công bố tháng 2 năm 2024. Sáu thuật toán ra sau GRPO từ năm 2025 đều đã có trong lưới: REINFORCE++, DAPO, Dr.GRPO, CISPO, GSPO, SAPO.
- Ngày lấy theo bản arXiv đầu tiên nên có thể sớm hơn năm hội nghị.

## Slide 5: Exec D.3 đo tỉ lệ câu mà làm theo thì bấm đúng nút
- Bộ trỏ là UGround-V1-2B, một mô hình có sẵn, đóng vai người làm theo câu. Bộ trỏ chỉ thấy câu và màn hình, không biết đáp án.
- Tiêu chí khung lấy từ Phụ lục D.3 của bài AndroidControl, NeurIPS 2024, nên gọi là D.3. Điều kiện đúng loại thao tác là phần đề tài thêm vào.
- 15 bước không có khung nên luôn tính là không đạt. Mẫu số vẫn là 4.463.
- Đề tài còn một độ đo chặt hơn là Exec-Voronoi, để trình bày ở buổi sau. Exec-Voronoi mới là độ đo chính đã chọn từ trước khi chạy. Nếu được hỏi thì mở các slide dự phòng.
- UGround có học trên AndroidControl và cùng họ Qwen với mô hình viết câu.

## Slide 6: Một từ sai trong câu hướng dẫn làm người dùng bấm nhầm nút
- Đây là một bước thật trong tập kiểm tra. Câu chuẩn cũng là "Add 3 beds".
- Bộ trỏ là một mô hình độc lập, đọc câu hướng dẫn rồi chọn điểm chạm trên màn hình. Câu tốt thì bộ trỏ chạm đúng nút.
- Hai nút cách nhau 264 điểm ảnh, bằng 11% chiều cao màn hình. Câu của S1 chỉ sai một từ nhưng điểm chạm đã ra ngoài khung của nút đích.
- Ví dụ này chọn để minh hoạ, lượt SFT-cont cũng viết đúng bước này.

## Slide 7: Bốn nhóm độ đo dùng để chấm lại toàn bộ các lượt
- GA chỉ hỏi bộ trỏ có chạm đúng chỗ không. Exec D.3 hỏi thêm câu có bảo đúng việc không, nên Exec D.3 luôn bằng hoặc thấp hơn GA.
- Ở ví dụ, bộ trỏ luôn phải chọn một điểm nên vẫn chạm trúng khung dù câu bảo cuộn. Người đọc câu đó sẽ cuộn chứ không chạm.
- GA và F1 thao tác thêm sau khi đã xem kết quả, nên chỉ là phân tích thăm dò. Bộ phân loại thao tác của F1 chưa được kiểm định bằng tay.
- F1 trên bước chạm gần như giống nhau ở mọi lượt, vì 4.446 trên 4.463 bước đều là chạm.
- Exec-Voronoi, độ đo chính đã chọn từ trước, để trình bày ở buổi sau.

## Slide 8: GRPO lượt gốc có Exec D.3 và GA cao nhất
- GRPO lượt gốc cao nhất ở Exec D.3 và GA.
- Ở lời văn thì không lượt nào đứng đầu mọi cột. SCST cao nhất ở ROUGE-L và BERTScore, GRPO chạy lại cao nhất ở BLEU-4.
- SFT-cont là mốc quan trọng. Lượt này chỉ học tiếp câu mẫu trên cùng 1.000 màn hình và đạt 66,64, thấp hơn GRPO lượt gốc 0,38 điểm, chưa có ý nghĩa thống kê.
- Số cao nhất ở đây là trong 17 cấu hình của đề tài, không phải so với công trình khác.

## Slide 9: SCST, PPO λ = 1 và CISPO chưa khác GRPO lượt gốc có ý nghĩa
- Bốn hàng xám là SCST, PPO với λ bằng 1, CISPO và SFT-cont: chưa tách được khỏi GRPO lượt gốc.
- Theo Exec-Voronoi thì PPO với λ bằng 1 thấp hơn ở sát ranh giới, p bằng 0,058.
- Hàng GRPO chạy lại cũng màu đỏ. Cùng công thức mà vẫn thấp hơn, slide sau nói kỹ.
- Khoảng tin cậy lấy bằng bootstrap theo cụm ứng dụng, 10.000 lần.

## Slide 10: Hai lượt GRPO cùng công thức đã lệch nhau 0,60 điểm
- Vùng tím là khoảng giữa hai lượt GRPO cùng công thức. Nhiều thuật toán rơi vào đúng khoảng này.
- Hai lượt khác bộ mã, phiên bản thư viện và máy, nên 0,60 điểm gồm cả ngẫu nhiên lẫn khác môi trường. Chưa tách được hai phần này.
- Hệ quả: khoảng cách cỡ nửa điểm giữa hai thuật toán, mỗi bên một lượt, chưa đủ để nói thuật toán nào hơn.
- Vì vậy luận văn nên viết GRPO thuộc nhóm dẫn đầu, không viết GRPO tốt nhất.

## Slide 11: Không phần thưởng nào hơn SPICE lượt gốc có ý nghĩa
- chrF và ROUGE-L cùng 67,04, BLEU-4 67,02, gần như trùng SPICE lượt gốc.
- CIDEr-D, SPIDEr và lượt SPICE chạy lại thấp hơn có ý nghĩa.
- So với lượt SPICE chạy lại, cùng bộ mã, thì ROUGE-L cao hơn 0,63 điểm, khoảng tin cậy từ 0,07 đến 1,17, chưa hiệu chỉnh cho nhiều lần so. Nên không viết SPICE là phần thưởng tốt nhất.
- Phần thưởng ghép gồm SPICE, chrF và loại thao tác được 67,56, hơn lượt gốc 0,54 điểm nhưng khoảng tin cậy còn chứa 0. Hai lượt dưới đi từ SFT-cont và học trên 1.000 màn hình khác, nên không so ngang với các hàng trên. Ở bước quay lại, tỉ lệ đúng của lượt ghép giảm từ 71,1 của SFT-cont xuống 58,5.

## Slide 12: Điểm thưởng ngẫu nhiên không giúp mô hình tốt hơn S1
- Đây là phần trả lời câu hỏi vì sao.
- Lượt ghép ngẫu nhiên chạy đúng vòng lặp RL nhưng điểm không ứng với câu. Mô hình không tốt lên, nên mức tăng không tự có từ vòng lặp.
- Phần sửa loại thao tác lặp lại ở cả ba lượt GRPO với SPICE, từ 30 đến 40 bước. SFT-cont không dùng RL cũng sửa được 41 bước, nên phần này không riêng của RL.
- Phần chọn đúng phần tử thì lượt gốc thêm 30 bước, lượt chạy lại 11, hạt giống thứ hai 7. Vì vậy lợi thế này chỉ xem là manh mối.

## Slide 13: Cả ba lượt học thêm dưới đây đều kém S1 ở bước cuộn
- SFT-cont không dùng RL mà vẫn giảm ở bước cuộn, nên phần giảm này nhiều khả năng đến từ việc học thêm trên 1.000 màn hình, trong đó phần lớn là bước chạm. Đây là suy luận, chưa kiểm riêng.
- Trong các lượt RL đã đo, DPO trực tuyến, GSPO và lô 128 không khác S1 có ý nghĩa ở số toàn bộ, nhưng bước cuộn vẫn giảm. GRPO μ bằng 2 là lượt duy nhất không giảm rõ ở bước cuộn.
- Đây là hạn chế phải ghi trong luận văn. Muốn bổ sung sáu cấu hình còn thiếu thì cần máy GPU.
- Số SFT-cont ở đây là lần đo lại ngày 9/12, lệch nhẹ với bảng tổng hợp vì sinh câu lại không trùng hoàn toàn.

## Slide 14: Các hướng thử trong tháng 12 chưa vượt GRPO lượt gốc
- Dấu sao nghĩa là khoảng tin cậy không chứa 0.
- Ba hướng đầu đã chấm trên tập kiểm tra và đều thấp hơn lượt gốc có ý nghĩa. Hướng thứ tư dừng ở tập phát triển.
- Thí nghiệm lịch sử cho thấy mô hình dựa nhiều vào các bước trước. Số 1,30 có khoảng tin cậy từ 0,32 đến 2,31.
- Tính trên mọi bước, gồm cả không chạm, thì với lịch sử tự viết GRPO lượt gốc chưa hơn S1.

## Slide 15: Vì sao giữ GRPO với phần thưởng SPICE
- Hai hàng đầu là câu trả lời cho câu hỏi của thầy hồi đầu tháng 11.
- Phần thưởng SPICE không dùng bộ trỏ, nên cách chấm vẫn độc lập với cách học.
- Hai lý do khiến GSPO và SAPO không có lợi ở đây là suy luận: mô hình nhỏ và câu chỉ khoảng mười từ, trong khi hai bài đó nhắm tới mô hình lớn và câu dài.
- Hàng cuối nói thẳng giới hạn, tránh bị hỏi ngược khi bảo vệ.
- Hạt giống thứ hai của GRPO với SPICE được 66,55, hơn S1 cùng hạt giống 0,45 điểm, chưa có ý nghĩa.

## Slide 16: Những điểm cần xin ý kiến
- Câu quan trọng nhất là câu thứ ba, vì chạy thêm hạt giống tốn máy và thời gian nhất.
- Nếu thầy thấy hai lưới đã đủ thì việc tiếp theo là viết vào luận văn.
- Đổi số chính từ Exec-Voronoi sang Exec D.3 là đổi sau khi đã có kết quả, nên phải nói rõ trong luận văn. Hai độ đo cho cùng hướng kết luận.
- Trên tác vụ S1 chưa gặp, SFT-cont đã tăng 3,50 trong mức 4,58 điểm, nên phải sửa cách diễn giải con số đó. Phần này chỉ có số Exec-Voronoi, nằm ở slide dự phòng 3.
- Lịch bảo vệ hiện dự kiến tháng 3 năm 2027.

## Slide 17: Dự phòng: cách tính Exec-Voronoi
- Bộ trỏ là UGround-V1-2B, một mô hình có sẵn, đóng vai người làm theo câu. Bộ trỏ chỉ thấy câu và màn hình, không biết đáp án.
- Điểm chuẩn là chỗ người dùng thật đã chạm trong AndroidControl.
- Điều kiện hai một mình thì quá rộng, vì hai nút cạnh nhau có thể cùng nằm trong khung 14%. Điều kiện ba chặn trường hợp đó.
- Điều kiện ba chia màn hình theo ô Voronoi, nên độ đo có tên Exec-Voronoi. Vị trí của nút đích lấy bằng chính điểm người dùng đã chạm.
- UGround có học trên AndroidControl và cùng họ Qwen với mô hình viết câu. Đổi sang UI-Venus và Phi-4 thì GRPO lượt gốc vẫn hơn S1.

## Slide 18: Dự phòng: chênh so với GRPO lượt gốc ở ba độ đo vị trí
- Mở khi thầy hỏi kết quả có đổi theo độ đo không.
- SCST, CISPO và SFT-cont không khác lượt gốc ở cả ba độ đo. PPO với λ bằng 1 không khác ở GA và Exec D.3.

## Slide 19: Dự phòng: tác vụ S1 chưa gặp, chấm bằng Exec-Voronoi
- Phần dữ liệu này không có khung phần tử nên chưa tính được Exec D.3.
- Mức tăng 4,58 điểm trước đây dễ đọc thành công của RL. Khi thêm mốc SFT-cont thì thấy 3,50 điểm có được chỉ nhờ học tiếp câu mẫu.
- GRPO hơn SFT-cont 1,08 điểm, khoảng tin cậy chạm 0, p bằng 0,068, nên chưa kết luận.
- GRPO hơn lượt ghép ngẫu nhiên 5,26 điểm, khoảng tin cậy từ 3,81 đến 6,79. Điều này khớp với kết quả tráo điểm thưởng trên tập kiểm tra chính.
- Luận văn đang dùng con số 4,58 và cần sửa lại cách diễn giải.
