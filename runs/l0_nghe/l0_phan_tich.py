# -*- coding: utf-8 -*-
"""Cổng L0 (report/338 §4): phân tích đầu ra người nghe trên 249 bước chạm C1 — CPU máy nhà. Số [val], chỉ để quyết.

    PYTHONIOENCODING=utf-8 ~/.venvs/thesis/bin/python harness/l0_phan_tich.py --nghe <thư mục chứa nghe_*.jsonl> [--out runs/l0_nghe/phan_tich.json]

Ghi TRƯỚC khi có số (10/12/2026), không đổi sau khi thấy kết quả:
  1. Biến thể người nghe Qwen (câu nhắc diem/hop × độ phân giải pol/goc) chọn DUY NHẤT theo trần trên câu chuẩn
     (exec của người nghe khi đọc câu chuẩn); hoà thì theo thứ tự diem_pol, hop_pol, diem_goc, hop_goc.
     Ba biến thể còn lại chỉ báo như độ nhạy.
  2. Luật chọn câu theo người nghe ("nghe"): greedy nếu người nghe chấm greedy đạt; không thì trong 8 mẫu, câu
     người nghe chấm đạt có SPICE cao nhất (hoà lấy k nhỏ); không câu nào đạt thì greedy.
     "Người nghe chấm đạt" = đúng luật exec (metric_exec.score_step: đúng loại thao tác ∧ không đảo nghĩa ∧ Voronoi),
     chỉ thay điểm của UGround bằng điểm của người nghe.
  3. ĐẠT (đi tiếp L1) khi đủ ba điều: (a) cứu ≥ 20/39 bước cứu được; (b) exec UGround của "nghe" > oracle SPICE
     68,67; (c) dưới Phi-4 (người nghe ngoài họ Qwen), "nghe" > oracle SPICE. MẠNH khi thêm exec UGround ≥ 73,09
     (oracle CIDEr-D). Thiếu một điều ⇒ DỪNG (report/338: thử người nghe thứ hai một lần rồi chuyển hướng 2).
Tự kiểm (dừng nếu lệch): greedy 63,45 · oracle SPICE 68,67 · oracle CIDEr-D 73,09 · 39 bước cứu được ·
cặp trúng/trượt 1.882 và SPICE cao hơn / bằng / thấp hơn 51,6 / 33,8 / 14,6 % (report/252 §4.2).
"""
import argparse, glob, json, math, os, random, sys
from collections import defaultdict

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "harness"))
import metric_exec as M

C1 = f"{R}/runs/c1/exec8"
K = 9
BIEN_THE = ["diem_pol", "hop_pol", "diem_goc", "hop_goc"]


def doc(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def boot(units, diff, B=10000, seed=20261210):
    """KTC95 bootstrap theo cụm episode cho hiệu trung bình (điểm %)."""
    cum = defaultdict(list)
    for u, d in zip(units, diff):
        cum[u].append(d)
    keys = list(cum); rng = random.Random(seed); n = len(diff); vals = []
    for _ in range(B):
        s = t = 0
        for _ in keys:
            c = cum[keys[rng.randrange(len(keys))]]
            s += sum(c); t += len(c)
        vals.append(100 * s / t)
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nghe", required=True)
    ap.add_argument("--ds", default=f"{R}/_bundles/l0_nghe/ds")
    ap.add_argument("--out", default=f"{R}/runs/l0_nghe/phan_tich.json")
    ap.add_argument("--c1", default=C1, help="thư mục exec8 của C1 (trên Kaggle: <ds>/c1)")
    ap.add_argument("--picks", default=f"{R}/runs/c1/c1_picks.json")
    ap.add_argument("--B", type=int, default=10000, help="số lần bootstrap")
    a = ap.parse_args()
    C1_ = a.c1

    buoc = doc(f"{a.ds}/l0_buoc.jsonl")
    viec = doc(f"{a.ds}/l0_viec.jsonl")
    assert len(buoc) == 249
    recs = doc(f"{C1_}/c1data/c1_recs.jsonl")
    preds = [doc(f"{C1_}/c1preds/k{k}.jsonl") for k in range(K)]
    raws = [{(o["episode_id"], o["step_id"]): o for o in doc(f"{C1_}/c1score/score_k{k}_raw.jsonl")} for k in range(K)]
    mt = json.load(open(f"{C1_}/metric_tung_cau.json"))
    picks = json.load(open(a.picks))["picks"]
    jid = {(v["episode_id"], v["step_id"], v["sent"]): v["id"] for v in viec}

    def doc_nghe(mau):
        d = {}
        for p in sorted(glob.glob(os.path.join(a.nghe, mau))):
            for o in doc(p):
                d[o["id"]] = o
        return d
    NQ = {v: doc_nghe(f"nghe_qwen_{v}*.jsonl") for v in BIEN_THE}
    NP = doc_nghe("nghe_phi4*.jsonl")
    print("[tệp] " + " · ".join(f"qwen_{v} {len(NQ[v])}" for v in BIEN_THE) + f" · phi4 {len(NP)} / {len(viec)} câu", flush=True)

    # ---- ma trận theo bước × câu ----
    S, U, SP, CD, GOLD = [], [], [], [], []
    for b in buoc:
        i = b["i"]; key = (b["episode_id"], b["step_id"])
        S.append([preds[k][i]["pred"] or "" for k in range(K)])
        U.append([int(raws[k][key]["executable"]) for k in range(K)])
        SP.append([mt["spice"][k][i] for k in range(K)])
        CD.append([mt["ciderD"][k][i] for k in range(K)])
        GOLD.append(b["gold_instruction"])

    def nghe_qwen(v, bi, s):
        b = buoc[bi]; o = NQ[v].get(jid[(b["episode_id"], b["step_id"], s)])
        if o is None:
            return None                                   # chưa chạy
        if not s.strip() or not o.get("pt"):
            return 0
        return int(M.score_step(s, b["gold_instruction"], tuple(o["pt"]), tuple(b["gold_xy"]), [tuple(x) for x in b["buttons"]],
                                (b["w"], b["h"]))["executable"])

    def nghe_phi4(bi, s):
        b = buoc[bi]; o = NP.get(jid[(b["episode_id"], b["step_id"], s)])
        if o is None:
            return None
        dung = o.get("chon") is not None and o["chon"] in b["dap_an"]
        ok = M.canon_action(s) == M.canon_action(b["gold_instruction"]) and not M.toggle_conflict(s, b["gold_instruction"])
        return int(bool(s.strip()) and dung and ok)

    # ---- tự kiểm report/252 ----
    n = 249
    greedy = [0] * n
    o_sp = [int(picks[b["i"]]) for b in buoc]
    o_cd = []
    for bi in range(n):
        best = 0
        for k in range(1, K):
            if CD[bi][k] > CD[bi][best]:
                best = k
        o_cd.append(best)
    ex = lambda M_, sel: 100 * sum(M_[bi][sel[bi]] for bi in range(n)) / n
    cuu = [bi for bi in range(n) if not U[bi][0] and any(U[bi][1:])]
    cap_hon = cap_bang = cap_kem = 0
    for bi in range(n):
        for x in range(K):
            for y in range(x + 1, K):
                if U[bi][x] != U[bi][y]:
                    h, m_ = (x, y) if U[bi][x] else (y, x)
                    if SP[bi][h] > SP[bi][m_]: cap_hon += 1
                    elif SP[bi][h] == SP[bi][m_]: cap_bang += 1
                    else: cap_kem += 1
    ncap = cap_hon + cap_bang + cap_kem
    tk = {"greedy": round(ex(U, greedy), 2), "oracle_spice": round(ex(U, o_sp), 2), "oracle_cider": round(ex(U, o_cd), 2),
          "buoc_cuu_duoc": len(cuu), "cap": ncap,
          "spice_cap_%": [round(100 * x / ncap, 1) for x in (cap_hon, cap_bang, cap_kem)]}
    print(f"[tự kiểm 252] {tk}", flush=True)
    assert (tk["greedy"], tk["oracle_spice"], tk["oracle_cider"], tk["buoc_cuu_duoc"]) == (63.45, 68.67, 73.09, 39), tk
    if (ncap, tk["spice_cap_%"]) != (1882, [51.6, 33.8, 14.6]):
        print(f"  ⚠️ cặp trúng/trượt {ncap} / {tk['spice_cap_%']} khác report/252 §4.2 (1.882 / 51,6 · 33,8 · 14,6) — kiểm cách đếm cặp", flush=True)

    kq = {"tu_kiem": tk, "bien_the": {}}
    # ---- trần trên câu chuẩn ----
    tran = {}
    for v in BIEN_THE:
        L = [nghe_qwen(v, bi, GOLD[bi]) for bi in range(n)]
        if all(x is not None for x in L):
            tran[v] = round(100 * sum(L) / n, 2)
    LP_gold = [nghe_phi4(bi, GOLD[bi]) for bi in range(n)]
    tran_phi4 = round(100 * sum(LP_gold) / n, 2) if all(x is not None for x in LP_gold) else None
    print(f"[trần trên câu chuẩn] qwen {tran} · phi4 {tran_phi4}", flush=True)
    kq["tran_cau_chuan"] = {"qwen": tran, "phi4": tran_phi4}
    if not tran:
        print("chưa có biến thể Qwen nào đủ câu chuẩn ⇒ dừng phân tích", flush=True)
        return
    chon_v = max(BIEN_THE, key=lambda v: (tran.get(v, -1), -BIEN_THE.index(v)))
    print(f"[biến thể chọn theo luật 1] {chon_v}", flush=True)
    kq["bien_the_chon"] = chon_v

    P = [[nghe_phi4(bi, S[bi][k]) for k in range(K)] for bi in range(n)]
    co_phi4 = all(x is not None for row in P for x in row)
    units = [buoc[bi]["episode_id"] for bi in range(n)]

    def so_cap(M1, M2, sel1, sel2):
        d = [M1[bi][sel1[bi]] - M2[bi][sel2[bi]] for bi in range(n)]
        bb = sum(1 for x in d if x > 0); cc = sum(1 for x in d if x < 0)
        lo, hi = boot(units, d, B=a.B)
        return {"delta": round(100 * sum(d) / n, 2), "ktc95": [round(lo, 2), round(hi, 2)], "hon_kem": [bb, cc],
                "p_mcnemar": round(mcnemar(bb, cc), 4)}

    for v in BIEN_THE:
        if v not in tran:
            continue
        L = [[nghe_qwen(v, bi, S[bi][k]) for k in range(K)] for bi in range(n)]
        if any(x is None for row in L for x in row):
            print(f"[{v}] thiếu câu, bỏ qua", flush=True)
            continue
        fu = [x for row in U for x in row]; fl = [x for row in L for x in row]
        tp = sum(1 for x, y in zip(fl, fu) if x and y)
        dong = {"kappa_vs_uground": round(kappa(fl, fu), 3),
                "precision_vs_uground": round(tp / max(1, sum(fl)), 3), "recall_vs_uground": round(tp / max(1, sum(fu)), 3)}
        if co_phi4:
            fp = [x for row in P for x in row]
            dong["kappa_vs_phi4"] = round(kappa(fl, fp), 3)
            dong["kappa_uground_vs_phi4"] = round(kappa(fu, fp), 3)
        th = bg = ng = 0
        for bi in range(n):
            for x in range(K):
                for y in range(x + 1, K):
                    if U[bi][x] != U[bi][y]:
                        h, m_ = (x, y) if U[bi][x] else (y, x)
                        if L[bi][h] and not L[bi][m_]: th += 1
                        elif L[bi][h] == L[bi][m_]: bg += 1
                        else: ng += 1
        dong["cap_dung_bang_nguoc_%"] = [round(100 * x / ncap, 1) for x in (th, bg, ng)]
        nghe = []
        for bi in range(n):
            if L[bi][0]:
                nghe.append(0); continue
            ung = [k for k in range(1, K) if L[bi][k]]
            nghe.append(max(ung, key=lambda k: (SP[bi][k], -k)) if ung else 0)
        luat = {"greedy": greedy, "oracle_spice": o_sp, "oracle_cider": o_cd, "nghe": nghe}
        bang = {t: {"exec_uground": round(ex(U, s), 2), **({"phi4": round(ex(P, s), 2)} if co_phi4 else {})} for t, s in luat.items()}
        bang["ngau_nhien_ky_vong"] = {"exec_uground": round(100 * sum(sum(r) for r in U) / (n * K), 2),
                                      **({"phi4": round(100 * sum(sum(r) for r in P) / (n * K), 2)} if co_phi4 else {})}
        cuu_nghe = sum(1 for bi in cuu if U[bi][nghe[bi]])
        cuu_sp = sum(1 for bi in cuu if U[bi][o_sp[bi]])
        pha = sum(1 for bi in range(n) if U[bi][0] and not U[bi][nghe[bi]])
        so = {"nghe_vs_greedy_U": so_cap(U, U, nghe, greedy), "nghe_vs_oracle_spice_U": so_cap(U, U, nghe, o_sp),
              "nghe_vs_oracle_cider_U": so_cap(U, U, nghe, o_cd)}
        if co_phi4:
            so.update({"nghe_vs_greedy_P": so_cap(P, P, nghe, greedy), "nghe_vs_oracle_spice_P": so_cap(P, P, nghe, o_sp)})
        dong.update({"bang": bang, "cuu_39": cuu_nghe, "cuu_39_oracle_spice": cuu_sp, "pha_greedy_dung": pha,
                     "doi_cau": sum(1 for x in nghe if x), "so_cap": so})
        if v == chon_v:
            a_ = cuu_nghe >= 20
            b_ = bang["nghe"]["exec_uground"] > 68.67
            c_ = co_phi4 and bang["nghe"]["phi4"] > bang["oracle_spice"]["phi4"]
            if not co_phi4:
                ket = "CHƯA ĐỦ (thiếu Phi-4)"
            elif a_ and b_ and c_:
                ket = "MẠNH" if bang["nghe"]["exec_uground"] >= 73.09 else "ĐẠT"
            else:
                ket = "DỪNG"
            dong["ket_luan"] = {"a_cuu_ge_20": a_, "b_hon_oracle_spice_U": b_, "c_hon_oracle_spice_phi4": c_, "ket": ket}
        kq["bien_the"][v] = dong
        print(f"\n[{v}{' ← CHỌN' if v == chon_v else ''}] trần {tran[v]} · κ/UGround {dong['kappa_vs_uground']} · "
              f"precision {dong['precision_vs_uground']} · recall {dong['recall_vs_uground']} · cặp đúng/bằng/ngược {dong['cap_dung_bang_nguoc_%']}",
              flush=True)
        for t, r in bang.items():
            print(f"    {t:20s} {r}", flush=True)
        print(f"    cứu {cuu_nghe}/39 (oracle SPICE {cuu_sp}/39) · phá {pha} bước greedy đúng · đổi câu {dong['doi_cau']}", flush=True)
        for t, r in so.items():
            print(f"    {t:24s} {r}", flush=True)
        if "ket_luan" in dong:
            print(f"    ⇒ KẾT LUẬN CỔNG L0: {dong['ket_luan']}", flush=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(kq, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nghi {a.out}", flush=True)


if __name__ == "__main__":
    main()
