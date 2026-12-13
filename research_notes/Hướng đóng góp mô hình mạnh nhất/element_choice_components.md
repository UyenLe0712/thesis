# Trainable components that improve WHICH element a small VLM GUI agent chooses (2024–2026), and their transfer to an instruction generator

Scope note (10/12/2026). Notes in English; final report is Vietnamese. Labels: **[peer]** = venue verified from a
proceedings/conference page; **[peer?]** = venue only from a secondary list or citation; **[preprint]** = arXiv only
(no venue found). **[snippet]** = number seen only in a search-result snippet or model card, not in a table I opened.
Project facts are cited to repo files, not URLs. Metric names differ across papers (SR / EM / step accuracy); they are
reported as each paper names them and are **not comparable** to the project's grounder-mediated `exec` (ceiling 75.73).

Contamination warning that applies to almost every number below: AndroidControl (AC) results in these papers are
in-distribution (models train on the AC train split, often plus AITZ/AMEX/Odyssey). InfiGUI-R1 lists "AndroidControl
(10k trajectories + 2k reflection-focused trajectories)" in training; AgentCPM-GUI and GUI-Shift also use AC
trajectories. "Gain vs base" numbers are therefore mostly gains from seeing AC-style data at all.

---

## Q1. R1-style RL for GUI agents: what is new in each, size, AC before/after, and does explicit thinking help small models?

### Takeaway
For ≤8B GUI agents the new parts of the R1 wave are (a) verifiable action rewards (type + point-in-box), (b) tiny curated
RL sets, and (c) shorter or no reasoning. Every controlled ablation I found that switches reasoning on and off for
grounding or static step accuracy shows thinking **does not help or hurts**. The one reasoning-heavy 3B model with a
top AC-High score (InfiGUI-R1-3B, 71.1 SR) reports no ablation isolating reasoning.

### Cited Findings
**AC table as compiled in InfiGUI-R1 (Table 3; Type / Grounding / SR)** — [InfiGUI-R1, arXiv 2504.14239](https://arxiv.org/html/2504.14239v1) [preprint]
- AC-Low: OS-Atlas-4B 91.9 / 83.8 / 80.6 · Aguvis-7B SR 80.5 · UI-TARS-2B 98.1 / 87.3 / 89.3 · UI-R1 94.3 / 82.6 / – · InfiGUI-R1-3B 96.0 / 93.2 / 92.1.
- AC-High: OS-Atlas-4B 84.7 / 73.8 / 67.5 · Aguvis-7B SR 61.5 · Aguvis-72B SR 66.4 · GUI-R1-3B 58.0 / 56.2 / 46.6 · GUI-R1-7B 71.6 / 65.6 / 51.7 · UI-TARS-2B 81.2 / 78.4 / 68.9 · InfiGUI-R1-3B 82.7 / 74.4 / 71.1 · GPT-4o 66.3 / 0.0 / 20.8.
- Numbers are copied from different papers with different protocols. AgentCPM-GUI's own re-implementation gives OS-Atlas-7B AC-High EM 56.5 and Aguvis-7B 54.2 ([AgentCPM-GUI Table 3](https://arxiv.org/pdf/2506.01391)), so cross-paper rows can move by 5–10 points.

**InfiGUI-R1-3B (Qwen2.5-VL-3B)** — [arXiv 2504.14239](https://arxiv.org/html/2504.14239v1) [preprint; venue not found]
- New: "Actor2Reasoner" two stages. Stage 1 *Reasoning Injection* = SFT on teacher reasoning traces (Spatial Reasoning Distillation, filtered "reasoning bottleneck samples"). Stage 2 *Deliberation Enhancement* = RL with RLOO.
- *Sub-goal Guidance*: an LLM judge scores the sub-goal written in the agent's reasoning against the ground-truth sub-goal (score/10). This reward is applied **only when action parameters are wrong, with weight 0.2**.
- *Error Recovery scenarios*: built from "prone-to-error" steps (base success strictly between 0 and 1), with "Error Escape" (go back) and "Back on Track" variants.
- **No ablation table**: gains of each component are not reported.

**UI-R1-3B (Qwen2.5-VL-3B)** — [arXiv 2503.21620v4](https://arxiv.org/html/2503.21620v4); **[peer] AAAI 2026**, Proc. AAAI 40(21):17608–17616 ([AAAI page](https://ojs.aaai.org/index.php/AAAI/article/view/38816))
- New: rule-based reward R = R_type + R_coord (click inside gt box) + R_format, GRPO, only **136** mobile training samples.
- AC (Table 4, type / grounding acc.): base Qwen2.5-VL-3B 79.3 / 72.3 → UI-R1-3B 94.3 / 82.6 (avg 75.8 → 88.5). SFT baselines on 76K samples: OS-Atlas-4B 91.9 / 83.8, OS-Atlas-7B 93.6 / 88.0. No SR column.
- UI-R1-E (efficient) = DAST length reward then NOTHINK. Table 5 (ScreenSpot-V2 / -Pro avg): THINK V1 85.4 / 17.8 · THINK V2 85.7 / 29.8 · NOTHINK 86.4 / 32.1 · DAST+NOTHINK 89.5 / 33.5. Authors: "Reasoning is not essential for simpler tasks, such as GUI grounding"; open question for planning. Appendix B.1 claims reasoning beats direct output by ~6% (not tabulated) ⇒ internal inconsistency.

**GUI-G1-3B (Qwen2.5-VL-3B, ~17.5K grounding samples)** — [arXiv 2505.15810v2](https://arxiv.org/html/2505.15810v2); **[peer] NeurIPS 2025** ([proceedings](https://papers.neurips.cc/paper_files/paper/2025/hash/89dcbea9f19960edd7765068adb13b1d-Abstract-Conference.html))
- Longer reasoning chains "consistently degrade grounding accuracy" (Fig. 2, no exact values in text); InfiGUI-R1-3B outputs ~107–114 tokens vs GUI-G1-3B ~37–39 (Table 7).
- Fixes: Fast-Thinking template (no `<think>`); box-size regulariser against reward hacking (R_Hit + 0.25·R_IoU + 0.125·R_Box); remove GRPO 1/|o| length bias; difficulty weighting.
- ScreenSpot avg (Table 2): standard GRPO 82.3 → Max_Tokens 83.2 → + difficulty weighting 83.3. Final: ScreenSpot 90.3, ScreenSpot-Pro 37.1 (InfiGUI-R1-3B 87.5 / 35.7; UI-R1-3B SS-Pro 17.8).
- Limitation stated by authors: does **not** cover action prediction (no AC evaluation).

**GUI-Shift (self-supervised RL, inverse dynamics)** — [arXiv 2505.12493v3](https://arxiv.org/html/2505.12493v3) [preprint]
- Reasoning ablation (Table 3, EM, 2K samples). Qwen2.5-VL-7B without/with reasoning: AC-Low 90.6 / 88.2 · **AC-High 70.4 / 69.0** · Odyssey 54.8 / 51.6. InternVL3-8B: AC-Low 89.3 / 87.8 · **AC-High 58.2 / 50.3** · Odyssey 21.4 / 16.2.
- Dropping reasoning cut training time 17 h → 9 h (Qwen2.5-VL-7B) and 15 h → 7 h (InternVL3-8B).

**GUI-Libra (Qwen2.5-VL-3B/7B, Qwen3-VL-4B/8B)** — [arXiv 2602.22190v2](https://arxiv.org/html/2602.22190v2) [preprint]
- Claims SFT with long CoT traces "causes a substantial drop" in grounding (ScreenSpot-v2, Fig. 4); fix = *action-aware SFT* (mix reasoning-then-action with direct-action data, reweight action/grounding tokens) + KL-regularised "partially verifiable" RL with success-adaptive down-weighting of negative gradients.
- AndroidControl-v2 step accuracy, base → GUI-Libra (Table 3), High / Low: Qwen2.5-VL-3B 36.4 → 57.3 / 71.1 → 85.9; 7B 46.5 → 59.3 / 67.8 → 85.2; Qwen3-VL-4B 49.3 → 62.3 / 78.9 → 86.4; Qwen3-VL-8B 54.8 → 64.3 / 77.6 → 88.9. These are vs base, not vs an SFT model.
- Claims offline step metrics are weak predictors of online success under partial verifiability (several actions correct, one labelled).

**Zhang, Gao, Xu — "Does Chain-of-Thought Reasoning Help Mobile GUI Agents? An Empirical Study"** — **[peer] Findings of ACL 2026**, pp. 7981–7996 ([ACL Anthology](https://aclanthology.org/2026.findings-acl.392/))
- Six base-vs-reasoning model pairs: reasoning gives "marginal improvements" and sometimes hurts; the two types fail on different tasks so effects offset. A search snippet of the arXiv version says Gemini-Thinking is ~0.8 points above non-thinking on AC action accuracy [snippet] ([arXiv 2503.16788](https://arxiv.org/html/2503.16788v1)).

**AgentCPM-GUI (MiniCPM-V, 8B)** — [arXiv 2506.01391](https://arxiv.org/pdf/2506.01391) [peer?: an ACL Anthology preview link `2025.emnlp-demos.12` came up for this query ([link](https://preview.aclanthology.org/ingest-emnlp/2025.emnlp-demos.12.pdf)); title on that page not opened]
- Thoughts are optional in its schema; SFT warm-up with thought data was "essential because without it, the model failed to generate reasoning traces during the RFT stage"; training solely on GUI data caused "mode collapse" during RFT (impoverished repetitive thoughts).
- Reward: −1 bad format, 0 wrong, 1 correct; POINT correct if inside gt box; GRPO.

**Other models in the requested list (venue and AC numbers)**
- GUI-Actor (Microsoft) **[peer] NeurIPS 2025** ([poster](https://neurips.cc/virtual/2025/poster/119841)): attention-based action head that aligns an `<ACTOR>`-style token with visual patches, proposes several regions in one pass, plus a separate verifier. ScreenSpot-Pro 42.2 (3B) / 44.6 (7B) without verifier; training only the head (~100M params for 7B) with frozen backbone is "comparable to previous SOTA" [snippet] ([arXiv 2506.03143](https://arxiv.org/abs/2506.03143)). No AC numbers found.
- Aguvis **[peer] ICML 2025** (PMLR 267) ([PMLR](https://proceedings.mlr.press/v267/xu25ae.html)). OS-Atlas **[peer?] ICLR 2025** and ShowUI **[peer?] CVPR 2025** per a community list ([OSU GUI-Agents list](https://osu-nlp-group.github.io/GUI-Agents-Paper-List/papers/aguvis-unified-pure-vision-agents-for-autonomous-gui-interaction)); official pages not opened.
- UI-TARS: cited as "arXiv preprint, 2025" in AgentCPM-GUI's bibliography ([AgentCPM-GUI refs](https://arxiv.org/pdf/2506.01391)); AC numbers only via other papers' tables (above).
- UI-Venus-Navi (tech report, [arXiv 2508.10833](https://arxiv.org/abs/2508.10833v2), [preprint]): AC-High type / SR 86.5 / 76.1 (7B), 85.9 / 77.2 (72B); AC-Low SR 92.4 / 92.9; UI-TARS-72B AC-High SR 74.7 [snippet, from the HF model card](https://huggingface.co/inclusionAI/UI-Venus-Navi-72B).
- GUI-R1, SE-GUI, GUI-G², InfiGUIAgent: venue not verified in this pass ⇒ treat as preprint until checked.

### Inferences
- [suy] The R1 wave's gains come from a **verifiable action reward** (point-in-box), not from reasoning. The project's reward is text similarity to a human sentence, which gives no direct signal about which element was chosen. This is the largest structural difference between them and us.
- [suy] For a 3B model on static, single-step decisions the evidence leans against adding a think segment: four independent sources (UI-R1-E, GUI-G1, GUI-Shift Table 3, GUI-Libra) point the same way, and the Findings-ACL 2026 study finds only marginal gains. InfiGUI-R1's 71.1 cannot be attributed to reasoning (no ablation, AC in training).
- [suy] Cost on our hardware: GUI-Shift's reasoning roughly doubled training time (17 h → 9 h without). Our GRPO runs already take 20–24 h on T4, so a think segment would likely push one run toward ~40 h (two Kaggle sessions).
- [suy] InfiGUI-R1's Sub-goal Guidance is the closest published analogue of the project task: an LLM-judged reward on a natural-language sub-goal, i.e. what our model outputs. They use it only as a 0.2-weight consolation reward when the action is wrong. The main signal still comes from the action. This matches the project's experience: text-similarity rewards alone land within ~1 point of each other (58.8–61.2; [HUONG_DA_THU.md §2d–2e](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)).

### Gaps
- No paper found with a clean think vs no-think ablation **on AC-High at 3B** after AC SFT. GUI-Shift's ablation is 7B/8B and starts from the raw base.
- Venues of InfiGUI-R1, GUI-R1, SE-GUI, GUI-G², InfiGUIAgent, BTL-UI not verified; UI-Venus AC numbers come from the model card via snippet.
- GUI-Libra's action-aware-SFT ablation numbers (Section 6.3) and SFT-only vs SFT+RL on AC were cut off in the fetch.

---

## Q2. World-model / consequence-prediction auxiliaries: measured gains for action selection

### Takeaway
Two families exist. (1) **Inverse dynamics**: given screen before and after, predict the action. Trained alone with
GRPO on 2K pairs it gives large gains over raw bases on AC-High (+7 to +11 EM). As a continued-pretraining objective
before fine-tuning it gives ~+1. (2) **Forward dynamics**: predict the next screen. As a training objective it is
neutral or negative on AC (forward-only −0.6; training on imagined trajectories −11.5). It helps mainly at inference
as lookahead over candidates, which costs one world-model call per candidate.

### Cited Findings
**GUI-Shift (K-step GUI transition = inverse dynamics, GRPO, rule reward, no instructions)** — [arXiv 2505.12493v3, Table 1](https://arxiv.org/html/2505.12493v3) [preprint]
- Task: model sees two GUI states (k steps apart) and predicts the first action that caused the change. Data from existing trajectories or exploration; 2K samples per k. Filtering keeps pairs with both correct and incorrect sampled responses (N=8).
- AC TM / EM, base → GUI-Shift: Qwen2.5-VL-7B AC-Low 94.9 / 83.8 → 98.0 / 90.6; **AC-High 72.9 / 59.2 → 85.9 / 70.4** (k=1). InternVL3-8B AC-High 71.5 / 49.8 → 78.5 / 56.6 (k=4). MiMo-VL-7B-SFT AC-High 75.2 / 63.1 → 87.2 / 73.4. MiMo-VL-7B-RL 76.5 / 64.6 → 86.9 / 71.7. GUI-Odyssey EM falls for both MiMo variants (62.0 → 60.7; 63.1 → 59.5).
- Used **alone** as one-stage GRPO fine-tuning, not as an auxiliary or pretraining stage. A search summary says k=4 scored highest on AC-High but hurt grounding [snippet] ([PDF](https://arxiv.org/pdf/2505.12493v3)).

**State Transition Pretraining, STP (joint inverse + forward, continued pretraining then trajectory FT)** — [arXiv 2607.24112, Table 2](https://arxiv.org/html/2607.24112v1) [preprint]
- Backbone BAGEL (MoT, ~7B active / ~14B total). Transitions: 320K desktop, 67K AC, 95K Odyssey.
- AC-High Type / Grounding / SR: FT without STP 86.3 / 68.2 / 71.1 → FT with STP 87.1 / 69.5 / 72.0 (**+0.9 SR**). Odyssey SR 76.8 → 77.4.
- Ablation (Fig. 5 text): inverse-only **+0.3**, forward-only **−0.6** step accuracy vs baseline on AC; joint is best.

**"How Mobile World Model Guides GUI Agents?"** — [arXiv 2605.10347v2](https://arxiv.org/html/2605.10347v2) [preprint]
- Compares four next-state formats: delta text, full text, diffusion image, renderable code (Code2Image).
- *Prior perception* (predicted next state per candidate fed back before choosing), offline AC-style splits (Table 4, overall step acc.): Qwen3-VL-8B 66.61 → 67.59 (Code2Image), 67.42 (full text), 67.27 (delta text), 62.05 (diffusion); PASS@3 ceiling 69.55. MAI-UI-8B 64.43 → 65.51. Gains on AC ≈ +1; diffusion hurts (−4.56).
- AITZ (Table 7, Qwen3-VL-8B step acc.): base 55.99; self-reflection 56.75–61.45; entropy-gated reflection 60.87–61.26; prior with greedy element selection 67.69–70.39 (Qwen selector), 74.95–79.03 (Gemini 3-Flash selector).
- *Training on world-model-imagined trajectories* (Qwen3-VL-8B, Code2Image as environment): **AC offline step acc. 40.2 → 28.7; click acc. 39.4 → 20.7**; AndroidWorld SR 40.1 → 45.0 (41.6 with longer training).
- Conclusion: world models work better "as prior perception or training supervision" than as "universal post-hoc verifiers". No auxiliary next-state loss inside the policy is tested.

**Other world-model papers (abstract-level only)**
- Latent World Action Model ([arXiv 2610.14228](https://arxiv.org/abs/2610.14228), [preprint]): auxiliary transition head predicts the latent of the next state under the annotated action, plus action-aware contrastive loss against an identity shortcut. Reports up to +31.9% (offline) / +40.6% (online) **relative** success vs pixel-space world models, latency −98.9%. No ablation vs the same model without the head in the abstract.
- WM-R1 ([arXiv 2608.27508](https://arxiv.org/abs/2608.27508), [preprint]): world model replaces the environment during RL rollouts, consequence prediction is embedded in the reasoning, reward includes "world-model utilisation"; 2,000 hard tasks. Abstract claims it beats GRPO-only and inference-time simulation baselines but gives no numbers.
- MobileDreamer ([arXiv 2601.04035](https://arxiv.org/html/2601.04035v1), [preprint]): text sketch world model + rollout lookahead; AndroidWorld +5.25% [snippet]; no AC result seen.
- Code2World ([arXiv 2602.09856](https://arxiv.org/pdf/2602.09856), [preprint]): next screen as renderable HTML, data from AC trajectories, evaluated on AC-High [snippet]; numbers not read.
- Falcon-UI ([arXiv 2412.09362](https://arxiv.org/html/2412.09362v1), [preprint]): instruction-free pretraining (Insight-UI, 312K domains) including transition formats ("infer the action linking each screen pair"); 7B, fine-tuned on AITW/AITZ/AC/Mind2Web; AC numbers not seen [snippet].
- AitZ / Chain-of-Action-Thought ([arXiv 2403.02713](https://arxiv.org/abs/2403.02713); cited as Findings of ACL-family 2024 in [AgentCPM-GUI refs](https://arxiv.org/pdf/2506.01391), [peer?]): CoAT = previous-action description + screen description + action thinking + **outcome of the chosen action**; fine-tuned AUTO-UI-base (1B) "on-par" with CogAgent-18B. Component ablation not read.

### Inferences
- [suy] For an **already AC-fine-tuned** model the realistic size of a world-model auxiliary is the STP number (~+1 SR at 14B), not the GUI-Shift number (+11 EM from a raw base). Our S1 has seen 64.5K AC training steps ([CLAUDE.md, DỮ LIỆU](/mnt/d/Master/Thesis/CLAUDE.md)), so we sit in the STP regime.
- [suy] Forward prediction as a *training* signal is the weakest variant: forward-only −0.6 (STP) and imagined trajectories −11.5 on AC (2605.10347). Inverse dynamics is the side with positive evidence.
- [suy] Inference-time lookahead (prior perception) needs one next-state prediction per candidate element plus a selector. It is a test-time decoder, not a trained component, and the project's two-pass / selector attempts already failed (ECGR, selector, TAGE; [HUONG_DA_THU.md §2c](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)).

### Gaps
- No paper found that adds a next-screen auxiliary loss to a ≤4B policy and ablates it on AC after AC SFT.
- GUI-Shift Table 3 rows "Task Instruction" / "Step Instruction" (same 2K samples, annotated) were not extracted, so the transition-vs-annotation comparison at equal data is unknown.
- Code2World's and Falcon-UI's AC numbers not read.

---

## Q3. Components that specifically reduce wrong-element errors: gains and costs

### Takeaway
Element-level components with measured gains are almost all on the **grounding** side (instruction → element):
coordinate-free attention heads (GUI-Actor), element-wise contrastive training with model-mined hard negatives
(ConClick), box-size and difficulty-aware rewards (GUI-G1). Our error is the **decision** side (goal + screen → which
element), so they do not transfer directly. Each indirect transfer maps onto an approach the project already tried.

### Cited Findings
- **ConClick** ([arXiv 2610.13268](https://arxiv.org/abs/2610.13268), [preprint], Oct 2026): across 10 grounding models and 5 datasets "most incorrect clicks land on non-target interface elements, often the same distractors across models". ConClick-Data has 4,292 target–distractor pairs (negatives = wrong predictions of other grounders matched to OmniParser-v2 elements, plus extra negatives mined during training [snippet]). Listwise ranking + pairwise margin loss. Qwen3-VL-8B: ScreenSpot-Pro 54.71 → 66.03, MMBench-GUI L2 83.72 → 86.28, OSWorld-G 63.33 → 70.20; ReClick inference strategy +2.96 avg more.
- **GUI-Actor** ([NeurIPS 2025](https://neurips.cc/virtual/2025/poster/119841)): coordinate-free attention action head + verifier over candidate regions; ScreenSpot-Pro 42.2 / 44.6 (3B / 7B, no verifier); head-only training (~100M params, 7B) competitive [snippet].
- **GUI-G1** ([NeurIPS 2025](https://arxiv.org/html/2505.15810v2)): box-size reward hacking (R_Hit → boxes too small, R_IoU → too large) fixed with R_Box; difficulty weighting adds +0.1 ScreenSpot (83.2 → 83.3).
- Hard-negative sources in other 2025–26 work [snippet]: annotated non-target elements with a REJECT target (PreView, [arXiv 2610.33645](https://arxiv.org/pdf/2610.33645)); OmniParser elements + policy-rollout actions that diverge from gt, ~25 per sample (BBCritic, [arXiv 2605.14311](https://arxiv.org/pdf/2605.14311)); swap in another candidate box from the same image, noting random negatives are easy ([arXiv 2511.08172](https://arxiv.org/pdf/2511.08172)).
- **InfiGUI-R1 error-recovery data** ([arXiv 2504.14239](https://arxiv.org/html/2504.14239v1)): selects steps where base success is strictly between 0 and 1. No ablation.
- **AndroidControl-Curated** ([arXiv 2510.18488](https://arxiv.org/abs/2510.18488), [preprint]): AC has "ambiguities and factual errors"; best models "capped at around 60%" on complex tasks rise to "nearing 75% (15% improvement)" after curation; Magma-R1-3B post-trained on 2.4K curated samples (~60 H20-hours) is claimed comparable to Qwen3-VL-235B.
- **Project mapping** ([HUONG_DA_THU.md §2b–2c](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)):
  - GUI-Actor-like attention token ≈ PATA-C1 (TARGET token + localizer + bridge). The localizer learned (hit 52% vs 5%), but toggling the bridge gave only +0.17 exec [val].
  - Candidate list + selection head ≈ `gui_sel`: exec 56.13, abstains too often.
  - Element-contrastive pairs ≈ DCRP (G0 ceiling +0.97 < 3.0), MIN-ONPOLICY (eligibility 3.3%) and GA-DPO (no shared signal, pair acc 0.46).
  - Hard-step curricula ≈ DAPO dynamic sampling: 60.03, loses to ck500 ([report/320 §32](/mnt/d/Master/Thesis/report/320_VIEC_CAN_CAP_NHAT_LUAN_VAN_23_10.md)).

### Inferences
- [suy] ConClick's finding that wrong clicks hit the *same plausible distractors* across models parallels the project's 68.6% "real string of the wrong element". In both, the model sees the right kind of element and picks a sibling. The published fix needs an element-level target (box), which our output does not have.
- [suy] A sentence-level contrastive version (gold instruction vs instructions naming distractors) is a repeat of DCRP / GA-DPO unless the negatives change. A concrete new difference would be negatives built from **the policy's own sampled instructions that the grounder maps to a different element**: ConClick mines negatives from model errors, not from layout. Even then the project's 9-sample oracle (79.1% vs greedy 63.5%, [val]) needs a reliable picker, and GA-DPO showed that "beats greedy" samples share no common signal.
- [suy] AC-Curated suggests part of "wrong element" is label ambiguity (several valid elements, one labelled). Our exec uses the gold point and Voronoi, so it inherits this ceiling. This affects how much any element-choice component can show.

### Gaps
- No component in 2024–26 found that targets the decision-side wrong-element error for a model whose output is text (not coordinates).
- ConClick negative-mining details and any AC numbers not read (abstract only).
- GUI-Actor AC/AndroidWorld numbers not found.

---

## Q4. Which components can be expressed when the output is an NL instruction? Transferability and risk of "declaration does not reach the sentence"

### Takeaway
The safest transfer keeps the **auxiliary output in the same form as the main output**: a natural-language step
instruction, not a coordinate, tag or hidden state. The project's failures (`<desc>`, `<point>`, TARGET token, role/zone
gates) all supervised a channel separate from the sentence. Ranked by evidence and risk, only **inverse-dynamics /
hindsight instruction training** is untried in the project, fits a 3B QLoRA on T4, and keeps the output form. It is
still likely to yield about +1 point after AC SFT, not +10.

### Cited Findings
- Project failure pattern: GRPO on a self-declared `<point>` raised declaration accuracy +2.56 (p=1e−8) but exec only +0.02; 66.7% of declaration changes never reached the sentence (transfer coefficient 0.028). The S2 `<desc>` prefix cost −1.93 exec ([HUONG_DA_THU.md §2b](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)).
- Inverse dynamics trained alone, output = action, improves forward policy on AC-High by +7.1 to +11.2 EM over bases (GUI-Shift Table 1, [arXiv 2505.12493v3](https://arxiv.org/html/2505.12493v3)); joint transition pretraining adds +0.9 SR after FT (STP, [arXiv 2607.24112](https://arxiv.org/html/2607.24112v1)).
- Reasoning before the answer: −1.4 (Qwen 7B) and −7.9 (InternVL3-8B) EM on AC-High in GUI-Shift Table 3; CoT SFT hurts grounding (GUI-Libra); fast-thinking better (GUI-G1, UI-R1-E).
- An LLM-judged sub-goal reward exists only as a 0.2-weight fallback in InfiGUI-R1 ([arXiv 2504.14239](https://arxiv.org/html/2504.14239v1)).
- CoAT includes the "outcome of the chosen action" as part of the annotated chain ([AitZ](https://arxiv.org/abs/2403.02713)).
- Training on imagined (world-model) trajectories hurt AC click accuracy 39.4 → 20.7 ([arXiv 2605.10347](https://arxiv.org/html/2605.10347v2)).

### Inferences — candidate table for the project (all [suy])

| candidate | how expressed in an instruction generator | evidence for gain (after SFT) | risk "does not reach sentence" | overlap with failed directions | fit 3B QLoRA T4, 3 months |
|---|---|---|---|---|---|
| **A. Hindsight inverse-dynamics instruction** (GUI-Shift / STP inverse side) | Extra task: input = screen_t **and** screen_{t+1} (+ goal, history), target = the same human `step_instructions`. Multi-task SFT from S1, then the usual GRPO+SPICE. Variant: GRPO on the inverse task with the existing text reward. Variant 2: a privileged teacher (sees next screen) distils into the forward student. | Medium. +0.3 inverse-only and +0.9 joint after FT (STP, 14B); +7 to +11 only from raw bases (GUI-Shift). | **Low**: auxiliary output is the same sentence in the same vocabulary, not a separate channel. Main risk is the other direction: the inverse task is easier (the change reveals the element) and may not teach the forward decision. | Not in HUONG_DA_THU. Retrieval/RA-SFT and two-pass/editor are different mechanisms. | Good. 2 images per sample roughly doubles visual tokens. AC train episodes should contain the next screenshot; **must verify** in `harness/dg1_cache/train_ac/` (episode last step has no "after" screen). |
| B. Forward consequence auxiliary (predict delta-text of next screen) | Separate prompt "what will change if you do X", target from a labeller VLM; or append a consequence clause (changes the target, hurts text metrics) | Weak: forward-only −0.6 (STP); delta-text as prior +0.66 on AC (Qwen3-VL-8B) | Medium–high: a separate text channel, like `<desc>` | Partly like S2 (extra target) | Needs a labeller for next-screen text; cost high |
| C. Think → instruction GRPO (reward only on final sentence) | `<think>` free text, then the instruction; SPICE on the instruction | Negative or neutral in all controlled ablations found | **High**: same structure as S2 (intermediate before sentence); 3B models also lose grounding with long CoT (GUI-G1, GUI-Libra) | Not tried as free-form, but S2 is the structured analogue | Poor: ~2× rollout time (GUI-Shift 17 h vs 9 h) ⇒ ~40 h per run |
| D. Action-centric verifiable reward | Map instruction → element by a referee, reward if it is the gold element: (i) a frozen grounder ≠ the scoring UGround; (ii) OCR/a11y string match of the named target vs the gold box | Strongest in the literature (UI-R1: 136 samples, grounding 72.3 → 82.6 vs base; all R1 papers rely on it) | Low: reward acts on the sentence itself | (i) Phi-4 listener reward (288) failed the +0.5 val sieve, and the project chose "no grounder in reward" against Goodhart. (ii) `ten_loai` reward written but not trained; gold name F1 only 0.57 ⇒ noisy; RGTC Gate B coverage 10.3%. | Feasible, but needs a new concrete difference vs 288 (e.g., different grounder family, reward only on the element-identity bit) |
| E. Element-contrastive / hard negatives (ConClick) | Likelihood margin gold sentence > sentences naming distractors | Large on grounding benchmarks (SS-Pro +11.3, 8B), none on decision tasks | Low (sentence level) | **Repeat** of DCRP / GA-DPO / MIN-ONPOLICY unless negatives come from on-policy grounder-mapped errors | Feasible |
| F. Attention action head (GUI-Actor) | Target token attends to gold element patches | Grounding only | **High**: PATA-C1 showed the head learns but the sentence ignores it | **Repeat** of PATA-C1 | — |
| G. Reflection / self-correction | Second pass rewrites the instruction | ~+1 (plain self-reflection, AITZ) to +5 (entropy-gated) | Medium | **Repeat** of ECGR, TAGE (−0.43) | Inference cost ×2 |
| H. Hard-step curriculum (0 < success < 1) | Re-weight GRPO prompts by S1 sample hit rate | +0.1 (GUI-G1 difficulty weighting, ScreenSpot); InfiGUI-R1 no ablation | Low | Close to DAPO dynamic sampling (no gain) | Cheap, but small expected effect |

- [suy] Why A is the only candidate with low "reach" risk and no overlap: the auxiliary target *is* the sentence. Any gradient from it lands on the same tokens that exec reads. Every failed project component instead routed information through a side channel (tag, coordinate, hidden token, gate) that the decoder could ignore.
- [suy] Honest expectation for A: STP's +0.9 is from a 14B model with 67K AC transitions on top of trajectory FT, close to our setting except size. This is below the project MDE (~2.1). It would be one more "group-leading, not significant" result unless combined with D.
- [suy] A + D combined is the only pairing that attacks both halves: A teaches which element produces which change, D rewards naming the right element. D needs a concrete answer to the 288 failure and the Goodhart objection before it can be proposed (rule 1 in HUONG_DA_THU).
- [suy] Novelty phrasing: inverse-dynamics training itself is not new (GUI-Shift, STP, Falcon-UI). A defensible narrow claim would be "inverse-dynamics supervision expressed in the same natural-language output space as the generator's target". Check against CLAUDE.md banned words ("đầu tiên", "novel", "cơ chế mới").

### Gaps
- No published work trains an instruction **generator** (output = NL for another agent) with any of these components; all transfers are inferences.
- Whether the AC train cache has the next screenshot for every step was not checked in this research pass.
- No evidence on whether inverse-dynamics training helps the *element-choice* part specifically, as opposed to action type. GUI-Shift reports TM and EM only.

---

## Q5. Typical size of RL-after-SFT gains on AndroidControl for 2–8B models

### Takeaway
Once a model is already SFT-trained on AC data, published RL gains on **AC-High** (goal-level, the setting closest
to ours) run from about −0.3 to +5 points. The often-quoted +10 to +20 point gains are measured against
**un-fine-tuned** bases. The project's ck500 − S1 = +1.55 exec, and the RL grid's 58.8–61.2 spread, sit inside this
range.

### Cited Findings
- **AgentCPM-GUI 8B, SFT → RFT (GRPO)** (Table 4, TM / EM): AC-Low 87.6 / 83.1 → 94.4 / 90.2 (EM +7.1); **AC-High 78.6 / 69.5 → 77.7 / 69.2 (EM −0.3)**; GUI-Odyssey EM 66.7 → 75.0; AITZ EM 61.1 → 76.4; CAGUI 91.5 → 91.3. Authors: on AC-High and CAGUI "the SFT-only model already performed competitively or even slightly better … additional reinforcement may yield limited benefit" — [arXiv 2506.01391](https://arxiv.org/pdf/2506.01391).
- **BTL-UI**: AC-High SR with SFT only 60.6; RFT without Blink data 65.6 (+5.0) [snippet] — [arXiv 2509.15566](https://arxiv.org/pdf/2509.15566). Model size and venue not checked.
- **MobileRL** (7B / 9B): AC-High table with and without RL; RL "slightly lowers" scores; table captions possibly mislabelled [snippet] — [arXiv 2509.18119](https://arxiv.org/pdf/2509.18119).
- **Gains vs raw base (not after SFT)**: GUI-Libra AC-High +9.5 to +20.9 step acc. ([Table 3](https://arxiv.org/html/2602.22190v2)); GUI-Shift AC-High EM +7.1 to +11.2 ([Table 1](https://arxiv.org/html/2505.12493v3)); UI-R1 AC grounding +10.3 (72.3 → 82.6) with 136 samples ([Table 4](https://arxiv.org/html/2503.21620v4)).
- **Auxiliary pretraining after FT**: STP +0.9 SR on AC-High (14B MoT) ([Table 2](https://arxiv.org/html/2607.24112v1)).
- **Label-noise ceiling**: AC-Curated reports ~60% → ~75% on complex tasks after fixing ambiguities ([arXiv 2510.18488](https://arxiv.org/abs/2510.18488)).
- **Project**: ck500 − S1/101 +1.55 [+0.80; +2.33]; seed 202 +0.31 ns; whole RL/reward grid 58.79–61.21; A/A rerun of the same recipe 59.74 ([CLAUDE.md](/mnt/d/Master/Thesis/CLAUDE.md), [HUONG_DA_THU.md §1, §2d](/mnt/d/Master/Thesis/report/HUONG_DA_THU.md)).

### Inferences
- [suy] Calibration for the defence: "RL after SFT gives ~0 on AC-High" has a published precedent (AgentCPM-GUI, −0.3 EM, 8B). This supports the project's finding that the RL algorithm and reward grids land within ~1 point. It is a domain property, not only a weakness of our setup.
- [suy] Large published RL gains arise where SFT data is small or absent (UI-R1, GUI-Shift, GUI-Libra vs base) or on datasets with less training data (AITZ +15.3, Odyssey +8.3 in AgentCPM). A component that adds a **new information source** (e.g., inverse-dynamics pairs from next screens) is more likely to move AC-High than a new RL algorithm on the same 1,000 prompts.
- [suy] Expectation for any new component on our setup: +0.5 to +2 exec, comparable to the MDE (~2.1). Plan to report it as "group-leading" unless two seeds both clear the MDE.

### Gaps
- BTL-UI and MobileRL numbers come from search snippets; their tables were not opened.
- No 3B model with a published SFT-vs-SFT+RL ablation on AC-High was found (AgentCPM is 8B; InfiGUI-R1-3B gives no ablation).
- Published metrics use gold coordinates/boxes. None reports a grounder-mediated metric like exec, so the point size of gains cannot be mapped one-to-one onto exec.
