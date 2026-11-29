# -*- coding: utf-8 -*-
"""So ghép cặp exec (bootstrap cụm app, B = 10.000) cho 4 lượt thưởng B5 (28/11): GRPO + chrF · BLEU-4 · SPIDEr · BERTScore.
Dùng hàm của doc_luoi.py. Tự kiểm: ck500 − S1/101 phải ra +1,55 [+0,80; +2,33].
    cd harness && ~/.venvs/thesis/bin/python doc_thuong_28_11.py  → runs/luoi/28_11/so_ghep_cap_thuong.json
"""
import json, os
import doc_luoi as D
import luat_d3 as L

MOC = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "grpo_spice/score_ck500_test_raw.jsonl",
       "A/A": "luoi/8_11/test_u_4/score_grpo_spice_aa_101_test_raw.jsonl",
       "SFT tiếp": "luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl",
       "GRPO + ROUGE-L": "luoi/test_2_11/score_grpo_rougel_101_test_raw.jsonl",
       "GRPO + METEOR": "luoi/test_2_11/score_grpo_meteor_101_test_raw.jsonl",
       "GRPO + CIDEr-D": "luoi/test_2_11/score_grpo_cider_101_test_raw.jsonl",
       "SPICE-MATCH": "sa_spice_v3/test/match/score_match_ck400_test_raw.jsonl",
       "SA-SPICE-v3": "sa_spice_v3/test/score_sa_ck400_test_raw.jsonl"}
LUOT = {"GRPO + chrF": "luoi/28_11/luoi-test-u-6/score_grpo_chrf_101_test_raw.jsonl",
        "GRPO + BLEU-4": "luoi/28_11/luoi-test-u-6/score_grpo_bleu4_101_test_raw.jsonl",
        "GRPO + SPIDEr": "luoi/28_11/luoi-test-t2-1/score_grpo_spider_101_test_raw.jsonl",
        "GRPO + BERTScore": "luoi/28_11/luoi-test-t2-1/score_grpo_bertscore_101_test_raw.jsonl"}
M = {t: D.nap(f) for t, f in MOC.items()}
X = {t: D.nap(f) for t, f in LUOT.items()}
T = list(M["S1/101"])
g = D.so(M["ck500"], M["S1/101"], "vor", T)
assert max(abs(g["delta"] - 1.55), abs(g["lo"] - 0.80), abs(g["hi"] - 2.33)) <= 0.011, g
print("✅ tái lập ck500 − S1/101", g)
out = {"diem": {}, "so": {}}
for t, R in {**M, **X}.items():
    assert len(R) == 4463, (t, len(R))
    out["diem"][t] = {ten: round(100 * sum(r[c] for r in R.values()) / len(R), 2) for ten, c in D.COT.items()}
    out["diem"][t].update(action_ok=round(100 * sum(r["aok"] for r in R.values()) / len(R), 2),
                          rong=sum(not r["sent"] for r in R.values()))
for t, R in X.items():
    for m, Q in {**M, **{k: v for k, v in X.items() if k != t}}.items():
        out["so"][f"{t} − {m}"] = dict(D.so(R, Q, "vor", T), cau_trung=sum(R[k]["sent"] == Q[k]["sent"] for k in T))
d = os.path.join(L.RUNS, "luoi/28_11/so_ghep_cap_thuong.json")
json.dump(out, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for t, v in out["diem"].items():
    print(f"{t:18s}", v)
for k, v in out["so"].items():
    if any(m in k.split(" − ")[1] for m in ("S1", "ck500", "A/A", "SFT", "MATCH", "SA-")):
        print(f"{k:34s} {v['delta']:+.2f} [{v['lo']:+.2f}; {v['hi']:+.2f}] {v['hon']}/{v['kem']} p={v['p']:.3g} trùng {v['cau_trung']}")
