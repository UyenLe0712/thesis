# Cross-step exposure bias and trajectory-level training for step-by-step instruction / guide generation and multi-step GUI agents (2015–2026)

Scope: whether "training robust to self-generated history" (cross-step scheduled sampling, DAgger-style aggregation, trajectory-level RL) is a strong, defensible new model component for the thesis (Qwen2.5-VL-3B QLoRA, S1 → GRPO+SPICE ck500, AndroidControl, exec via frozen UGround-V1-2B), how to implement it cheaply on Kaggle T4, and what gains to expect.
Labels: [đo] = measured in a cited source or in this repo; [suy] = my inference. "Preprint" = arXiv only, no peer-reviewed venue found.
Research date: 10/12/2026. Notes in English; final report will be Vietnamese.

Project baseline used throughout. Source: `report/320_VIEC_CAN_CAP_NHAT_LUAN_VAN_23_10.md` §7, local file. Protocol: decode each test task from step 0. The model's previous output replaces the gold previous instruction in the history field. Screens stay gold (offline replay).
- exec, gold history → self history: S1 59.11 → 54.96 (−4.15 [−5.35; −2.99]; rescued 128, broken 313). ck500 60.65 → 56.44 (−4.21 [−5.33; −3.13]). ck500 − S1: +1.55 with gold history, +1.48 [+0.54; +2.43] with self history (p = 7.5e−4). [đo]
- Clean subset, every step has an image (1,105 tasks, 3,492 tap steps): S1 59.74 → 55.67; ck500 61.00 → 57.33. ck500 − S1: +1.26 with gold history, +1.66 with self history. [đo]
- Action-type accuracy, tap steps: S1 92.54 → 89.16 (−3.38); ck500 94.42 → 92.67 (−1.75). [đo]
- Action-type accuracy, non-tap steps: S1 85.97 → 81.32 (−4.65); ck500 84.29 → 76.83 (−7.45). [đo]
- From step 1 onward, 50–80% of generated sentences differ from the gold-history run. The share rises with step position. [đo]
- Code that already does self-history decoding: `runs/tuantu/gen_tuantu.py` (`--history self|gold`). Train prompts take history from `harness/build_train_data.py:173` (`"history": g["steps"][:sid]`, all previous gold instructions). GRPO prompts read `r["history"]` in `harness/grpo_spice.py:88`. Swapping the history field is therefore a data-only change. [đo, read from code]

---

## Q1. Foundational methods (venues verified), what they say about the size of exposure bias and its fixes, and known criticisms

### Takeaway
Fixes for training on gold prefixes are old and peer-reviewed: SEARN (MLJ 2009), DAgger (AISTATS 2011), scheduled sampling (NIPS 2015), MIXER (ICLR 2016) and professor forcing (NIPS 2016). How much exposure bias matters is disputed: He et al. (EMNLP 2021) find limited, non-incremental distortion with self-recovery, while Arora et al. (Findings ACL 2022) find real error accumulation. For a committee, the defensible position is to measure the gap in our own task first (we did: about −4.2 exec). Do not assume the gap is large in general.

### Cited Findings
- **Scheduled sampling.** Bengio, Vinyals, Jaitly, Shazeer, "Scheduled Sampling for Sequence Prediction with Recurrent Neural Networks", NIPS 2015 (Advances in NeurIPS 28) — [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2015/hash/e995f98d56967d946471af29d7bf99f1-Abstract.html).
  - Decay schedules for ϵ_i, the probability of using the gold token: linear ϵ_i = max(ϵ, k − c·i); exponential ϵ_i = k^i; inverse sigmoid ϵ_i = k/(k + exp(i/k)). [đo] — [paper PDF](https://proceedings.neurips.cc/paper_files/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)
  - Image captioning, MSCOCO dev, Table 1 (BLEU-4 / METEOR / CIDEr): baseline 28.8 / 24.2 / 89.5; scheduled sampling 30.6 / 24.3 / 92.1; always sampling 11.2 / 15.7 / 49.7; uniform scheduled sampling 29.2 / 24.2 / 90.9. Ensembles: baseline ×10 30.7 / 25.1 / 95.7; scheduled sampling ×5 32.3 / 25.4 / 98.7. — [paper PDF](https://proceedings.neurips.cc/paper_files/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)
  - Parsing, WSJ 22 F1, Table 2: baseline 86.54; scheduled sampling 88.08; scheduled sampling + dropout 88.68. Always sampling produced invalid trees, so no F1. — same PDF
  - Speech, Table 3, frame error rate (FER). "Next step" feeds gold history, i.e. the teacher-forced score; "decoding" uses own predictions.
    - Baseline: next step 15.0, decoding 46.0.
    - SS ϵ 0.25→0: next step 34.3, decoding 34.5.
    - SS ϵ 0.5→0: next step 34.1, decoding 35.0.
    - SS ϵ 0.9→0.5: next step 19.8, decoding 42.0.
    - Always sampling: next step 34.6, decoding 35.8.
    - Read: scheduled sampling buys decoding robustness at a large cost in the teacher-forced score. — same PDF
  - Granularity. Footnote 2: "We also tried to flip the coin once per sequence, but the results were much worse." The captioning text adds that this gave results "as poor as the Always Sampling approach". — same PDF
- **Critique of scheduled sampling.** Huszár, "How (not) to Train your Generative Model: Scheduled Sampling, Likelihood, Adversary?", arXiv 1511.05101, 2015, **preprint**: "the objective function underlying scheduled sampling is improper and leads to an inconsistent learning algorithm." — [arXiv](https://arxiv.org/abs/1511.05101)
- **DAgger.** Ross, Gordon, Bagnell, "A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning", AISTATS 2011, PMLR 15:627–635.
  - Sequential prediction in which future observations depend on past predictions "leads to poor performance in theory and often in practice".
  - The iterative algorithm is no-regret and "must find a policy with good performance under the distribution of observations it induces".
  - — [PMLR](https://proceedings.mlr.press/v15/ross11a.html)
- **SEARN.** Daumé III, Langford, Marcu, "Search-based Structured Prediction", Machine Learning 75(3):297–325, 2009. A meta-algorithm that reduces structured prediction to classification on states the learned policy reaches. — [DBLP](https://dblp.org/rec/journals/ml/DaumeLM09); [arXiv 0907.0786](https://web3.arxiv.org/abs/0907.0786)
- **MIXER.** Ranzato, Chopra, Auli, Zaremba, "Sequence Level Training with Recurrent Neural Networks", ICLR 2016 (DBLP key conf/iclr/iclr2016).
  - Trains on sequence-level test metrics (BLEU/ROUGE) with a REINFORCE-based mix.
  - Beats strong baselines under greedy decoding and is competitive with beam-search baselines while "several times faster".
  - — [arXiv](https://arxiv.org/abs/1511.06732)
- **Professor forcing.** Lamb, Goyal, Zhang, et al., NIPS 2016. Adversarial domain adaptation that makes free-running hidden-state dynamics match teacher-forced ones. — [arXiv 1610.09038](https://arxiv.org/pdf/1610.09038); [NIPS 2016 reviews page](https://papers.nips.cc/paper_files/paper/2016/file/16026d60ff9b54410b3435b403afd226-Reviews.html)
- **Exposure bias may be small (self-recovery).** He, Zhang, Zhou, Glass, "Exposure Bias versus Self-Recovery: Are Distortions Really Incremental for Autoregressive Text Generation?", EMNLP 2021, pp. 5087–5102.
  - "the distortion induced by the prefix discrepancy is limited, and does not seem to be incremental during the generation".
  - The authors report "an interesting self-recovery ability of the LM".
  - — [ACL Anthology](https://aclanthology.org/2021.emnlp-main.415)
- **Exposure bias does matter (imitation-learning view).** Arora, El Asri, Bahuleyan, Cheung, "Why Exposure Bias Matters: An Imitation Learning Perspective of Error Accumulation in Language Generation", Findings of ACL 2022, pp. 700–710.
  - Teacher forcing equals behavior cloning under a particular loss.
  - Teacher-forced models do accumulate errors, and perplexity does not capture this.
  - Lower exposure bias correlates with better generation quality.
  - — [ACL Anthology](https://aclanthology.org/2022.findings-acl.58)
- **Generalization framing.** Schmidt, "Generalization in Generation: A closer look at Exposure Bias", WNGT 2019 (EMNLP workshop), pp. 157–167. Argues that generalization, not the train/test prefix mismatch itself, is the core issue. — [ACL Anthology](https://aclanthology.org/D19-5616/)
- **Exposure bias and hallucination.** Wang & Sennrich, "On Exposure Bias, Hallucination and Domain Shift in Neural Machine Translation", ACL 2020, pp. 3544–3552.
  - Minimum Risk Training, which avoids exposure bias, lowers hallucination under domain shift: out-of-domain hallucinations 33% → 26%, BLEU 11.2 → 12.0.
  - The authors caveat that it is "still not clear whether the improvements ... result from the alleviation of exposure bias".
  - — [ACL Anthology](https://aclanthology.org/2020.acl-main.326/); numbers per [arXiv/ar5iv](https://ar5iv.labs.arxiv.org/html/2005.03642), seen via search snippet
- **Sentence-level oracle sampling in NMT.** Zhang, Feng, Meng, You, Liu, "Bridging the Gap between Training and Inference for Neural Machine Translation", ACL 2019, pp. 4334–4343, Best Long Paper. Samples context words from the gold sequence and from a predicted sequence selected by a sentence-level optimum. The abstract gives no BLEU numbers. — [ACL Anthology](https://aclanthology.org/P19-1426/)

### Inferences
- [suy] Scheduled sampling was invented at token level. Our variant would sit at step level: each history slot is a whole generated instruction. Bengio's negative result for per-sequence coin flips comes from training from scratch, where whole-sequence self-feeding is degenerate. It does not transfer directly to starting from a trained S1, where whole-history substitution is the realistic test condition. UBARv2 and Cui et al. (Q2) work at turn/utterance level and report gains.
- [suy] The Bengio speech table is the best citation for the main risk. Training on own predictions can raise the gold-prefix error a lot: FER 15.0 → 34.3 while decoding FER falls 46.0 → 34.5. Expect, and report, a possible drop in teacher-forced exec.
- [suy] He et al. 2021 vs Arora et al. 2022 means the committee cannot be told that "exposure bias is known to be large". Our own number (about −4.2 exec, p ≈ 1e−19) is the evidence that it matters in this task.
- [suy] Part of the −4.2 may be information loss: a wrong history removes "what has been done", which gold history provides. That part is not "bias" and no training can recover it. Q5 gives a diagnostic that separates the two.

### Gaps
- The O(T²ε) vs O(Tε) compounding-error bound usually attributed to Ross & Bagnell 2010 / Ross et al. 2011 is not in the abstracts I fetched. Verify in the PDF before quoting it.
- He et al. 2021 full-paper numbers (how much distortion) were not extracted.
- Zhang et al. 2019 BLEU gains were not extracted; they are in the PDF.

---

## Q2. Applications to multi-step generation where earlier generated steps condition later ones, and the gains measured under model-generated history

### Takeaway
Cross-step (turn-, utterance- or step-level) "use your own earlier outputs as context during training" has direct precedents with measured gains.
- Dialogue: Cui et al. 2022 (preprint) and UBARv2 (preprint).
- Navigation agents: student-forcing in R2R (CVPR 2018).
- GUI agents: UI-S1 semi-online RL (preprint), GUI-Reflection (NeurIPS 2025), LEAP DAgger-style for LLM agents (ICLR 2025).
Gains under self-generated context are large in dialogue and seen-environment navigation, small in unseen navigation, and rarely reported for the teacher-forced score. I found no paper that applies this to a *speaker* writing step-by-step GUI instructions for a frozen listener/grounder.

### Cited Findings
- **Dialogue, utterance-level ("hierarchical") sampling.** Cui, Meng, Liu, Zhou, Zhang, "Towards Robust Online Dialogue Response Generation", arXiv 2203.03168, 2022, **preprint** (no venue found).
  - Method: pick utterance index i ~ Geo(p = 0.2), clipped at i_max = 10, so earlier utterances are favored. Replace the gold u_i with the model-generated r̂_i, then train on the mixed context. A semi-utterance variant keeps the first j gold tokens as a cue.
  - Gold vs self context gap, Table 1, BART on Wizard of Wikipedia, NLI coherence: gold context c10 93.3%, avg_10 96.5%; predicted context c10 21.9%, avg_10 54.2%.
  - Method gains: c10 21.9 → 33.0; avg_10 54.2 → 68.0; c5 48.7 → 72.3. PPL 17.8 → 17.4, i.e. no loss on the gold-context likelihood.
  - Human evaluation (0–2): self-talk coherence 0.74 → 1.45.
  - — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.03168); venue check: [arXiv](https://arxiv.org/abs/2203.03168)
- **Task-oriented dialogue, session-level scheduled sampling.** UBARv2, arXiv 2209.07239. Each turn draws the model-generated span (e.g. belief state) with probability ε, else the gold span. A later training stage fixes ε instead of decaying it. Venue not verified, so treat as preprint. — [arXiv](https://arxiv.org/abs/2209.07239v1); [ar5iv](https://ar5iv.labs.arxiv.org/html/2209.07239)
- **Vision-and-language navigation, student- vs teacher-forcing.** Anderson et al., "Vision-and-Language Navigation: Interpreting visually-grounded navigation instructions in real environments" (R2R), CVPR 2018. Table 1, Seq2Seq:
  - Val seen: success 27.1% (teacher-forcing) → 38.6% (student-forcing); navigation error 8.01 → 6.01 m.
  - Val unseen: success 19.6% → 21.8%; navigation error 8.61 → 7.81 m.
  - Test: student-forcing 20.4%; no teacher-forcing test number.
  - Student-forcing: "at each step the next action is sampled from the agent's output probability distribution".
  - — [ar5iv](https://ar5iv.labs.arxiv.org/html/1711.07280); venue: [arXiv](https://arxiv.org/abs/1711.07280)
- **Instruction speakers in VLN are trained with supervision, not with a follower-success reward.** Fried et al., "Speaker-Follower Models", NeurIPS 2018: the speaker is used for data augmentation and pragmatic reranking. — [NeurIPS PDF](https://proceedings.neurips.cc/paper/2018/file/6a81681a7af700c6385d36577ebec359-Paper.pdf)
- **Follower-aware speaker.** FOAM (Dou & Peng, arXiv 2206.04294; venue not verified) updates the speaker from follower feedback through bi-level optimization, read as an RL-style reward. — [arXiv](https://arxiv.org/pdf/2206.04294)
- **Multi-sentence / procedural generation with document-level rewards.**
  - Melas-Kyriazi, Rush, Han, "Training for Diversity in Image Paragraph Captioning", EMNLP 2018, pp. 757–761. Paragraph-level self-critical training plus a trigram repetition penalty: Visual Genome paragraphs, CIDEr **16.9 → 30.6**. — [ACL Anthology](https://aclanthology.org/D18-1084/)
  - Bosselut et al., "Discourse-Aware Neural Rewards for Coherent Text Generation", NAACL 2018, pp. 173–184. Recipe generation with learned rewards that model cross-sentence ordering. More coherent and less repetitive than cross-entropy or RL with metric rewards. Numbers not extracted. — [ACL Anthology](https://aclanthology.org/N18-1016/)
- **GUI agents trained on their own history.**
  - UI-S1 (arXiv 2509.11543, **preprint**, Tongyi Lab). Semi-online RL keeps the model's own outputs in the history. When an action diverges from the expert, a Patch Module injects the expert action. Details and numbers in Q3. — [arXiv HTML](https://arxiv.org/html/2509.11543v1)
  - GUI-Reflection (NeurIPS 2025): models trained "mostly on nearly error-free offline trajectories" lack recovery skills. Adds offline SFT plus online reflection tuning with automatically generated pre-error correction and post-error reflection supervision. — [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/937ae0e83eb08d2cb8627fe1def8c751-Abstract-Conference.html); [arXiv](https://arxiv.org/html/2506.08012v1)
  - UI-TARS (arXiv 2501.12326, **preprint**): "reflective online traces", plus iterative training and reflection tuning on the agent's own mistakes. The DPO-on-correction-pairs detail comes only from a secondary summary. — [arXiv](https://arxiv.org/abs/2501.12326)
  - VeriGUI, "Don't Act Blindly" (ACL 2026 per Anthology link; arXiv 2604.05477): Robust SFT on synthetic failure trajectories, then GRPO. Seen via search snippet only. — [ACL Anthology PDF](https://aclanthology.org/2026.acl-long.1335.pdf)
- **DAgger-style iterative relabeling for LLM agents.** LEAP, Choudhury & Sodhi, "Better than Your Teacher: LLM Agents that learn from Privileged AI Feedback", ICLR 2025. Iterative fine-tuning in which a teacher with privileged information relabels states the student visits. Improves behavior-cloning agents on ALFWorld, WebShop and InterCode Bash. — [ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1c60ed2b01120d383eebf12dc7a0e138-Abstract-Conference.html); [arXiv](https://arxiv.org/pdf/2410.05434)

### Inferences
- [suy] The closest structural analogue to our setup is UBARv2 / Cui et al.: generated text from earlier turns replaces gold context, and the target stays gold. Their gains are reported mainly under self-generated context. Cui reports PPL (a gold-context measure) unchanged, which is the best evidence that the teacher-forced score need not drop.
- [suy] In the AndroidControl offline setting the screen of step t stays gold whatever we wrote before. So the gold instruction for step t is a valid expert label for any self-generated history. That is exactly DAgger's requirement: an expert label for states the learner induces. It also matches UI-S1's Patch Module with patching always on. Making a DAgger-style dataset needs no emulator.
- [suy] Novelty must be phrased narrowly. The idea (cross-step scheduled sampling or DAgger) is old. What is new is applying it on the *speaker* side of step-instruction generation, with a frozen grounder as the downstream judge. Project rule applies: no "đầu tiên/novel".

### Gaps
- No precedent found for step-by-step GUI *instruction generation* (guide/tutorial generation) trained with self-generated previous steps.
- Visual storytelling (AREL, ACL 2018) and multi-sentence video captioning were not checked for gold vs self context numbers.
- UBARv2 and FOAM venues were not verified.

---

## Q3. How GUI-agent papers on AndroidControl / AITW handle history in training and evaluation, the measured teacher-forced vs autoregressive gap, and methods that closed it

### Takeaway
The default static protocol on AndroidControl, AITW and GUI-Odyssey feeds the **ground-truth action history**, i.e. teacher-forced. I found no GUI paper that reports the exact gold vs predicted history gap on AndroidControl step accuracy. The closest is UI-S1's Semi-Online Performance (SOP): replay AndroidControl-Test with the model's own history.
- SOP correlates far better with online AndroidWorld (R² 0.934) than static AndroidControl-High does (R² 0.470).
- Semi-online RL on own histories nearly doubles SOP progress over offline RL (PG 18.3 → 30.6).
Our −4.15 / −4.21 exec gap is therefore a measurement the GUI literature mostly does not report, which makes it a defensible contribution in its own right.

### Cited Findings
- **AndroidControl.** Li et al., "On the Effects of Data Scale on UI Control Agents", NeurIPS 2024 Datasets & Benchmarks (arXiv comment field): 15,283 demonstrations, 14,548 unique tasks, 833 apps, high- and low-level human instructions. The abstract does not describe the history handling. — [arXiv](https://arxiv.org/abs/2406.03679)
- **Static evaluation uses gold history.** UI-Genie describes static evaluation as one where "only a single frame with ground-truth action history is input". — [arXiv 2505.21496](https://arxiv.org/pdf/2505.21496), seen via search snippet
- **Online vs offline consequences.** The Latent World Action Model paper (arXiv 2610.14228, preprint) notes that in online evaluation the predicted action determines later states, which offline benchmarks do not model. — [arXiv](https://arxiv.org/html/2610.14228), seen via search snippet
- **UI-S1** (Lu et al., arXiv 2509.11543, **preprint**, Qwen2.5-VL-7B) — [arXiv HTML](https://arxiv.org/html/2509.11543v1)
  - Problem: offline RL conditions each step on expert history, which mismatches online execution where the agent conditions on its own outputs.
  - Semi-online rollout: the model's thoughts and actions form its history. The expert trajectory supplies the next state while actions match. On a mismatch, the Patch Module injects the expert action.
  - Patch variants: Thought-Free, Off-Policy Thought, On-Policy Thought. Patch budget ε; the final choice is Thought-Free with ε = 1.
  - Ablation (garbled table, so the column mapping is uncertain): Thought-Free SOP progress 22.3 (ε = 0) → 25.7 (ε = ∞) with 1,000 samples. On-Policy Thought 26.1, Off-Policy 22.6.
  - Reward: r_t = 0.1·r_format + 0.4·[format]·r_type + 0.5·[format·type]·r_acc.
  - Return: R_t = Σ_{k≥t} γ^{k−t} r_k with **γ = 0.5**; γ = 0 (no future reward) is worst, per their Figure 6.
  - Advantage: **A = A^E + ω·A^S** with ω = 1. A^S normalizes the return across rollouts at the same step; A^E normalizes the trajectory return. Dynamic sampling requires advantage std > 0.3.
  - SOP definition: on AndroidControl-Test, PG = mean of (steps completed / task length), TSR = fraction of fully completed tasks.
  - SOP correlation with AndroidWorld: R² = 0.934. AndroidControl-High (static) R² = 0.470; GUI Odyssey R² = 0.398.
  - Main table, SOP PG/TSR · AITW-Gen · AndroidWorld:
    - base 16.8/9.1 · 50.5 · 14.9
    - +SFT 17.0/9.3 · 58.9 · 21.7
    - +offline RL 18.3/10.5 · 54.6 · 15.7
    - +semi-online RL only 30.6/16.0 · 70.2 · 30.4
    - UI-S1 (SFT + semi-online) 32.4/16.3 · 74.3 · 34.0
  - Static AndroidControl-High SR: base 52.7 → UI-S1 68.2.
  - Internal inconsistency: base AndroidWorld is 14.9 in one table and 22.0 in another, and the abstract claims +12.0. Cite with care.
- **History length and representation in GUI agents.**
  - HiconAgent (arXiv 2512.01763; the CVF open-access URL lists a CVPR 2026 supplemental), "History Context-aware Policy Optimization".
    - Dynamic Context Sampling: variable-length histories during RL sampling.
    - Anchor-guided History Compression: drops history observations, keeps history actions as anchors.
    - 3B model vs GUI-R1-7B on GUI-Odyssey: +8.46% grounding, +11.32% step SR; "comparable" on AndroidControl/AITW.
    - — [arXiv](https://arxiv.org/abs/2512.01763); [CVF supplemental](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Zhou_HiconAgent_History_Context-aware_CVPR_2026_supplemental.pdf)
  - GUI-Rise (NeurIPS 2025): the agent writes summaries of its own history, rewarded by how well they support later actions. — [NeurIPS PDF](https://proceedings.neurips.cc/paper_files/paper/2025/file/f144ab9985c739a5091ec188a2688644-Paper-Conference.pdf), seen via search snippet
  - SimpAgent, "Less is More" (ICCV 2025): drops history tokens, with a consistency-guided objective. — [CVF](https://openaccess.thecvf.com/content/ICCV2025/papers/Chen_Less_is_More_Empowering_GUI_Agent_with_Context-Aware_Simplification_ICCV_2025_paper.pdf), seen via search snippet
- **Online RL for device control (trajectory-level, emulator-based).**
  - DigiRL (NeurIPS 2024): offline RL, then offline-to-online RL with a VLM evaluator. A 1.3B VLM reaches 67.2% success on AITW vs 17.7%. Sources differ on what the 17.7% baseline is (SFT vs GPT-4V/Gemini wrappers), so check the camera-ready. — [arXiv](https://arxiv.org/abs/2406.11896); [NeurIPS 2024 poster](https://neurips.cc/virtual/2024/poster/96658)
  - DistRL (ICLR 2025): asynchronous distributed online RL, about 3× training efficiency, 20% relative success gain on general Android tasks. — [arXiv](https://arxiv.org/html/2410.14803v5)
- **Offline step score and online success can move in opposite directions.** "How Mobile World Model Guides GUI Agents?" (arXiv 2605.10347, **preprint**, Qwen3-VL-8B): fine-tuning on world-model-collected trajectories lowers offline AndroidControl step accuracy 40.2 → 28.7 (click 39.4 → 20.7) while online AndroidWorld rises 40.1 → 45.0. The authors attribute the drop to rendered vs real screenshot shift, not to history. — [arXiv HTML](https://arxiv.org/html/2605.10347)
- **Label-noise confound.** AndroidControl-Curated (arXiv 2510.18488, preprint) reports "Wrong Ground Truth" in 37.63% of audited samples. Seen via search snippet only; it is one paper's audit. — [arXiv](https://arxiv.org/pdf/2510.18488)

### Inferences
- [suy] Our setting (gold screens, self-generated *instruction* history) is UI-S1's semi-online setting with the patch always on. Our self-history exec (54.96 / 56.44) is the speaker-side counterpart of SOP. Citing UI-S1's R² result (SOP 0.934 vs static 0.470) is the strongest published argument that the self-history number matters, but it is a preprint.
- [suy] For the thesis title (generate a user guide from a use case and UI screens), deployment is exactly "gold screens + own previous steps". This is the most persuasive committee argument: the self-history condition is the real use case, and teacher-forced exec is the per-step diagnostic.
- [suy] Mechanism of the drop differs by model. For S1, the tap-step action-type drop (−3.38) is a large share of the exec drop (−4.15), so history mostly corrupts the action-type decision. For ck500 the action-type share is smaller (−1.75 of −4.21), so more of its drop is at element level. On non-tap steps, ck500 is hurt more than S1 (−7.45 vs −4.65). History-robust training should be judged on both the action-type and element parts, using the existing decomposition tools (`report/320` §14.5, §19, §36).

### Gaps
- No GUI paper found that reports AndroidControl step accuracy under gold vs predicted history for the same model. UI-S1 reports SOP (task progress), not per-step accuracy under self history.
- How the AndroidControl paper itself feeds history in its evaluation was not verified from its full text.
- UI-TARS reflection-tuning numbers and AutoGLM details were not extracted (preprints).

---

## Q4. Trajectory- or episode-level rewards for multi-step instruction generation, and credit assignment compatible with GRPO

### Takeaway
Document- or trajectory-level rewards for multi-sentence generation have peer-reviewed precedents: paragraph SCST (EMNLP 2018) and recipe discourse rewards (NAACL 2018). For multi-step agents there are GRPO-compatible credit-assignment schemes:
- GiGPO (NeurIPS 2025): episode-level groups plus step-level "anchor state" groups.
- UI-S1 (preprint): A = A^E + ω·A^S with discounted return γ = 0.5.
- ArCHer (ICML 2024): hierarchical value-based RL.
I found no precedent for an *instruction-generation* speaker rewarded on whole-guide executability. Using the frozen UGround scorer as reward would breach the project's anti-Goodhart rule, so any trajectory reward here must be text-based or use a different grounder.

### Cited Findings
- **GiGPO.** Feng, Xue, Liu, An, "Group-in-Group Policy Optimization for LLM Agent Training", NeurIPS 2025.
  - Episode-level groups: complete trajectories with the same task and initial state.
  - Step-level groups: built by "retroactively identifying ... repeated environment states, termed as anchor states, across trajectories".
  - Critic-free, no extra rollouts. Reported: >12% over GRPO on ALFWorld, >9% on WebShop.
  - — [arXiv](https://arxiv.org/abs/2505.10978v3); [NeurIPS 2025 poster](https://neurips.cc/virtual/2025/poster/118123)
- **UI-S1** step + episode advantage (A = A^E + ω·A^S, γ = 0.5) and the patch mechanism. **Preprint.** — [arXiv HTML](https://arxiv.org/html/2509.11543v1)
- **ArCHer.** Zhou, Zanette, Pan, Levine, Kumar, ICML 2024, PMLR 235. A high-level off-policy value-based RL method over turns plus a token-level policy. — [PMLR](https://proceedings.mlr.press/v235/zhou24t.html)
- **Paragraph-level SCST.** CIDEr 16.9 → 30.6 on Visual Genome paragraphs (EMNLP 2018). — [ACL Anthology](https://aclanthology.org/D18-1084/)
- **Recipe-level learned discourse rewards** (NAACL 2018). — [ACL Anthology](https://aclanthology.org/N18-1016/)
- **Sequence-level training (MIXER, ICLR 2016)** and **MRT** (Wang & Sennrich, ACL 2020) are sequence-level, not cross-step, objectives that "inherently avoid exposure bias" within one output. — [arXiv MIXER](https://arxiv.org/abs/1511.06732); [ACL 2020](https://aclanthology.org/2020.acl-main.326/)

### Inferences
- [suy] Our offline setting gives an exact anchor state for free. All G rollouts of one task share the same gold screen at step t, so a step-level group is (episode, step) whatever the history. GiGPO's step-level grouping therefore applies without the state-matching heuristic. This is a clean, citable link (NeurIPS 2025).
- [suy] A cheap "consequence reward" that respects the no-grounder rule: for a sample y_t at step t, reward = SPICE(y_t, gold_t) + γ·SPICE(ŷ_{t+1}, gold_{t+1}). Here ŷ_{t+1} is the policy's greedy next step conditioned on history that includes y_t. This is UI-S1's discounted return truncated to one step (γ = 0.5 per UI-S1). It credits instructions that keep the next step on track. Cost: about one extra greedy decode per sample, so roughly 2× generation per GRPO step [suy].
- [suy] A full-episode reward (mean SPICE over all steps of a self-generated guide) costs G × (average episode length ≈ 64,567 / 12,895 ≈ 5.0 steps) decodes per prompt, about 5× current generation. That does not fit one 20–24 h T4 run without cutting prompts or G.
- [suy] Using guide-level exec (UGround) as reward is ruled out by the project's anti-Goodhart rule (`HUONG_DA_THU.md` §0: "dự án cố ý không có bộ trỏ trong thưởng"). If ever considered, it needs a different grounder from the evaluator (e.g. UI-Venus), and UI-Venus is already used as a robustness instrument.
- [suy] Caution from the project's own grid: 13 RL algorithm/reward variants were all within about 1 point of ck500 (`HUONG_DA_THU.md` §2d–2e). A trajectory reward alone may also land "≈ ck500" under teacher-forced eval. Its case rests on the self-history evaluation.

### Gaps
- No peer-reviewed precedent found for a speaker trained with a reward on whole-guide (trajectory) executability by a frozen listener.
- GiGPO's numbers are for text-only agents (ALFWorld/WebShop/QA), not VLM GUI tasks.

---

## Q5. Practical recipe for our setting: mixing gold and self histories, offline vs on-policy histories, risk to the teacher-forced score, evaluation protocol

### Takeaway
The cheapest defensible design is a data-only change.
1. Generate S1 self-histories once, offline, for the episodes behind the 1,000 ck500 RL prompts (plus optionally more SFT episodes).
2. Train with a mix of gold and self history (p_self around 0.5, ramped from 0), with the target always the gold current-step instruction. This is a history-only DAgger, and it is also the setup in UBARv2 and Cui et al.
3. Do it inside the existing GRPO+SPICE run (one run ≈ 20–24 h T4) and/or an SFT-cont run.
Evaluate in both settings: teacher-forced (headline exec) and self-history (gold screens), with the matched controls already in the repo. Before any GPU training, run a cheap inference-only diagnostic (empty history, last-k history) to split the −4.2 gap into "information loss" and "exposure bias".

### Cited Findings
- Mixing schedules with precedent:
  - Token-level: Bengio's linear, exponential and inverse-sigmoid decay. — [NIPS 2015 PDF](https://proceedings.neurips.cc/paper_files/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)
  - Turn-level fixed rate ε (UBARv2). — [arXiv](https://arxiv.org/abs/2209.07239v1)
  - Utterance index ~ Geo(0.2), clipped at 10, favouring early turns (Cui et al.). — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.03168)
  - Variable-length history sampling (HiconAgent DCS). — [arXiv](https://arxiv.org/abs/2512.01763)
- On-policy vs stale data:
  - DAgger aggregates data across iterations of the current policy. — [PMLR](https://proceedings.mlr.press/v15/ross11a.html)
  - The Mobile-World-Model paper attributes a late AndroidWorld decline (45.0 → 41.6) to trajectories "collected once by the base model, causing the policy to overfit". — [arXiv HTML](https://arxiv.org/html/2605.10347)
- Teacher-forced risk:
  - Bengio speech: next-step FER 15.0 → 34.3 under scheduled sampling. — [NIPS 2015 PDF](https://proceedings.neurips.cc/paper_files/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)
  - Counter-evidence: Cui et al. PPL 17.8 → 17.4, i.e. no loss. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2203.03168)
- Evaluation validity: UI-S1's SOP (own-history replay on AndroidControl-Test) predicts online success better than static scores (R² 0.934 vs 0.470). **Preprint.** — [arXiv HTML](https://arxiv.org/html/2509.11543v1)
- Repo facts. Source: `report/320` §7 and local code.
  - The self-history test pipeline exists, and its gold-history rerun reproduces 59.11 / 60.65 exactly.
  - 811 of 4,463 test tap steps needed a gold sentence inserted because an earlier image was missing, so use the clean subset (1,105 tasks / 3,492 tap steps) as the primary self-history number.
  - Matched control SFT-cont (same 1,000 prompts, gold history) exists: test exec 60.16.
  - Generation speed (memory notes): Kaggle T4 about 2.78 s/step, Colab T4 about 2.3–2.6 s/step. [đo, earlier measurement]

### Inferences
**Diagnostic first** (inference only, Kaggle T4, a few GPU-hours) [suy]:
- (a) Eval S1 and ck500 with empty history.
- (b) Eval with only the last 1–2 gold steps.
- (c) Eval with gold history in which only the last step is replaced by the self-generated one.
- Reading: if empty-history exec ≈ self-history exec, history contributes little once it is noisy. Then history-length dropout (HiconAgent-style) is a cheaper fix than DAgger.
- Reading: if (c) is already close to full self-history, errors are driven by the immediately previous step. Then a one-step consequence reward (Q4) is well targeted.

**Data generation cost** [suy, from about 2.78 s/step]:
- Full train set: 63,000 steps × 2.78 s ≈ 48.7 GPU-h, about 24 h on T4×2. Steps within an episode are sequential; batch across episodes.
- Only the episodes behind the 1,000 RL prompts: at most about 5,000 steps, ≈ 3.9 GPU-h.

**Critical pitfall: S1 has memorized the training set** [suy]. S1 was trained on exactly these training episodes. Its self-histories on train will be much closer to gold than on test (the project already measured val, which S1 has seen, running about 7.5 points optimistic). Training on these "too clean" histories under-exposes the model to test-time error rates. Mitigations, cheapest first:
- Sample histories at temperature (e.g. T = 1.0) instead of greedy.
- Generate histories with Base or with an early-step S1 checkpoint.
- Per-step coin flip mixing model-sampled and gold sentences.
- Verify: compare the "% sentences differing from gold" on train self-histories against the test figure (50–80% from step 1). Match it before training.

**Mixing design** [suy]:
- Per-example coin flip: history = self-generated with probability p_self, else gold.
- Inside a self history, optionally flip per previous step, as in UBARv2's per-turn ε.
- Ramp p_self 0 → 0.5 over the first ~30% of training (inverse-sigmoid or linear, after Bengio). Cap at 0.5 to protect teacher-forced exec.
- Target is always the gold step-t instruction. This is valid DAgger labelling because the screen is gold.

**Where to put it** [suy]:
- Variant H-SFT: SFT-cont (1,000 prompts) with mixed history. Compare against SFT-cont (60.16), so the only difference is the history mix.
- Variant H-GRPO: the ck500 recipe (G = 8, KL 0.04, lr 1e-5, 500 updates, SPICE − 0.02·length) with the prompt `history` field mixed. Compare against ck500. Zero code change (`grpo_spice.py:88` reads `r["history"]`). One run ≈ 20–24 h T4.
- Optional on-policy refresh (DAgger iteration 2): regenerate histories with H-GRPO ck250, then continue. Roughly +4 GPU-h.
- Optional semi-online variant: before sampling G candidates for a prompt, decode the prompt's previous steps greedily with the *current* policy (shared history for the group). With an average of about 2 previous steps that is ~+25% generation. This is UI-S1-like with the patch always on.

**Expected gains** [suy, wide uncertainty]:
- Self-history exec: the recoverable ceiling is about +4.2, the size of the gap, if the model became fully robust. Literature recovers a minority to a majority of such gaps: Cui recovers about 16% of the c10 gap and about 33% of the avg_10 gap; R2R unseen +2.2 SR.
- Plausible: +1 to +2 exec under self history. That is near or below the paired MDE of about 2.1. Note that ck500 − S1 = +1.48 under self history was significant (p = 7.5e−4), so effects of about 1.5 can reach significance with this pairing.
- Teacher-forced exec: expect about 0 to −0.5 at p_self ≤ 0.5. Must be reported, not hidden.
- Non-tap action type under self history: the largest headroom (ck500 −7.45). Report it as a secondary outcome.

**Evaluation protocol a committee will accept** [suy]:
- Primary table: exec under gold history (4,463 tap steps), next to exec under self history on both the full set and the clean subset (1,105 tasks / 3,492 tap steps).
- Paired cluster bootstrap CIs against S1, ck500 and the matched control (SFT-cont or ck500 without mixing).
- Secondary: rescued/broken counts; action-type accuracy (tap and non-tap); the action-type vs element decomposition (`report/320` §36 method); the episode-level "all tap steps correct" rate (S1 29.71 → 28.67, ck500 31.24 → 29.24 currently, no CI yet).
- Keep the same instrument (UGround), plus UI-Venus as a robustness check.
- Declare in advance which setting is the claimed improvement (self history). The project dropped formal pre-registration, but stating it avoids "metric shopping" attacks.

### Gaps
- No measurement yet of empty-history or last-k history exec in this project. This diagnostic decides whether DAgger or history dropout is the right tool.
- How clean S1's train-set self-histories are (vs 50–80% changed on test) is unknown until generated.
- No literature number for teacher-forced degradation at step-level mixing with a pretrained initialization; only token-level (Bengio) and PPL (Cui) evidence.

---

## Q6. Verdict: is "training robust to self-generated history" a strong, defensible new model component?

### Takeaway
It is defensible but not novel as an idea. It is likely to show gains only in the self-history evaluation, and that gain may sit near the MDE.
Strengths:
- It targets a gap we measured ourselves (about −4.2 exec, p ≈ 1e−19).
- The gap is the real deployment condition of guide generation.
- It has peer-reviewed lineage: DAgger AISTATS 2011, scheduled sampling NIPS 2015, student-forcing CVPR 2018, GiGPO NeurIPS 2025, GUI-Reflection NeurIPS 2025.
- It is cheap: a data-only change to an existing GRPO run.
- It has not been tried in this project (`HUONG_DA_THU.md` lists no history-training entry).
Weaknesses:
- The headline teacher-forced exec will probably not rise, and may dip.
- The closest GUI precedent (UI-S1) is a preprint.
- The method idea is old, so the contribution must be phrased as an application plus measurement: speaker-side, gold screens, frozen grounder.

### Cited Findings
- Precedent strength:
  - DAgger AISTATS 2011 — [PMLR](https://proceedings.mlr.press/v15/ross11a.html)
  - Scheduled sampling NIPS 2015 — [NeurIPS](https://proceedings.neurips.cc/paper/2015/hash/e995f98d56967d946471af29d7bf99f1-Abstract.html)
  - Student-forcing CVPR 2018 — [arXiv](https://arxiv.org/abs/1711.07280)
  - GiGPO NeurIPS 2025 — [arXiv](https://arxiv.org/abs/2505.10978v3)
  - GUI-Reflection NeurIPS 2025 — [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/937ae0e83eb08d2cb8627fe1def8c751-Abstract-Conference.html)
  - LEAP ICLR 2025 — [ICLR](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1c60ed2b01120d383eebf12dc7a0e138-Abstract-Conference.html)
- Counter-literature on exposure-bias size:
  - He et al. EMNLP 2021 — [ACL Anthology](https://aclanthology.org/2021.emnlp-main.415)
  - Huszár 2015 preprint — [arXiv](https://arxiv.org/abs/1511.05101)
- Teacher-forced trade-off: Bengio speech FER table — [PDF](https://proceedings.neurips.cc/paper_files/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)

### Inferences
- [suy] Rank among options: highest "defensibility per GPU-hour" of the untried directions, because (i) the gap is measured, (ii) the training change is data-only, and (iii) the evaluation already exists. It is weaker than a component that moves teacher-forced exec, which no tried component has done beyond ck500.
- [suy] Recommended framing (Vietnamese thesis, narrow claim): "huấn luyện với lịch sử tự sinh (kiểu DAgger / scheduled sampling ở mức bước) cho bài toán sinh hướng dẫn từng bước". Report both evaluation settings, and explain why the self-history setting is the use case of guide generation.
- [suy] Go/no-go before spending about 24 GPU-h:
  - The diagnostic (Q5) shows that self-history exec is clearly below last-k or empty-history exec. That means the gap is fixable bias, not lost information.
  - Train self-histories reach a test-like error rate.
  - If either fails, prefer history-length dropout or not including history at all, which is even cheaper.
- [suy] Overlap check vs `report/336`: "MIXER" is listed there as an untried RL family. That is token-level sequence training, not cross-step history mixing, so there is no duplication. Still name the two apart when writing to the user.

### Gaps
- No direct evidence on how much history robustness transfers to the headline teacher-forced metric for a 3B VLM speaker. Only an experiment can settle it.
- Closed-loop guide generation (screens following the generated instruction via the grounder) was not studied. It would need an emulator or a world model, outside the 3-month T4 budget.
