# -*- coding: utf-8 -*-
"""GV bước A0 (13/12/2026): mô phỏng lợi thế GRPO khi thay 1/8 câu tự sinh bằng câu chuẩn, trên mẫu L1 có sẵn. 0 GPU.
Luật ghi trước: report/ACTION_GV_GRPO_CAU_VANG_13_12_2026.md §3.A0.

Dữ liệu: runs/l1_loc/l1/mau_s{0,1}.jsonl (S1, greedy + 8 mẫu T = 1,0 mỗi câu nhắc của 1.000 câu nhắc ck500),
diem.jsonl (SPICE từng câu không trùng, cờ act_ok), nghe_s{0,1}.jsonl (người nghe đọc câu act_ok theo SPICE giảm dần, dừng khi trúng).
Thưởng như harness/grpo_spice.py::r_spice: SPICE − 0,02·max(0, số từ − số từ chuẩn − 3). Câu chuẩn: SPICE = 1 (so với chính nó).
Lợi thế như TRL scale_rewards="group": (r − TB) / (std không chệch + 1e-4).

    ~/.venvs/thesis/bin/python harness/gv_a0.py  → runs/gv/a0.json
"""
import json, os, re, statistics as st
from collections import Counter, defaultdict

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
L1 = os.path.join(ROOT, "runs/l1_loc/l1")
WORD = re.compile(r"[A-Za-z0-9'-]+")
nw = lambda s: len(WORD.findall(s or ""))
doc = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]


def loi_the(r):
    m, sd = sum(r) / len(r), st.stdev(r)
    return [(x - m) / (sd + 1e-4) for x in r]


def main():
    M = {d["key"]: d for f in ("mau_s0.jsonl", "mau_s1.jsonl") for d in doc(f"{L1}/{f}")}
    D = {d["key"]: d for d in doc(f"{L1}/diem.jsonl")}
    N = defaultdict(dict)
    for f in ("nghe_s0.jsonl", "nghe_s1.jsonl"):
        for o in doc(f"{L1}/{f}"):
            N[o["key"]][o["s"]] = o["trung"]
    tap = [k for k, d in M.items() if d["action_type"] in ("click", "long_press")]
    assert len(tap) == 630, len(tap)
    G = defaultdict(list)
    for k in tap:
        g, d = M[k]["gold"].strip(), D[k]
        UV = {u["s"]: u for u in d["ung_vien"]}
        thuong = lambda s: (UV[s]["spice"] if s in UV else 0.0) - 0.02 * max(0, nw(s) - nw(g) - 3) if s else 0.0
        mau = [(s or "").strip() for s in M[k]["mau"]]
        thieu = [s for s in mau if s and s not in UV]
        assert not thieu or all(nw(s) == 0 for s in thieu), (k, thieu)   # câu rỗng / chỉ ký hiệu không có trong ung_vien
        ok = [u for u in d["ung_vien"] if u["act_ok"]]
        trung = any(N[k].get(u["s"]) for u in ok)
        lop = "có câu trúng" if trung else "không câu trúng"
        r_gv = [thuong(s) for s in mau[:7]] + [1.0 - 0.02 * max(0, nw(g) - nw(g) - 3)]
        r_ck = [thuong(s) for s in mau]
        A, C = loi_the(r_gv), loi_the(r_ck)
        G[lop].append(dict(k=k, a_vang=A[7], duong_tu=sum(max(0, x) for x in A[:7]), duong_ck=sum(max(0, x) for x in C),
                           khac=len(set(mau[:7])), hoa_ck=len(set(round(x, 6) for x in r_ck)) == 1,
                           hoa_gv=len(set(round(x, 6) for x in r_gv)) == 1, r_tb=sum(r_gv[:7]) / 7, trung_chuan=g in mau[:7]))
    out = {}
    for lop, L in list(G.items()) + [("tất cả", [x for v in G.values() for x in v])]:
        n = len(L)
        out[lop] = dict(n=n, a_vang_tb=round(sum(x["a_vang"] for x in L) / n, 3),
                        a_vang_ti_phan=[round(sorted(x["a_vang"] for x in L)[int(q * (n - 1))], 3) for q in (.1, .5, .9)],
                        duong_tu_sinh_gv=round(sum(x["duong_tu"] for x in L) / n, 3), duong_tu_sinh_ck=round(sum(x["duong_ck"] for x in L) / n, 3),
                        so_cau_khac_tb=round(sum(x["khac"] for x in L) / n, 2), hoa_ck=sum(x["hoa_ck"] for x in L),
                        hoa_gv=sum(x["hoa_gv"] for x in L), spice_tu_sinh_tb=round(sum(x["r_tb"] for x in L) / n, 3),
                        co_cau_trung_chuan=sum(x["trung_chuan"] for x in L))
        print(lop, json.dumps(out[lop], ensure_ascii=False), flush=True)
    a, b = out["không câu trúng"], out["có câu trúng"]
    tl = a["a_vang_tb"] / b["a_vang_tb"]
    giam = 1 - a["duong_tu_sinh_gv"] / a["duong_tu_sinh_ck"]
    out["luat"] = dict(ti_le_a_vang=round(tl, 3), giam_duong_tu_sinh=round(giam, 3), dat=bool(tl >= 1.1 and giam >= 0.5))
    print("===== A0:", "ĐẠT" if out["luat"]["dat"] else "KHÔNG ĐẠT", out["luat"], flush=True)
    os.makedirs(os.path.join(ROOT, "runs/gv"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "runs/gv/a0.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
