# Content planning and visual reliance: trained components ranked by reported gain

Numbers were read from the arXiv HTML tables on 13/12/2026 unless stated. Venues were checked on official pages (CVF, ACL Anthology, ICLR/ICML/NeurIPS virtual sites, ECVA); "preprint" means no venue was found. "pt" = absolute points.

## Which component could plausibly give more than +2 points here?

### Takeaway
Two families have controlled gains above +2 pt on GUI data: **image-side preference with counterfactual screenshots** (GPL) and **privileged-view self-distillation** (GHD, ECHOES). All three are preprints on 7B-9B models; GHD and GPL report *task success*, not next-step accuracy. Step-level evidence on AndroidControl (AC) is split. Three SFT-stage ablations from two papers give only +0.6 to +0.9. ECHOES gives +5.2 over SFT (8B, no SFT+RL row), and VeriGUI (ACL 2026) +3.7 over action-reward GRPO (3B, single run, low base).

### Cited Findings
Ordered by gain and by how close the control is to our setting. Table numbers are in the sections below.

| rank | component | control | gain | base | status |
|---|---|---|---|---|---|
| 1 | Next-screenshot teacher, gated distillation ([GHD](https://arxiv.org/html/2608.06065)) | GRPO from the same SFT checkpoint | +5.6 AndroidWorld, +11.2 AndroidLab (task) | Qwen2.5-VL-7B | preprint |
| 2 | Counterfactual screenshot and text preference ([GPL](https://arxiv.org/html/2612.04357)) | untuned policy; SFT on same data | +10.4 / +4.7 over base, +12.1 / +7.1 over SFT, OSWorld-Verified (task) | Qwen3.5-9B / UI-Venus-2-9B | preprint |
| 3 | Past-screenshot teacher, text-memory student ([ECHOES](https://arxiv.org/html/2610.22408)) | SFT+RL | +4.9 exact match, Odyssey; +5.2 over SFT only, AC-v2-High step | Qwen3-VL-8B; InternVL3.5-8B | preprint |
| 4 | Verification + effect-prediction rewards ([VeriGUI](https://arxiv.org/html/2604.05477)) | action-reward GRPO | +3.7 AC-High step | Qwen2.5-VL-3B | ACL 2026 |
| 5 | Random-region screen masking in SFT ([SimpAgent](https://arxiv.org/html/2507.03730v1)) | plain SFT | +2.5 AITW, +2.5 Odyssey, **+0.9 AC-High** | Qwen2-VL-2B | ICCV 2025 |
| 6 | Image-dependence terms inside GRPO ([BiPS](https://arxiv.org/html/2512.22120), [PAPO](https://arxiv.org/html/2507.06448v5), CPPO, PGPO, VPPO) | GRPO or DAPO | +1.5 to +5 (visual reasoning) | 3B, 7B | CVPR / ICLR 2026, preprints |
| 7 | Inverse/forward dynamics pretraining ([STP](https://arxiv.org/html/2607.24112)) | fine-tuning only | +0.9 AC-High | BAGEL 14B (7B active) | preprint |
| 8 | Learned content plan | same model, no plan | about +1 BLEU | mixed | TACL, ACL, ECCV |

### Inferences
- Task success compounds. With about 8 independent steps per task, 47.1 → 52.7 equals only about +1.3 pt per step (0.910 → 0.923).
- Gains shrink as task data grows: past screenshots add +8.96 pt for a 3B with about 3K samples, +0.6 pt for a 2B after full AC fine-tuning. Our model is in the second regime. GPL and VeriGUI start from weaker bases.
- Realistic expectation for us: 0 to +1.5 pt. More than +2 is possible but an upper-tail outcome.
- Best next tests: rank 2 without element edits (no teacher, text-history input, LoRA-sized), then rank 1. Rank 5 is the cheapest, a small SFT change.
- Rank 1 differs from the stopped next-screen selector (inference-time reranking) and listener reward (a scalar).

### Gaps
- None of these was tested on free-text next-step *instructions* scored by an independent grounder.
- GPL and GHD report no offline next-step accuracy.

## Training-time methods that raise image reliance

### Takeaway
Image-conditioned terms reliably beat DPO on hallucination benchmarks and beat GRPO/DAPO by about 1.5-2.5 pt at 3B. Negatives must be *similar* to the original image: random or blank images work clearly worse. One SFT-level penalty on language prior failed on Qwen2.5-VL specifically.

### Cited Findings
Preference-based:
- **mDPO** (EMNLP 2024), Bunny-3B, MMHalBench score: base 2.11, DPO 2.28, mDPO 2.96; Object-HalBench CHAIRs 44.3 (DPO) → 27.0 (Table 1). Removing the image-conditional term drops the score to 2.36 (Table 2) — [arXiv](https://arxiv.org/html/2406.11839), [ACL Anthology](https://aclanthology.org/2024.emnlp-main.460/)
- mDPO, choice of rejected image (Table 3): crop 0-20% 2.96 / CHAIRs 27.0; random image 2.81 / 40.7. The authors call random images "too easy to identify" — [arXiv](https://arxiv.org/html/2406.11839)
- **CHiP** (ICLR 2025), LLaVA-1.6-7B, ObjHal response rate: DPO 11.0, CHiP 4.9; without the image term 9.2 (Tables 1-2). By rejected image (Table 5): diffusion noise 4.9, crop 5.8, rotate 7.8, black 9.4, random 10.9. General ability moves little: MMMU +1.0, MMBench-EN −0.8 (Table 4) — [arXiv](https://arxiv.org/html/2501.16629)
- **V-DPO** (Findings of EMNLP 2024), 7B: at most +0.7 over plain DPO (Tables 1-3) — [arXiv](https://arxiv.org/html/2411.02712)
- **S-VCO** (ACL 2025), minimally edited image pairs trained in both directions, average *relative* gain over base: LLaVA-1.5-7B +14.26% against +8.11% for DPO on the same data; LLaVA-Interleave-7B +10.47% against +5.78%. **SFT on the same pairs: −2.45%**. One direction only: +6.82% (Table 1) — [arXiv](https://arxiv.org/html/2502.13928v2), [ACL Anthology](https://aclanthology.org/2025.acl-long.1462/)

RL-based:
- **PAPO** (ICLR 2026), KL pushing the policy away from its masked-image output, Qwen2.5-VL-3B: GRPO 47.92 → 49.92 (+2.0 pt); DAPO 52.40 → 55.24 (+2.8 pt) (Table 1). Random patch masking at 0.6 beats semantic masking (49.26 vs 48.42). Coefficient 0.04 collapses training (34.38) — [arXiv v5](https://arxiv.org/html/2507.06448v5), [ICLR](https://iclr.cc/virtual/2026/poster/10007919)
- The CPPO paper's re-run gives PAPO less: 37.8 → 38.1 over GRPO at 3B (Tables 1-2) — [CPPO](https://arxiv.org/html/2601.00501)
- **CPPO** (preprint), token-level InfoNCE against information-removing views: GRPO-3B 37.8 → 40.0; 7B 46.7 → 48.2 (Table 1) — [arXiv](https://arxiv.org/html/2601.00501)
- **PGPO** (preprint), advantage reweighted by per-token image dependency: DAPO-3B 43.84 → 46.00; 7B 52.69 → 54.70 (Table 1); +10.6% training time (Table 5) — [arXiv](https://arxiv.org/html/2604.01840)
- **VPPO** (ICLR 2026), gradients only on image-dependent tokens, 7B: DAPO 55.0 → 57.5; on top of GRPO 53.1 → 54.8 (Tables 1, 5) — [arXiv](https://arxiv.org/html/2510.09285)
- **BiPS** (CVPR 2026), one view that keeps the evidence and one that removes it, 7B: GRPO 44.3 → 49.4 CharXiv, 30.8 → 33.5 ChartMuseum (Table 2). Random masking gives only 44.8 and 31.8 (Table 4), so *targeted* removal carries the gain — [arXiv](https://arxiv.org/html/2512.22120), [CVPR](https://cvpr.thecvf.com/virtual/2026/poster/37708)
- **NoisyRollout** (NeurIPS 2025), half of the rollouts from noised images, 7B: GRPO 56.2 → 58.5 average (Table 3) — [arXiv](https://arxiv.org/html/2504.13055)
- **Vision-SR1** (ICLR 2026), Qwen2.5-VL-3B: 47.1 → 48.8 over Vision-R1 on the same data (Table 2) — [arXiv](https://arxiv.org/html/2508.19652)

SFT-based:
- **VIG selective training** (ICML 2026), loss kept only on samples and tokens the image helps predict. Open-Qwen2VL-2B: MMVet +1.24, MMBench +1.08, DocVQA +1.51. LLaVA-1.5-7B: MMVet +4.09 (Table 3) — [arXiv](https://arxiv.org/html/2602.17186), [ICML](https://icml.cc/virtual/2026/poster/60557)
- **Language-prior penalty** (preprint), three seeds against a same-recipe control: +6 to +8 pt on Qwen3-VL-2B/4B/8B, but **−0.4 on Qwen2.5-VL-7B** (Table 3) — [arXiv](https://arxiv.org/html/2611.40609)

### Inferences
- The RL results come from long reasoning outputs with verifiable answers. Our one-sentence output has few tokens, and the element name is nearly the only image-dependent part, so token reweighting (VPPO, PGPO, VIG) reduces to up-weighting the name.
- S-VCO's SFT control matters: extra contrast pairs used as plain SFT data do not help. The contrast term itself is needed.

### Gaps
- No multi-seed intervals in the mDPO, CHiP, S-VCO, PAPO or CPPO main tables that I read.
- GPL (next section) is the only image-DPO ablation found on a GUI policy, and it has no next-step accuracy.

## Nearest prior work for "same goal and history, swapped or earlier screenshot as hard negative"

### Takeaway
**This idea is already published.** GPL (arXiv, 2 December 2026) trains a GUI policy with the mDPO image-side objective while goal, action history and response stay fixed, and tests the *previous screenshot* as the rejected image. VeriGUI (ACL 2026) pairs the previous screenshot with an unchanged history on AC at 3B, as an SFT example. Neither the negative source nor the objective can be claimed as new.

### Cited Findings
- **GPL** (preprint): the image counterfactual "keeps the response" and replaces the current screenshot; the loss is mDPO's conditional preference plus an anchor on the original response (Eq. 3-4). 1K trajectories, LoRA rank 32, lr 1e-5, one epoch — [arXiv](https://arxiv.org/html/2612.04357)
- GPL Table 15, choice of rejected screenshot (all with text counterfactuals), base 37.6: **previous screenshot 44.7 (+7.1)**, random crop 41.4, random masking 44.0, same-element edit 48.0 (+10.4) — [arXiv](https://arxiv.org/html/2612.04357)
- GPL Table 14 at equal updates: text only 39.6, image only 44.6, both 48.0. Table 18: SFT on the same trajectories does not help (37.6 → 34.6 to 37.5; UI-Venus-2 63.6 → 61.2). Table 13, three evaluation runs: 37.6 ± 0.2 → 46.6 ± 1.3 and 63.2 ± 0.6 → 67.4 ± 0.9 — [arXiv](https://arxiv.org/html/2612.04357)
- GPL Table 11 motivates it: with the current screenshot removed, Qwen3.5-9B still names the demonstrated action on 42.1% of steps (69.0% with it) — [arXiv](https://arxiv.org/html/2612.04357)
- **VeriGUI** (ACL 2026): pairs the previous screen with a history that claims the action was executed; the target changes to a failure diagnosis. Qwen2.5-VL-3B, AC-High step success: standard SFT 42.6, with 30% such samples 41.7 (**−0.9**), with 50% 39.2; recovery rate 29.7 → 45.5 (Tables 4-5) — [arXiv](https://arxiv.org/html/2604.05477), [ACL Anthology](https://aclanthology.org/2026.acl-long.1335/)
- **Faithful-Agent** (ICML 2026), Qwen3-VL-8B, AC + AITZ: occluded or tampered screens with an abstain target. Normal-step success **67.09 → 65.62**, trap success 16.84 → 80.21 (Table 4) — [arXiv](https://arxiv.org/html/2605.01208), [ICML](https://icml.cc/virtual/2026/poster/63413)
- **FGVLN** (venue not verified), navigation: replaces chosen frames of a trajectory as negatives for a path-ranking loss. Same-room replacement frames 51.02 against a 51.38 baseline, other-room frames 52.36, best setting 56.45 (Table V, data subset) — [arXiv](https://arxiv.org/html/2411.14811v2)
- **Latent World Action Model** and **VisCritic** (preprints) use the current or another trajectory's screenshot as a negative for a next-state latent and for a critic, not for the policy — [LWAM](https://arxiv.org/html/2610.14228), [VisCritic](https://arxiv.org/html/2606.24525)
- **CounterAlign** (preprint), robotics: swaps instructions or actions, not observations — [arXiv](https://arxiv.org/html/2608.21740)

### Inferences
- What is left is an *application and measurement* claim: text-only history, a 3B policy after full task SFT, free-text instructions, grounder-scored step accuracy, and negatives from several neighbouring screens. GPL must be cited as the direct precedent.
- Text-only GPL (39.6) against text plus previous screenshot (44.7) puts the previous-screenshot term near +5 task points, on an untuned 9B.
- In GPL the previous screenshot beats random masking by only 0.7 pt and loses to element edits by 3.3, so "same-episode negatives are best" is not established.
- The form matters. Altered screens as *SFT samples with a new target* cost normal steps 0.9 to 1.5 pt in two papers. As an *image-side preference with the same target* they helped. Use the second form with an anchor term.
- Previous-screenshot negatives need a filter: where the step was also valid on the earlier screen, the pair is wrong.

### Gaps
- GPL evaluates desktop tasks only, and the negative-source ablation has one training run per row.
- Found by web search, without a citation crawl; closer mobile work may exist.

## Auxiliary objectives on GUI data (two-screen inverse dynamics, next-screen prediction)

### Takeaway
After task fine-tuning, inverse dynamics is worth about +0.3 pt in both controlled tests. The next screenshot is worth more as a *teacher's* input, or as a text effect-prediction reward at 3B.

### Cited Findings
- **STP** (preprint), AC-High step success 71.1 → 72.0 (+0.9), Odyssey 76.8 → 77.4 (+0.6) (Table 2). On AC, inverse-only +0.3, forward-only −0.6 (Figure 5 text). Desktop gains are larger: +2.3 to +6.2 (Table 1) — [arXiv](https://arxiv.org/html/2607.24112)
- **VeriGUI** (ACL 2026), Qwen2.5-VL-3B, AC-High step success by GRPO reward: action only 42.9; + verification 44.2; + predicted-effect text scored by BERTScore, counted only when the action is correct, 46.6 (Table 6). Effect references come from GPT-4o — [arXiv](https://arxiv.org/html/2604.05477)
- **GHD** Table 6, 7B, same SFT checkpoint: GRPO 47.13; + GUI-Shift-style inverse dynamics 47.41 (+0.28); GHD 52.73 (+5.60) — [arXiv](https://arxiv.org/html/2608.06065)
- GHD Table 2: teacher without the next screenshot +0.71; plus dynamic resampling +2.43; plus next screenshot +5.60. Table 3, three runs: 7B AndroidWorld 47.13 ± 0.65 → 52.73 ± 1.51; AndroidLab 31.93 ± 1.12 → 43.10 ± 0.66; 8B AndroidWorld 61.35 → 66.47 — [arXiv](https://arxiv.org/html/2608.06065)
- GHD Table 4 (8B, SFT 59.05): teacher given only the gold action 58.62 (**−0.43**), action plus reasoning 60.34, next screenshot only 66.47. Distillation beat STaR-style rewriting for every privileged signal, including the target highlighted on the screen (Figure 3, read from text) — [arXiv](https://arxiv.org/html/2608.06065)
- **ECHOES** (preprint), Odyssey EM: SFT 56.24, SFT+RL 63.65, SFT+distillation 64.01, full 68.58 (Table 3). InternVL3.5-8B on AC-v2-High step: SFT 50.97, full 56.21 (Table 8; no SFT+RL row) — [arXiv](https://arxiv.org/html/2610.22408)
- **GUI-SD** (NeurIPS 2026), grounding, Qwen3-VL-Instruct: six-benchmark average 63.5; GRPO 65.5-65.9; teacher seeing the boxed target 68.4 (Table 2) — [arXiv](https://arxiv.org/html/2605.00642v3), [NeurIPS](https://neurips.cc/virtual/2026/poster/155839)
- **SimpAgent** (ICCV 2025), Qwen2-VL-2B: masking a random rectangle during SFT gives AITW 69.0 → 71.5, Odyssey 74.9 → 77.4, AC-High 68.4 → 69.3 (Tables 3-4). Masks covering 25-50% of the screen still help. Adding past screenshots to text history: AC-High 67.8 → 68.4, AITW 66.0 → 69.0, Odyssey 69.0 → 74.9 — [arXiv](https://arxiv.org/html/2507.03730v1), [CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Chen_Less_is_More_Empowering_GUI_Agent_with_Context-Aware_Simplification_ICCV_2025_paper.html)
- **HiconAgent** (CVPR 2026), Qwen2.5-VL-3B on AC: text actions only 43.33, plus two past screenshots 52.29 (supplementary Table 6) — [arXiv](https://arxiv.org/html/2512.01763)
- Counter-evidence for augmentation under small LoRA: in **GUI-Perturbed** (preprint), "under rank-8 LoRA, no augmentation strategy improves performance on average" (grounding, 7B) — [arXiv](https://arxiv.org/html/2604.14262)

### Inferences
- GHD Table 4 argues against a teacher that only sees the gold element, and favours one that sees the next screen.
- Next-screen prediction has mixed evidence: −0.6 as image generation (STP), +2.4 as a text reward (VeriGUI, one run).

### Gaps
- GHD reports no offline step accuracy and no gate acceptance rate.
- VeriGUI has no row with effect prediction but without verification.

## Content planning in navigation instructions and data-to-text

### Takeaway
Learned plans help faithfulness and human followability more than automatic text scores. With a predicted plan, gains on the same data are about +1 BLEU. The large wayfinding gain (Marky-mT5) relied on extra landmark supervision.

### Cited Findings
- **Marky-mT5** (CVPR 2022), human wayfinding success: R2R, outbound view only 64.9 → learned landmark selector 70.8 (human text 74.9) (Table 1); RxR 53.3 → 61.5, "silver" landmarks 63.3, human 78.4 (Table 2). Automatic scores do not show it: BLEU 6.2 (outbound) vs 5.8 (predicted), agent success 53.6 vs 55.7 (Table 3; rows also differ in pretraining). The selector is trained on 971K landmark phrases bootstrapped from annotator pose traces — [arXiv](https://arxiv.org/html/2111.12872)
- **C-Instructor** (ECCV 2024), adding landmark chain-of-thought: REVERIE CIDEr 0.490 → 0.545, BLEU-4 0.402 → 0.419; R2R CIDEr 0.445 → 0.447, ROUGE 0.479 → 0.473 (Table 5). No follower ablation of the planning step — [arXiv](https://arxiv.org/html/2407.07433v2)
- **BEVInstructor** (ECCV 2024), drafting landmark words and then the instruction: R2R CIDEr 0.373 → 0.449, SPICE 0.190 → 0.208 (Table 4, rows 4 and 6) — [arXiv](https://arxiv.org/html/2407.15087)
- **GoViG** (Findings of ACL 2026), generating intermediate views before the text: follower success 0.25 (fine-tuned text CoT) → 0.34 (Table 4) — [arXiv](https://arxiv.org/html/2508.09547v2), [ACL Anthology](https://aclanthology.org/2026.findings-acl.732/)
- **Macro planning** (TACL 2021), RotoWire: removing the learned plan drops content-selection F1 from 42.9 to 28.1 and BLEU from 15.46 to 14.00; MLB 46.8 → 42.2 and 12.62 → 11.09 (Table 2) — [arXiv](https://arxiv.org/html/2102.02723)
- **PlanGen** (Findings of EMNLP 2021), ToTTo: no plan 47.50 BLEU, *predicted* plan 48.53, *oracle* plan 53.82 (Table 7) — [arXiv](https://arxiv.org/html/2108.13740)

### Inferences
- PlanGen's oracle-predicted gap (5.3 BLEU against a 1.0 gain) matches our diagnosis: the value lies in *choosing* correctly, and adding a planning format does not supply that choice.
- These components are text plans, landmark drafts or selectors, which are the same family as the descriptor, selection-head and localiser attempts already stopped. They give no new reason to reopen them.

### Gaps
- No 2023-2025 study with fine-tuned LLMs and a same-data learned planner for data-to-text was found.
