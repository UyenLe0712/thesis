# -*- coding: utf-8 -*-
"""Đếm lại A2 bằng mã viết riêng, không import rw1. KHÔNG phải nguyên văn phụ lục của ACTION (ảnh chụp bị cắt).
Bốn dòng phụ thuộc bộ lọc `terms` không có ở đây."""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
s = root / "runs/sa_spice_v3"


def rows(p):
    o = {}
    for l in open(p, "rb"):
        r = json.loads(l)
        k = (r["episode_id"], r["step_id"])
        assert k not in o, (p, k)
        o[k] = r
    return o


T = rows(s / "split/train_v3.jsonl")
K = {k for k, r in T.items() if r["action"]["action_type"] in ("click", "long_press")}
E = sum(1 for k in rows(root / "harness/dg1_cache/train_ac/descriptors_trueD.jsonl") if k in K)
M = {**rows(s / "mau_k1/mau_0.jsonl"), **rows(s / "mau_k1/mau_1.jsonl")}
Q = [rows(s / ("cham_k2/k0123/out" if i < 4 else "cham_k2/k45678/out") / f"score_k{i}_raw.jsonl") for i in range(9)]
ok = [{k: int(q[k].get("executable", 0) or 0) for k in K} for q in Q]
W = lambda x: re.findall("[a-z0-9]+", x.lower())
O = {k for k in K if (w := W(M[k]["greedy"])) and len(w) >= 2 and w[0] in {"click", "tap", "select", "press"}}


def co(k, win=False, flip=None):
    g = W(M[k]["greedy"])
    for i, m in enumerate(M[k]["mau"]):
        w = W(m)
        if w[:2] != g[:2] or w == g or (win and w[2:4] == g[2:4]) or (flip is not None and ok[i + 1][k] != flip):
            continue
        return True
    return False


R = {k for k in O if not ok[0][k] and co(k, flip=1)}
P = {k for k in O if ok[0][k] and co(k, flip=0)}
print("greedy / any", sum(ok[0].values()), sum(any(ok[i][k] for i in range(1, 9)) for k in K), "| bo_qua", sum("bo_qua" in q[k] for q in Q for k in K),
      "| descriptor", E, "| mở", len(O), "| mẫu khác", sum(co(k) for k in O), "| 52/130:", len(R), len(P), "| 46/118:", sum(co(k, True, 1) for k in R), sum(co(k, True, 0) for k in P))
