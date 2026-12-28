# -*- coding: utf-8 -*-
"""Z1 · dữ liệu, ánh xạ ô, chia fold, audit §2. Chỉ thư viện chuẩn + rw1_data.py (chỉ đọc) trong REPO.

Cài lại độc lập với reference_z1.py: ô ảnh tính bằng số hữu tỉ và làm tròn, không quét từng ô.
"""
import hashlib, json, math, sys
from collections import Counter, OrderedDict
from fractions import Fraction
from pathlib import Path

TRACE = "runs/rw1/probe_v1/trace_greedy.jsonl"
SHA = dict(
    trace="52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5",
    T="87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f",
    A="0235c831dc2fcdaa47f00177bcbbbc673bda391a590d501a3f947cba993089a4",
    P="36c1a37ba6566913f01c0324521e9a05709ece03faf6f4437e7b39c169d54ff6",
    C="99a4a56e227247ebbc5044c91ecf522882f9b15c6027ae158c19a35f98ccf31c",
    J="01d8b715f85a0c5354b53ae47b70f246e5fe90103f1c26bd1d7187d8d59eaead",
    D="4b642ea32831bda89a48b160a28a90d13ba22bdff4ffaf967008e613e5c22121",
    L="5ecf9679c3cc90704cf6da68f1e880decd2f1ff86f44fade1d7e31b160ef02fd",
    S="79059be7814379509fc84132906583a9cbeb41b861dc5fed54d7e44b0af2f835",
    H="8a11592e6a3311673728843d00e729cce82806b8b0f466a96f763d8a03c50636")
WANT = OrderedDict(                                                    # tập: (bước, package, theo fold)
    T=(1000, 369, [174, 216, 233, 202, 175]), A=(617, 261, [105, 141, 136, 131, 104]), P=(610, 260, [104, 140, 134, 129, 103]),
    C=(366, 181, [60, 82, 85, 82, 57]), J=(338, 171, [54, 76, 80, 75, 53]), D=(199, 124, [31, 37, 55, 48, 28]),
    L=(142, 97, [23, 25, 40, 33, 21]), S=(108, 73, [22, 19, 26, 24, 17]), H=(59, 46, [9, 11, 16, 15, 8]))
TRAIN_N, HELD_N = [506, 470, 476, 481, 507], [23, 25, 40, 33, 21]
STOP_WORDS = ("the and for from with that this are you your button icon screen top bottom right left center corner menu tap click select "
              "press option page located").split()
SEED, NFOLD = 101, 5


class Stop(SystemExit):
    """Dừng có lý do."""


def rw1(repo):
    """Nạp rw1_data.py của REPO (chỉ đọc)."""
    p = str(Path(repo).resolve() / "_scripts/rw1_2712")
    if p not in sys.path:
        sys.path.insert(0, p)
    import rw1_data
    if Path(rw1_data.__file__).resolve().parent != Path(p):
        raise Stop(f"rw1_data.py nạp sai chỗ: {rw1_data.__file__}")
    return rw1_data


def outside(path, repo):
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


def sig(keys):
    return hashlib.sha256("".join(f"{i}:{j}\n" for i, j in sorted(keys)).encode("ascii")).hexdigest()


def fold_of(packages):
    """Sắp package theo SHA-256('101:<package>'), đánh số từ 0, lấy i mod 5."""
    o = sorted(set(packages), key=lambda p: hashlib.sha256(f"{SEED}:{p}".encode("utf-8")).hexdigest())
    return {p: i % NFOLD for i, p in enumerate(o)}


def box_ok(b, w, h):
    try:
        x1, y1, x2, y2 = (float(v) for v in b)
    except (TypeError, ValueError):
        return False
    return 0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h


def cells(grid, box, w, h):
    """Chỉ số ô phẳng j·(gw/2)+i của các ô GIAO phần trong của hộp, trên lưới sau gộp 2×2. Hộp hỏng ⇒ danh sách rỗng."""
    t, gh, gw = (int(v) for v in grid)
    if t != 1 or gh % 2 or gw % 2:
        raise Stop(f"LƯỚI SAI {grid}")
    if not box_ok(box, w, h):
        return []
    nx, ny = gw // 2, gh // 2
    x1, y1, x2, y2 = (Fraction(v) for v in box)
    i0, i1 = math.floor(x1 * nx / w), math.ceil(x2 * nx / w)
    j0, j1 = math.floor(y1 * ny / h), math.ceil(y2 * ny / h)
    return [j * nx + i for j in range(j0, j1) for i in range(i0, i1)]


def in_box(pt, b):
    """Điểm trong hộp thuần, tính cả đường biên."""
    return pt is not None and b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3]


def shuffle_perm(k, n):
    """Hoán vị SHUFFLE: chỉ số ô sắp theo SHA-256 của '101:episode:step:z'."""
    return sorted(range(n), key=lambda z: hashlib.sha256(f"{SEED}:{k[0]}:{k[1]}:{z}".encode("ascii")).hexdigest())


def load(repo, trace=None, trace_sha=SHA["trace"]):
    """Đọc TRAIN-v3, câu/điểm cũ, descriptor chạm TRAIN và trace RW1. Lệch hash, trùng hay thiếu khoá thì dừng."""
    d = rw1(repo)
    x = d.load_all(Path(repo))
    tr, h = d.read(trace or Path(repo) / TRACE, want=trace_sha)
    if set(tr) != set(x["T"]):
        raise Stop(f"MẤT TRACE hoặc thừa khoá: {len(set(x['T']) ^ set(tr))} khoá lệch")
    for k, r in tr.items():
        if r["mode"] != "greedy" or r["text"] != x["M"][k]["greedy"]:
            raise Stop(f"TRACE LỆCH câu đã lưu tại {k}")
    x.update(tr=tr, trace_sha=h, d=d)
    return x


def sets(x):
    """Chín tập của §2 và lý do loại (theo khoá)."""
    T, E, tr, d = x["T"], x["E"], x["tr"], x["d"]
    words = d.words
    G = {k: cells(tr[k]["grid"], e["box"], T[k]["w"], T[k]["h"]) for k, e in E.items()}
    N = {k: cells(tr[k]["grid"], e.get("box_neg"), T[k]["w"], T[k]["h"]) for k, e in E.items()}
    ly = {}
    A, P, C, J, D, L, S, H, hint = set(), set(), set(), set(), set(), set(), set(), set(), {}
    stop = set(STOP_WORDS)
    tm = lambda s: [w for w in words(s) if len(w) >= 3 and w not in stop]
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    for k, r in T.items():
        loai = r["action"]["action_type"]
        if k not in E:
            ly[k] = "không phải bước chạm" if k not in x["K"] else "chạm, không có descriptor"
            continue
        if not G[k]:
            ly[k] = "hộp G hỏng"
            continue
        A.add(k)
        e, gold = E[k], r["target_instruction"]
        if loai == "click" and tr[k].get("hong") is None:
            P.add(k)
        else:
            ly[k] = "chạm giữ" if loai != "click" else "NaN nền FP16"
        if not (N[k] and not set(G[k]) & set(N[k]) and e["role"] == e["role_neg"]):
            continue
        C.add(k)
        if not (loai == "click" and e["area_share"] < .5 and e["area_share_neg"] < .5 and words(gold)[:1] and words(gold)[0] in d.OPEN):
            continue
        J.add(k)
        g, n = " ".join(words(e["name"])), " ".join(words(e["name_neg"]))
        if g in ("", "no name") or n in ("", "no name") or g == n:
            continue
        D.add(k)
        tg, tn, c = set(tm(e["name"])), set(tm(e["name_neg"])), set(tm(gold))
        if not (tg - tn and tn - tg and (tg - tn) & c and not (tn - tg) & c):
            continue
        L.add(k)
        if .5 <= area(e["box"]) / area(e["box_neg"]) <= 2:
            S.add(k)
        goal = set(tm(r["goal"]))
        a, b = len(tg & goal), len(tn & goal)
        hint[k] = (a > b) - (a < b)
        if hint[k] <= 0:
            H.add(k)
    return dict(T=set(T), A=A, P=P, C=C, J=J, D=D, L=L, S=S, H=H), dict(G=G, N=N, ly=ly, hint=hint)


def splits(s, fo, pkg):
    """[(khoá học, khoá giữ lại L)] cho từng fold, kiểm không trùng package/episode/khoá."""
    out = []
    for f in range(NFOLD):
        tr = sorted(k for k in s["P"] if fo[pkg[k]] != f)
        he = sorted(k for k in s["L"] if fo[pkg[k]] == f)
        for ten, a, b in (("khoá", set(tr), set(he)), ("episode", {k[0] for k in tr}, {k[0] for k in he}),
                          ("package", {pkg[k] for k in tr}, {pkg[k] for k in he})):
            if a & b:
                raise Stop(f"RÒ {ten} giữa học và giữ lại ở fold {f}")
        out.append((tr, he))
    if sorted(k for _, he in out for k in he) != sorted(s["L"]):
        raise Stop("L không phủ đúng một lần qua các fold")
    return out


def audit(repo, trace=None, trace_sha=SHA["trace"]):
    """→ (dòng kiểm, dict xuất, dữ liệu). Không in hay xuất văn bản của bản ghi."""
    x = load(repo, trace, trace_sha)
    s, info = sets(x)
    pkg = {k: r["package"] for k, r in x["T"].items()}
    fo = fold_of(pkg.values())
    rows = []

    def row(ten, exp, act):
        rows.append((ten, exp, act, "PASS" if exp == act else "DATA_MISMATCH"))
    row("trace sha256", SHA["trace"], x["trace_sha"])
    for n, w in WANT.items():
        c = Counter(fo[pkg[k]] for k in s[n])
        row(f"{n} bước/package/fold", w, (len(s[n]), len({pkg[k] for k in s[n]}), [c[i] for i in range(NFOLD)]))
        row(f"{n} dấu kiểm", SHA[n], sig(s[n]))
    row("hint trên L (G, hoà, D)", (83, 53, 6), tuple(Counter(info["hint"].values())[v] for v in (1, 0, -1)))
    row("khoá NaN nền", [(638, 0)], sorted(k for k, r in x["tr"].items() if r.get("hong") is not None))
    row("L ⊆ P", True, s["L"] <= s["P"])
    sp = splits(s, fo, pkg)
    row("học từ P còn lại", TRAIN_N, [len(a) for a, _ in sp])
    row("đo cặp L giữ lại", HELD_N, [len(b) for _, b in sp])
    ex = {k: x["d"].exec_of(x["Q"][0][k]) for k in x["K"]}
    row("bước không đạt Exec cũ trong P / L", (232, 34), (sum(not ex[k] for k in s["P"]), sum(not ex[k] for k in s["L"])))
    trong = sum(in_box((x["T"][k]["action"].get("x"), x["T"][k]["action"].get("y")), x["E"][k]["box"]) for k in s["P"]) \
        if all("x" in x["T"][k]["action"] for k in s["P"]) else sum(in_box(x["Q"][0][k]["gold_xy"], x["E"][k]["box"]) for k in s["P"])
    row("click trong P có điểm ghi nhận nằm trong G", 610, trong)
    row("G và D rời nhau theo ô trên L", True, all(not set(info["G"][k]) & set(info["N"][k]) for k in s["L"]))
    lst = lambda ks: [list(k) for k in sorted(ks)]
    out = dict(hash_vao={**x["hs"], TRACE: x["trace_sha"]}, dau_kiem={n: sig(s[n]) for n in WANT}, tap={n: lst(s[n]) for n in WANT},
               fold={str(f): dict(hoc=lst(a), giu_lai=lst(b), package_hoc=len({pkg[k] for k in a}), package_giu=len({pkg[k] for k in b}))
                     for f, (a, b) in enumerate(sp)},
               ly_do_loai_khoi_P=dict(Counter(info["ly"].values())), khoa_loai_khoi_A={f"{k[0]}:{k[1]}": v for k, v in sorted(info["ly"].items())
                                                                                     if v != "không phải bước chạm"},
               kiem=[[a, repr(b), repr(c), t] for a, b, c, t in rows])
    x.update(s=s, info=info, fo=fo, pkg=pkg, splits=sp, ex=ex)
    return rows, out, x
