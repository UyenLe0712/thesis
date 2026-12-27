# -*- coding: utf-8 -*-
"""RW1 · B3: bảng cận trên, hao hụt cặp, cảnh báo. Điểm đã lưu chỉ nối SAU khi trace đã đóng."""
import json
from pathlib import Path
from rw1_data import OPEN, SCORE, TOUCH, HASH, Stop, audit, check_sent, exec_of, folds, key, load_all, load_terms, pair_text, words
from rw1_window import LN53
from rw1_probe import load_trace

TOL = 1e-6                                                          # giữ ca đúng ngưỡng
HANG = ["Tất cả khoá có đầu ra hợp lệ", "Có mở đầu đủ điều kiện chữ", "Có ít nhất một vị trí đúng cửa sổ",
        "Có argmax nền và ≥2 ứng viên trong C", "Đạt biên theo hạng 1/2 toàn từ vựng và điều kiện trên",
        "Đạt biên với đối thủ trong C và điều kiện trên"]


def in_margin(gap, bound=LN53):
    return gap <= bound + TOL


def levels(r):
    """Sáu điều kiện của một bước, theo bước riêng biệt (chỉ cần một vị trí)."""
    w = words(r["text"])
    f = [bool(r["ids"]) and len(r["pos"]) == len(r["ids"]), len(w) >= 2 and w[0] in OPEN, False, False, False, False]
    for p in r["pos"]:
        if not p["C"]:
            continue
        f[2] = True
        if p["argmax"] in p["C"] and len(p["C"]) >= 2:
            f[3] = True
            s = dict(map(tuple, p["top"]))
            f[4] |= in_margin(p["s1"] - p["s2"])
            f[5] |= in_margin(p["s1"] - max(s[v] for v in p["C"] if v != p["argmax"]))
    return f


def summarize(trace, truth, stage_text=None):
    """truth: {khoá: dict(loai, exec (None nếu không chạm), cache, package, w, h, box, box_neg)}."""
    trace = Path(trace)
    man = json.loads((trace / "manifest.json").read_text(encoding="utf-8"))
    G, TE = load_trace(trace / "trace_greedy.jsonl", "greedy"), load_trace(trace / "trace_teacher.jsonl", "teacher")
    for n, t, ks in (("greedy", G, man["khoa"]), ("teacher", TE, man["khoa_teacher"])):
        ks = {tuple(k) for k in ks}
        if set(t) != ks:
            raise Stop(f"TRACE THIẾU/THỪA ({n}): có {len(t)}, cần {len(ks)}")
    canh, dung = [], []
    lech = [k for k, r in G.items() if r["text"] != truth[k]["cache"]]
    if lech:
        canh.append("INVALID_BASELINE")
    du = set(G) == set(truth)
    if not du:
        canh.append("PARTIAL: không đủ mọi khoá, không kết luận về U")
    nhom = {"Tổng": lambda t: True, "Chạm đạt": lambda t: t["exec"] == 1, "Chạm sai": lambda t: t["exec"] == 0,
            "Không chạm": lambda t: t["loai"] not in TOUCH, "Back": lambda t: t["loai"] == "navigate_back"}
    L = {k: levels(r) for k, r in G.items()}
    bang = []
    for i, ten in enumerate(HANG):
        ks = [k for k in G if L[k][i]]
        bang.append([ten] + [sum(f(truth[k]) for k in ks) for f in nhom.values()] + [len({truth[k]["package"] for k in ks})])
    hong = sorted(k for k, r in G.items() if r.get("hong") is not None)
    if hong:
        canh.append(f"BASE_NUMERIC_ERROR: {len(hong)} bước logit nền hỏng, RW1 trả nền nên không tính vào U")
    n_cham = sum(t["loai"] in TOUCH for t in truth.values())
    U = bang[-1][3]
    # cặp G/D
    from rw1_core import region
    grid, tch, grd, bien = set(), set(), set(), set()
    for k, r in TE.items():
        t, g = truth[k], G[k]
        a, b = (region(t[x], t["w"], t["h"], g["grid"]) > 0 for x in ("box", "box_neg"))
        if (a & b).any():
            continue
        grid.add(k)
        C = r["pos"]["C"]
        if r["id_g"] in C and r["id_d"] in C:
            tch.add(k)
        n = len(r["prefix"])
        if g["ids"][:n] == r["prefix"] and n < len(g["pos"]) and {r["id_g"], r["id_d"]} <= set(g["pos"][n]["C"]):
            grd.add(k)
            p = g["pos"][n]
            s = dict(map(tuple, p["top"]))
            if p["argmax"] in p["C"] and in_margin(p["s1"] - max(s[v] for v in p["C"] if v != p["argmax"])):
                bien.add(k)
    fo = folds(truth)
    f5 = lambda ks: [sum(fo[truth[k]["package"]] == i for k in ks) for i in range(5)]
    cap = [(n, len(ks), len({truth[k]["package"] for k in ks}), f5(ks)) for n, ks in
           (stage_text or []) + [("pair_token", set(TE)), ("pair_grid", grid), ("pair_teacher_top16", tch), ("pair_greedy_top16", grd),
                                 ("pair_greedy_top16 và đạt biên", bien)]]
    if du and not lech:
        if U == 0:
            canh.append("NO_REACHABLE_ERROR")
        if U < 7:
            canh.append("BELOW_1PP_CEILING")
    if man.get("terms") in (None, "BLOCKED_TERMS"):
        canh.append("BLOCKED_TERMS: số cặp là CHƯA ĐO")
        cap = [(n, "CHƯA ĐO", "CHƯA ĐO", None) for n, *_x in cap]
    else:
        if not tch:
            canh.append("NO_SWAP_SUPPORT")
        if not grd:
            canh.append("NO_MATCHED_GREEDY_PAIR")
    if not [c for c in canh if not c.startswith('BASE_NUMERIC_ERROR')]:
        canh.append("FEASIBLE_TO_REVIEW")
    return dict(bang=bang, cot=["Hàng"] + list(nhom) + ["Số package"], U=U, n_cham=n_cham, can_tren=100 * U / n_cham, canh_bao=canh,
                lech_cache=[list(k) for k in lech], hong=[list(k) for k in hong], cap=cap, dung_co_the_doi=bang[-1][2])


def real_truth(repo, terms_path=None):
    d = load_all(repo)
    tm, st = load_terms(terms_path)
    _, early = audit(d, tm, st)
    q0, tr = d["Q"][0], {}
    for k, r in d["T"].items():
        e = d["E"].get(k, {})
        if k in d["K"]:
            check_sent(q0[k], d["M"][k]["greedy"])
        tr[k] = dict(loai=r["action"]["action_type"], exec=exec_of(q0[k]) if k in d["K"] else None, cache=d["M"][k]["greedy"],
                     package=r["package"], w=r["w"], h=r["h"], box=e.get("box"), box_neg=e.get("box_neg"))
    st_t = None
    if early is not None:
        st_t = [("nhãn sớm (A2)", early), ("pair_text", {k for k in early if pair_text(d["T"][k], d["E"][k], tm)[0]})]
    return tr, st_t


def show(s):
    print(" | ".join(s["cot"]))
    for b in s["bang"]:
        print(" | ".join(map(str, b)))
    print(f"U = {s['U']} · cận trên {s['can_tren']:.2f} điểm trên {s['n_cham']} bước chạm · bước đúng có thể bị đổi {s['dung_co_the_doi']}")
    for c in s["cap"]:
        print("  cặp", *c)
    print("CẢNH BÁO:", "; ".join(s["canh_bao"]), "· lệch cache", len(s["lech_cache"]))
