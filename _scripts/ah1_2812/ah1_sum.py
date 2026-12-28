# -*- coding: utf-8 -*-
"""AH1 · chọn W ngoài fold, hoán vị, KTC và quy tắc đọc §5. Chỉ thư viện chuẩn, không gọi mô hình."""
import math, random
from ah1_data import NFOLD, Stop, sig


def tb(v):
    return math.fsum(v) / len(v)


def chon(Ms):
    """Trung bình theo bước rồi argmax từng hàng, hoà lấy chỉ số nhỏ nhất → danh sách nguồn theo đầu nhận."""
    R, S, W = len(Ms[0]), len(Ms[0][0]), []
    for r in range(R):
        c = [sum(col) for col in zip(*(M[r] for M in Ms))]
        W.append(c.index(max(c)))
    return W


def d_cua(M, W):
    return math.fsum(M[r][s] for r, s in enumerate(W))


def ngoai_fold(M, fold):
    """M[khoá], fold[khoá] → W từng fold chỉ từ bốn fold còn lại, kèm hash danh sách khoá đã dùng để chọn."""
    o = {}
    for f in range(NFOLD):
        ks = sorted(k for k in M if fold[k] != f)
        W = chon([M[k] for k in ks])
        o[f] = dict(W=W, n_chon=len(ks), hash_khoa_chon=sig(ks), d_trong_tap_chon=tb([d_cua(M[k], W) for k in ks]))
    return o


def hoan_vi(M, fold, Wf, H, n=100, seed=2812):
    """n trung bình ngoài fold khi hoán vị cột nguồn trong từng tầng (H đầu mỗi tầng), một hoán vị chung cho mọi hàng."""
    tong = [[] for _ in range(n)]
    for f in range(NFOLD):
        ks = [k for k in sorted(M) if fold[k] == f]
        R = len(Wf[f])
        cong = [[math.fsum(M[k][r][s] for k in ks) for s in range(2 * H)] for r in range(R)]
        for j in range(n):
            rng, p = random.Random(seed + 1000 * f + j), []
            for t in range(2):
                q = list(range(H))
                rng.shuffle(q)
                p += [t * H + v for v in q]
            tong[j].append(math.fsum(cong[r][p[s]] for r, s in enumerate(Wf[f])))
    return [math.fsum(v) / len(M) for v in tong]


def quant(v, q):
    v = sorted(v)
    i = q * (len(v) - 1)
    a = int(i)
    return v[a] + (v[min(a + 1, len(v) - 1)] - v[a]) * (i - a)


def ktc(X, ks, pkg, B=10000, seed=2812):
    """X {tên: {khoá: chênh}}; rút package có hoàn lại, cộng bước rồi chia tổng số bước được rút. Cùng lượt rút cho mọi đại lượng."""
    cum = {}
    for k in sorted(ks):
        cum.setdefault(pkg[k], []).append(k)
    c = [(len(v), *(math.fsum(X[t][k] for k in v) for t in X)) for _, v in sorted(cum.items())]
    rng, o = random.Random(seed), [[] for _ in X]
    for _ in range(B):
        cot = list(zip(*rng.choices(c, k=len(c))))
        n = sum(cot[0])
        for i, v in enumerate(o):
            v.append(sum(cot[i + 1]) / n)
    return {t: (quant(v, .025), quant(v, .975)) for t, v in zip(X, o)}, len(c)


def nhom(X, ks, pkg, B):
    kt, npk = ktc(X, ks, pkg, B)
    o = dict(n=len(ks), package=npk)
    for t in X:
        v = [X[t][k] for k in ks]
        o[t] = dict(tb=tb(v), ktc=kt[t], trung_vi=quant(v, .5), tang=sum(a > 0 for a in v), giam=sum(a < 0 for a in v), bang=sum(a == 0 for a in v))
    return o


def doc(ghep, nen, d, lo_ghep, lo_nen, p95, bo_fold, nhieu):
    """Quy tắc §5 → (nhãn, lý do). nhieu: ngưỡng nhiễu số của một trung bình chênh. Thứ tự: âm rõ → lẫn nhiễu → điều kiện phụ."""
    v = (("Δghép", ghep), ("Δnền", nen))
    am = [n for n, x in v if x < -nhieu]
    if am:
        return "NO_PILOT_SIGNAL", ["không dương: " + ", ".join(am)]
    lan = [n for n, x in v if not x > nhieu]
    if lan:
        return "NUMERICALLY_UNRESOLVED", ["không tách khỏi nhiễu số: " + ", ".join(lan)]
    ly = [t for t, x in (("tín hiệu dựa vào một fold", min(bo_fold) <= 0), ("trái dấu với bậc một", d <= 0), ("không vượt phân vị 95% của hoán vị", d <= p95),
                         ("KTC Δghép phủ 0", lo_ghep <= 0), ("KTC Δnền phủ 0", lo_nen <= 0)) if x]
    return ("INCONCLUSIVE", ly) if ly else ("REVIEW_ONLY", ["mọi quy ước ưu tiên thảo luận đều đạt; không phải kiểm định xác nhận"])


def tong_ket(B2, Wf, B3, task, lam, H, sigma, B=10000):
    ks = sorted(task["B"])
    for ten, o in (("B2", B2), ("B3", B3)):
        if set(o) != set(ks):
            raise Stop(f"INCOMPLETE: {ten} có {len(set(o) & set(ks))}/{len(ks)} khoá")
    M, fold, pkg = {k: B2[k]["M"] for k in ks}, task["fold"], task["pkg"]
    lai = ngoai_fold(M, fold)
    if any(lai[f]["W"] != Wf[f]["W"] or lai[f]["hash_khoa_chon"] != Wf[f]["hash_khoa_chon"] for f in lai):
        raise Stop("INVALID: W đã lưu không tái lập được từ B2")
    J = {k: B3[k]["J"] for k in ks}
    lech_off = max(abs(J[k]["OFF"] - B2[k]["J"]) for k in ks)
    if lech_off > 1e-2:
        raise Stop(f"INVALID: J_OFF của B3 lệch B2 {lech_off:.3g}")
    d = {k: d_cua(M[k], Wf[fold[k]]["W"]) for k in ks}
    X = {"Δghép": {k: J[k]["OWN"] - J[k]["COMMON_MATCHED"] for k in ks}, "Δnền": {k: J[k]["OWN"] - J[k]["OFF"] for k in ks},
         "Δchung": {k: J[k]["COMMON_MATCHED"] - J[k]["OFF"] for k in ks}, "Δdự đoán bậc một": {k: lam * d[k] for k in ks}}
    cham = [k for k in ks if k in task["touch"]]
    nh = {"cả tập B": ks, "chạm": cham, "không chạm": [k for k in ks if k not in task["touch"]], **{f"fold {f}": [k for k in ks if fold[k] == f] for f in range(NFOLD)}}
    o = dict(nhom={n: nhom(X, v, pkg, B) for n, v in nh.items() if v})
    hv, that = hoan_vi(M, fold, {f: Wf[f]["W"] for f in Wf}, H), tb(list(d.values()))
    bo = [tb([X["Δghép"][k] for k in ks if fold[k] != f]) for f in range(NFOLD)]
    a = o["nhom"]["cả tập B"]
    nhieu = 2 * math.sqrt(2) * sigma / math.sqrt(len(ks))
    dau = sum((X["Δghép"][k] > 0) == (d[k] > 0) for k in ks)
    o.update(d_ngoai_fold=that, d_trong_tap_chon=[Wf[f]["d_trong_tap_chon"] for f in range(NFOLD)], hoan_vi=dict(min=min(hv), tv=quant(hv, .5), p95=quant(hv, .95), max=max(hv), so_duoi=sum(v < that for v in hv)),
             bo_tung_fold=bo, nhieu=nhieu, sigma_J=sigma, cung_dau_bac_mot=dau, OWN_trung_COMMON=sum(B3[k]["khac"] < 1e-6 for k in ks),
             nguon_moi_fold={f: len(set(Wf[f]["W"])) for f in Wf}, token_noi_dung="CHƯA ĐO", lech_off=lech_off,
             doc_ket_qua=doc(a["Δghép"]["tb"], a["Δnền"]["tb"], that, a["Δghép"]["ktc"][0], a["Δnền"]["ktc"][0], quant(hv, .95), bo, nhieu))
    return o


def in_ra(o):
    g = lambda x: f"{x:+.3e}"
    for n, v in o["nhom"].items():
        print(f"{n:12} n={v['n']:<4} package={v['package']:<4}" + " · ".join(f"{t} {g(v[t]['tb'])} [{g(v[t]['ktc'][0])}; {g(v[t]['ktc'][1])}] {v[t]['tang']}/{v[t]['giam']}/{v[t]['bang']}" for t in ("Δghép", "Δnền", "Δchung")))
    h = o["hoan_vi"]
    print(f"d ngoài fold {g(o['d_ngoai_fold'])} · hoán vị: trung vị {g(h['tv'])}, p95 {g(h['p95'])}, thật lớn hơn {h['so_duoi']}/100 · d trong tập chọn (lạc quan) " + " ".join(g(x) for x in o["d_trong_tap_chon"]))
    print("Δghép khi bỏ từng fold: " + " ".join(g(x) for x in o["bo_tung_fold"]) + f" · ngưỡng nhiễu {o['nhieu']:.2e} · OWN trùng COMMON {o['OWN_trung_COMMON']} khoá · cùng dấu bậc một {o['cung_dau_bac_mot']}")
    print("ĐỌC:", o["doc_ket_qua"][0], "|", "; ".join(o["doc_ket_qua"][1]))
