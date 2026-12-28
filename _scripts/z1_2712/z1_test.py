# -*- coding: utf-8 -*-
"""Z1 · kiểm thử §4. Mỗi ca in PASS/FAIL/BLOCKED; có FAIL thì thoát mã 1."""
import contextlib, io, itertools, json, math, os, random, shutil, sys, tempfile, time
from pathlib import Path
import z1_data as D
import z1_sum as S
from z1_data import Stop
CA = []
TAM = tempfile.TemporaryDirectory()


def ca(muc, ten, repo=False):
    def w(f):
        CA.append((muc, ten, f, repo))
        return f
    return w


def dung(f, chu=""):
    """f phải dừng bằng Stop và lời báo chứa `chu`."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return
    raise AssertionError(f"KHÔNG dừng (mong đợi: {chu})")


def gan(a, b, e):
    assert abs(a - b) <= e, (a, b)


class Blocked(Exception):
    pass


# ── 1 · audit ───────────────────────────────────────────────────────────────────────
@ca(1, "audit khớp mọi số và dấu kiểm; fold không trùng package/episode/khoá", True)
def _(repo):
    rows, x, _ = D.audit(repo)
    assert all(r[3] == "PASS" for r in rows)
    s = json.dumps(x)
    assert "Click on" not in s and "goal" not in s.replace("hint", "")


@ca(1, "trace trùng khoá, mất khoá, sai lưới, lệch hash, lệch câu: đều dừng", True)
def _(repo):
    g = [l for l in open(Path(repo) / D.TRACE, encoding="utf-8")]
    d = D.rw1(repo)
    goc, x0 = d.load_all, d.load_all(Path(repo))                       # dữ liệu ngoài trace không đổi: đọc và băm một lần
    d.load_all = lambda _: dict(x0)
    try:
        _trace_hong(repo, g)
    finally:
        d.load_all = goc


def _trace_hong(repo, g):
    with tempfile.TemporaryDirectory() as t:
        def thu(ls, chu, sha=None):
            p = Path(t) / "t.jsonl"
            p.write_text("".join(ls), encoding="utf-8")
            dung(lambda: D.audit(repo, p, sha), chu)
        sua = lambda **kw: [json.dumps({**json.loads(g[0]), **kw}, ensure_ascii=False) + "\n"] + g[1:]
        thu(g + g[:1], "KHOÁ TRÙNG")
        thu(g[1:], "MẤT TRACE")
        thu(sua(text="x"), "TRACE LỆCH")
        thu(sua(text="x"), "HASH LỆCH", D.SHA["trace"])
        i = next(i for i, l in enumerate(g) if "\"grid\": [1, " in l and json.loads(l)["episode_id"] in {k[0] for k in D.audit(repo)[2]["s"]["L"]})
        thu(g[:i] + [json.dumps({**json.loads(g[i]), "grid": [1, 7, 6]}) + "\n"] + g[i + 1:], "LƯỚI SAI")
        # lưới hợp lệ nhưng sai cỡ: số tập đổi hoặc không, dấu trace vẫn báo lệch
        p = Path(t) / "u.jsonl"
        p.write_text("".join(g[:i] + [json.dumps({**json.loads(g[i]), "grid": [1, 2, 2]}) + "\n"] + g[i + 1:]), encoding="utf-8")
        assert any(r[3] == "DATA_MISMATCH" for r in D.audit(repo, p, None)[0])


@ca(1, "rò package giữa học và giữ lại thì dừng; không ghi vào REPO")
def _():
    s = dict(P={(1, 0), (2, 0)}, L={(2, 0)})
    dung(lambda: D.splits(dict(P={(1, 0), (1, 1)}, L={(1, 1)}), {"a": 0, "b": 1}, {(1, 0): "a", (1, 1): "b"}), "RÒ episode")
    assert D.splits(s, {"a": 0, "b": 1}, {(1, 0): "a", (2, 0): "b"})[1] == ([(1, 0)], [(2, 0)])
    dung(lambda: D.outside("/tmp/r/x", "/tmp/r"), "KHÔNG ghi")


# ── 2 · ánh xạ ô ────────────────────────────────────────────────────────────────────
@ca(2, "ánh xạ hộp → ô: chạm biên, nhiều ô, chung ô, resize, đảo x/y, đối chiếu quét từng ô")
def _():
    g = [1, 8, 6]                                                     # 3 cột × 4 hàng, ảnh 300×400
    c = lambda b, w=300, h=400: D.cells(g, b, w, h)
    assert c([100, 100, 200, 200]) == [4]                             # biên trùng mép ô không lan sang ô bên
    assert c([99, 100, 201, 200]) == [3, 4, 5]
    assert c([0, 0, 300, 400]) == list(range(12))
    assert c([210, 10, 290, 90]) == [2] and c([10, 210, 90, 290]) == [6]   # đảo x/y sẽ ra kết quả khác
    a, b = c([10, 10, 40, 90]), c([60, 10, 90, 90])
    assert a == b == [0]                                              # hai hộp rời nhau nhưng chung ô
    assert D.cells(g, [360, 720, 720, 1080], 1080, 1440) == [7]        # ảnh gốc khác cỡ, cùng tỉ lệ ⇒ cùng ô
    assert c([5, 5, 5, 9]) == c(None) == c([-1, 0, 9, 9]) == c([0, 0, 301, 9]) == c([9, 9, 1, 1]) == []
    dung(lambda: D.cells([1, 7, 6], [0, 0, 9, 9], 300, 400), "LƯỚI SAI")
    r = random.Random(1)
    for _ in range(300):
        gh, gw, W, H = 2 * r.randint(1, 40), 2 * r.randint(1, 40), r.randint(50, 1500), r.randint(50, 3000)
        x1, y1 = r.randrange(W), r.randrange(H)
        b = [x1, y1, r.randint(x1 + 1, W), r.randint(y1 + 1, H)]
        nx, ny = gw // 2, gh // 2
        assert D.cells([1, gh, gw], b, W, H) == [j * nx + i for j in range(ny) for i in range(nx)
                                                 if i * W < b[2] * nx and (i + 1) * W > b[0] * nx and j * H < b[3] * ny and (j + 1) * H > b[1] * ny]


@ca(2, "ô của 610 hộp G và 142 hộp D thật trùng patch_target của harness/pata_model.py", True)
def _(repo):
    sys.path.insert(0, str(Path(repo) / "harness"))
    from pata_model import patch_target
    _, _, x = D.audit(repo)
    for ks, m, b in ((x["s"]["P"], "G", "box"), (x["s"]["L"], "N", "box_neg")):
        for k in ks:
            r = x["T"][k]
            p = patch_target(x["E"][k][b], r["w"], r["h"], r["w"], r["h"], x["tr"][k]["grid"])
            assert p.nonzero()[:, 0].tolist() == x["info"][m][k], k


@ca(2, "thứ tự raster: a_z, m_z ở góc/cạnh/giữa so tính tay trên ảnh có giá trị ô phân biệt; mặt nạ rỗng dừng")
def _():
    import torch
    import z1_model as M
    ny, nx = 4, 3
    V = torch.arange(12.)[:, None] * torch.tensor([[1., 100.]])
    f = M.feats(V, [1, 8, 6])
    for z in range(12):
        j, i = divmod(z, nx)
        ng = [b * nx + a for b in range(max(0, j - 1), min(ny, j + 2)) for a in range(max(0, i - 1), min(nx, i + 2))]
        assert len(ng) == (4 if z in (0, 2, 9, 11) else 9 if z in (4, 7) else 6)
        m = sum(ng) / len(ng)
        assert torch.allclose(f[z], torch.tensor([z, 100. * z, m, 100 * m, (i + .5) / nx, (j + .5) / ny]), atol=1e-4)
    dung(lambda: M.gop(f, []), "MẶT NẠ RỖNG")
    dung(lambda: M.feats(V[:-1], [1, 8, 6]), "SỐ Ô")
    dung(lambda: M.feats(V * float("nan"), [1, 8, 6]), "NaN")


@ca(2, "SHUFFLE: hoán vị xác định theo SHA-256, cặp (V, m) đi cùng nhau, a_z giữ nguyên, trung bình toàn màn không đổi")
def _():
    import hashlib, torch
    import z1_model as M
    p = D.shuffle_perm((12, 3), 12)
    assert sorted(p) == list(range(12)) and p != list(range(12)) and p != D.shuffle_perm((12, 4), 12)
    assert p[0] == min(range(12), key=lambda z: hashlib.sha256(f"101:12:3:{z}".encode()).hexdigest())
    f = M.feats(torch.randn(12, 5, generator=torch.Generator().manual_seed(0)), [1, 8, 6])
    s = M.shuffled(f, (12, 3))
    assert torch.equal(s[:, -2:], f[:, -2:]) and all(torch.equal(s[z, :-2], f[p[z], :-2]) for z in range(12))
    assert torch.allclose(s.mean(0), f.mean(0), atol=1e-6) and not torch.allclose(M.gop(s, [4]), M.gop(f, [4]))


# ── 3 · đầu phần dư ─────────────────────────────────────────────────────────────────
def _hoc(arm="VIS", epoch=2):
    import z1_fake, z1_model as M
    R, t = z1_fake.fixture(40)
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd, info = M.train(R, c, t["P"], arm, dict(M.CFG, lr=.02, epoch=epoch), "cpu")
    return R, t, c, hd, info


@ca(3, "U=0: logits trùng nền ≤ 1e-5 và greedy trùng ID; bias LM head chỉ cộng một lần")
def _():
    import torch, z1_fake, z1_model as M
    R, t = z1_fake.fixture(20)
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd = M.Head(z1_fake.HV, z1_fake.H, "VIS")
    for k in t["P"]:
        h = c[k]["h"]
        nen = torch.stack([R.W @ x for x in h]) + R.b
        assert (M.logits(R, h, hd(h, c[k]["G"])) - nen).abs().max() <= 1e-5
        assert M.sinh(R, t["view"][k], hd, c[k]["G"]) == M.sinh(R, t["view"][k], None, None) == t["base_ids"][k]


@ca(3, "gradient: bước đầu chỉ U nhận, sau khi U đổi cả Wv và Wh nhận; XY chỉ nhận ở hai cột toạ độ; nền không đổi")
def _():
    import torch, z1_model as M, z1_fake
    R, t, c, hd, info = _hoc()
    W0, b0, e0 = R.W.clone(), R.b.clone(), R.emb.clone()
    g = info["log"]
    assert g[0]["grad"]["U"] > 0 == g[0]["grad"]["Wv"] == g[0]["grad"]["Wh"] and g[1]["grad"]["Wv"] > 0 < g[1]["grad"]["Wh"]
    assert info["tham_so"] == 16 * (2 * z1_fake.HV + 2) + 2 * 16 * z1_fake.H
    M.train(R, c, t["P"], "XY", dict(M.CFG, lr=.02), "cpu")
    x = M.train(R, c, t["P"], "XY", dict(M.CFG, lr=.02), "cpu")[1]
    assert x["tham_so_nhan_gradient"]["Wv"] == 32 and info["tham_so_nhan_gradient"]["Wv"] > 32
    assert torch.equal(W0, R.W) and torch.equal(b0, R.b) and torch.equal(e0, R.emb) and not R.W.requires_grad
    assert x["buoc"] == 3 * math.ceil(40 / 16) and [l["n"] for l in x["log"][:3]] == [16, 16, 8]     # giữ batch cuối
    a, b = M.Head(4, 5, "VIS"), M.Head(4, 5, "XY")
    assert all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters())) and not a.U.any()


@ca(3, "công thức trực tiếp từng ô = tính từ hai vector gộp; mọi f_z bằng nhau thì phần dư bằng 0")
def _():
    import torch, z1_model as M
    g = torch.Generator().manual_seed(5)
    V, h = torch.randn(12, 7, generator=g), torch.randn(3, 9, generator=g)
    hd = M.Head(7, 9, "VIS")
    hd.U.data = torch.randn(9, 16, generator=g)
    f = M.feats(V, [1, 8, 6])
    for Rm in ([4], [0, 1, 3], list(range(12))):
        fz = torch.stack([hd.Wv @ x for x in f])
        cR = fz[Rm].mean(0) - fz.mean(0)
        tay = torch.stack([hd.U @ (cR * torch.tanh(hd.Wh @ x)) for x in h])
        assert torch.allclose(tay, hd(h, M.gop(f, Rm)), atol=1e-5)
    assert hd(h, M.gop(torch.ones(12, 16) * 3.7, [2, 5])).abs().max() == 0


@ca(3, "chiều dịch token với trọng số đặt tay: vùng trái đẩy token A, vùng phải đẩy token B")
def _():
    import torch, z1_model as M
    hd = M.Head(1, 2, "XY", r=1)
    hd.Wv.data = torch.tensor([[0., 0., 1., 0.]])                      # c = lệch ngang so với giữa màn
    hd.Wh.data, hd.U.data = torch.tensor([[1., 1.]]), torch.tensor([[-3.], [3.]])
    f = M.feats(torch.zeros(12, 1), [1, 8, 6])
    h = torch.tensor([[1., 1.]])
    tr, ph = (h + hd(h, M.gop(f, z)) for z in ([0, 3], [2, 5]))        # W = I: logit = h + dh
    assert tr[0, 0] > tr[0, 1] and ph[0, 0] < ph[0, 1]
    gan(float(ph[0, 1].detach() - 1), 3 * (1 / 3) * math.tanh(2), 1e-5)


@ca(3, "CE: trung bình token của từng câu rồi trung bình câu, gồm EOS; NaN thì dừng")
def _():
    import torch, z1_model as M, z1_fake
    lg = torch.randn(5, 4, generator=torch.Generator().manual_seed(1))
    y = torch.tensor([0, 1, 2, 3, 0])
    l = -torch.log_softmax(lg, 1)[range(5), y]
    gan(float(M.ce(lg, y, torch.tensor([0, 0, 0, 0, 1]), 2)), float((l[:4].mean() + l[4]) / 2), 1e-6)
    R, t = z1_fake.fixture(10)
    assert all(R.gold_ids(s)[-1] in R.eos for s in t["gold"].values())


# ── 4 · không rò, đảo hướng, reset cache ─────────────────────────────────────────────
@ca(4, "thay câu chuẩn, mã log, tên thật và cờ G/D bằng bẫy: câu sinh không đổi")
def _():
    import inspect, z1_model as M
    R, t, c, hd, _ = _hoc(epoch=10)
    k = t["P"][0]
    a = [M.sinh(R, t["view"][k], hd, c[k][m]) for m in "GD"]
    v = {**t["view"][k], "target_instruction": "BẪY", "action": {"x": -1}, "name": "BẪY", "co": "G"}
    t["gold"][k] = "BẪY"
    assert [M.sinh(R, v, hd, c[k][m]) for m in "GD"] == a and a[0] != a[1]
    assert list(inspect.signature(M.sinh).parameters) == ["R", "view", "hd", "d"]


@ca(4, "tráo G/D rồi chạy lại từ đầu: kết quả hoán đổi tương ứng")
def _():
    import z1_model as M
    R, t, c, hd, _ = _hoc(epoch=10)
    ks = sorted(t["giu"])[:10]
    a = {(k, m): M.sinh(R, t["view"][k], hd, c[k][m]) for k in ks for m in "GD"}
    t2 = dict(t, G=t["D"], D=t["G"], giu=set(t["P"]))
    c2 = M.extract(R, t2, log=lambda *x, **y: None)
    b = {(k, m): M.sinh(R, t["view"][k], hd, c2[k][m]) for k in ks if "D" in c[k] for m in "GD"}
    assert len(b) == 20 and all(b[k, m] == a[k, "D" if m == "G" else "G"] for k, m in b)


@ca(4, "trạng thái sinh mới cho mỗi hướng/câu; đổi token đầu thì phần đuôi đổi theo; không trùng teacher forcing giả")
def _():
    import torch, z1_model as M, z1_fake
    R, t, c, hd, _ = _hoc(epoch=40)
    n0 = R.n_state
    khac = 0
    for k in t["P"]:
        if "D" not in c[k]:
            continue
        a, b = (M.sinh(R, t["view"][k], hd, c[k][m]) for m in "GD")
        assert a == M.sinh(R, t["view"][k], hd, c[k]["G"])             # chạy sau hướng D vẫn như lúc đầu
        khac += a[3] != b[3] and a[4] != b[4]                          # đuôi (tab/icon) theo đúng tên đã sinh
        for ids, m in ((a, "G"), (b, "D")):                            # sinh có trạng thái = tính lại đầy đủ theo chính ID của nó
            ctx = R.prompt(t["view"][k])
            h = R.teacher(ctx, ids)
            s = M.logits(R, h, hd(h, c[k][m]))
            for i in range(len(ids)):
                q = torch.tensor(sorted({1, *ids[:i]}))
                s[i, q] = torch.where(s[i, q] < 0, s[i, q] * R.rep, s[i, q] / R.rep)
            assert s.argmax(1).tolist() == ids
    assert khac > 3 and R.n_state - n0 >= 3 * sum("D" in c[k] for k in t["P"])


# ── 5 · bộ đếm và nối tiếp ──────────────────────────────────────────────────────────
@ca(5, "bộ đếm §5 so tổng thủ công: trúng cả hai, chỉ G, chỉ D, đảo ngược, ngoài cả hai, câu rỗng, không có điểm")
def _():
    G, N = [0, 0, 10, 10], [20, 20, 30, 30]
    g, d, o = (10, 10), (20, 25), (15, 15)                             # g, d nằm đúng trên biên
    ca_ = [("a", "b", g, d), ("a", "b", g, o), ("a", "b", o, d), ("a", "b", d, g), ("a", "b", o, o), ("", "b", None, d), ("a", "b", None, None), ("a", "a", g, g)]
    L = [(i, 0) for i in range(len(ca_))]
    gen, pts = {}, {}
    for k, (x, y, p, q) in zip(L, ca_):
        for a in S.ARMS:
            gen[a, k, "G"], gen[a, k, "D"] = x, y
        for s, v in ((x, p), (y, q)):
            if s:
                pts[k, s] = v
        pts[k, "nen"] = o
    t = S.table(L, gen, {k: "nen" for k in L}, pts, {k: (G, N) for k in L}, lambda s: s)
    v = t["VIS"]
    assert [sum(v[k][f] for k in L) for f in ("g", "d", "pair", "dao", "ngoai", "doi_cau", "rong", "khong_diem")] == [3, 3, 1, 1, 2, 7, 1, 3]
    assert S.rate(v, L) == 12.5 and S.rate(t["BASE"], L) == 0
    dung(lambda: S.table(L, {k: v for k, v in gen.items() if k != ("XY", L[0], "D")}, {k: "nen" for k in L}, pts, {k: (G, N) for k in L}, len), "INCOMPLETE")
    dung(lambda: S.table(L, gen, {k: "nen" for k in L}, {k: v for k, v in pts.items() if k != (L[1], "a")}, {k: (G, N) for k in L}, len), "INCOMPLETE")
    dung(lambda: S.one("a", "a", (5, 5), (5, 5), [0, 0, 9, 9], [0, 0, 9, 9], len), "GIỐNG HỆT")


@ca(5, "KTC theo cụm package: điểm = tổng/tổng, đúng seed, một cụm thì suy biến; quy tắc đọc kết quả")
def _():
    ks = [(i, 0) for i in range(6)]
    a = {k: dict(pair=int(k[0] < 4)) for k in ks}
    b = {k: dict(pair=int(k[0] == 5)) for k in ks}
    p = {k: "x" if k[0] < 4 else "y" for k in ks}
    d, lo, hi, n = S.boot(a, b, ks, p, 2000)
    gan(d, 50, 1e-9)
    assert (lo, hi, n) == (-50, 100, 2) and S.boot(a, b, ks, p, 2000) == (d, lo, hi, n)
    d, lo, hi, _ = S.boot(a, b, ks, dict.fromkeys(ks, "x"), 50)
    assert d == lo == hi
    assert S.quant([3, 1, 2], .5) == 2 and S.quant([0, 10], .025) == .25
    assert [S.verdict(*v)[0] for v in ((50, 40, 45, 1), (50, 40, 45, -1), (50, 50, 1, 1), (50, 40, 50, 1), (30, 40, 50, -9))] == \
        ["REVIEW_PLANNER", "INCONCLUSIVE"] + ["NO_VISUAL_EVIDENCE"] * 3


@ca(5, "nối tiếp: chạy nốt đúng phần thiếu; sai manifest, checkpoint, fold, tệp dở dang đều bị từ chối")
def _():
    import z1_fake, z1_model as M
    im = lambda *a, **k: None
    R, t = z1_fake.fixture(40)
    cfg = dict(M.CFG, lr=.02, epoch=1)
    with tempfile.TemporaryDirectory() as o:
        ms = M.manifest(o, dict(model="m", fold=[1], cfg=cfg), False)
        dung(lambda: M.manifest(o, dict(model="m", fold=[1], cfg=cfg), False), "ĐÃ CÓ")
        for x in (dict(model="khác", fold=[1], cfg=cfg), dict(model="m", fold=[2], cfg=cfg), dict(model="m", fold=[1], cfg=dict(cfg, lr=1))):
            dung(lambda: M.manifest(o, x, True), "MANIFEST LỆCH")
        assert M.manifest(o, dict(model="m", fold=[1], cfg=cfg), True) == ms
        c = M.extract(R, t, log=im)
        tj = M.train_all(R, c, t, cfg, o, ms, "cpu", im)
        dung(lambda: M.train_all(R, c, t, cfg, o, ms, "cpu", im), "ĐÃ CÓ")
        n = M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im)
        assert n == (0, 120)
        fp = Path(o) / "gen_0of1.jsonl"
        full = fp.read_bytes()
        ls = full.splitlines(keepends=True)
        fp.write_bytes(b"".join(ls[:50]))
        assert M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im) == (50, 70) and fp.read_bytes() == full
        assert len(M.read_gen(o, tj, t)) == 120
        fp.write_bytes(full[:-9])
        dung(lambda: M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im), "DỞ DANG")
        r = json.loads(ls[0])
        fp.write_bytes(json.dumps({**r, "fold": (r["fold"] + 1) % 5}).encode() + b"\n" + b"".join(ls[1:]))
        dung(lambda: M.read_gen(o, tj, t), "sai fold")
        fp.write_bytes(json.dumps({**r, "ck": "0"}).encode() + b"\n" + b"".join(ls[1:]))
        dung(lambda: M.gen_all(R, c, t, cfg, o, ms, "cpu", log=im), "checkpoint khác")
        fp.write_bytes(full)
        dung(lambda: M.load_head(o, "VIS", 0, "khac", z1_fake.HV, z1_fake.H, cfg, "cpu"), "CHECKPOINT SAI")
        a, b = Path(o) / "ck/VIS_0.pt", Path(o) / "ck/VIS_1.pt"
        shutil.copy(b, a)
        dung(lambda: M.load_head(o, "VIS", 0, ms, z1_fake.HV, z1_fake.H, cfg, "cpu"), "CHECKPOINT LỆCH")


@ca(5, "chấm: chỉ gọi cặp duy nhất; điểm cũ chỉ dùng lại khi gọi lại trùng hết; quy toạ độ ảnh → hộp")
def _():
    import z1_score as C
    from types import SimpleNamespace as NS
    k = (1, 0)
    viec = C.cap({("VIS", k, "G"): "a", ("VIS", k, "D"): "b", ("XY", k, "G"): "a", ("XY", k, "D"): ""}, {k: "a"}, [k])
    assert viec == [(k, "a"), (k, "b")]
    old = C.cu([{k: dict(sent="a", pred_xy=[5, 6])}, {k: dict(bo_qua="câu rỗng")}, {k: dict(sent="z", pred_xy=[0, 0])}], set(viec))
    assert old == {(k, "a"): [5, 6]}
    for diem, goi, nguon in ((5, 2, "cũ"), (9, 3, "mới")):            # 1 lần gọi kiểm + phần còn phải gọi
        with tempfile.TemporaryDirectory() as o:
            dem = []
            C.cham(lambda im, s: (dem.append(s), (diem, 6))[1], lambda k: NS(size=(100, 200)), {k: (200, 400)}, viec, old, Path(o) / "diem_0of1.jsonl", log=lambda *a, **b: None)
            p = C.doc_diem(o)
            assert len(dem) == goi and p[k, "a"] == [2 * (5 if nguon == "cũ" else 9), 12]
            assert nguon in (Path(o) / "diem_0of1.jsonl").read_text(encoding="utf-8").splitlines()[0]


@ca(5, "lệnh thật thiếu cờ duyệt thì dừng trước khi nạp bất cứ gì")
def _():
    import z1
    from argparse import Namespace as N
    n = dict(fixture=False, approved_probe=False, approved_b=False, approved_score=False, out="/tmp/khong", repo="/tmp/khong2")
    for s in ("probe", "extract", "train", "gen"):
        dung(lambda: z1.a_pilot(N(stage=s, **n)), "CHƯA DUYỆT")
    dung(lambda: z1.a_pilot(N(stage="extract", **{**n, "approved_probe": True})), "CHƯA DUYỆT")
    dung(lambda: z1.a_score(N(**n)), "CHƯA DUYỆT")


# ── 6 · số học §6 ───────────────────────────────────────────────────────────────────
def seq(w0, pz, ids, reset=False):
    """pz(z, tiền tố) → phân phối. Cập nhật theo tiền tố: p_t = Σ w p_z; w ← w p_z(y_t) / p_t(y_t)."""
    w, p = list(w0), 1.0
    for t, y in enumerate(ids):
        q = [pz(z, ids[:t])[y] for z in range(len(w0))]
        pt = sum(a * b for a, b in zip(w, q))
        p *= pt
        if not reset:
            w = [a * b / pt for a, b in zip(w, q)]
    return p


@ca(6, "SEQ/RESET hai vùng: 0,41/0,25 khi cùng hướng; 0,09/0,25 khi ngược hướng")
def _():
    cung = lambda z, u: [.9, .1] if z == 0 else [.1, .9]
    for ids, s in (((0, 0), .41), ((0, 1), .09)):
        gan(seq([.5, .5], cung, ids), s, 1e-12)
        gan(seq([.5, .5], cung, ids, True), .25, 1e-12)


@ca(6, "SEQ cập nhật theo tiền tố = cộng trực tiếp trên mô hình giả có trạng thái nền ∅ và EOS; tổng xác suất mọi chuỗi bằng 1 (FP64 ≤ 1e-10)")
def _():
    r = random.Random(4)
    bang = {}

    def pz(z, u):
        if (z, u) not in bang:
            v = [math.exp(r.gauss(0, 1.5)) for _ in range(4)]          # id 0 = EOS
            bang[z, u] = [x / sum(v) for x in v]
        return bang[z, u]
    g, pi = .7, [.5, .2, .2, .1]
    w0 = [1 - g] + [g * p for p in pi]                                 # z = 0 là ∅ (giữ nền)
    T = 5
    chuoi = [u + (0,) for n in range(T) for u in itertools.product((1, 2, 3), repeat=n)] + list(itertools.product((1, 2, 3), repeat=T))
    tong = 0
    for y in chuoi:
        tt = sum(w * math.prod(pz(z, y[:t])[y[t]] for t in range(len(y))) for z, w in enumerate(w0))
        gan(seq(w0, pz, y), tt, 1e-10)
        tong += tt
    gan(tong, 1, 1e-10)


# ── 7 · đường Qwen thật trên mô hình tí hon ngẫu nhiên có sẵn trong máy ──────────────
def _ti_hon():
    import torch
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    try:
        from huggingface_hub import snapshot_download
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration, logging
        logging.set_verbosity_error()
        logging.disable_progress_bar()
        torch.manual_seed(0)                                          # lm_head không có trong checkpoint tí hon: khởi tạo cố định
        p = snapshot_download("trl-internal-testing/tiny-Qwen2_5_VLForConditionalGeneration", local_files_only=True)
        proc = AutoProcessor.from_pretrained(p, local_files_only=True, min_pixels=56 * 56, max_pixels=28 * 28 * 120)
        m = Qwen2_5_VLForConditionalGeneration.from_pretrained(p, local_files_only=True, dtype=torch.float32)
    except Exception as e:
        raise Blocked(f"BLOCKED_DEPENDENCY: {type(e).__name__}")
    from PIL import Image
    import z1_qwen as Q
    m.generation_config.repetition_penalty = 1.05
    e = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")
    m.generation_config.eos_token_id = [e]
    proc.tokenizer.eos_token = "<|im_end|>"
    R = Q.QwenRunner(m, proc, TAM.name, lambda r, o: r["goal"], "sys", {})
    r = random.Random(2)
    im = Image.new("RGB", (224, 336))
    for y in range(0, 336, 28):
        for x in range(0, 224, 28):
            im.paste(tuple(r.randrange(256) for _ in range(3)), (x, y, x + 28, y + 28))
    im.save(Path(TAM.name) / "gia.png")
    return R, dict(image="gia.png", goal="open the settings", history=[])


@ca(7, "Qwen tí hon: số ô, thứ tự raster sau hoàn nguyên cửa sổ, hidden = đầu vào LM head, đầu tắt trùng ID, gỡ sạch hook")
def _():
    import torch, torch.nn.functional as F, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    ctx = R.prompt(v)
    g = R.grid(ctx)
    ny, nx = g[1] // 2, g[2] // 2
    V = R.vis(ctx)
    assert V.shape == (ny * nx, R.W.shape[1]) and ny != nx
    from PIL import Image
    im, n = Image.open(R.data / v["image"]), ny * nx
    kq = Q.raster(R, ctx, ny, nx, range(n), im)
    assert kq[0] == n and kq[1] <= 1e-4 and kq[2] >= .99, kq
    assert len(R.m.model.visual.blocks) > 0 and torch.equal(R.vis(ctx), V)                  # đã trả lại các khối
    that_, sai = R.vis, torch.randperm(n, generator=torch.Generator().manual_seed(3))
    R.vis = lambda c, p=None: that_(c, p)[sai]                                              # thứ tự đầu ra sai ⇒ phải bị bắt
    kq = Q.raster(R, ctx, ny, nx, range(n), im)
    R.vis = that_
    assert kq[0] < n // 4 and kq[1] > .1, kq
    c2 = dict(ctx, pixel_values=ctx["pixel_values"].view(ny, nx, 4, -1).transpose(0, 1).reshape(n * 4, -1))   # processor xếp theo cột ⇒ phải bị bắt
    assert Q.raster(R, c2, ny, nx, [0], im)[2] < .9
    a = R.generate(ctx, None, max_new_tokens=8)
    hd = M.Head(V.shape[1], R.W.shape[1], "VIS")
    d = M.gop(M.feats(V, g), [0, 1])
    assert R.generate(ctx, lambda h: hd(h, d), max_new_tokens=8) == a
    h, lg = R._forward(ctx, a)
    assert (F.linear(h, R.W, R.b) - lg).abs().max() <= 1e-5
    full = R.m(**ctx).logits[0, -1]
    assert (full - lg[0]).abs().max() <= 1e-4 and Q.penal(R, ctx, a, lg).argmax(-1).tolist() == a
    assert not R.lm._forward_hooks and not R.lm._forward_pre_hooks
    assert R.gold_ids(" Click on ")[-1] == R.end and R.gold_ids(" Click on ") == R.gold_ids("Click on")


@ca(7, "Qwen tí hon: có phần dư, sinh dùng cache = tính lại đầy đủ từng bước, repetition penalty chạy sau phần dư đúng một lần")
def _():
    import torch, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    ctx = R.prompt(v)
    V, g = R.vis(ctx), R.grid(ctx)
    hd = M.Head(V.shape[1], R.W.shape[1], "VIS")
    f = M.feats(V, g)
    nen, khac = R.generate(ctx, None, max_new_tokens=8), 0
    for s, ma in ((1, [0, 1]), (1, [40, 41]), (2, [7])):
        hd.U.data = 40 * torch.randn(hd.U.shape, generator=torch.Generator().manual_seed(s)) / (R.W.norm(dim=1).mean() * 4)
        hd.requires_grad_(False)
        d = M.gop(f, ma)
        a = R.generate(ctx, lambda h: hd(h, d), max_new_tokens=8)
        h = R.teacher(ctx, a)
        lg = M.logits(R, h, hd(h, d))
        assert Q.penal(R, ctx, a, lg).argmax(-1).tolist() == a
        khac += a != nen
    assert khac >= 2


@ca(7, "Qwen tí hon: chạy trọn hàm probe B1 với trace tự tạo; trace lệch một ID, lệch lưới hay đổi repetition penalty thì dừng")
def _():
    import torch, z1_qwen as Q, z1_model as M
    R, v = _ti_hon()
    R.generate = (lambda g: lambda c, f, **k: g(c, f, **{"max_new_tokens": 8, **k}))(R.generate)
    ctx = R.prompt(v)
    o = R.generate(ctx, None, output_scores=True, return_dict_in_generate=True)
    ids = o.sequences[0][ctx["input_ids"].shape[1]:].tolist()
    pos = [dict(argmax=int(s[0].argmax()), top=[[int(s[0].argmax()), float(s[0].max())]]) for s in o.scores]
    k = (1, 0)
    t = dict(P=[k], grid={k: R.grid(ctx)}, view={k: v}, base_ids={k: ids}, pos={k: pos})
    f = lambda R: M.Head(R.W.shape[1], R.W.shape[1], "VIS")
    with contextlib.redirect_stdout(io.StringIO()) as s:
        Q.probe(R, t, f)
    assert "raster 5/5" in s.getvalue() and f"argmax trùng {len(ids)}/{len(ids)}" in s.getvalue(), s.getvalue()
    dung(lambda: Q.probe(R, dict(t, base_ids={k: ids[:-1] + [ids[-1] + 1]}), f), "SAI ID")
    dung(lambda: Q.probe(R, dict(t, grid={k: [1, 2, 2]}), f), "LƯỚI LỆCH")
    R.m.generation_config.repetition_penalty = 1.0
    dung(lambda: Q.probe(R, t, f), "repetition_penalty")


@ca(7, "Qwen tí hon: học được bằng cùng hàm train/extract, trọng số nền không đổi")
def _():
    import torch, z1_model as M
    R, v = _ti_hon()
    g = R.grid(R.prompt(v))
    t = dict(P=[(1, 0), (2, 0)], giu={(1, 0)}, view={(1, 0): v, (2, 0): v}, grid={(1, 0): g, (2, 0): g}, G={(1, 0): [0, 1], (2, 0): [20]},
             D={(1, 0): [30]}, gold={(1, 0): "Click on the menu", (2, 0): "Tap search"})
    w0 = {n: p.clone() for n, p in R.m.named_parameters()}
    c = M.extract(R, t, log=lambda *a, **k: None)
    hd, i = M.train(R, c, t["P"], "VIS", dict(M.CFG, lr=.02, epoch=60), "cpu")
    assert i["log"][-1]["loss"] < i["log"][0]["loss"] - .5
    assert all(torch.equal(w0[n], p) and p.grad is None for n, p in R.m.named_parameters())


def main(repo=None):
    import torch
    torch.set_num_threads(4)
    n = dict(PASS=0, FAIL=0, BLOCKED=0)
    for muc, ten, f, can in CA:
        t0 = time.time()
        try:
            if can and not repo:
                raise Blocked("BLOCKED_INPUT: thiếu --repo")
            f(repo) if can else f()
            st, w = "PASS", ""
        except Blocked as e:
            st, w = "BLOCKED", f" · {e}"
        except BaseException as e:
            st, w = "FAIL", f" · {type(e).__name__}: {e}"
        n[st] += 1
        print(f"{st:7} §4.{muc} {ten} · {time.time() - t0:.1f} s{w}", flush=True)
    print(f"[selftest] {n}")
    if n["FAIL"]:
        raise Stop(1)
