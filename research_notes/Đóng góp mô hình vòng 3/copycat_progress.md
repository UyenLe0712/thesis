# Copying from history, and knowing where you are in the task

## 1. Which GUI-agent papers (2023-2026) name repeated actions, loops or history over-reliance and fix it by training?

### Takeaway
Two things are already published: training GUI agents against repetition, and (since 2 December 2026) training them to stop predicting from history instead of the screen. No paper found treats our exact case: a next-step instruction that belongs to another step of the same task, on mobile.

### Cited Findings
- **GPL, the nearest work** (2 Dec 2026, preprint, [arXiv 2612.04357](https://arxiv.org/abs/2612.04357)). It states our diagnosis: demonstrations let the agent "predict the next action from the instruction and its previous actions without reading the current screen", and it names causal confusion.
  - Training: preference pairs with the same goal and history. Text pairs reject a response whose screen description contains one sentence taken from the previous or next screen. Image pairs keep the response and edit one element of the screenshot. Losses are DPO and mDPO plus an anchor term.
  - Gain: OSWorld-Verified 37.6 to 48.0 (Qwen3.5-9B) and 63.6 to 68.3 (UI-Venus-2-9B), Table 1. SFT on the same annotated data gave 35.9 and 61.2 (Table 18).
  - Diagnosis: without the current screenshot, agents still take 37.1-52.3% of the demonstrated actions they take with it. This rises from 32.1-49.0% at steps 2-4 to 53.8-67.5% from step 14 (Tables 11-12).
  - The authors list mobile as untested (Appendix F).
- **TraceR1** (CVPR 2026, [poster](https://cvpr.thecvf.com/virtual/2026/poster/41086); [arXiv 2603.16777](https://arxiv.org/abs/2603.16777)). A planner predicts several future actions; the RL reward subtracts a penalty when three consecutive predicted actions share a type. With vs without the penalty (Fig. 5b): AndroidControl-High 75.3 vs 67.9, GTA 56.7 vs 52.3. The penalty covers the predicted plan, not copying from the given history.
- **VeriGUI** (ACL 2026, [Anthology](https://aclanthology.org/2026.acl-long.1335/)). SFT mixes 70% successful steps with 30% synthetic failures: the previous screenshot is paired with a history claiming the action was done, and the target is "no change" plus a correction. GRPO then rewards action, effect and verification. Qwen2.5-VL-3B, AndroidControl-High, Table 4 (success / loop rate): base 31.2 / 30.0; standard SFT 42.6 / 30.4; robust SFT 41.7 / 26.5; plus GRPO 46.6 / 24.3.
- **MobileWeave** (Nov 2026, preprint, [arXiv 2611.23860](https://arxiv.org/abs/2611.23860)). When the policy repeats an action on an unchanged screen, a stronger teacher takes one step. Teacher steps and later non-looping steps become SFT targets. Table 3: MobileGym 40.8 to 44.3, AndroidWorld 53.4 to 56.0, AndroidLab 59.2 to 64.5; looping trajectories fall 21%, 44% and 31%.
- **LACL-GUI** (Aug 2026, preprint, [arXiv 2608.21830](https://arxiv.org/abs/2608.21830)). A contrastive RL objective prefers short successful trajectories. Its appendix shows our error: the agent keeps clicking the old target "even after the interface state has changed". The objective adds 2.8 points on an OSWorld subset (47.2 to 50.0, Table 2). Repetition is not measured separately.
- **Qwen-UI-Agent** (Jul 2026, preprint, [arXiv 2607.28227](https://arxiv.org/abs/2607.28227)). The RL reward subtracts a term for repeating actions in the history, with mined data for that failure. Repetitive-loop test set: 72.9 to 82.4 (Table 12). The term is not ablated alone.
- **HiconAgent** (CVPR 2026, [poster](https://cvpr.thecvf.com/virtual/2026/poster/37429); [arXiv 2512.01763](https://arxiv.org/abs/2512.01763)). Samples histories of different length inside each GRPO group. AndroidControl-High: none 51.03, uniform 50.53, biased towards full history 52.40 (Table 3). Its stated problem is distraction and cost.
- **Diagnosis only.** Agent-ScanKit (Oct 2025, preprint, [arXiv 2510.00496](https://arxiv.org/abs/2510.00496)) keeps only the step instruction and drops the screen. WAIT predictions then stay the same 97.8-99.3% of the time in four of nine agents, and 0-6.4% in three (Table 3).
- **Closest text-agent methods.** DeLoop (Oct 2026, preprint, [arXiv 2610.19376](https://arxiv.org/abs/2610.19376)): DPO, looping action rejected, first later non-looping action chosen. Qwen3-8B loop rate (Table 2): baseline 57.3, SFT on the chosen action only 37.7, GRPO penalty 15.0, DPO 6.1; success barely moves (25.1 to 25.9). Conversational Inertia (ICML 2026, [PMLR 306](https://proceedings.mlr.press/v306/wan26a.html)) prefers the action generated under a short context over the one under a long context.

### Inferences
- VeriGUI teaches "history says done, screen says not done". We need the opposite: "history says done, the screen agrees, so move on".
- VeriGUI's SFT row matches our RL result: neither plain SFT nor a text-similarity reward contains a signal against copying.
- Do not write "first to address repetition" or "first to reduce history reliance in GUI agents". Defensible wording: "we measure and train against wrong-time instructions, meaning sentences that are correct for another step of the same task, in mobile next-step instruction generation."

### Gaps
- No paper reports accuracy on repeat steps separately. TraceR1 and Qwen-UI-Agent give no intervals for these effects.

## 2. Copycat and causal-confusion methods: loss, ablation, gain

### Takeaway
The cheapest well-supported method is keyframe reweighting: train a history-only model, then upweight the steps it predicts badly. Random history dropout repeatedly fails.

### Cited Findings
- **Causal confusion** (NeurIPS 2019, [arXiv 1905.11979](https://arxiv.org/abs/1905.11979)). Adding history improves validation perplexity (0.834 vs 0.989) but worsens driving distance (144.92 vs 268.95), Table 1. The fix needs rollouts or expert queries.
- **Target-conditioned adversary** (NeurIPS 2020, [arXiv 2010.14876](https://arxiv.org/abs/2010.14876)). An adversary tries to recover the previous action from the embedding, given the current action; an information bottleneck is added. Hopper reward, Table 2: history cloning 293, full method 1086, without adversary 322, without bottleneck 683, history dropout 223.
- **Keyframe reweighting** (ICML 2021, [PMLR 139](https://proceedings.mlr.press/v139/wen21d.html)). Each sample is weighted by the error of a policy that sees only past actions; inference is unchanged. CARLA success, Table 1: 33.0 to 43.4 with speed input, 25.7 to 36.8 without. Without speed input, history dropout gives 25.3 and reweighting by action frequency 20.3. Ordinary frames get marginally worse, and noisy labels are upweighted.
- **Residual action prediction** (ECCV 2022, [ECVA](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136990386.pdf)). A memory stream predicts the change in action from history; its feature enters the policy through a stop-gradient. Dense traffic, Table 2: history cloning 34.1, keyframe 41.9, this method 52.0; without stop-gradient 45.0 (Table 4).
- **VLA follow-ups point both ways.** HAMLET (ICLR 2026 per its PDF, [arXiv 2510.00695](https://arxiv.org/abs/2510.00695)) finds naive multi-frame input costs 3.3% on RoboCasa and 8.8% on LIBERO, and blames causal confusion. Past-Token Prediction (CoRL 2025, [PMLR 305](https://proceedings.mlr.press/v305/villasevil25a.html)) finds diffusion policies under-use history and adds past-action prediction.

### Inferences
- Transfer: fine-tune a copy without the screenshot, score each gold sentence with it, and upweight steps where that copy is confident and wrong. It also flags "wait" and scroll repeats for downweighting.
- Reweighting mainly targets the 274 earlier-step errors. It gives no direct signal for the 181 later-step errors.
- The adversary and residual losses assume low-dimensional actions; moving them to free text is untested. History dropout is not worth a run, given these results and our own 19-point loss without history.

### Gaps
- All gains are closed-loop control scores. No source gives an effect size that transfers to per-step text accuracy.

## 3. Has a history-only bias branch (product of experts, RUBi) been used for generation or agents?

### Takeaway
Not found for GUI or web agents. The nearest use is Visual Dialog, where cutting the history shortcut raised NDCG by 3-5 points. Classification results show an in-distribution cost.

### Cited Findings
- **Learned-mixin** (EMNLP 2019, [Anthology](https://aclanthology.org/D19-1418/)). Adds a frozen bias model's log-probabilities during training only. VQA-CP v2, Table 3: none 39.18, reweighting 40.06, plain product 39.93, learned-mixin 48.69, with entropy penalty 52.05.
- **RUBi** (NeurIPS 2019, [arXiv 1906.10169](https://arxiv.org/abs/1906.10169)). A question-only branch masks logits: +8.65 on VQA-CP v2, but -1.94 on in-distribution VQA v2.
- **JTT** (ICML 2021, [PMLR 139](https://proceedings.mlr.press/v139/liu21f.html)). Upweights the first model's errors: closes 75% of the worst-group gap, with average accuracy 4.2% below the best.
- **Visual Dialog** (CVPR 2020, [CVF](https://openaccess.thecvf.com/content_CVPR_2020/html/Qi_Two_Causal_Principles_for_Improving_Visual_Dialog_CVPR_2020_paper.html)). Removing the direct history-to-answer link raises NDCG by 3.1 to 4.7 across four models (Table 2).
- **Visual Dialog, modality balance** (AAAI 2020 per its PDF, [arXiv 2001.06354](https://arxiv.org/abs/2001.06354)). Image-only beats full history on NDCG (61.04 vs 57.81) but loses on MRR (61.25 vs 64.47), Table 2.
- **Unlikelihood on copied context** (ACL 2020, [Anthology](https://aclanthology.org/2020.acl-main.428/)). Penalises tokens in n-grams copied from the context; context repetition falls 69% on ConvAI2 at near-constant perplexity.

### Inferences
- Our test set is in-distribution, so the RUBi and JTT losses are the relevant warning.
- Unlikelihood also blocks correct repeats, so it must apply only where gold differs from the copied sentence.

### Gaps
- No evidence found for learned-mixin with an autoregressive vision-language generator.

## 4. Contrastive or preference training with "right sentence, wrong time" negatives

### Takeaway
Both halves of the idea have precedent. History steps as negatives for next-step generation date from 2023, and same history with another screenshot is in GPL. The open part is the full target sentence of the previous or next step as the rejected output of a GUI policy.

### Cited Findings
- **GPL** ([arXiv 2612.04357](https://arxiv.org/abs/2612.04357), preprint) covers both sides.
  - Wrong-time text (Table 7): 992 "stale" and 1,045 "lingering" pairs keep the correct action and falsify one description sentence. Only 37 "premature" pairs also swap in the next step's action.
  - At an equal 91 updates, text pairs alone reach 39.6, image pairs alone 44.6, both 48.0, from a base of 37.6 (Table 14).
  - Using the previous screenshot as the image negative was tested: 44.7 success, below 48.0 for element edits. Screen sensitivity hardly moves (54.7 to 55.5 vs 63.0), Table 15.
- **Multimedia Generative Script Learning** (Findings of ACL 2023, [Anthology](https://aclanthology.org/2023.findings-acl.63/)). The authors saw their model paraphrase input steps, so they added an InfoNCE loss with the history steps ("self-negatives") and similar retrieved steps as negatives. BLEU-4 rises 3.13 to 3.31 (gardening) and 4.66 to 4.85 (crafts), Tables 3-4. 4-gram overlap with history falls 0.38 to 0.35 and 0.06 to 0.05 (Table 5). Future steps are not used as negatives. The domain is how-to articles.
- **StepReflect** (Aug 2026, preprint, [v1](https://arxiv.org/abs/2608.05587v1)). Trains a mobile GUI verifier, not a policy, with negatives that pair an action with a past or future state of the same trajectory (Appendix A.4). No ablation of these negatives was seen, and v2 drops the description.
- **CITL** (AAAI 2022, page not checked; [arXiv 2112.04138](https://arxiv.org/abs/2112.04138)). Navigation: sub-instructions shuffled or repeated at random serve as negatives. I saw no ablation isolating them.
- **SACA** (Mar 2026, preprint, [arXiv 2603.09740](https://arxiv.org/abs/2603.09740)). Navigation: a contrastive loss only at the step where the rollout diverges. Removing it lowers success 60.3 to 57.3 (R2R-CE) and 60.3 to 56.4 (RxR-CE).
- **ReWiND** (CoRL 2025, [PMLR 305](https://proceedings.mlr.press/v305/zhang25a.html)). Robotics reward model: rewound videos teach that progress can go backwards. Without rewinding, rollout ranking correlation falls 0.82 to 0.56 (Table 2).

### Inferences
- Best candidate: DPO where chosen is the gold sentence and rejected is the gold sentence of an adjacent step, with goal, history and screenshot unchanged. Adding the image side gives a replication of GPL on mobile, so GPL must be cited as concurrent work.
- Start with the negatives the model really produces (it already emits 455 such sentences on test; mine the equivalent on training data). DeLoop suggests the contrast matters more than extra SFT: 6.1 vs 37.7 loop rate.
- Include correct-repeat steps ("wait", repeated scroll, repeated tap) with the repeat as the chosen side. Otherwise the model learns "never repeat".
- Filter false negatives: where two steps can be done in either order, the next step's sentence may be valid now.
- Expected size: the gold sentence rescues 264 of the 455 steps (5.9 points), which is a ceiling. Qwen-7B prompting and our earlier descriptor-ORPO arm each rescue about 98 (2.2 points), before losses elsewhere. A net gain of +1 to +2 is a reasonable planning figure, close to our detection limit.

### Gaps
- No ablation anywhere separates previous-step from next-step negatives. GPL has 37 next-step pairs, too few to judge.
- GPL's gains are closed-loop on desktop with 9B models; nothing shows the size for a 3B model scored per step.

## 5. Progress supervision and previous-screenshot input: what do ablations show?

### Takeaway
Progress losses add about 2 points in navigation and sometimes hurt. Earlier screenshots help on some datasets but add only +0.6 to +1.2 on AndroidControl.

### Cited Findings
- **Self-monitoring agent** (ICLR 2019, [arXiv 1901.03035](https://arxiv.org/abs/1901.03035)): unseen success 0.42 to 0.44 from the progress loss, 0.46 when progress also guides inference (Table 2).
- **AuxRN** (CVPR 2020, [CVF](https://openaccess.thecvf.com/content_CVPR_2020/html/Zhu_Vision-Language_Navigation_With_Self-Supervised_Auxiliary_Reasoning_Tasks_CVPR_2020_paper.html)): progress loss 46.40 to 48.57 unseen success (Table 2). Its re-implementation of the earlier monitor reached only 46.57 (Table 4).
- **BPP**, negative (Feb 2026, preprint, [arXiv 2602.15010](https://arxiv.org/abs/2602.15010)): predicting the true history state raised in-distribution state accuracy (74.8 to 85.7) but cut rollout success from 55.5% to 19.0% (Fig. 4).
- **VeriGUI** rewards ([Table 6](https://aclanthology.org/2026.acl-long.1335/)): action only 42.9, plus verification 44.2, plus effect 46.6.
- **BacktrackAgent** (venue not verified, [arXiv 2505.20660](https://arxiv.org/abs/2505.20660)): judging the outcome gives +5.65 task success with the real next page, +0.70 with a simulated one (Table 3).
- **State-transition pretraining** (Jul 2026, preprint, [arXiv 2607.24112](https://arxiv.org/abs/2607.24112)): inverse and forward dynamics, AndroidControl-High 71.1 to 72.0.
- **GUI-Rise** (NeurIPS 2025 per its PDF, [arXiv 2510.27210](https://arxiv.org/abs/2510.27210)): structured reasoning with progress estimation lowers accuracy under SFT alone (Table 4).
- **SimpAgent** (ICCV 2025, [CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Chen_Less_is_More_Empowering_GUI_Agent_with_Context-Aware_Simplification_ICCV_2025_paper.html)), fine-tuned 2B model, action history vs plus four screenshots: AndroidControl-High 67.8 vs 68.4, GUI-Odyssey 69.0 vs 74.9 (Tables 3-4), at 3.4 times the compute.
- **GUIOdyssey** (ICCV 2025, [arXiv 2406.08451](https://arxiv.org/abs/2406.08451)), Table 4: no history 55.60, actions 63.44, screenshots 60.30, both 63.60.
- **PAL-UI** (preprint, [arXiv 2510.00413](https://arxiv.org/abs/2510.00413)), AndroidControl-High, Table 3: actions 47.1, plus five screenshots 48.3, plus all screenshots 45.5.

### Inferences
- A standalone progress head is a weak bet. A "did the screen change after the last step" signal has better support, because it uses evidence the model can see.
- The small AndroidControl gain is an average and may hide a larger effect on repeat steps.

### Gaps
- No paper splits previous-screenshot gains by repeat and non-repeat steps.
