# Listener / execution feedback as a training signal for instruction and referring-expression generation (2016–2026): what transfers to a GUI next-step instruction generator

Scope note (for the report writer): the numbers below come from the primary PDFs, which I opened and parsed in this session (arXiv PDFs → text), unless a line says otherwise. Venue checks: arXiv API "comment" fields were read on 10/12/2026. Corrections to the brief: the Lazaridou et al. paper is **ACL 2020**, not ICLR 2020. Cho et al. (CLIP reward) is **Findings of NAACL 2022**, not main NAACL. Project-internal numbers (S1, ck500, the Phi-4 listener run) come from local reports and are labeled as such.

---

## Q1. Peer-reviewed works that train a speaker/generator with a listener/comprehension/follower model as reward or loss: setup, frozen vs co-trained, combination with the reference loss, gains on listener accuracy and on an independent evaluation

### Takeaway
Listener-guided generation is an old, well-established line (REG 2016–2018, discriminative captioning 2018–2023, pragmatic instruction generation 2016–2018). **Gradient training** against a frozen listener, mixed with a reference objective, typically buys about **+1 to +5 points on human or held-out-listener evaluation** over the reference-trained baseline, and sometimes nothing or a loss. **Inference-time reranking** with the same listener buys much more (+10 to +46 points of human accuracy), and distilling the reranker back into a single speaker has failed at least once (Andreas & Klein 2016).

### Cited Findings

**A. Referring expression generation (REG), natural images**

- **Mao et al., CVPR 2016 (MMI training).** The "listener" is the speaker itself: MMI pushes up p(expression | target region) relative to distractor regions inside the same model. There is no separate listener. In end-to-end evaluation, the same model comprehends its own generated description (UNC-Ref val, GT boxes, precision@1, Table 1): ML 0.654; MMI variants 0.677 / 0.699 / 0.695 / 0.689. In a human evaluation on 1,000 test objects, the share judged "better than or equal to the human description" rose from 15.9% (ML) to 20.4% (MMI), +4.5 absolute — [arXiv 1511.02283 / CVPR 2016](https://arxiv.org/abs/1511.02283)
  - Caveat: the automatic evaluator is the trained model itself, so it is a self-listener evaluation.
- **Yu, Tan, Bansal, Berg, CVPR 2017 (speaker–listener–reinforcer).** Set-up:
  - The "reinforcer" is a separate MLP+LSTM logistic matching classifier trained on ground-truth (object, expression) pairs. Quote: "After training, the reward function is fixed".
  - It rewards *sampled* expressions via REINFORCE.
  - Total loss = generation (MLE+MMI) + listener embedding loss − λr·J, with λr = 1. The listener is *co-trained* through a joint embedding.
  - Human click accuracy (Table 4; RefCOCO TestA / TestB, RefCOCO+ TestA / TestB):

    | model | RefCOCO TestA | RefCOCO TestB | RefCOCO+ TestA | RefCOCO+ TestB |
    |---|---|---|---|---|
    | speaker+MMI | 68.82 | 75.50 | 53.57 | 47.88 |
    | speaker+reinforcer+MMI | 71.08 (+2.26) | 76.09 (+0.59) | 55.16 (+1.59) | 48.50 (+0.62) |
    | speaker+listener+reinforcer+MMI | 74.08 | 76.44 | 56.92 | 53.23 |
    | … + rerank | 76.95 | 78.10 | 58.85 | 58.20 |
    | prior "speaker+tie" baseline | 71.40 | 76.14 | 57.17 | 47.92 |

  - The reinforcer alone does **not** beat the prior speaker+tie baseline on 3 of 4 splits — [arXiv 1612.09542 / CVPR 2017](https://arxiv.org/abs/1612.09542)
- **Luo & Shakhnarovich, CVPR 2017 (comprehension-guided REG).** Set-up:
  - A comprehension model trained on human expressions is used as a "differentiable proxy of human evaluation".
  - "Training by proxy" uses the compound loss L = L_gen + λ·L_com, with a modified scheduled sampling that keeps a minimum probability of ground-truth MLE steps.
  - The authors warn: without that floor the generator finds "pathological optimas"; expressions "would do 'well' on comprehension model, but no longer be intelligible to human".
  - Results on RefCOCO TestA, scored by **their own** comprehension model (Table 3): MMI 78.78% · SMIXEC (proxy training) 79.99% · generate-and-rerank (100 samples) **97.23%**.
  - Human accuracy, 100 images per split, a hit only when both subjects click correctly (Table 4):

    | model | RefCOCO TestA | RefCOCO TestB | RefCOCO+ TestA | RefCOCO+ TestB |
    |---|---|---|---|---|
    | MMI | 53 | 61 | 39 | 35 |
    | SMIXEC | 62 | 68 | 46 | **25** |
    | Rerank | 66 | 75 | 43 | 47 |

  - On RefCOCO+ TestB, proxy training *lost* 10 human points while the model metric was flat (54.71 vs 55.21).
  - On RefCOCO+ TestA, the model metric ranks Rerank above SMIXEC (77.32 vs 69.05) but humans rank them the other way (43 vs 46) — [arXiv 1701.03439 / CVPR 2017](https://arxiv.org/abs/1701.03439)

**B. Discriminative / listener-reward captioning**

- **Luo, Price, Cohen, Shakhnarovich, CVPR 2018 ("Discriminability objective").** Set-up:
  - The reward is SCST with R = CIDEr(ĉ) − λ·L_CON(ĉ, I). L_CON comes from a pre-trained image–caption retrieval model used as a "proxy for human perception".
  - Training with MLE + discriminability was unstable: "For small λ … stuck … increasing λ would abruptly make output less fluent". Pairing the retrieval loss with CIDEr "cooperate[s] better".
  - Control: "Acc-new", a **separately trained retrieval model of the same architecture** not used in training.
  - Validation results (Table 2):

    | model | Acc | Acc-new | CIDEr | SPICE | human 4-in-5 |
    |---|---|---|---|---|---|
    | ATTN+CIDEr (SCST baseline) | 71.05 | 71.13 | 1.1332 | .2083 | 51.34 |
    | +DISC(λ=1) | 75.74 | 76.60 | 1.1406 | .2113 | 53.23 |
    | +DISC(λ=5) | 80.98 | 81.43 | 1.1026 | .2097 | 60.94 |
    | +DISC(λ=10) | 83.69 | 83.50 | 1.0552 | .2070 | (not extracted) |

  - Gains therefore transferred to a held-out listener of the same architecture (Acc ≈ Acc-new). Higher λ buys discriminability at the cost of CIDEr and perceived fluency — [arXiv 1803.04376 / CVPR 2018](https://arxiv.org/abs/1803.04376)
- **Cho, Yoon, Kale, Dernoncourt, Bui, Bansal, Findings of NAACL 2022 (CLIP reward).** COCO Karpathy test results (Table 2):

  | reward | BLEU-4 | CIDEr | text→image R@1 |
  |---|---|---|---|
  | CIDEr | 38.2 | 124.9 | 20.9 |
  | CLIP-S only | **6.2** | **11.2** | **42.5** |
  | CIDEr + CLIP-S | 37.7 | 124.6 | 24.4 |
  | CLIP-S + grammar head | 16.9 | 71.0 | 35.8 |

  - CLIP-S-only captions are ungrammatical (repeated words). The authors fix this by fine-tuning CLIP's text encoder with a grammar head.
  - CLIP-reward retrieval scores are "even higher than the retrieval score with reference captions".
  - The retrieval evaluator is CLIP ViT-B/32, the same family as the reward — [arXiv 2205.13115](https://arxiv.org/abs/2205.13115)
- **Dessì, Bevilacqua, Gualdoni, Carraz Rakotonirina, Franzon, Baroni, CVPR 2023 (DiscriTune).** Set-up and results:
  - ClipCap (and BLIP) is fine-tuned with REINFORCE. The reward is retrieval success of a **frozen**, out-of-the-box CLIP retriever against distractors.
  - Human 10-way retrieval with hard distractors (500 sets per caption type, Table 6): human captions 42.8 · ClipCap (MLE) 36.2 · DiscriTune **47.6**, i.e. +11.4 over MLE and +4.8 over human captions.
  - In-domain similarity to references "lag[s] slightly behind" the non-finetuned model.
  - The baseline is MLE, not CIDEr-SCST — [arXiv 2304.01662 / CVPR 2023](https://arxiv.org/abs/2304.01662)

**C. Pragmatic speakers via listener reranking (no gradient into the speaker, or a distilled speaker)**

- **Andreas & Klein, EMNLP 2016.** Set-up:
  - Sample from a literal speaker S0, then rescore with a literal listener L0 blended with S0 (weight λ).
  - λ = 0 (listener only) gives "highly discriminative but somewhat disfluent captions". λ = 0.02 restores fluency (4.8/5, the same as the literal speaker).
  - Human success at the reference game (test, all / hard pairs; Table 2): Literal 64/53 · Contrastive (Mao-style MMI) 69/58 · Reasoning 81/68.
  - Gains grow with sample count (dev; Table 1): 1 sample 66 · 10 samples 75 · 100 samples 83 · 1,000 samples 85.
  - A **"compiled" speaker** trained on the reasoning speaker's outputs gave a "negligible" overall gain: mean 69 vs literal 66 vs reasoning 83 (Table 3, not significant) — [arXiv 1604.00562](https://arxiv.org/abs/1604.00562)
- **Fried, Andreas, Klein, NAACL 2018 (unified pragmatic models).** Set-up:
  - The rational speaker S0·S1 reranks base-speaker beam candidates with a base *listener*; ensembles are used for both base models.
  - Human followers, 50 instances × 3 workers (Table 3):

    | domain | S0 | S0·S1 | human-written |
    |---|---|---|---|
    | SAIL | 62.8 | 75.2 | 73.2 |
    | Alchemy | 29.3 | 75.3 | 83.3 |
    | Scene | 31.3 | 69.3 | 78.0 |
    | Tangrams | 60.0 | 88.0 | 66.0 |

  - Corpus BLEU moved by −1.26 / −0.64 / +9.06 / +1.28 (Table 4), so "BLEU score is a poor indicator of whether the directions can be correctly followed" — [arXiv 1711.04987 / NAACL 2018](https://arxiv.org/abs/1711.04987)
- **Cohn-Gordon, Goodman, Potts, NAACL 2018 (incremental RSA).**
  - Results: char-level S0 48.9 / 47.5 → S1 68.0 / 65.9 on two test sets; word-level S0 57.6 / 53.4 → S1 60.6 / 57.6.
  - Evaluation design: the evaluation listener's S0 is trained on the other half of the data, "since otherwise this S1 production model effectively has access to the system evaluating it" — [arXiv 1804.05417](https://arxiv.org/abs/1804.05417)

**D. Navigation / instruction generation with a follower in the loop**

- **Dou & Peng, NAACL 2022 (FOAM).**
  - The speaker is updated by bi-level optimization through a co-trained follower's loss on labeled data (REINFORCE approximation). The goal is better *follower training data*, not more followable instructions per se.
  - Instruction text metrics are nearly flat: val-unseen BLEU 31.13 → 31.10; BERTScore 91.04 → 91.10 (Table 5).
  - Follower val-unseen SR is 61.6 with the bi-level term vs 60.7 without it (Table 4) — [ACL Anthology 2022.naacl-main.322](https://aclanthology.org/2022.naacl-main.322.pdf)
- **Wang, Liang, Shen, Van Gool, Wang, CVPR 2022 (counterfactual cycle-consistent learning).** The speaker and follower are **co-trained**: "the follower judges whether the speaker-created instruction explains the original navigation route correctly". The speaker is evaluated only with text metrics: val-unseen SPICE 0.214 (Ours-RCM) vs 0.197 (VLS), Table 3. There is no human wayfinding evaluation — [arXiv 2203.16586](https://arxiv.org/abs/2203.16586)
- **Kojima, Suhr, Artzi, TACL 2021 (learning from human execution).** This is real execution feedback.
  - Set-up: the deployed generator's instructions are executed by real users. Execution vs intended plan gives binary contextual-bandit rewards; executed paths are also relabeled as positives.
  - Over 14 rounds (~1,445 interactions, $2,895), task completion rose from 44.7% to 79.3%.
  - Users' perceived correctness rose from 47.9% to 78.6% and grammaticality from 88.9% to 99.2%. The authors note "decreasing sentence length and vocabulary" — [arXiv 2108.04812 / TACL 2021](https://arxiv.org/abs/2108.04812)
- **Gul & Artzi, EMNLP 2024 (CoGen).** Coupled comprehension and generation learned from interaction feedback in reference games with humans. The abstract reports "up to 26% absolute" gains and up to 17% higher accuracy than a non-coupled system. I did not open the tables — [ACL Anthology 2024.emnlp-main.721](https://aclanthology.org/2024.emnlp-main.721/)
- **Zhao et al., EACL 2021.** "BLEU, ROUGE, METEOR and CIDEr are ineffective for evaluating grounded navigation instructions". A learned instruction–trajectory compatibility model "shows the highest correlation with human wayfinding outcomes when scoring individual instructions". For system ranking with references they recommend SPICE — [ACL Anthology 2021.eacl-main.111](https://aclanthology.org/2021.eacl-main.111/)

**E. 2025–2026 VLM-era listener-reward REG (mostly preprints)**

- **Wright & Suhr, "Learning to Refer from Estimated Listener Gaze", COLM 2026 (per arXiv page).** Set-up: a VLM speaker is fine-tuned with rewards derived from a neural listener that predicts human gaze scanpaths over the expression.
  - Human referential success rose from 75.2% to 80.0%.
  - Expression length fell from 15.4 to 4.0 words.
  - The abstract compares only against base models — [arXiv 2609.14207](https://arxiv.org/abs/2609.14207)
- **ReferClearly (Piater et al., arXiv 2612.05643, 3 Dec 2026, preprint).** Set-up:
  - Qwen2.5-VL-3B / Qwen3-VL-2B / Gemma-3-4B generate referring expressions, trained with GRPO (G = 8, LoRA r = 4, 4k steps, ~12 h on one A100).
  - The reward is the IoU of a referring-segmentation model (DIT). That model is **co-trained**, not frozen. There is no text reward.
  - On a **held-out** segmenter (LISA), the gain over off-the-shelf-finetuned expressions is +4.2 / +3.2 / +5.5 / +1.5 mIoU on four datasets. The gains are larger under the training segmenter, which the authors attribute to "minor reward-model-bias".
  - The human study is too small for significance — [arXiv 2612.05643](https://arxiv.org/html/2612.05643)
- **Ma et al., COLM 2025.** VLMs fail pragmatic REG: they fail to uniquely identify the referent, over-specify, and underuse minimal spatial cues. "Standard automatic evaluations" miss these failures — [arXiv 2504.16060](https://arxiv.org/abs/2504.16060)

### Inferences
- [inference] Across the line, the reliable recipe is: **frozen (or separately trained) listener + reference objective kept in the loss/reward + an evaluation listener that differs from the training listener**. Co-trained listeners (Yu's listener branch, Lazaridou's joint listener, ReferClearly's DIT, CCC) make listener accuracy a biased metric.
- [inference] The largest human-validated gains come from **reranking at inference** (Andreas & Klein +17, Fried +12 to +46, Yu rerank, Luo 2017 rerank). Policy-gradient gains are an order of magnitude smaller. For our project this suggests reporting "best-of-N selected by an independent listener" as a separate (inference-time) result, and treating the RL policy gain as the harder claim.
- [inference] The brief's validation-subset numbers fit this pattern: any-of-9 hit 79.1 vs greedy 63.5; SPICE-selected best-of-9 68.7. The sampling distribution already contains the right element most of the time, which is the regime where listener reranking helped most in the literature. This is a val-subset number: use it for planning, not for citation.

### Gaps
- The Yu 2017 and Luo & Shakhnarovich 2017 venue strings were not re-read from CVF pages in this session. CVPR 2017 is per local verification notes (`report/141`, `report/114`) and the arXiv records.
- Luo 2018 *test-set* Table 3 numbers were not extracted (only validation Table 2).
- For Luo 2018, I did not find a sentence confirming that the retrieval model is frozen during caption RL. It is described as "pre-trained" and used as a proxy.
- "LoGIC" (Dutta & Dukkipati) appears to be an arXiv-only 2025 Lewis-game captioning paper, [arXiv 2507.08610](https://arxiv.org/abs/2507.08610); I found no peer-reviewed version. "RRG" and "REMUL" could not be identified by search: no source found.
- CoGen per-table numbers were not opened.

---

## Q2. Evidence on Goodhart / language drift / "machine-preferred language" when optimizing against a model listener, and which mitigations work (quantified where possible)

### Takeaway
Drift is real and measurable. Optimizing against a learned listener can raise that listener's score while **lowering human accuracy**: Lazaridou 2020, 0.78 → 0.62 human; Luo 2017, −10 human on one split. Machine listeners can prefer machine captions over human ones (Dessì 2022; Cho 2022). What works, roughly in order of evidence:
- keep a reference/likelihood term (small weights suffice);
- evaluate with a listener that is *not* the training listener;
- prefer reranking or product-of-experts over unconstrained policy gradient;
- KL helps but did not fully close the gap.

A cycle/grounding gate on top of a reference metric (BiGrounder) is the newest GUI-specific mitigation, and it is only in a preprint.

### Cited Findings
- **Lazaridou, Potapenko, Tieleman, ACL 2020.** Difficult split, columns = joint (training) listener / separately trained *fixed* listener / human (Table 2):

  | speaker | joint | fixed | human |
  |---|---|---|---|
  | captioning greedy | 0.77 | 0.73 | 0.78 |
  | reward fine-tuning, no KL | 0.82 | 0.63 | **0.62** |
  | reward fine-tuning, with KL | 0.79 | 0.77 | 0.69 |
  | multi-task λs = 0.1 | **0.94** | 0.71 | 0.71 |
  | PoE reranking λs = 0 | 0.92 | 0.81 | 0.81 |
  | noisy-channel reranking | 0.83 | 0.84 | **0.86** (significant) |
  | emergent (no language prior) | 0.98 | – | 0.50 |

  - "Somewhat alarmingly … the joint performance is not predictive of the human's one".
  - The fixed listener "is significantly predictive of the human performance (p < 0.005)".
  - Drift measure log p(m): captioning −8.63; reward fine-tuning without KL −442.00; with KL −11.75 (Table 4) — [arXiv 2005.07064 / ACL 2020](https://arxiv.org/abs/2005.07064)
- **Luo & Shakhnarovich, CVPR 2017.** They use a minimum probability of ground-truth steps because, without it, the generator becomes "purely guided by the comprehension model" and finds "pathological optimas"; expressions do "well" on the comprehension model but "no longer [are] intelligible to human". Same-model accuracy of 97.23% (rerank) against 66% human on RefCOCO TestA shows the size of the self-evaluation gap — [arXiv 1701.03439](https://arxiv.org/abs/1701.03439)
- **Andreas & Klein, EMNLP 2016.** With a listener-only objective the speaker "might accidentally discover the kinds of pathological optima … sentences that cause exactly the right response from L0, but no longer bear any resemblance to human language". A tiny speaker weight (λ = 0.02) restores fluency without a substantial loss in accuracy — [arXiv 1604.00562](https://arxiv.org/abs/1604.00562)
- **Dessì, Gualdoni, Franzon, Boleda, Baroni, EMNLP 2022 ("Communication breakdown").** A neural retriever does much better with neural captions than with human captions. When humans read those neural captions, their retrieval accuracy falls to near chance. This is "low mutual intelligibility" — [arXiv 2210.11512 / EMNLP 2022](https://arxiv.org/abs/2210.11512)
- **Cho et al., Findings NAACL 2022.** A CLIP-only reward drives CIDEr from 124.9 to 11.2 and BLEU-4 from 38.2 to 6.2, with grammatical degeneration (repetition), while CLIP retrieval R@1 rises from 20.9 to 42.5. Mixing **CIDEr + CLIP-S** keeps CIDEr at 124.6 and still raises R@1 to 24.4 — [arXiv 2205.13115](https://arxiv.org/abs/2205.13115)
- **Luo et al., CVPR 2018.** Mixing CIDEr with the discriminability loss at λ = 1 slightly *raised* CIDEr (1.1332 → 1.1406) and SPICE (.2083 → .2113). Larger λ trades CIDEr and fluency for discriminability. A separately trained retriever (Acc-new) tracked the training retriever closely (e.g., 80.98 vs 81.43), which is evidence against overfitting to a single listener of the same architecture — [arXiv 1803.04376](https://arxiv.org/abs/1803.04376)
- **Lu, Singhal, Strub, Pietquin, Courville (Seeded Iterated Learning).** Fine-tuned agents "slowly lose syntactic and semantic properties of language". Periodically re-distilling a pretrained student from a task-fine-tuned teacher "helps counter language drift as well as it improves the task completion compared to baselines" (Lewis game; translation game) — [arXiv 2003.12694](https://arxiv.org/abs/2003.12694)
  - Venue: ICML 2020 per the brief; the arXiv record carries no venue comment, so this was not verified here.
- **Kojima et al., TACL 2021.** Even with real human executors as the reward, language became shorter with a smaller vocabulary across rounds, while grammaticality (user-rated) went up — [arXiv 2108.04812](https://arxiv.org/abs/2108.04812)
- **ReferClearly (preprint 2026).** Gains are larger under the training segmenter than under a held-out one (LISA), which the authors call "minor reward-model-bias". Their mitigations: co-train the reward model on the generator's expressions, freeze its language encoder, and use object-safe crops so expressions cannot rely only on absolute position. Generated expressions still contain absolute spatial cues — [arXiv 2612.05643](https://arxiv.org/html/2612.05643)
- **BiGrounder (preprint, Nov 2026, GUI).** A BERTScore-only reward is hackable by "fluent but wrong" instructions.
  - On 300 hand-checked reverse instructions (27 wrong), a BERTScore threshold removes 5/27, an LLM judge 20/27, and the **grounding cycle gate 25/27**.
  - Kept-set precision rises from 91.0% to 99.2% — [arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **Wright & Suhr, COLM 2026.** A listener-shaped reward shortened expressions from 15.4 to 4.0 words while human success rose. Strong length change is a typical signature of listener-driven optimization — [arXiv 2609.14207](https://arxiv.org/abs/2609.14207)

### Inferences
- [inference] For this project, the training listener (frozen base Qwen2.5-VL-3B) shares its family with **UGround-V1-2B (Qwen2-VL-based)** and **UI-Venus**, the latter Qwen per project notes. This is the "Acc vs Acc-new of same architecture" situation: agreement among Qwen listeners would not rule out family-level Goodhart. **Phi-4 SoM (non-Qwen) is the only listener that plays the role of Cohn-Gordon's held-out L_eval or Lazaridou's fixed listener**, so the claim must be judged primarily on Phi-4 and on UGround − Phi-4 consistency.
- [inference] The literature's mixing weights point to keeping SPICE (or chrF) as the main term and adding the listener term with a moderate weight. Precedents: Andreas λ = 0.02 on the speaker side; Luo 2018 best at λ ≈ 1 against CIDEr ~1.1; Cho's CIDEr + CLIP keeps CIDEr. Alternatively use a **gate** form (BiGrounder: reference-metric reward only if the grounder round-trips), which by construction cannot raise the reference metric's hackability.
- [inference] Expected drift signatures to monitor in GUI instructions:
  - length change, in either direction (Wright & Suhr, Kojima);
  - absolute-position phrases ("top-right icon") replacing names (ReferClearly);
  - action-verb collapse to "Click", given SPICE's blindness to action type in this project.
- [inference] The project already saw one drift signature with the Phi-4 listener: text metrics fell (SPICE −1.53 [−2.83; −0.22] on val) while exec rose only +0.30 ns (local `report/289`).
- [inference] Lazaridou's evidence that reranking or product-of-experts beats reward fine-tuning on humans suggests a cheap, defensible ablation: **best-of-N with the self-listener at inference** vs **GRPO with the self-listener reward**, both scored by UGround and Phi-4.

### Gaps
- I found no quantitative study of drift when the listener is a *frozen copy of the policy's own base model* (adapter disabled). The closest precedents are self-evaluation in Mao 2016, where the same model is speaker and comprehender, and BiGrounder's same-policy grounding. Neither measures the self-listener bias against a held-out listener.
- Lee, Cho & Kiela (EMNLP 2019, visual grounding against drift) was not opened in this session.

---

## Q3. 2024–2026 work that uses a GUI grounding model as reward for generating UI instructions / descriptions / referring expressions, or verifies generated instructions by grounding (novelty check)

### Takeaway
Yes, close neighbours exist, but as of 10/12/2026 they are **preprints**, and they differ from this project in one important way:
- **BiGrounder** (arXiv, 5 Nov 2026) trains a GUI model to *generate an instruction for a given target coordinate* and rewards it with BERTScore gated by whether its own grounding rollouts land back on the target. Its purpose is to improve grounding.
- **ReferClearly** (arXiv, Dec 2026) and **CycleGRPO** (arXiv, Oct 2026) do grounder- or segmenter-rewarded REG with GRPO on natural images.

Data pipelines (UGround, UI-E2I-Synth, OS-Genesis) generate instructions with GPT-4o and filter them with LLM or trajectory reward models, not with an RL-trained generator. I found **no peer-reviewed work** that uses a GUI grounder as an RL reward for **next-step instruction generation in which the generator must itself choose the element** (gold action not in the input) and that evaluates with held-out grounders. A novelty claim must stay this narrow.

### Cited Findings
- **BiGrounder (Shi, Fu, … Lei; CASIA / Mininglamp; arXiv 2611.07765, preprint, page dated 05 Nov 2026).** Method:
  - The **same policy** generates an instruction from a ground-truth target coordinate and grounds it back.
  - Reverse reward: R_rev = BERTScore(x̂, x) if BERTScore ≥ 0.85 **and** any of K = 4 forward grounding rollouts reaches reward ≥ 0.9; otherwise 0.
  - GRPO with G = 4 instructions × K = 4 rollouts; reverse and forward losses weighted 0.2 / 0.8.
  - Backbone Qwen3-VL-4B; Qwen2.5-VL-3B/7B variants are mentioned, but their numbers were not in the part read.
  - Results: average of five grounding benchmarks 65.2 (base) → 72.8; forward-only RL 70.9; without the cycle gate 70.1.
  - There is **no independent evaluation of the generated descriptions** (only BERTScore and diversity training curves).
  - The paper's related-work discussion names no prior round-trip-verified generation. WinClick (supervised reverse description), UI-Ins (instruction rewriting) and "Look Where You're Told" (attention consistency) are named as nearest — [arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **ReferClearly (arXiv 2612.05643, preprint, 3 Dec 2026).** GRPO-trained VLM REG with IoU reward from a co-trained referring-segmentation model, for specialized domains (industrial, EM, aerial, underwater). Not GUI — [arXiv 2612.05643](https://arxiv.org/html/2612.05643)
- **Generalized CycleGRPO (Zhang, Wang, Lin, Zhang, Tan, Li, Tao; arXiv 2610.29552, preprint, 21 Oct 2026).** An MLLM generates region descriptions and then localizes them; "reconstruction overlap provides a verifiable reward for captioning", without reference captions or an LLM judge. Qwen3-VL initialization. Natural images and video, not GUI — [arXiv 2610.29552](https://arxiv.org/abs/2610.29552)
- **IREG ("Whether you can locate or not? Interactive Referring Expression Generation", arXiv 2308.09977, preprint).** The REG model interacts with a REC model and uses "can it locate" feedback to revise expressions, as a generation loop. Not GUI — [arXiv 2308.09977](https://arxiv.org/pdf/2308.09977)
- **GroundGUI (arXiv 2610.19100, preprint, Oct 2026).** ScreenRef dataset (586K screenshots, 633K referring expressions). The search snippet mentions a separate model that verifies instruction–target consistency; I did not open the paper to confirm details. RL uses RLOO with a binary point-in-box reward for *grounding* — [arXiv 2610.19100](https://arxiv.org/abs/2610.19100v1)
- **UGround (ICLR 2025).** Web-Direct referring expressions are generated by GPT-4o (10M elements, 1.3M screenshots). This is synthesis, not RL with a grounder reward — [UGround page](https://osu-nlp-group.github.io/UGround/); [ICLR 2025 paper](https://proceedings.iclr.cc/paper_files/paper/2025/file/4ca0e369689dadb25a5345ba9755ad6f-Paper-Conference.pdf)
- **UI-E2I-Synth (Findings of ACL 2025).** GPT-4o-based referring-expression and instruction synthesis for grounding data. The authors note hallucination problems in model-based synthesis — [ACL Findings 2025.findings-acl.809](https://aclanthology.org/2025.findings-acl.809.pdf)
- **OS-Genesis (ACL 2025, 2025.acl-long.277).** "Reverse task synthesis": observed (state, action) pairs become **low-level (step) instructions**, then high-level tasks. Trajectories are filtered by a trajectory reward model, not by a grounder. AndroidWorld SR rose from 9.82% to 17.41% vs task-driven synthesis. This is the closest peer-reviewed GUI work on *generating step instructions*, but the generator is GPT-4o and is not trained — [ACL Anthology](https://aclanthology.org/2025.acl-long.277); [arXiv 2412.19723](https://arxiv.org/abs/2412.19723)
- **SE-GUI (NeurIPS 2025).** Uses MLLM-written target descriptions inside a grounding pipeline; no round-trip reward — [NeurIPS 2025 paper](https://proceedings.neurips.cc/paper_files/paper/2025/file/b95c7e24501f5d1dddbc5e8526cda7ae-Paper-Conference.pdf)
- **UI-UG 2 (arXiv 2611.00926, preprint).** Decomposed "referring" reward (category / OCR / color) plus a separate grounding reward; per the search summary, grounding reward alone gave little benefit. Not round-trip — [arXiv 2611.00926](https://arxiv.org/html/2611.00926)

### Inferences
- [inference] Safe novelty phrasing:
  - "Listener-reward training for REG and captioning is established (Mao 2016; Yu 2017; Luo 2017/2018; Dessì 2023). Round-trip grounding rewards for GUI description generation appear in concurrent preprints (BiGrounder, Nov 2026). We study the *next-step* setting, where the generator must also choose the element, and we measure transfer to held-out grounders inside and outside the training listener's model family."
  - Do **not** claim "first to use a grounder as reward" or "first self-listener" (Mao 2016 MMI and BiGrounder both use the model itself).
- [inference] The difference from BiGrounder is substantive. Their reverse task is conditioned on the target coordinate, so element choice is given. In AndroidControl next-step generation the dominant error is choosing the wrong element (68.6% of generated names are real strings of the *wrong* element, per the brief). A listener reward here rewards *element choice* (planning), not only *description*. That makes it closer to Kojima 2021 (execution vs intent) than to REG.
- [inference] Because BiGrounder appeared only 5 weeks before this note, a March 2027 defense should cite it as concurrent work. It is also an early existence proof that Qwen-family GUI models can be trained with a self-grounding gate.

### Gaps
- No exhaustive search of OpenReview ICLR 2027 submissions was possible. Concurrent anonymous submissions may exist.
- GroundGUI's verification step and UI-E2I-Synth's exact filtering method were not opened in full.
- I found no work (peer-reviewed or preprint) that evaluates GUI instruction generation by an *agent completing the task* with the generated step instructions as input (task-level execution feedback). Searches returned only data-synthesis pipelines.

---

## Q4. Expected magnitude: gain of listener-reward training over the strongest reference-reward (CIDEr / SCST-style) baseline, in absolute points on an independent evaluation

### Takeaway
Head-to-head comparisons against a *reference-reward RL* baseline are rare. Where they exist, listener-reward **training** adds roughly **+0.6 to +3.5 points** at mild weights (Yu reinforcer; Luo 2018 λ = 1; Cho CIDEr + CLIP). It adds up to about +10 at strong weights, at a measurable cost in reference metrics (Luo 2018 λ = 5). It can be **negative** on some splits or with co-trained or unregularized set-ups (Luo 2017 −10; Lazaridou −9 to −16). For this project, that implies an expected exec gain over ck500 on the order of **+1 to +3 points**, around the MDE of ~2.1. Without a successful pre-screen it is not a safe bet.

### Cited Findings

| comparison (independent eval) | gain | source |
|---|---|---|
| Yu 2017: speaker+reinforcer+MMI vs speaker+MMI, human click (4 splits) | +2.26 / +0.59 / +1.59 / +0.62 | [1612.09542](https://arxiv.org/abs/1612.09542), Table 4 |
| Yu 2017: same vs strongest prior baseline (speaker+tie) | −0.32 / −0.05 / −2.01 / +0.58 (computed from Table 4) | same |
| Yu 2017: full joint (listener + reinforcer) vs speaker+MMI | +5.26 / +0.94 / +3.35 / +5.35 | same |
| Luo 2017: proxy training (SMIXEC) vs MMI, human | +9 / +7 / +7 / **−10** | [1701.03439](https://arxiv.org/abs/1701.03439), Table 4 |
| Luo 2018 (val): CIDEr+DISC(λ=1) vs CIDEr-SCST, human 4-of-5 | +1.89 (51.34 → 53.23); CIDEr +0.0074 | [1803.04376](https://arxiv.org/abs/1803.04376), Table 2 |
| Luo 2018 (val): CIDEr+DISC(λ=5) vs CIDEr-SCST, human 4-of-5 | +9.60; CIDEr −0.031; held-out retriever (Acc-new) +10.30 | same |
| Cho 2022: CIDEr+CLIP-S vs CIDEr reward, CLIP R@1 (same-family evaluator) | +3.5 (20.9 → 24.4); CIDEr −0.3 | [2205.13115](https://arxiv.org/abs/2205.13115), Table 2 |
| Dessì 2023: DiscriTune vs MLE ClipCap, human 10-way (baseline is MLE, not SCST) | +11.4 (36.2 → 47.6) | [2304.01662](https://arxiv.org/abs/2304.01662), Table 6 |
| ReferClearly 2026 (preprint): GRPO-IoU vs off-the-shelf-finetuned, **held-out** LISA mIoU | +1.5 to +5.5 | [2612.05643](https://arxiv.org/html/2612.05643) |
| Lazaridou 2020: reward fine-tuning vs captioning, human | −16 (no KL) / −9 (KL) | [2005.07064](https://arxiv.org/abs/2005.07064), Table 2 |
| Wright & Suhr 2026: listener-gaze reward vs base VLM, human | +4.8 (75.2 → 80.0) | [2609.14207](https://arxiv.org/abs/2609.14207) |
| Rerank (inference only), Fried 2018, human followers | +12.4 to +46.0 | [1711.04987](https://arxiv.org/abs/1711.04987), Table 3 |
| Rerank (inference only), Andreas & Klein 2016, human (test, all) | +17 (64 → 81); distilled speaker +3 (n.s.) | [1604.00562](https://arxiv.org/abs/1604.00562), Tables 2–3 |
| Kojima 2021: human-execution bandit, 14 rounds, vs initial model | +34.6 task completion (44.7 → 79.3) | [2108.04812](https://arxiv.org/abs/2108.04812) |

### Inferences
- [inference] Project anchors from the brief and local reports:
  - ck500 is 60.65 vs a 75.73 gold ceiling under UGround, so the headroom is about 15 points.
  - Fifteen reference-reward / RL-algorithm variants all fall in 58.8–61.2, and the best is 61.21.
  - The val-subset oracle any-of-9 is 79.1 vs greedy 63.5.
  - The prior Phi-4 listener reward, continued from ck500 for 250 steps, gave +0.30 [−0.79; +1.41] exec on val with SPICE −1.53 (local `report/289`).
- [inference] Following the literature ratio (training gain ≈ 10–30% of reranking gain), the plan should be gated on a cheap static pre-screen:
  - If self-listener best-of-9 selection on val lifts UGround exec by X over greedy, a realistic GRPO gain is around 0.1X–0.3X.
  - A self-listener selection lift of about +8 (vs SPICE selection's +5.2 from 63.5 to 68.7) would suggest roughly +1 to +2.5 exec from RL. That is still near the MDE of ~2.1.
- [inference] The literature's +10 gains come with large reference-metric losses (Luo 2018 λ = 5; Cho CLIP-only). Our thesis reports seven text metrics, and the advisor wants explanations, so a "big exec, lower SPICE/CIDEr" outcome is defensible only with a cross-family listener confirming it (Phi-4) and a drift analysis.

### Gaps
- No study compares listener-reward RL against a strong reference-reward RL baseline on **GUI** data, so the transfer of these magnitudes to AndroidControl is an extrapolation.
- Luo 2018 human numbers above are validation-set; test-set Table 3 was not extracted.

---

## Q5. Practical design for a 3B VLM on T4: listener cost, binary vs soft reward, non-tap actions, group-relative baselines

### Takeaway
A frozen base-model self-listener is cheap on memory: the base weights are shared with the LoRA policy, so the only extra is G additional short forward passes with image prefill per prompt. What decides success is the **listener's ceiling on gold instructions** and its **agreement with held-out grounders**. Both can be measured cheaply before any RL. Use a soft or dense listener score (or SPICE × gate) to avoid all-tied GRPO groups. Handle non-tap actions with an action-type term, not with the listener.

### Cited Findings
- **Rollout budgets in the closest GUI preprint (BiGrounder):** G = 4 generated instructions × K = 4 grounding rollouts each, i.e. 16 forward groundings per target. Forward-only baselines use 16–20 rollouts. No GPU-hour figures are given — [arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **Reward shape for grounding (BiGrounder Table 4, forward grounding reward, not description reward):** in-box hit 70.5 · distance decay 69.6 · Gaussian 70.8 average. Soft and binary rewards are within about 1 point, and the gated cycle reward matters more (+2.7) — [arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **Gate threshold design (BiGrounder):** the cycle gate requires *any* of K rollouts to hit (reward ≥ 0.9) plus BERTScore ≥ 0.85. A 0.85 BERTScore threshold alone filters only 5/27 wrong instructions — [arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **Compute reference for GRPO REG with a segmenter reward (ReferClearly):** Qwen2.5-VL-3B, LoRA r = 4, G = 8, batch 16, 4,000 steps ≈ 12 h on one A100 — [arXiv 2612.05643](https://arxiv.org/html/2612.05643)
- **Reported Qwen2.5-VL-3B grounding ability varies by source and protocol:**
  - ScreenSpot 55.5, as cited in the ZonUI-3B table (attributed to the Qwen2.5-VL report);
  - ScreenSpot-v2 80.9 in GUI-Actor's table vs 61.87 in AutoWebWorld's.

  I did not verify these against the Qwen2.5-VL report itself — [ZonUI-3B](https://arxiv.org/html/2506.23491v3); [GUI-Actor](https://arxiv.org/pdf/2506.03143); [AutoWebWorld](https://arxiv.org/pdf/2602.14296)
- **Listener ensembles / multiple evaluators as standard practice:** Fried 2018 uses ensembles for the base listener and speaker in pragmatic inference — [arXiv 1711.04987](https://arxiv.org/abs/1711.04987). The GREC 2009 challenge averaged two coreference tools "to counteract the possibility of results being a function of a specific tool" (per local `report/114`; this source was not re-opened in this session).
- **Number of samples matters for listener selection (Andreas & Klein Table 1):** 1 → 66, 10 → 75, 100 → 83 human accuracy (dev). Selection-based gains saturate slowly with N — [arXiv 1604.00562](https://arxiv.org/abs/1604.00562)
- **Binary execution rewards plus hindsight positives work with real executors (Kojima):** binary bandit reward, executed-path relabeling as positives, and down-weighting of negatives because negative likelihood "gives an unbounded negative loss" — [arXiv 2108.04812](https://arxiv.org/abs/2108.04812)

### Inferences
- [inference] **Pre-screen (CPU/T4, no training), in the order of the project's cost rules:**
  1. Run the frozen base Qwen2.5-VL-3B as listener on **gold** instructions for the val touch steps and score with the exec rule. This is the self-listener ceiling: if it is far below UGround's 75.7, the reward is noisy.
  2. On the existing 9-sample pools (249-step val subset), compute AUC / pairwise concordance of self-listener hit against UGround exec, and against Phi-4. Compare with SPICE and chrF, as in the project's earlier static screens (`report/332`, `report/333`).
  3. Compute best-of-9 selected by self-listener, scored by UGround **and** Phi-4. This is the reranking upper bound that literature says exceeds RL gains.

  Proceed to GRPO only if step 3 clearly beats SPICE selection (68.7) **under Phi-4 as well**. This gives a concrete difference from the stopped Phi-4-listener run: a listener with a higher gold ceiling, measured agreement with held-out graders, and training from S1 over the full schedule, not 250 continuation steps from ck500.
- [inference] **Reward form for tap steps:**
  - r = SPICE − length penalty, multiplied by a gate or added with weight w, using a soft listener score, e.g. exp(−d²/σ²) of the listener's point to the gold point, or 1[Voronoi-nearest ∧ within ±14%].
  - Soft scores reduce all-tied groups. With greedy hit ≈ 63% and any-of-9 ≈ 79%, many groups of 8 will be all-hit or all-miss under a binary reward, which gives zero GRPO advantage.
  - The project already saw 27.3% tied groups being dropped under DAPO with SPICE. A binary listener reward would likely be worse; this is an untested inference.
- [inference] **Non-tap steps (scroll, back, type, open app, wait):**
  - Do not call the listener. Use SPICE plus an action-type-match term parsed from the instruction verb.
  - Caution: the earlier CTG-GRPO action-type penalty failed (A3 − S1 −1.72 on test; `HUONG_DA_THU` §2c), and all B5 RL branches harmed scroll.
  - So the non-tap term should probably be "keep SFT behaviour" (KL or mixing in SFT loss on non-tap steps) rather than a new penalty. Seeded-iterated-learning-style periodic re-distillation (Lu et al.) is another literature-backed option.
- [inference] **Cost on T4:**
  - Disable the LoRA adapter to get the base model, so there is no second copy in VRAM.
  - Each listener call costs a full image prefill plus about 10–20 output tokens for a point; for G = 8 that is 8 extra prefills per prompt.
  - Image-token prefill dominates. If the generation pass also prefills the same screenshot, the listener roughly adds another prefill-heavy pass per sample. My rough guess is +30–60% step time on top of a 20–24 h run; this was not measured. Measure on the heaviest sample per the project's probe rule.
- [inference] **Evaluation protocol required by the literature:**
  - Report exec under UGround (headline), UI-Venus and Phi-4.
  - Add the self-listener's own score as the "training-listener" column, analogous to Luo 2018's Acc vs Acc-new and Lazaridou's joint vs fixed listener.
  - A gain visible only under the self-listener and UGround but not under Phi-4 would match the Goodhart pattern and must be reported as such.

### Gaps
- No source gives listener-inference cost on T4 for a 3B VLM. The +30–60% figure above is an unmeasured estimate.
- The ScreenSpot accuracy of base Qwen2.5-VL-3B on *mobile* screens, under the project's exec rule, is unknown. Published numbers conflict (55.5 vs 61.87 vs 80.9 depending on benchmark and protocol), so it must be measured directly (pre-screen step 1).
- No published comparison of binary vs soft *listener* rewards for instruction generation was found. BiGrounder's comparison is for grounding rewards.
