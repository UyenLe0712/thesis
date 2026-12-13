# Verifier-, critic- and execution-consensus-guided training and selection (2021–2026) as a candidate new trainable component for the GUI step-instruction generator

Scope note (10/12/2026). Notes in English; final report in Vietnamese. Labels: **[peer]** = peer-reviewed venue verified on the source page; **[preprint]** = arXiv only; **[đo]** = measured from project files in this session; **[suy]** = inference. Project numbers marked **[val]** come from steps S1 saw during training. They are optimistic, for internal decisions only, and must never be quoted in the thesis (CLAUDE.md rule).

---

## Q1. Execution-based selection (MBR-EXEC, CodeT, self-consistency, LEVER) and GUI analogs: gains over greedy, and when consensus helps or hurts

### Takeaway
Execution consensus gives large gains in code, where correct programs agree with each other and wrong ones scatter: +11 to +13 points for MBR-EXEC, +18.8 for CodeT. In GUI grounding the gain is small (+1.5 to +3.4 for Qwen2.5-VL-3B) and goes to roughly zero for strong or point-output models. It also degrades as sampling temperature approaches 1.0. An offline simulation on the project's own 9-sample val set gives a direct answer. With the *evaluation* grounder as listener (the most favourable listener possible), execution-consensus selection lands at 62.25–64.26 vs greedy 63.45, with rescued ≈ broken. The cause is that correct samples are a minority on almost every step where greedy fails. Option (a) is therefore very unlikely to give +2 exec.

### Cited Findings
**Code / reasoning (peer-reviewed):**
- MBR-EXEC [peer, EMNLP 2022, pp. 3533–3546]: sample programs, execute each on the test input(s), pick the candidate with minimum execution-based Bayes risk, with loss ℓ(p_i,p_j)=max_t 1[p_i(t)≠p_j(t)]. Ties go to the highest likelihood. Ground-truth outputs are not needed. Table 2 (Codex code-davinci-001, 3-shot, T=0.3, 25 samples, 5 repeats), MBPP / Spider / NL2Bash: Greedy 47.3 / 50.8 / 52.8 · Sample 47.7 / 48.5 / 53.0 · **MBR-EXEC 58.2 / 63.6 / 58.5**. MBR with BLEU risk is "strong and robust", but MBR-EXEC is best on the two execution-evaluated datasets. — [Shi et al. 2022, ACL Anthology](https://aclanthology.org/2022.emnlp-main.231) · [arXiv PDF](https://arxiv.org/pdf/2204.11454)
- MBR-EXEC temperature condition (§4.4.1, Fig. 3): "When the temperature approaches 1.0, the results rapidly drop for all considered selection methods on MBPP and Spider". The authors recommend sampling at T < 0.5 before MBR-EXEC. — [arXiv PDF](https://arxiv.org/pdf/2204.11454)
- CodeT [peer, ICLR 2023]: the same model generates code and tests, and selection uses "dual execution agreement". HumanEval pass@1 rises to 65.8% with code-davinci-002, +18.8 absolute over the 47.0 baseline. The paper's error analysis (code-cushman-001, per search summary of the full text) found 53/164 problems where a correct solution was generated but not ranked top. — [arXiv 2207.10397](https://arxiv.org/abs/2207.10397) · [ICLR 2023 poster](https://iclr.cc/virtual/2023/poster/12011)
- Self-consistency [peer, ICLR 2023]: majority vote over sampled reasoning paths, +17.9% on GSM8K over CoT prompting (final version). The v1 draft reported a smaller gain with a different model. — [Google Research page](https://research.google/pubs/pub52081/) · [arXiv v4](https://arxiv.org/abs/2203.11171v4)
- LEVER [peer, ICML 2023, PMLR 202:26106–26128]: a *learned* verifier reads NL input + program + execution result. It reranks by verifier score × LM probability, marginalising over programs with identical execution results. It improves over code-davinci-002 baselines that already prune execution errors by 4.6% to 10.9% on Spider, WikiTQ, GSM8k and MBPP. — [PMLR](https://proceedings.mlr.press/v202/ni23b.html) · [arXiv](https://arxiv.org/abs/2302.08468v3)

**GUI analogs:**
- GUI-RC (region-consistency voting) and GUI-RCPO (the same consistency signal used as a test-time RL reward). Listed in AAAI OJS; arXiv v2 dated 13 Nov 2025. Setup: K=64 samples, T=0.5, top_p 0.95; each point becomes an α=50 square vote; the argmax-vote region wins. Table 1 for Qwen2.5-VL-3B: ScreenSpot-v2 80.11→82.63 (+2.52), ScreenSpot 76.97→78.46 (+1.49), ScreenSpot-Pro 20.18→23.59 (+3.41). Table 2, GUI-RCPO: SSv2 85.14 (+5.03). Near-zero or negative cases in Table 1: **UGround-V1-7B SSv2 +0.00**, InternVL3-8B SSPro −0.82, GUI-G2-7B SSv2 +0.08. The authors state that gains for point-output models are "relatively limited". Voting "cannot fix" predictions that match no valid element, because it assumes the model already recognises the target. Accuracy rises then falls with temperature and plateaus with K. — [arXiv HTML](https://arxiv.org/html/2508.05615v2) · [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/40314)
- GTA1 [peer, ICLR 2026 poster]: the planner samples K candidate actions, an MLLM judge (possibly the planner itself) picks one, and a grounder then predicts the click. In the text, OSWorld K=8 vs K=1 gives 43.4 vs 41.3 (50 steps) and 45.2 vs 43.4 (100 steps), i.e. about +2 for the judge. Selection uses a single judge, with no voting. — [arXiv HTML v3](https://arxiv.org/html/2507.05791v3) · [ICLR 2026](https://iclr.cc/virtual/2026/poster/10011639)
- UI-Genie [peer, NeurIPS 2025], Table 6, best-of-N with its 7B reward model as selector: Qwen2.5-VL-3B task SR 7.5→10.2 (N=10); 7B 14.7→16.2. — [arXiv HTML](https://arxiv.org/html/2505.21496v1) · [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/dd1577afd396928ed64216f3f1fd5556-Abstract-Conference.html)
- Digi-Q [peer, ICLR 2025]: offline-TD Q-function on frozen intermediate VLM features, with a best-of-N policy extraction operator ranking candidate actions. Reported as a "21.2% improvement over the prior best-performing method" on Android-in-the-Wild (search summary; absolute vs relative not checked). — [ICLR 2025 poster](https://iclr.cc/virtual/2025/poster/30502) · [arXiv](https://arxiv.org/html/2502.15760v1)

**Project-internal evidence:**
- Prior failure: text-similarity MBR across 7 trained branches gave exec 60.48 and lost to S1 on text metrics. The project's conclusion was "bỏ MBR lúc suy luận". — [report/208 §2](../../report/208_PHUONG_AN_DU_PHONG_SAU_FGRB_27_9.md)
- [val] Headroom data (C1, 249 click steps, greedy + 8 samples at T=1.0, scored by UGround-V1-2B): greedy 63.45 · mean sample 55.72 · random 1-of-9 56.58 · ≥1 of 9 hits 79.12 · SPICE-oracle 68.67 · CIDEr-D-oracle 73.09. — [report/252 §3, §4.3](../../report/252_KET_QUA_EXEC_8_MAU_C1_28_9.md)
- **[đo][val] New simulation, 10/12, this session.** Files: `runs/c1/exec8/c1score/score_k{0..8}_raw.jsonl`, with `pred_xy` = UGround point for each sample and k0 = greedy. Execution-consensus = MBR-EXEC with loss 1[|Δx|>θW ∨ |Δy|>θH (∨ different verb class)]. The selected sentence is the one with most agreeing samples; ties go to greedy. Results (exec, rescued/broken vs greedy):
  - greedy+8, points only: θ=0.03/0.05 → 64.26 (8/6); θ=0.08 → 62.65 (6/8); θ=0.14 → 63.05 (6/7).
  - greedy+8, points + verb class: 63.86 / 63.86 / 63.05 / 63.05.
  - 8 samples only, points only: 62.25 / 62.25 / 60.64 / 61.45 (θ=0.08: 9 rescued vs 16 broken).
  - 8 samples only, points + verb: 63.86 / 63.45 / 62.25 / 63.05.
  - Greedy-anchored (switch only if another cluster beats greedy's support by ≥ m): m=1 → 63.86 / 63.05; m=2 → 63.05; m=3 → 63.45 / 63.05.
  - All exact McNemar tests have p ≥ 0.23.
- **[đo][val] Mechanism.** On the 39 steps where greedy misses but ≥1 of 8 samples hits, the number of hitting samples is distributed as {1:11, 2:12, 3:10, 4:2, 5:1, 6:1, 8:2}. Only 4/39 have a majority (≥5/8) correct. On the 158 greedy-hit steps, 27 have ≤4/8 hitting samples, so consensus can also break those. The correct target is a **minority mode**: the sample-level errors are correlated (the model's preferred wrong element), not scattered as in code.

### Inferences
- [suy] Code consensus works because "execution equivalence" is a precise semantic check and wrong programs disagree with each other. In this task the listener's point is a noisy proxy for the intended element, and wrong instructions concentrate on the same plausible-but-wrong element. Self-consistency assumes the opposite: errors diverse, correct answer plural. The project data violates it (33/39 rescuable steps have ≤3/8 correct).
- [suy] The simulation is an **upper bound** for option (a). It uses the evaluation grounder as listener, which is Goodhart-favourable. Any independent listener (base Qwen2.5-VL-3B, Phi-4) adds noise, so the result will not improve. Lowering T toward the recommended <0.5 (MBR-EXEC, GUI-RC) concentrates samples on greedy's target and shrinks the minority-correct set further. Raising N only helps if the correct cluster becomes plural, which the distribution above does not support.
- [suy] Expected gain of (a) on test: about 0 ± 1 exec. It will not reach +2. It is also inference-only, so it does not satisfy "train a model". A committee would likely see it as a reworded version of the MBR that already failed (60.48), and the simulation already covers its concrete difference (execution loss instead of text loss).
- [suy] Distilling consensus into the model (MBR/QE fine-tuning style) inherits the same ≈0 ceiling.

### Gaps
- No peer-reviewed paper found that applies execution consensus to **instruction generation** (as opposed to action/point prediction). GUI-RC and GTA1 select actions or points, not natural-language descriptions.
- Not simulated: T=0.3–0.5 samples, N>9, or a non-evaluation listener (no such raw outputs exist for C1). The numbers are [val] on 249 steps with wide CIs (~8 points per report/252).
- CodeT's 53/164 error-analysis figure and Digi-Q's 21.2% come from search summaries of the papers, not from the tables directly.

---

## Q2. Verifier-filtered self-training (STaR, ReST, ReST^EM, RAFT, expert iteration / RFT), in general and for GUI and instruction generation; verifier-filtered SFT vs RL with the same verifier

### Takeaway
Filtering self-samples with a binary verifier and fine-tuning on the survivors (STaR, ReST^EM) reliably beats SFT on human data when the verifier is accurate. With the same reward it performs about as well as PPO or GRPO, but it collapses entropy faster. Instruction-generation research has a direct precedent: a **listener** that checks whether an instruction leads to the intended target. Fried et al. (NAACL 2018) found that listener rescoring raised human follow accuracy by +12 to +46 points while BLEU fell. Because the gold target is known at *training* time, option (b) can exploit exactly the minority-correct samples that consensus cannot find. It is the best-supported of the three options.

### Cited Findings
**General (math/code):**
- STaR [peer, NeurIPS 2022]: generate rationales, retry with the answer as a hint on failures ("rationalization"), and fine-tune on rationales that reach correct answers. Performs comparably to fine-tuning a 30× larger model on CommonsenseQA. — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2022/hash/639a9a172c044fbb64175b5fad42e9a5-Abstract-Conference.html) · [arXiv](https://arxiv.org/abs/2203.14465)
- ReST (Gulcehre et al. 2023) [preprint]: no peer-reviewed venue found, only arXiv/CoRR. — [arXiv 2308.08998](https://arxiv.org/abs/2308.08998)
- ReST^EM (Singh et al.) [peer, TMLR, per the arXiv listing; also shown on iclr.cc 2024]: generate → filter with binary feedback → fine-tune → repeat. On MATH and APPS with PaLM 2 it "significantly surpasses fine-tuning only on human data". Going beyond "a couple of iterations" gives diminishing returns and overfitting on small problem sets. — [arXiv 2312.06585](https://arxiv.org/abs/2312.06585) · [iclr.cc](https://iclr.cc/virtual/2024/22448)
- Expert Iteration vs PPO vs return-conditioned RL (Havrilla et al. 2024): "all algorithms perform comparably, with Expert Iteration performing best in most cases", with similar sample complexity (~10^6 samples). Setup: K=96 samples per question at T=1.0, filtering incorrect and duplicate samples. The authors attribute the result to limited dataset diversity and weak RL exploration. Venue: arXiv 2403.04642 with an icml.cc 2024 listing; main track vs workshop **not verified**. — [arXiv](https://arxiv.org/abs/2403.04642) · [icml.cc listing](https://icml.cc/virtual/2024/38037)
- RAFT vs GRPO (Xiong et al. 2025) [preprint]: rejection sampling on positives only is "competitive with GRPO and PPO" and converges faster early. Training only on positives "shrinks policy entropy quickly", and GRPO eventually surpasses it. Reinforce-Rej filters out prompts where all responses are correct or all are wrong. — [arXiv 2504.11343](https://arxiv.org/html/2504.11343v2)

**Instruction / referring-expression generation with a listener as verifier (closest precedent):**
- Fried, Andreas & Klein [peer, NAACL 2018, pp. 1951–1963]. The pragmatic speaker S0·S1 takes beam n=20 candidates from the base speaker and rescores them with the base listener, combining the two scores with weight λ. Table 3, human follow accuracy S0 → S0·S1: SAIL 62.8→75.2 (+12.4), Alchemy 29.3→75.3 (+46.0), Scene 31.3→69.3 (+38.0), Tangrams 60.0→88.0 (+28.0). Human-written instructions score 73.2 / 83.3 / 78.0 / 66.0. Table 4 BLEU: SAIL 12.04→10.78, Alchemy 19.34→18.70 (down); Scene and Tangrams up. Quote: "BLEU score is a poor indicator of whether the directions can be correctly followed". The base speaker score is kept because listeners are poorly calibrated on ungrammatical inputs. — [ACL Anthology N18-1177](https://aclanthology.org/N18-1177/) · [ar5iv](https://ar5iv.labs.arxiv.org/html/1711.04987)
- Luo & Shakhnarovich [peer, CVPR 2017, pp. 7102–7111], comprehension-guided REG. Two variants: training with a differentiable comprehension loss, and generate-and-rerank over **100 samples**. Numbers for RefCOCO TestA and RefCOCO+ TestB are in Q4. — [CVF open access](https://openaccess.thecvf.com/content_cvpr_2017/html/Luo_Comprehension-Guided_Referring_Expressions_CVPR_2017_paper.html) · [ar5iv](https://ar5iv.labs.arxiv.org/html/1701.03439)
- Kojima, Suhr & Artzi [peer, TACL 9, 2021, pp. 1303–1319]: continual learning of an instruction generator from how humans actually *execute* its instructions, using contextual bandit learning in CEREALBAR. Reports "dramatic improvements" over time; exact numbers not extracted. — [ACL Anthology](https://aclanthology.org/2021.tacl-1.77) · [arXiv](https://arxiv.org/pdf/2108.04812)
- CoGen (Gul & Artzi) [peer, EMNLP 2024, Best Paper per search result]: couples comprehension and generation at inference and in training, building examples and rewards for each role from interaction feedback. Abstract: "performance improvements up to 26% in absolute terms and up to 17% higher accuracies compared to a non-coupled system". — [ACL Anthology](https://aclanthology.org/2024.emnlp-main.721/) · [arXiv](https://arxiv.org/abs/2408.15992)

**GUI agents:**
- UI-Genie [peer, NeurIPS 2025]: three rounds in which the agent and a 7B reward model improve together. The reward model ranks candidate actions and expands promising trajectories; outcome verification is applied at terminal states. Table 2, AndroidControl SR, low / high level: Qwen2.5-VL-3B 90.8 / 63.7 → UI-Genie-Agent-3B 93.8 / 72.9; 7B 91.4 / 60.1 → 94.3 / 74.2. Per-round numbers are given only for 7B on AndroidLab (18.1 → 38.7). There is **no ablation that removes the reward model** from agent training. — [arXiv HTML](https://arxiv.org/html/2505.21496v1)

**Project history (same family, already failed):**
- RAFT from ck500 (best-of-8 by SPICE, then SFT): test exec −0.43 (p=0.046), 0/7 metrics better. — `report/314_KET_QUA_RAFT_12_10.md`, summarised in [HUONG_DA_THU §2c](../../report/HUONG_DA_THU.md)
- Offline DPO with SPICE pairs (GA-DPO): no learning signal. Online DPO: 59.44. — [HUONG_DA_THU §2c–2d](../../report/HUONG_DA_THU.md)
- 288 (continue ck500 with Phi-4 set-of-marks listener reward): no branch passed the +0.5 [val] screen; tnghe SPICE −1.53. — [HUONG_DA_THU §2c](../../report/HUONG_DA_THU.md), `report/289`
- [val] By construction, an exec-filter on the 9 C1 samples would supply a positive example on 197/249 steps (79.12%). The SPICE filter's choice reaches 68.67 and CIDEr-D's 73.09. SPICE ties on 33.8% of hit/miss pairs. — [report/252 §3, §4.2–4.3](../../report/252_KET_QUA_EXEC_8_MAU_C1_28_9.md)

### Inferences
- [suy] Concrete difference from the failed RAFT: the filter changes from "SPICE vs reference" to "listener grounds the candidate onto the **gold target**" (±14% ∧ Voronoi, or the D.3 box). That is a gold-anchored *execution* check, the MBR-EXEC idea moved to training time, where gold is available. The val data shows SPICE-selection recovers only 20 of 39 rescuable steps (report/252 §3). A listener-hit filter targets all 39 by design, up to listener disagreement with UGround.
- [suy] Concrete difference from 288: (i) expert iteration / RFT from **S1** instead of RL continued from ck500; (ii) a listener chosen for agreement with gold-box hits rather than Phi-4 SoM (ceiling 54.9, weak signal); (iii) a binary filter instead of a dense reward.
- [suy] The literature (Havrilla 2024; Xiong 2025) predicts EI ≈ RL with the same verifier. So (b)'s value hinges on **listener-hit being a better signal than SPICE**, not on EI vs GRPO. A natural second variant is GRPO with reward = listener-hit (+ small SPICE term), from S1. Run it only if EI shows signal, because the project's GRPO family has already been explored broadly.
- [suy] Risk of positive-only filtering: on the 158 greedy-hit steps, filtered data mostly re-teaches what S1 already does, so entropy collapses (Xiong 2025). Mitigation in the spirit of Reinforce-Rej and STaR: keep only steps where greedy misses and some sample hits, or cap examples per step. On val that is just 39/249 ≈ 16% of click steps. The train set (41,191 tap steps) is large enough for this to give several thousand examples per iteration.
- [suy] Expected gain, back-of-envelope only. On val, the SPICE-oracle headroom was +5.22, and GRPO+SPICE converted that into +1.55 on test vs S1 (~0.3). The exec-oracle headroom on val is +15.67, but only under UGround. A non-evaluation listener will agree with UGround on only a fraction of hits. Plausible test range for (b): **+1 to +3 vs S1**, i.e. roughly ck500 level up to about +1.5 above it. Reaching **≥+2 over ck500 (≈62.7)** is not supported by any cited evidence. Treat this as unverified until a pilot runs.
- [suy] Fit to compute: one EI round ≈ sample 8 per step on ~5k train tap steps, plus ground 40k candidates with a 2–3B listener on T4, plus one QLoRA SFT. Project timings put greedy generation at ~2.3–2.8 s/step on T4 (memory note on Colab/Kaggle speed). That puts one round at roughly 1–2 Kaggle T4 days; 2–3 rounds fit well inside 3 months. ReST^EM says gains flatten after a couple of iterations.

### Gaps
- No peer-reviewed GUI paper found that filters generated **step instructions** by whether a grounder recovers the target ("round-trip" / cycle consistency). The search for grounder-verified instruction synthesis returned only LLM-judge filtering (e.g. AutoGUI) and unverified preprints.
- RAFT (Dong et al.) TMLR 2023 venue: not re-verified this session. OS-Genesis (ACL 2025?) and UI-TARS reflection tuning: not checked.
- Kojima 2021 numbers and CoGen per-role numbers (generation vs comprehension) are not extracted; the abstract gives only "up to 26%" and "up to 17%".
- Unknown and decisive: agreement rate (precision/recall of "hit") between a candidate non-evaluation listener and UGround on project data. Measure it before any GPU training (see Q5).

---

## Q3. Learned critics / reward models for GUI agents: architecture, data, size, gains for training or selection

### Takeaway
Published GUI critics and reward models are 7B models trained on hundreds of thousands of synthetic labels. Their main measured value is as a selector or data filter for an *agent*, with modest gains at 3B (UI-Genie BoN: task SR 7.5→10.2). A learned "executability critic" for this project would be a proxy of a proxy (it predicts a grounder's verdict). Without gold at test time, it would have to solve the same target-choice problem the generator fails on. It looks most like a "new module", but carries the highest cost and Goodhart risk.

### Cited Findings
- GUI-Critic-R1 [peer, NeurIPS 2025 poster]: a 7B pre-operative critic that judges a proposed action before execution. Trained with "Suggestion-aware GRPO" on a reasoning-bootstrapped dataset (GUI-Critic-Train/Test). Critic accuracy 69.20% on GUI-I vs GPT-4o 66.01%. In the dynamic test, AndroidWorld success rose 22.4%→27.6%, while a GPT-4o pre-critic gave no gain (figures from abstract/summary). — [arXiv 2506.04614](https://arxiv.org/abs/2506.04614v1) · [NeurIPS 2025](https://neurips.cc/virtual/2025/poster/115566)
- UI-Genie-RM [peer, NeurIPS 2025]: Qwen2.5-VL-7B base, image-text interleaved, takes the goal, the current and 5 recent screenshots, and the candidate action. "Task completion" is treated as an action, so one model gives step and outcome rewards. Data: ~517k samples (458k synthetic from open datasets + 59k from exploration). Negatives come from rule-based verification (action type, coordinate inside the GT box, text match), trajectory corruption, and hard-negative mining. Table 5, step / outcome F1: UI-Genie-RM 79.6 / 82.1 · GPT-4o 68.1 / 66.7 · Qwen2.5-VL-72B 66.2 / 67.6 · **Qwen2.5-VL-7B zero-shot 56.6 / 58.9**. Table 7: history matters (no history 61.3 / 60.5). Reward accuracy rose 68.2→79.6 over rounds. Hacking or transfer to other evaluators is not discussed; the authors say the RM "may occasionally generate suboptimal reward signals". — [arXiv HTML](https://arxiv.org/html/2505.21496v1)
- Digi-Q [peer, ICLR 2025]: Q-function trained by offline TD on *frozen* intermediate VLM features (cheap, no full fine-tune). Used for best-of-N action extraction. — [ICLR 2025](https://iclr.cc/virtual/2025/poster/30502) · [arXiv](https://arxiv.org/html/2502.15760v1)
- GTA1 [peer, ICLR 2026]: the judge is a prompted MLLM, not a trained critic; about +2 OSWorld success at K=8 (Q1). Its grounding RL uses a binary "click inside box" reward, with data cleaned by discarding samples whose box has max IoU <0.3 with OmniParser detections. — [arXiv HTML v3](https://arxiv.org/html/2507.05791v3)
- LEVER [peer, ICML 2023]: shows that a learned verifier which sees the *execution result* adds 4.6–10.9 points over execution-error pruning (code domain). — [PMLR](https://proceedings.mlr.press/v202/ni23b.html)

### Inferences
- [suy] An executability critic for this task has two possible designs:
  - **(c1) With the listener's execution result as input** (LEVER-style): the critic sees the instruction, the point the listener grounded, the screenshot, goal and history, then judges whether the element at that point is the right next step. Without gold, this is a next-action verification problem. Generic 7B VLMs do it poorly (UI-Genie Table 5: Qwen2.5-VL-7B F1 56.6). Specialised 7B critics need ~0.5M labels to reach ~80 F1. A QLoRA-3B critic trained on tens of thousands of project labels would plausibly land well below that. On the 33/39 rescuable val steps where only ≤3/8 samples are right, a selector needs high precision to rescue more than it breaks; the consensus simulation shows how easily rescued ≈ broken.
  - **(c2) As an RL reward**: a learned proxy for a grounder, which invites overoptimisation (Q4). It also duplicates what calling the listener directly does at training time (the gold target is known there, so no critic is needed).
- [suy] The "critic predicts UGround's verdict" variant would be distillation of the evaluation tool, which is Goodhart by construction. The project already rejected the evaluation grounder as reward.
- [suy] Cheapest defensible form if a "learned module" is required: a Digi-Q-style lightweight head on frozen Qwen2.5-VL-3B features, trained to predict a **non-evaluation** listener's hit, used only to *prioritise or filter* EI data. Its marginal value over calling the listener directly is unproven. Expect a committee to ask "why not just call the listener?".

### Gaps
- GUI-PRM, VEM (value environment model) and "UI-TARS reflection tuning": not found or verified this session; no numbers recorded.
- No GUI critic paper reports selection gains for **instruction generation** or under an independent evaluator.
- GUI-Critic-R1 numbers are from the abstract/summary, not cross-checked with its tables.

---

## Q4. Goodhart risks of model verifiers; evidence of transfer to a different evaluator; mitigations

### Takeaway
Optimising against any proxy verifier (best-of-N or RL) eventually hurts the true objective. Reranking with the *same* listener used for evaluation inflates scores dramatically: Luo 2017 reports 97% under its own comprehension model but mixed human results. Reranking or filtering that keeps the base model's language is more robust to drift than RL against a listener. Gains transfer when the evaluator is independent, as with human followers in Fried 2018. The project must therefore use a listener different from UGround and report UI-Venus and Phi-4 alongside.

### Cited Findings
- Gao, Schulman & Hilton [peer, ICML 2023, PMLR 202:10835–10866]: with a gold RM standing in for humans, optimising a proxy RM by either best-of-n or RL raises the gold score at first, then lowers it (Goodhart). The coefficients scale smoothly (≈ log) with proxy RM size. Measured against KL, RL both optimises and over-optimises more slowly than best-of-n. — [PMLR](https://proceedings.mlr.press/v202/gao23h.html) · [arXiv](https://arxiv.org/abs/2210.10760)
- Luo & Shakhnarovich [peer, CVPR 2017] show inflation when the reranking model is also the evaluator:
  - Table 3, own comprehension model, MMI → Rerank: RefCOCO TestA 78.78%→97.23%, TestB 74.01%→94.96%.
  - Table 4, human eval, MMI / SMIXEC / Rerank: RefCOCO TestA 53 / 62 / 66, TestB 61 / 68 / 75; RefCOCO+ TestA 39 / 46 / **43** (Rerank below SMIXEC), TestB 35 / 25 / 47.
  - The paper does not use a separate evaluation comprehension model.
  — [ar5iv](https://ar5iv.labs.arxiv.org/html/1701.03439)
- Fried et al. [peer, NAACL 2018]: listener-reranked instructions transferred to **independent human followers** (+12.4 to +46.0, Table 3) while BLEU fell on 2 of 4 domains. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1711.04987)
- Lazaridou, Potapenko & Tieleman [peer, ACL 2020]: taxonomy of language drift under task reward. Reranker models that keep the base captioner fixed "are robust against drift" and communicate better with humans in a referential task. — [ACL Anthology](https://aclanthology.org/2020.acl-main.685) · [arXiv](https://arxiv.org/abs/2005.07064)
- Lee, Cho & Kiela [peer, EMNLP-IJCNLP 2019]: agents optimised on a non-linguistic reward drift away from natural language. An LM-likelihood constraint plus visual grounding preserves English syntax and meaning. — [ACL Anthology D19-1447](https://aclanthology.org/D19-1447/)
- Project facts about the evaluator: UGround-V1-2B is built on Qwen2-VL and its recipe includes AC 47K. UI-Venus is also Qwen-family. Phi-4 SoM is the non-Qwen listener, with ceiling 54.9. The "same Qwen family" objection is "mostly but not fully" closed. ck500 > S1 held under UGround +1.55, UI-Venus +1.55, Phi-4 +0.69. — [CLAUDE.md "Giới hạn còn mở", status table](../../CLAUDE.md)

### Inferences
- [suy] For (b), the listener must not be UGround-V1-2B, UI-Venus or Phi-4. Those three are the measuring instruments. Candidates: base Qwen2.5-VL-3B in grounding mode, or another open grounder not in the grader set. Correlation with UGround cuts both ways:
  - High correlation means larger measured gains but a weaker independence argument.
  - Low correlation means a cleaner argument but a noisier filter.
  Report agreement (κ) between the training listener and UGround up front.
- [suy] Mitigations:
  - Filter-based EI instead of RL against the listener (reranker-style robustness, Lazaridou 2020).
  - Keep the generator's likelihood in the selection score, as Fried 2018 does with λ (calibration on odd inputs).
  - Require that the filtered sample also passes the action-type check and a minimal text-quality floor (e.g. SPICE or chrF above a threshold), to block degenerate "Tap (x,y)" phrasing.
  - Possibly use a listener ensemble (vote of 2 listeners).
  - Always report exec under UGround + UI-Venus + Phi-4, the D.3 rule, and the 12.0 empty-meaning floor test on the new branch, to rule out phrasing hacks.
- [suy] Expect text metrics (BLEU-4, CIDEr-D) to drop somewhat while exec rises, as in Fried 2018 Table 4. This conflicts with the current SPICE-based story and must be framed honestly.

### Gaps
- No study found that measures Goodhart for **GUI grounder-as-listener** training specifically (e.g. phrasing that exploits one grounder's biases).
- Overoptimisation curves for binary verifiers in vision-language instruction generation: not found.

---

## Q5. Which of (a), (b), (c) is most likely to give ≥+2 exec under an independent grounder for a 3B model, and which convinces a committee most as a "new component"?

### Takeaway
**(b) listener-verified expert iteration** (speaker–listener self-training with a gold-anchored execution check) has the strongest evidence and the best chance of a real exec gain. It is the most defensible to frame as a new trainable component: "a listener-in-the-loop training module" with precedent in NAACL 2018, CVPR 2017, TACL 2021 and EMNLP 2024. **(a)** is measured at ≈0 even with the evaluation grounder as listener. **(c)** looks most like a new module but has the weakest evidence at 3B and the most Goodhart exposure. None of the cited evidence supports a confident ≥+2 over ck500. A gain of ≥+2 over S1 is plausible for (b), but only a pilot can say.

### Cited Findings
- Consensus requires the correct answer to be the plural mode. In project data it is a minority on 35/39 rescuable steps [đo][val]. Literature: MBR-EXEC degrades near T=1.0 ([Shi 2022](https://arxiv.org/pdf/2204.11454)); GUI-RC gives ≈0 for UGround-7B and little for point models ([Du et al.](https://arxiv.org/html/2508.05615v2)).
- Verifier-filtered self-training ≈ RL with the same verifier ([Havrilla 2024](https://arxiv.org/abs/2403.04642); [Xiong 2025, preprint](https://arxiv.org/html/2504.11343v2)) and beats SFT on human data when the verifier is accurate ([ReST^EM](https://arxiv.org/abs/2312.06585); [STaR](https://arxiv.org/abs/2203.14465)).
- Listener-checked instructions transfer to independent followers: +12 to +46 ([Fried 2018](https://ar5iv.labs.arxiv.org/html/1711.04987)), RefCOCO human eval +13/+14 for rerank over MMI ([Luo 2017](https://ar5iv.labs.arxiv.org/html/1701.03439)), and gains from coupling comprehension with generation ([CoGen 2024](https://arxiv.org/abs/2408.15992)).
- GUI critics need 7B and ~0.5M labels to reach ~80 F1, and BoN gains at 3B are small ([UI-Genie](https://arxiv.org/html/2505.21496v1); [GUI-Critic-R1](https://arxiv.org/abs/2506.04614v1)).

### Inferences
- [suy] Ranking by expected exec gain under independent graders: **(b) > (c) > (a)**.
  - (b): +1 to +3 vs S1, highly uncertain, with the deciding factor being listener–UGround agreement.
  - (c): 0 to +1.5. Bottlenecked by critic accuracy without gold, plus overoptimisation if used as a reward.
  - (a): ≈0 (measured upper bound 64.26 vs 63.45 [val]).
- [suy] Ranking by committee persuasiveness as a "new trainable component": (b) framed as a component, i.e. a frozen listener module plus a gold-anchored executability filter inside the training loop, giving "pragmatic self-training". It is novel in the *GUI step-instruction* setting (no exact precedent found, see the Q2 gaps). Novelty claims must stay narrow, because speaker–listener reranking and training already exist (Fried 2018, Luo 2017, Andreas & Klein 2016 not verified here, CoGen 2024). Per CLAUDE.md, the words "đầu tiên"/"novel" are banned.
  - (c) looks like a module, but invites the question "why not call the listener?" and the Goodhart critique.
  - (a) is a decoding trick and does not satisfy "train a model".
- [suy] Decision gates before GPU, cheap and in line with project rules:
  1. **CPU/T4 agreement check (G0).** Ground the existing C1 9-sample sentences (2,241) with the candidate training listener and compute hit agreement with UGround (κ, precision on UGround-hit). If the listener's filter rescues fewer than ~20 of the 39 rescuable steps on val (i.e. no better than SPICE selection), stop.
  2. **Pilot EI round (G1).** Sample 8 per step on a train subset, filter by listener-hit on gold, prefer steps where greedy misses, run QLoRA SFT from S1, then score DEV-v3. Proceed to test only if it beats SFT-continued / ck500 on DEV and does not worsen non-tap steps (the known scroll/back harm).
  3. **Optional G2.** GRPO from S1 with reward = listener-hit (+ small SPICE floor), the online version of the same verifier. Literature predicts ≈ EI, so treat it as an ablation, not the main bet.
- [suy] Must-declare caveats if (b) goes ahead:
  - The listener is still a Qwen-family proxy if it is base Qwen2.5-VL-3B.
  - EI uses gold targets only at training time, the same as SFT.
  - Gains may show up as a shift in action type or target element; decompose them as in report/320 §36.
  - Text metrics may fall.

### Gaps
- No direct measurement exists yet of a non-evaluation listener on project data, and that is the main uncertainty for (b).
- No published number exists for verifier-filtered self-training of a 3B VLM on **instruction generation** to calibrate the expected gain; the +1 to +3 range is a back-of-envelope estimate.
- Andreas & Klein (EMNLP 2016), "Reasoning about pragmatics with neural listeners and speakers", is a likely committee reference but was not verified this session.
