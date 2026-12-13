# -*- coding: utf-8 -*-
"""Đọc cổng H0 (lịch sử tự sinh, 12–13/12/2026) — 0 GPU, chạy máy nhà (vài phút).
Luật quyết định ghi trước: report/ACTION_H0_LICH_SU_12_12_2026.md §3.
  ĐẠT khi D_S1 = exec(S1 lịch sử rỗng) − exec(S1 lịch sử tự sinh) ≥ +1,0 và KTC95 loại 0.

Kernel: S1 rỗng `trangphuongngoc/h0-t2-a` (sinh + chấm dở) + `trangphuongngoc/h0-t2-cn` (chấm nốt) → runs/h0/s1_rong_cn/
        S1 k1 + ck500 rỗng `uyenle0712/h0-u-b` → runs/h0/u_b/ · ck500 rỗng chấm nốt `uyenle0712/h0-u-cn` → runs/h0/ck500_rong_cn/
Số có sẵn: lịch sử chuẩn (score_s1_seed101_raw, grpo_spice/score_ck500_test_raw), tự sinh (tuantu/cham/out/score_moi_*_raw).
So ghép cặp bootstrap cụm app (B = 10.000) bằng hàm của doc_luoi.py; tự kiểm ck500 − S1/101 = +1,55 [+0,80; +2,33].
Tách theo số câu lịch sử của bước (0, 1, 2, 3, ≥4).

    ~/.venvs/thesis/bin/python harness/doc_h0.py  → runs/h0/doc_h0.json
"""
import json, os, sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import doc_luoi as D

ROOT = os.path.dirname(H)
# Lượt tự sinh 26/10 chỉ chấm các bước có câu ĐỔI so với lượt lịch sử chuẩn (S1 2.672, ck500 2.603 dòng); bước còn lại câu y hệt
# ⇒ dùng tệp thô lượt chuẩn (thước tất định). Gộp = chuẩn đè bằng tệp mới; tự kiểm phải ra 54,96 / 56,44 (report/320 §7).
GOP = {"S1 tự sinh": "S1 chuẩn", "ck500 tự sinh": "ck500 chuẩn"}
TEP = {"S1 chuẩn": "score_s1_seed101_raw.jsonl", "S1 tự sinh": "tuantu/cham/out/score_moi_s1_raw.jsonl",
       "S1 rỗng": "h0/s1_rong_cn/score_s1_rong_test_raw.jsonl", "S1 k1": "h0/u_b/score_s1_k1_test_raw.jsonl",
       "ck500 chuẩn": "grpo_spice/score_ck500_test_raw.jsonl", "ck500 tự sinh": "tuantu/cham/out/score_moi_ck500_raw.jsonl",
       "ck500 rỗng": "h0/ck500_rong_cn/score_ck500_rong_test_raw.jsonl"}
CAP = [("S1 rỗng", "S1 tự sinh"),            # phép so quyết định
       ("S1 rỗng", "S1 chuẩn"), ("S1 k1", "S1 chuẩn"), ("S1 tự sinh", "S1 chuẩn"), ("S1 k1", "S1 tự sinh"),
       ("ck500 rỗng", "ck500 tự sinh"), ("ck500 rỗng", "ck500 chuẩn"), ("ck500 tự sinh", "ck500 chuẩn"),
       ("ck500 chuẩn", "S1 chuẩn"), ("ck500 tự sinh", "S1 tự sinh"), ("ck500 rỗng", "S1 rỗng")]


def main():
    X = {}
    for t, f in TEP.items():
        p = os.path.join(ROOT, "runs", f)
        if not os.path.exists(p):
            print("⏭ chưa có", t, f, flush=True); continue
        X[t] = D.nap(f)
        if t in GOP:
            X[t] = {**X[GOP[t]], **X[t]}
        assert len(X[t]) == 4463, (t, len(X[t]))
    T = list(X["S1 chuẩn"])
    g = D.so(X["ck500 chuẩn"], X["S1 chuẩn"], "vor", T)
    assert max(abs(g["delta"] - 1.55), abs(g["lo"] - 0.80), abs(g["hi"] - 2.33)) <= 0.011, g
    print("✅ tái lập ck500 − S1/101", g, flush=True)
    for t, v in (("S1 tự sinh", 54.96), ("ck500 tự sinh", 56.44)):
        e = round(100 * sum(r["vor"] for r in X[t].values()) / 4463, 2)
        assert abs(e - v) <= 0.011, (t, e, v)
        print(f"✅ tái lập {t} {e}", flush=True)
    recs = {(str(r["episode_id"]), str(r["step_id"])): r for r in map(json.loads, open(os.path.join(H, "dg1_cache/test_ac/test.jsonl"), encoding="utf-8"))}
    nh = {k: min(len(recs[k]["history"]), 4) for k in T}
    out = {"diem": {}, "so": {}, "theo_lich_su": {}}
    for t, R in X.items():
        out["diem"][t] = {ten: round(100 * sum(r[c] for r in R.values()) / len(R), 2) for ten, c in D.COT.items()}
        out["diem"][t].update(action_ok=round(100 * sum(r["aok"] for r in R.values()) / len(R), 2),
                              rong=sum(not r["sent"] for r in R.values()))
        print(f"{t:14s} exec {out['diem'][t]['exec']:6.2f} · action_ok {out['diem'][t]['action_ok']:6.2f} · câu rỗng {out['diem'][t]['rong']}", flush=True)
    for a, b in CAP:
        if a not in X or b not in X: continue
        A, Bn = X[a], X[b]
        s = D.so(A, Bn, "vor", T)
        loai = sum(A[k]["vor"] - Bn[k]["vor"] for k in T if A[k]["aok"] != Bn[k]["aok"])
        pt = sum(A[k]["vor"] - Bn[k]["vor"] for k in T if A[k]["aok"] == Bn[k]["aok"])
        out["so"][f"{a} − {b}"] = dict(s, cau_trung=sum(A[k]["sent"] == Bn[k]["sent"] for k in T), loai_buoc=loai, phan_tu_buoc=pt)
        print(f"{a} − {b}: {s['delta']:+.2f} [{s['lo']:+.2f}; {s['hi']:+.2f}] hơn/kém {s['hon']}/{s['kem']} p={s['p']:.2g} · loại {loai:+d} · phần tử {pt:+d} bước", flush=True)
        tl = {}
        for n in range(5):
            K = [k for k in T if nh[k] == n]
            tl[str(n) if n < 4 else "≥4"] = dict(n=len(K), a=round(100 * sum(A[k]["vor"] for k in K) / len(K), 2),
                                                b=round(100 * sum(B_["vor"] for B_ in (Bn[k] for k in K)) / len(K), 2))
        out["theo_lich_su"][f"{a} − {b}"] = tl
        print("   theo số câu lịch sử:", "  ".join(f"{n}:{v['a']:.1f}/{v['b']:.1f} (n={v['n']})" for n, v in tl.items()), flush=True)
    d = out["so"]["S1 rỗng − S1 tự sinh"]
    out["H0"] = "ĐẠT" if d["delta"] >= 1.0 and d["lo"] > 0 else "KHÔNG ĐẠT"
    print("===== H0 (luật §3):", out["H0"], d, flush=True)
    json.dump(out, open(os.path.join(ROOT, "runs/h0/doc_h0.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
