# -*- coding: utf-8 -*-
"""Z1 · bộ đếm §5 và quy tắc đọc kết quả. Chỉ thư viện chuẩn; không gọi mô hình, không đọc câu chuẩn."""
import random
from z1_data import Stop, in_box

ARMS = ("VIS", "XY", "SHUFFLE")
LOP = ("g", "d", "pair", "dao", "ngoai", "doi_cau", "doi_loai")


def one(tg, td, pg, pd, G, D, loai):
    """Một khoá, một nhánh. tg/td: câu ép G/D; pg/pd: điểm bộ trỏ trong hệ toạ độ của hộp, None nếu không có toạ độ."""
    g, d = int(in_box(pg, G)), int(in_box(pd, D))
    if tg == td and g and d:
        raise Stop("HAI CÂU GIỐNG HỆT mà pair=1: hộp chồng nhau hoặc điểm sai")
    ngoai = lambda p: int(not in_box(p, G) and not in_box(p, D))
    return dict(g=g, d=d, pair=g * d, dao=int(in_box(pg, D) and in_box(pd, G)), ngoai=int(ngoai(pg) and ngoai(pd)), doi_cau=int(tg != td),
                doi_loai=int(loai(tg) != loai(td)), rong=int(not tg) + int(not td), khong_diem=int(pg is None) + int(pd is None))


def table(L, gen, base, pts, box, loai):
    """gen[(nhánh, khoá, 'G'|'D')] = câu; base[khoá] = câu nền; pts[(khoá, câu)] = điểm hoặc None (đã gọi mà không có toạ độ).
    Câu rỗng tính 0 và không cần gọi bộ trỏ. Thiếu bất kỳ mục nào ⇒ INCOMPLETE."""
    thieu = [(a, k, h) for a in ARMS for k in L for h in "GD" if (a, k, h) not in gen] + [("BASE", k, "") for k in L if k not in base]
    if thieu:
        raise Stop(f"INCOMPLETE: thiếu {len(thieu)} câu, ví dụ {thieu[0]}")
    cau = lambda a, k, h: base[k] if a == "BASE" else gen[a, k, h]
    can = {(k, cau(a, k, h)) for a in ("BASE",) + ARMS for k in L for h in "GD" if cau(a, k, h)}
    chua = sorted(can - set(pts))
    if chua:
        raise Stop(f"INCOMPLETE: {len(chua)} cặp (ảnh, câu) chưa có điểm, ví dụ khoá {chua[0][0]}")
    p = lambda k, s: pts[k, s] if s else None
    return {a: {k: one(cau(a, k, "G"), cau(a, k, "D"), p(k, cau(a, k, "G")), p(k, cau(a, k, "D")), *box[k], loai) for k in sorted(L)}
            for a in ("BASE",) + ARMS}


def rate(t, ks, f="pair"):
    return 100 * sum(t[k][f] for k in ks) / len(ks)


def quant(v, q):
    v = sorted(v)
    i = q * (len(v) - 1)
    a = int(i)
    return v[a] + (v[min(a + 1, len(v) - 1)] - v[a]) * (i - a)


def boot(ta, tb, ks, pkg, B=10000, seed=2712, f="pair"):
    """KTC95 của chênh lệch, rút package có hoàn lại, cộng toàn bộ bước trong cụm rồi chia tổng số bước của lần rút."""
    cum = {}
    for k in sorted(ks):
        c = cum.setdefault(pkg[k], [0, 0])
        c[0] += ta[k][f] - tb[k][f]
        c[1] += 1
    c = [cum[p] for p in sorted(cum)]
    rng, v = random.Random(seed), []
    for _ in range(B):
        r = rng.choices(c, k=len(c))
        v.append(100 * sum(a for a, _ in r) / sum(b for _, b in r))
    return 100 * sum(a for a, _ in c) / sum(b for _, b in c), quant(v, .025), quant(v, .975), len(c)


def verdict(vis, xy, shuf, lo):
    """Quy tắc sàng của §5, đọc trên toàn bộ L."""
    thua = [n for n, v in (("XY", xy), ("SHUFFLE", shuf)) if vis <= v]
    if thua:
        return "NO_VISUAL_EVIDENCE", "chưa vượt " + ", ".join(thua)
    return ("REVIEW_PLANNER", "cận dưới VIS−XY > 0 và VIS > SHUFFLE") if lo > 0 else ("INCONCLUSIVE", "điểm tăng nhưng KTC của VIS−XY phủ 0")


def report(t, groups, pkg, B=10000):
    """groups: {tên: khoá}; nhóm 'L' bắt buộc và là nhóm quyết định."""
    out = {}
    for n, ks in groups.items():
        if not ks:
            continue
        o = dict(n=len(ks), nhanh={a: {f: round(rate(t[a], ks, f), 2) for f in LOP} for a in t},
                 dem={a: {f: sum(t[a][k][f] for k in ks) for f in LOP + ("rong", "khong_diem")} for a in t})
        for b in ("XY", "SHUFFLE"):
            o[f"VIS-{b}"] = [round(v, 2) for v in boot(t["VIS"], t[b], ks, pkg, B)]
            o[f"VIS-{b} được/mất"] = [sum(t["VIS"][k]["pair"] > t[b][k]["pair"] for k in ks), sum(t["VIS"][k]["pair"] < t[b][k]["pair"] for k in ks)]
        out[n] = o
    L = groups["L"]
    lo = boot(t["VIS"], t["XY"], L, pkg, B)[1]
    out["doc_ket_qua"] = verdict(rate(t["VIS"], L), rate(t["XY"], L), rate(t["SHUFFLE"], L), lo)
    return out
