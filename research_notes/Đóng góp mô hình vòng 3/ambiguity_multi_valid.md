# Several valid next steps, one reference: can training recover the error?

**Bottom line (13/12/2026).** Mostly a benchmark ceiling, with a small recoverable part.
- An independent web study found the same share we see: 50.6% of inspected errors were reasonable alternatives or a different filter order.
- Training that *accepts* alternatives mainly helps multi-reference or online metrics. On a single-reference step metric the one direct GUI result is +1.1 to +2.1 points.
- Training toward the *annotator's* choice gave +2.7 points on top of a fine-tuned proposer, over all error types (preprint).
- [inference] For our ~5.7-point ambiguous block, expect 0 to 1 point from training.

Labels: [peer] = venue seen on an official or OpenReview page, or in the arXiv comment field; [preprint] = no venue found. "[inference]" marks our own reasoning. Project numbers come from `00_tien_do.md` and `report/HUONG_DA_THU.md`.

## 1. How often do GUI/web next-step benchmarks penalise valid alternatives?

### Takeaway
Large at episode level (success roughly halved), about 4 to 6 points at step level. Only one source classifies errors by hand at step level, and it matches our "roughly half".

### Cited Findings
- **Mind2Web error audit** [preprint, venue not verified]. 168 Gemini-1.5-Pro errors, Test-Website, classified by hand (Sec. 5.4): reasonable actions 39.2%, alternative filter use/order 11.4%, reasoning errors 21.5%, duplicate elements 20.3%, label errors 7.6%. Examples include using the search bar instead of filters. Adding a few mined alternatives to the ground truth improved performance "by up to 8.3%" (Fig. 5; absolute or relative not stated). — [arXiv 2509.14382](https://arxiv.org/html/2509.14382)
- Same paper: as viable options increase, selection accuracy falls from 73.1% (two options) to 56.0% (four). — [arXiv 2509.14382](https://arxiv.org/html/2509.14382)
- **MobiBench** [preprint, venue not verified]. 508 tasks, on average 2.95 valid actions per step (Table 2). Same agent on 105 AndroidWorld tasks (Table 4): single-path success 16.18%, multi-branch 33.97%, human judges 32.27%. Agreement with humans: 50.15% single-path, 94.72% multi-branch. Tasks with several paths were deliberately included, so this is not a natural rate. — [arXiv 2512.12634](https://arxiv.org/html/2512.12634)
- **AndroidControl-Curated** [preprint, venue not verified]. "Multiple valid actions" 8.12% of samples, unclear task 24.13%, wrong ground truth 37.63% (Sec. 3.4). On the Hard subset (Table 2), box matching adds +6.9 to +11.5 SR points; task correction (all three categories together) adds a further +3.1 to +6.2. — [arXiv 2510.18488](https://arxiv.org/html/2510.18488)
  - Internal conflict: the introduction says about 30% of the benchmark is flawed, the case study says "over 70%". Only tasks failed by all three strong agents were reviewed (Sec. 2.1.2), so the percentages may refer to that flagged set.
- **Mobile-Bench-v2** [preprint; a paper titled SMAN-Bench covering the same four settings is listed as ICLR 2026 Poster on OpenReview, its tables not opened]. Our calculation from Table 3, 11 framework-model pairs, multi-path minus single-path step accuracy: median +4.4 (simple) and +6.2 (complex), range −16.5 to +12.6. Task success on the simple split moves by a median of only +1.5. In multi-path mode the agent also follows its own trajectory, so the comparison is confounded. — [arXiv 2505.11891](https://arxiv.org/html/2505.11891)
- **LlamaTouch** [peer: UIST 2024]. Step-wise action matching credited 0.00% of tasks as completed, against 6.14% by human validation; AndroidArena's LCS matching gave 0.15% (Table 6). — [arXiv 2404.16054](https://arxiv.org/html/2404.16054)
- **AitW** [venue not re-verified here]. Human validation "typically outperform[s]" complete matching "due to the multiple valid action alternatives"; automated complete match is called a lower bound. Values appear only in Figure 3. — [arXiv 2307.10088](https://arxiv.org/html/2307.10088)

### Inferences
- [inference] Our split (17 ambiguous of 33 true element errors on val, 52%) is almost the same as 50.6% on Mind2Web. This is the best external support for calling it a property of the task and not of our model.
- [inference] Our ambiguous block (~255 of 4,463 steps, 5.7 points, CI 3.6 to 7.8) is in line with step-level shifts of 3 to 6 points elsewhere. Do not quote the 50% relative episode-level gap next to exec: errors compound over an episode.

### Gaps
- No human-human agreement figure for AndroidControl next steps was found.
- WebCanvas and AndroidArena papers were not opened.

## 2. Training with several valid targets: what moved on the single-reference metric?

### Takeaway
Gains concentrate on multi-label, distributional or online metrics. On the original single-reference metric they are small, sometimes negative, and shrink as data grows.

### Cited Findings
**GUI agents**
- **Action Semantics Learning (ASL)** [peer: CVPR 2026 Findings]. SFT plus a reward for actions whose predicted effect matches the reference effect. AndroidControl step success, scored against the single reference (Table 3): 67.4→69.4 (IID), 61.2→62.3 (task-unseen), 59.7→61.2 (category-unseen), 59.7→61.8 (app-unseen). Loss ablation: 49.8→51.7 (Table 6). Text-only 7B model; no confidence intervals. — [arXiv 2506.17697](https://arxiv.org/html/2506.17697)
- **GUI-Libra** [peer: NeurIPS 2026 poster; our older note lists it as a preprint]. Names the problem "partial verifiability": a match is reliable, a mismatch is ambiguous. It down-weights negative gradients (SNGS). 4B model (Table 10): AC-high Pass@1 59.8→62.3, Pass@4 69.9→68.6, AC-low Pass@1 87.7→86.4, AndroidWorld 39.1→42.6. The authors call SNGS sensitive to hyperparameters. — [arXiv 2602.22190](https://arxiv.org/html/2602.22190)
- Same paper, Qwen2.5-VL-3B (Table 9): KL coefficient 0→0.001 lifts AC-high Pass@1 49.8→55.8; 0.01 gives 51.5 and 0.05 gives 49.8. — [arXiv 2602.22190](https://arxiv.org/html/2602.22190)
- **LiteGUI** [preprint; ICLR 2027 submission withdrawn]. Human-verified action sets, reward = best match over the set. Changing GRPO from single to multi-solution reward (Table 1, 2B, five-run mean): ScreenSpot-Pro 42.37→42.69, OSWorld 6.56→11.84, Lite-Bench 52.94→60.58. Almost nothing on the single-target metric, 5 to 8 points closed-loop. — [arXiv 2605.07505](https://arxiv.org/html/2605.07505)

**Classification**
- **From zero to many labels** [peer: EMNLP 2021]. Replacing 5k single-label examples with 500 ten-way-labelled ones (Table 3). ChaosMNLI accuracy against the *original* label: 0.670→0.646; against the 100-annotator majority: 0.604→0.691. ChaosSNLI: 0.684→0.698 (original), 0.710→0.748 (new). — [arXiv 2109.04408](https://arxiv.org/html/2109.04408)
- **Human label variation study** [peer: Computational Linguistics 2026]. Repeated labelling and soft labels each beat majority-vote training in 68 of 78 settings. The LLaMA failures are mostly on hard (single-label) metrics. — [arXiv 2502.01891](https://arxiv.org/html/2502.01891), [Anthology](https://aclanthology.org/2026.cl-1.3/)
- **ChaosNLI** [peer: EMNLP 2020]. Accuracy drops from about 0.9 to 0.5 as human agreement falls; on the lowest-agreement bin most models stay under 60%. The authors question whether improving that part is "advisable or useful" (Sec. 5.4). — [arXiv 2010.03532](https://arxiv.org/html/2010.03532)

**Generation and QA**
- **Simulated multiple references (SMRT)** [peer: EMNLP 2020]. +1.2 to +7.0 BLEU in low-resource MT. In the Bengali-English ablation the gain is +2.7, +3.7, +1.6, +0.8 at 15k, 25k, 50k, 100k lines and +0.1 (not significant) at 132k. — [ACL Anthology](https://aclanthology.org/2020.emnlp-main.7.pdf)
- **A²Search** [peer: ICLR 2026]. Mines alternative answers for 19.0% of 49,938 training questions and rewards answer-set F1. Against the same 7B setup trained with single references (Table 4): HotpotQA 45.6→49.5, NQ 49.3→51.4. The model may output several answers (about 25% of questions), so this is not a single-output gain. — [arXiv 2510.07958](https://arxiv.org/html/2510.07958), [ICLR](https://iclr.cc/virtual/2026/poster/10011662)
- **Marginal likelihood / hard EM over latent solutions** [venue not re-verified]. NaturalQuestions-open test EM: first-match 23.6, marginal likelihood 25.8, hard EM 28.1 (Table 3). — [arXiv 1909.04849](https://arxiv.org/html/1909.04849)
- **Reference coverage in correction tasks** [peer: ACL 2018]. A perfect corrector would get an expected accuracy of only about 0.5 even with 20 references; F0.5 is 0.42 with two. — [arXiv 1804.11254](https://arxiv.org/html/1804.11254)

### Inferences
- [inference] Rewarding alternatives removes a penalty; it does not move probability toward the annotator's option. With one reference, exec should stay flat or drop slightly. LiteGUI and ChaosMNLI show this pattern; ASL is the counterexample.
- [inference] Hard EM does not transfer: its latent solutions all lead to the *same* gold answer, whereas ours lead to different taps.
- [inference] SMRT-type paraphrase references address wording, not which element to tap, and our 63k training steps are past the size where SMRT helped in its ablation.

### Gaps
- No paper reports multi-valid training on AndroidControl *instruction generation*. All GUI results above predict actions.
- GUI-Libra, ASL and LiteGUI give no seed-level confidence intervals for these rows.

## 3. Can a model learn which valid option annotators tend to choose?

### Takeaway
Partly. A ranker trained on reference matches over the model's own candidates has the strongest evidence, but its gain is small once the proposer is already fine-tuned.

### Cited Findings
- **Direct Action Ranking (DAR)** [preprint, Oct 2026]. LoRA on an 8B VLM with a scoring head, listwise plus pointwise loss, labels = "matches the reference". 3,000 AndroidControl decisions. — [arXiv 2610.24372](https://arxiv.org/html/2610.24372)
  - Zero-shot 7B proposer: top-1 match 43.8%, at least one match among ≤3 candidates 56.1%, DAR selection 50.1% (Secs. 4.1, 5.2).
  - Proposer SFT (32B) lifts greedy match 61.4→65.4 and shrinks the mean candidate set from 2.73 to 1.34; DAR adds 2.7 points on top (Sec. 5.4).
  - More labels help: ranking AUROC 0.900→0.957 over a nested training pool (Sec. 5.2).
- **Data-size curve on AndroidControl** [peer: NeurIPS 2024 D&B]. Step accuracy from high-level goals, PaLM 2S, rank-64 LoRA (Table 4): 54.8 with 1k episodes, 69.6 with 10k, 71.5 with all. Growth is linear in log(data); the authors extrapolate 1M episodes for 95%. — [arXiv 2406.03679](https://arxiv.org/html/2406.03679)
- **Sampling headroom** (GUI-Libra, Table 3, AC-high, Pass@1→Pass@4): 3B 57.3→67.1, 4B 62.3→68.6, 8B 64.3→70.6. — [arXiv 2602.22190](https://arxiv.org/html/2602.22190)
- **Annotator identity carries signal** [venue not re-verified]. Adding annotator IDs to BERT: OpenBookQA 52.2→56.4 (p=0.018), MNLI 82.9→84.5, CommonsenseQA 53.6→55.3 (p=0.12). These annotators *wrote* the examples. Generalising to unseen annotators on OpenBookQA costs up to 23 points. — [arXiv 1908.07898](https://arxiv.org/html/1908.07898)

### Inferences
- [inference] On a step with several valid options, best possible single-reference accuracy equals the share of annotators choosing the most popular one. If the model is calibrated, its majority sample is already the best bet, and the annotator's choice being a minority sample in our ambiguous cases is what calibration predicts.
- [inference] Upper bound for us: 60% reachable × 5.7 points ≈ 3.4 points with a perfect selector. Our non-trained selectors already fail (majority by pointer cluster 60.64 to 64.26 vs greedy 63.45 [val]), consistent with little signal in sample frequency.
- [inference] **A cheap test decides this (CPU, existing val samples).** Bin steps by the share of samples in the largest pointer cluster and compare with how often that cluster hits the gold tap. If the two agree, the block is irreducible from this input. If the cluster is right clearly less often than its share, there is a learnable convention.
- [inference] **A second free test.** AndroidControl has 15,283 demonstrations but 14,548 unique goals (Table 1 of the dataset paper). Repeated goals whose screens match could give a human-human agreement rate, the missing ceiling number. App state may differ, so the usable set may be small.
- [inference] DAR differs from our failed next-screen selector on the point where that one failed: its negatives are the proposer's own samples. It is still an inference-time component, and +2.7 was measured on a 32B proposer over all error types.

### Gaps
- No study found that fine-tunes on majority-choice versus minority-choice targets for GUI steps.
- No GUI dataset with annotator IDs was found, so annotator modelling cannot be applied directly.

## 4. Instruction generation for navigation, and referring expressions

### Takeaway
These fields treat ambiguity as "the text fits several objects", with the target given. Their training gains are real but address naming and grounding, not choosing among valid next steps.

### Cited Findings
- **Marky-mT5** [peer: CVPR 2022]. Human wayfinding success on R2R val-unseen (Table 1, N=783 per model): older speakers 42.0%, same speaker trained on the larger RxR 57.8%, with landmark grounding 64.9 to 70.8%, human instructions 74.9%. — [arXiv 2111.12872](https://arxiv.org/html/2111.12872)
- **Listener-guided selection** [peer: Findings of ACL 2023]. Reranking 10+1 candidates with an ensemble of listeners (Table 4, human success): GPT-2 speaker 36.0→46.7, LSTM 49.3→54.7, Transformer 54.7→52.0; humans 76.0. — [arXiv 2301.05149](https://arxiv.org/html/2301.05149)
- **HEAR** [peer: EMNLP 2024]. Keeps the instruction and shows likely errors plus alternatives. Success 68.9→77.8% with 80 users; the 85% intervals are ±7.1 and ±6.3, and HEAR's success gain is not marked significant in Table 4. — [arXiv 2402.16973](https://arxiv.org/html/2402.16973), [Anthology](https://aclanthology.org/2024.emnlp-main.42)
- **Discriminative training for unambiguous descriptions (MMI)** [venue not re-verified]. Comprehension precision of generated text 0.751→0.799 (G-Ref val, ground-truth proposals, Table 2); descriptions judged as good as or better than human captions 15.9%→20.4%. — [arXiv 1511.02283](https://arxiv.org/html/1511.02283)
- **RefOI** [peer: COLM 2025]. Human listeners identify the object from GPT-4o text 59.8% of the time (default prompt) against 92.2% for human speech. For most models the main failure is text matching several objects. — [arXiv 2504.16060](https://arxiv.org/html/2504.16060)

### Inferences
- [inference] These results speak to our "right element, vague name" errors (3 of 81 val cases), not to the ambiguous block.

### Gaps
- No work found where a navigation speaker is trained with several acceptable *routes* as targets and tested with humans.

## 5. Trained components for multi-valid next steps, and "use the next screen to decide equivalence"

### Takeaway
The idea is taken. The closest paper is Transition-Equivalent Supervision (NeurIPS 2026), then ASL (CVPR 2026 Findings). Neither can be claimed as new by us.

### Cited Findings
- **Transition-Equivalent Supervision (TES)** [peer: NeurIPS 2026 poster]. Turns demonstrations into transition descriptors, trains the agent to predict the intended transition, and an executor to pick *any verified action* that realises it; checks the state change at inference. The abstract claims better equivalent-step success and alternative-action recall on web, mobile and desktop but gives no numbers. — [NeurIPS page](https://neurips.cc/virtual/2026/poster/152618)
- **ASL** defines action meaning as the state transition it causes. The next state is *predicted* as text by an LLM, then compared with BERT similarity. — [arXiv 2506.17697](https://arxiv.org/html/2506.17697)
- **GUI-Shift** [peer: ICLR 2026 Poster]. States that several actions can yield the same next state and that SFT penalises them; trains by RL to recover the action from a screen pair. AC-High exact match 59.2→70.4 with 2k unlabelled samples, starting from a zero-shot 7B, not from SFT (Table 1). — [arXiv 2505.12493](https://arxiv.org/html/2505.12493)
- **LiteGUI** uses human-verified sets of valid actions, 11k annotations (Sec. 2 above). — [arXiv 2605.07505](https://arxiv.org/html/2605.07505)
- **Evidence against predicted screens for ranking** (DAR): adding predicted next screens changes AUROC by −0.0003 and +0.0005 (95% intervals within ±0.004). Agreement with the *true* next screen was the strongest signal for useful overrides, but it is unavailable at decision time (Secs. 4.2, 5.3). — [arXiv 2610.24372](https://arxiv.org/html/2610.24372)

### Inferences
- [inference] The true next screen is available to us at training time, but only for the annotator's action; an alternative's result must be predicted.
- [inference] One-step screen equivalence covers only part of our cases. Suggestion versus search key often leads to the same page. Filter order does not: screens match only after both steps. For that type, the Mind2Web audit's trick is cheaper: accept an element that is tapped in a *later* step of the same episode. This can be counted on CPU.
- [inference] Best use for the thesis: report a secondary "alternative-accepting" score and the measured share of ambiguous steps, citing Mind2Web (50.6%) and MobiBench. This changes how the gap to 75.7 is read, not exec itself.

### Gaps
- TES full text was not accessible (OpenReview returned 403; no arXiv version found). Its mobile dataset, equivalence test and gains are unknown; read it before writing any novelty statement here.
