# -*- coding: utf-8 -*-
"""AH1 · kiểm thử §4. Mỗi ca in PASS/FAIL/BLOCKED_*; có FAIL thì thoát mã 1. --phan i/n để chạy song song."""
import contextlib, io, json, math, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import ah1_data as D
import ah1_sum as S
from ah1_data import Stop
CA = []


def ca(muc, ten, can=""):
    def w(f):
        CA.append((muc, ten, f, can))
        return f
    return w


def dung(f, chu):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return
    raise AssertionError(f"KHÔNG dừng (mong đợi: {chu})")


def gan(a, b, e):
    x = float((a - b).abs().max()) if hasattr(a, "abs") else abs(a - b)
    assert x <= e, f"lệch {x:.3g} > {e}"
    return x


# ── 1 · ví dụ số ────────────────────────────────────────────────────────────────────
@ca(1, "ví dụ số λ=1: C, OWN, COMMON, tổng ô, đầu ra 0,26 và 0,14", "torch")
def _():
    import torch
    import ah1_math as T
    f = lambda x: torch.tensor(x, dtype=torch.float64)
    A, P, W = f([[[.2, .1], [.04, .06]]]), f([[.9, .1], [.1, .9]]), torch.eye(2, dtype=torch.float64)
    m, Dm, C, _ = T.tron(A, W, P)
    own, com = (T.doi(A, W, P, n, 1.) for n in T.NHANH[1:])
    gan(m, f([[.3, .1]]), 1e-15), gan(C, f([[.7, .3]]), 1e-15), gan(own, f([[[.27, .03], [.01, .09]]]), 1e-15), gan(com, f([[[.21, .09], [.07, .03]]]), 1e-15)
    gan(own.sum(1), f([[.28, .12]]), 1e-15), gan(com.sum(1), f([[.28, .12]]), 1e-15)
    V = f([[1, 0], [-1, 0]])[..., None]
    nen = torch.einsum("tri,rid->", A, V)
    gan(nen + T.cong_O(A, own, V).sum(), f(.26), 1e-15), gan(nen + T.cong_O(A, com, V).sum(), f(.14), 1e-15)


# ── 2 · đại số ngẫu nhiên ───────────────────────────────────────────────────────────
@ca(2, "1.000 ca FP64 + FP32 seed 2812: GQA, khoá chữ, padding, suy biến; hai bất biến, phần chữ, công thức cộng chênh O", "torch")
def _():
    import torch
    import ah1_math as T
    rng, g = random.Random(2812), torch.Generator().manual_seed(2812)
    te = {torch.float64: 0., torch.float32: 0.}
    dem = dict(m0=0, hang0=0, nguon0=0, het_nguon=0, pad=0)
    for c in range(1000):
        kv, nhom, d, R, nI, nC = rng.randint(1, 3), rng.randint(1, 3), rng.randint(2, 6), rng.randint(1, 4), rng.randint(2, 20), rng.randint(1, 9)
        H, K, Sn = kv * nhom, nI + nC, rng.randint(2, 6)
        rd = lambda *s: torch.randn(*s, generator=g, dtype=torch.float64)
        q, k, V = rd(H, R, d) * 2, rd(kv, K, d), rd(kv, K, d)
        vt = torch.randperm(K, generator=g)
        I, chu = vt[:nI].sort().values, vt[nI:]
        allow = torch.ones(R, K, dtype=torch.bool)
        if nC > 1 and c % 2:
            allow[:, chu[1:][torch.rand(nC - 1, generator=g) < .5]] = False
            dem["pad"] += int((~allow).any())
        a_s = torch.rand(Sn, nI, generator=g, dtype=torch.float64)
        if c % 5 == 0:
            a_s[0] = 1e-9
            dem["nguon0"] += 1
        het = c % 50 == 0
        if het:
            a_s[:] = 0
            dem["het_nguon"] += 1
        W = torch.rand(H, Sn, generator=g, dtype=torch.float64)
        W = W / W.sum(1, keepdim=True)
        lam = rng.random()
        for dt in te:
            k2, V2 = (x.to(dt).repeat_interleave(nhom, 0) for x in (k, V))
            full = T.attn_rows(q.to(dt), k2, allow, d ** -.5).transpose(0, 1).clone()     # [R,H,K]
            if c % 7 == 0:                                            # đầu không nhìn ảnh; c%21: cả hàng không nhìn ảnh
                o = slice(0, 1) if c % 21 else slice(None)
                t = full[0, o][:, I].sum(-1)
                full[0, o] = full[0, o].index_fill(-1, I, 0.)
                full[0, o, chu[0]] += t
                dem["m0"] += 1
                dem["hang0"] += c % 21 == 0
            A, P = full[:, :, I], T.nguon(a_s.to(dt))[0]
            if P is None:
                assert het
                continue
            m = A.sum(-1)
            e = [float((P.sum(1) - 1).abs().max())]
            ra = {}
            for n in T.NHANH[1:]:
                A2 = ra[n] = T.doi(A, W.to(dt), P, n, lam)
                moi = full.clone()
                moi[:, :, I] = A2
                assert (moi >= 0).all() and torch.equal(moi[:, :, chu], full[:, :, chu])
                O = lambda z: torch.einsum("rhk,hkd->rhd", z, V2)
                e += [float((moi.sum(-1) - 1).abs().max()), float((A2.sum(-1) - m).abs().max()), float((O(full) + T.cong_O(A, A2, V2[:, I]) - O(moi)).abs().max())]
            e.append(float((ra["OWN"].sum(1) - ra["COMMON_MATCHED"].sum(1)).abs().max()))
            te[dt] = max(te[dt], *e)
            if c % 21 == 0:
                assert torch.equal(ra["OWN"][0], A[0]) and torch.equal(ra["COMMON_MATCHED"][0], A[0])
    assert te[torch.float64] <= 1e-10 and te[torch.float32] <= 1e-5, te
    assert min(dem.values()) > 0, dem
    return f"lệch lớn nhất FP64 {te[torch.float64]:.1e}, FP32 {te[torch.float32]:.1e} · ca suy biến {dem}"


def ngau(g, H=6, S_=8, t=4, i=11, d=5):
    import torch
    r = lambda *s: torch.rand(*s, generator=g, dtype=torch.float64)
    A = r(t, H, i)
    A = A / A.sum(-1, keepdim=True) * r(t, H, 1) * .9
    P, W = r(S_, i) ** 3, r(H, S_) ** 3
    return A, P / P.sum(1, keepdim=True), W / W.sum(1, keepdim=True), r(H, i, d) * 4 - 2, r(t, H, d) * 2 - 1


@ca(2, "d = 0 khi mọi P giống nhau, mọi hàng W giống nhau, hoặc B giống nhau theo đầu; Σ_r M = 0; đổi thứ tự đầu/ô nhất quán", "torch")
def _():
    import torch
    import ah1_math as T
    for sd in range(50):
        g = torch.Generator().manual_seed(sd)
        A, P, W, V, G = ngau(g)
        M = T.ma_tran_M(G, V, A, P)
        assert M.abs().max() > 1e-3 and abs(T.d_cua(M, W)) > 1e-6
        gan(M.sum(0), 0 * M[0], 1e-12)
        gan(T.d_cua(T.ma_tran_M(G, V, A, P[:1].expand_as(P)), W), torch.zeros(()), 1e-12)
        W1 = W[:1].expand_as(W)
        gan(T.d_cua(M, W1), torch.zeros(()), 1e-12)
        gan(T.doi(A, W1, P, "OWN", .7), T.doi(A, W1, P, "COMMON_MATCHED", .7), 1e-15)
        gan(T.d_cua(T.ma_tran_M(G[:, :1].expand_as(G), V[:1].expand_as(V), A, P), W), torch.zeros(()), 1e-12)
        pr, ps, pi = (torch.randperm(n, generator=g) for n in (A.shape[1], P.shape[0], A.shape[2]))
        gan(T.ma_tran_M(G[:, pr], V[pr][:, pi], A[:, pr][..., pi], P[ps][:, pi]), M[pr][:, ps], 1e-12)
        for n in T.NHANH[1:]:
            gan(T.doi(A[:, pr][..., pi], W[pr][:, ps], P[ps][:, pi], n, .3), T.doi(A, W, P, n, .3)[:, pr][..., pi], 1e-14)


@ca(2, "bản cố ý sai (C lấy trung bình đều theo đầu) bị bất biến tổng ô bắt; NaN/Inf thì dừng, không thành 0", "torch")
def _():
    import torch
    import ah1_math as T
    A, P, W, V, G = ngau(torch.Generator().manual_seed(1))
    m, Dm, C, _ = T.tron(A, W, P)
    sai = m[..., None] * Dm.mean(0)
    assert (sai.sum(1) - (m[..., None] * Dm).sum(1)).abs().max() > 1e-3
    gan((m[..., None] * C[:, None]).sum(1), (m[..., None] * Dm).sum(1), 1e-14)
    for x in (float("nan"), float("inf")):
        A2, G2, a = A.clone(), G.clone(), torch.ones(3, 4)
        A2[0, 0, 0] = G2[0, 0, 0] = a[0, 0] = x
        dung(lambda: T.doi(A2, W, P, "OWN", .1), "NaN/Inf")
        dung(lambda: T.ma_tran_M(G2, V, A, P), "NaN/Inf")
        dung(lambda: T.nguon(a), "NaN/Inf")


# ── 3 · đạo hàm ─────────────────────────────────────────────────────────────────────
@ca(3, "M so với autograd theo λ và sai phân trung tâm trên mạng phi tuyến (hai đường không dùng hàm tính M)", "torch")
def _():
    import torch
    import ah1_math as T
    te, nho = 0., 1e9
    for sd in range(40):
        g = torch.Generator().manual_seed(100 + sd)
        A, P, W, V, G = ngau(g)
        if sd % 4 == 0:
            A[1] = 0                                                  # hàng bị bỏ qua: đạo hàm 0
        O0 = torch.einsum("tri,rid->trd", A, V)
        X, Y = (torch.randn(a, b, generator=g, dtype=torch.float64) for a, b in ((O0[0].numel(), 7), (7, 9)))
        y = torch.randint(0, 9, (A.shape[0],), generator=g)
        J = lambda O: (torch.tanh(O.flatten(1) @ X / 4) @ Y).log_softmax(-1).gather(1, y[:, None]).mean()
        nh = lambda n, l: J(O0 + T.cong_O(A, T.doi(A, W, P, n, l), V))
        l = torch.zeros((), dtype=torch.float64, requires_grad=True)
        ag, = torch.autograd.grad(nh("OWN", l) - nh("COMMON_MATCHED", l), l)
        h = 1e-5
        fd = (nh("OWN", h) - nh("COMMON_MATCHED", h) - nh("OWN", -h) + nh("COMMON_MATCHED", -h)) / (2 * h)
        O = O0.clone().requires_grad_(True)
        gr, = torch.autograd.grad(J(O), O)
        d = T.d_cua(T.ma_tran_M(gr, V, A, P), W)
        te, nho = max(te, gan(d, ag, 1e-7), gan(d, fd, 1e-7)), min(nho, abs(float(d)))
    assert nho > 1e-6
    return f"lệch lớn nhất {te:.1e}, |d| nhỏ nhất {nho:.1e}"


@ca(3, "Qwen tí hon FP64 qua toàn bộ móc: d từ gradient ở o_proj = sai phân trung tâm của J_OWN − J_COMMON; tham số không có grad", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    R, te, nho = G.RGia(6, torch.float64), 0., 1e9
    for j, k in enumerate(R.ks):
        u = C.Mau(R, k)
        J, _, M, mo, g = u.grad(1.)
        assert g.shape == (len(u.ids) - 1, 4, 8) and all(p.grad is None for p in R.model.parameters())
        gan(M, u.grad(1024.)[2], 1e-12)
        gan(J, u.J()[0], 0)
        W = T.onehot([(r * 3 + j) % 8 for r in range(4)], 8).double()
        h = 1e-5
        f = lambda n, l: u.J(nhanh=n, W=W, lam=l, cho_am=True)[0]
        fd = (f("OWN", h) - f("COMMON_MATCHED", h) - f("OWN", -h) + f("COMMON_MATCHED", -h)) / (2 * h)
        d = float(T.d_cua(M, W))
        te, nho = max(te, gan(d, fd, 1e-7)), min(nho, abs(d))
    assert nho > 1e-5
    dung(lambda: u.J(nhanh="OWN", W=W, lam=-.1), "λ âm")
    return f"lệch lớn nhất {te:.1e}, |d| nhỏ nhất {nho:.1e}"


# ── 4 · chuỗi, mặt nạ, móc ──────────────────────────────────────────────────────────
def mau(G, C, rng, luoi, dt, trai=0, backend="sdpa", model=None):
    class R:
        pass
    r = R()
    r.model, r.img_id, r.merge = model or G.qwen(3, dt, backend), G.ANH, 2
    x, y = G.dau_vao(rng, luoi, dt, trai), [5, 9, 11, 7, G.EOS]
    r.prompt, r.gold_ids = lambda k: x, lambda k: y
    return C.Mau(r, (0, 0)), x


@ca(4, "A tính lại = attention thật (eager) ở ba tầng, có và không có padding trái, sdpa lẫn eager; phần O tái tạo khớp", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    from ah1_moc import Moc
    te = 0.
    for trai in (0, 5):
        for be in ("sdpa", "eager"):
            u, x = mau(G, C, random.Random(4), [1, 6, 4], torch.float32, trai, be)
            m, giu = u.moc(kiem=True), {}
            cu = Moc.hang
            Moc.hang = lambda s, i, z, c: giu.setdefault(i, cu(s, i, z, c))
            try:
                u.logits(m)
            finally:
                Moc.hang = cu
            u2, _ = mau(G, C, random.Random(4), [1, 6, 4], torch.float32, trai, "eager")
            full = dict(x, input_ids=torch.cat([x["input_ids"], torch.tensor([u.ids[:-1]])], 1))
            for a, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                full[a] = torch.cat([x[a], torch.full((1, len(u.ids) - 1), v)], 1)
            with torch.no_grad():
                at = u2.R.model(**full, output_attentions=True, use_cache=False).attentions
            for i in (2, 3, 4):
                r, a, _ = giu[i]
                assert r == ([u.L - 1] if i < 4 else list(range(u.L, u.L + len(u.ids) - 1)))
                te = max(te, gan(a, at[i][0][:, r], 1e-5))
                if trai:
                    assert a[..., :trai].abs().max() == 0
            assert set(m.lech_O) == {2, 3, 4} and max(m.lech_O.values()) < 1e-5
            gan(m.P.sum(1), torch.ones(8), 1e-6)
    return f"lệch lớn nhất {te:.1e}"


@ca(4, "y₁ không đổi, y₂ đổi; thay hậu tố không đổi P hay logits hàng trước; mỗi hàng teacher = forward đúng tiền tố, cả khi có can thiệp", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, _ = mau(G, C, random.Random(8), [1, 4, 8], torch.float64)
    W = T.onehot([0, 5, 2, 7], 8).double()
    nen = u.logits()
    for n in T.NHANH[1:]:
        mo = u.moc(nhanh=n, W=W, lam=.6)
        l = u.logits(mo)
        assert torch.equal(l[0], nen[0]) and (l[1:] - nen[1:]).abs().amax(1).min() > 1e-6 and mo.n_sua == len(u.ids) - 1
        for t in range(1, len(u.ids) + 1):
            gan(u.logits(u.moc(nhanh=n, W=W, lam=.6), n=t)[-1], l[t - 1], 1e-9)
        cu, P = u.ids, mo.P
        u.ids = cu[:2] + [33, 44, 2]
        mo2 = u.moc(nhanh=n, W=W, lam=.6)
        l2 = u.logits(mo2)
        u.ids = cu
        gan(mo2.P, P, 1e-12), gan(l2[:3], l[:3], 1e-9)
        assert (l2[3] - l[3]).abs().max() > 1e-6


@ca(4, "sinh có bộ nhớ đệm KV dưới OWN/COMMON khớp teacher forcing trên chính chuỗi đó; token đầu không đổi", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    khac = 0
    for sd in range(6):
        u, x = mau(G, C, random.Random(sd), G.LUOI[sd % 3], torch.float64)
        W = T.onehot([sd % 8, 3, 6, 1], 8).double()
        kw = dict(max_new_tokens=6, min_new_tokens=6, do_sample=False, use_cache=True, repetition_penalty=1., pad_token_id=0, return_dict_in_generate=True)
        with torch.no_grad():
            goc = u.R.model.generate(**x, **kw).sequences[0, u.L:].tolist()
            for n in T.NHANH[1:]:
                mo = u.moc(nhanh=n, W=W, lam=.9)
                tho = []                                              # logits thô tại lm_head; generate trả bản đã ép FP32
                h = u.R.model.lm_head.register_forward_hook(lambda _, i, o: tho.append(o[0, -1:]))
                with mo:
                    o = u.R.model.generate(**x, **kw)
                h.remove()
                s = o.sequences[0, u.L:].tolist()
                assert mo.n_sua == 5 and s[0] == goc[0]
                khac += s != goc
                u.ids = s
                gan(torch.cat(tho), u.logits(u.moc(nhanh=n, W=W, lam=.9)), 1e-8)
    return f"{khac}/12 chuỗi khác nền"


@ca(4, "tháo móc sau lượt thường và sau ngoại lệ; hai ảnh liên tiếp trên cùng một móc không lẫn P", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    dem = lambda: sum(len(m._forward_hooks) + len(m._forward_pre_hooks) for m in u.R.model.modules())
    truoc, nen = dem(), u.logits()
    u.logits(u.moc(nhanh="OWN", W=T.onehot([0] * 4, 8), lam=.5))
    assert dem() == truoc
    try:
        u.logits(u.moc(nhanh="OWN", W=torch.full((4, 8), float("nan")), lam=.5))
        raise AssertionError("không dừng")
    except SystemExit as e:
        assert "NaN/Inf" in str(e)
    assert dem() == truoc and torch.equal(u.logits(), nen)
    a, b = (G.dau_vao(random.Random(s), [1, 4, 6], chu=(9, 9)) for s in (11, 12))
    I, L = (a["input_ids"][0] == G.ANH).nonzero()[:, 0], a["input_ids"].shape[1]
    from ah1_moc import Moc
    P = []
    with torch.no_grad(), Moc(u.R.model, I, L) as mo:
        for z in (a, b, a):
            u.R.model.generate(**z, max_new_tokens=3, min_new_tokens=3, do_sample=False, pad_token_id=0)
            P.append(mo.P.clone())
    with torch.no_grad(), Moc(u.R.model, I, L) as mo:
        u.R.model.generate(**b, max_new_tokens=3, min_new_tokens=3, do_sample=False, pad_token_id=0)
    assert torch.equal(P[0], P[2]) and (P[0] - P[1]).abs().max() > 1e-4 and torch.equal(P[1], mo.P)


@ca(4, "sai số ô ảnh, padding phải, cửa sổ trượt, N quá nhỏ: đều dừng", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    from ah1_moc import tang
    assert tang(36) == ((12, 18), 24) and tang(6) == ((2, 3), 4)
    dung(lambda: tang(2), "tầng")
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    x["attention_mask"][0, -1] = 0
    dung(lambda: C.Mau(u.R, (0, 0)), "padding phải")
    x["attention_mask"][0, -1] = 1
    x["input_ids"][0, 5] = 9
    dung(lambda: C.Mau(u.R, (0, 0)), "≠ lưới")
    u, x = mau(G, C, random.Random(1), [1, 4, 6], torch.float32)
    u.R.model.model.language_model.layers[4].self_attn.sliding_window = 8
    dung(lambda: u.logits(u.moc()), "cửa sổ trượt")
    u.R.model.model.language_model.layers[4].self_attn.sliding_window = None
    assert not any(m._forward_hooks or m._forward_pre_hooks for m in u.R.model.model.language_model.layers.modules())


# ── 5 · fold, nhật ký, quy tắc đọc ──────────────────────────────────────────────────
def bo(tin=0., nhieu=1., n=300, R=6, H=8, seed=5, rieng=0.):
    """M giả: nhiễu theo khoá + tín hiệu chung ở nguồn (r·3 mod 2H); cột nào cũng có tổng 0 theo đầu nhận."""
    rng = random.Random(seed)
    ks = [(i, 0) for i in range(n)]
    pkg = {k: f"g{k[0] % 60}" for k in ks}
    fo = D.fold_of(pkg.values())
    M = {}
    for k in ks:
        m = [[rng.gauss(0, nhieu) + (tin if s == r * 3 % (2 * H) else 0) for s in range(2 * H)] for r in range(R)]
        tb = [sum(c) / R for c in zip(*m)]
        M[k] = [[v - t for v, t in zip(h, tb)] for h in m]
    task = dict(B=ks, pkg=pkg, fold={k: fo[pkg[k]] for k in ks}, touch={k for k in ks if k[0] % 2})
    Wf = S.ngoai_fold(M, task["fold"])
    B2 = {k: dict(M=M[k], J=-1.) for k in ks}
    B3 = {}
    for k in ks:
        d = .05 * S.d_cua(M[k], Wf[task["fold"][k]]["W"])
        B3[k] = dict(J=dict(OFF=-1., OWN=-1 + d + rieng, COMMON_MATCHED=-1. + rieng), khac=.5)
    return M, task, Wf, B2, B3, H


@ca(5, "đổi M và nhãn của fold giữ lại: W của fold đó bất biến, W fold khác đổi; mỗi khoá đúng một lần ngoài fold")
def _():
    M, t, Wf, *_ = bo()
    assert sum(300 - Wf[f]["n_chon"] for f in Wf) == 300
    for f in range(5):
        M2 = {k: ([[1e3 * (s == 1) for s in range(16)] for _ in v] if t["fold"][k] == f else v) for k, v in M.items()}
        W2 = S.ngoai_fold(M2, t["fold"])
        assert W2[f]["W"] == Wf[f]["W"] and W2[f]["hash_khoa_chon"] == Wf[f]["hash_khoa_chon"] and W2[f]["d_trong_tap_chon"] == Wf[f]["d_trong_tap_chon"]
        assert all(W2[g]["W"] != Wf[g]["W"] for g in range(5) if g != f)
    assert S.chon([[[1., 2., 2.], [0., 0., 0.]]]) == [1, 0]


@ca(5, "nhiễu thuần: trong tập chọn dương rõ nhưng ngoài fold không; tín hiệu cài sẵn: REVIEW_ONLY")
def _():
    trong, ngoai = [], []
    for sd in range(12):
        M, t, Wf, B2, B3, H = bo(seed=sd)
        o = S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 400)
        trong += o["d_trong_tap_chon"]
        ngoai.append(o["d_ngoai_fold"])
        assert o["doc_ket_qua"][0] != "REVIEW_ONLY", (sd, o["doc_ket_qua"])
    assert min(trong) > .2 and abs(sum(ngoai) / 12) < .1, (min(trong), ngoai)
    M, t, Wf, B2, B3, H = bo(tin=.5)
    o = S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 400)
    assert o["doc_ket_qua"][0] == "REVIEW_ONLY" and o["hoan_vi"]["so_duoi"] == 100, o["doc_ket_qua"]
    assert abs(o["nhom"]["cả tập B"]["Δghép"]["tb"] - o["nhom"]["cả tập B"]["Δdự đoán bậc một"]["tb"]) < 1e-12
    assert S.tong_ket(B2, Wf, B3, t, .05, H, 10., 50)["doc_ket_qua"][0] == "NUMERICALLY_UNRESOLVED"
    _, t, Wf, B2, B3, H = bo(tin=.5, rieng=-.5)
    assert S.tong_ket(B2, Wf, B3, t, .05, H, 1e-6, 50)["doc_ket_qua"][0] == "NO_PILOT_SIGNAL"
    return f"nhiễu thuần: trong tập chọn nhỏ nhất {min(trong):+.2f}, ngoài fold trung bình {sum(ngoai) / 12:+.3f}"


@ca(5, "hoán vị: đúng seed 2812+1000f+j, giữ trong tầng, tái lập được; W mọi hàng cùng nguồn thì mọi hoán vị cho 0")
def _():
    M, t, Wf, *_, H = bo(tin=.5)
    W = {f: Wf[f]["W"] for f in Wf}
    a = S.hoan_vi(M, t["fold"], W, H)
    assert a == S.hoan_vi(M, t["fold"], W, H) and len(set(a)) > 90
    j, tong = 17, 0.
    for f in range(5):
        r = random.Random(2812 + 1000 * f + j)
        p = list(range(H))
        r.shuffle(p)
        p2 = list(range(H))
        r.shuffle(p2)
        for k in M:
            if t["fold"][k] == f:
                tong += sum(M[k][i][p[s] if s < H else H + p2[s - H]] for i, s in enumerate(W[f]))
    gan(a[j], tong / len(M), 1e-12)
    assert max(map(abs, S.hoan_vi(M, t["fold"], {f: [3] * 6 for f in range(5)}, H))) < 1e-12


@ca(5, "quy tắc đọc §5: từng nhánh nhãn; KTC theo package khớp cách tính trực tiếp")
def _():
    tot = dict(ghep=1., nen=1., d=1., lo_ghep=.1, lo_nen=.1, p95=.5, bo_fold=[1.] * 5, nhieu=.01)
    g = lambda **k: S.doc(**{**tot, **k})[0]
    assert g() == "REVIEW_ONLY"
    assert {g(lo_ghep=-.1), g(lo_nen=0.), g(d=-1.), g(d=.4), g(bo_fold=[1, 1, -.1, 1, 1])} == {"INCONCLUSIVE"}
    assert {g(ghep=.005), g(nen=.005), g(ghep=-.005)} == {"NUMERICALLY_UNRESOLVED"}
    assert {g(ghep=-1.), g(nen=-1.), g(ghep=.005, nen=-1.)} == {"NO_PILOT_SIGNAL"}
    ks = [(i, 0) for i in range(30)]
    X, pkg = {"a": {k: float(k[0] % 7) for k in ks}}, {k: str(k[0] % 4) for k in ks}
    r, npk = S.ktc(X, ks, pkg, 300)
    rng, v, cum = random.Random(2812), [], {}
    for k in ks:
        cum.setdefault(pkg[k], []).append(X["a"][k])
    for _ in range(300):
        z = [cum[p] for p in rng.choices(sorted(cum), k=4)]
        v.append(sum(map(sum, z)) / sum(map(len, z)))
    v.sort()
    assert npk == 4 and v[7] <= r["a"][0] <= v[8] and v[291] <= r["a"][1] <= v[292]


@ca(5, "nhật ký: trùng khoá, dòng cụt, sai manifest, dòng hỏng; resume khác cấu hình; thiếu khoá ⇒ INCOMPLETE; W sửa tay ⇒ INVALID")
def _():
    with tempfile.TemporaryDirectory() as t:
        p, r = Path(t) / "b2_0of1.jsonl", lambda i, ms="a": json.dumps(dict(k=[i, 0], ms=ms)) + "\n"
        p.write_text(r(1) + r(2))
        assert set(D.doc_nk([p], "a")) == {(1, 0), (2, 0)}
        for nd, chu in ((r(1) + r(1), "trùng khoá"), (r(1) + r(2)[:9], "bị cắt"), (r(1) + r(2, "b"), "manifest khác"), (r(1) + "{x\n" + r(2), "hỏng")):
            p.write_text(nd)
            dung(lambda: D.doc_nk([p], "a"), chu)
        p.write_text(r(1) + r(2)[:9])
        with contextlib.redirect_stdout(io.StringIO()):
            assert set(D.doc_nk([p], "a", True)) == {(1, 0)}
        assert p.read_text() == r(1)
        o = Path(t) / "x"
        h = D.manifest(o, dict(a=1, b=[1]), False)
        dung(lambda: D.manifest(o, dict(a=1, b=[1]), False), "ĐÃ CÓ")
        dung(lambda: D.manifest(o, dict(a=2, b=[1]), True), "MANIFEST KHÁC lượt cũ ở: a")
        assert D.manifest(o, dict(a=1, b=[1]), True) == h
    M, t, Wf, B2, B3, H = bo()
    k = next(iter(B3))
    dung(lambda: S.tong_ket(B2, Wf, {a: b for a, b in B3.items() if a != k}, t, .05, H, 0, 10), "INCOMPLETE")
    W2 = json.loads(json.dumps(Wf))
    W2 = {int(a): b for a, b in W2.items()}
    W2[0]["W"][0] ^= 1
    dung(lambda: S.tong_ket(B2, W2, B3, t, .05, H, 0, 10), "INVALID")


@ca(5, "CLI: không đối số chỉ in trợ giúp; lệnh B thật không có cờ duyệt thì từ chối; nhầm giả với thật thì dừng; không ghi vào REPO", "repo")
def _(repo):
    import ah1
    def chay(*a):
        cu, sys.argv = sys.argv, ["ah1.py", *a]
        o = io.StringIO()
        try:
            with contextlib.redirect_stdout(o):
                ah1.main()
        finally:
            sys.argv = cu
        return o.getvalue()
    assert "usage" in chay()
    with tempfile.TemporaryDirectory() as t:
        for n in ("probe", "measure", "replay"):
            dung(lambda: chay(n, "--repo", repo, "--out", t + "/r"), "CHƯA DUYỆT")
        dung(lambda: chay("measure", "--fixture", "--out", t + "/r"), "--fixture chỉ đi với")
        assert not (Path(t) / "r").exists()
        Path(t, "manifest.json").write_text(json.dumps(dict(fixture=True)))
        dung(lambda: chay("summarize", "--repo", repo, "--run", t), "nhầm dữ liệu giả")
    dung(lambda: chay("audit", "--repo", repo, "--out", repo + "/runs/x"), "KHÔNG ghi vào REPO")
    dung(lambda: D.outside(Path(repo) / ".." / Path(repo).resolve().name / "x", repo), "KHÔNG ghi vào REPO")


@ca(5, "audit thật 17/17; sửa một byte, trùng khoá, mất khoá, đổi package đều bị bắt", "repo")
def _(repo):
    x = D.load(repo)
    assert len(D.audit(x)) == 17 and all(r[3] == "PASS" for r in D.audit(x))
    ln = (Path(repo) / D.TRAIN).read_text(encoding="utf-8").splitlines(True)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "t.jsonl"
        def thu(v):
            p.write_text("".join(v), encoding="utf-8")
            return [r[0] for r in D.audit(D.load(repo, train=p)) if r[3] != "PASS"]
        assert thu(ln) == []
        assert thu([ln[0].replace('"goal": "', '"goal": "x', 1)] + ln[1:]) == ["SHA-256 train_v3.jsonl"]
        r = json.loads(ln[0])
        r["package"] = "goi.moi"
        assert "T: số bước, package, fold" in thu([json.dumps(r) + "\n"] + ln[1:])
        dung(lambda: thu(ln + ln[:1]), "trùng khoá")
        dung(lambda: thu(ln[1:]), "lệch 1 khoá")
    t = D.task(repo)
    assert len(t["B"]) == 999 and (638, 0) not in t["B"] and set(t["view"][t["B"][0]]) == {"image", "goal", "history"}


# ── 6 · Qwen tí hon ─────────────────────────────────────────────────────────────────
@ca(6, "OFF và λ=0 trùng tuyệt đối đường không móc (FP32, sdpa và eager); W mọi hàng giống nhau ⇒ OWN = COMMON; nguồn tắt hết ⇒ về nền", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    for be in ("sdpa", "eager"):
        u, _ = mau(G, C, random.Random(2), [1, 4, 8], torch.float32, 0, be)
        nen, W = u.logits(), T.onehot([1, 2, 3, 4], 8)
        for kw in (dict(), dict(nhanh="OFF"), dict(nhanh="OWN", W=W, lam=0.), dict(nhanh="COMMON_MATCHED", W=W, lam=0.)):
            assert torch.equal(u.logits(u.moc(**kw)), nen), kw
        assert torch.equal(u.logits(u.moc(grad=True)).detach(), nen)
    u, _ = mau(G, C, random.Random(2), [1, 4, 8], torch.float64)
    nen = u.logits()
    a, b = (u.logits(u.moc(nhanh=n, W=T.onehot([5] * 4, 8).double(), lam=.8)) for n in T.NHANH[1:])
    gan(a, b, 1e-10)
    assert (a - nen).abs().max() > 1e-4
    cu = T.nguon
    T.nguon = lambda a: cu(a * 0)
    try:
        assert torch.equal(u.logits(u.moc(nhanh="OWN", W=T.onehot([5] * 4, 8).double(), lam=.8)), nen) and u.grad(1.)[2] is None
    finally:
        T.nguon = cu


@ca(6, "hoán vị query head trong nhóm KV ở tầng nguồn và tầng nhận: logits không đổi, M hoán vị theo, OWN với W hoán vị theo cũng không đổi", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G, ah1_math as T
    u, _ = mau(G, C, random.Random(6), [1, 6, 4], torch.float64)
    W = T.onehot([0, 3, 5, 6], 8).double()
    ld = lambda: [u.logits(), u.logits(u.moc(nhanh="OWN", W=W2, lam=.5)), u.grad(1.)[2]]
    W2 = W
    a = ld()
    ph = {2: [1, 0, 2, 3], 3: [0, 1, 3, 2], 4: [1, 0, 3, 2]}
    for i, p in ph.items():
        at, c = u.R.model.model.language_model.layers[i].self_attn, torch.cat([torch.arange(8) + 8 * h for h in p])
        at.q_proj.weight.data, at.q_proj.bias.data, at.o_proj.weight.data = at.q_proj.weight.data[c], at.q_proj.bias.data[c], at.o_proj.weight.data[:, c]
    cot = ph[2] + [4 + v for v in ph[3]]
    W2 = W[ph[4]][:, cot]
    b = ld()
    gan(a[0], b[0], 1e-10), gan(a[1], b[1], 1e-10), gan(a[2][ph[4]][:, cot], b[2], 1e-10)
    assert (a[2] - b[2]).abs().max() > 1e-4


@ca(6, "đường B1→B2→B3→tổng kết trên mô hình giả: chia hai shard, cắt giữa chừng rồi resume cho đúng số của lượt liền mạch", "qwen")
def _():
    import torch
    import ah1_chay as C, ah1_gia as G
    R = G.RGia(20)
    t = G.tac_vu(R, 12)
    bo_giay = lambda d: {k: {a: b for a, b in v.items() if a != "giay"} for k, v in d.items()}
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
        p = [Path(td) / f"b2_{i}.jsonl" for i in range(4)]
        C.do_M(R, t, t["B"], p[0], "m", C.CFG)
        for i in range(2):
            C.do_M(R, t, t["B"][i::2], p[1 + i], "m", C.CFG)
        a = D.doc_nk(p[:1], "m")
        assert bo_giay(a) == bo_giay(D.doc_nk(p[1:3], "m"))
        raw = p[0].read_bytes()
        p[3].write_bytes(raw[:len(raw) // 2])
        xong = D.doc_nk([p[3]], "m", True)
        assert 0 < len(xong) < 20
        assert C.do_M(R, t, t["B"], p[3], "m", C.CFG, xong) == 20 - len(xong)
        assert bo_giay(D.doc_nk([p[3]], "m")) == bo_giay(a)
        assert all(a[k]["cot"] < 1e-6 and a[k]["g_max"] > 0 for k in a)
        W = {f: v["W"] for f, v in S.ngoai_fold({k: v["M"] for k, v in a.items()}, t["fold"]).items()}
        C.replay(R, t, t["B"], W, {k: a[k]["J"] for k in a}, Path(td) / "b3_a.jsonl", "m", C.CFG)
        C.replay(R, t, t["B"], W, None, Path(td) / "b3_b.jsonl", "m", C.CFG)
        x, y = (D.doc_nk([Path(td) / f"b3_{i}.jsonl"], "m") for i in "ab")
        assert x == y and all(v["J"]["OWN"] != v["J"]["COMMON_MATCHED"] for v in x.values())
        t["grid"][t["B"][3]] = [1, 2, 2]
        dung(lambda: C.do_M(R, t, t["B"], Path(td) / "z.jsonl", "m", C.CFG), "INCOMPLETE: lưới lệch")
    q = C.khoa_probe(R, t)
    dai = max(R.do_dai(k) for k in t["B"])
    assert q[:8] == t["B"][:8] and (len(q) == 8 or q[8] == min(k for k in t["B"] if R.do_dai(k) == dai))


def main(repo, phan="0/1"):
    i, n = (int(v) for v in phan.split("/"))
    co = {"": True, "repo": bool(repo)}
    try:
        import torch
        torch.set_num_threads(2)
        co["torch"] = True
        import transformers.models.qwen2_5_vl.modeling_qwen2_5_vl
        co["qwen"] = True
        print(f"[selftest] phần {phan} · torch {torch.__version__} · transformers {transformers.__version__}", flush=True)
    except ImportError as e:
        print(f"[selftest] thiếu thư viện: {e}", flush=True)
    dem = dict(PASS=0, FAIL=0, BLOCKED=0)
    for muc, ten, f, can in CA[i::n]:
        t = time.time()
        if not co.get(can):
            kq, chu = "BLOCKED_REPO" if can == "repo" else "BLOCKED_DEPENDENCY", ""
        else:
            try:
                chu = f(repo) if can == "repo" else f()
                kq = "PASS"
            except (Exception, SystemExit) as e:
                kq, chu = "FAIL", f"{type(e).__name__}: {e}"
        dem[kq.split("_")[0]] += 1
        print(f"{kq} §4.{muc} {ten}" + (f" · {chu}" if chu else "") + f" · {time.time() - t:.1f} s", flush=True)
    print(f"[selftest] phần {phan}: " + " · ".join(f"{a} {b}" for a, b in dem.items()), flush=True)
    if dem["FAIL"]:
        raise SystemExit(1)
