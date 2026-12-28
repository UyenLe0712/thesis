# -*- coding: utf-8 -*-
"""Đọc lại probe.json của B1, chỉ thư viện chuẩn. Chạy: python -B doc_b1.py PROBE_JSON"""
import json, math, sys
q = json.load(open(sys.argv[1], encoding="utf-8"))
K, sig = q["khoa"], q["sigma_J"]
tb = lambda v: sum(v) / len(v)
print(f"{len(K)} khoá · nhãn {q['ket_luan']} · σ_J {sig:.3e} · nhiễu của một chênh √2σ {math.sqrt(2) * sig:.3e} · ngưỡng một khoá 2√2σ {2 * math.sqrt(2) * sig:.3e} · ngưỡng trung bình 999 khoá {2 * math.sqrt(2) * sig / math.sqrt(999):.3e} · VRAM {q['vram_GiB']:.2f} GiB")
print("J_OFF:", " ".join(f"{r['J_OFF']:.4f}" for r in K), "· trung bình", f"{tb([r['J_OFF'] for r in K]):.4f}")
print("lượt có gradient lệch lượt thường:", max(r["J_grad_lech"] for r in K), "· nguồn thay thế", sum(r["nguon_thay"] for r in K), "· hàng bỏ", sum(r["hang_bo"] for r in K), "· gradient bằng 0:", f"{max(r['g'][1] for r in K):.2%}")
print("m tổng chú ý ảnh, phân vị 0/25/50/75/100 (trung vị theo khoá):", " ".join(f"{sorted(r['m_q'][i] for r in K)[len(K) // 2]:.4f}" for i in range(5)), "· TV của P so trung bình", " ".join(f"{r['P_tv']:.3f}" for r in K))
for ten in K[0]["sai_phan"]:
    print(ten)
    for lam in ("0.0125", "0.025", "0.05"):
        o = [r["sai_phan"][ten][lam] for r in K]
        d, b = [x["OWN_COMMON"] for x in o], [x["bac_mot"] for x in o]
        print(f"  λ={lam}: chênh đo trung bình {tb(d):+.2e}, trung vị |chênh| {sorted(map(abs, d))[len(d) // 2]:.2e} · bậc một trung bình {tb(b):+.2e}, lớn nhất |.| {max(map(abs, b)):.2e} · cùng dấu {sum((x > 0) == (y > 0) for x, y in zip(d, b))}/{len(d)} · "
              f"căn trung bình bình phương phần dư {math.sqrt(tb([(x - y) ** 2 for x, y in zip(d, b)])):.2e} · số khoá |chênh| > 2√2σ: {sum(abs(x) > 2 * math.sqrt(2) * sig for x in d)} · OWN−OFF trung bình {tb([x['OWN_OFF'] for x in o]):+.2e}")
g = {a: tb([r["giay"][a] for r in K]) for a in K[0]["giay"]}
print("giây/khoá (nhỏ nhất mỗi khoá, trung bình):", {a: round(b, 2) for a, b in g.items()}, f"· B2 {999 * g['grad'] / 3600:.2f} h · B3 hai nhánh {999 * 2 * g['forward_moc'] / 3600:.2f} h")
