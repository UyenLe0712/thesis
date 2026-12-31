# -*- coding: utf-8 -*-
"""Đọc ba lượt chấm test xong đêm 30/12: SFT-v3 ck400, SA-SPICE-v3 từ S1, GRPO-SPICE từ Base. Bootstrap ghép cặp cụm app như report/320.
  python3 harness/doc_31_12.py"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{R}/harness")
import score_run as SR
from math import comb
def doc(p): return {(d["episode_id"], d["step_id"]): d for d in map(json.loads, open(f"{R}/{p}", encoding="utf-8"))}
T = {"SA": "runs/sa_spice_v3/test/score_sa_ck400_test_raw.jsonl", "MATCH": "runs/sa_spice_v3/test/match/score_match_ck400_test_raw.jsonl",
     "SFT_TIEP": "runs/luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl", "SFT_V3": "runs/sft_v3/test_30_12/score_sft_v3_ck400_test_raw.jsonl",
     "SA_S1": "runs/luoi/30_12/test_sa_u/score_grpo_sa_v3_101_test_raw.jsonl", "BASE_RL": "runs/luoi/30_12/test_base_t/score_grpo_spice_101_base_test_raw.jsonl"}
T.update({"S1": "runs/score_s1_seed101_raw.jsonl", "CK500": "runs/grpo_spice/score_ck500_test_raw.jsonl", "BASE": "runs/score_base_raw.jsonl"})
if __name__ == "__main__":
    D = {n: doc(p) for n, p in T.items()}
    for n in D: print(f"{n:9s} n {len(D[n])} · exec {sum(int(x.get('executable',0)) for x in D[n].values())} = {100*sum(int(x.get('executable',0)) for x in D[n].values())/len(D[n]):.2f} · action_ok {100*sum(int(x.get('action_ok',0)) for x in D[n].values())/len(D[n]):.2f} · {T[n]}")
    global so
    def so(a, b):
        A, B = D[a], D[b]; assert set(A) == set(B)
        U = [{"app": A[k].get("app") or "", "episode_id": k[0], "v": int(A[k].get("executable", 0)) - int(B[k].get("executable", 0))} for k in A]
        p, ci, g, _ = SR.cluster_bootstrap(U, lambda u: u["app"] or f"ep{u['episode_id']}", lambda u: u["v"])
        x, y = sum(u["v"] == 1 for u in U), sum(u["v"] == -1 for u in U); n = x + y
        pv = min(1, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n) if n else 1
        # phân rã: sửa loại thao tác (action_ok đổi) và phần tử (cùng đúng loại)
        lo = sum(u for u, k in ((int(A[k].get("executable", 0)) - int(B[k].get("executable", 0)), k) for k in A) if int(A[k].get("action_ok", 0)) != int(B[k].get("action_ok", 0)))
        return (f"{a} − {b}: {100*p:+.2f} [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] · p {pv:.2g} · thắng/thua {x}/{y} · cụm {g} · do loại {lo:+d}, do phần tử {x-y-lo:+d} bước")
    CAP = (("SA", "SFT_V3"), ("MATCH", "SFT_V3"), ("SFT_TIEP", "SFT_V3"), ("SFT_V3", "S1"), ("SA_S1", "S1"), ("SA_S1", "CK500"), ("SA_S1", "SFT_TIEP"), ("SA", "SA_S1"), ("BASE_RL", "BASE"), ("BASE_RL", "S1"), ("BASE_RL", "CK500"))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8, mp_context=__import__("multiprocessing").get_context("fork")) as ex:
        for l in ex.map(so, *zip(*CAP)): print(l, flush=True)
