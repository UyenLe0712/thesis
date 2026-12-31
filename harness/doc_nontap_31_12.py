# -*- coding: utf-8 -*-
"""Bước không chạm của ba lượt 31/12 (SFT-v3 ck400, SA-SPICE-v3 từ S1, GRPO-SPICE từ Base). Cùng cách với doc_nontap_30_12.py."""
import json, os
import numpy as np
import luat_d3 as L
import metric_exec as M
R = os.path.join(L.RUNS, ""); jl = lambda f: [json.loads(x) for x in open(f, encoding="utf-8")]; kh = lambda r: (str(r["episode_id"]), str(r["step_id"]))
REC = [r for r in jl(os.path.join(L.ROOT, "harness/dg1_cache/test_ac/test.jsonl")) if r["action"]["action_type"] not in ("click", "long_press")]; assert len(REC) == 2495
loai = np.array([r["action"]["action_type"] for r in REC]); _, cum = np.unique([r.get("app") or f"ep{r['episode_id']}" for r in REC], return_inverse=True); G = cum.max() + 1
c = lambda s: M.canon_action(s, strict_back=True); gold = [c(r["gold_instruction"]) for r in REC]
def dung(t):
    P = {kh(r): r["pred"] or "" for r in jl(R + t)}
    return np.array([bool(P[kh(r)].strip()) and c(P[kh(r)]) == g for r, g in zip(REC, gold)], float)
X = {"S1": "preds_s1_seed101.jsonl", "ck500": "grpo_spice/pred_ck500_test_nontap.jsonl", "SFT tiếp": "sa_spice_v3/test/pred_sftcont_test_nontap.jsonl", "SA": "sa_spice_v3/test/pred_sa_ck400_test_nontap.jsonl",
     "SFT-v3": "sft_v3/test_30_12/pred_sft_v3_ck400_test_nontap.jsonl", "SA từ S1": "luoi/30_12/test_sa_u/pred_grpo_sa_v3_101_test_nontap.jsonl", "GRPO từ Base": "luoi/30_12/test_base_t/pred_grpo_spice_101_base_test_nontap.jsonl", "Base": "preds_base.jsonl"}
X = {n: dung(t) for n, t in X.items() if os.path.exists(R + t)}
MAT = {"toàn bộ": loai != "", "scroll": loai == "scroll", "back": loai == "navigate_back"}
for n, x in X.items(): print(f"{n:13s}", " · ".join(f"{m} {100*x[k].mean():.2f}" for m, k in MAT.items()))
W = np.stack([np.bincount(i, minlength=G) for i in np.random.default_rng(20260805).integers(0, G, (10000, G))]).astype(np.float32); KQ = {}
for a, b in (("SFT-v3", "SFT tiếp"), ("SFT-v3", "S1"), ("SA", "SFT-v3"), ("SA", "SFT tiếp"), ("SA từ S1", "S1"), ("SA từ S1", "ck500"), ("GRPO từ Base", "S1"), ("GRPO từ Base", "Base")):
    if a not in X or b not in X: continue
    for m, k in MAT.items():
        v = (X[a] - X[b])[k]; lo, hi = np.percentile(100 * (W @ np.bincount(cum[k], v, G)) / (W @ np.bincount(cum[k], minlength=G)), [2.5, 97.5]); KQ[f"{a} − {b} · {m}"] = [round(100 * v.mean(), 2), round(lo, 2), round(hi, 2)]
    print(a, "−", b, "|", " | ".join(f"{m} {'%+.2f [%+.2f; %+.2f]' % tuple(KQ[f'{a} − {b} · {m}'])}" for m in MAT))
json.dump(KQ, open(R + "sft_v3/test_30_12/nontap_31_12.json", "w"), ensure_ascii=False, indent=1)
