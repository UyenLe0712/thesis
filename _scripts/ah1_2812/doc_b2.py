# -*- coding: utf-8 -*-
"""Đọc B2: d ngoài fold, hoán vị, nhóm, KTC, so với mức B3 đọc được. Chỉ thư viện chuẩn. Chạy: python -B doc_b2.py REPO RUN"""
import json, math, sys
from pathlib import Path
import ah1_data as D, ah1_sum as S
repo, run = sys.argv[1], Path(sys.argv[2])
t, ms = D.task(repo), D.sha_file(run / "manifest.json")
B = D.doc_nk(run.glob("b2_*.jsonl"), ms)
ks = sorted(t["B"])
assert set(B) == set(ks), f"INCOMPLETE {len(B)}/{len(ks)}"
w = json.loads((run / "W.json").read_text(encoding="utf-8")); assert w["ms"] == ms
Wf = {int(f): v for f, v in w["fold"].items()}
M, fold, pkg = {k: B[k]["M"] for k in ks}, t["fold"], t["pkg"]
lai = S.ngoai_fold(M, fold)
assert all(lai[f]["W"] == Wf[f]["W"] and lai[f]["hash_khoa_chon"] == Wf[f]["hash_khoa_chon"] for f in lai), "W không tái lập"
H = len(Wf[0]["W"]); sig = json.loads((run / "probe.json").read_text(encoding="utf-8"))["sigma_J"]
d = {k: S.d_cua(M[k], Wf[fold[k]]["W"]) for k in ks}
g = lambda x: f"{x:+.3e}"
print(f"{len(ks)} khoá · W tái lập từ M: đúng · J_OFF trung bình {S.tb([B[k]['J'] for k in ks]):.4f}")
print(f"cảnh báo: nguồn thay {sum(B[k]['nguon_thay'] for k in ks)}, hàng bỏ {sum(B[k]['hang_bo'] for k in ks)}, không nguồn {sum(B[k]['khong_nguon'] for k in ks)} · O lệch lớn nhất {max(B[k]['lech_O'] for k in ks):.2e} · tổng cột lớn nhất {max(B[k]['cot'] for k in ks):.1e} · TV của P trung bình {S.tb([B[k]['P_tv'] for k in ks]):.3f} · {S.tb([B[k]['giay'] for k in ks]):.2f} s/khoá")
cham = [k for k in ks if k in t["touch"]]
nh = {"cả tập B": ks, "chạm": cham, "không chạm": [k for k in ks if k not in t["touch"]], **{f"fold {f}": [k for k in ks if fold[k] == f] for f in range(5)}}
for n, v in nh.items():
    r = S.nhom({"d": d}, v, pkg, 10000); x = r["d"]
    print(f"{n:10} n={len(v):<4} package={r['package']:<4} d {g(x['tb'])} [{g(x['ktc'][0])}; {g(x['ktc'][1])}] · trung vị {g(x['trung_vi'])} · dương/âm/0 {x['tang']}/{x['giam']}/{x['bang']}")
that = S.tb(list(d.values())); hv = S.hoan_vi(M, fold, {f: Wf[f]["W"] for f in Wf}, H)
print(f"hoán vị 100: min {g(min(hv))}, trung vị {g(S.quant(hv, .5))}, p95 {g(S.quant(hv, .95))}, max {g(max(hv))} · bản thật lớn hơn {sum(v < that for v in hv)}/100")
print("d khi bỏ từng fold: " + " ".join(g(S.tb([d[k] for k in ks if fold[k] != f])) for f in range(5)))
print("d trong tập chọn (lạc quan, không dùng để kết luận): " + " ".join(g(Wf[f]["d_trong_tap_chon"]) for f in range(5)))
rieng = S.tb([S.d_cua(M[k], S.chon([M[k]])) for k in ks])
print(f"d khi mỗi khoá tự chọn W (cận trên, không dùng để kết luận): {g(rieng)} · ngoài fold bằng {that / rieng:.1%} mức này")
nhieu = 2 * math.sqrt(2) * sig / math.sqrt(len(ks))
print(f"0,05·d ngoài fold = {g(.05 * that)} nat/token = {abs(.05 * that / S.tb([B[k]['J'] for k in ks])):.4%} của |J_OFF| · ngưỡng nhiễu trung bình ở B3 {nhieu:.2e} · tỉ số {abs(.05 * that) / nhieu:.2f}")
for f in range(5):
    print(f"W fold {f}: " + " ".join(f"{12 if s < H else 18}.{s % H}" for s in Wf[f]["W"]) + f" · {len(set(Wf[f]['W']))} nguồn khác nhau")
print("đầu nhận chọn cùng nguồn ở cả 5 fold:", sum(len({Wf[f]['W'][r] for f in range(5)}) == 1 for r in range(H)), "/", H)
pr = {tuple(r["k"]): r for r in json.loads((run / "probe.json").read_text(encoding="utf-8"))["khoa"]}
print("J_OFF của 9 khoá probe, B2 so với B1, lệch lớn nhất:", max(abs(B[k]["J"] - pr[k]["J_OFF"]) for k in pr))
