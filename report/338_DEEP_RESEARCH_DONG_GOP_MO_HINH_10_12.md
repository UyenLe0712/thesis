# 338. Deep research: hướng đóng góp mô hình mới (10/12/2026)

Ghi lúc 21:40 ngày 10/12/2026 (giờ VN). Chưa chạy GPU nào cho các hướng dưới đây; mọi lượt GPU chờ user chốt.

## 0. Câu hỏi và nơi lưu

User lo phần đóng góp mô hình hiện tại (ck500 − S1 +1,55; ck500 − SFT tiếp +0,49 p=0,11) chưa đủ thuyết phục một hội đồng khó tính, và thầy thường cần **một thành phần mới có huấn luyện**. Câu hỏi của đợt tra: hướng nào vừa là thành phần mới, vừa có khả năng cho exec tốt, vừa chạy được trên Kaggle T4 trong khoảng 3 tháng.

| tệp | chứa gì |
|---|---|
| `research_notes/Hướng đóng góp mô hình mạnh nhất/listener_feedback.md` | người nghe / thực thi làm thưởng (Mao, Yu, Luo, Fried, Lazaridou, Dessì…), Goodhart và trôi ngôn ngữ, ba preprint 2026 gần nhất |
| `research_notes/Hướng đóng góp mô hình mạnh nhất/element_choice_components.md` | thành phần giúp chọn đúng phần tử ở tác tử GUI 2024–2026 (họ R1, mô hình thế giới, đầu attention, học tương phản) |
| `research_notes/Hướng đóng góp mô hình mạnh nhất/history_exposure_bias.md` | lệch do lịch sử tự sinh qua nhiều bước (scheduled sampling, DAgger, UI-S1…) và công thức cho dự án |
| `research_notes/Hướng đóng góp mô hình mạnh nhất/verifier_critic_consensus.md` | bộ kiểm, critic, chọn câu theo đồng thuận thực thi; **có phép đo offline trên C1** (§1) |
| `reports/Hướng đóng góp mô hình mạnh nhất.md` | báo cáo tổng hợp tiếng Việt do agent viết từ bốn tệp trên (đang viết lúc ghi file này) |

Ghi chú trong `research_notes/` viết bằng tiếng Anh, có nhãn [đo]/[suy]/[val], bài chỉ có trên arXiv gắn nhãn preprint. Số trích từ tài liệu là do agent đọc; trước khi đưa vào luận văn phải mở lại nguồn (luật CLAUDE.md).

## 1. Kết quả đo mới: chọn câu theo đồng thuận thực thi không hơn greedy [val]

- Dữ liệu: 249 bước chạm của C1 (greedy + 8 mẫu nhiệt độ 1,0), điểm UGround trỏ từng câu đã có sẵn trong `runs/c1/exec8/c1score/score_k*_raw.jsonl`. Không tốn GPU.
- Cách làm: gom các câu theo điểm trỏ (hai điểm cách nhau quá θ thì khác cụm, tuỳ chọn tách theo nhóm động từ), chọn câu thuộc cụm đông nhất, hoà thì lấy greedy. Người nghe dùng để bỏ phiếu là chính UGround, tức trường hợp **thuận lợi nhất** cho hướng này.
- Kết quả: exec 60,64 đến 64,26 tuỳ θ, so với greedy 63,45; số bước cứu xấp xỉ số bước phá, mọi McNemar chính xác p ≥ 0,23.
- Lý do: trong 39 bước greedy trượt mà có ít nhất một mẫu trúng, số mẫu trúng trên 8 phân bố {1: 11, 2: 12, 3: 10, 4: 2, 5: 1, 6: 1, 8: 2}; chỉ 4/39 bước có đa số mẫu trúng. Lỗi của mô hình dồn vào **cùng một phần tử sai**, ngược với điều kiện lỗi phân tán mà đồng thuận cần (MBR-EXEC, CodeT ở sinh mã).
- Hệ quả: câu đúng là thiểu số trong mẫu, chỉ tìm được khi có tín hiệu từ đích vàng lúc train (thưởng RL hoặc lọc mẫu), không tìm được bằng bỏ phiếu lúc suy luận.
- Script nằm trong scratchpad của phiên, **không được giữ**; cách làm ghi đủ trong `verifier_critic_consensus.md` để chạy lại.

## 2. Kết luận của bốn nhóm tra

### 2.1 Người nghe làm thưởng (listener / execution feedback)

- Train người nói với người nghe đóng băng, giữ số hạng câu chuẩn trong thưởng, thường tăng **+0,6 đến +3,5 điểm** trên người chấm hoặc người nghe ngoài so với nhánh thưởng câu chuẩn (Yu CVPR 2017; Luo 2018; Cho Findings NAACL 2022). Mức gần +10 chỉ có khi đặt trọng số người nghe rất lớn và mất điểm độ đo câu chuẩn; có trường hợp âm (Luo 2017 mất 10 điểm người chấm ở một tập; Lazaridou ACL 2020 mất 9 đến 16).
- Xếp hạng lại lúc suy luận bằng người nghe tăng mạnh hơn nhiều (Fried NAACL 2018: +12,4 đến +46,0 tỉ lệ người làm theo được), nhưng ở dự án này bỏ phiếu không nhìn đích đã đo ra ≈ 0 (§1).
- Goodhart và trôi ngôn ngữ có số rõ: Lazaridou ACL 2020, người nghe train chung tăng 0,77 → 0,94 trong khi người chấm giảm 0,78 → 0,71; Luo 2017 tự chấm 97,23% còn người chấm 66%. Cách giảm có bằng chứng: giữ số hạng câu chuẩn, người nghe lúc train khác người nghe lúc chấm, KL về SFT (giúp nhưng không đủ).
- Với dự án: UGround và UI-Venus cùng họ Qwen với người nghe tự thân ⇒ **Phi-4 là người nghe ngoài duy nhất**; mức tăng chỉ được tính nếu còn giữ dưới Phi-4.
- Ước lượng [suy]: +1 đến +3 exec so với ck500, cỡ MDE ~2,1 ⇒ phải qua cổng rẻ trước.
- Sửa venue so với đề bài giao: Lazaridou là **ACL 2020** (không phải ICLR); Cho (thưởng CLIP) là **Findings of NAACL 2022**.

### 2.2 Thành phần giúp chọn đúng phần tử (tác tử GUI 2024–2026)

- Họ R1 (UI-R1, GUI-R1, GUI-G1, InfiGUI-R1…) tăng nhờ **thưởng kiểm chứng được trên thao tác** và tập RL nhỏ, không nhờ phần suy luận. Mọi ablation có đối chứng tìm được đều cho thấy thêm phần suy nghĩ không giúp hoặc hại: GUI-Shift (bảng 3, AC-High EM) Qwen2.5-VL-7B 70,4 → 69,0, InternVL3-8B 58,2 → 50,3, thời gian train 9 h → 17 h; GUI-G1 (NeurIPS 2025) suy luận càng dài trỏ càng kém.
- RL sau SFT trên AC-High thường tăng ít: AgentCPM-GUI 8B −0,3 EM (AC-Low +7,1). Các mức +10 đến +20 hay được trích là so với base chưa fine-tune ⇒ ck500 − S1 = +1,55 nằm đúng dải tài liệu, dùng được để bảo vệ cỡ hiệu ứng.
- Mô hình thế giới: đoán thao tác từ cặp màn trước/sau có bằng chứng dương; đoán màn kế tiếp làm tín hiệu train thì trung tính hoặc âm.
- Các thành phần chống chọn sai phần tử ở phía trỏ (đầu attention kiểu GUI-Actor, học tương phản kiểu ConClick, tự phản tỉnh, curriculum) chuyển sang bài toán sinh câu thì gần như trùng hướng đã thử (PATA-C1, DCRP/GA-DPO/MIN-ONPOLICY, ECGR/TAGE, DAPO).
- Ứng viên duy nhất chưa có trong `HUONG_DA_THU.md`: **tác vụ phụ sinh câu từ cặp màn t và t+1** (đầu ra cùng dạng câu chính nên gradient rơi đúng vào token exec đọc). Kỳ vọng [suy] khoảng +1. Phải kiểm cache train AC có ảnh màn kế tiếp cho từng bước.
- AndroidControl-Curated cho thấy nhãn AC có mơ hồ (điểm ~60% lên ~75% sau khi sửa nhãn) ⇒ một phần lỗi "chọn sai phần tử" có thể do nhãn.

### 2.3 Lịch sử tự sinh (lệch qua nhiều bước)

- Khoảng hụt đã đo của dự án: exec rơi −4,15 (S1) và −4,21 (ck500) khi lịch sử là câu mô hình tự viết. Không tìm thấy bài nào báo khoảng hụt này trên AndroidControl ⇒ số đo hiếm.
- Tiền lệ: scheduled sampling (NIPS 2015), DAgger (AISTATS 2011), R2R (CVPR 2018: tác tử tự lấy mẫu khi train, thành công 27,1 → 38,6 môi trường đã thấy, 19,6 → 21,8 chưa thấy). GUI gần nhất là UI-S1 (preprint). Phản biện về độ lớn exposure bias: He et al. EMNLP 2021.
- Công thức đề xuất [suy]: trước hết chấm thêm với lịch sử rỗng / chỉ k bước cuối để tách phần mất thông tin với phần lệch; sau đó trộn lịch sử tự sinh với xác suất tăng dần 0 → 0,5, đích luôn là câu chuẩn bước hiện tại. Sinh lịch sử cho 1.000 câu nhắc ≈ 3,9 GPU-h.
- Bẫy lớn nhất: S1 đã thấy tập train nên lịch sử tự sinh trên train "sạch" hơn trên test ⇒ phải lấy mẫu có nhiệt độ hoặc sinh bằng điểm lưu sớm, kiểm tỉ lệ câu khác câu chuẩn trên train gần mức test.
- Kỳ vọng [suy]: dưới lịch sử tự sinh +1 đến +2; dưới lịch sử chuẩn (số tiêu đề) 0 đến −0,5. Phải nói trước rằng phần cải thiện được tuyên bố là dưới lịch sử tự sinh.

### 2.4 Bộ kiểm, critic, đồng thuận

- Đồng thuận thực thi: thất bại đã đo (§1). GUI-RC (AAAI) tăng Qwen2.5-VL-3B 80,11 → 82,63 trên ScreenSpot-v2 với K=64, nhưng UGround-7B +0,00; MBR-EXEC cần nhiệt độ thấp.
- Lọc mẫu bằng bộ kiểm rồi SFT (STaR NeurIPS 2022, ReST^EM TMLR) xấp xỉ RL với cùng bộ kiểm. Khác RAFT đã dừng (lọc theo SPICE, −0,43) ở chỗ lọc theo "người nghe trỏ trúng đích vàng".
- Critic GUI học được đều cỡ 7B và cần nhiều nhãn (UI-Genie-RM NeurIPS 2025: 7B, ~517k nhãn) ⇒ không hợp 3B trên T4.

## 3. Ba preprint gần nhất (đã mở lại trang arXiv 10/12/2026)

| bài | làm gì | mượn được | khác dự án |
|---|---|---|---|
| **BiGrounder** (arXiv 2611.07765, 5/11/2026, preprint; Shi, Fu, … Lei) | cho sẵn toạ độ đích, cùng một policy viết câu rồi tự trỏ lại K=4 lần; thưởng = BERTScore nếu ≥ 0,85 **và** có ít nhất một lần trỏ trúng, ngược lại 0; G=4; Qwen3-VL-4B (có Qwen2.5-VL-3B/7B). Mục đích là trỏ giỏi hơn: trung bình 5 benchmark 65,2 → 72,8 | dạng **cổng**: SPICE × [người nghe trúng]; gộp "trúng ít nhất 1/K" | đích **cho sẵn**, không có bước chọn phần tử; người nghe là chính policy đang train |
| **ReferClearly** (arXiv 2612.05643, 3/12/2026; tác giả ghi **sẽ đăng VISAPP 2027**; Piater, Barz, Freytag, Sprick, Denzler) | sinh biểu thức chỉ đối tượng cho ảnh chuyên ngành, GRPO G=8, thưởng IoU của mô hình phân đoạn DIT **train cùng**; chấm thêm bằng LISA (giữ ngoài) vẫn tăng nhưng ít hơn; Qwen2.5-VL-3B LoRA r=4, 4.000 bước ≈ 12 h một A100, 5 hạt | cách báo: điểm dưới người nghe train và người nghe ngoài cạnh nhau, kèm khoảng chênh; đo tỉ lệ câu thay tên bằng vị trí tuyệt đối | không phải GUI; người nghe không đóng băng |
| **Generalized CycleGRPO** (arXiv 2610.29552, 21/10/2026, preprint; Zhang, Wang, Lin, Zhang, Tan, Li, Tao) | mô tả vùng rồi chính mô hình định vị lại K lần; thưởng = độ chồng lấp trung bình, **không dùng câu chuẩn**; ảnh, video. GroundingSuite 57,5 → 68,2, nhưng QVHighlights R1@0,3 77,6 → 75,4. Bài nói có bản trước ở ECCV (chưa tra) | **thưởng mềm** = trung bình qua K lần trỏ, giảm nhóm GRPO bị hoà | bỏ câu chuẩn; không GUI |

- ⚠️ Số ablation của BiGrounder (forward-only 70,9; bỏ cổng 70,1) và phép kiểm tay 300 câu (27 câu sai; BERTScore loại 5/27, giám khảo LLM 20/27, cổng trỏ lại 25/27) chỉ đọc qua bản tóm tắt trang, chưa đọc nguyên văn ⇒ **mở PDF trước khi trích**.
- Cách phát biểu tính mới [suy]: thưởng người nghe cho REG đã có (Mao 2016, Yu 2017, Luo 2017/2018); thưởng trỏ lại cho mô tả GUI có ở công trình đồng thời (BiGrounder). Dự án khác ở ba điểm: (1) mô hình phải **tự chọn phần tử** (không có đích trong đầu vào); (2) người nghe **đóng băng và tách khỏi policy**; (3) chấm bằng bộ trỏ ngoài, có bộ khác họ (Phi-4). Cấm nhận "đầu tiên" về thưởng trỏ lại hay người nghe tự thân.

## 4. Xếp hạng tạm và bước tiếp (chờ user)

| hạng | hướng | vì sao | rủi ro chính |
|---|---|---|---|
| 1 | **Thưởng người nghe tự thân từ S1** (Qwen2.5-VL-3B gốc tắt adapter, đóng băng); hoặc bản lọc mẫu theo người nghe rồi SFT | đánh đúng lỗi chọn sai phần tử; câu đúng có trong mẫu (≥1/9 trúng 79,12 vs greedy 63,45 [val]) mà thưởng chữ không bắt được | Goodhart cùng họ Qwen, trôi câu, người nghe 3B gốc có thể trỏ kém |
| 2 | Huấn luyện với lịch sử tự sinh | khoảng hụt đo được −4,2; khớp bài toán sinh trọn hướng dẫn | không tăng exec tiêu đề |
| 3 | Tác vụ phụ sinh câu từ cặp màn t, t+1 | chưa thử, đầu ra cùng dạng câu | kỳ vọng nhỏ (~+1), cần ảnh màn sau |

Thiết kế thưởng gộp cho hạng 1 [suy]: bước chạm R = SPICE × (λ + (1−λ)·s̄), s̄ = tỉ lệ trúng trung bình qua K lần trỏ của người nghe (cùng tiêu chí exec); bước không chạm giữ như SPICE-MATCH; λ chọn sau khi đo trần người nghe.

**Cổng rẻ trước khi train** (Kaggle T4 ~1 h [suy], dùng 9 câu × 249 bước C1 có sẵn):
1. Trần người nghe: Qwen2.5-VL-3B gốc trỏ trên câu chuẩn được bao nhiêu (số ScreenSpot công bố cho bản 3B mâu thuẫn: 55,5 / 61,87 / 80,9 ⇒ phải đo).
2. Chọn 1/9 câu theo người nghe (có đích vàng), chấm bằng UGround **và** Phi-4; so oracle SPICE 68,67 và CIDEr-D 73,09.
3. Trên các cặp câu trúng/trượt, người nghe xếp đúng bao nhiêu (SPICE 51,6%, hoà 33,8%).
Ngưỡng ghi trước: hơn 73,09 dưới UGround và vẫn hơn dưới Phi-4 thì train; dưới 68,67 thì bỏ. Số [val], chỉ để quyết.

**Báo cáo tổng hợp (`reports/Hướng đóng góp mô hình mạnh nhất.md`, xong 10/12 tối) chốt thứ tự cụ thể hơn:**
- Hạng 1 làm theo thứ tự: **lặp chuyên gia từ S1** trước (≈5 nghìn bước chạm × 8 mẫu, giữ mẫu người nghe trỏ trúng đích vàng ∧ đúng loại ∧ sàn văn bản, chạy kèm nhánh lọc theo SPICE để so), rồi mới tới GRPO có cổng người nghe. Kỳ vọng [suy] từ ngang ck500 đến ~+1,5 trên ck500; không nguồn nào đỡ được ≥ +2.
- Năm cổng: L0 (người nghe trên C1, đi tiếp khi cứu ≥ ~20/39 bước và hơn chọn theo SPICE cả dưới Phi-4) · H0 (chẩn đoán lịch sử rỗng / k bước cuối) · L1 (lặp chuyên gia, chấm DEV-v3) · H1 (lịch sử tự sinh + GRPO) · L2 (GRPO có cổng, chỉ khi L1 dương). Lịch 12 tuần [suy].
- ⚠️ **Cần user quyết:** hạng 1 đảo nguyên tắc "không có bộ trỏ trong thưởng" ở `HUONG_DA_THU.md` §0. Lý do được phép đổi là người nghe nằm ngoài nhóm dụng cụ chấm (không phải UGround, UI-Venus, Phi-4); vẫn phải khai người nghe Qwen2.5-VL-3B gốc là cùng họ Qwen với UGround.
- Báo cáo ghi ReferClearly là preprint; đã sửa tay thành "tác giả ghi sẽ đăng VISAPP 2027" (10/12).

**Không nên đề xuất** (bằng chứng âm từ đợt tra): GRPO suy nghĩ rồi mới sinh câu; mục tiêu phụ đoán màn kế tiếp; chọn câu theo đồng thuận lúc suy luận (§1); critic học được cỡ 7B.

**Cập nhật 11/12 — cổng L0 ĐẠT** [val] (`report/ACTION_L0_NGUOI_NGHE_10_12_2026.md` §5): chọn câu theo người nghe
Qwen2.5-VL-3B gốc 72,69 vs oracle SPICE 68,67 (+4,02 [+0,85; +7,26]), giữ dưới Phi-4 (54,22 vs 50,20), ngang oracle
CIDEr-D 73,09 (chưa tới mức MẠNH); cứu 24/39, cặp xếp ngược 0,6% (SPICE 14,6%). Việc kế: L1.

## 5. Còn mở

- Chưa đọc nguyên văn: phần cuối BiGrounder, bảng của CoGen (EMNLP 2024), bản ECCV của CycleGRPO.
- Venue chưa kiểm: InfiGUI-R1, GUI-R1, SE-GUI, GUI-G², BTL-UI, UBARv2, OS-Genesis (agent ghi ACL 2025), Havrilla 2024 (ICML chính hay workshop), Lu et al. SIL (ICML 2020 theo đề bài, arXiv không ghi).
- Chi phí người nghe trong vòng GRPO trên T4 chưa đo (agent ước +30–60% thời gian mỗi bước; tôi ước +10–20%; phải đo bằng probe).
