# Saturation of next-step prediction on AndroidControl-style data: size, rank, data, epochs, distillation

Read on 13/12/2026 from the arXiv HTML tables. HL = High-Level (goal only), LL = Low-Level (step text given). "Ratio" and all differences are my arithmetic. Venue tags: [V] = official proceedings page opened; [A] = venue declared by the authors in the arXiv comment field; [P] = preprint, or venue not verified.

## 1. HL and LL step accuracy after fine-tuning: does HL/LL plateau?

### Takeaway
On the original test set, fine-tuned models sit at HL/LL of about 0.76 to 0.89 (one outlier at 0.71). Within one family, moving up to 32B or 72B adds only 0.01 to 0.05 to the ratio. The best HL at 72B is 74.7 to 79.4. Our 0.80 is a normal value for a 2B to 7B model.

### Cited Findings

| model (size) | HL | LL | ratio | AndroidControl (AC) in training | source |
|---|---|---|---|---|---|
| PaLM 2S, LoRA r4, all data | 65.6 | 81.8 | 0.80 | 13,604 episodes, HL+LL | [AC paper, Table 4, 500 steps](https://arxiv.org/html/2406.03679), NeurIPS 2024 D&B [A] |
| PaLM 2S, LoRA r64, all data | 71.5 | 86.6 | 0.83 | same | same |
| InternVL-2 4B, SFT | 66.72 | 80.10 | 0.83 | supervised fine-tuning on the benchmark | [OS-Atlas, Table 5](https://arxiv.org/html/2410.23218), [ICLR 2025](https://iclr.cc/virtual/2025/poster/28423) [V] |
| Qwen2-VL 7B, SFT | 69.72 | 82.56 | 0.84 | same | same |
| OS-Atlas 4B / 7B, SFT | 67.54 / 71.17 | 80.64 / 85.22 | 0.84 / 0.84 | same, plus grounding pre-training | same |
| Aguvis 7B / 72B (OOD subset) | 61.5 / 66.4 | 80.5 / 84.4 | 0.76 / 0.79 | yes, mixed | [Aguvis, Table 3](https://arxiv.org/html/2412.04454), ICML 2025 [A] |
| UI-TARS 2B / 7B / 72B | 68.9 / 72.5 / 74.7 | 89.3 / 90.8 / 91.3 | 0.77 / 0.80 / 0.82 | yes, plus private data | [UI-TARS, Table 8](https://arxiv.org/html/2501.12326) [P] |
| AgentCPM-GUI 8B, SFT / after RL | 69.5 / 69.2 | 83.1 / 90.2 | 0.84 / 0.77 | yes, mixed | [Tables 3 and 4](https://arxiv.org/html/2506.01391) [P] |
| InfiGUI-R1 3B | 71.1 | 92.1 | 0.77 | 10k + 2k trajectories | [Table 3](https://arxiv.org/html/2504.14239) [P] |
| UI-Venus-Navi 7B / 72B | 76.1 / 77.2 | 92.4 / 92.9 | 0.82 / 0.83 | yes, 350k mixed samples | [Table 11](https://arxiv.org/html/2508.10833) [P] |
| ScaleCUA 3B / 7B / 32B | 70.3 / 74.8 / 75.9 | 84.1 / 86.0 / 85.7 | 0.84 / 0.87 / 0.89 | yes, mixed | [Table 9](https://arxiv.org/html/2509.15221), [ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/666c1861d709bd84e20b6e0e02a2c223-Abstract-Conference.html) [V] |
| Ferret-UI Lite 3B | 68.9 | 86.6 | 0.80 | not checked | [Table 2](https://arxiv.org/html/2509.26539) [P] |
| LAMO 3B (LoRA r128, 1 epoch, then RL) | 65.5 | 92.1 | 0.71 | yes, 160k mobile samples | [Table 2](https://arxiv.org/html/2604.13488), Findings of ACL 2026 [A] |

- HL only: GUI-Owl 7B 72.8, 32B 76.6 ([Table 6](https://arxiv.org/html/2508.15144) [P]). MAI-UI 2B 67.3, 8B 69.1, 32B 75.5 ([Table 7](https://arxiv.org/html/2512.22047) [P]).
- An independent re-run that excludes OPEN steps gives UI-TARS-7B-SFT 77.99/94.81 (0.82), UI-TARS-72B-SFT 79.37/95.05 (0.84), UI-Venus 7B 68.61/86.16 (0.80), UI-Venus 72B 73.53/85.20 (0.86) ([GUIEvalKit, Table 2](https://arxiv.org/html/2605.27134), ICML 2026 [A]).
- "AndroidControl-Low" in the OS-Atlas protocol gives the model both the step text and the goal ([Table 5 caption](https://arxiv.org/html/2410.23218)).
- RL raised AgentCPM-GUI LL by 7.1 points and changed HL by −0.3. The authors attribute this to SFT already being sufficient on AC-High ([section 4.3](https://arxiv.org/html/2506.01391)).

### Inferences
- **Click-only ratio.** Our metric covers click steps only. From the AC paper's r64 model, type recall on clicks × argument accuracy is 0.881 × 0.762 = 67.1 for HL and 0.933 × 0.856 = 79.9 for LL, ratio **0.84** (Tables 8 to 10; Tables 8 and 9 are averaged over four splits). This is the closest published analogue to our 0.80.
- Applying other models' ratios to our reference score of 75.7: UI-TARS-72B (0.82) gives about 62, UI-Venus-72B (0.83) about 63, ScaleCUA-7B (0.87) about 66, ScaleCUA-32B (0.89) about 67.
- The ratio can rise because LL is weak (ScaleCUA) and fall because LL is strong (LAMO, InfiGUI). On the cleaned 398-step set of section 2 it is only 0.67 to 0.72. Quote both numbers, not the ratio alone.

### Gaps
- Protocols are not interchangeable. UI-TARS-7B HL is 72.5 in its own report, 74.4 in AgentCPM-GUI, 77.99 in GUIEvalKit and 62.12 in [MIRAGE Table 1](https://arxiv.org/html/2606.04627). Compare within one table only.
- In GUIEvalKit Table 2 the UI-TARS-2B-SFT row equals the Qwen2.5-VL-3B row in five of six columns. This looks like a copying error, so I do not use it.
- The UI-Venus-1.5 and GUI-Owl-1.5 reports contain no AC table. No paper I opened reports human accuracy on HL.

## 2. Label ambiguity and errors

### Takeaway
Two audits put faulty AC steps at roughly 20 to 30%. Correcting labels moves HL by +3.1 to +6.2 points. Switching from point to box matching moves it more, by +6.9 to +11.5. Even after cleaning, the HL–LL gap stays large.

### Cited Findings
[AndroidControl-Curated, Table 2](https://arxiv.org/html/2510.18488) [P], Hard subset (= HL), success rate:

| model | original | + box matching | + corrected tasks | total |
|---|---|---|---|---|
| GUI-R1-3B | 41.5 | 49.4 (+7.9) | 54.4 (+5.0) | +12.9 |
| GUI-R1-7B | 46.3 | 53.2 (+6.9) | 57.5 (+4.3) | +11.2 |
| InfiGUI-R1-3B | 59.0 | 67.6 (+8.6) | 70.7 (+3.1) | +11.7 |
| Qwen3-VL-235B | 61.2 | 71.7 (+10.5) | 76.5 (+4.8) | +15.3 |
| Magma-R1-3B | 57.6 | 69.1 (+11.5) | 75.3 (+6.2) | +17.7 |

- The same paper gives **two inconsistent noise shares**. The introduction says "approximately 30%" of the benchmark. Section 3.4 says "over 70%" of samples: Unclear Task 24.13%, Multiple Valid Actions 8.12%, Wrong Ground Truth 37.63% (sum 69.88%).
- Correction targeted only steps that Qwen3-VL-235B, InfiGUI-R1 and GUI-R1 all failed. An LLM proposed fixes, and humans checked "a large, random sample" ([section 2.1](https://arxiv.org/html/2510.18488)).
- GUI-Libra reports "about 20% errors in action types and/or coordinates". A Qwen3-VL-32B consistency filter kept 398 of 500 steps ([Appendix C, Table 3](https://arxiv.org/html/2602.22190) [P]). On the cleaned set, HL/LL is GUI-Libra-3B 57.3/85.9, 7B 59.3/85.2, 8B 64.3/88.9, GPT-5 + UGround 61.3/86.2.
- On that set, HL Pass@4 exceeds Pass@1 by 9.8 points for the 3B and 6.3 for the 8B (same table).
- MobiBench finds 2.95 valid actions per step over 508 steps. Single-path scoring gave 16.18% task success against 32.27% from human judges and 33.97% with multi-branch scoring ([Table 4](https://arxiv.org/html/2512.12634) [P]). It does not use AC.

### Inferences
- The 24.13/8.12/37.63 split probably describes the flagged failures, not all steps, since only these were reviewed. The paper does not say so. **Do not cite "70% of AC is wrong".**
- The correction gain is biased upwards, because only failed items could be edited. Treat +3 to +6 as an upper range.
- GUI-Libra's filter tests action against step text. It removes wrong labels but not steps with several valid choices. That the HL–LL gap stays at 25 to 29 points there suggests wrong labels are not the main cause of it.
- LL at 72B stops at 91 to 95. So about 5 to 9% of steps fail even when the step is spelled out.

### Gaps
- Curated has other warning signs. The OS-Atlas-4B row (80.6 / 67.5) matches the original-benchmark numbers, so it seems not to have been re-scored. Qwen3-VL-235B scores higher on Hard (76.5) than on Easy (74.5). Magma-R1 was trained on 2,400 samples "selected from AndroidControl-Curated", and overlap with the test items is not discussed.
- I found no audit with two independent annotators on AC-High, so an irreducible ceiling cannot be quoted.

## 3. Same recipe, different backbone size

### Takeaway
From 3B to 7B the HL gain is usually +2 to +5 points. From 7B to 32B/72B it is another +1 to +6.

### Cited Findings

| recipe | small | 7B/8B | large | gain in HL |
|---|---|---|---|---|
| **GUI-Libra, Qwen2.5-VL 3B / 7B**, full tuning on 81K steps + RL ([Table 3](https://arxiv.org/html/2602.22190)) | 57.3 | 59.3 | – | +2.0 (n = 398) |
| GUI-Libra, Qwen3-VL 4B / 8B (same) | 62.3 | 64.3 | – | +2.0 |
| **ScaleCUA, Qwen2.5-VL 3B / 7B / 32B** ([Table 9](https://arxiv.org/html/2509.15221)) | 70.3 | 74.8 | 75.9 | +4.5, then +1.1 |
| UI-TARS 2B / 7B / 72B ([Table 8](https://arxiv.org/html/2501.12326)) | 68.9 | 72.5 | 74.7 | +3.6, then +2.2 |
| UI-AGILE 3B / 7B, RL on 9K ([Table 3](https://arxiv.org/html/2507.22025) [P]) | 56.9 | 60.6 | – | +3.7 |
| VeriGUI 3B / 7B ([Table 1](https://arxiv.org/html/2604.05477), ACL 2026 [A]) | 46.6 | 51.1 | – | +4.5 |
| GUI-R1 3B / 7B, RL on 3K ([Table 3](https://arxiv.org/html/2504.10458) [P]) | 46.55 | 51.67 | – | +5.1 |
| Plain SFT on the same 3K, Qwen2.5-VL 3B / 7B (same table) | 41.22 | 48.11 | – | +6.9 (zero-shot gap already +8.2) |
| PAL-UI 3B / 7B, SFT on AC only ([Table 1](https://arxiv.org/html/2510.00413) [P]) | 49.3 | 57.8 | – | +8.5 |
| UI-Venus 7B / 72B; Aguvis 7B / 72B; GUI-Owl 7B / 32B | – | 76.1; 61.5; 72.8 | 77.2; 66.4; 76.6 | +1.1; +4.9; +3.8 |

- Qwen2.5-VL without GUI-specific training is not monotone in size: HL 63.7 (3B), 60.1 (7B), 69.6 (32B), 67.4 (72B), as reproduced in [ScaleCUA Table 9](https://arxiv.org/html/2509.15221).

### Inferences
- The gain shrinks as training data grows: +5 to +8.5 with a few thousand samples or an unreported amount (PAL-UI), +2 to +4.5 with 80K steps or more. Our 64,567 steps fall in the second regime.
- Rescaled by 75.7/88, replacing 3B with 7B would give us roughly **+2 to +4 exec**.
- The binomial standard error on 398 steps is 2.5 points, so GUI-Libra's +2.0 is not significant alone.

### Gaps
- No paper trains Qwen2.5-VL 3B and 7B on AC with an SFT-only, sentence-output recipe. ScaleCUA and GUI-Libra are the closest.

## 4. Data size, LoRA rank, epochs

### Takeaway
Accuracy rises with the log of data, with no plateau in domain. Rank 64 beats rank 4 by about 5 HL points in domain but by nothing on unseen apps at full data. No public GUI study reports an epoch curve for HL.

### Cited Findings
AC paper, [Table 5](https://arxiv.org/html/2406.03679), PaLM 2S, HL (LL in brackets):

| episodes | r4, in-domain | r64, in-domain | r4, unseen app | r64, unseen app |
|---|---|---|---|---|
| 100 | 43.3 (58.6) | – | 42.4 | – |
| 1k | 53.2 (68.0) | 57.6 (72.3) | 49.0 | 51.1 |
| 10k | 63.9 (78.7) | 69.6 (81.9) | 55.2 | 57.7 |
| all (13.6k) | 65.5 (80.7) | **70.8** (83.2) | **58.7** | **58.5** |

- r64 minus r4 at full data: in-domain HL +5.3, LL +2.5; unseen app −0.2, unseen task −0.1, unseen category −0.8.
- The in-domain HL trend against log(data) has R² = 0.999. The authors extrapolate 1M episodes for 95% HL step accuracy in domain and 60M out of domain (sections 4.4, 4.5).
- A 7B study on 16 to 8,192+ episodes also finds near log-linear growth under SFT and RL, with RL clearly better on unseen apps ([GUIEvalKit/HyperTrack, section 2.2](https://arxiv.org/html/2605.27134)).
- Data filtering: removing low-quality steps (about half the data) raised HL by **+4.5** for a 3B SFT model ([GUI-Libra, section 6.5](https://arxiv.org/html/2602.22190)).
- In the same ablation, SFT for 2 epochs with full tuning took Qwen2.5-VL-3B from 36.4 to 45.7 HL, while RL variants with reasoning reached 49.8 to 57.0 (Table 9).
- Rank and epochs on text, Llama-2-7B ([LoRA Learns Less and Forgets Less](https://arxiv.org/html/2405.09673), TMLR 2024 [A], Tables S5 and S7):

| setting | 1 ep | 2 ep | 4 ep | 8 ep | 16 ep |
|---|---|---|---|---|---|
| code, r16 | 0.197 | 0.275 | **0.358** | 0.338 | 0.324 |
| code, r256 | 0.299 | 0.385 | **0.498** | 0.437 | 0.466 |
| math, r16 | 0.447 | 0.528 | **0.580** | 0.578 | 0.569 |
| math, r256 | 0.557 | 0.607 | 0.625 | **0.634** | 0.594 |

- On ScreenSpot-Pro with Qwen2.5-VL-7B, rank 2 / 8 / 32 gives 33.91 / 37.35 / 38.55 at the 1:5 ratio and 26.16 / 30.98 / 30.29 at 1:4 ([Table 8](https://arxiv.org/html/2512.19219) [P]; a visual-token-only LoRA variant, about 1,000 samples).
- [LoRA Without Regret](https://thinkingmachines.ai/blog/lora/) (blog, not reviewed): LoRA equals full tuning until the data exceeds adapter capacity. It cites 2 bits per parameter and about 1 bit per token as rules of thumb.

### Inferences
- **Memory capacity is not our bottleneck.** Our rank-8 adapter has 14,966,784 trainable parameters (project log, `report/110`). At about 2 bits each that is 30M bits, against well under 1M target tokens.
- That argument does not exclude a rank effect: r4 lost 5.3 points in domain although it also had spare memory by this count. Rank may change the rate of learning.
- The rank gain appears only in domain, which suggests that extra rank stores app-specific routes. Our test set shares the app distribution with training, so a gain is possible.
- On text, rank-16 models still improve from 2 to 4 epochs and decline later. Two epochs at rank 8 may therefore be slightly short. That is transfer from another domain, not GUI evidence.
- The slope is +12 HL per tenfold data (r64, 1k to 10k), so doubling the data gives about +3.6.

### Gaps
- I found no rank 8 versus 64 comparison for a 3B VLM on AC. Rank 4 versus 64 on PaLM 2S (text screen input, no confidence interval) is the only direct evidence. One 3B GUI grounding study searched ranks 32 to 256 and 1, 2, 4 epochs but prints no per-setting table ([Table 6](https://arxiv.org/html/2511.08172) [P]).

## 5. Distilling a larger model into a small one

### Takeaway
Against SFT on the same data, standard distillation gives about +1 to +4.5 points on general VLM benchmarks. The gain falls to +1 to +2 when the student is already close to the teacher. For GUI agents the large gains are on online or closed-loop tasks; on AC step accuracy the only number is +1.3 over the base model.

### Cited Findings

| study | teacher → student | SFT | distilled | gain |
|---|---|---|---|---|
| [LLaVA-KD, Table 2](https://arxiv.org/html/2410.16236), ICCV 2025 [A] | Qwen1.5 4B → 0.5B | 54.7 | 57.9 | +3.2 (10-benchmark avg) |
| same, Table 1 | Qwen2.5 3B (66.2) → 1.5B | 64.0 | 65.0 | +1.0 |
| [LLaVA-MoD, Table 6](https://arxiv.org/html/2408.15881) (venue not verified) | 7B → 1.8B MoE | 55.7 | 60.2 | +4.5 (7-benchmark avg) |
| [GenRecal, Table 8](https://arxiv.org/html/2506.15681) [P] | Qwen2-VL 72B → 7B, same 9M data | 66.3 | 67.7 logit KD; 72.3 own method | +1.4; +6.0 |
| same, Table 4 | 72B → Qwen2-VL-2B, LLaVA-KD recipe | 76.3 / 45.8 / 51.8 / 44.3 | 78.3 / 46.9 / 53.7 / 46.9 | about +1.9 avg |
| [VA-OPD, Table 1](https://arxiv.org/html/2605.21924) [P] | Qwen3-VL 8B → 2B, on-policy | 42.7 math / 63.7 visual | 45.4 / 64.6 plain; 48.3 / 66.1 own | +2.7 / +0.9; +5.6 / +2.4 |
| [VOLD, Table 3](https://arxiv.org/html/2510.23497), CVPR 2026 (CVF listing seen, not opened) | Qwen3-8B text → **Qwen2.5-VL-3B**, on-policy + RL | SFT+RL: MMStar 50.5, MathVista 58.4 | 55.2, 61.9 | +4.7, +3.5 over SFT+RL |
| [LiteGUI, Table 1](https://arxiv.org/html/2605.07505) [P] | Qwen3-VL 32B → 2B, on-policy | Lite-Bench 37.96; ScreenSpot-Pro 31.56 | 51.47; 41.87 | +13.5; +10.3 (but only +1.7 over the untrained base, 40.16) |
| [UI-MOPD, Table 3](https://arxiv.org/html/2607.04425) [P] | 32B → 8B, on-policy, **AC subset** | 75.86 (base 78.73) | 78.64 one teacher; 80.05 own | +2.8; +4.2 (over base −0.1; +1.3) |

- [GKD](https://arxiv.org/html/2306.13649) (ICLR 2024 [A]) starts from SFT students and a 3B T5 teacher. Its gain over the initial student is 2.1×, 1.7× and 1.9× that of baseline KD on summarisation, translation and arithmetic.
- Teacher size saturates for a 3B student: 4B / 8B / 14B teachers give MMStar 53.7 / 55.2 / 55.1 ([VOLD, Table 5](https://arxiv.org/html/2510.23497)).
- GPT-4o rationales as extra targets raised Aguvis-7B by only **+1.2 HL** (60.3 to 61.5) but +11.4 LL ([Table 6](https://arxiv.org/html/2412.04454)).
- Same-size self-distillation with the next screenshot as privileged input: 8B SFT 59.05, gold action as hint −0.43, next screenshot **+7.42** on AndroidWorld ([Gated Hindsight Distillation, Table 4](https://arxiv.org/html/2608.06065) [P]). This is online task success, not step accuracy.

### Inferences
- A teacher can only pass on what it has. At our data size a 7B teacher is likely +2 to +4 above the 3B, so the student ceiling is about the same, and the usual recovered share would be +1 to +2. That is below our detectable effect.
- LiteGUI's large gain over SFT mostly reflects SFT harming the base model, which the authors call "consistent with possible overfitting". Our SFT gained 11.5 over base, so that gain should not be expected to carry over.

### Gaps
- I found no study that distils a 7B+ VLM into a 3B one for instruction or caption generation and compares it with SFT on the same human sentences. InfiGUI-R1 uses a teacher but publishes no ablation isolating it.

## 6. Capacity, training budget, or ambiguity?

### Takeaway
The evidence points to ambiguity and app-specific knowledge first, backbone size second, adapter memory last. No single lever among those surveyed is documented to give more than about 5 HL points at our data size.

### Cited Findings
- See sections 1 to 5.

### Inferences
Estimates for our 15-point gap (75.7 − 60.7). They overlap and must not be added.

| lever | published HL effect | likely for us | confidence |
|---|---|---|---|
| 3B → 7B, same data | +2.0 to +4.5 | +2 to +4 | medium |
| 3B → 72B | about +6 (UI-TARS 2B → 72B +5.8) | up to about +5 | medium |
| rank 8 → 64 | +5.3 in domain, 0 on unseen apps (r4 → r64, PaLM 2S) | 0 to +4 | low |
| 2 → 4 epochs | no GUI data | unknown | low |
| doubling data | about +3.6 | +2 to +3 | medium |
| filtering noisy training steps | +4.5 (3B, AC-v2) | 0 to +3 | low |
| distilling from 7B | +1 to +2 over SFT | +1 to +2 | low |
| repairing test labels | +3.1 to +6.2 | changes the metric, not the model | medium |

- Pure ambiguity is contradicted by the log-linear data curve and by the gains at 32B/72B. Pure capacity is contradicted by 72B models stopping at 75 to 79 HL.
- Cheapest discriminating test: one S1 re-run at rank 64 with 4 epochs, saving a checkpoint per epoch and scoring seen and unseen apps separately. A rise on seen apps only would indicate route memorisation. No rise would exclude training budget as the cause.

### Gaps
- All HL figures score an action, not a sentence passed to a frozen pointer. The mapping to our exec metric is an assumption.
