"""Đọc DEV-v3 của AR-SPICE giai đoạn 1 (11/12/2026): arm AR+B (arpb_ck300/400/500) và MATCH chạy lại trên Kaggle T4
(m0t4_ck400), cùng các mốc cũ SFT-cont, SA ck400, MATCH ck400/ck500 (Colab L4) của report/333 §12, §15.
Cùng cách đọc với harness/sa3_dev_doc.py (không sửa tệp đó): exec ghép cặp bootstrap cụm như score_run, McNemar chính xác;
bước không chạm theo verifier v3 (classify, gold trusted) và thêm canon_action(strict_back=True) như phép chấm test.
Chạy: python3 -I harness/ar_dev_doc.py   (số DEV, một seed, cấm trích ra bài)"""
import json, sys, os, math, collections
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from score_run import cluster_bootstrap
from sa3_action_verify import score_action, classify, CANON
from metric_exec import canon_action

R_SA = "runs/sa_spice_v3/dev"
R_AR = "runs/ar_spice/g1/dev"
NH = {"sftcont": f"{R_SA}/a", "sa_ck400": f"{R_SA}/b", "match_ck400": f"{R_SA}/match", "match_ck500": f"{R_SA}/match",
      "m0t4_ck400": f"{R_AR}/ar-dev-g1-b", "arpb_ck300": f"{R_AR}/ar-dev-g1-a", "arpb_ck400": f"{R_AR}/ar-dev-g1-a",
      "arpb_ck500": f"{R_AR}/ar-dev-g1-b"}
def jl(p):
    return {(r["episode_id"], r["step_id"]): r for r in map(json.loads, open(p))}
S = {n: jl(f"{d}/score/score_dev_{n}_raw.jsonl") for n, d in NH.items()}
P = {n: jl(f"{d}/dev_{n}.jsonl") for n, d in NH.items()}
key = lambda u: u["app"] or f"ep{u['episode_id']}"
ks = sorted(S["sftcont"]); assert all(sorted(S[n]) == ks for n in NH), "lệch tập bước chạm"
assert all(sorted(P[n]) == sorted(P["sftcont"]) for n in NH), "lệch tập câu"
out = {"exec": {}, "pairs": {}, "nontap": {}, "kl": {}}

def mcn(b, c):
    m = b + c; k = min(b, c)
    return min(1.0, sum(math.comb(m, i) for i in range(k + 1)) / 2**m * 2) if m else 1.0

print(f"bước chạm {len(ks)} · tổng {len(P['sftcont'])}")
for n in NH:
    pt, ci, g, _ = cluster_bootstrap(list(S[n].values()), key, lambda u: u["executable"])
    out["exec"][n] = [round(100*pt, 2), round(100*ci[0], 2), round(100*ci[1], 2)]
    print(f"exec {n:12s} {100*pt:6.2f} [{100*ci[0]:.2f}; {100*ci[1]:.2f}]")
CAP = [("arpb_ck300", "sftcont"), ("arpb_ck400", "sftcont"), ("arpb_ck500", "sftcont"), ("m0t4_ck400", "sftcont"),
       ("arpb_ck400", "m0t4_ck400"), ("arpb_ck500", "m0t4_ck400"), ("arpb_ck400", "sa_ck400"), ("arpb_ck400", "match_ck400"),
       ("m0t4_ck400", "match_ck400"), ("arpb_ck500", "arpb_ck400"), ("arpb_ck300", "arpb_ck400")]
for x, y in CAP:
    D = [{"app": S[x][k]["app"], "episode_id": k[0], "d": S[x][k]["executable"] - S[y][k]["executable"]} for k in ks]
    pt, ci, _, _ = cluster_bootstrap(D, key, lambda u: u["d"])
    b = sum(u["d"] == 1 for u in D); c = sum(u["d"] == -1 for u in D)
    out["pairs"][f"{x}-{y}"] = dict(d=round(100*pt, 2), ci=[round(100*ci[0], 2), round(100*ci[1], 2)], cuu=b, pha=c, p=round(mcn(b, c), 4))
    print(f"Δexec {x}−{y}: {100*pt:+.2f} [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] cứu {b} phá {c} p={mcn(b, c):.3f}")

tapk = set(ks)
nk = sorted(k for k in P["sftcont"] if k not in tapk)
tin = [k for k in nk if score_action(P["sftcont"][k]["gold"], P["sftcont"][k]["gold"], P["sftcont"][k]["action_type"])[1] != "untrusted"]
print(f"\nbước không chạm {len(nk)} · gold tin được {len(tin)}")
ok_v = lambda n, k: int(classify(P[n][k]["pred"]) == CANON[P[n][k]["action_type"]])
ok_c = lambda n, k: int(canon_action(P[n][k]["pred"], strict_back=True) == canon_action(P[n][k]["gold"], strict_back=True))
loai = sorted({P["sftcont"][k]["action_type"] for k in tin})
for n in NH:
    v = sum(ok_v(n, k) for k in tin); c = sum(ok_c(n, k) for k in nk)
    theo = {a: sum(ok_v(n, k) for k in tin if P[n][k]["action_type"] == a) for a in loai}
    em = sum(P[n][k]["pred"].strip() == P[n][k]["gold"].strip() for k in P[n])
    out["nontap"][n] = dict(verifier=v, n_tin=len(tin), canon=c, n=len(nk), theo_loai=theo, trung_gold=em)
    print(f"{n:12s} verifier {v}/{len(tin)} ({100*v/len(tin):.2f}) · canon {c}/{len(nk)} ({100*c/len(nk):.2f}) · "
          + " ".join(f"{a[:6]} {theo[a]}" for a in loai) + f" · trùng gold {em}")
print("   (mẫu số theo loại: " + " ".join(f"{a[:6]} {sum(P['sftcont'][k]['action_type'] == a for k in tin)}" for a in loai) + ")")
for x, y in [("arpb_ck300", "sftcont"), ("arpb_ck400", "sftcont"), ("arpb_ck500", "sftcont"), ("m0t4_ck400", "sftcont"),
             ("arpb_ck400", "m0t4_ck400"), ("arpb_ck500", "m0t4_ck400"), ("arpb_ck400", "sa_ck400")]:
    for ten, f, K in (("verifier", ok_v, tin), ("canon", ok_c, nk)):
        D = [{"app": P[x][k].get("package", ""), "episode_id": k[0], "d": f(x, k) - f(y, k)} for k in K]
        pt, ci, _, _ = cluster_bootstrap(D, key, lambda u: u["d"])
        b = sum(u["d"] == 1 for u in D); c = sum(u["d"] == -1 for u in D)
        out["pairs"][f"nontap_{ten}_{x}-{y}"] = dict(d=round(100*pt, 2), ci=[round(100*ci[0], 2), round(100*ci[1], 2)], cuu=b, pha=c, p=round(mcn(b, c), 4))
        print(f"Δkhông chạm[{ten}] {x}−{y}: {100*pt:+.2f} [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] cứu {b} phá {c} p={mcn(b, c):.3f}")

print()
for arm in ("ar_arpb_101", "ar_match_101"):
    for ck in (300, 400, 500):
        st = json.load(open(f"runs/ar_spice/g1/train/{arm}/checkpoint-{ck}/trainer_state.json"))
        kl = [h["kl"] for h in st["log_history"] if "kl" in h and h["kl"] == h["kl"]]
        rw = [h["reward"] for h in st["log_history"] if "reward" in h]
        out["kl"][f"{arm}_ck{ck}"] = dict(kl_cuoi=round(kl[-1], 4), kl_max=round(max(kl), 4), thuong_25_cuoi=round(sum(rw[-25:])/len(rw[-25:]), 4))
        print(f"{arm} ck{ck}: KL bước cuối {kl[-1]:.4f} · KL max {max(kl):.4f} · thưởng TB 25 bước cuối {sum(rw[-25:])/len(rw[-25:]):.4f}")
json.dump(out, open(f"{R_AR}/doc_dev_ar.json", "w"), ensure_ascii=False, indent=1)
print(f"→ {R_AR}/doc_dev_ar.json")
