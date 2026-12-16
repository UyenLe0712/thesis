# -*- coding: utf-8 -*-
"""Đọc kết quả H2 trên DEV-v3 theo luật G1 (report/ACTION_H2_GHI_LAI_LICH_SU_13_12_2026.md §3). Số DEV chỉ để quyết định, cấm trích.

  python3 harness/doc_h2.py --nen runs/h2/dev_nen --h2 runs/h2/train
    --nen: thư mục có dev_s1_self.jsonl, dev_s1_gold.jsonl, score/score_dev_s1_{self,gold}_raw.jsonl
    --h2 : thư mục có ghi_dev_{0,1}.jsonl, dev_s1_h2_{0,1}.jsonl, score/score_dev_s1_h2_{0,1}_raw.jsonl
"""
import argparse, collections, json, os, re, sys
import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "harness"))
import metric_exec as M  # noqa: E402

rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))
tk = lambda s: re.findall(r"[a-z0-9]+", (s or "").lower())
ca = lambda s: M.canon_action(s, strict_back=True)


def f1(a, b):
    A, B = collections.Counter(tk(a)), collections.Counter(tk(b))
    return 2 * sum((A & B).values()) / max(1, sum(A.values()) + sum(B.values()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nen", required=True); ap.add_argument("--h2", default=""); ap.add_argument("--out", default="")
    a = ap.parse_args()
    D = {kh(r): r for r in rd(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl")}
    TAP = {k for k, r in D.items() if r["action"]["action_type"] in ("click", "long_press") and "x" in r["action"]}
    assert len(D) == 2223 and len(TAP) == 1338
    tep = {m: ([f"{a.nen}/dev_s1_{m}.jsonl"], [f"{a.nen}/score/score_dev_s1_{m}_raw.jsonl"]) for m in ("gold", "self")}
    if a.h2:
        tep["h2"] = ([f"{a.h2}/dev_s1_h2_{g}.jsonl" for g in (0, 1)], [f"{a.h2}/score/score_dev_s1_h2_{g}_raw.jsonl" for g in (0, 1)])
    P, S, ng = {}, {}, {}
    for m, (fp, fs) in tep.items():
        P[m] = {kh(r): r["pred"] for p in fp for r in rd(p)}
        ng[m] = {kh(r): r["nguon"] for p in fp for r in rd(p)}
        raw = {kh(r): r for p in fs for r in rd(p)}
        assert set(P[m]) == set(D) and set(raw) == TAP, (m, len(P[m]), len(raw))
        assert all(raw[k].get("sent", "") == P[m][k] for k in TAP), f"⛔ {m}: tệp thô khác tệp câu"
        S[m] = {k: int(raw[k].get("executable", 0) or 0) if k in TAP else int(bool(P[m][k].strip()) and ca(P[m][k]) == ca(D[k]["target_instruction"]))
                for k in D}
    ep = sorted({k[0] for k in D})
    chi = {e: i for i, e in enumerate(ep)}
    W = np.random.default_rng(101).multinomial(len(ep), np.ones(len(ep)) / len(ep), 10000)

    def ktc(x, y, K):
        t, n = np.zeros(len(ep)), np.zeros(len(ep))
        for k in K:
            t[chi[k[0]]] += S[x][k] - S[y][k]; n[chi[k[0]]] += 1
        b = 100 * (W @ t) / np.maximum(W @ n, 1)
        return 100 * t.sum() / n.sum(), *np.percentile(b, [2.5, 97.5])
    nhom = {"tất cả": list(D), "chạm": sorted(TAP), "không chạm": [k for k in D if k not in TAP]}
    KQ = {}
    for ten, K in nhom.items():
        print(f"[{ten}] n={len(K)} · " + " · ".join(f"{m} {100*np.mean([S[m][k] for k in K]):.2f}" for m in S))
        for x, y in (("gold", "self"), ("h2", "self"), ("gold", "h2")):
            if x in S and y in S:
                d, l, h = ktc(x, y, K)
                KQ[f"{ten}|{x}-{y}"] = d
                print(f"    {x} − {y}: {d:+.2f} [{l:+.2f}; {h:+.2f}]")

    def dung(k, s):     # luật câu lịch sử đúng, giống nhau cho câu tự sinh và câu ghi lại (không dùng bộ trỏ)
        g = D[k]["target_instruction"]
        if k in TAP:
            return f1(s, g) >= .75
        return ca(s) == ca(g) and (D[k]["action"]["action_type"] not in ("input_text", "open_app") or f1(s, g) >= .5)
    if a.h2:
        G = {kh(r): r["ghi"] for g in (0, 1) for r in rd(f"{a.h2}/ghi_dev_{g}.jsonl")}
        for ten, K in nhom.items():
            K = [k for k in K if k in G]
            tu, gh = [dung(k, P["self"][k]) for k in K], [dung(k, G[k]) for k in K]
            KQ[f"đúng|{ten}"] = 100 * (np.mean(gh) - np.mean(tu))
            print(f"[câu lịch sử đúng · {ten}] n={len(K)} · tự sinh {100*np.mean(tu):.1f} · ghi lại {100*np.mean(gh):.1f} · "
                  f"sửa {sum(g and not t for t, g in zip(tu, gh))} · hỏng {sum(t and not g for t, g in zip(tu, gh))}")
        print("nguồn ba câu cuối (h2):", dict(collections.Counter(x for v in ng["h2"].values() for x in v[-3:])))
        cho = KQ["tất cả|gold-self"]
        if cho >= 1.5:
            dat = KQ["tất cả|h2-self"] >= 1.0 and KQ["chạm|h2-self"] >= 0
            print(f"LUẬT G1 (chỗ để đo {cho:.2f} ≥ 1,5): h2 − tự sinh {KQ['tất cả|h2-self']:+.2f} (cần ≥ +1,0) · chạm {KQ['chạm|h2-self']:+.2f} (cần ≥ 0)")
        else:
            dat = KQ["đúng|tất cả"] >= 8
            print(f"LUẬT G1 (chỗ để đo {cho:.2f} < 1,5): câu lịch sử đúng hơn {KQ['đúng|tất cả']:+.1f} điểm (cần ≥ 8)")
        print("⇒ G1", "ĐẠT" if dat else "KHÔNG ĐẠT")
        KQ["G1"] = bool(dat)
    if a.out:
        json.dump(KQ, open(a.out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
