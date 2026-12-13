# -*- coding: utf-8 -*-
"""Đọc test cổng L1 (lọc 9 câu S1 tự sinh rồi SFT tiếp; nhánh nghe / spice) — 0 GPU, chạy máy nhà (vài phút).
Kernel: test bước chạm `trangphuongngoc/l1-test-t2` → runs/l1_loc/test/ · bước không chạm `uyenle0712/l1-nt-u` → runs/l1_loc/nontap/.
Luật quyết định ghi trước: report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md §4.

Phần 1 (bước chạm, exec): so ghép cặp bootstrap cụm app (B = 10.000) bằng hàm của doc_luoi.py, như doc_lo128_10_12.py.
  Tự kiểm: ck500 − S1/101 phải ra +1,55 [+0,80; +2,33].
  Phân rã như R1 (report/320 §36): bước exec đổi khác do đổi đúng loại thao tác hay do đổi phần tử (cùng đúng loại).
Phần 2 (bước không chạm): đúng loại thao tác (canon_action strict_back), như doc_nontap_lo128_10_12.py.

    ~/.venvs/thesis/bin/python harness/doc_l1_test.py  → runs/l1_loc/doc_test_l1.json
"""
import collections, json, os, sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import doc_luoi as D
import luat_d3 as L
import metric_exec as M
from score_run import cluster_bootstrap

ROOT = os.path.dirname(H)
MOC = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "grpo_spice/score_ck500_test_raw.jsonl",
       "A/A": "luoi/8_11/test_u_4/score_grpo_spice_aa_101_test_raw.jsonl",
       "SFT tiếp": "luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl"}
LUOT = {"L1 nghe": "l1_loc/test/score_l1_nghe_test_raw.jsonl", "L1 spice": "l1_loc/test/score_l1_spice_test_raw.jsonl"}


def phan_tap():
    Mo = {t: D.nap(f) for t, f in MOC.items()}
    X = {t: D.nap(f) for t, f in LUOT.items()}
    T = list(Mo["S1/101"])
    g = D.so(Mo["ck500"], Mo["S1/101"], "vor", T)
    assert max(abs(g["delta"] - 1.55), abs(g["lo"] - 0.80), abs(g["hi"] - 2.33)) <= 0.011, g
    print("✅ tái lập ck500 − S1/101", g, flush=True)
    out = {"diem": {}, "so": {}, "phan_ra": {}}
    for t, R in {**Mo, **X}.items():
        assert len(R) == 4463, (t, len(R))
        out["diem"][t] = {ten: round(100 * sum(r[c] for r in R.values()) / len(R), 2) for ten, c in D.COT.items()}
        out["diem"][t].update(action_ok=round(100 * sum(r["aok"] for r in R.values()) / len(R), 2),
                              rong=sum(not r["sent"] for r in R.values()))
    cap = [("L1 nghe", "L1 spice")] + [(t, m) for t in X for m in Mo]
    for a, b in cap:
        A, Bn = X[a], {**Mo, **X}[b]
        out["so"][f"{a} − {b}"] = dict(D.so(A, Bn, "vor", T), cau_trung=sum(A[k]["sent"] == Bn[k]["sent"] for k in T))
        # phân rã: bước exec khác nhau, chia theo action_ok có đổi hay không
        loai = sum((A[k]["vor"] - Bn[k]["vor"]) for k in T if A[k]["aok"] != Bn[k]["aok"])
        pt = sum((A[k]["vor"] - Bn[k]["vor"]) for k in T if A[k]["aok"] == Bn[k]["aok"])
        out["phan_ra"][f"{a} − {b}"] = dict(loai_buoc=loai, phan_tu_buoc=pt,
                                           loai_diem=round(100 * loai / len(T), 2), phan_tu_diem=round(100 * pt / len(T), 2))
    return out


def phan_nontap():
    recs = [json.loads(l) for l in open(os.path.join(H, "dg1_cache/test_ac/test.jsonl"), encoding="utf-8")]
    nt = [r for r in recs if not (r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"])]
    assert len(nt) == 2495
    K = [(r["episode_id"], r["step_id"]) for r in nt]

    def nap(p):
        return {(d["episode_id"], d["step_id"]): (d.get("pred") or "").strip() for d in map(json.loads, open(p, encoding="utf-8"))}
    P = {"S1/101": nap(os.path.join(ROOT, "runs/preds_s1_seed101.jsonl")),
         "ck500": nap(os.path.join(ROOT, "runs/grpo_spice/pred_ck500_test_nontap.jsonl")),
         "SFT tiếp": nap(os.path.join(ROOT, "runs/luoi/9_12/luoi-nt-sfttiep-t/pred_sft_tiep_test_nontap.jsonl")),
         "L1 nghe": nap(os.path.join(ROOT, "runs/l1_loc/nontap/pred_l1_nghe_test_nontap.jsonl")),
         "L1 spice": nap(os.path.join(ROOT, "runs/l1_loc/nontap/pred_l1_spice_test_nontap.jsonl"))}
    for t, p in P.items():
        assert all(k in p for k in K), f"⛔ {t} thiếu bước"
        if t != "S1/101":
            assert set(p) == set(K), f"⛔ {t}: {len(p)} câu"
    ok = {t: {k: int(bool(p[k]) and M.canon_action(p[k], strict_back=True) == M.canon_action(r["gold_instruction"], strict_back=True))
              for r, k in zip(nt, K)} for t, p in P.items()}
    app = {k: (r.get("app") or f"ep{r['episode_id']}") for r, k in zip(nt, K)}
    typ = {k: r["action"].get("action_type", "?") for r, k in zip(nt, K)}
    nhom = {"toàn bộ": K}
    for t_, _ in collections.Counter(typ.values()).most_common():
        nhom[t_] = [k for k in K if typ[k] == t_]

    def so(a, b, ks):
        d, (lo, hi), _, _ = cluster_bootstrap(ks, lambda k: app[k], lambda k: ok[a][k] - ok[b][k])
        return dict(n=len(ks), delta=round(100 * d, 2), lo=round(100 * lo, 2), hi=round(100 * hi, 2))
    cu = json.load(open(os.path.join(ROOT, "runs/grpo_spice/nontap_ck500_doc.json")))["theo_loai"]
    x = so("ck500", "S1/101", nhom["toàn bộ"])
    assert abs(x["delta"] - cu["TOÀN BỘ"]["delta"]) < 0.011, (x, cu["TOÀN BỘ"])
    print("✅ tự kiểm không chạm: ck500 − S1 tái lập nontap_ck500_doc.json", flush=True)
    out = {"diem": {t: {g: round(100 * sum(ok[t][k] for k in ks) / len(ks), 2) for g, ks in nhom.items()} for t in P}, "so": {}}
    for a, b in [("L1 nghe", "L1 spice")] + [(t, m) for t in ("L1 nghe", "L1 spice") for m in ("S1/101", "ck500", "SFT tiếp")]:
        out["so"][f"{a} − {b}"] = {g: so(a, b, ks) for g, ks in nhom.items() if g in ("toàn bộ", "scroll", "navigate_back")}
        print(f"[không chạm] {a} − {b}: " + " · ".join(f"{g} {v['delta']:+.2f} [{v['lo']:+.2f}; {v['hi']:+.2f}]"
                                                    for g, v in out["so"][f"{a} − {b}"].items()), flush=True)
    return out


if __name__ == "__main__":
    out = {"cham": phan_tap()}
    for t, v in out["cham"]["diem"].items():
        print(f"{t:10s}", v)
    for k, v in out["cham"]["so"].items():
        pr = out["cham"]["phan_ra"][k]
        print(f"{k:24s} {v['delta']:+.2f} [{v['lo']:+.2f}; {v['hi']:+.2f}] {v['hon']}/{v['kem']} p={v['p']:.3g} trùng {v['cau_trung']}"
              f" · loại {pr['loai_buoc']:+d} bước · phần tử {pr['phan_tu_buoc']:+d} bước")
    out["khong_cham"] = phan_nontap()
    for t, v in out["khong_cham"]["diem"].items():
        print(f"{t:10s} không chạm", {g: v[g] for g in ("toàn bộ", "scroll", "navigate_back")})
    d = os.path.join(ROOT, "runs/l1_loc/doc_test_l1.json")
    json.dump(out, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("→", d)
