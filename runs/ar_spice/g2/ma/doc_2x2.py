# -*- coding: utf-8 -*-
"""C2–C6: bảng năm dòng, chênh, tương tác; dùng nguyên bộ chấm của cham_dev.py. Nhánh thiếu thì ghi "chưa chạy".
  python -B doc_2x2.py --repo REPO [--moi NEW]     NEW chứa dev_ar_ck400.jsonl, dev_matchpb_ck400.jsonl và score/
Mọi chênh và tương tác dùng chung một ma trận rút 275 package × 10.000 lần; mỗi lượt tính lại F1 từ tổng TP/FP/FN rồi mới trừ.
"""
import argparse, os, sys
sys.dont_write_bytecode = True
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--moi"); a = ap.parse_args()
sys.path[:0] = [f"{a.repo}/_bundles/ar_b_23_12", f"{a.repo}/harness"]
import cham_dev as C
from metric_exec import canon_action
E, so = C.E, C.so
G = f"{a.repo}/runs/ar_spice/g1/dev"
TEP = {"SFT": f"{a.repo}/runs/sa_spice_v3/dev/a/dev_sftcont.jsonl", "M": f"{G}/dev_m0t4_ck400.jsonl", "MB": a.moi and f"{a.moi}/dev_matchpb_ck400.jsonl",
       "A": a.moi and f"{a.moi}/dev_ar_ck400.jsonl", "AB": f"{G}/ar-dev-g1-a/dev_arpb_ck400.jsonl"}
S = C.tu_dien(C.nap_split(a.repo, "dev")[0], "dev"); ks = sorted(S); HOP = C.nap_hop(a.repo, S)
T = {}
for t, p in TEP.items():
    if p:
        P, _ = C.nap_du_doan(p, S, t); raw = f"{os.path.dirname(p)}/score/score_{os.path.basename(p)[:-6]}_raw.jsonl"
        T[t] = C.cham_nhanh(t, ks, S, {k: P[k]["pred"] for k in ks}, canon_action, C.nap_cham(raw, S, P, t), HOP, {k: int(P[k].get("cut96") or 0) for k in ks})
cum, W = C.rut_cum(S); ci = {p: i for i, p in enumerate(cum)}; W = np.vstack([np.ones((1, len(cum))), W])
c_all = np.array([ci[S[k]["package"]] for k in ks]); gop = lambda v, c: np.bincount(c, weights=np.asarray(v, float), minlength=len(cum))
log = np.array([S[k]["action"]["action_type"] for k in ks])


def do(o):
    """Mỗi số đo là vector: phần tử 0 trên toàn DEV, còn lại là 10.000 lượt rút."""
    du = np.array([x["ma"] for x in o["K"]]); F, r = {}, {}
    chia = lambda t, m: np.where(m > 0, 100 * t / np.where(m > 0, m, 1), np.nan)
    for m in E.MA:
        tp, fp, fn = (W @ gop(v, c_all) for v in ((du == m) & (log == m), (du == m) & (log != m), (du != m) & (log == m)))
        F[m] = chia(2 * tp, 2 * tp + fp + fn)
        if m == C.BACK:
            r = {"F1 Back": F[m], "P Back": chia(tp, tp + fp), "R Back": chia(tp, tp + fn), "FP Back/1.000 âm": 10 * chia(fp, W @ gop(log != m, c_all))}
    r["F1 cuộn"] = F["scroll"]
    r["M5"] = np.mean([np.nan_to_num(F[m]) for m in C.NAM], 0); r["M8"] = np.mean([np.nan_to_num(F[m]) for m in E.MA], 0)
    c = np.array([ci[S[k]["package"]] for k in o["cham"]["ks"]]); n = W @ gop(np.ones(len(c)), c)
    for t, m in (("GA", "ga"), ("Exec-Box", "box"), ("Exec-Voronoi", "vor")):
        r[t] = chia(W @ gop(o["cham"][m], c), n)
    return r


V = {t: do(o) for t, o in T.items()}; ten = list(V["SFT"]); L = []
L += [f"#### Năm nhánh, ck400 với bốn ô GRPO {C.NHAN}", ""]
h = []
for t in TEP:
    if t not in T:
        h.append([t, *["chưa chạy"] * 13]); continue
    b, n = T[t]["back"], T[t]["back_nhay"]
    h.append([t, f"{b['tp']} / {b['fp']} / {b['fn']}", *(so(float(V[t][m][0])) for m in ("F1 Back", "FP Back/1.000 âm")), C.pt(n["f1"]), *(so(float(V[t][m][0])) for m in ("F1 cuộn", "M5", "M8", "GA", "Exec-Box", "Exec-Voronoi")),
              so(100 * float(T[t]["cham"]["logv1"].mean())), T[t]["ma_tran"]["click"][E.MA.index(C.BACK)], T[t]["ma_tran"]["click"][E.MA.index("scroll")]])
L += C.bang(["nhánh", "Back TP / FP / FN", "F1 Back", "FP Back/1.000 âm", "F1 Back, tính cả back_ui", "F1 cuộn", "M5", "M8", "GA", "Exec-Box", "Exec-Voronoi", "Box-log-v1 (chẩn đoán)", "click thành Back", "click thành cuộn"], h)
CAP = [("AB", "MB"), ("A", "M"), ("AB", "A"), ("MB", "M"), ("AB", "M"), ("SFT",), ("A", "SFT"), ("MB", "SFT"), ("AB", "SFT"), ("M", "SFT")]
CAP = [c for c in CAP if len(c) == 2]
def dong(nhan, d):
    q = d[1:][~np.isnan(d[1:])]; x, y = np.percentile(q, [2.5, 97.5])
    return f"{so(float(d[0]), dau=True)} [{so(float(x), dau=True)}; {so(float(y), dau=True)}]", int(np.isnan(d[1:]).sum())
def hang(nhan, f, can):
    if not set(can) <= set(V):
        return [nhan, *["chưa chạy"] * (len(ten) + 1)]
    z = [dong(nhan, f(m)) for m in ten]; return [nhan, *(x for x, _ in z), max(u for _, u in z)]
L += [f"#### Chênh và tương tác, KTC 95% ghép cặp theo {len(cum)} package, 10.000 lần, seed {C.SEED} {C.NHAN}", ""]
L += C.bang(["phép so", *ten, "lượt không xác định (lớn nhất)"], [hang(f"{x} − {y}", lambda m: V[x][m] - V[y][m], (x, y)) for x, y in CAP]
            + [hang("tương tác (AB − MB) − (A − M)", lambda m: V["AB"][m] - V["MB"][m] - V["A"][m] + V["M"][m], ("AB", "MB", "A", "M"))])
L += [f"#### Số bước đổi theo từng cặp {C.NHAN}", ""]; h = []
for x, y in CAP:
    if x in T and y in T:
        dx, dy = (np.array([k["ma"] for k in T[t]["K"]]) for t in (x, y)); d = dx != dy; cx, cy = T[x]["cham"], T[y]["cham"]
        h.append([f"{x} − {y}", int(d.sum()), int((d & (dy == "click")).sum()), int((d & (dy == "click") & (dx == C.BACK)).sum()), int((d & (dy == "click") & (dx == "scroll")).sum()), int((d & (dx == log)).sum()), int((d & (dy == log)).sum()),
                  *(f"{int((cx[m] & ~cy[m]).sum())} / {int((cy[m] & ~cx[m]).sum())}" for m in ("ga", "box", "vor"))])
    else:
        h.append([f"{x} − {y}", *["chưa chạy"] * 9])
L += C.bang(["phép so", "bước đổi lớp", "từ click của nhánh sau", "click thành Back", "click thành cuộn", "sai thành đúng", "đúng thành sai", "GA được / mất", "Exec-Box được / mất", "Exec-Voronoi được / mất"], h)
print("\n".join(L))
