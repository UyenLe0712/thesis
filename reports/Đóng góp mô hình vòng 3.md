# Đóng góp mô hình vòng 3

Ngày 13/12/2026. Ghi chú, script và nhãn từng ca nằm ở `research_notes/Đóng góp mô hình vòng 3/`.

Nhãn số: **[đo]** tính từ tệp thô trên tập kiểm; **[val]** đo trên tập kiểm định mà S1 đã thấy lúc train, cấm trích làm kết quả; **[nguồn]** đọc trực tiếp từ bảng trong bài gốc; **[suy]** ước tính hoặc suy luận. Dấu * là KTC95 loại 0. "Điểm" là điểm phần trăm exec trên 4.463 bước chạm, 1 điểm ≈ 45 bước.

## 1. Kết luận

**Không tìm thấy hướng nào có cơ sở để hơn ck500 quá +1 điểm khi giữ nền Qwen2.5-VL-3B và đầu vào hiện tại. Khuyến nghị: dừng tìm thành phần mô hình mới, để GV chạy nốt vì đã khởi động, và dồn phần còn lại cho việc củng cố GRPO + SPICE.**

Bốn căn cứ chính:

1. **Khoảng còn lại nhỏ hơn con số 15 điểm nhiều.** Khi hai người làm cùng một mục tiêu và gặp cùng một màn hình, người thứ hai chỉ chạm cùng chỗ với người thứ nhất ở 85,6% [80,3; 90,5] số lần [đo, 129 mục tiêu lặp]. Nhân với mốc câu chuẩn 75,73 thì một người khác đi qua đúng dụng cụ này sẽ được khoảng 65 đến 69 [suy]. ck500 đang ở 60,65.
2. **Phần lỗi học được có trần khoảng 8 điểm, muốn hơn ck500 2,1 điểm phải sửa ròng một phần tư số đó.** Hơn 40 nhánh đã chấm chưa nhánh nào làm được. Bỏ phiếu qua 30 nhánh RL/SFT chỉ được 60,52, và 430 trong 656 bước chọn sai phần tử không nhánh nào trong 30 nhánh này trúng [đo].
3. **Các thành phần huấn luyện đã công bố cho mức tăng nhỏ khi mô hình đã SFT đủ trên AndroidControl.** Ví dụ gần cấu hình của đề tài nhất là SimpAgent (ICCV 2025): mô hình 2B, LoRA hạng 8, thêm ảnh lịch sử được +0,6, thêm che ảnh ngẫu nhiên được +0,9 [nguồn].
4. **Hướng mới tốt nhất của vòng này (K1, mục 5) không trụ được qua phản biện.** Trần của hướng là 5,9 điểm, nhưng bằng chứng hiện có chỉ đỡ cho mức tăng 0,4 đến 0,7 điểm. Ý tưởng lõi đã có ở hai bài, trong đó có một preprint ngày 2/12/2026. GV cũng đã xử lý một phần cùng loại lỗi này.

Vòng này còn tìm ra **hai điểm yếu của ck500 mà hội đồng có thể hỏi tới** (mục 7). Nên xử lý hai điểm này trước mọi lượt train mới.

## 2. Chẩn đoán lỗi

### 2.1. Số mốc

Các số trong đề bài đều khớp khi tính lại từ tệp thô [đo]. Trong 783 bước câu chuẩn trúng mà ck500 trượt, có 127 bước sai loại thao tác và 656 bước đúng loại. Trong 656 bước này, 574 bước lệch quá ±14% và 82 bước nằm trong ±14% nhưng gần một phần tử khác hơn.

### 2.2. Xem ảnh 81 bước trên val C1

Val C1 có 249 bước chạm, câu greedy của S1 trượt 91 bước: 10 bước sai loại thao tác và 81 bước đúng loại. Đã xem ảnh cả 81 bước [val].

| nhóm | số ca | tỉ lệ [KTC95] | ví dụ |
|---|---|---|---|
| A. Hiểu sai bước kế tiếp | 16 | 19,8% [12,5; 29,7] | bỏ qua hộp thoại đang che màn; chọn lại cặp từ đã ghép; nói "open the app" khi ứng dụng đã mở |
| B. Đúng phần tử, gọi tên mơ hồ | 3 | 3,7% [1,3; 10,3] | màn có nhiều nút cùng tên |
| C. Nhiều phần tử đều hợp lý | 17 | 21,0% [13,5; 31,1] | chọn gợi ý tìm kiếm hay bấm nút tìm; icon giỏ hàng hay "Proceed to cart" |
| D. Câu đúng, bộ trỏ hoặc tiêu chí không nhận | 37 | 45,7% [35,3; 56,5] | câu gần như trùng câu chuẩn; 11/37 trùng nguyên văn |
| E. Nhãn lệch (nhóm thêm) | 8 | 9,9% [5,1; 18,3] | điểm chạm vàng không khớp câu chuẩn; một câu chuẩn dùng cho nhiều lần chạm |

Hạn chế: nhãn do một trợ lý gán bằng mắt, không có người thứ hai và không che nguồn câu. Ranh giới A/C phụ thuộc phán đoán. Câu được xem là của S1, còn phần đếm trên test là của ck500.

### 2.3. Trần theo nguyên nhân trên test

Cách quy đổi: chia 656 bước test thành bốn tầng bằng tiêu chí tự động (điểm trỏ nằm trong hộp vàng, câu gần trùng câu chuẩn, cùng hàng, khác hẳn phần tử), rồi áp tỉ lệ nhãn val trong từng tầng. Không đọc ca lỗi nào trên test.

| nguyên nhân | số bước | điểm exec [KTC95] | học được không | nhãn |
|---|---|---|---|---|
| Sai loại thao tác | 127 | 2,8 | được: hai người cùng loại ở 99,3% bước chạm | [đo] |
| A. Hiểu sai bước kế tiếp | ~246 | 5,5 [3,5; 7,6] | phần lớn là được | [suy] |
| B. Gọi tên mơ hồ | ~4 | 0,1 [0; 0,2] | được, nhưng gần như không còn gì để lấy | [suy] |
| C. Nhiều phần tử hợp lý | ~255 | 5,7 [3,6; 7,8] | rất ít | [suy] |
| D. Bộ trỏ, tiêu chí | ~108 | 2,4 [1,5; 3,5] | không | [suy] |
| E. Nhãn lệch | ~42 | 0,9 [0,1; 2,1] | không | [suy] |
| ck500 trúng, câu chuẩn trượt | −110 | −2,5 | | [đo] |
| **Tổng** | 673 | **15,1** | | [đo] |

Khoảng bất định của A và C chỉ tính cỡ mẫu nhỏ, chưa tính sai số gán nhãn và việc val là dữ liệu S1 đã thấy.

Ba phép kiểm độc lập cùng ủng hộ bức tranh này:

- **Hai người, cùng mục tiêu, cùng màn** [đo]. Có 433 cặp bước từ 129 mục tiêu lặp trong dữ liệu gốc. Tỉ lệ chạm trong ±14% của nhau là 85,6% [80,3; 90,5]; khi câu bước trước cũng giống nhau thì 91,3% [84,7; 97,3]. Phần bất đồng 9 đến 14% tương ứng 6,6 đến 10,9 điểm exec, cùng cỡ với nhóm C. Dữ liệu không cho biết hai tác vụ có cùng một người làm hay không; nếu có thì mức đồng thuận thật giữa hai người khác nhau còn thấp hơn.
- **Cộng phần học được**: 60,65 + 2,8 + 5,5 ≈ 69 [suy], nằm ở đầu trên của khoảng 65 đến 69 nêu trên.
- **Nghiên cứu ngoài**: khi soi tay 168 lỗi trên Mind2Web, 39,2% là thao tác hợp lý khác và 11,4% là khác thứ tự bộ lọc, tổng 50,6% (preprint 2509.14382). Trong nhóm lỗi phần tử thật của đề tài (A + C), C chiếm 17/33, tức 52% [val].

### 2.4. Dạng lỗi lớn nhất có thể đếm được: câu đúng nhưng sai thời điểm

Ở 455/4.463 bước chạm, ck500 viết gần như nguyên câu chuẩn của **một bước khác** trong cùng tác vụ: 274 lần là bước trước, 181 lần là bước sau [đo]. Câu chuẩn trúng mà ck500 trượt ở 264 bước trong số này, tức **5,9 điểm**.

Nguyên nhân thấy được trong dữ liệu dạy: bước `wait` lặp lại câu liền trước ở 94,7% số lần, bước cuộn 50,1%, bước chạm 4,9%. Mô hình học được rằng chép câu cũ thường đúng. Riêng các bước ck500 lặp lại câu trong ba bước gần nhất mà câu chuẩn không lặp (233 bước), ck500 chỉ trúng 32 trong khi câu chuẩn trúng 171 [đo]. Qua 30 nhánh RL và SFT tiếp, nhánh nào lặp sai nhiều hơn thì exec thấp hơn (r = −0,67) [đo].

## 3. Muốn hơn ck500 2,1 điểm thì phải chính xác tới đâu

Cần 94 bước ròng.

| nếu sửa được | số bước cứu | hoà vốn khi phá không quá | hơn 2,1 điểm khi phá không quá |
|---|---|---|---|
| 10% lỗi | 78 | 2,9% bước đang đúng | không thể |
| 20% lỗi | 157 | 5,8% | 2,3% |
| 30% lỗi | 235 | 8,7% | 5,2% |
| 40% lỗi | 313 | 11,6% | 8,1% |

Mẫu số là 783 bước sửa được và 2.707 bước ck500 đang đúng [đo]. Để so sánh, ck500 đã cứu 159 và phá 90 bước so với S1 [đo].

## 4. So các ứng viên

Ba cột chấm riêng theo thang 1 đến 5, không cộng lại: **Mới** = phần mới nằm ở mô hình, mục tiêu hay cách huấn luyện; **Tăng** = mức tăng có cơ sở; **Tách** = có nhánh so sánh tách riêng phần mới và đứng được trước tiền lệ.

| hướng | trần nếu hoàn hảo | tối thiểu để đạt +2,1 | kỳ vọng | GPU-giờ T4 mỗi nhánh, gồm test [suy] | Mới | Tăng | Tách |
|---|---|---|---|---|---|---|---|
| **ck500** (mốc) | | | 0; − S1 +1,55*, − SFT tiếp +0,49 (p = 0,11) [đo] | đã có | 2 | 2 | 4 |
| **GV**: câu chuẩn trong nhóm GRPO (mốc, đang chạy) | phần học được ~8,3 | sửa ròng 25% của 373 bước | −0,5 đến +0,4 so với ck500 [suy, vòng 2] | 27 đến 30 | 2 | 2 | 4 |
| **K1**: học tương phản với câu sai thời điểm | 5,9 (264 bước) [đo] | cứu 36% nếu không phá gì; 46% nếu phá 1% bước đúng | +0,4 đến +0,7 so với điểm xuất phát [suy] | ~12 | 2 | 2 | 5 |
| **K2**: giáo viên thấy màn kế tiếp, chưng cất có cổng | 5,5 (A), tối đa 11,2 (A + C) | cứu 38% của A hoặc 19% của A + C | 0 đến +1 [suy] | 25 đến 30 | 2 | 2 | 4 |
| **K3**: bộ xếp hạng học từ mẫu của chính mô hình | +7,0 qua 30 nhánh [đo]; +15,7 qua 9 câu [val] | cứu ròng 30% của 314 bước | −0,5 đến +1 [suy] | 35 đến 45 | 2 | 2 | 4 |
| **K4**: chọn phần tử đích rồi mới tả | lớn | chọn đúng đích ≥ 82% | âm | | 2 | 1 | 4 |

Căn cứ từng dòng:

- **GV.** Trên mẫu L1, câu sai thời điểm nhận lợi thế dương ở 32,8% số mẫu trong nhóm kiểu ck500, và 20,1% trong nhóm GV [đo]. Vậy GV đã phạt thêm một phần lỗi mà K1 nhắm tới. Muốn hơn GV, hướng mới phải có ít nhất một trong hai điểm: (i) tín hiệu ở những câu nhắc mà mẫu tự sinh không bộc lộ lỗi, vì 72% câu nhắc chạm không có mẫu sai thời điểm nào trong 8 mẫu [đo]; (ii) chỉ ra được cơ chế bằng một chỉ số đếm được, không chỉ bằng exec.
- **K1.** Xem mục 5.
- **K2.** Giáo viên là chính mô hình, được xem thêm ảnh màn kế tiếp; học trò không được xem. Bài gốc GHD (preprint 2608.06065) tăng +5,6 điểm thành công cả tác vụ so với GRPO ở bản 7B. Nếu mỗi tác vụ cần khoảng 8 bước đúng liên tiếp, mức đó tương đương khoảng +1,3 điểm mỗi bước [suy]. Cũng trong bài này, giáo viên chỉ biết thao tác vàng thì kém SFT 0,43 điểm [nguồn]. Ở đề tài, câu chuẩn viết ra chính thao tác đã xảy ra nên màn kế tiếp cho thêm ít thông tin hơn. Khác "selector màn sau" đã dừng ở chỗ màn sau chỉ dùng lúc dạy.
- **K3.** Bài gần nhất (DAR, preprint 2610.24372) thêm được 2,7 điểm trên mô hình 32B đã SFT, với bộ xếp hạng 8B [nguồn]. Với đề tài, tín hiệu sẵn có tốt nhất để xếp 9 câu đạt AUC 0,709 nhưng chọn theo đó chỉ trúng 154/249, thấp hơn greedy 158/249 [val]. Bỏ phiếu 30 nhánh cho 60,52 so với 60,65 [đo]. Bốn bộ chọn trước đó đều không qua. Thành phần này nằm ở lúc suy luận nên yếu ở tiêu chí thứ nhất.
- **K4.** Với chất lượng tả hiện có, bước chọn đích phải đúng ≥ 79% mới hoà và ≥ 82% mới hơn một MDE; bộ định vị tốt nhất của đề tài đạt 69,5% [đo]. Hướng này trùng phần lớn với TAGE và `gui_sel` đã dừng. Loại.

Đã xét và loại trước bảng: gộp mô hình hoặc chưng cất từ tập nhánh (bỏ phiếu 60,52 [đo]); thưởng chấp nhận nhiều đáp án (LiteGUI chỉ +0,3 trên thước một đáp án [nguồn, do agent đọc]; kiểm tương đương theo màn kế tiếp đã có TES, NeurIPS 2026); bỏ bớt lịch sử khi dạy (H0 không đạt; trong Wen và cs. 2021, bỏ lịch sử ngẫu nhiên cũng không giúp [nguồn, do agent đọc]); lập kế hoạch nội dung trước khi viết (cùng họ S2 và MIN-DESC, và nhóm B chỉ chiếm 0,1 điểm).

## 5. Hướng đứng đầu: K1, học tương phản với câu sai thời điểm

Mục này viết đủ để có thể chạy, nhưng **không khuyến nghị chạy** vì lý do ở mục 5.7.

### 5.1. Ý tưởng

Mô hình hay viết câu của bước đã làm hoặc bước chưa tới. SFT chỉ dạy "câu này đúng", chưa bao giờ dạy "câu kia đúng ở lúc khác, nhưng ở màn này thì sai". K1 đưa thẳng cặp đó vào mục tiêu: cùng màn hình, mục tiêu và lịch sử, câu chuẩn của bước hiện tại phải được ưu tiên hơn câu chuẩn của bước liền trước và liền sau.

### 5.2. Công thức

Gọi c_t = (màn x_t, mục tiêu g, lịch sử h_t), câu chuẩn y_t, câu âm y⁻ lấy từ {y_{t−1}, y_{t+1}}.

L = −log π(y_t | c_t) − λ · log σ( β · [ log π(y_t|c_t)/π₀(y_t|c_t) − log π(y⁻|c_t)/π₀(y⁻|c_t) ] )

π₀ là S1 đóng băng. Số hạng đầu là SFT trên câu chuẩn, số hạng sau là DPO. Với bước mà câu đúng *chính là* lặp lại (`wait`, cuộn tiếp), câu âm là y_{t+1} khác câu đích. Nếu thiếu các bước này, mô hình sẽ học "không bao giờ lặp" và làm hỏng bước không chạm.

### 5.3. Dữ liệu

Giữ đúng 1.000 câu nhắc của ck500 để so được với SFT tiếp. Trên toàn tập dạy, 30.558 trong 40.189 bước chạm có câu liền trước khác câu đích, 25.284 có câu liền sau khác [đo], nên không thiếu cặp. Cần loại cặp mà hai bước đổi thứ tự được (ví dụ hai bộ lọc), vì câu âm khi đó cũng đúng.

### 5.4. Nhánh so sánh

| nhánh | tách được điều gì |
|---|---|
| SFT tiếp (đã có, 60,16) | phần chỉ do học thêm câu chuẩn |
| K1-ngẫu nhiên: cùng công thức, cùng số cặp, câu âm lấy từ tác vụ khác, cùng loại thao tác | phần riêng của "sai thời điểm" so với tương phản nói chung |
| GV | neo câu chuẩn bằng RL so với ngoại tuyến |

### 5.5. Cổng kiểm và ngưỡng ghi trước

| cổng | làm gì | chi phí | đi tiếp | dừng |
|---|---|---|---|---|
| G0, trước khi train | Trên val, ở các bước S1 viết câu sai thời điểm: tính khoảng cách log-xác suất giữa câu đúng và câu sai, với màn x_t rồi với màn x_{t−1}, giữ nguyên lịch sử | dưới 1 GPU-giờ | màn đúng kéo khoảng cách về phía câu đúng ở ≥ 70% số cặp, và có ≥ 40 cặp | dưới 60%, hoặc không đủ cặp; 60 đến 70% thì báo trước khi đi tiếp |
| G1, sau 200 bước | Đếm trên DEV-v3 | ~3 GPU-giờ | số câu lặp sai giảm ≥ 30% và số câu lặp đúng giảm ≤ 5% | không đạt một trong hai |
| Test | 4.463 bước chạm và 2.495 bước không chạm | ~7 GPU-giờ | K1 − SFT tiếp > 0*, K1 − K1-ngẫu nhiên > 0*, không chạm không kém SFT tiếp quá 1 điểm | K1 − SFT tiếp có KTC chứa 0 |

Chỉ được gọi là phương pháp đề xuất khi K1 − ck500 > 0* và có lượt thứ hai cùng chiều.

Tổng: hai nhánh một hạt khoảng 24 GPU-giờ, thêm hạt thứ hai thành khoảng 48 [suy; từ mốc SFT tiếp 13,2 s/bước và sinh câu 2,78 s/bước].

### 5.6. Câu đóng góp nếu đạt

> Chúng tôi chỉ ra rằng khoảng một phần mười câu sinh ra ở bước chạm là câu chuẩn của một bước khác trong cùng tác vụ, và đề xuất mục tiêu huấn luyện tương phản dùng chính các câu đó làm câu âm. Mục tiêu này làm giảm tỉ lệ câu sai thời điểm từ X xuống Y và tăng exec Z điểm so với huấn luyện tiếp trên cùng dữ liệu.

### 5.7. Tự phản biện

**Tiền lệ gần nhất.** Có ba bài, đã tự mở cả ba.

- GPL, *Grounded Policy Learning for Computer Use Agents* (preprint 2612.04357, ngày 2/12/2026), cũng dùng DPO với cặp giữ nguyên mục tiêu và lịch sử, cũng gọi tên hiện tượng nhầm lẫn nhân quả do lịch sử. Bài này đã thử cả ảnh màn trước làm ảnh âm. Bài làm trên máy tính để bàn và ghi rõ môi trường di động chưa được kiểm.
- Wang và cs. (Findings of ACL 2023) dùng câu các bước trước làm câu âm khi sinh câu bước kế tiếp cho bài hướng dẫn thủ công. Mức tăng rất nhỏ: BLEU-4 từ 3,13 lên 3,31 và từ 4,66 lên 4,85 [nguồn].
- VeriGUI (ACL 2026) dạy mô hình di động 3B nhận ra thao tác chưa có tác dụng, tỉ lệ lặp vòng giảm từ 30,4 xuống 24,3 [nguồn]. Đây là chiều ngược lại: màn chưa đổi mà lịch sử nói đã làm. Dù vậy, không thể nói chưa ai huấn luyện để chống lặp trong GUI.

Phần còn lại để nhận là áp dụng và đo trên màn hình di động, với câu của bước liền trước/liền sau làm câu bị loại. Điểm "Mới" vì vậy chỉ là 2.

**Giống hướng nào đã dừng.** DPO trực tuyến (59,44) và GA-DPO dùng cặp tự sinh xếp theo điểm văn bản; K1 lấy cặp từ cấu trúc chuỗi bước. H0 cho thấy bỏ lịch sử thì hỏng hẳn (39,95); K1 giữ lịch sử. Khác biệt là thật, nhưng K1 rất gần hạng 1 của vòng 2 (DPO + NLL, câu chuẩn so với câu sai phần tử): chỉ đổi nguồn câu âm.

**Vì sao kỳ vọng thấp dù trần 5,9 điểm.** MIN-DESC cứu được 44,7% lỗi lặp bước trước, nghe có vẻ hứa hẹn. Nhưng nhánh này cũng cứu 30,2% nhóm lỗi không liên quan, chỉ vì là một mô hình khác. Phần vượt mức nền là 17 bước, tức 0,39 điểm; với Qwen-7B prompting là 29 bước, 0,66 điểm [đo]. Một luật đơn giản "câu lặp mà màn đã đổi thì lấy câu không lặp phổ biến nhất trong họ S1" cũng chỉ được +0,6 điểm [đo, mô phỏng trên test để ước trần]. Agent tra tài liệu ước +1 đến +2 từ con số cứu thô; sau khi trừ mức nền, tôi không giữ ước tính đó.

**Lý do dễ thất bại nhất.** K1 giảm được tỉ lệ lặp sai nhưng mô hình chuyển sang một phần tử sai khác. Điều này đã xảy ra: GRPO `<point>` và MIN-DESC chỉ lặp sai 72 và 82 bước so với 233 của ck500, mà exec vẫn 60,07 và 60,05 [đo].

**Kết quả.** K1 không trụ được ở tiêu chí Tăng, và chỉ còn mức áp dụng ở tiêu chí Mới. **Hạ từ "nên chạy" xuống "chỉ chạy khi GV thất bại và bạn vẫn muốn thêm một thành phần huấn luyện".**

## 6. Ràng buộc đang chặn hướng có trần cao hơn

Phần này để bạn quyết, tôi không tự bỏ ràng buộc nào.

| ràng buộc | nếu nới | số liệu | chi phí [suy] | có phải đóng góp mô hình không |
|---|---|---|---|---|
| Nền 3B | Qwen2.5-VL-7B, cùng công thức | ScaleCUA (ICLR 2026): 3B 70,3 → 7B 74,8 → 32B 75,9. GUI-Libra (NeurIPS 2026): 3B 57,3 → 7B 59,3 [nguồn]. Quy về exec của đề tài: **+2 đến +4** [suy] | SFT khoảng 50 giờ A100, ~270 đơn vị Colab, cộng GRPO và test | không; là đổi cỡ. Dùng được làm phép kiểm "công thức có giữ ở nền lớn hơn" |
| LoRA hạng 8 | hạng 64 | AndroidControl Bảng 5 (PaLM 2S, hạng 4 → 64): trong miền 65,5 → 70,8, ứng dụng lạ 58,7 → 58,5 [nguồn]. Chưa có số cho mô hình 3B có ảnh | một lượt S1 khoảng 23 giờ A100, ~123 đơn vị | không |
| Đầu vào chỉ có màn hiện tại | thêm ảnh màn trước | SimpAgent, 2B: 67,8 → 68,4 [nguồn]. Sai khác ảnh giữa hai màn phân biệt lặp sai với lặp đúng ở AUC 0,77 [đo] | dạy lại S1 | yếu, đã phổ biến |

Nền 7B là đòn bẩy duy nhất có số công bố ở mức ≥ +2. Ngay cả 72B cũng chỉ đạt 74,7 ở mục tiêu cấp cao so với 91,3 khi được cho sẵn câu chỉ dẫn (UI-TARS) [nguồn]. Bài toán chọn bước kế tiếp từ mục tiêu vì vậy bão hoà ở mọi cỡ mô hình, không riêng mô hình của đề tài.

**Khuyến nghị:** không đổi nền, trừ khi thầy yêu cầu số tuyệt đối cao hơn. Đổi nền không trả lời câu "em đóng góp gì về mô hình" và buộc chạy lại S1, SFT tiếp và GRPO ở nền mới.

## 7. Phương án đề nghị: củng cố GRPO + SPICE

### 7.1. Hai điểm yếu cần xử lý trước

**Tính trên mọi bước thì ck500 chưa hơn S1 rõ ràng.** Gộp 6.958 bước, bước chạm tính exec, bước không chạm tính đúng loại thao tác [đo]:

| nhánh | điểm toàn bộ bước | − S1/101 [KTC95] |
|---|---|---|
| SA-SPICE-v3 ck400 | 69,40 | +0,66 [+0,04; +1,28] |
| S1/202 | 69,27 | +0,53 [−0,04; +1,08] |
| **ck500** | **69,13** | **+0,39 [−0,19; +1,00]** |
| GRPO lô 128 | 69,07 | +0,33 [−0,06; +0,71] |
| SPICE-MATCH ck400 | 69,01 | +0,27 [−0,31; +0,87] |
| SFT tiếp | 68,88 | +0,14 [−0,36; +0,65] |
| S1/101 | 68,74 | |
| GRPO + chrF | 68,68 | −0,06 [−0,72; +0,62] |

Bảng trích 8 trong 24 nhánh đã tính, gồm năm nhánh đứng đầu. Phần tăng ở bước chạm bị trừ bởi phần mất ở bước cuộn. Không được dùng dòng SA để tuyên bố thắng, vì đây là một trong hơn 20 phép so và chưa hiệu chỉnh. Nên tự đưa bảng này vào luận văn trước khi bị hỏi.

**Mức +4,58 trên ACU chủ yếu là sửa loại thao tác.** Trong 4,58 điểm có 3,84 điểm do sửa loại và 0,74 điểm do đổi phần tử [đo]. S1 mở đầu câu bằng "swipe" ở 172 bước chạm sai loại của ACU, ck500 còn 82. ACU chỉ có bước chạm nên không thấy cái giá ở bước cuộn. Trên tập kiểm chính, SFT tiếp cũng sửa loại thao tác gần bằng các nhánh RL (`report/320` §36), nên có khả năng SFT tiếp lấy được phần lớn mức tăng này [suy]. **Chưa chấm SFT tiếp trên ACU thì chưa được dùng +4,58 làm bằng chứng cho RL.**

### 7.2. Việc nên làm, theo thứ tự

1. **Chấm SFT tiếp, A/A và S1/202 trên ACU**, khoảng 8 đến 10 GPU-giờ T4 (4 đến 5 giờ phiên T4 ×2) [suy từ lượt ACU trước: 9,3 giờ phiên cho năm nhánh phải sinh câu], không train gì. Adapter S1/202 chỉ còn trên Drive nên phải tải về trước.
   - Nếu ck500 − SFT tiếp trên ACU > 0*: có bằng chứng RL hơn học thêm câu chuẩn ở phần dữ liệu mới. Hạt 202 đã cùng chiều so với S1 (+4,04*) [đo].
   - Nếu không: viết thẳng rằng RL và SFT tiếp ngang nhau về exec, và chuyển trọng tâm sang ba đóng góp ở mục 7.3.
2. **Đọc GV khi xong**, theo luật đã ghi ở ACTION_GV.
3. **Đưa vào luận văn**: bảng nguyên nhân lỗi (mục 2.3), mức đồng thuận hai người, bảng toàn bộ bước. Cả ba đã tính xong, 0 GPU. Bảng nguyên nhân phải khai là ước tính từ 81 ca val.

### 7.3. Cách phát biểu đóng góp

Đặt trọng tâm vào quy trình, phép so có kiểm soát và phần giải thích, thay cho một điểm số thắng:

> 1. Chúng tôi xây dựng quy trình huấn luyện hai giai đoạn cho bài toán sinh chỉ dẫn bước kế tiếp từ ảnh màn hình: tinh chỉnh có giám sát, sau đó học tăng cường GRPO với phần thưởng SPICE. So với mô hình chỉ tinh chỉnh, tỉ lệ câu dẫn tới đúng phần tử tăng từ 59,11 lên 60,65 ở hạt thứ nhất; hạt thứ hai cùng chiều nhưng chưa có ý nghĩa thống kê.
> 2. Chúng tôi so sánh hơn 20 biến thể thuật toán và phần thưởng từ cùng một điểm xuất phát, cùng dữ liệu và cùng dụng cụ đo. Các biến thể nằm trong một dải hẹp, cỡ dao động giữa hai lượt huấn luyện của cùng một công thức.
> 3. Chúng tôi phân tích giới hạn của bài toán: hai người cùng mục tiêu và cùng màn hình chỉ chọn cùng vị trí ở khoảng 86% trường hợp, và khoảng một phần mười câu sinh ra là câu đúng của một bước khác.

Ý thứ ba là phần mới của vòng này và trả lời trực tiếp câu "vì sao các thuật toán cho kết quả gần nhau".

### 7.4. Câu hỏi khó nhất của hội đồng

**"Em chỉ áp dụng GRPO có sẵn với SPICE có sẵn, và không hơn huấn luyện tiếp có ý nghĩa. Vậy đóng góp về mô hình là gì?"**

Cách trả lời: "Chúng tôi không nhận thuật toán mới. Đóng góp là quy trình huấn luyện cho bài toán này, cùng phép so có kiểm soát cho biết phần nào của quy trình tạo ra mức tăng. Khi ghép ngẫu nhiên điểm thưởng giữa các mẫu, kết quả về đúng mức mô hình tinh chỉnh (59,11), nên phần tăng đến từ nội dung phần thưởng. So với huấn luyện tiếp trên cùng dữ liệu, mức hơn là 0,49 điểm và chưa có ý nghĩa thống kê; chúng tôi ghi rõ điều này. Chúng tôi cũng đo được lý do khó tăng thêm: người thứ hai làm cùng việc cũng chỉ chọn cùng vị trí khoảng 86% số lần, và phần lớn lỗi còn lại là chọn bước, không phải cách diễn đạt."

Không trình 86% như "mức của người" và không chia 60,65 cho 65 hay 69 để ra một tỉ lệ.

## 8. Phương án nếu cổng trượt

| tình huống | làm gì |
|---|---|
| GV đạt | chạy lượt thứ hai theo luật ACTION_GV; nếu cùng chiều thì GV là bản cải tiến của ck500 trong luận văn |
| GV không đạt | ghi kết quả âm và giữ ck500. K1 là lựa chọn cuối, và chỉ chạy tiếp khi G0 đạt |
| G0 của K1 không đạt | dừng K1. Kết luận được viết: màn hình không đủ kéo mô hình ra khỏi câu cũ, nên lực tương phản không có tín hiệu để khuếch đại |
| SFT tiếp ngang ck500 trên ACU | bỏ câu "RL hơn SFT", giữ ba đóng góp ở mục 7.3 |
| Thầy vẫn đòi số cao hơn | trình bảng ở mục 6, xin ý kiến về nền 7B |

## 9. Độ tin cậy và điều chưa làm

- **Phần chắc**: mọi số [đo] tính lại từ tệp thô bằng script đánh số 01 đến 25.
- **Phần yếu nhất**: tách A/C dựa trên 33 ca do một người gán. Nếu thật ra C nhỏ và A lớn thì trần học được cao hơn, nhưng mức đồng thuận hai người (đo độc lập) giới hạn sai lệch này.
- **Đồng thuận hai người** đo trên mục tiêu lặp, có thể dễ hơn mục tiêu thường. Chỉ 8 trong 433 cặp có bước thuộc tập kiểm, nên đây là ước tính cho cả bộ dữ liệu. "Cùng màn" nghĩa là ảnh thu nhỏ khác nhau không quá 3% điểm ảnh.
- **Kỳ vọng của K1, K2, K3 là [suy].** Không nguồn nào đo các thành phần này trên bài toán sinh câu chỉ dẫn.
- **Nguồn đã tự mở để đọc số**: SimpAgent Bảng 4, ScaleCUA Bảng 9, GUI-Libra Bảng 3, AndroidControl Bảng 5, GHD Bảng 4, DAR mục 5.4, GPL Bảng 14 và 15, VeriGUI Bảng 4, Wang và cs. 2023 Bảng 3 và 4. Các số còn lại do agent đọc, phải mở lại trước khi đưa vào luận văn, gồm phép đếm lỗi Mind2Web, LiteGUI, Wen và cs. 2021, GHD Bảng 6 (+5,6) và nơi công bố của GUI-Libra. TES chỉ đọc được tóm tắt.
- **Phát hiện phụ**: trường mục tiêu trong dữ liệu bị mất ký tự cuối (ví dụ "Phonebook ap"), có ở cả tập dạy lẫn tập kiểm nên mọi nhánh chịu như nhau. Ảnh hưởng tới điểm chưa đo; nên khai trong phần dữ liệu.

## 10. Việc cần bạn quyết

1. Có đồng ý dừng tìm thành phần mới, chỉ để GV chạy nốt không?
2. Có duyệt 8 đến 10 GPU-giờ T4 để chấm SFT tiếp, A/A và S1/202 trên ACU không? Phép này không train và không thêm hạt giống.
3. Có muốn hỏi thầy về nền 7B không, hay giữ 3B tới khi bảo vệ?

## Nguồn chính

- SimpAgent, ICCV 2025: https://arxiv.org/abs/2507.03730
- AndroidControl, NeurIPS 2024 D&B: https://arxiv.org/abs/2406.03679
- ScaleCUA, ICLR 2026: https://arxiv.org/abs/2509.15221
- GUI-Libra, NeurIPS 2026 (nơi công bố do agent kiểm): https://arxiv.org/abs/2602.22190
- UI-TARS, preprint: https://arxiv.org/abs/2501.12326
- GPL, preprint: https://arxiv.org/abs/2612.04357
- Wang và cs., Findings of ACL 2023: https://aclanthology.org/2023.findings-acl.63/
- Wen và cs., ICML 2021: https://proceedings.mlr.press/v139/wen21d.html
- VeriGUI, ACL 2026: https://aclanthology.org/2026.acl-long.1335/
- GHD, preprint: https://arxiv.org/abs/2608.06065
- DAR, preprint: https://arxiv.org/abs/2610.24372
- TES, NeurIPS 2026 (chỉ đọc tóm tắt): https://neurips.cc/virtual/2026/poster/152618
- Phân tích lỗi Mind2Web, preprint: https://arxiv.org/abs/2509.14382
- LiteGUI, preprint: https://arxiv.org/abs/2605.07505
