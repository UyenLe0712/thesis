# Kịch bản: các thuật toán RL đã chạy và dự định chạy (25/11/2026)

Đi kèm `slides/THUAT_TOAN_RL_SO_VOI_GRPO_25_11.pptx`. Sinh tự động từ `slides/build/build_thuat_toan_rl.js`; sửa lời ở script, không sửa tay file này.

## Slide 1
- Việc giao ngày 1/11: so GRPO với các thuật toán RL khác.
- Deck này chỉ giới thiệu từng thuật toán: là gì, của bài nào, năm nào, khác GRPO chỗ nào. Không trình kết quả.

## Slide 2
- Vòng chung: đưa màn hình và tác vụ, mô hình viết vài câu, chấm SPICE từng câu, rồi tăng xác suất viết những câu điểm cao.
- Mỗi thuật toán trả lời khác nhau hai câu: so với mốc nào, và đẩy mạnh bao nhiêu.
- Thứ tự trình bày: GRPO làm mốc, rồi bốn nhóm đã chạy, cuối cùng là các thuật toán dự định chạy.
- "Dở" là đang chạy giữa chừng, chờ hạn mức máy 28/11. "Thử" là mới chạy thử 50 câu nhắc.

## Slide 3
- GRPO: Group Relative Policy Optimization, ra đời trong bài DeepSeekMath (2/2024), nổi tiếng sau DeepSeek-R1.
- Ý chính: so mỗi câu với trung bình nhóm câu của cùng màn hình, rồi chia cho độ lệch chuẩn nhóm.
- Không có mạng giá trị (critic) như PPO nên tiết kiệm bộ nhớ.
- Các lượt khác trong lưới giữ cùng điểm xuất phát, cùng câu nhắc, cùng thưởng; chỉ đổi thuật toán.

## Slide 4
- REINFORCE là thuật toán gradient chính sách đầu tiên: điểm cao thì tăng xác suất, điểm thấp thì giảm.
- Mốc b chỉ để giảm nhiễu. Ở đây b là trung bình trượt với hệ số 0,9.
- Điểm yếu: không biết độ khó từng màn hình. Đây chính là chỗ GRPO cải thiện.

## Slide 5
- SCST sinh ra cho chú thích ảnh: tối ưu thẳng CIDEr trên COCO.
- "Self-critical": mô hình tự phê bình bằng chính câu tham lam của nó.
- Gần với bài mình nhất về bài toán: sinh một câu ngắn từ ảnh, thưởng là độ đo văn bản.

## Slide 6
- Bài gốc lập luận rằng với LLM đã qua SFT, không cần PPO phức tạp; REINFORCE với mốc leave-one-out là đủ.
- So với GRPO: bỏ chia độ lệch chuẩn, và mốc loại trừ chính câu đang xét.
- RLOO = (8/7) × Dr.GRPO, nên hai thuật toán chỉ khác bước học hiệu dụng.

## Slide 7
- Actor: mô hình viết câu. Critic: mạng đoán điểm.
- Lợi thế = điểm thật − điểm đoán. Đoán tốt thì nhiễu giảm mạnh.
- Khó với LLM: critic phải học đoán điểm từ câu viết dở, dễ đoán sai lúc đầu.
- Mới chạy thử, chưa chạy đủ 500 lần cập nhật.

## Slide 8
- PPO là thuật toán RL phổ biến nhất khi tinh chỉnh LLM trước GRPO (InstructGPT, ChatGPT).
- Phép cắt giữ mỗi bước cập nhật nhỏ, ổn định hơn A2C.
- GAE: trộn nhiều bước để cân bằng giữa nhiễu (tin điểm thật) và thiên lệch (tin critic).
- GRPO giữ phép cắt của PPO nhưng bỏ critic.

## Slide 9
- "Dr." là Done Right: GRPO làm cho đúng.
- Thiên lệch độ khó: nhóm gần hoà được trọng số lớn bất thường.
- Thiên lệch độ dài: chủ yếu gây hại khi câu dài hàng nghìn token, như bài toán suy luận toán.
- Khác bài gốc: bài mình giữ phạt KL để công bằng với các lượt khác.

## Slide 10
- DAPO: Decoupled Clip and Dynamic sAmpling Policy Optimization.
- Bài gốc cộng dồn từng mẹo và đo trên AIME; lấy mẫu động cho mức tăng lớn nhất.
- Lấy mẫu động tốn thêm lượt sinh câu vì phải bù nhóm bị bỏ.
- Ở bài mình chỉ lấy mẫu động là thay đổi thật so với GRPO.

## Slide 11
- GSPO sinh ra từ vấn đề của nhóm Qwen khi train mô hình MoE: tỉ số theo token quá nhiễu.
- Ở bài mình mô hình 3B dày đặc, câu ngắn, nên lý do gốc gần như vắng mặt.
- μ là số lần dùng lại một lô câu đã sinh. Lưới mặc định μ = 1.
- Cần GRPO μ = 2 làm nhánh so sánh, nếu không thì không biết khác biệt do GSPO hay do μ = 2.

## Slide 12
- REINFORCE++ lập luận chuẩn hoá cục bộ theo từng câu nhắc bị thiên lệch, dùng thống kê cả lô thì ổn định hơn.
- Ý tưởng chỉ phát huy khi lô đủ lớn. Lô của mình nhỏ vì mỗi câu nhắc kèm một ảnh màn hình.
- Lô 64 nghĩa là ít lần cập nhật hơn (125 so với 500) trên cùng 1.000 câu nhắc.

## Slide 13
- DPO là cách học theo ưu tiên phổ biến nhất sau PPO, không cần mô hình thưởng hay critic.
- Bản gốc là ngoại tuyến (cặp có sẵn). Ở đây dùng bản trực tuyến cho công bằng với GRPO.
- Cái giá: chỉ dùng 2 trên 8 câu và chỉ dùng thứ tự, không dùng độ lớn điểm.

## Slide 14
- Ví dụ rút gọn còn 4 câu mỗi màn hình cho dễ nhìn.
- GRPO chia cho độ lệch chuẩn nên hai màn hình bị đẩy như nhau.
- Ba thuật toán chỉ trừ mốc giữ tỉ lệ thật giữa hai màn hình.
- Độ lệch chuẩn tính kiểu mẫu (chia n − 1), giống thư viện TRL. Cột REINFORCE++ giả định lô gồm đúng hai màn hình này.

## Slide 15
- MIXER: Mixed Incremental Cross-Entropy Reinforce. Một trong những bài đầu tiên dùng RL tối ưu thẳng độ đo văn bản (BLEU, ROUGE).
- Lý do muốn chạy: là tiền lệ kinh điển của việc tối ưu độ đo văn bản bằng RL.
- Chưa có mã; bản rút gọn sẽ bắt đầu từ S1 thay vì từ đầu.

## Slide 16
- MRT sinh ra cho dịch máy, tối ưu thẳng BLEU.
- "Rủi ro" là điểm mất đi kỳ vọng: 1 − thưởng, lấy trung bình theo phân phối Q trên tập mẫu.
- Gần GRPO ở chỗ đều dùng nhiều mẫu cho cùng một đầu vào; khác ở chỗ không có mốc, dùng chuẩn hoá xác suất.

## Slide 17
- Bảy thuật toán này đều chỉ thay hàm tính trọng số của từng câu, nên mã ngắn, đã qua kiểm trên CPU.
- RFT và CEM: chỉ học từ câu tốt, giống SFT trên chính câu của mô hình.
- AWR, RAML: trọng số mềm theo điểm. Xếp hạng: bỏ độ lớn điểm, giữ thứ tự.
- Chưa train lượt nào. Nguồn của các dòng này lấy từ ghi chú dự án, chưa đối chiếu lại venue.

## Slide 18
- Các thuật toán này cần viết mã mới, không chỉ đổi trọng số câu.
- DQN phổ biến nhất trong khảo sát tài liệu của dự án (41 bài), nhưng xa nhất với cách train LLM hiện nay.
- TRPO và PPO cùng ý tưởng giới hạn bước cập nhật; PPO đã chạy.
- Nguồn trong bảng lấy theo ghi chú dự án, chưa đối chiếu lại kỷ yếu.

## Slide 19
- Bảng gom lại: mỗi thuật toán khác GRPO ở mốc so sánh hoặc ở thang chia.
- Nhóm có critic (A2C, PPO) thay mốc bằng một mạng học được.
- DPO và MRT không có mốc theo nghĩa thông thường.
