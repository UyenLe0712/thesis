# -*- coding: utf-8 -*-
"""AH1 · dữ liệu, chia fold, audit §2, đọc/ghi nhật ký. Chỉ thư viện chuẩn; cài lại độc lập với reference_ah1.py.

Chỉ mở hai tệp của REPO: train_v3.jsonl và trace_greedy.jsonl. Loại thao tác chỉ dùng để chia nhóm báo cáo."""
import hashlib, json
from collections import Counter
from pathlib import Path

TRAIN, TRACE = "runs/sa_spice_v3/split/train_v3.jsonl", "runs/rw1/probe_v1/trace_greedy.jsonl"
SHA = {TRAIN: "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa",
       TRACE: "52308930d5fbc9ce506a4bbce2d696481b2ef6efbd5b3bae5849c094dd4797f5"}
KHOA = dict(T="87080b2102ab41fa0b5cf2fd8cdc61efdc4941df630cae7840aead7d7a2b3f5f",
            B="d212394191e5ed53b6827527fe5c2ea12075ad733f225479d3ad1b44481448fa",
            touch="e9a77db25c097e7698ac928562aa2dd54f02203e0f5e620cd4a5d7dd1f1b249c",
            other="8bdfa94cd51072d61b3e922e2c496f52ce828e44167d01e0d0b85007fe50c446")
WANT = dict(T=(1000, 369, [174, 216, 233, 202, 175]), B=(999, 368, [174, 216, 233, 202, 174]),
            touch=(621, 262, [105, 142, 136, 134, 104]), other=(378, 216, [69, 74, 97, 68, 70]))
CHON = [825, 783, 766, 797, 825]
LOAI = dict(click=616, long_press=6, scroll=135, input_text=49, open_app=85, navigate_back=39, wait=70)
LOI_CU, SEED, NFOLD = (638, 0), 101, 5


class Stop(SystemExit):
    """Dừng có lý do."""


def outside(path, repo):
    """Đường ghi phải nằm ngoài REPO (sau khi giải liên kết)."""
    p, r = Path(path).resolve(), Path(repo).resolve()
    if p == r or r in p.parents:
        raise Stop(f"KHÔNG ghi vào REPO: {p}")
    return p


def sig(keys):
    h = hashlib.sha256()
    for a, b in sorted(keys):
        h.update(b"%d:%d\n" % (a, b))
    return h.hexdigest()


def fold_of(packages):
    """package → fold: sắp theo SHA-256('101:<package>'), lấy thứ hạng mod 5."""
    o = sorted((hashlib.sha256(f"{SEED}:{p}".encode()).hexdigest(), p) for p in set(packages))
    return {p: i % NFOLD for i, (_, p) in enumerate(o)}


def read(path):
    """(bản ghi theo khoá, SHA-256 theo byte). Trùng khoá thì dừng."""
    raw = Path(path).read_bytes()
    out = {}
    for ln in raw.splitlines():
        r = json.loads(ln)
        k = r["episode_id"], r["step_id"]
        if k in out:
            raise Stop(f"DATA_MISMATCH: trùng khoá {k}")
        out[k] = r
    return out, hashlib.sha256(raw).hexdigest()


def load(repo, train=None, trace=None):
    T, h1 = read(train or Path(repo) / TRAIN)
    G, h2 = read(trace or Path(repo) / TRACE)
    if set(T) != set(G):
        raise Stop(f"DATA_MISMATCH: hai tệp lệch {len(set(T) ^ set(G))} khoá")
    pkg = {k: r["package"] for k, r in T.items()}
    fo = fold_of(pkg.values())                                        # chia trên đủ package TRƯỚC khi bỏ khoá lỗi
    fold = {k: fo[p] for k, p in pkg.items()}
    hong = {k for k, r in G.items() if r.get("hong") is not None}
    cham = {k for k, r in T.items() if r["action"]["action_type"] in ("click", "long_press")}
    tap = dict(T=set(T), B=set(T) - hong, touch=cham - hong, other=set(T) - cham - hong)
    return dict(T=T, G=G, pkg=pkg, fold=fold, hong=hong, tap=tap, hash={TRAIN: h1, TRACE: h2})


def audit(x):
    """[(tên, kỳ vọng, thực, PASS|DATA_MISMATCH)]"""
    row = lambda t, e, a: (t, e, a, "PASS" if e == a else "DATA_MISMATCH")
    T, fold, pkg, tap = x["T"], x["fold"], x["pkg"], x["tap"]
    dem = lambda ks: [sum(fold[k] == f for k in ks) for f in range(NFOLD)]
    o = [row(f"SHA-256 {Path(p).name}", SHA[p], x["hash"][p]) for p in SHA]
    for n, ks in tap.items():
        o.append(row(f"{n}: số bước, package, fold", WANT[n], (len(ks), len({pkg[k] for k in ks}), dem(ks))))
        o.append(row(f"{n}: hash khoá", KHOA[n], sig(ks)))
    b = dem(tap["B"])
    o += [row("số mẫu để chọn nguồn từng fold", CHON, [len(tap["B"]) - v for v in b]),
          row("mỗi episode một bước", 1000, len({k[0] for k in T})),
          row("trace toàn greedy", True, all(r["mode"] == "greedy" for r in x["G"].values())),
          row("khoá lỗi số có sẵn (PREEXISTING_NUMERIC_ERROR), fold", ([LOI_CU], 4), (sorted(x["hong"]), fold.get(LOI_CU))),
          row("câu chuẩn trống", 0, sum(not r["target_instruction"].strip() for r in T.values())),
          row("loại thao tác", LOAI, dict(Counter(r["action"]["action_type"] for r in T.values()))),
          row("package không nằm ở hai fold", True, all(len({fold[k] for k in T if pkg[k] == p}) == 1 for p in set(pkg.values())))]
    return o


def task(repo):
    """Tác vụ B thật. Không đưa loại thao tác, package hay toạ độ vào phần mô hình thấy."""
    x = load(repo)
    bad = [r for r in audit(x) if r[3] != "PASS"]
    if bad:
        raise Stop(f"DATA_MISMATCH: {bad[0][0]}; không chạy B")
    T, G, B = x["T"], x["G"], sorted(x["tap"]["B"])
    return dict(B=B, fold={k: x["fold"][k] for k in B}, pkg={k: x["pkg"][k] for k in B}, touch=x["tap"]["touch"], hash=x["hash"],
                view={k: dict(image=T[k]["image"], goal=T[k]["goal"], history=list(T[k].get("history") or [])) for k in B},
                gold={k: T[k]["target_instruction"].strip() for k in B}, grid={k: list(G[k]["grid"]) for k in B},
                base={k: list(G[k]["ids"]) for k in B})


# ── nhật ký jsonl, manifest ────────────────────────────────────────────────────────
def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def code_sha():
    return {p.name: sha_file(p) for p in sorted(Path(__file__).resolve().parent.glob("ah1*.py"))}


def manifest(out, m, resume):
    """Ghi manifest nếu thư mục mới; nếu đã có thì phải trùng hoàn toàn VÀ có --resume. Trả về hash."""
    p, s = Path(out) / "manifest.json", json.dumps(m, ensure_ascii=False, sort_keys=True, indent=1)
    if p.exists():
        cu = json.loads(p.read_text(encoding="utf-8"))
        moi = json.loads(s)
        if cu != moi:
            raise Stop("MANIFEST KHÁC lượt cũ ở: " + ", ".join(k for k in sorted(set(cu) | set(moi)) if cu.get(k) != moi.get(k)))
        if not resume:
            raise Stop(f"ĐÃ CÓ {p}; chạy tiếp thì thêm --resume")
    else:
        Path(out).mkdir(parents=True, exist_ok=True)
        p.write_text(s, encoding="utf-8")
    return sha_file(p)


def doc_nk(paths, ms, cat_duoi=False):
    """Đọc nhật ký; mỗi dòng phải mang đúng hash manifest. Dòng cuối bị cắt: dừng, hoặc bỏ dòng đó khi cat_duoi."""
    out = {}
    for p in sorted(paths):
        raw = Path(p).read_bytes()
        if raw and not raw.endswith(b"\n"):
            if not cat_duoi:
                raise Stop(f"INCOMPLETE: {Path(p).name} bị cắt ở dòng cuối")
            raw = raw[:raw.rfind(b"\n") + 1]
            Path(p).write_bytes(raw)
            print(f"[nhật ký] bỏ dòng cuối bị cắt của {Path(p).name}", flush=True)
        for i, ln in enumerate(raw.splitlines()):
            try:
                r = json.loads(ln)
            except ValueError:
                raise Stop(f"INVALID: {Path(p).name} dòng {i + 1} hỏng")
            k = tuple(r["k"])
            if r["ms"] != ms:
                raise Stop(f"INVALID: {Path(p).name} dòng {i + 1} thuộc manifest khác")
            if k in out:
                raise Stop(f"INVALID: trùng khoá {k} trong nhật ký")
            out[k] = r
    return out
