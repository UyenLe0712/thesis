# RL và tối ưu ưu tiên có câu chuẩn dẫn đường (gold-guided / off-policy) để sửa lỗi "chọn sai phần tử" sau L1

Ghi chú tra cứu ngày 12/12/2026. Mọi số có nguồn đều là [đo] ở thiết lập của bài gốc (thường là toán, một lượt chạy, không có KTC). Mọi
dự báo cho dự án là [suy]. Số của dự án lấy từ `report/HUONG_DA_THU.md` và `report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md`.
Ghi chú này nối tiếp `reports/Hướng đóng góp mô hình mạnh nhất.md` (người nghe, lịch sử tự sinh, đồng thuận), không lặp lại phần đó.

## 1. Trộn câu chuẩn / vết chuyên gia vào nhóm RL on-policy (LUFFY, SRFT, ReLIFT, CHORD, tiền tố/gợi ý)

### Takeaway
Dòng "trộn vết off-policy vào GRPO" đã có bài bình duyệt (LUFFY NeurIPS 2025; ReLIFT, CHORD, SRFT ICLR 2026; LPPO ACL 2026). So với nền
mạnh nhất cùng dữ liệu (SFT rồi RL), mức tăng đo được chỉ cỡ +1 đến +2 điểm trung bình trên toán, và vết chuyên gia ở đó đến từ một mô hình
mạnh hơn hẳn (DeepSeek-R1). Ở dự án, "chuyên gia" là chính câu chuẩn mà S1 đã học bằng SFT, nên phần thông tin mới ít hơn nhiều.

### Cited Findings

**LUFFY (Yan và cs., NeurIPS 2025)**
- Đã đăng ở NeurIPS 2025 (main track, có trang proceedings); arXiv 2504.14945 — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a9d5c33e38442450f9781bd7bad3c81e-Abstract-Conference.html); [arXiv](https://arxiv.org/html/2504.14945v5)
- Nhóm 8 gồm 7 rollout on-policy + 1 vết off-policy ("we use 1 off-policy and 7 on-policy rollouts to ensure fairness"); advantage chuẩn hoá trên cả nhóm gộp: Â_i = (R(τ_i) − mean(G_on ∪ G_off)) / std(G_on ∪ G_off). Vết off-policy luôn được thưởng nên nhận advantage cao khi mọi rollout on-policy sai — [arXiv 2504.14945v5 §3.1, Eq. 4](https://arxiv.org/html/2504.14945v5)
- Policy shaping bằng importance sampling có hãm: f(x) = x/(x+γ), γ = 0,1; π_φ của vết off-policy đặt bằng 1 cho rẻ; bỏ phép clip với rollout off-policy vì "clip operation will be imbalanced when π_φ=1". Tác giả nói f′ dồn gradient về token xác suất thấp — [arXiv §3.1–3.2, App. B.2](https://arxiv.org/html/2504.14945v5)
- Bảng 1, Qwen2.5-Math-7B, trung bình trong phân phối / ngoài phân phối: On-Policy RL 45,5 / 57,3 · SFT 44,1 / 47,5 · SFT+RL 48,2 / 44,8 · **LUFFY 50,1 / 57,8**. Như vậy LUFFY − GRPO thuần +4,6; LUFFY − SFT+RL chỉ **+1,9** trong phân phối; ngoài phân phối LUFFY ≈ RL thuần (57,8 so với 57,3) — [arXiv Table 1](https://arxiv.org/html/2504.14945v5)
- Mô hình yếu, nơi RL on-policy sụp: LLaMA-3.1-8B LUFFY 13,2 so với RL 9,6 (thưởng train của RL về 0 trên tập Hard), nhưng bản Instruct gốc vẫn 17,1, cao hơn LUFFY; Qwen2.5-Math-1.5B 38,0 so với 30,0; Qwen2.5-Instruct-7B 40,7 so với 35,2 — [arXiv Table 3, Fig. 4](https://arxiv.org/html/2504.14945v5)
- Trộn thẳng (Mixed-Policy, không shaping) tăng nhanh rồi chững, entropy sụp nhanh hơn RL on-policy; RL on-policy có entropy về gần 0 sau ~200 bước — [arXiv Fig. 2, Fig. 6, §5.3](https://arxiv.org/html/2504.14945v5)
- Dữ liệu: 45k câu hỏi OpenR1-Math có vết DeepSeek-R1 (đã lọc sai, bỏ vết > 8.192 token), một vết mỗi câu, 500 bước, 8 A100 — [arXiv §4, App. A, C.1](https://arxiv.org/html/2504.14945v5)

**ReLIFT (Ma và cs., ICLR 2026)**
- Đăng ở ICLR 2026 (poster) — [ICLR 2026](https://iclr.cc/virtual/2026/poster/10009989); [arXiv 2506.07527v3](https://arxiv.org/html/2506.07527v3)
- Câu "khó nhất" định nghĩa là acc(q) = 0 (mọi rollout sai; phần phân tích dùng 8 mẫu). Lời giải cho câu khó lấy từ mô hình mạnh hơn (DeepSeek-R1) hoặc người, chỉ giữ lời giải đúng; SFT chen vào giữa các bước RL khi bộ đệm đủ cỡ — [arXiv v3](https://arxiv.org/html/2506.07527v3)
- "RL outperforms SFT on Easy and Medium questions" và "SFT achieves better results than RL on the Hardest questions" (số theo độ khó chỉ có ở Hình 1) — [arXiv v3](https://arxiv.org/html/2506.07527v3)
- Bảng 1 (Qwen2.5-Math-7B, trung bình): **ReLIFT 52,6** · RL thuần (GRPO, cùng 46k) 46,9 · SFT 49,0 · SFT rồi RL 50,7 / 50,8 · LUFFY 50,9 · RL kèm loss SFT 48,6. ReLIFT − SFT→RL ≈ **+1,8** — [arXiv v3 Table 1](https://arxiv.org/html/2506.07527v3)
- Mô hình khác (ReLIFT / RL / SFT): Qwen2.5-Math-1.5B 36,5 / 34,2 / 32,6 · Qwen2.5-7B 45,0 / 43,1 / 44,0 · Llama-3.1-8B 17,3 / 14,6 / 13,2 — [arXiv v3 Table 3](https://arxiv.org/html/2506.07527v3)
- Dùng 8.640 lời giải mẫu (Bảng 2 ghi 8K so với 46K của SFT, LUFFY); tóm tắt v1 ghi "khoảng 13%" dữ liệu mẫu, khác con số ~19% suy từ v3 ⇒ hai phiên bản không khớp — [arXiv v3](https://arxiv.org/html/2506.07527v3); [arXiv v1](https://arxiv.org/abs/2506.07527v1)

**CHORD (Zhang và cs., ICLR 2026)**
- Đăng ở ICLR 2026 — [ICLR 2026](https://iclr.cc/virtual/2026/poster/10008430); [arXiv 2508.11408](https://arxiv.org/html/2508.11408v2)
- Mục tiêu L = (1 − μ)·L_GRPO + μ·L_SFT; μ giảm từ 0,9 xuống 0,05 trong 200 bước đầu (toán), 0,6 xuống 0 trong 20 bước (dùng công cụ); biến thể φ cố định μ = 0,1 và nhân trọng số token φ = p(1 − p) để hạ trọng số token chuyên gia quá xa phân phối của policy — [arXiv](https://arxiv.org/html/2508.11408v2); [ms-swift docs](https://swift.readthedocs.io/en/v4.4/Instruction/GRPO/AdvancedResearch/CHORD.html)
- SFT trên dữ liệu chuyên gia đi theo đường "shift, readapt, overfit": giảm trước, hồi lại, rồi quá khớp; trộn off-policy không trọng số làm entropy tăng vọt, còn importance sampling làm entropy sụp — [arXiv](https://arxiv.org/html/2508.11408v2)
- Bảng 1 (Qwen2.5-7B-Instruct, chuyên gia R1; AMC / AIME24 / AIME25): GRPO 52,1 / 13,2 / 8,54 · SFT-best 55,9 / 15,8 / 15,2 · SFT-best + RL 58,4 / 17,1 / 16,3 · LUFFY 52,8 / 16,6 / 14,3 · **CHORD-φ 62,5 / 18,2 / 17,2**. CHORD-φ − (SFT-best + RL): +4,1 / +1,1 / +0,9 — [arXiv Table 1](https://arxiv.org/html/2508.11408v2)

**SRFT (Fu và cs., ICLR 2026)**
- Đăng ở ICLR 2026 — [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a79699db176ed0efc04a9da171e52112-Abstract-Conference.html)
- Một giai đoạn, SFT trên mẫu chuyên gia và RL trên rollout tự sinh cùng lúc, trọng số theo entropy; tóm tắt báo hơn các nền zero-RL +9,0% trên năm bộ toán và +10,9% trên ba bộ ngoài phân phối (so với zero-RL, không phải so với SFT→RL) — [arXiv 2506.19767](https://arxiv.org/html/2506.19767v1)

**Tiền tố / gợi ý từ lời giải chuẩn**
- LPPO (Chen và cs., ACL 2026 long): với câu có tỉ lệ trúng ε_c = 0, ghép tiền tố dài ⌊λ·M⌋ token của lời giải chuyên gia, λ ~ U(0,3; 0,8), để policy viết nốt; phần policy viết được chấm thưởng. Trên Qwen2.5-Math-7B: GRPO 44,3 → LP-Weighting 46,8 → **LP + tiền tố 48,8** (+2,0 nhờ tiền tố; AIME24 30,0 → 40,0) — [ACL Anthology 2026.acl-long.101](https://aclanthology.org/2026.acl-long.101.pdf)
- UFT (Liu, Farina, Ozdaglar, NeurIPS 2025): gợi ý = phần đầu lời giải; tối đa log-likelihood trên phần gợi ý, RL trên phần còn lại; độ dài gợi ý giảm dần, nội suy giữa SFT (p=1) và RFT (p=0); chứng minh độ phức tạp mẫu đa thức theo độ dài suy luận thay vì mũ — [NeurIPS 2025](https://neurips.cc/virtual/2025/poster/115460); [arXiv 2505.16984](https://arxiv.org/pdf/2505.16984)
- STaR rationalization (Zelikman và cs., NeurIPS 2022): với câu mô hình làm sai, đưa đáp án đúng vào làm gợi ý ("final answer in parentheses immediately after the question"), sinh lời giải, rồi train như thể không có gợi ý. CommonsenseQA, GPT-J: fine-tune trực tiếp 60,0 · STaR không rationalization **68,8** (dùng 69,7% tập train) · có rationalization **72,5** (86,7%: 78,2% + 8,5% từ rationalization) — [NeurIPS 2022 proceedings, Table 1](https://papers.neurips.cc/paper_files/paper/2022/file/639a9a172c044fbb64175b5fad42e9a5-Paper-Conference.pdf)
- Các bài gợi ý khác chỉ là preprint hoặc chưa kiểm venue: Scaf-GRPO (arXiv 2510.19807, báo +12,6% tương đối so với GRPO trên Qwen2.5-Math-7B), HiPO (OpenReview, chưa rõ trạng thái), POPE (theo bản tin thứ cấp DeepLearning.AI: HMMT 2025 pass@1 37,8 so với 31,0 của GRPO, Qwen3-4B-Instruct-2507), HiLL (2604.00698), SEELE (2509.06923), AdaPrefix-GRPO (2607.07674) — [Scaf-GRPO](https://arxiv.org/html/2510.19807v1); [The Batch](https://www.deeplearning.ai/the-batch/reinforcement-learning-with-hints); [HiLL](https://arxiv.org/pdf/2604.00698)

**Giáo viên có thông tin đặc quyền (privileged teacher)**
- GKD (Agarwal và cs., ICLR 2024): học sinh train trên chuỗi chính nó sinh, giáo viên cho phân phối từng token làm nhãn; ghép được với RL — [arXiv 2306.13649](https://arxiv.org/abs/2306.13649); [ICLR 2024 slides](https://iclr.cc/media/iclr-2024/Slides/19484.pdf)
- OPSD "Self-Distilled Reasoner" (Zhao và cs.): cùng một mô hình, giáo viên thấy bài + lời giải chuẩn, học sinh chỉ thấy bài; học sinh tự sinh, giáo viên chấm từng token. Đây là **bài workshop ICLR 2026** (Lifelong Agents), không phải hội chính ⇒ coi như preprint. Tóm tắt tìm kiếm ghi "4–8× token efficiency" so với GRPO, chưa mở bài để kiểm — [ICLR 2026 workshop](https://iclr.cc/virtual/2026/10012557); [arXiv 2601.18734](https://arxiv.org/html/2601.18734v2)
- Các bài tiếp nối (preprint) cảnh báo rò rỉ thông tin và train không ổn định khi chỉ học theo giáo viên đặc quyền, và độ lệch giáo viên–học sinh — [arXiv 2604.03128](https://arxiv.org/html/2604.03128v2); [arXiv 2611.35936](https://arxiv.org/pdf/2611.35936)

### Inferences
- [suy] Phép so đúng cho dự án không phải "LUFFY − GRPO thuần" (+4,6) mà là "LUFFY − SFT+RL" (+1,9), "ReLIFT − SFT→RL" (+1,8), "CHORD-φ − SFT-best+RL" (+0,9 đến +4,1), vì S1 đã là SFT trên đúng tập câu chuẩn và ck500 đã là "SFT rồi RL". Các số này đều một lượt, không KTC, trên toán; MDE ghép cặp của dự án ~2,1 và hai lượt cùng công thức lệch 0,7–0,9.
- [suy] Ở các bài trên, vết off-policy mang **thông tin mới** (R1 mạnh hơn mô hình học). Ở dự án, câu chuẩn của 1.000 câu nhắc gần như chắc chắn nằm trong dữ liệu SFT của S1 (L1: 41,8–44,3% đích chọn ra trùng nguyên văn câu chuẩn [đo]). Vì vậy đưa câu chuẩn vào nhóm chủ yếu là **SFT có trọng số theo độ thất bại**, gần với SFT tiếp (60,16 [đo]) cộng GRPO. Kỳ vọng nhỏ hơn mức +1,8–1,9 của toán.
- [suy] Một cơ chế có lợi riêng cho dự án: khi 7 mẫu on-policy sụp về cùng một câu sai phần tử (đúng chẩn đoán C1: lỗi dồn vào cùng phần tử), GRPO chuẩn hoá theo std cho câu chuẩn advantage = 7/√8 ≈ 2,47 (TRL dùng độ lệch chuẩn không chệch) và mỗi mẫu sai −1/√8 ≈ −0,35, **bất kể khoảng cách SPICE lớn hay nhỏ**. Tức là phép chuẩn hoá biến "sụp về cùng lỗi" thành tín hiệu mạnh nhất, đúng chỗ SPICE mù phần tử. Ngược lại, khi các mẫu đa dạng, các câu đúng phần tử nhưng khác chữ sẽ nhận advantage âm (phạt diễn đạt lại), kéo văn phong về câu chuẩn.
- [suy] Dự án đã đo DAPO bỏ 27,3% nhóm hoà [đo]; đó chính là nhóm mà LUFFY/ReLIFT dùng câu chuẩn để cứu tín hiệu. DAPO thua ck500 −0,63* nên bỏ nhóm hoà không giúp; câu hỏi mở là điền câu chuẩn vào nhóm đó có giúp không.
- [suy] Tiền tố từ câu chuẩn ít hợp: câu chuẩn trung bình 7,19 từ [đo, L1], tiền tố 30–80% (LPPO) thường đã chứa tên phần tử ⇒ phần policy tự viết chỉ còn đuôi, quy về SFT. Bản "gợi ý" hợp hơn với GUI là gợi ý **trên ảnh** (khoanh hộp phần tử vàng, hoặc toạ độ chạm vàng trong câu nhắc), tức là dạng giáo viên đặc quyền / STaR rationalization, không phải tiền tố chữ.
- [suy] STaR rationalization là tiền lệ bình duyệt gần nhất cho "học đích chưa bao giờ lấy mẫu được": gợi ý đáp án cứu thêm 8,5% tập train và +3,7 điểm (68,8 → 72,5). Với dự án: gợi ý = hộp phần tử vàng trên ảnh; S1 sinh câu khi có gợi ý; giữ câu nếu đúng loại thao tác; SFT học sinh không gợi ý. Khác L1 ở chỗ không bỏ 174 câu nhắc không trúng mà dùng gợi ý để sinh đích cho chúng.

### Gaps
- Không thấy bài nào (trong phạm vi tra) áp dụng trộn câu chuẩn vào nhóm GRPO cho sinh chỉ dẫn GUI hay sinh mô tả ảnh có thưởng văn bản liên tục; mọi bằng chứng là toán/suy luận với thưởng nhị phân kiểm được.
- Chưa đọc bảng số của SRFT và UFT; chưa kiểm phần pass@k của LUFFY (đoạn cuối bài không đọc được) và ablation số "bỏ shaping".
- LPPO: chưa xác định tiền tố có nhận loss SFT hay bị che khỏi gradient.
- Số "4–8×" của OPSD lấy từ tóm tắt tìm kiếm, chưa mở bài.

## 2. Tự đối kháng với câu chuẩn: SPIN, Iterative RPO, và dạng hỏng của DPO "chuẩn vs tự sinh"

### Takeaway
SPIN (ICML 2024) và Iterative RPO (NeurIPS 2024) cho thấy cặp "câu chuẩn / lời giải đúng làm chosen, đầu ra sai của chính mô hình làm
rejected" vượt SFT trên cùng dữ liệu, nhưng điều kiện then chốt là **có số hạng NLL** trên chosen. Thiếu NLL, DPO hạ log-xác suất của
chosen. Khi cặp gần giống nhau (chỉ khác tên phần tử), likelihood displacement (ICLR 2025) dự báo xác suất có thể chảy sang một câu
thứ ba, đúng dạng "đổi sang phần tử sai khác".

### Cited Findings
- SPIN đăng ở ICML 2024 (PMLR 235:6621–6642) — [PMLR](https://proceedings.mlr.press/v235/chen24j.html)
- SPIN: zephyr-7b-sft-full, 50k câu nhắc Ultrachat200k; rejected = đầu ra của mô hình vòng trước, chosen = câu chuẩn SFT; loss logistic ℓ(t) = log(1+e^(−t)) trên hiệu log-tỉ lệ. Open LLM Leaderboard trung bình: SFT 58,14 → vòng 0 60,80 → vòng 1 62,12 → vòng 2 62,97 → vòng 3 63,16 (mức tăng mỗi vòng giảm dần: +2,66, +1,32, +0,85, +0,19) — [arXiv 2401.01335 Table 4](https://arxiv.org/html/2401.01335)
- SPIN: SFT thêm một epoch trên cùng dữ liệu **giảm** từ 58,14 xuống 57,23; SPIN vòng 1 (62,12) vượt zephyr-7b-beta DPO trên ~62k cặp ưu tiên GPT-4 (61,31) — [arXiv Table 3, Table 5](https://arxiv.org/html/2401.01335)
- SPIN: Định lý 5.2, nếu p_θ = p_data thì θ là cực tiểu toàn cục; tối ưu dừng khi phân phối mô hình khớp dữ liệu chuẩn ⇒ trần là dữ liệu người — [arXiv §5](https://arxiv.org/html/2401.01335)
- Iterative RPO đăng ở NeurIPS 2024 main track — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/d37c9ad425fe5b65304d500c6edcba00-Abstract.html)
- Iterative RPO, GSM8K, Llama-2-70B-Chat: zero-shot CoT 55,6 · SFT trên CoT chuẩn 63,5 · STaR 1 vòng 65,2 (gấp đôi dữ liệu 66,9) · DPO không NLL 61,8 · **RPO vòng 1–4: 73,1 / 78,0 / 81,1 / 81,6** (88,7 khi bầu 32 mẫu) — [arXiv 2404.19733v3](https://arxiv.org/html/2404.19733v3)
- Iterative RPO: DPO thuần làm log-xác suất chosen **giảm** trong train (rõ nhất khi xuất phát từ mô hình SFT); thêm NLL thì chosen tăng. Khoảng cách vòng 1: 73,1 so với 61,8 — [arXiv v3](https://arxiv.org/html/2404.19733v3)
- Iterative RPO, cách dựng cặp: N = 30 mẫu/câu (nhiệt độ 0,8 rồi 1,3), K = 10 cặp/câu, ~55–60k cặp mỗi vòng (GSM8K). GSM8K: khi không mẫu nào đúng thì **thêm lời giải chuẩn vào tập thắng**; ARC: câu không có mẫu đúng bị bỏ, số cặp tụt 20k → 11k → 5k qua các vòng. ARC 77,8 → 86,7; MATH 12,5 → 20,8 (DPO thuần 10,5–12,4) — [arXiv v3](https://arxiv.org/html/2404.19733v3)
- Likelihood displacement (Razin và cs., ICLR 2025): "training a model to prefer No over Never can sharply increase the probability of Yes"; xác suất chảy từ câu ưu tiên sang câu nghĩa ngược; nguyên nhân là các cặp có embedding giống nhau, đo bằng CHES; lọc cặp CHES cao giảm được hiện tượng. Ví dụ an toàn: tỉ lệ từ chối của Llama-3-8B-Instruct tụt 74,4% → 33,4% trên SORRY-Bench — [arXiv 2410.08847](https://arxiv.org/abs/2410.08847); [ICLR 2025](https://iclr.cc/virtual/2025/poster/27968)

### Inferences
- [suy] Cặp của dự án sẽ là (câu chuẩn, câu greedy của S1 gọi sai phần tử). Hai câu thường chỉ khác 1–3 token tên phần tử ("Click on the Flights icon" / "Click on the Hotels icon"), tức đúng vùng CHES cao mà Razin và cs. chỉ ra. DPO thuần trên cặp này có thể hạ "Hotels" mà không nâng "Flights", đẩy xác suất sang tên thứ ba. Vì vậy nếu làm, bắt buộc dạng RPO (DPO + NLL trên câu chuẩn) và theo dõi log p(câu chuẩn) trong train.
- [suy] SPIN gốc coi **mọi** đầu ra của mô hình là rejected. Ở dự án, nhiều mẫu khác câu chuẩn vẫn đúng phần tử (diễn đạt lại), nên SPIN nguyên bản sẽ phạt diễn đạt đúng. Cần lọc rejected theo "sai phần tử", và bộ lọc này không được là UGround (luật Goodhart của dự án).
- [suy] Số cặp: val C1 greedy exec 63,45 [đo, val] ⇒ khoảng 1/3 bước chạm có greedy sai (một phần do bộ trỏ, một phần do loại thao tác). Áp lên 41k bước chạm train ⇒ cỡ hàng nghìn đến ~10k cặp đủ điều kiện, cao hơn rất nhiều mức 3,3% của MIN-ONPOLICY. Tuy vậy S1 đã thấy dữ liệu train nên tỉ lệ sai trên train thấp hơn val; L1 đo 174/624 = 27,9% bước chạm không mẫu nào trúng theo người nghe [đo].
- [suy] Iterative RPO trên GSM8K cho thấy đúng thiết kế dự án cần: khi không mẫu nào đúng thì lấy câu chuẩn làm chosen. Đây là điểm khác L1 (L1 bỏ 174 câu nhắc đó và làm lệch tỉ lệ chạm/không chạm từ 36,6% lên 44,5% không chạm [đo]).
- [suy] SPIN cho thấy SFT thêm có thể **hại** (58,14 → 57,23), trong khi ở dự án SFT tiếp lại có ích (+1,05 [đo]). Nên đừng mượn lập luận "SPIN thắng SFT tiếp" sang dự án mà không đo.

### Gaps
- Không tìm được nghiên cứu đo likelihood displacement riêng trên cặp chỉ khác một thực thể/tên trong mô tả ảnh hay GUI.
- UI-TARS (preprint) được nói là dùng DPO với hành động đã sửa làm chosen, hành động sai làm rejected, nhưng chưa mở bài để kiểm cách dựng cặp và mức tăng — [arXiv 2501.12326](https://arxiv.org/html/2501.12326v1)
- Smaug/DPOP và các bản sửa khác của DPO chưa tra trong phiên này.

## 3. Mục tiêu chỉ dùng mẫu âm / unlikelihood / MMI với mẫu âm khó

### Takeaway
Có bằng chứng bình duyệt rằng mục tiêu âm đổi được **lựa chọn rời rạc**, không chỉ văn phong: unlikelihood trên câu mâu thuẫn nâng độ
chính xác chọn câu đúng 72% → 96% (ACL 2020); MMI với mẫu âm khó cùng loại nâng precision@1 của câu sinh khi được hiểu lại (CVPR 2016);
chỉ phạt mẫu sai (NSR) giữ được pass@k (NeurIPS 2025). Nhưng NSR chỉ dồn xác suất sang ứng viên khác theo prior của mô hình, không
đưa vào đích mô hình chưa từng gán xác suất, nên cần đi kèm tín hiệu dương từ câu chuẩn.

### Cited Findings
- Unlikelihood training (Welleck và cs., ICLR 2020): mục tiêu mức token và mức chuỗi hạ xác suất các chuỗi không mong muốn, giảm lặp và câu nhạt, perplexity gần như giữ — [ICLR 2020](https://iclr.cc/virtual/2020/poster/1911); [arXiv 1908.04319](https://arxiv.org/abs/1908.04319)
- Li và cs., ACL 2020 ("Don't Say That!"): mẫu âm là câu mâu thuẫn trong Dialogue NLI; unlikelihood trên token câu mâu thuẫn. Bài hai câu (Bảng 6): độ chính xác chọn câu đúng so với câu mâu thuẫn: Entail 72% → 96%, Triple-Entail 41% → 85%, Neutral 18% → 78%; perplexity câu mâu thuẫn 12,5 → 248,9, perplexity chung ConvAI2 chỉ 11,4 → 11,9. Bài hội thoại đầy đủ (Bảng 7): Triple-Entail 66,5% → 89,0%, Neutral 36,8% → 69,8% — [ACL Anthology 2020.acl-main.428](https://aclanthology.org/2020.acl-main.428); [ar5iv](https://ar5iv.labs.arxiv.org/html/1911.03860)
- Cùng bài: unlikelihood chống chép ngữ cảnh làm F1 tác vụ gần như đứng (ConvAI2 .199 → .193) hoặc giảm (Wizard of Wikipedia .368 → .358), tăng ở ELI5 (.130 → .184) ⇒ tác động lên độ đúng tác vụ không nhất quán — [ar5iv Tables 1–3](https://ar5iv.labs.arxiv.org/html/1911.03860)
- Mao và cs., CVPR 2016: loss MMI softmax so xác suất câu cho vùng đích với các vùng khác trong cùng ảnh; bản max-margin MMI-MM; mẫu âm "dễ", "khó cùng lớp", "khó từ đề xuất multibox", 5 mẫu âm ngẫu nhiên mỗi bước. UNC-Ref val, precision@1 khi câu sinh được mô hình hiểu lại (hộp vàng): ML 0,803 → MMI-MM mẫu âm khó 0,857; với đề xuất multibox: 0,564 → 0,604. Test: G-Ref 0,485 → 0,513; UNC-Ref 0,596 → 0,603. Người chấm: tỉ lệ câu sinh được đánh giá bằng hoặc tốt hơn câu người 15,9% → 20,4% — [CVPR 2016 (bản UCL)](https://discovery.ucl.ac.uk/10184044/1/mao.pdf); [ar5iv](https://ar5iv.labs.arxiv.org/html/1511.02283)
- Zhu và cs., NeurIPS 2025 ("The Surprising Effectiveness of Negative Reinforcement"): tách RLVR thành PSR (thưởng mẫu đúng) và NSR (phạt mẫu sai). Chỉ NSR nâng pass@k trên toàn dải tới k = 256, thường ngang hoặc hơn PPO/GRPO; chỉ PSR tăng pass@1 nhưng hại pass@k lớn. Phân tích gradient: NSR "suppresses incorrect generations and shifts probability mass toward other plausible candidates, guided by the model's prior"; nó tinh chỉnh tri thức sẵn có chứ không tạo hành vi mới — [NeurIPS 2025 proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b8026fe01f5f8f7a80a1a9bf01d08cad-Abstract-Conference.html); [arXiv 2506.01347](https://arxiv.org/abs/2506.01347)
- NFT (Chen và cs., ICLR 2026 poster): học có giám sát trực tuyến dùng cả câu trả lời sai tự sinh (thứ rejection fine-tuning bỏ đi) qua một "policy âm ngầm" — [ICLR 2026](https://iclr.cc/virtual/2026/poster/10006873); [arXiv 2505.18116](https://arxiv.org/abs/2505.18116)

### Inferences
- [suy] MMI của Mao chuyển sang dự án kém: mô hình của Mao **nhận vùng đích làm đầu vào**, còn bộ sinh của dự án tự chọn phần tử. Phiên bản tương ứng sẽ phải có một bộ sinh có điều kiện theo hộp đích, tức một mô hình khác. Giá trị của Mao với dự án là chứng cứ rằng mẫu âm khó cùng màn (cùng lớp) đổi được tính phân biệt, mức +0,03 đến +0,05 precision@1.
- [suy] Li và cs. đo trên bài **xếp hạng** ứng viên cho sẵn, không đo độ đúng khi sinh tự do; mức 72% → 96% không chuyển thẳng thành exec. Dự án cần một biến thể: MLE trên câu chuẩn + unlikelihood chỉ trên **đoạn token tên phần tử sai** trong câu greedy của chính S1 (che các token còn lại để không phạt động từ và vị trí đúng).
- [suy] Theo phân tích NSR, phạt "Hotels" sẽ dồn xác suất sang ứng viên tiếp theo theo prior của S1. Với lỗi "mốt thiểu số" của C1 (33/39 bước cứu được chỉ có ≤ 3/8 mẫu đúng [đo, val]), ứng viên tiếp theo đôi khi là phần tử đúng, đôi khi là phần tử sai khác. Do đó unlikelihood một mình chỉ có lợi ở phần bước mà phần tử đúng đã là mốt thứ hai; phần còn lại cần tín hiệu dương từ câu chuẩn.
- [suy] Xác định "đoạn tên sai" không cần UGround: 68,6% tên mô hình sinh là chuỗi thật trên màn của phần tử khác [đo, report/151 §2.2]. Nếu OCR của dự án có toạ độ hộp, có thể so hộp OCR chứa chuỗi tên với điểm chạm vàng (luật tất định, dùng toạ độ vàng). Cần kiểm OCR có hộp hay chỉ có chữ.

### Gaps
- Không tìm được bài bình duyệt áp dụng unlikelihood lên đầu ra tự sinh sai đích trong sinh biểu thức quy chiếu hay chỉ dẫn GUI rồi đo độ đúng khi sinh (không phải xếp hạng).
- Chưa đọc bảng số của NFT.

## 4. RL có chỉ tái trọng số những gì mô hình nền đã lấy mẫu được không, và điều này có giải thích ~20 biến thể RL dồn trong 1 điểm

### Takeaway
Yue và cs. (NeurIPS 2025, oral) đo được: mô hình RLVR hơn mô hình nền ở k nhỏ nhưng thua ở k lớn; mọi bài RL giải được đều đã nằm
trong tập mô hình nền giải được (AIME24 100%, MATH500 ~99%); sáu thuật toán RL (PPO, GRPO, Reinforce++, RLOO, ReMax, DAPO) cho kết
quả gần nhau và cách xa trần; chưng cất từ giáo viên mạnh hơn thì mở rộng biên. Cách đọc này khớp với dự án, và giải thích được vì sao
chỉ tín hiệu mang đích vàng mới có cơ hội vượt cụm 59,4–60,7.

### Cited Findings
- Yue và cs., "Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?", NeurIPS 2025, oral — [NeurIPS 2025 oral](https://neurips.cc/virtual/2025/oral/119945); [arXiv 2504.13837](https://arxiv.org/abs/2504.13837)
- RLVR thắng ở k nhỏ, mô hình nền đuổi kịp và vượt khi k lên hàng chục đến hàng trăm (Minerva, 32B: nền hơn ~9% ở k = 128); hiện tượng tương tự trên MathVista, MathVision — [arXiv v5](https://arxiv.org/html/2504.13837v5)
- Bảng 2: AIME24 (k = 1024) cả hai giải 63,3%, chỉ nền 13,3%, **chỉ RL 0,0%**, không ai 23,3%; MATH500 (k = 128) cả hai 92,4%, chỉ nền 3,6%, chỉ RL 1,0%, không ai 3,0% — [arXiv v5 Table 2](https://arxiv.org/html/2504.13837v5)
- Khoảng hụt hiệu quả lấy mẫu ΔSE "consistently above 40 points across different algorithms"; sáu thuật toán "perform similarly and remain far from optimal"; khác biệt giữa thuật toán "not fundamental" (số trong bài và bảng lệch nhau một chút: văn bản ghi GRPO 43,9, RLOO 42,6) — [arXiv v5 Table 3](https://arxiv.org/html/2504.13837v5)
- Chưng cất: đường pass@k của mô hình chưng cất "consistently and significantly above" mô hình nền, vì học mẫu suy luận mới từ giáo viên mạnh hơn (không có số cụ thể trong văn bản) — [arXiv v5](https://arxiv.org/html/2504.13837v5)
- NSR/PSR (NeurIPS 2025): PSR làm co đa dạng, hại pass@k lớn; NSR giữ pass@k — [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b8026fe01f5f8f7a80a1a9bf01d08cad-Abstract-Conference.html)
- LUFFY, ReLIFT, CHORD đều lấy giới hạn của RL on-policy làm động lực, và đều cho thấy tín hiệu off-policy giúp nhiều nhất ở câu khó nhất (ReLIFT: SFT hơn RL ở nhóm Hardest) — [LUFFY](https://arxiv.org/html/2504.14945v5); [ReLIFT](https://arxiv.org/html/2506.07527v3)

### Inferences
- [suy] Dự án khớp cả ba dấu hiệu Yue mô tả: (a) cụm thuật toán: REINFORCE, RLOO, SCST, PPO, Dr.GRPO, DAPO, GSPO, CISPO, SAPO, REINFORCE++ đều trong 58,8–60,7 [đo]; (b) RL làm co đa dạng: các nhánh rời S1 nhiều thì hại bước scroll [đo, §2h]; (c) mức tăng tái lập được là sửa loại thao tác (~+30 bước, "dễ"), còn đổi đúng phần tử (+14 đến +65 bước, "khó") không ổn định [đo].
- [suy] Dự án còn có một giới hạn chặt hơn bài toán của Yue: thưởng SPICE gần như mù phần tử, nên RL thậm chí không kéo greedy về phía mốt thiểu số đúng (≤ 3/8 mẫu trên 33/39 bước cứu được [đo, val]). Với thưởng mù đích, RL chỉ tái trọng số theo những gì SPICE phân biệt được (loại thao tác, dạng câu). Hai giới hạn cộng lại giải thích cụm 1 điểm tốt hơn giả thuyết "thuật toán chưa đủ tốt".
- [suy] Hệ quả cho thiết kế: biên trên của mọi RL on-policy từ S1, kể cả với thưởng biết đích, là tỉ lệ bước có ít nhất một mẫu đúng (79% trên val dưới UGround [đo, val]); 21% còn lại chỉ có thể học qua tín hiệu chứa đích vàng (SFT, câu chuẩn trong nhóm, cặp chuẩn/tự sinh, giáo viên đặc quyền). Đây là lý do khoa học để chuyển từ "đổi thuật toán/đổi thưởng" sang "đưa câu chuẩn vào", và có thể trình trong luận văn như lời giải thích cho lưới RL mà thầy yêu cầu.
- [suy] Phép kiểm kiểu Yue có thể làm ngay trên dữ liệu đã có: trên C1 val, trong các bước ck500 greedy đúng mà S1 greedy sai, bao nhiêu bước nằm trong tập "S1 có ít nhất một trong 8 mẫu đúng". Nếu ~100% thì khẳng định ck500 chỉ tái trọng số.

### Gaps
- Có công trình phản bác (ví dụ RL kéo dài mở rộng biên), chưa kiểm venue và số trong phiên này nên không trích.
- Yue và cs. đo trên toán/mã/thị giác với thưởng nhị phân; chưa có bằng chứng trực tiếp cho thưởng văn bản liên tục như SPICE.

## 5. Từng phương pháp áp vào dự án: điểm khác hướng đã dừng, chi phí T4, mức kỳ vọng, cổng rẻ để loại sớm

### Takeaway
Ứng viên đáng thử nhất là những cách đưa câu chuẩn vào **đúng các câu nhắc mà S1 không lấy mẫu được đích** (thay vì bỏ chúng như L1):
(A) GRPO có câu chuẩn trong nhóm kiểu LUFFY/CHORD, (B) SFT xen kẽ chỉ trên câu nhắc thất bại kiểu ReLIFT, (C) RPO cặp chuẩn/tự sinh
sai phần tử có NLL, (D) giáo viên đặc quyền thấy hộp phần tử vàng (STaR rationalization / OPSD). Không ứng viên nào có dự báo vượt
MDE 2,1 trên một hạt; mức kỳ vọng hợp lý là ngang đến +1 điểm so với ck500 [suy]. Mỗi ứng viên có một cổng chạy trên dữ liệu đã có
(phần lớn từ `runs/l1_loc/` và C1) trước khi tốn một lượt GPU.

### Cited Findings
- Mốc chi phí của dự án: SFT trong L1 13,1–13,5 s/bước (2 câu nhắc/bước), 88–111 phút cho 405–492 bước, đỉnh VRAM 10,93 GiB; kernel L1 (sinh 9 câu × 1.000 câu nhắc + người nghe + 3 nhánh SFT) 6,60 h; sinh câu test 4.463 bước ~3,5 h mỗi nhánh trên T4 — [report/ACTION_L1 §6.1–6.2](/mnt/d/Master/Thesis/report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md)
- Mốc kết quả của dự án: S1 59,11 · SFT tiếp 60,16 (− S1 +1,05) · ck500 60,65 (− S1 +1,55 [+0,80; +2,33]; − SFT tiếp +0,49 p=0,11) · L1 spice 60,00 · L1 nghe 59,42 · DPO trực tuyến 59,44 · DAPO 60,03 (bỏ 27,3% nhóm hoà) — [report/HUONG_DA_THU.md](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)
- Tiền lệ đo được cho từng cơ chế: LUFFY − SFT+RL +1,9 · ReLIFT − SFT→RL +1,8 · CHORD-φ − SFT-best+RL +0,9 đến +4,1 · LPPO tiền tố +2,0 · STaR rationalization +3,7 · Iterative RPO − DPO thuần +11,3 (vòng 1, GSM8K) · SPIN vòng 0 − SFT +2,66 (leaderboard) · Mao MMI +0,03 đến +0,05 precision@1 — [LUFFY](https://arxiv.org/html/2504.14945v5); [ReLIFT](https://arxiv.org/html/2506.07527v3); [CHORD](https://arxiv.org/html/2508.11408v2); [LPPO](https://aclanthology.org/2026.acl-long.101.pdf); [STaR](https://papers.neurips.cc/paper_files/paper/2022/file/639a9a172c044fbb64175b5fad42e9a5-Paper-Conference.pdf); [Iterative RPO](https://arxiv.org/html/2404.19733v3); [SPIN](https://arxiv.org/html/2401.01335); [Mao](https://ar5iv.labs.arxiv.org/html/1511.02283)

### Inferences

Bảng tổng hợp. Chi phí so với một lượt GRPO ~20–24 GPU-giờ T4; mọi cột chi phí và kỳ vọng là [suy].

| ứng viên | tiền lệ bình duyệt | khác hướng đã dừng ở đâu | chi phí T4 | kỳ vọng exec so ck500 | cổng rẻ để loại |
|---|---|---|---|---|---|
| **A. GRPO + câu chuẩn trong nhóm** (7 mẫu + câu chuẩn; hoặc CHORD: (1−μ)GRPO + μ·SFT, μ giảm dần, φ = p(1−p)) | LUFFY NeurIPS 2025; CHORD, SRFT ICLR 2026 | DPO trực tuyến chỉ dùng mẫu tự sinh (tốt nhất − kém nhất theo SPICE); SFT tiếp không có RL; ck500 không có câu chuẩn. A là cách duy nhất cho tín hiệu ở nhóm sụp về cùng câu sai | ≈ 1 lượt GRPO (bớt 1 mẫu sinh, thêm 1 lượt teacher-forcing) ≈ 20–24 h | −0,5 đến +1,0 | A0 (0 GPU, dữ liệu L1): tính advantage chuẩn hoá của câu chuẩn trong nhóm 9 câu đã có SPICE; đi tiếp nếu advantage lớn dồn vào câu nhắc người nghe đánh dấu sai phần tử hơn hẳn câu nhắc đúng phần tử; nếu dồn đều thì A ≈ SFT tiếp + GRPO ⇒ dừng |
| **B. SFT xen kẽ trên câu nhắc thất bại** (kiểu ReLIFT: câu nhắc không mẫu nào đúng phần tử ⇒ SFT trên câu chuẩn; còn lại GRPO) | ReLIFT ICLR 2026; Iterative RPO (thêm lời giải chuẩn khi không mẫu nào đúng) | L1 **bỏ** 174 câu nhắc chạm thất bại và làm lệch tỉ lệ chạm/không chạm; B giữ chúng với đích = câu chuẩn, giữ nguyên tỉ lệ | GRPO + vài trăm bước SFT (~13 s/bước) ≈ 21–25 h; bản rẻ không RL: tái dùng đích L1 spice + câu chuẩn cho 174 câu nhắc ≈ 2 h SFT + 3,5 h test | −0,5 đến +0,8 | B0 (≈ 2 h SFT + 3,5 h test): nhánh "L1 spice + câu chuẩn cho 174 câu nhắc thất bại" so L1 spice (60,00); phải hơn có ý nghĩa ở phần đổi phần tử; nếu ≈ 0 thì câu chuẩn trên câu nhắc khó không giúp ⇒ dừng cả A |
| **C. RPO: câu chuẩn (chosen) / greedy sai phần tử của S1 (rejected), DPO + NLL**, 1–2 vòng | Iterative RPO NeurIPS 2024; SPIN ICML 2024; cảnh báo Razin ICLR 2025 | MIN-DESC/MIN-ONPOLICY ở tầng `<desc>` của S2 (3,3% cặp đủ điều kiện); GA-DPO và DPO trực tuyến chỉ dùng cặp tự sinh. C dùng câu chuẩn làm chosen, rejected là câu sai phần tử, ở tầng câu từ S1 | sinh greedy cho ~5k bước chạm train (~1–2 h) + DPO (log-prob tham chiếu tính trước) ~25–35 s/bước 2 cặp [suy] ⇒ 2–5k cặp ≈ 8–25 h | −1,5 đến +1,5 (phương sai lớn vì displacement) | C0 (0 GPU): đếm cặp đủ điều kiện, đo tỉ lệ cặp chỉ khác ≤ 3 token (proxy CHES). C1 (~2 h T4): 100–200 bước RPO, theo dõi log p(câu chuẩn) phải tăng và log p(câu sai) phải giảm, và trên 249 bước C1 val tỉ lệ greedy trùng một phần tử thứ ba không được tăng; nếu log p(câu chuẩn) giảm dù có NLL ⇒ dừng |
| **D. Giáo viên đặc quyền**: S1 thấy hộp phần tử vàng (hoặc toạ độ chạm vàng trong câu nhắc) làm gợi ý. D1 = STaR rationalization (sinh câu có gợi ý, lọc loại thao tác, SFT học sinh không gợi ý). D2 = OPSD/GKD (học sinh tự sinh, KL từng token tới giáo viên có gợi ý) | STaR NeurIPS 2022; GKD ICLR 2024; OPSD chỉ là workshop ICLR 2026 | 288 dùng người nghe Phi-4 làm thưởng dày; "chưng cất qua bộ trỏ thứ hai" (report/151) chưng cất từ bộ trỏ; TAGE sửa câu lúc suy luận. D không gọi bộ trỏ nào, giáo viên là chính bộ sinh có gợi ý vàng, chỉ dùng lúc train | D1: sinh 1–4 câu có gợi ý cho câu nhắc thất bại ≈ 1–2 h + SFT ≈ 2 h. D2: mỗi câu nhắc 1 mẫu + 1 lượt teacher-forcing ⇒ ~25–40% chi phí GRPO cùng số câu nhắc ≈ 6–10 h | −0,5 đến +1,5 | D0 (forward/sinh trên 249 bước C1 val, ~1 h T4): exec của S1 **có gợi ý** phải cao hơn rõ S1 không gợi ý (63,45 [val]), ví dụ ≥ +10; và ở token đầu tiên greedy rẽ khỏi câu chuẩn trên bước sai, xác suất giáo viên dồn cho token câu chuẩn phải cao hơn học sinh. Không đạt ⇒ S1 không hiểu gợi ý, phải SFT giáo viên trước (đắt hơn) hoặc dừng |
| E. MLE câu chuẩn + unlikelihood trên đoạn tên phần tử sai của greedy | Welleck ICLR 2020; Li ACL 2020; NSR NeurIPS 2025 | chưa có hướng nào dùng mẫu âm có che token | ≈ SFT tiếp + sinh greedy ≈ 3–4 h + test | −1,0 đến +1,0 | E0 (0 GPU): độ chính xác của luật "tên trong câu ↔ hộp OCR ↔ điểm chạm vàng" khi đánh dấu sai phần tử; chỉ dùng UGround để **kiểm** luật này trên val, không đưa vào loss. Precision thấp ⇒ dừng |

Ghi chú thêm cho từng ứng viên:
- [suy] A: nên giữ chuẩn hoá theo std (GRPO, không phải Dr.GRPO) vì chính phép chuẩn hoá cho câu chuẩn advantage 7/√8 khi 7 mẫu sụp về một câu (xem mục 1). Đổi lại sẽ phạt các câu diễn đạt lại đúng phần tử; theo dõi độ đo văn bản và phân bố động từ. Shaping f(x) = x/(x+0,1) của LUFFY nên giữ để hãm entropy sụp. Bước không chạm: câu chuẩn cũng vào nhóm, có thể làm giảm hại scroll (gần như mọi nhánh B5 kém S1 ở scroll, trừ GRPO μ=2 phủ 0 [đo]); đây là lợi phụ cần đo, không hứa.
- [suy] B có thể chạy trước A vì rẻ và trả lời đúng câu hỏi A phụ thuộc vào: câu chuẩn trên các câu nhắc S1 thất bại có dạy được phần tử đúng không. B0 dùng lại toàn bộ đích L1 đã có (`runs/l1_loc/l1/`), chỉ thay 174 câu nhắc bị bỏ bằng câu chuẩn ⇒ giữ tỉ lệ chạm 63,4% như nhánh spice.
- [suy] C: chọn bộ lọc "sai phần tử" là điểm khó nhất. Các lựa chọn hợp luật: người nghe Qwen-3B gốc (đã dùng ở L1, chỉ khác đích spice ở 47 bước nên độ phủ thấp), hoặc luật OCR tất định của E. Không dùng UGround. Nếu không lọc (SPIN gốc: mọi greedy ≠ câu chuẩn là rejected) thì phạt cả diễn đạt lại đúng.
- [suy] D có điểm mạnh về lập luận: tín hiệu nhắm thẳng vào token tên phần tử, không cần thưởng văn bản, không cần bộ trỏ. Rủi ro: S1 chưa từng train với gợi ý hộp, có thể bỏ qua gợi ý (dự án từng thấy S1 bỏ qua kênh vị trí gắn thêm: FGRB, PATA-C1 [đo]). Vì vậy D0 là cổng bắt buộc. Với toạ độ dạng chữ trong câu nhắc, S1 có thể vẫn bỏ qua; khoanh hộp trên ảnh có thể dễ hiểu hơn (chưa kiểm).
- [suy] Về phát biểu trong luận văn: mọi cơ chế trên đều có tiền lệ, nên chỉ được trình như "áp dụng hướng X vào sinh chỉ dẫn bước kế tiếp, nơi mô hình phải tự chọn phần tử", kèm phân rã phần đổi phần tử / sửa loại thao tác như `report/320` §36. Không viết "đầu tiên", "mới".
- [suy] Thứ tự đề xuất theo giá: A0, C0, E0 (0 GPU, vài giờ máy nhà hoặc Kaggle CPU) → D0 (~1 h T4) → B0 (~6 h T4) → chỉ khi B0 dương mới chạy A hoặc C đầy đủ (20–25 h) rồi test (3,5 h). Tổng trường hợp xấu (dừng sau B0): ~8 GPU-giờ.
- [suy] Vì mọi kỳ vọng nằm dưới MDE, nếu một ứng viên ra +0,5 đến +1 so ck500 trên một hạt thì vẫn chỉ được viết "ngang nhóm dẫn đầu"; giá trị luận văn lớn hơn có thể nằm ở **lời giải thích** (mục 4: RL từ S1 bị chặn bởi pass@k và thưởng mù đích; câu chuẩn trên câu nhắc thất bại có/không giúp) hơn là ở một con số exec mới.

### Gaps
- Chưa kiểm `runs/l1_loc/l1/` có lưu đủ từng câu, SPICE và kết quả người nghe theo từng mẫu để chạy A0/C0 mà không sinh lại (theo §6.1 thì người nghe đọc 1.592 lượt, có thể chỉ lưu các câu được đọc).
- Chưa kiểm 1.000 câu nhắc ck500 có nằm trong dữ liệu SFT của S1 không (suy từ 41,8–44,3% đích trùng nguyên văn câu chuẩn); điều này quyết định câu chuẩn có mang thông tin mới hay chỉ nhấn lại.
- Chưa kiểm OCR của dự án (`ocr.jsonl`) có toạ độ hộp không; nếu không, luật E/C không dùng được.
- Các mốc s/bước cho DPO và OPSD trên T4 là ước lượng, chưa đo; phải probe trên mẫu nặng nhất theo thủ tục chọn máy trước khi đẩy.
- Chưa có bằng chứng nào cho sinh chỉ dẫn GUI; mọi mức kỳ vọng suy từ toán, hội thoại và sinh biểu thức quy chiếu.
