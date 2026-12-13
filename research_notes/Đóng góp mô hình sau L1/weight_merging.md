# Trộn trọng số (model soups, rewarded soups, task arithmetic, TIES/DARE, gộp LoRA) cho lưới RL cùng khởi tạo S1

Ghi chú tra cứu 12/12/2026. Nhãn: **[đo]** = số đo được, có nguồn (bài báo hoặc tệp trong kho); **[suy]** = suy luận của người tra,
chưa đo. Preprint ghi rõ "preprint". Không chạy GPU, không sửa tệp dự án (chỉ đọc `report/HUONG_DA_THU.md`,
`harness/grpo_luoi.py`, `harness/grpo_spice.py`).

**Đối chiếu với danh sách hướng đã thử (bắt buộc theo CLAUDE.md):**
- `HUONG_DA_THU.md` §2b đã có *"Nội suy trọng số MIN↔GRPO (V2), soup ba adapter (V3)"*: V2 đơn điệu, argmax = đầu mút GRPO
  nên không chấm test; V3 bỏ, không chạy; lý do là hai adapter quá gần nhau (lora_B lệch 6,87%). Cột "muốn thử lại phải" để trống.
- §0 đã có *"Gộp nhiều mô hình ở đầu ra / chọn câu tốt nhất lúc suy luận"*: oracle 8 nhánh 72,8, mọi bộ chọn không-oracle ≤ 60,45.
- §2f có *"Chọn câu theo đồng thuận thực thi"* [val]: 60,64–64,26 so với greedy 63,45; chỉ 4/39 bước cứu được có đa số mẫu trúng.
- Điểm khác cụ thể của đề xuất lần này: (1) các thành viên khác nhau về **thưởng và thuật toán**, không phải hai nấc cùng dòng
  MIN/GRPO-`<point>`; (2) số thành viên k = 3 đến 20 thay vì 2 đến 3; (3) cùng điểm xuất phát S1, cùng 1.000 câu nhắc. Điểm khác (1)
  **phải kiểm bằng số** ở cổng G0 (độ tương đồng của ΔW). Nếu các thành viên gần nhau như MIN↔GRPO thì lý do dừng cũ áp lại nguyên vẹn.

---

## Câu 1. Bằng chứng bình duyệt về soup các bản fine-tune chung khởi tạo: mức tăng, điều kiện, ca thất bại, riêng tác vụ sinh

### Takeaway
Soup chỉ hoạt động khi các thành viên cùng khởi tạo tiền huấn luyện và nằm cùng "lưu vực" (linear mode connectivity). Trên phân
loại ảnh, greedy soup hơn thành viên tốt nhất **+0,2 đến +0,65 điểm**; trên GLUE, mức hơn là **+0,0 đến +0,8**. Uniform soup có thể thua thành viên tốt nhất.
Trên tác vụ sinh có RL (rewarded soups, gồm cả chú thích ảnh với thưởng BLEU/ROUGE/METEOR), bằng chứng chủ yếu cho thấy nội suy
**vẽ ra một biên Pareto giữa các thưởng**. Chưa có bằng chứng rằng nội suy thắng hẳn thành viên tốt nhất trên một độ đo đánh giá độc lập.

### Cited Findings
- **Model soups (Wortsman et al., ICML 2022)** [đo]. CLIP ViT-B/32 trên ImageNet top-1: thành viên tốt nhất 80,38 · uniform soup
  **79,97** (thua) · greedy soup **81,03** · ensemble đầu ra 81,19. Trung bình trên các tập lệch phân phối: 47,83 · 51,45 · 50,75 · 50,77 —
  [arXiv HTML, Bảng 3](https://arxiv.org/html/2203.05482v3); venue ICML 2022 ghi ở trường Comments của [arXiv 2203.05482](https://arxiv.org/abs/2203.05482).
- Model soups, ViT-G/14 [đo]: thành viên tốt nhất trên held-out val 90,72, greedy soup **90,94** (+0,22); lệch phân phối 84,38 → 85,02
  (+0,64). Hàng "best model in hyperparam search" 90,78 trong Bảng 1 là oracle chọn bằng dữ liệu test, không phải mốc so công bằng — [arXiv HTML](https://arxiv.org/html/2203.05482v3).
- Model soups trên GLUE (tập validation) [đo]. Greedy soup − thành viên tốt nhất: BERT MRPC +0,0 · RTE +0,7 · CoLA +0,0 · SST-2 +0,5;
  T5 MRPC +0,6 · RTE +0,8 · CoLA +0,4 · SST-2 +0,1. Tác giả viết rằng mức cải thiện *"not as pronounced as in image classification"* —
  [arXiv HTML, Bảng 5](https://arxiv.org/html/2203.05482v3).
- Ca thất bại của model soups [đo/định tính]. Uniform soup chỉ tốt *"when all individual models achieve high accuracy"*. Rào cản lỗi trên đường nội suy xuất hiện
  chủ yếu *"when fine-tuning with high learning rates"*; mô hình lr cao *"are far in weight space from the initial model and are often
  rejected when forming greedy soups"*. Với lr cao, *"ensemble performance exceeds soup performance"*. Lợi thế của nội suy tương
  quan với **góc** giữa hai nghiệm — [arXiv HTML §3.2–3.3](https://arxiv.org/html/2203.05482v3).
- **Rewarded soups (Ramé et al., NeurIPS 2023)**, Main Track, Advances in NeurIPS 36. Mỗi thưởng proxy được fine-tune riêng một bản từ cùng
  khởi tạo, sau đó nội suy tuyến tính trọng số; *"the weights remain linearly connected when fine-tuned on diverse rewards from a shared
  pre-trained initialization"* — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/e12a3b98b67e8395f639fde4c2b03168-Abstract.html).
- Rewarded soups, chú thích ảnh (§3.2, Phụ lục E). Mô hình là ExpansionNetv2 (bộ mã hoá Swin) trên COCO, khởi tạo từ bản đã tối ưu CIDEr,
  RL theo biến thể REINFORCE/self-critical, thưởng BLEU1, BLEU4, ROUGE, METEOR. Chú thích Hình 4 liệt kê thêm CIDEr nên tập thưởng
  chính xác **không nhất quán trong bài**. Kết quả [đo]: chỉ tối ưu BLEU1 thì *"sacrifices some points on ROUGE or BLEU4"*; nội suy
  θ1–θ2 *"uncovers a convex set of solutions"*, hypervolume RS 0,140 = MORL 0,140. Trung bình đều 5 trọng số (λ = 1/5) cải thiện so
  với khởi tạo và SOTA trước đó trên mọi độ đo **trừ CIDEr**. Ensemble dự đoán tốt hơn nhưng tác giả nói *"cannot be fairly compared
  as its inference cost is doubled"* — [ar5iv 2306.04488](https://ar5iv.labs.arxiv.org/html/2306.04488).
- Rewarded soups, RLHF trên LLaMA-7b (Alpaca SFT), PPO qua trl **với LoRA**, mỗi tác vụ 2 mô hình thưởng [đo]. Hypervolume (thấp hơn là
  tốt hơn): tóm tắt tin tức RS 0,367 so với MORL 0,340 (MORL tốt hơn); Reddit TL;DR RS 1,176 so với MORL 1,186 (RS tốt hơn) —
  [ar5iv](https://ar5iv.labs.arxiv.org/html/2306.04488). Bài phát biểu giả thuyết làm việc
  R_k(Σλ_iθ_i) ≥ Σλ_i R_k(θ_i). Bài viết *"LMC does not hold when training from scratch"*, chỉ có bảo đảm lý thuyết cho thưởng bậc hai, và
  thừa nhận ở locomotion MORL *"slightly surpasses RS's front"* — [ar5iv](https://ar5iv.labs.arxiv.org/html/2306.04488).
- **WARP (Ramé et al., 2024) — preprint, không tìm thấy venue** [đo trong preprint]. Gemma 7B, ba lần trộn: neo KL bằng EMA, **SLERP**
  các task vector của nhiều chính sách RL độc lập, LITI nội suy về phía khởi tạo. Task vector của các chính sách gần như trực giao
  (~90°) nên trung bình tuyến tính (LERP) **làm co chuẩn**; SLERP giữ chuẩn và *"reaching higher rewards than the base models"*. Trộn tới
  M = 5 chính sách cho biên reward–KL cao hơn từng lượt RL đơn lẻ — [arXiv 2406.16768](https://arxiv.org/html/2406.16768v1).
- **WARM (Ramé et al., ICML 2024, PMLR v235)**: trung bình trọng số của **mô hình thưởng**, không phải của chính sách — [PMLR](https://proceedings.mlr.press/v235/rame24a.html).
  Ngoài phạm vi trực tiếp vì thưởng của dự án là SPICE tính bằng luật, không phải mô hình thưởng học được.
- **DiWA (Ramé et al., NeurIPS 2022)**: trung bình trọng số từ **nhiều lượt độc lập** (đa dạng hơn các điểm dọc một lượt). Bài phân rã lỗi
  thành bias–variance–covariance–locality; averaging lợi nhiều khi phương sai trội. Bài cũng nối WA với ensemble hàm — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2022/hash/46108d807b50ad4144eb353b5d0e8851-Abstract.html).
- **Task arithmetic (Ilharco et al., ICLR 2023)**: task vector = trọng số sau fine-tune − trọng số tiền huấn luyện; cộng nhiều task vector để có nhiều năng lực,
  không tốn thêm chi phí suy luận — [ICLR 2023 poster](https://www.iclr.cc/virtual/2023/poster/12254), [arXiv 2212.04089](https://arxiv.org/abs/2212.04089).
- **Fisher merging (Matena & Raffel, NeurIPS 2022)**: trung bình có trọng số bằng đường chéo Fisher; trung bình thường là trường hợp đặc
  biệt "isotropic merging" — [NeurIPS proceedings](https://papers.neurips.cc/paper_files/paper/2022/hash/70c26937fbf3d4600b69a129031b66ec-Abstract-Conference.html).
- **TIES-Merging (Yadav et al., NeurIPS 2023)**: cắt giá trị nhỏ, bầu dấu, chỉ trung bình phần cùng dấu. Mức hơn task arithmetic và
  averaging là ~+2,3 (NLP) và +1,7 (thị giác) trong bối cảnh **gộp đa tác vụ**; lợi thế tăng theo số tác vụ — [NeurIPS poster](https://neurips.cc/virtual/2023/poster/69979),
  [ar5iv](https://ar5iv.labs.arxiv.org/html/2306.01708).
- **DARE (Yu et al., ICML 2024)**: bỏ ngẫu nhiên tỉ lệ p tham số delta rồi nhân 1/(1−p); bỏ 30–40% mà không nhân lại thì kết quả
  kém đi rõ — [ICML 2024 poster](https://icml.cc/virtual/2024/poster/33453), [arXiv 2311.03099](https://arxiv.org/abs/2311.03099).
- **RL cập nhật một mạng con nhỏ (Mukherjee et al., NeurIPS 2025)**: fine-tune RL **toàn bộ tham số** chỉ đổi 5–30% tham số. Mạng con
  từ các hạt, dữ liệu và **thuật toán RL khác nhau** (7 thuật toán gồm PPO, GRPO, DPO) chồng lấn nhiều hơn ngẫu nhiên. Cập nhật gần
  như luôn đủ hạng — [NeurIPS 2025 poster](https://neurips.cc/virtual/2025/poster/120324), [arXiv 2505.11711](https://arxiv.org/abs/2505.11711).

### Inferences
- [suy] Các điều kiện thuận lợi đều có: cùng khởi tạo S1, cùng 1.000 câu nhắc, KL nhỏ ở đa số lượt. Điều kiện bất lợi: vài
  thành viên trôi xa (chrF KL max 0,923; GRPO μ=2 0,592; SAPO 0,609; BERTScore 0,496). Model soups ghi nhận đúng dạng này: mô hình xa
  khởi tạo hay bị loại khỏi greedy soup. Vậy uniform soup gồm cả chrF/SAPO có rủi ro rơi khỏi lưu vực chung.
- [suy] Tiền lệ gần nhất với dự án là phần chú thích ảnh của rewarded soups: chính sách SCST với thưởng là các độ đo COCO, trộn trọng số.
  Ở đó kết quả là **biên đánh đổi giữa các độ đo văn bản**, không phải một mô hình thắng mọi thành viên trên mọi thứ. Uniform soup còn thua khởi tạo ở CIDEr.
- [suy] Các mức tăng bình duyệt trên tác vụ một-nhiệm-vụ (+0,2 đến +0,8 điểm) đều **dưới MDE ghép cặp ~2,1** của dự án. TIES/DARE sinh ra
  cho gộp **đa tác vụ** (xung đột dấu giữa các tác vụ khác nhau). Lưới RL của dự án là cùng một tác vụ, nên tiền đề của TIES/DARE yếu.

### Gaps
- Chưa đọc được phần sau (ký tự > 100.000) của rewarded soups. Không xác nhận được (a) tập thưởng chú thích ảnh chính xác; (b) câu
  "for evaluation rewards not linearly expressible over training rewards, RS consistently improves the endpoints" có đúng nguyên văn không
  (đến từ bản tóm tắt của công cụ tải trang). Phải mở PDF trước khi trích.
- Rewarded soups không nói rõ nội suy LoRA trên LLaMA làm theo cách nào (trộn A, B riêng hay trộn ΔW).
- Không tìm thấy bài bình duyệt nào trộn các chính sách được train bằng **thuật toán RL khác nhau** (PPO + DPO + GRPO…) rồi chấm trên một
  độ đo hành vi độc lập. WARP trộn các lượt cùng thuật toán; rewarded soups trộn cùng thuật toán, khác thưởng.

---

## Câu 2. Gộp adapter LoRA: toán đúng, LoraHub/LoRA Soups/KnOTS, bẫy riêng của QLoRA/4-bit

### Takeaway
Đơn vị đúng để trộn là **ΔW_i = (α/r)·B_i·A_i** (hoặc ghép nối theo hạng, cho đúng tổng ΔW). Trung bình A với A, B với B là xấp xỉ thô
có số hạng chéo, PEFT cũng gọi `linear` là "very rough approximation". LoRA của các tác vụ khác nhau thẳng hàng kém hơn bản fine-tune toàn
phần (KnOTS, ICLR 2025). Bẫy 4-bit: không trộn vào trọng số 4-bit (bị lượng tử hoá lại). Phải trộn ΔW ở fp32 rồi cộng vào `s1_merged` fp16,
đúng như cách các thành viên đang được chấm.

### Cited Findings
- Tài liệu PEFT, docstring `add_weighted_adapter`: các kiểu `svd, linear, cat, ties, ties_svd, dare_ties, dare_linear, …`; *"When using
  the `cat` combination_type, the rank of the resulting adapter is equal to the sum of all adapters ranks"*; *"`cat` and `svd` are precise
  methods … `linear` is efficient but a very rough approximation and should be avoided"* — [PEFT lora/model.py](https://github.com/huggingface/peft/blob/main/src/peft/tuners/lora/model.py) (tra qua Context7).
- PEFT: kiểu `svd` không hỗ trợ fp16/bf16. Trên mô hình lượng tử hoá, *"merging re-quantizes the base weight, and repeated merge and unmerge
  cycles can accumulate rounding error"* — [PEFT lora.md](https://github.com/huggingface/peft/blob/main/docs/source/package_reference/lora.md).
- **KnOTS (Stoica et al., ICLR 2025)**: *"the weights of LoRA finetuned models showcase a lower degree of alignment compared to their
  fully-finetuned counterparts"*. KnOTS xếp chồng ΔW các LoRA, SVD chung, rồi trộn trên không gian đã căn; cải thiện gộp LoRA tới 4,3% —
  [ICLR 2025 poster](https://iclr.cc/virtual/2025/poster/30908), [arXiv 2410.19735](https://arxiv.org/abs/2410.19735).
- **LoraHub (Huang et al., COLM 2024)**. Venue lấy từ comment arXiv v3 "COLM 2024" và trang của Sea AI Lab; **chưa thấy trang kỷ yếu COLM**.
  Bài trộn tuyến tính nhiều LoRA với hệ số tìm bằng tìm kiếm không gradient trên vài ví dụ. Trên BBH, LoraHub không vượt in-context
  learning nhưng tốn ít token hơn — [arXiv 2307.13269](https://arxiv.org/abs/2307.13269), [Sea AI Lab](https://sail.sea.com/research/publications/36).
- **LoRA Soups (Prabhakar et al., COLING 2025 Industry Track)**: CAT là trung bình có trọng số các LoRA, hệ số học theo từng lớp từ rất ít
  ví dụ. Trên bài toán đố toán, CAT hơn gộp mô hình 43% và hơn trộn dữ liệu 12% (trung bình). Bài chỉ xét ghép **2 kỹ năng** —
  [ACL Anthology](https://aclanthology.org/2025.coling-industry.55).
- Kho dự án [đo từ mã]: `harness/grpo_luoi.py` tạo LoRA mới cho RL với **cùng r, lora_alpha, target_modules của S1**, chặn tháp thị giác
  học (`SystemExit` nếu có tham số `visual`), nạp `--merged` mặc định `/kaggle/working/s1_merged`. `harness/grpo_spice.py::nap` nạp
  `s1_merged` dạng **4-bit NF4 khi `a.q4` bật**; `q4` mặc định bật, tắt bằng `--no-q4`. Chưa kiểm từng lượt trong lưới đã dùng cờ nào
  (SPICE-MATCH ghi là L4 fp16).
- Kho dự án [đo, CLAUDE.md]: *"Trộn LoRA: trộn thẳng A với A, B với B là sai (ΔW là tích) ⇒ ghép nối theo hạng; kiểm hai đầu mút trên câu."*

### Inferences
- [suy] Viết toán. Với k adapter cùng nền `s1_merged` và trọng số w_i: ΔW_soup = Σ w_i·(α/r)·B_i A_i. Ghép nối `B_cat = [w_1 B_1 … w_k B_k]`,
  `A_cat = [A_1; …; A_k]` cho **đúng** ΔW_soup (hạng k·r). Trung bình A, B riêng cho (ΣB_i/k)(ΣA_j/k) = (1/k²)Σ_iΣ_j B_i A_j, kéo theo
  k² − k số hạng chéo B_i A_j vô nghĩa.
- [suy] Có hai cách triển khai tương đương về toán: (a) `combination_type="cat"` trong PEFT (hạng k·r, sinh câu chậm hơn đôi chút);
  (b) tính ΔW_soup ở fp32 rồi cộng thẳng vào trọng số fp16 của `s1_merged` (chi phí suy luận như một mô hình). Không dùng `svd` cắt về
  hạng r nếu muốn chính xác. Không dùng `linear`.
- [suy] Bẫy 4-bit. Các thành viên RL (mặc định) được train trên `s1_merged` 4-bit nhưng chấm trên `s1_merged` fp16. Lệch này **giống nhau
  cho mọi thành viên và cho soup** nếu soup được cộng vào cùng bản fp16, nên phép so vẫn công bằng. Bẫy thật là trộn hoặc gộp vào
  trọng số 4-bit (PEFT: lượng tử hoá lại, sai số làm tròn).
- [suy] Một điểm có thể làm việc trộn LoRA dễ hơn trường hợp của KnOTS: mọi lượt dùng cùng hạt 101. Nếu hạt được đặt **trước**
  `get_peft_model` thì A khởi tạo giống hệt nhau giữa các lượt, các LoRA xuất phát trong cùng không gian con. Theo `grpo_luoi.py`, hạt được
  truyền vào `GRPOConfig(seed=…)`, tức **sau** khi tạo LoRA; chưa thấy chỗ đặt hạt trước đó (chưa kiểm `GS.nap` đầy đủ). Cổng G0 kiểm được
  việc này rẻ (cosine giữa các A_i).
- [suy] SA-SPICE-v3 (61,21) và SPICE-MATCH (60,88) đi từ SFT-cont, không phải từ S1. Muốn cho vào cùng soup thì phải biểu diễn mọi thành
  viên bằng ΔW tương đối với **cùng** `s1_merged` (ΔW_SFT-cont + ΔW_SA). Cách an toàn hơn là để hai nhánh này ngoài soup đầu tiên.

### Gaps
- Chưa kiểm cờ `q4` thực tế của từng lượt trong lưới (B5 dùng `grpo_moi_b1.py`/`grpo_moi_b5.py`, chưa đọc). Chưa kiểm adapter của các lượt có
  cùng `target_modules`/r hay không. Nếu khác, chỗ thiếu tính ΔW = 0, toán vẫn đúng nhưng cần biết.
- Không tìm thấy bài bình duyệt nào đo riêng ảnh hưởng của QLoRA (train trên nền 4-bit) lên chất lượng soup.

---

## Câu 3. Độ lớn kỳ vọng khi các thành viên ngang nhau trong ~1 điểm và oracle từng bước cao hơn ~12 điểm; soup so với ensemble đầu ra và thành viên tốt nhất

### Takeaway
Tài liệu cho thấy soup ≈ ensemble đầu ra ≈ thành viên tốt nhất + vài phần mười điểm. Oracle 72,8 **không phải** trần soup đạt được: soup
hành xử như một dạng đồng thuận mềm. Số đồng thuận của chính dự án cho thấy lỗi dồn vào cùng phần tử sai. Kỳ vọng hợp lý cho soup − ck500
trên test nằm khoảng **−1 đến +1 điểm** [suy], dưới MDE 2,1.

### Cited Findings
- Model soups, ViT-B/32 [đo]: greedy soup − tốt nhất **+0,65**; ensemble − tốt nhất **+0,81**; uniform soup − tốt nhất **−0,41**. ViT-G:
  greedy soup − tốt nhất trên held-out **+0,22**. GLUE: **+0,0 đến +0,8** — [arXiv HTML](https://arxiv.org/html/2203.05482v3).
- Rewarded soups, chú thích ảnh: ensemble dự đoán tốt hơn soup nhưng tốn gấp đôi khi suy luận — [ar5iv](https://ar5iv.labs.arxiv.org/html/2306.04488).
- DiWA: WA được nối với ensemble hàm. Lợi ích đến từ đa dạng và giảm phương sai, rõ nhất khi phân phối lệch lúc test — [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/46108d807b50ad4144eb353b5d0e8851-Abstract.html).
- WARP (preprint): task vector của các chính sách RL độc lập gần trực giao (~90°); LERP làm co chuẩn — [arXiv 2406.16768](https://arxiv.org/html/2406.16768v1).
- Dự án [đo, `HUONG_DA_THU.md`]: oracle 8 nhánh 72,8; mọi bộ chọn không-oracle ≤ 60,45 (MBR thua S1). Đồng thuận thực thi [val]:
  60,64–64,26 so với greedy 63,45, cứu ≈ phá; **chỉ 4/39 bước cứu được có đa số mẫu trúng ⇒ lỗi dồn vào cùng phần tử sai**.
- Dự án [đo]: hai lượt cùng công thức lệch 0,72–0,92; A/A GRPO+SPICE 59,74 so với ck500 60,65. Phần tái lập được là sửa loại thao tác
  (+20…+32 bước); "đổi đúng phần tử +41" chỉ có ở một lượt (ck500).

### Inferences
- [suy] Soup của k task vector gần trực giao co về phía S1. Nếu chuẩn bằng nhau và cosine đôi một là c, chuẩn của trung bình đều là
  n·√((1+(k−1)c)/k). Với c = 0: k = 3 còn 0,58n, k = 5 còn 0,45n. Với c = 0,5, k = 3: 0,82n. Phần **chung** giữa các thành viên giữ nguyên,
  phần **riêng** của từng lượt bị chia cho k. Ở dự án, phần chung dễ là phần tái lập được (sửa loại thao tác, S1 → ~60), phần riêng có
  "đổi đúng phần tử +41" của ck500. Vì vậy uniform soup dễ **hạ ck500 về mức trung bình nhóm (~60,0–60,3)** hơn là vượt nó. WARP dùng
  SLERP hoặc tăng hệ số chính vì lý do co chuẩn này.
- [suy] Theo DiWA và model soups, trộn trọng số xấp xỉ ensemble logit theo từng token (khi các thành viên gần nhau). Ensemble logit với giải mã
  greedy chọn token được đa số "đồng ý mềm", tức gần với đồng thuận. Đồng thuận thực thi của dự án đã cho ≈ greedy và chỉ 4/39 bước cứu
  được có đa số đúng, nên phần "đa dạng" làm oracle lên 72,8 gần như **không** chuyển thành lợi ích của soup.
- [suy] Có hiệu ứng "lời nguyền người thắng". ck500 là số cao nhất trong ~20 lượt mà khác biệt giữa các lượt cùng công thức đã là 0,7–0,9. Một
  phần của 60,65 có thể là may (A/A 59,74). Một soup đạt ~60,4 có thể phản ánh đúng mức thật của nhóm, nhưng vẫn sẽ trông như "thua ck500".
  Hội đồng phải được báo khung so này từ trước.
- [suy] Muốn soup **vượt ck500 có ý nghĩa** (≥ ~2,1) thì cần mức tăng gấp 3 đến 10 lần mức tăng điển hình trong tài liệu. Xác suất thấp.

### Gaps
- Không tìm thấy bài nào đo soup trên tác vụ sinh rồi chấm bằng một **người nghe/bộ trỏ độc lập** (exec). Mọi kết quả sinh đều dùng chính
  các độ đo văn bản hoặc mô hình thưởng.
- Chưa có số cosine thật giữa ΔW các thành viên của dự án. Đây là đại lượng quyết định kịch bản co chuẩn hay không (cổng G0).

---

## Câu 4. Giao thức chọn soup không quá khớp test; cần bao nhiêu lần chấm test đầy đủ

### Takeaway
Greedy soup gốc xếp và nhận thành viên theo **held-out val**. Ở dự án, val lạc quan và chỉ dùng để xếp hạng trong một họ. **Không
được** chọn top-k theo số test đã biết (rò test). Giao thức sạch nhất: khai báo trước một soup không cần chọn (uniform trên một họ định
nghĩa theo thiết kế, ví dụ trục thưởng GRPO) cộng tối đa một greedy soup theo DEV-v3, chấm test **1, tối đa 2 lần**, hiệu chỉnh Holm.

### Cited Findings
- Model soups, Recipe 1: *"sort the models in decreasing order of validation set accuracy"*, rồi *"only keeping the model in the soup
  if performance on a held out validation set"* tăng. Greedy soup *"can be no worse than the best individual model on the held-out
  validation set"* (đảm bảo chỉ trên val) — [arXiv HTML §2](https://arxiv.org/html/2203.05482v3).
- Model soups: bản "best model" trong Bảng 1 chọn trên chính test là oracle, không phải mốc công bằng — [arXiv HTML](https://arxiv.org/html/2203.05482v3).
- Dự án [đo, CLAUDE.md, `HUONG_DA_THU.md`]: val cao hơn test ~7,5 và phóng đại khoảng cách hai nhánh gần 40 lần; *"không bao giờ trích số
  val"*, val chỉ xếp hạng trong một họ. Chấm một ứng viên trên test đầy đủ tốn ~5–7 giờ GPU (đề bài); Kaggle 30 h GPU/tuần/tài khoản.
- Dự án [đo]: TAGE có τ chọn từ 11 câu val, val +4,02 nhưng test −0,43 so ck500, minh hoạ việc chọn trên val nhỏ không mang sang test.

### Inferences
- [suy] Danh sách thành viên đã có số test, nên mọi phép chọn "top-3 theo test" là rò. Có ba lựa chọn sạch, xếp từ sạch nhất:
  (1) **uniform soup trên một họ khai báo theo thiết kế**: 8 lượt GRPO khác thưởng (SPICE, ROUGE-L, chrF, BLEU-4, METEOR, CIDEr-D,
  BERTScore, SPIDEr), đây đúng là cấu hình "rewarded soup". Rủi ro là chrF/BERTScore trôi xa. (2) **greedy soup theo DEV-v3**,
  thứ tự theo exec DEV-v3 của từng thành viên. (3) bản (1) bỏ các thành viên có KL max > một ngưỡng **đặt trước** (ví dụ 0,3), một tiêu chí
  không dùng test.
- [suy] Độ phân giải của val (MDE ghép cặp tỉ lệ với 1/√n, quy từ ~2,1 ở 4.463 bước): 249 bước ≈ **8,9 điểm**; 600 bước ≈ 5,7; 1.000
  bước ≈ 4,4. Hai mô hình gần nhau thì bất đồng từng bước ít hơn nên MDE nhỏ hơn, nhưng vẫn không đủ để thấy +1. Kết luận: **cổng val
  chỉ bắt được hỏng nặng và cho thứ tự cộng thêm của greedy soup, không chứng minh được lợi ích**.
- [suy] Số lần chấm test: 1 ứng viên khai báo trước (~5–7 GPU-h). Nếu 2 (uniform + greedy) thì báo Holm cho hai phép so với ck500.
  Cần so thêm với S1, A/A, SFT tiếp, và trung bình các thành viên (không cần chạy lại, đã có tệp thô).

### Gaps
- Không rõ thành viên nào đã có số DEV-v3. Theo ghi chú, DEV-v3 có cho SFT-cont, SA, MATCH, AR+B; chưa thấy cho đa số lượt B5.
  Greedy soup cần exec DEV-v3 của **từng** thành viên, tốn thêm GPU.

---

## Câu 5. Soup có giảm hại bước không chạm (scroll) không

### Takeaway
Có tiền lệ bình duyệt: nội suy về phía khởi tạo/bản trước RL (WiSE-FT, CVPR 2022; Lin et al., EMNLP 2024) cho biên đánh đổi tốt
giữa năng lực mới và năng lực cũ. Số của dự án gợi ý hại scroll tỉ lệ với độ rời S1. Soup co chuẩn (Câu 3) nên **có thể** giảm hại scroll,
nhưng cùng lúc lấy bớt phần lợi ở bước chạm. Kỳ vọng là đánh đổi, không phải thắng cả hai.

### Cited Findings
- **WiSE-FT (Wortsman et al., CVPR 2022)**: nội suy trọng số zero-shot và fine-tuned. Tăng 4–6 điểm dưới lệch phân phối và +1,6 trên
  ImageNet (so với công trình trước); so fine-tune thường, +0,8 đến +3,3 trên bảy tập chuyển giao; không tốn thêm chi phí train hay suy luận —
  [arXiv 2109.01903](https://arxiv.org/abs/2109.01903).
- **Lin et al., "Mitigating the Alignment Tax of RLHF", EMNLP 2024 Main**: trung bình trọng số bản trước và sau RLHF cho biên Pareto
  alignment–forgetting mạnh nhất trong nhiều phương pháp đã thử. Bản mở rộng HMA trộn khác nhau theo từng phần (lớp). Thực nghiệm trên
  **OpenLLaMA-3B**, mở rộng sang Mistral-7B — [ACL Anthology](https://aclanthology.org/2024.emnlp-main.35).
- WARP (preprint): LITI nội suy về khởi tạo, *"recovers generalizable features from pre-training that might be lost during fine-tuning"*;
  hệ số η trượt dọc biên reward–KL — [arXiv 2406.16768](https://arxiv.org/html/2406.16768v1).
- Dự án [đo, `HUONG_DA_THU.md` §2h]: mọi nhánh sau S1 kém S1 ở bước không chạm (S1 85,97), kể cả SFT tiếp −1,48 (scroll −7,42). Lô 128
  (KL max < 0,005) ngang S1 ở bước không chạm, hơn ck500 +1,32*/+1,36*, nhưng scroll vẫn −2,12*/−2,52* và exec chạm chỉ 59,83/59,69:
  *"ít rời S1 thì ít hại"*.

### Inferences
- [suy] Dữ liệu lô 128 của dự án là một "điểm WiSE-FT tự nhiên": rời S1 ít thì giữ được không chạm nhưng mất lợi ở bước chạm (59,7–59,8
  so với 60,65). Vậy WiSE-FT(ck500, S1, α) nhiều khả năng chỉ trượt dọc **cùng** đường đánh đổi đó. Muốn có ích, điểm soup phải nằm **trên**
  đường thẳng nối lô 128 và ck500, tức không chạm ≥ ~85 và exec ≥ ~60,6. Đây là tiêu chí kiểm được.
- [suy] Lin et al. dùng mô hình 3B, gần quy mô của dự án; HMA (trộn khác nhau theo lớp) gợi ý thử hệ số theo lớp. Nhưng mỗi hệ số thêm là
  một bậc tự do chọn trên val, tăng rủi ro quá khớp với val vốn lạc quan.
- [suy] Phép so `nội suy MIN↔GRPO (V2)` cũ cho argmax ở đầu mút. Nếu WiSE-FT(S1↔ck500) cũng đơn điệu theo exec chạm thì chỉ còn giá trị
  "đổi exec lấy scroll", không phải mô hình tốt hơn.

### Gaps
- Chưa có số nội suy S1↔ck500 nào trong dự án. V2 là MIN↔GRPO-`<point>`, khác dòng.
- Không tìm thấy tiền lệ bình duyệt về soup và lệch loại thao tác (action-type drift) trong tác tử GUI.

---

## Câu 6. Hội đồng sẽ nhìn "soup của lưới RL" thế nào; có phải đóng góp mô hình không; câu khẳng định hẹp; có đáp ứng yêu cầu của thầy không

### Takeaway
Soup là **áp dụng phương pháp có sẵn** (model soups, rewarded soups), không phải phương pháp mới. Nếu ra số, phải viết đúng như vậy.
Giá trị mạnh hơn và rẻ hơn là dùng không gian trọng số như **công cụ giải thích** lưới RL (các thưởng/thuật toán có đẩy cùng một hướng
không). Cách này trả lời trực tiếp phần "giải thích vì sao" của thầy, không phụ thuộc vào việc soup có thắng ck500.

### Cited Findings
- Rewarded soups được trình như một **phương pháp** căn chỉnh đa thưởng ở NeurIPS 2023. Khẳng định của bài là biên Pareto giữa các thưởng
  và tính kết nối tuyến tính, không phải "thắng mọi thành viên" — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/e12a3b98b67e8395f639fde4c2b03168-Abstract.html),
  [ar5iv](https://ar5iv.labs.arxiv.org/html/2306.04488).
- Mạng con RL chồng lấn giữa các thuật toán và hạt nhiều hơn ngẫu nhiên (với fine-tune toàn phần) — [NeurIPS 2025](https://neurips.cc/virtual/2025/poster/120324).
  Đây là tiền lệ cho câu hỏi "các họ RL có học cùng một thứ không" đo bằng trọng số.
- Tiền lệ cùng lĩnh vực (**preprint**): UI-Venus-1.5 (arXiv 2602.09082) gộp các mô hình grounding/web/mobile thành một điểm lưu bằng model
  merging — [arXiv 2602.09082](https://arxiv.org/abs/2602.09082). Chỉ thấy qua đoạn trích tìm kiếm, chưa đọc cách trộn. Mục đích là gộp đa
  miền, khác với gộp cùng tác vụ.
- Dự án [đo, CLAUDE.md]: luật chữ cấm "đầu tiên/novel/cơ chế mới"; lưới RL chỉ được viết "nhóm dẫn đầu", cấm "SPICE tốt nhất".

### Inferences
- [suy] Câu khẳng định hẹp, trung thực nếu soup có số: *"Trộn trọng số (ΔW) của k chính sách RL cùng khởi tạo S1, theo model soups
  (Wortsman et al., ICML 2022) và rewarded soups (Ramé et al., NeurIPS 2023), cho exec X [KTC] trên test; so với thành viên tốt nhất được
  chọn trên DEV-v3: Δ [KTC]; so với S1: Δ [KTC]."* Không viết "phương pháp mới". Nếu soup ≈ ck500 thì viết "trộn trọng số không thêm lợi
  ích so với thành viên tốt nhất", vẫn là kết quả có giá trị giải thích.
- [suy] Phần đáp ứng yêu cầu "so GRPO với các họ RL, SPICE với các độ đo khác, và giải thích", rẻ (chỉ CPU) và không phụ thuộc kết quả
  soup: ma trận cosine ΔW 20×20 giữa các thành viên, chuẩn ‖ΔW‖, phân rã ΔW theo lớp/mô-đun, rồi đối chiếu với ma trận đồng ý từng bước
  trên test (đã có tệp thô). Nếu các thưởng khác nhau cho ΔW gần cùng hướng thì đó là một **giải thích bằng số** cho việc "chọn thưởng
  không đổi exec": mọi thưởng đẩy về cùng hướng sửa loại thao tác. Nếu ngược lại (gần trực giao) thì "các thưởng học thứ khác nhau
  nhưng cùng exec", và soup có lý do để thử.
- [suy] Rủi ro trình bày: hội đồng có thể đọc soup là "mẹo ensemble để che việc không biến thể RL nào hơn ck500". Cách phòng là trình soup
  như một phép kiểm đã khai báo trước, kèm khung "lời nguyền người thắng" (Câu 3), và báo cả kết quả âm.
- [suy] Một nội suy rewarded-soups dọc **một trục** (ví dụ λ giữa chính sách SPICE và chính sách CIDEr-D, 3–5 điểm λ) vẽ được biên độ đo
  văn bản theo exec. Nếu exec phẳng trong khi SPICE/CIDEr-D đổi chỗ, đó là bằng chứng trực quan cho "nhóm dẫn đầu, không thưởng nào
  tốt nhất". Phần độ đo văn bản chỉ cần CPU, nhưng phần exec cần sinh câu và chạy bộ trỏ (GPU).

### Gaps
- Không tìm thấy luận văn hay bài bình duyệt nào trình soup của lưới thuật toán RL như đóng góp mô hình chính, nên không có tiền lệ hội đồng chấp nhận.
- Chưa xác minh cách trộn của UI-Venus-1.5 (chỉ có đoạn trích); không được trích như bình duyệt.

---

## Câu 7. Cổng rẻ: thiết kế, tiêu chí đạt/dừng

### Takeaway
Ba tầng: **G0 (CPU, không sinh câu)** đo hình học ΔW và kiểm đầu mút; **G1 (T4, DEV-v3)** chỉ là cổng không-hại và xếp hạng;
**G2** một lần test cho một soup khai báo trước. Dừng sớm ở G0 nếu các thành viên quá gần nhau (lặp lại lý do dừng V2/V3).

### Cited Findings
- Model soups: greedy soup trên held-out val không thể kém thành viên tốt nhất **trên val**; nội suy có lợi tương quan với góc giữa
  nghiệm — [arXiv HTML](https://arxiv.org/html/2203.05482v3).
- WARP (preprint): task vector RL gần trực giao, LERP co chuẩn, SLERP giữ chuẩn — [arXiv 2406.16768](https://arxiv.org/html/2406.16768v1).
- Dự án [đo]: V2/V3 dừng vì hai adapter gần (lora_B lệch 6,87%); luật kiểm hai đầu mút trên câu; mọi phép chạy, kể cả CPU, đẩy lên Kaggle
  (memory `feedback-cpu-chay-kaggle`, 10/12).

### Inferences
- [suy] **G0, Kaggle CPU, 0 GPU.**
  1. Với từng thành viên (bắt đầu từ 8 lượt GRPO khác thưởng + SCST, Dr.GRPO, DAPO, CISPO, PPO, REINFORCE++, SFT tiếp), tính ΔW_i = (α/r)B_iA_i
     ở fp32 cho mọi mô-đun đích. Ghi ‖ΔW_i‖, cosine đôi một (gộp toàn mô hình và theo lớp), và cosine A_i (kiểm A khởi tạo có chung không).
  2. Tính chuẩn của uniform soup so với trung bình chuẩn thành viên, dự báo độ co.
  3. Dựng soup bằng ΔW cộng vào `s1_merged` fp16 (hoặc PEFT `cat`). Kiểm đầu mút: trọng số one-hot (1,0,…,0) phải tái tạo **đúng từng chữ**
     20 câu greedy của thành viên đó. Bước này cần GPU để sinh câu, gộp vào G1.
  **Dừng ở G0** nếu cosine trung vị giữa các thành viên > ~0,95 (gần như cùng một mô hình, lặp lại V2) **hoặc** ‖ΔW_i‖ lệch nhau > 5 lần
  (một vài thành viên quyết định soup). **Đi tiếp** nếu cosine nằm trong khoảng trung gian.
  Nếu cosine gần 0 thì đi tiếp nhưng đổi ứng viên thành SLERP hoặc task arithmetic với hệ số tổng = 1 cho phần chung (theo WARP),
  thay vì LERP đều.
- [suy] **G1, Kaggle T4, DEV-v3 (chạm + không chạm), khai báo trước tối đa 3 ứng viên:** (a) uniform rewarded soup 8 lượt GRPO khác
  thưởng; (b) greedy soup theo exec DEV-v3; (c) WiSE-FT(S1↔ck500, α = 0,5) làm mốc "chỉ co về S1". So với ck500, S1, lô 128 trên
  cùng DEV-v3.
  - **Đạt** (đẩy G2) khi đủ cả ba: exec soup ≥ exec ck500 trên DEV-v3 (ước lượng điểm, vì độ phân giải ~4–6 điểm); không chạm ≥ ck500 + 1;
    soup khác ck500 ở ≥ 5% câu (nếu không thì soup *là* ck500).
  - **Dừng** khi có một trong các dấu hiệu: soup − ck500 ≤ −1,5 trên DEV-v3; soup ≤ trung bình các thành viên; soup nằm **dưới** đường
    nối (lô 128, ck500) trên mặt phẳng (exec chạm, không chạm), tức chỉ trượt dọc đường đánh đổi đã biết; hoặc câu hỏng định dạng/lặp tăng.
  - Chi phí ước lượng [suy]: 3 ứng viên × một lần sinh DEV-v3 + bộ trỏ, cỡ vài giờ T4. Chưa tra thời gian thật của DEV-v3 trong kho.
- [suy] **G2:** một lần test đầy đủ cho **một** ứng viên đạt G1 (~5–7 GPU-h). Báo ghép cặp với ck500, S1, A/A, SFT tiếp, kèm bước không chạm và
  6 độ đo văn bản. Không chấm thêm ứng viên thứ hai trừ khi đã khai báo trước, khi đó dùng Holm.
- [suy] Chuẩn thành công thực tế: soup − ck500 không âm có ý nghĩa **và** không chạm hơn ck500 có ý nghĩa. Kết quả đó đã đủ viết "một mô
  hình gộp giữ exec của nhóm dẫn đầu và giảm hại cuộn". Kỳ vọng "soup hơn ck500 ≥ 2,1 có ý nghĩa" là không thực tế theo mọi số liệu ở Câu 1 và 3.

### Gaps
- Chưa có thời gian sinh/chấm DEV-v3 thực đo cho một ứng viên. Chưa biết thành viên nào đã có tệp thô DEV-v3.
- Ngưỡng cosine 0,95 và ngưỡng chuẩn 5 lần là [suy], không có tiền lệ đo. Cần xem phân phối cosine thật ở G0 rồi mới chốt (nên khai báo
  ngưỡng trước khi nhìn kết quả G1).
- Logit ensemble lúc giải mã (k adapter trên một nền, mỗi token chạy k lần) chưa có trong danh sách đã thử (§0 chỉ có chọn câu ở đầu ra).
  Đây là mốc trên tự nhiên cho soup nhưng tốn k lần chi phí sinh; chưa ước lượng.
