# -*- coding: utf-8 -*-
"""Đọc bước KHÔNG chạm của 12 nhánh lưới RL đợt B5 (kernel trangphngngc/luoi-nt-b5-t-a, -t-b, 9/12/2026) — 0 GPU.

Cùng thước với `grpo_spice_nontap_doc.py`: đúng loại thao tác = canon_action(câu mô hình) == canon_action(câu chuẩn),
strict_back=True, câu rỗng tính sai; 2.495 bước; KTC95 bootstrap cụm app (B = 10.000, score_run.cluster_bootstrap).
Mỗi nhánh so với S1/101 và với ck500, theo nhóm: toàn bộ, scroll, navigate_back, các loại còn lại.

  python harness/doc_nontap_b5_9_12.py

Tự kiểm: ck500 − S1 tái lập runs/grpo_spice/nontap_ck500_doc.json (toàn bộ, scroll).
"""
import collections, glob, json, multiprocessing, os, sys, time

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import metric_exec as M
from score_run import cluster_bootstrap

ROOT = os.path.dirname(H)
TAPT = ("click", "long_press")
OUT = os.environ.get("OUT_NT", os.path.join(ROOT, "runs/luoi/9_12/nontap_b5_doc.json"))
TEN = {"drgrpo": "Dr.GRPO", "dpo": "DPO trực tuyến", "dapo": "DAPO", "chrf": "GRPO + chrF", "bleu4": "GRPO + BLEU-4",
       "spider": "GRPO + SPIDEr", "bertscore": "GRPO + BERTScore", "mu2": "GRPO μ=2", "gspo": "GSPO",
       "rpp64": "REINFORCE++ lô 64", "cispo": "CISPO", "sapo": "SAPO"}


def nap(p):
    return {(d["episode_id"], d["step_id"]): (d.get("pred") or "").strip()
            for d in map(json.loads, open(p, encoding="utf-8"))}


def _chay(v):
    return _MOT(v)


def main():
    recs = [json.loads(l) for l in open(os.path.join(H, "dg1_cache/test_ac/test.jsonl"), encoding="utf-8")]
    nt = [r for r in recs if not (r["action"].get("action_type") in TAPT and "x" in r["action"])]
    assert len(nt) == 2495
    K = [(r["episode_id"], r["step_id"]) for r in nt]
    P = {"S1/101": nap(os.path.join(ROOT, "runs/preds_s1_seed101.jsonl")),
         "ck500": nap(os.path.join(ROOT, "runs/grpo_spice/pred_ck500_test_nontap.jsonl"))}
    for k_ in ("a", "b"):
        for f in sorted(glob.glob(os.path.join(ROOT, f"runs/luoi/9_12/luoi-nt-b5-t-{k_}/pred_*_test_nontap.jsonl"))):
            r = os.path.basename(f)[5:-len("_test_nontap.jsonl")]
            P[TEN[r]] = nap(f)
    assert len(P) == 14, list(P)
    ok = {t: {k: int(bool(p[k]) and M.canon_action(p[k], strict_back=True) == M.canon_action(r["gold_instruction"], strict_back=True))
              for r, k in zip(nt, K)} for t, p in P.items() if all(k in p for k in K) or sys.exit(f"⛔ {t} thiếu bước")}
    for t, p in P.items():
        if t != "S1/101":
            assert set(p) == set(K), f"⛔ {t}: {len(p)} câu, phải đúng 2.495 bước không chạm"
    app = {k: (r.get("app") or f"ep{r['episode_id']}") for r, k in zip(nt, K)}
    typ = {k: r["action"].get("action_type", "?") for r, k in zip(nt, K)}
    nhom = {"toàn bộ": K}
    for t_, _ in collections.Counter(typ.values()).most_common():
        nhom[t_] = [k for k in K if typ[k] == t_]

    def so(a, b, ks):
        d, (lo, hi), _, _ = cluster_bootstrap(ks, lambda k: app[k], lambda k: ok[a][k] - ok[b][k])
        return dict(n=len(ks), a=round(100 * sum(ok[a][k] for k in ks) / len(ks), 2), delta=round(100 * d, 2),
                    lo=round(100 * lo, 2), hi=round(100 * hi, 2))

    cu = json.load(open(os.path.join(ROOT, "runs/grpo_spice/nontap_ck500_doc.json")))["theo_loai"]
    for g, g_cu in (("toàn bộ", "TOÀN BỘ"), ("scroll", "scroll")):
        x = so("ck500", "S1/101", nhom[g])
        assert abs(x["delta"] - cu[g_cu]["delta"]) < 0.011 and (os.environ.get("NT_SMOKE") or abs(x["lo"] - cu[g_cu]["lo"]) < 0.011), (g, x, cu[g_cu])
    print(f"[dữ liệu] {len(P)} nhánh: {list(P)} · {len(set(app.values()))} cụm app", flush=True)
    print("✅ tự kiểm: ck500 − S1 tái lập nontap_ck500_doc.json (toàn bộ, scroll)", flush=True)

    out = {"n": len(K), "nhom_n": {g: len(v) for g, v in nhom.items()}, "diem": {}, "so_S1": {}, "so_ck500": {}}
    for t in P:
        out["diem"][t] = {g: round(100 * sum(ok[t][k] for k in ks) / len(ks), 2) for g, ks in nhom.items()}
    viec = [("so_S1", t, "S1/101") for t in P if t != "S1/101"] + [("so_ck500", t, "ck500") for t in P if t not in ("S1/101", "ck500")]
    global _MOT
    def _MOT(v):
        ten_so, a, b = v
        return ten_so, a, {g: so(a, b, ks) for g, ks in nhom.items()}
    t0 = time.time()
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        for i, (ten_so, a, kq) in enumerate(pool.imap_unordered(_chay, viec), 1):
            out[ten_so][a] = kq
            print(f"[{time.time() - t0:6.0f} s] {i}/{len(viec)} {ten_so} {a}: toàn bộ {kq['toàn bộ']['delta']:+.2f} "
                  f"[{kq['toàn bộ']['lo']:+.2f}; {kq['toàn bộ']['hi']:+.2f}]", flush=True)
    out["so_S1"] = {t: out["so_S1"][t] for t in P if t in out["so_S1"]}
    out["so_ck500"] = {t: out["so_ck500"][t] for t in P if t in out["so_ck500"]}
    print(f"\n{'nhánh':20s}" + "".join(f"{g[:13]:>15s}" for g in nhom))
    for t in P:
        print(f"{t:20s}" + "".join(f"{out['diem'][t][g]:15.2f}" for g in nhom))
    for ten_so in ("so_S1", "so_ck500"):
        print(f"\n— {ten_so} (Δ [KTC95])")
        for t, v in out[ten_so].items():
            print(f"{t:20s} " + " · ".join(f"{g}: {x['delta']:+.2f} [{x['lo']:+.2f}; {x['hi']:+.2f}]"
                                         for g, x in v.items() if g in ("toàn bộ", "scroll", "navigate_back")))
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("→", OUT)


if __name__ == "__main__":
    main()
