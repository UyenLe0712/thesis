# -*- coding: utf-8 -*-
"""Đọc kết quả H2-A (soạn hướng dẫn từ cặp màn) theo luật ghi trước ở report/ACTION_H2A_SOAN_TU_CAP_MAN_13_12_2026.md §3.

    python3 harness/doc_h2a.py            # → runs/h2a/ket_qua.json

Nhánh nào có tệp thì đọc: runs/h2a/mot (một màn), runs/h2a/hai (hai màn, và `nham` = màn sau lấy nhầm trên 1.000 bước chạm).
Mốc S1, ck500 (lịch sử tự sinh `tu`, lịch sử chuẩn `chuan`) tính lại trên đúng quần thể có màn kế tiếp.
Bước chạm: exec và D.3. Bước không chạm: đúng loại thao tác (strict_back). KTC95 bootstrap cụm tác vụ, B = 10.000.
"""
import json, os, sys
import numpy as np
from scipy.stats import binomtest

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
sys.path.insert(0, H)
import metric_exec as M  # noqa: E402
import luat_d3 as L  # noqa: E402

rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))
ca = lambda s: M.canon_action(s, strict_back=True)
gop = lambda *ps: {kh(r): r for p in ps for r in rd(p)}

T = gop(f"{R}/harness/dg1_cache/test_ac/test.jsonl")
CAP = [k for k in sorted(T) if (k[0], k[1] + 1) in T]
la = lambda r: r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]
CH, KH = [k for k in CAP if la(T[k])], [k for k in CAP if not la(T[k])]
assert (len(CH), len(KH)) == (3356, 1962)
raw, cau = {}, {}          # tệp thô ở bước chạm; câu ở bước không chạm
for n, g, nt, tt in (("S1", "score_s1_seed101_raw.jsonl", "preds_s1_seed101.jsonl", "s1"),
                     ("ck500", "grpo_spice/score_ck500_test_raw.jsonl", "grpo_spice/pred_ck500_test_nontap.jsonl", "ck500")):
    G, P = gop(f"{R}/runs/{g}"), gop(f"{R}/runs/tuantu/out/pred_{tt}_tuantu.jsonl")
    raw[f"{n} chuẩn"], raw[f"{n} tự sinh"] = G, {**G, **gop(f"{R}/runs/tuantu/cham/out/score_moi_{tt}_raw.jsonl")}
    cau[f"{n} chuẩn"] = {k: r["pred"] or "" for k, r in gop(f"{R}/runs/{nt}").items()}
    cau[f"{n} tự sinh"] = {k: r["pred"] or "" for k, r in P.items()}
for nh, d in (("mot", "mot"), ("hai", "hai"), ("nham", "hai")):
    f = [f"{R}/runs/h2a/{d}/score/score_{nh}_{g}_raw.jsonl" for g in (0, 1)]
    if not all(map(os.path.exists, f)):
        print("⏭ chưa có", nh); continue
    raw[nh] = gop(*f)
    P = gop(*[f"{R}/runs/h2a/{d}/pred_{nh}_cham_{g}.jsonl" for g in (0, 1)])
    assert len(raw[nh]) == (1000 if nh == "nham" else 3356) and all(raw[nh][k].get("sent", "") == P[k]["pred"] for k in raw[nh]), nh
    hong = [k for k in P if "!!!" in P[k]["pred"] or not P[k]["pred"].strip()]
    print(f"[{nh}] câu rỗng hoặc '!!!': {len(hong)}")
    if nh != "nham":
        cau[nh] = {k: r["pred"] or "" for k, r in gop(*[f"{R}/runs/h2a/{d}/pred_{nh}_khong_{g}.jsonl" for g in (0, 1)]).items()}
        assert set(cau[nh]) == set(KH)


for q in raw.values():       # câu rỗng thiếu trường, tính 0 như luat_d3.nap
    for r in q.values():
        for c in ("executable", "action_ok", "toggle_ok", "hit_disk"):
            r.setdefault(c, 0)
d3 = lambda r, k: L.luat(r, (str(k[0]), str(k[1])))["d3"]


S = {"exec": {n: {k: int(q[k].get("executable", 0) or 0) for k in CH if k in q} for n, q in raw.items()},
     "D.3": {n: {k: d3(q[k], k) for k in CH if k in q} for n, q in raw.items()},
     "không chạm": {n: {k: int(bool(q[k].strip()) and ca(q[k]) == ca(T[k]["gold_instruction"])) for k in KH} for n, q in cau.items()}}
aok = {n: {k: int(q[k]["action_ok"]) for k in CH if k in q} for n, q in raw.items()}
EP = sorted({k[0] for k in CAP}); ix = {e: i for i, e in enumerate(EP)}
W = np.random.default_rng(101).multinomial(len(EP), np.ones(len(EP)) / len(EP), 10000)


def so(do, a, b):
    A, B = S[do][a], S[do][b]
    K = sorted(set(A) & set(B)); t, n = np.zeros(len(EP)), np.zeros(len(EP))
    for k in K:
        t[ix[k[0]]] += A[k] - B[k]; n[ix[k[0]]] += 1
    q = 100 * (W @ t) / np.maximum(W @ n, 1)
    c, p = sum(A[k] > B[k] for k in K), sum(A[k] < B[k] for k in K)
    o = dict(n=len(K), a=100 * sum(A[k] for k in K) / len(K), b=100 * sum(B[k] for k in K) / len(K), delta=100 * t.sum() / n.sum(),
             lo=float(np.percentile(q, 2.5)), hi=float(np.percentile(q, 97.5)), cuu=c, pha=p, p=float(binomtest(c, c + p).pvalue) if c + p else 1.0)
    if do == "exec":
        o["loai"] = sum(A[k] - B[k] for k in K if aok[a][k] != aok[b][k]); o["phan_tu"] = sum(A[k] - B[k] for k in K if aok[a][k] == aok[b][k])
    return o


KQ = {"diem": {}, "so": {}}
for n in raw:
    KQ["diem"][n] = {"exec": 100 * np.mean(list(S["exec"][n].values())), "D.3": 100 * np.mean(list(S["D.3"][n].values())),
                     "loại ở bước chạm": 100 * np.mean(list(aok[n].values())), **({"không chạm": 100 * np.mean(list(S["không chạm"][n].values()))} if n in cau else {})}
    print(f"{n:15s} " + " · ".join(f"{a} {b:.2f}" for a, b in KQ["diem"][n].items()))
for n, v in (("S1 tự sinh", (52.68, 80.73)), ("S1 chuẩn", (56.97, 84.86)), ("ck500 tự sinh", (54.23, 75.08)), ("ck500 chuẩn", (58.58, 82.93))):
    assert max(abs(KQ["diem"][n]["exec"] - v[0]), abs(KQ["diem"][n]["không chạm"] - v[1])) < 0.011, ("mốc lệch", n, KQ["diem"][n])
CAPSO = [("hai", "mot"), ("hai", "ck500 tự sinh"), ("hai", "ck500 chuẩn"), ("hai", "S1 chuẩn"), ("hai", "nham"), ("mot", "nham"),
         ("mot", "S1 tự sinh"), ("mot", "ck500 tự sinh"), ("mot", "S1 chuẩn"), ("mot", "ck500 chuẩn")]
for a, b in CAPSO:
    for do in S:
        if a in S[do] and b in S[do]:
            o = KQ["so"][f"{do}: {a} − {b}"] = so(do, a, b)
            print(f"{do:10s} {a} − {b}: {o['delta']:+.2f} [{o['lo']:+.2f}; {o['hi']:+.2f}] {o['cuu']}/{o['pha']} p={o['p']:.2g} n={o['n']}" +
                  (f" · loại {o['loai']:+d} · phần tử {o['phan_tu']:+d}" if do == "exec" else ""))
G = lambda a, b: KQ["so"].get(f"exec: {a} − {b}")
if G("hai", "mot") and G("hai", "nham"):
    dat = G("hai", "mot")["lo"] > 0 and G("hai", "ck500 tự sinh")["lo"] > 0
    KQ["phan_quyet"] = dict(DAT=dat, MANH=dat and G("hai", "ck500 chuẩn")["lo"] > 0, kiem_man_sau=G("hai", "nham")["delta"] > 0)
    print("PHÁN QUYẾT §3:", KQ["phan_quyet"])
json.dump(KQ, open(f"{R}/runs/h2a/ket_qua.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
