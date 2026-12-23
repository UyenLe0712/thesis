# -*- coding: utf-8 -*-
"""Chấm câu đã sinh trên DEV-v3 theo mục 3.2 của ACTION AR+B 2×2 pha 0. Chỉ CPU, chỉ đọc tệp có sẵn.

Dùng cho ba nhánh cũ:      python -B cham_dev.py --repo REPO
Dùng lại cho nhánh mới:    python -B cham_dev.py --repo REPO --khong-cu \
      --nhanh ab23_matchb_101=DIR/dev_matchb.jsonl --nhanh ab23_arb_101=DIR/dev_arb.jsonl --so ab23_arb_101-ab23_matchb_101
Mỗi --nhanh là tên=tệp dự đoán đủ 2.223 khoá; tệp chấm chạm mặc định là <thư mục>/score/score_<tên tệp>_raw.jsonl.
Không đọc CONFIRM-v3, không đọc tập test. Mọi số ở đây là DEV nội bộ, không trích vào bài.
"""
import argparse, collections, hashlib, json, os, random, re, sys

sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_action_v1 as E

D = "runs/sa_spice_v3"
SHA = {"train": "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
       "dev": "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"}
DEM = {"train": (1000, 1000, 369), "dev": (2223, 600, 275)}
LOG = {"train": dict(click=616, long_press=6, scroll=135, input_text=49, open_app=85, navigate_back=39, wait=70, navigate_home=0),
       "dev": dict(click=1328, long_press=10, scroll=290, input_text=143, open_app=170, navigate_back=109, wait=172, navigate_home=1)}
CU = {"sftcont": ("dev/a/dev_sftcont.jsonl", 62.93, 70.33), "match_ck400": ("dev/match/dev_match_ck400.jsonl", 64.65, 71.90),
      "sa_ck400": ("dev/b/dev_sa_ck400.jsonl", 64.28, 71.52)}
SO_CU = [("match_ck400", "sftcont"), ("sa_ck400", "sftcont"), ("sa_ck400", "match_ck400")]
CHAM = ("click", "long_press")
NAM = ("click", "scroll", "input_text", "open_app", "navigate_back")
BACK = "navigate_back"
SEED, B = 20261223, 10000
NHAN = "[DEV nội bộ, không trích vào bài]"


class BiChan(Exception):
    """Đầu vào thiếu, sai hash, trùng hoặc lệch khoá: phạm vi bị chặn, không lọc bỏ để đủ số."""


def doc(p):
    if not os.path.exists(p):
        raise BiChan(f"thiếu tệp {p}")
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def khoa(r):
    return r["episode_id"], r["step_id"]


def tu_dien(rows, ten):
    n = collections.Counter(map(khoa, rows))
    tr = [k for k, v in n.items() if v > 1]
    if tr:
        raise BiChan(f"{ten}: {len(tr)} khoá trùng, ví dụ {tr[:3]}")
    return {khoa(r): r for r in rows}


def nap_split(repo, ten):
    p = os.path.join(repo, D, "split", f"{ten}_v3.jsonl")
    if not os.path.exists(p):
        raise BiChan(f"thiếu tệp {p}")
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if h != SHA[ten]:
        raise BiChan(f"{ten}_v3 sai SHA-256: {h}")
    rows = doc(p); tu_dien(rows, ten)
    d = (len(rows), len({r["episode_id"] for r in rows}), len({r["package"] for r in rows}))
    c = collections.Counter(r["action"]["action_type"] for r in rows)
    if d != DEM[ten] or {m: c[m] for m in E.MA} != LOG[ten] or sum(c.values()) != len(rows):
        raise BiChan(f"{ten}_v3 lệch số đếm: {d} {dict(c)}")
    return rows, {"tệp": f"{D}/split/{ten}_v3.jsonl", "sha256": h, "bước/episode/package": d, "loại": {m: c[m] for m in E.MA}}


def nap_du_doan(p, S, ten):
    P = tu_dien(doc(p), ten)
    if set(P) != set(S):
        raise BiChan(f"{ten}: thiếu {len(set(S) - set(P))} khoá, thừa {len(set(P) - set(S))} khoá")
    lech = collections.Counter()
    for k, r in P.items():
        s = S[k]
        lech["gold"] += r["gold"] != s["target_instruction"]
        lech["gold (sau strip)"] += r["gold"].strip() != s["target_instruction"].strip()
        lech["action_type"] += r["action_type"] != s["action"]["action_type"]
        lech["package"] += r["package"] != s["package"]
    if lech["gold (sau strip)"] or lech["action_type"] or lech["package"]:
        raise BiChan(f"{ten}: lệch split {dict(lech)}")
    return P, dict(lech)


def nap_cham(p, S, P, ten):
    R = tu_dien(doc(p), f"raw {ten}")
    can = {k for k, s in S.items() if s["action"]["action_type"] in CHAM}
    if set(R) != can:
        raise BiChan(f"raw {ten}: thiếu {len(can - set(R))} khoá chạm, thừa {len(set(R) - can)}")
    lech = sum((r["sent"] or "").strip() != (P[k]["pred"] or "").strip() for k, r in R.items() if "sent" in r)
    if lech:
        raise BiChan(f"raw {ten}: {lech} câu `sent` khác `pred`")
    return R


def nap_hop(repo, S):
    """Hộp pixel, chỉ giữ khoá DEV."""
    can = {k for k, s in S.items() if s["action"]["action_type"] in CHAM}
    H = [r for r in doc(os.path.join(repo, "harness/dg1_cache/train_ac/descriptors.jsonl")) if khoa(r) in can]
    return {k: r.get("box") for k, r in tu_dien(H, "descriptors (khoá DEV)").items()}


# ---------------------------------------------------------------- đếm
def f1(tp, fp, fn):
    return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None


def bang_loai(log, du):
    """Ma trận 8×9 và P/R/F1 từng lớp; FP tính trên mọi bước. Unknown là FN của lớp thật."""
    M = collections.Counter(zip(log, du)); cot = E.MA + (E.UNKNOWN,)
    lop = {}
    for m in E.MA:
        tp = M[m, m]; fp = sum(M[a, m] for a in E.MA) - tp; n = sum(M[m, c] for c in cot)
        lop[m] = dict(n=n, tp=tp, fp=fp, fn=n - tp, p=tp / (tp + fp) if tp + fp else None, r=tp / n if n else None, f1=f1(tp, fp, n - tp))
    tb = lambda ms: sum(lop[m]["f1"] or 0.0 for m in ms) / len(ms)
    return {"ma_tran": {a: [M[a, c] for c in cot] for a in E.MA}, "lop": lop, "macro8": tb(E.MA), "macro5": tb(NAM)}


def bang_back(log, la_back):
    tp = sum(a == BACK and b for a, b in zip(log, la_back)); fp = sum(a != BACK and b for a, b in zip(log, la_back))
    n = sum(a == BACK for a in log); am = len(log) - n
    return dict(tp=tp, fp=fp, fn=n - tp, tn=am - fp, p=tp / (tp + fp) if tp + fp else None, r=tp / n if n else None,
                f1=f1(tp, fp, n - tp), fp_1000=1000 * fp / am if am else None,
                fp_theo_log={m: sum(a == m and b for a, b in zip(log, la_back)) for m in E.MA if m != BACK})


def trong_hop(xy, box):
    return bool(xy) and bool(box) and box[0] <= xy[0] <= box[2] and box[1] <= xy[1] <= box[3]


def cham_nhanh(ten, ks, S, cau, canon, R=None, H=None, cut=None):
    """Chấm một nguồn câu (mô hình, câu chuẩn hay câu đối chứng)."""
    log = [S[k]["action"]["action_type"] for k in ks]
    K = [E.phan_loai(cau[k]) for k in ks]
    du = [x["ma"] for x in K]
    o = bang_loai(log, du)
    o["ten"], o["log"], o["K"], o["cau"] = ten, log, K, [cau[k] for k in ks]
    o["dem"] = dict(unknown=du.count(E.UNKNOWN), multi=sum("multi" in x["co"] for x in K), back_ui=sum("back_ui" in x["co"] for x in K),
                    mo_ho=sum("mo_ho" in x["co"] for x in K), trong=sum(not (cau[k] or "").strip() for k in ks),
                    cut96=sum(cut[k] for k in ks) if cut else None)
    o["back"] = bang_back(log, [d == BACK for d in du])
    o["back_nhay"] = bang_back(log, [d == BACK or "back_ui" in x["co"] for d, x in zip(du, K)])
    o["back_cu"] = bang_back(log, [canon(cau[k], strict_back=True) == BACK for k in ks])
    if R is not None:
        ct = [k for k in ks if k in R]; vt = {k: i for i, k in enumerate(ks)}
        ga = np.array([trong_hop(R[k].get("pred_xy"), H.get(k)) and bool((cau[k] or "").strip()) for k in ct])
        cu = ga & np.array([bool(R[k].get("action_ok")) and bool(R[k].get("toggle_ok")) for k in ct])
        vo = np.array([bool(R[k].get("executable")) for k in ct])
        moi = ga & np.array([du[vt[k]] == log[vt[k]] and not E.trai_trang_thai(cau[k], S[k]["target_instruction"]) for k in ct])
        o["cham"] = dict(ks=ct, ga=ga, box=cu, vor=vo, logv1=moi, thieu_hop=sum(not H.get(k) for k in ct),
                         thieu_diem=sum(not R[k].get("pred_xy") for k in ct), trong=sum(not (cau[k] or "").strip() for k in ct),
                         len_1=int((moi & ~cu).sum()), xuong_0=int((cu & ~moi).sum()))
    return o


# ---------------------------------------------------------------- bootstrap ghép cặp theo package của split
def so_cap(x, y, ks, S, W, cum):
    """Chênh x − y. W: ma trận số lần mỗi package được rút (B × số package), dùng chung cho mọi phép so."""
    ci = {p: i for i, p in enumerate(cum)}
    c_all = np.array([ci[S[k]["package"]] for k in ks])
    gop = lambda v, c: np.bincount(c, weights=np.asarray(v, float), minlength=len(cum))
    def back(o):
        b = np.array([k["ma"] == BACK for k in o["K"]]); a = np.array([l == BACK for l in o["log"]])
        return [gop(v, c_all) for v in (b & a, b & ~a, ~b & a, ~a)]
    def ti(t, m):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(m > 0, 100 * t / np.where(m > 0, m, 1), np.nan)
    def do(o, w):
        tp, fp, fn, am = (w @ v for v in o["_b"])
        r = {"Back P": ti(tp, tp + fp), "Back R": ti(tp, tp + fn), "Back F1": ti(2 * tp, 2 * tp + fp + fn), "Back FP/1.000 bước âm": 10 * ti(fp, am)}
        if "cham" in o:
            for t, m in (("GA", "ga"), ("Exec-Box cũ", "box"), ("Exec-Voronoi cũ", "vor")):
                r[t] = ti(w @ o["_c"][m], w @ o["_c"]["n"])
        return r
    for o in (x, y):
        o["_b"] = back(o)
        if "cham" in o:
            c = np.array([ci[S[k]["package"]] for k in o["cham"]["ks"]])
            o["_c"] = {m: gop(o["cham"][m], c) for m in ("ga", "box", "vor")}; o["_c"]["n"] = gop(np.ones(len(c)), c)
    mot = np.ones((1, len(cum)))
    px, py, bx, by = do(x, mot), do(y, mot), do(x, W), do(y, W)
    kq = {}
    for t in px:
        if t not in py:
            continue
        d = bx[t] - by[t]; ok = d[~np.isnan(d)]
        kq[t] = dict(x=float(px[t][0]), y=float(py[t][0]), chenh=float(px[t][0] - py[t][0]),
                     ktc=[float(v) for v in np.percentile(ok, [2.5, 97.5])] if len(ok) else None, khong_xac_dinh=int(np.isnan(d).sum()))
    return kq


def rut_cum(S, b=B, seed=SEED):
    cum = sorted({s["package"] for s in S.values()})
    rng = np.random.default_rng(seed); n = len(cum)
    return cum, np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(b)]).astype(float)


# ---------------------------------------------------------------- mẫu để phân xử
def che(s):
    s = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[email]", s or "")
    s = re.sub(r"(?:https?://|www\.)\S+", "[url]", s)
    return re.sub(r"\+?\d(?:[ ()-]?\d){6,}", "[số]", s)


def rut_mau(NH, ks, S, moi=5):
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!")
    G = collections.OrderedDict((t, []) for t in ("Back bỏ sót", "Back báo thừa", "back_ui", "Wait lặp lịch sử", "Open App nhầm click",
                                                  "chạm–nhập", "hai cách chấm Box bất đồng", "đồng thuận"))
    for o in NH:
        bx = {}
        if "cham" in o:
            c = o["cham"]; bx = {k: (int(c["box"][i]), int(c["logv1"][i])) for i, k in enumerate(c["ks"])}
        for i, k in enumerate(ks):
            a, x, y = o["log"][i], o["K"][i], o["cau"][i]; m = x["ma"]; ls = S[k].get("history") or []
            it = (o["ten"], k, S[k]["target_instruction"], y, a, m, x["quy_tac"], x["co"], bx.get(k))
            if a == BACK and m != BACK: G["Back bỏ sót"].append(it)
            if a != BACK and m == BACK: G["Back báo thừa"].append(it)
            if "back_ui" in x["co"]: G["back_ui"].append(it)
            if a == "wait" and ls and ch(y) and ch(y) == ch(ls[-1]): G["Wait lặp lịch sử"].append(it)
            if a == "open_app" and m == "click": G["Open App nhầm click"].append(it)
            if (a in CHAM and m == "input_text") or (a == "input_text" and m in CHAM): G["chạm–nhập"].append(it)
            if k in bx and bx[k][0] != bx[k][1]: G["hai cách chấm Box bất đồng"].append(it)
            if a == m and not x["co"] and (k not in bx or bx[k] == (1, 1)): G["đồng thuận"].append(it)
    out = collections.OrderedDict()
    for t, v in G.items():
        v = sorted(v, key=lambda z: (z[1], z[0]))
        out[t] = (len(v), random.Random(f"{SEED}|{t}").sample(v, min(moi, len(v))))
    return out


# ---------------------------------------------------------------- in markdown
pt = lambda x, n=2: "NA" if x is None or x != x else f"{100 * x:.{n}f}".replace(".", ",")
so = lambda x, n=2, dau=False: "NA" if x is None or x != x else (f"{x:+.{n}f}" if dau else f"{x:.{n}f}").replace(".", ",")
def bang(dau, hang):
    e = lambda c: str(c).replace("|", "\\|").replace("\n", " ")
    return ["| " + " | ".join(map(e, dau)) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(map(e, h)) + " |" for h in hang] + [""]


def chay(repo, nhanh, cap):
    """nhanh: {tên: (tệp dự đoán, tệp raw hoặc None, (voronoi, box) lịch sử hoặc None)}. Trả (dòng markdown, kiểm, thông tin)."""
    sys.path.insert(0, os.path.join(repo, "harness"))
    from metric_exec import canon_action
    rows, tt = nap_split(repo, "dev"); S = tu_dien(rows, "dev"); ks = sorted(S)
    L, kiem, chan = [], [], []
    H = nap_hop(repo, S)
    NH, dau_vao = [], []
    vang = {k: S[k]["target_instruction"] for k in ks}
    NH.append(cham_nhanh("câu chuẩn", ks, S, vang, canon_action))
    for t, (p, raw, ls) in nhanh.items():
        try:
            P, lech = nap_du_doan(p, S, t)
            R = nap_cham(raw, S, P, t) if raw else None
        except (BiChan, KeyError) as e:
            chan.append(f"{t}: {e!r}"); continue
        o = cham_nhanh(t, ks, S, {k: P[k]["pred"] for k in ks}, canon_action, R, H, {k: int(P[k].get("cut96") or 0) for k in ks})
        NH.append(o); c = o.get("cham")
        dau_vao.append([t, len(P), sum(k not in (R or {}) for k in ks), lech["gold"], lech["action_type"], lech["package"], o["dem"]["trong"],
                        len(R) if R else "NA", c["trong"] if c else "NA", c["thieu_diem"] if c else "NA", c["thieu_hop"] if c else "NA",
                        hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], hashlib.sha256(open(raw, "rb").read()).hexdigest()[:16] if raw else "NA"])
        if ls:
            v, b = round(100 * float(c["vor"].mean()), 2), round(100 * float(c["box"].mean()), 2)
            kiem.append((f"{t}: Exec-Voronoi / Exec-Box lịch sử", f"{so(ls[0])} / {so(ls[1])}", f"{so(v)} / {so(b)}", (v, b) == ls))
    L += ["#### Tệp dự đoán và tệp chấm chạm", ""]
    L += bang(["nhánh", "số khoá", "bước không chạm", "gold lệch", "loại lệch", "package lệch", "câu trống", "khoá chạm", "chạm: câu trống", "chạm: thiếu điểm",
               "chạm: thiếu hộp", "sha256 dự đoán (16 ký tự)", "sha256 raw (16 ký tự)"], dau_vao)
    for x in chan:
        L += [f"- **BLOCKED** {x}"]
    # 1. phân loại
    L += [f"#### 1. Phân loại thao tác trên 2.223 bước, bộ chấm {E.VERSION} {NHAN}", ""]
    L += bang(["nguồn câu", "Macro-F1 (8 lớp)", "trung bình F1 5 lớp", "unknown", "multi", "back_ui", "mơ hồ", "câu trống", "cut96"],
              [[o["ten"], pt(o["macro8"]), pt(o["macro5"]), *(o["dem"][c] if o["dem"][c] is not None else "NA" for c in ("unknown", "multi", "back_ui", "mo_ho", "trong", "cut96"))] for o in NH])
    L += ["Macro-F1 gồm cả `navigate_home` (1 bước) và `long_press` (10 bước) nên rất dao động; lớp không có dự đoán đúng nào thì F1 = 0.", ""]
    for o in NH:
        L += [f"**{o['ten']}**: ma trận nhầm lẫn (hàng: log, cột: dự đoán) và P / R / F1 (%)", ""]
        L += bang(["log", *E.MA, "unknown", "n", "FP", "P", "R", "F1"],
                  [[m, *o["ma_tran"][m], o["lop"][m]["n"], o["lop"][m]["fp"], pt(o["lop"][m]["p"]), pt(o["lop"][m]["r"]), pt(o["lop"][m]["f1"])] for m in E.MA])
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!")
    wt = [k for k in ks if S[k]["action"]["action_type"] == "wait"]
    tt["wait"] = dict(n=len(wt), nhan_ra=NH[0]["lop"]["wait"]["tp"], lap=sum(bool(S[k].get("history")) and ch(vang[k]) == ch(S[k]["history"][-1]) for k in wt))
    # 2. Back
    L += [f"#### 2. Bảng Back, mẫu số 109 bước Back và 2.114 bước khác {NHAN}", ""]
    hb = lambda o, t, b: [o["ten"], t, b["tp"], b["fp"], b["fn"], b["tn"], pt(b["p"]), pt(b["r"]), pt(b["f1"]), so(b["fp_1000"])]
    L += bang(["nguồn câu", "cách chấm", "TP", "FP", "FN", "TN", "P", "R", "F1", "FP/1.000 bước âm"],
              [h for o in NH for h in (hb(o, "eval-action-v1 (chính)", o["back"]), hb(o, "độ nhạy: back_ui tính là Back", o["back_nhay"]),
                                       hb(o, "bộ cũ canon_action, strict_back=True", o["back_cu"]))])
    L += ["FP của Back tách theo mã log (bộ chấm chính):", ""]
    kb = [m for m in E.MA if m != BACK]
    L += bang(["nguồn câu", *kb], [[o["ten"], *(o["back"]["fp_theo_log"][m] for m in kb)] for o in NH])
    d = all(b["tp"] + b["fn"] == 109 and b["tn"] + b["fp"] == 2114 for o in NH for b in (o["back"], o["back_nhay"], o["back_cu"]))
    kiem.append(("Back: TP+FN / TN+FP mọi hàng", "109 / 2.114", "đúng mọi hàng" if d else "lệch", d))
    # 3. đối chứng
    DC = [cham_nhanh(t, ks, S, c, canon_action) for t, c in (
        ("luôn `Tap Cancel.`", {k: "Tap Cancel." for k in ks}), ("luôn `Go back.`", {k: "Go back." for k in ks}),
        ("lặp câu cuối history", {k: (S[k].get("history") or [""])[-1] for k in ks}), ("luôn `xyz ???`", {k: "xyz ???" for k in ks}))]
    L += [f"#### 3. Câu đối chứng trên cùng DEV {NHAN}", ""]
    L += bang(["câu", "Back TP", "Back FP", "Back FN", "Back F1", "recall Wait", "recall Open App", "tỷ lệ unknown", "câu trống"],
              [[o["ten"], o["back"]["tp"], o["back"]["fp"], o["back"]["fn"], pt(o["back"]["f1"]), pt(o["lop"]["wait"]["r"]), pt(o["lop"]["open_app"]["r"]),
                pt(o["dem"]["unknown"] / len(ks)), o["dem"]["trong"]] for o in DC + NH])
    g, t = DC[1]["back"], DC[0]["back"]
    kiem.append(("luôn Go back: TP / FP / FN", "109 / 2.114 / 0", f"{g['tp']} / {g['fp']} / {g['fn']}", (g["tp"], g["fp"], g["fn"]) == (109, 2114, 0)))
    kiem.append(("luôn Tap Cancel: Back TP / FP", "0 / 0", f"{t['tp']} / {t['fp']}", t["tp"] == t["fp"] == 0))
    # 4–5. bước chạm
    NC = [o for o in NH if "cham" in o]
    L += [f"#### 4–5. Bước chạm, mẫu số 1.338 {NHAN}", ""]
    tb = lambda v: so(100 * float(v.mean()))
    L += bang(["nhánh", "GA", "Exec-Box cũ", "Exec-Voronoi cũ", "Box-log-v1 (chẩn đoán)", "Box cũ 0 thành 1", "Box cũ 1 thành 0"],
              [[o["ten"], *(tb(o["cham"][m]) for m in ("ga", "box", "vor", "logv1")), o["cham"]["len_1"], o["cham"]["xuong_0"]] for o in NC])
    L += ["Box-log-v1 = điểm trong hộp, loại thao tác theo bộ chấm mới khớp mã log, không phát hiện bật/tắt trái với câu chuẩn. Chỉ để chẩn đoán, không dùng để chọn thước.", ""]
    # 6. so cặp
    cum, W = rut_cum(S); T = {o["ten"]: o for o in NH}
    L += [f"#### 6. So cặp, KTC 95% bootstrap ghép cặp theo {len(cum)} package của split, {B:,} lần, seed {SEED} {NHAN}".replace(",000 lần", ".000 lần"), ""]
    h = []
    for x, y in cap:
        if x in T and y in T:
            for m, v in so_cap(T[x], T[y], ks, S, W, cum).items():
                h.append([f"{x} − {y}", m, so(v["x"]), so(v["y"]), so(v["chenh"], dau=True),
                          f"[{so(v['ktc'][0], dau=True)}; {so(v['ktc'][1], dau=True)}]" if v["ktc"] else "NA", v["khong_xac_dinh"]])
        else:
            chan.append(f"phép so {x} − {y}: thiếu nhánh")
    L += bang(["phép so", "số đo (%, riêng FP là số bước)", "nhánh đầu", "nhánh sau", "chênh", "KTC 95%", "lượt không xác định"], h)
    L += ["Mỗi lượt rút lại đủ các hàng của từng package rồi tính lại từ tổng TP/FP/FN. Lượt không xác định: mẫu số bằng 0 ở một trong hai nhánh.", ""]
    # 7. mẫu
    L += [f"#### 7. Ca để phân xử, tối đa 5 ca mỗi nhóm, seed {SEED} {NHAN}", "",
          "Gộp ca của mọi nhánh mô hình rồi mới rút. Email, đường dẫn và dãy từ 7 chữ số đã che. Cột Box ghi Exec-Box cũ / Box-log-v1.", ""]
    for t, (n, v) in rut_mau([o for o in NH if o["ten"] != "câu chuẩn"], ks, S).items():
        L += [f"**{t}** (tổng {n} ca)", ""]
        L += bang(["nhánh", "ID", "câu chuẩn", "câu sinh", "log", "dự đoán", "quy tắc", "cờ", "Box"],
                  [[a, f"{k[0]}_{k[1]}", che(g_), che(y_), l_, m_, q_, ", ".join(c_) or "-", f"{b_[0]} / {b_[1]}" if b_ else "-"] for a, k, g_, y_, l_, m_, q_, c_, b_ in v]) if v else ["Không có ca nào.", ""]
    return L, kiem, chan, tt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--nhanh", action="append", default=[]); ap.add_argument("--so", action="append", default=[])
    ap.add_argument("--khong-cu", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args()
    raw = lambda p: os.path.join(os.path.dirname(p), "score", "score_" + os.path.basename(p)[:-6] + "_raw.jsonl")
    N = {} if a.khong_cu else {t: (os.path.join(a.repo, D, p), raw(os.path.join(a.repo, D, p)), (v, b)) for t, (p, v, b) in CU.items()}
    for x in a.nhanh:
        t, p = x.split("=", 1); N[t] = (p, raw(p) if os.path.exists(raw(p)) else None, None)
    ok, _ = E.selftest(); assert ok, "bộ chấm không qua selftest"
    L, kiem, chan, _ = chay(a.repo, N, ([] if a.khong_cu else SO_CU) + [tuple(s.split("-", 1)) for s in a.so])
    s = "\n".join(L + [f"- {'PASS' if d else 'FAIL'} {t}: đích {x}, thực tế {y}" for t, x, y, d in kiem] + [f"- BLOCKED {c}" for c in chan])
    open(a.out, "w", encoding="utf-8").write(s + "\n") if a.out else print(s)
    return 0 if all(k[3] for k in kiem) and not chan else 1


if __name__ == "__main__":
    raise SystemExit(main())
