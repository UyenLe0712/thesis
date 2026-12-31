"""KTC bước không chạm cho 11 lượt sinh câu 30/12 (kernel trangphuongngoc/nt-4nhom-t2-a, -b).

Tính lại ở máy với strict_back=True (bản mã trên trang2 còn luật cũ, số noharm của kernel không dùng).
So ghép cặp với S1/101 và ck500, bootstrap theo cụm app B = 10.000, seed 20260805. Ra runs/rl_4_nhom/nontap/doc_nontap.json.
"""
import json, os
import numpy as np
import luat_d3 as L
import metric_exec as M

R = os.path.join(L.RUNS, "")
jl = lambda f: [json.loads(x) for x in open(f, encoding="utf-8")]
kh = lambda r: (str(r["episode_id"]), str(r["step_id"]))
REC = [r for r in jl(os.path.join(L.ROOT, "harness/dg1_cache/test_ac/test.jsonl")) if r["action"]["action_type"] not in ("click", "long_press")]
assert len(REC) == 2495
loai = np.array([r["action"]["action_type"] for r in REC])
_, cum = np.unique([r.get("app") or f"ep{r['episode_id']}" for r in REC], return_inverse=True)
G = cum.max() + 1
c = lambda s: M.canon_action(s, strict_back=True)
gold = [c(r["gold_instruction"]) for r in REC]


def dung(tep):
    P = {kh(r): r["pred"] or "" for r in jl(R + tep)}
    return np.array([bool(P[kh(r)].strip()) and c(P[kh(r)]) == g for r, g in zip(REC, gold)], float)


NEN = {"S1": dung("preds_s1_seed101.jsonl"), "ck500": dung("grpo_spice/pred_ck500_test_nontap.jsonl")}
assert [round(100 * x.mean(), 2) for x in NEN.values()] == [85.97, 84.29]
MAT = {"toàn bộ": loai != "", "scroll": loai == "scroll", "back": loai == "navigate_back"}
W = np.stack([np.bincount(i, minlength=G) for i in np.random.default_rng(20260805).integers(0, G, (10000, G))]).astype(np.float32)
KQ = {}
for ma in "aa ck202 reinforce scst rloo ppo_l1 ppo_l95 rougel meteor cider xao101".split():
    x = dung(f"rl_4_nhom/nontap/pred_{ma}_test_nontap.jsonl")
    for n, y in NEN.items():
        for m, k in MAT.items():
            t = W @ np.bincount(cum[k], (x - y)[k], G); d = W @ np.bincount(cum[k], minlength=G)
            lo, hi = np.percentile(100 * t / d, [2.5, 97.5])
            KQ[f"{ma} − {n} · {m}"] = [round(100 * (x - y)[k].mean(), 2), round(lo, 2), round(hi, 2)]
    print(ma, round(100 * x.mean(), 2), " | ".join(f"{n[0]} {m[:3]} {'%+.2f [%+.2f; %+.2f]' % tuple(KQ[f'{ma} − {n} · {m}'])}{'*' if KQ[f'{ma} − {n} · {m}'][1] * KQ[f'{ma} − {n} · {m}'][2] > 0 else ''}" for n in NEN for m in MAT), flush=True)
json.dump(KQ, open(R + "rl_4_nhom/nontap/doc_nontap.json", "w"), ensure_ascii=False, indent=1)
