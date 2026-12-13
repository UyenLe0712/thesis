# -*- coding: utf-8 -*-
"""So ghép cặp exec (bootstrap cụm app, B = 10.000) cho CISPO + SAPO ck1000 (đợt B5, test Kaggle 30/11–1/12, `uyenle0712/luoi-test-u-8`).
(10/12) Bản cho GRPO + REINFORCE++ lô 128 ck62 (`uyenle0712/luoi-test-u-9`). Dùng hàm của doc_luoi.py. Tự kiểm: ck500 − S1/101 phải ra +1,55 [+0,80; +2,33].
    cd harness && ~/.venvs/thesis/bin/python doc_lo128_10_12.py  → runs/luoi/10_12/so_ghep_cap_lo_128.json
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
       "SA-SPICE-v3": "sa_spice_v3/test/score_sa_ck400_test_raw.jsonl",
       "Dr.GRPO": "luoi/20_11/luoi-test-u-5/score_drgrpo_full_spice_101_test_raw.jsonl",
       "DAPO": "luoi/20_11/luoi-test-c-dapo/kq/score_dapo_ds_spice_101_test_raw.jsonl",
       "DPO trực tuyến": "luoi/20_11/luoi-test-c-dpo/kq/score_dpo_on_spice_101_test_raw.jsonl",
       "GRPO + chrF": "luoi/28_11/luoi-test-u-6/score_grpo_chrf_101_test_raw.jsonl",
       "GRPO μ=2": "luoi/28_11/luoi-test-t2-2/score_grpo_spice_101_mu2g_test_raw.jsonl",
       "GSPO": "luoi/28_11/luoi-test-t2-2/score_gspo_spice_101_s1000g_test_raw.jsonl",
       "REINFORCE++ lô 64": "luoi/28_11/luoi-test-u-7/score_rpp_spice_101_p8_test_raw.jsonl"}
LUOT = {"GRPO lô 128": "luoi/10_12/luoi-test-u-9/score_grpo_lon_spice_101_test_raw.jsonl",
        "REINFORCE++ lô 128": "luoi/10_12/luoi-test-u-9/score_rpp_spice_101_test_raw.jsonl"}
MOC.update({"CISPO": "luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl", "SAPO": "luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl"})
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
d = os.path.join(L.RUNS, "luoi/10_12/so_ghep_cap_lo_128.json")
json.dump(out, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for t, v in out["diem"].items():
    print(f"{t:18s}", v)
for k, v in out["so"].items():
    if any(m in k.split(" − ")[1] for m in ("S1", "ck500", "A/A", "SFT", "Dr.GRPO", "DAPO", "GRPO μ=2", "GSPO", "REINFORCE", "CISPO", "SAPO")):
        print(f"{k:34s} {v['delta']:+.2f} [{v['lo']:+.2f}; {v['hi']:+.2f}] {v['hon']}/{v['kem']} p={v['p']:.3g} trùng {v['cau_trung']}")
