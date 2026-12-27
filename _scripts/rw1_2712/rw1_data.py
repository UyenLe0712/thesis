# -*- coding: utf-8 -*-
"""RW1 · dữ liệu: đọc, kiểm hash, đếm A2, fold, cặp G/D ở mức chữ. Chỉ dùng thư viện chuẩn."""
import hashlib, json, re
from collections import Counter
from pathlib import Path

HASH = {
    "runs/sa_spice_v3/split/train_v3.jsonl": "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
    "runs/sa_spice_v3/mau_k1/mau_0.jsonl": "4c835f3e0ec88dea3396183148f4ea817c823e17d29e21e99a54a9d6ed2eb482",
    "runs/sa_spice_v3/mau_k1/mau_1.jsonl": "f56f30544e5b8c59e614e8e43aea29cd644b9162c0cef2c5858e1edc70da934d",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k0_raw.jsonl": "e773612f729ca143d9a5df157fbc74ab198d3504f42c460ce8892bf376e72b9c",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k1_raw.jsonl": "684f966c14e1744be671e4c961b9ade9b1b6b6fc1bd3985e46d99150699e3d93",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k2_raw.jsonl": "8d1908fc79a503ed664bf0020ae8fb6a6ce60077074bd0cc7cab61203d851929",
    "runs/sa_spice_v3/cham_k2/k0123/out/score_k3_raw.jsonl": "2cc7fa7a10bba0b9d60c57f55c0908d3549a1782c36337eab12e68ca923b49fb",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k4_raw.jsonl": "51fb7e1df1943158dfca054bb39d83749fbdf97d11be3ef985f12d8e61a30d47",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k5_raw.jsonl": "a32111740e336f343e166ba9ded3a2eb878f9f95a4e83923bb633f94c4bae410",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k6_raw.jsonl": "a3e9983e75fd5a256ec6649b1aa19690f416d44bc99cbe03afe0982fbb85ca7f",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k7_raw.jsonl": "ecce909eee993f286d35b48292d4d62e862e4ad02a38ae5fc64c363dc88cdafe",
    "runs/sa_spice_v3/cham_k2/k45678/out/score_k8_raw.jsonl": "8ee2d9f2a720e28936835cf325af033fc8d690882e46ed0810c5ab0f6c48aa8f",
    "harness/dg1_cache/train_ac/descriptors_trueD.jsonl": "f90d0f957b9cd356a65a5362ef03c28f3ac63f5c0ff282a5027a1cd9a130f3ca",
}
F = list(HASH)
TRAIN, MAU, SCORE, DESC = F[0], F[1:3], F[3:12], F[12]
TOUCH = ("click", "long_press")
OPEN = {"click", "tap", "select", "press"}
ACT = {"click": 616, "long_press": 6, "scroll": 135, "input_text": 49, "open_app": 85, "navigate_back": 39, "wait": 70}
WORD = re.compile("[a-z0-9]+")


class Stop(SystemExit):
    """Dừng có lý do; không ghi kết quả."""


def words(s):
    return WORD.findall((s or "").lower())


def spans(s):
    """[(từ, đầu, cuối)] trên chuỗi gốc; None nếu lowercase làm đổi độ dài (không ánh xạ được vị trí)."""
    low = (s or "").lower()
    if len(low) != len(s or ""):
        return None
    return [(m.group(), m.start(), m.end()) for m in WORD.finditer(low)]


def key(r):
    return (r["episode_id"], r["step_id"])


def read(path, allow=None, want=None):
    """Đọc jsonl theo khoá; sai hash hay khoá trùng thì dừng trước khi trả dict."""
    out, h = {}, hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            h.update(line)
            r = json.loads(line)
            k = key(r)
            if allow is not None and k not in allow:
                continue
            if k in out:
                raise Stop(f"KHOÁ TRÙNG {k} trong {path}")
            out[k] = r
    if want and h.hexdigest() != want:
        raise Stop(f"HASH LỆCH {path}: {h.hexdigest()} ≠ {want}")
    return out, h.hexdigest()


def merge(a, b):
    chung = set(a) & set(b)
    if chung:
        raise Stop(f"KHOÁ GIAO giữa hai shard: {sorted(chung)[:3]}")
    return {**a, **b}


def exec_of(row):
    """Điểm Exec-Voronoi đã lưu; thiếu `executable` chỉ hợp lệ khi có `bo_qua`, tính 0."""
    if "executable" in row:
        return int(row["executable"])
    if "bo_qua" not in row:
        raise Stop(f"THIẾU executable mà không có bo_qua: {key(row)}")
    return 0


def check_sent(row, text):
    """Câu trong tệp điểm phải trùng từng ký tự với câu đã sinh (kể cả khoảng trắng)."""
    if "sent" in row:
        if row["sent"] != text:
            raise Stop(f"SENT LỆCH {key(row)}: {row['sent']!r} ≠ {text!r}")
    elif "bo_qua" not in row:
        raise Stop(f"THIẾU sent mà không có bo_qua: {key(row)}")


def outside(path, repo):
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


# ── bộ lọc `terms` của phụ lục: chưa có nguyên văn ⇒ không có mặc định ──────────────
def load_terms(path):
    """Đọc quy tắc từ JSON {"status","min_len","stop","drop_digit"}. Không có tệp ⇒ None (BLOCKED_TERMS)."""
    if not path:
        return None, "BLOCKED_TERMS"
    c = json.load(open(path, encoding="utf-8"))
    return make_terms(c["min_len"], c["stop"], c["drop_digit"]), c["status"]


def make_terms(min_len, stop, drop_digit):
    """drop_digit: "" giữ số · "all" bỏ từ toàn số · "any" bỏ từ có chữ số."""
    stop = set(stop)

    def terms(s):
        return [w for w in words(s) if len(w) >= min_len and w not in stop
                and not (drop_digit == "all" and w.isdigit()) and not (drop_digit == "any" and re.search("[0-9]", w))]
    return terms


def only(e, terms):
    """(từ riêng G, từ riêng D) giữ thứ tự xuất hiện; None nếu khác vai trò hoặc một bên không có từ riêng."""
    if e["role"] != e["role_neg"]:
        return None
    g, d = terms(e["name"]), terms(e["name_neg"])
    ug, ud = [w for w in g if w not in d], [w for w in d if w not in g]
    return (ug, ud) if ug and ud else None


# ── A2 ───────────────────────────────────────────────────────────────────────────────
def load_all(repo):
    repo = Path(repo)
    T, h = read(repo / TRAIN, want=HASH[TRAIN])
    hs = {TRAIN: h}
    K = {k for k, r in T.items() if r["action"]["action_type"] in TOUCH}
    m = []
    for p in MAU:
        x, hs[p] = read(repo / p, want=HASH[p])
        m.append(x)
    M = merge(*m)
    Q = []
    for p in SCORE:
        x, hs[p] = read(repo / p, want=HASH[p])
        Q.append(x)
    E, hs[DESC] = read(repo / DESC, allow=K, want=HASH[DESC])
    return dict(T=T, K=K, M=M, m=m, Q=Q, E=E, hs=hs)


def audit(d, terms, status):
    """Trả danh sách (tên, kỳ vọng, thực, trạng thái). Số thực luôn tính từ dữ liệu."""
    T, K, M, Q, E = d["T"], d["K"], d["M"], d["Q"], d["E"]
    out = []

    def row(name, exp, act):
        out.append((name, exp, act, "PASS" if exp == act else "FAIL"))
    row("bước / episode / package", (1000, 1000, 369), (len(T), len({k[0] for k in T}), len({r["package"] for r in T.values()})))
    row("số bước từng loại", ACT, dict(Counter(r["action"]["action_type"] for r in T.values())))
    row("hai shard câu", (500, 500, 1000), (len(d["m"][0]), len(d["m"][1]), len(M)))
    row("khoá câu = khoá TRAIN-v3", True, set(M) == set(T))
    row("khoá mỗi tệp điểm = khoá chạm", [622] * 9, [len(q) if set(q) == K else -1 for q in Q])
    row("câu chuẩn trong tệp câu = TRAIN-v3", True, all(M[k]["gold"] == T[k]["target_instruction"] for k in T))
    txt = lambda k, i: M[k]["greedy"] if i == 0 else M[k]["mau"][i - 1]
    khop = sum(q[k]["sent"] == txt(k, i) if "sent" in q[k] else "bo_qua" in q[k] for i, q in enumerate(Q) for k in K)
    row("câu chấm = câu sinh từng ký tự (hoặc bo_qua)", 9 * 622, khop)
    ok = [{k: exec_of(q[k]) for k in K} for q in Q]
    row("greedy đạt / ≥1 mẫu trong 8 đạt", (382, 456), (sum(ok[0].values()), sum(any(o[k] for o in ok[1:]) for k in K)))
    row("dòng bo_qua trong 9×622", 19, sum("bo_qua" in q[k] for q in Q for k in K))
    row("có descriptor", 618, len(E))
    O = {k for k in K if len(w := words(M[k]["greedy"])) >= 2 and w[0] in OPEN}
    row("greedy mở bằng click/tap/select/press, ≥2 từ", 572, len(O))

    def alt(k, flip=None, win=False):
        g = words(M[k]["greedy"])
        for i, s in enumerate(M[k]["mau"], 1):
            w = words(s)
            if w[:2] == g[:2] and w != g and (flip is None or ok[i][k] == flip) and (not win or w[2:4] != g[2:4]):
                return True
        return False
    row("có mẫu khác, cùng hai từ đầu", 557, sum(alt(k) for k in O))
    R = {k for k in O if not ok[0][k] and alt(k, 1)}
    P = {k for k in O if ok[0][k] and alt(k, 0)}
    row("greedy sai có mẫu đúng / đúng có mẫu sai", (52, 130), (len(R), len(P)))
    row("như trên và khác ở từ 3 hoặc 4", (46, 118), (sum(alt(k, 1, True) for k in R), sum(alt(k, 0, True) for k in P)))
    early = None
    if terms is None:
        for n, e in (("cặp cùng vai trò có từ riêng", 286), ("câu chuẩn nhắc từ riêng G, không nhắc D", 216),
                     ("có từ riêng G ở vị trí 3 hoặc 4", 176), ("giao 52/130 với nhãn sớm", (7, 32))):
            out.append((n, e, "CHƯA ĐO", "BLOCKED_TERMS"))
    else:
        pr = {k: u for k, e in E.items() if (u := only(e, terms))}
        gold = {k: words(T[k]["target_instruction"]) for k in pr}
        men = {k for k, (g, x) in pr.items() if set(g) & set(gold[k]) and not set(x) & set(gold[k])}
        early = {k for k in men if set(pr[k][0]) & set(gold[k][2:4])}
        n0 = len(out)
        row("cặp cùng vai trò có từ riêng", 286, len(pr))
        row("câu chuẩn nhắc từ riêng G, không nhắc D", 216, len(men))
        row("có từ riêng G ở vị trí 3 hoặc 4", 176, len(early))
        row("giao 52/130 với nhãn sớm", (7, 32), (len(R & early), len(P & early)))
        if status != "NGUYEN_VAN":
            out[n0:] = [(a, b, c, "TẠM, KHÔNG DÙNG") for a, b, c, _ in out[n0:]]
    return out, early


def folds(T, n=5):
    """5 fold theo package: sắp theo SHA-256 của '101:<package>' rồi chia i mod 5."""
    ps = sorted({r["package"] for r in T.values()}, key=lambda p: hashlib.sha256(f"101:{p}".encode("utf-8")).hexdigest())
    return {p: i % n for i, p in enumerate(ps)}


# ── A6 bước 1–2, mức chữ ─────────────────────────────────────────────────────────────
def box_ok(b, w, h):
    try:
        x1, y1, x2, y2 = [float(v) for v in b]
    except (TypeError, ValueError):
        return False
    return 0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h


def pair_text(rec, e, terms):
    """→ (dict | None, lý do). Thay từ riêng G sớm nhất ở vị trí 3–4 bằng từ riêng D đầu tiên trong name_neg."""
    if not (box_ok(e.get("box"), rec["w"], rec["h"]) and box_ok(e.get("box_neg"), rec["w"], rec["h"])):
        return None, "hộp"
    u = only(e, terms)
    if not u:
        return None, "từ riêng"
    gold = rec["target_instruction"]
    sp, sn = spans(gold), spans(e["name_neg"])
    if sp is None or sn is None:
        return None, "unicode"
    hit = next((s for s in sp[2:4] if s[0] in u[0]), None)
    if hit is None:
        return None, "vị trí 3–4"
    d = next(s for s in sn if s[0] == u[1][0])
    wd = e["name_neg"][d[1]:d[2]]                                   # giữ mặt chữ của D như trên màn
    return dict(gold=gold, swap=gold[:hit[1]] + wd + gold[hit[2]:], start=hit[1], end_g=hit[2],
                end_d=hit[1] + len(wd), word_g=hit[0], word_d=d[0]), None
