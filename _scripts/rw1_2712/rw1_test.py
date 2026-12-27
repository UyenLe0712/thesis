# -*- coding: utf-8 -*-
"""RW1 · tự kiểm A8. Mỗi ca trả chuỗi số thực đã đo; ca hỏng ném AssertionError."""
import hashlib, inspect, json, math, random, shutil, sys, tempfile, time
from pathlib import Path
import torch
import rw1_core as C
import rw1_data as D
import rw1_fake as F
import rw1_probe as P
import rw1_sum as S
import rw1_window as W

T = []


def ca(nhom, ten):
    def f(g):
        T.append((nhom, ten, g))
        return g
    return f


def stops(f, chu):
    try:
        f()
    except SystemExit as e:
        assert chu in str(e), f"dừng sai lý do: {e}"
        return str(e)[:90]
    raise AssertionError(f"KHÔNG dừng ở ca {chu}")


t64 = lambda x: torch.tensor(x, dtype=torch.float64)


# ── toán ────────────────────────────────────────────────────────────────────────────
def oracle(b, A, pi, g, rho, eps):
    """Đáp án độc lập: số thực Python, dạng Jeffrey p1 = (1−η)·b + η·Σ_z π(z)·P(v|z)."""
    n, Z = len(b), len(pi)
    A = [[(1 - eps) * x + eps / Z for x in r] for r in A]
    q = [math.fsum(b[v] * A[v][z] for v in range(n)) for z in range(Z)]
    J = [math.fsum(pi[z] * b[v] * A[v][z] / q[z] for z in range(Z)) for v in range(n)]
    m = max(abs(J[v] / b[v] - 1) for v in range(n))
    eta = 0.0 if m <= 1e-7 else g * min(1.0, rho / m)
    return [(1 - eta) * b[v] + eta * J[v] for v in range(n)]


@ca("toán", "ví dụ số của A8")
def _():
    b, A = t64([.55, .45]), t64([[.1, .9], [.9, .1]])
    out = []
    for pi, want in (([.8, .2], [.4375, .5625]), ([.46, .54], [.55, .45]), ([.2, .8], [.6625, .3375])):
        f = C.fuse(b, A, t64(pi), 1.0, eps_mix=0.0)
        p = b * f["mult"]
        assert (p - t64(want)).abs().max() < 1e-12, (pi, p)
        v, _i = C.decide(torch.log(t64([1e-30, .55, .45])), [1, 2], torch.log(A), torch.log(t64(pi)), 1.0)
        assert v == (2 if pi[0] == .8 else 1)
        out.append([round(x, 6) for x in p.tolist()] + [f"ID {v}"])
    for pi in ([.8, .2], [.01, .99], [1., 0.]):
        assert torch.equal(C.fuse(b, t64([[.5, .5]] * 2), t64(pi), 1.0, eps_mix=0.0)["mult"], torch.ones(2).double())
    s = torch.log(t64([.8 * .55, .8 * .45, .2]))
    bb, M, _lc, _r = C.split_logits(s, [0, 1])
    p = torch.cat([M * bb * C.fuse(bb, A, t64([.8, .2]), 1.0, eps_mix=0.0)["mult"], t64([.2])])
    assert (p - t64([.35, .45, .2])).abs().max() < 1e-12
    return f"{out} · M={float(M):.3f} → {[round(x, 6) for x in p.tolist()]}"


@ca("toán", "1.200 ca ngẫu nhiên so đáp án FP64 độc lập, seed 101")
def _():
    rng = random.Random(101)
    sai = tong = tile = hv = 0.0
    n_g0 = n_r0 = n_lech = n_vh = n_giong = n_cap = 0
    for i in range(1200):
        n, Z = rng.randint(2, 16), rng.randint(2, 60)

        def dist(k, a):
            x = [rng.gammavariate(a, 1) + 1e-12 for _ in range(k)]
            s = math.fsum(x)
            return [v / s for v in x]
        a = rng.choice([.05, .3, 1, 5])
        n_lech += a == .05
        b, A, pi = dist(n, rng.choice([.3, 1, 5])), [dist(Z, a) for _ in range(n)], dist(Z, a)
        if i % 10 == 3:
            A = [A[0]] * n
            n_giong += 1
        if i % 10 == 4:
            pi = [1.0 if z == Z // 2 else 0.0 for z in range(Z)]
        g, rho = (0.0 if i % 10 == 1 else rng.random()), (0.0 if i % 10 == 2 else .25)
        n_g0 += g == 0
        n_r0 += rho == 0
        want = oracle(b, A, pi, g, rho, 1e-6)
        kw = {}
        tA, tp = torch.tensor(A), torch.tensor(pi)
        if i % 5 == 0:                                               # chèn ô vô hiệu với giá trị rác
            tA, tp = torch.cat([tA, torch.full((n, 3), .7)], 1), torch.cat([tp, torch.full((3,), .9)])
            kw["valid"] = torch.tensor([True] * Z + [False] * 3)
            n_vh += 1
        tb = torch.tensor(b)
        f = C.fuse(tb, tA, tp, torch.tensor(g), rho, **kw)
        assert f["mult"].dtype == torch.float32
        p = (tb * f["mult"]).tolist()
        sai = max(sai, max(abs(x - y) for x, y in zip(p, want)))
        tong = max(tong, abs(math.fsum(p) - 1))
        tile = max(tile, float((f["mult"] - 1).abs().max()))
        n_cap += f["cap"]
        if g == 0 or rho == 0:
            assert torch.equal(f["mult"], torch.ones(n))
        if i % 10 == 3:
            assert (f["mult"] - 1).abs().max() < 1e-6
        if not kw:
            o = torch.randperm(Z, generator=torch.Generator().manual_seed(i))
            hv = max(hv, float((tb * C.fuse(tb, tA[:, o], tp[o], torch.tensor(g), rho)["mult"] - tb * f["mult"]).abs().max()))
    assert sai <= 1e-5 and tong <= 1e-5 and tile <= .25 + 1e-6 and hv <= 1e-5
    return (f"sai số max {sai:.2e} · |tổng−1| {tong:.2e} · |tỉ số−1| max {tile:.6f} · hoán vị ô {hv:.2e} · g=0 {n_g0} · rho=0 {n_r0} · "
            f"lệch {n_lech} · ô vô hiệu {n_vh} · hàng A giống nhau {n_giong} · chạm giới hạn {n_cap}")


@ca("toán", "logit ngoài C không đổi, C rỗng/một ID, hoà điểm, lỗi số, mặt nạ")
def _():
    A, pi = torch.log(t64([[.1, .9], [.9, .1]])), torch.log(t64([.8, .2]))
    s = torch.log(torch.tensor([.55, .45, 1e-9]))
    assert C.decide(s, [], A[:0], pi, 1.)[0] == 0 and C.decide(s, [0], A[:1], pi, 1.)[0] == 0
    assert C.decide(s, [0, 1], A, pi, 1.)[0] == 1
    assert C.decide(s, [1, 2], A, pi, 1.)[0] == 0                    # argmax nền ngoài C
    # ngoài C vượt lên hoặc hoà sau hiệu chỉnh → giữ nền
    x = torch.log(t64([.40, .30, .39]))
    assert C.decide(x, [0, 1], A, pi, 1.)[0] == 0
    assert W.choose(0, [0, 1], {0: 1.0, 1: 2.0}, 2.0) == 0 and W.choose(0, [0, 1], {0: 2.0, 1: 2.0}, 0.) == 0
    assert W.choose(0, [0, 1], {0: 1.0, 1: 2.0}, 1.9) == 1
    # nền vốn hoà: theo đúng argmax của nền
    h = torch.tensor([1., 1., 0.])
    assert C.decide(h, [0, 1], torch.log(t64([[.5, .5]] * 2)), pi, 1.)[0] == int(h.argmax())
    # mặt nạ -inf ngoài C hợp lệ
    assert C.decide(torch.tensor([.5, .4, -math.inf]), [0, 1], A, pi, 1.)[0] == 1
    loi = []
    for lA, lp, g in ((A * float("nan"), pi, 1.), (A, pi * float("nan"), 1.), (A, pi, float("nan"))):
        v, i = C.decide(s, [0, 1], lA, lp, g)
        assert v == 0 and "loi" in i
        loi.append(i["loi"])
    v, i = C.decide(torch.tensor([.5, -math.inf, .1]), [0, 1], A, pi, 1.)
    assert v == 0 and "loi" in i
    loi.append(i["loi"])
    for bad in ([math.nan, 1.], [math.inf, 1.], [-math.inf, -math.inf]):
        try:
            C.decide(torch.tensor(bad), [0, 1], A, pi, 1.)
            raise AssertionError("logit nền hỏng không bị chặn")
        except C.BaseLogitErr:
            pass
    try:
        C.fuse(torch.tensor([.5, .5]).half(), A.exp().half(), pi.exp().half(), 1.)
        raise AssertionError("nhận FP16")
    except C.NumErr:
        pass
    return f"lỗi được ghi và trả nền: {loi} · 3 dạng logit nền hỏng bị dừng · FP16 bị từ chối"


@ca("toán", "biên đổi ID ln(5/3): giữ ca đúng ngưỡng, không ca nào vượt biên đổi được")
def _():
    rng = torch.Generator().manual_seed(101)
    doi = vuot = 0
    for i in range(4000):
        gap = float(torch.rand(1, generator=rng)) * 1.0
        n, Z = 2 + i % 5, 6
        s = torch.full((n + 2,), -30.0).double()
        s[0], s[1] = 0., -gap
        s[2:n] = -3.0
        A = torch.randn(n, Z, generator=rng).double() * 8
        v, _i = C.decide(s, list(range(n)), A, torch.randn(Z, generator=rng).double() * 8, 1.)
        doi += v != 0
        vuot += v != 0 and gap > W.LN53
    assert vuot == 0 and doi > 0
    assert S.in_margin(W.LN53) and S.in_margin(10. - (10. - W.LN53)) and not S.in_margin(W.LN53 + 1e-4)
    return f"{doi}/4000 ca đổi ID, 0 ca có khoảng cách > {W.LN53:.9f}"


@ca("toán", "vùng ô theo hộp, tâm ô")
def _():
    g = [1, 8, 6]
    a = C.region([0, 0, 90, 90], 300, 400, g)
    assert a.nonzero().flatten().tolist() == [0] and len(a) == 12
    b = C.region([90, 90, 110, 110], 300, 400, g)
    assert b.nonzero().flatten().tolist() == [0, 1, 3, 4] and abs(float(b.sum()) - 1) < 1e-6
    c = C.region([100, 100, 200, 200], 300, 400, g)                  # chạm cạnh, diện tích giao 0 thì không tính
    assert c.nonzero().flatten().tolist() == [4]
    d = C.region([5, 5, 20, 20], 300, 400, g)
    assert torch.equal(a, d)                                         # hai hộp không giao vẫn trùng ô
    for h in ([10, 10, 10, 20], [0, 0, 301, 5], [5, 5, 1, 9], None):
        try:
            C.region(h, 300, 400, g)
            raise AssertionError(h)
        except ValueError:
            pass
    xy = C.centers(g)
    assert torch.allclose(xy[0], torch.tensor([1 / 6, 1 / 8])) and torch.allclose(xy[4], torch.tensor([.5, 3 / 8]))
    return "4 hộp hợp lệ, 4 hộp hỏng bị loại, raster theo hàng"


# ── tách thông tin, đường sinh giả ───────────────────────────────────────────────────
def heads(seed=101):
    torch.manual_seed(seed)
    return C.PHead(F.H), C.AHead(F.H)


def hook_heads(R, ctx, PH, AH):
    xy = C.centers(R.grid)

    def f(prefix, cand):
        with torch.no_grad():
            lt, lpi = PH(ctx["h"], ctx["V"])
            return AH(AH.prefix(R.table[prefix]), R.table[cand], ctx["V"], xy), lpi, float(torch.sigmoid(lt))
    return f


@ca("tách thông tin", "đổi goal: A không đổi, P đổi; A không có tham số h/goal/π")
def _():
    R, recs, *_r = F.fixture()
    PH, AH = heads()
    v = P.view(recs[0])
    c1, c2 = R.prompt(v), R.prompt(dict(v, goal="mục tiêu khác"))
    pre, cand = [2, 6, 7], [8, 10, 11]
    a1, p1, g1 = hook_heads(R, c1, PH, AH)(pre, cand)
    a2, p2, g2 = hook_heads(R, c2, PH, AH)(pre, cand)
    assert torch.equal(a1, a2) and not torch.allclose(p1, p2) and g1 != g2
    ts = list(inspect.signature(AH.forward).parameters)
    assert ts == ["state", "E_cand", "V", "xy"]
    st = AH.prefix(R.table[pre])
    s0 = st.clone()
    AH(st, R.table[cand], c1["V"], C.centers(R.grid))
    assert torch.equal(st, s0)
    one = torch.cat([AH(st, R.table[[c]], c1["V"], C.centers(R.grid)) for c in cand])
    assert torch.allclose(one, a1, atol=1e-6)
    return f"|ΔA| 0 · max|Δlog π| {float((p1 - p2).abs().max()):.3f} · g {g1:.3f} → {g2:.3f} · tham số A {ts} · trạng thái không bị ứng viên cập nhật"


@ca("tách thông tin", "nhãn bẫy trong bản ghi không đổi đường sinh; không chèn <TARGET>")
def _():
    R, recs, *_r = F.fixture()
    for r in recs:
        a = P.greedy_row(R, r)
        x = dict(r, action=dict(action_type="BẪY", x=1), box=[9, 9, 9, 9], target_instruction="Click on BẪY", desc="BẪY", exec=1)
        b = P.greedy_row(R, x)
        assert a == b
    assert set(P.view(recs[0])) == {"image", "goal", "history"}
    assert "<TARGET>" not in "".join(inspect.getsource(m) for m in (P, C, W))
    return f"{len(recs)}/{len(recs)} trace trùng tuyệt đối"


@ca("đường sinh giả", "tắt mô-đun khớp ID nền; g=0 khớp nền")
def _():
    R, recs, *_r = F.fixture()
    n = 0
    for r in recs:
        c = R.prompt(P.view(r))
        base = R.greedy(c)[0]
        off = R.greedy(c, lambda p, s: int(s.argmax()))[0]
        z = R.greedy(c, P.Rewriter(R, lambda p, cc: (torch.randn(len(cc), 12), torch.randn(12), 0.0)))[0]
        assert base == off == z
        n += len(base)
    return f"{len(recs)} câu, {n} ID trùng"


@ca("đường sinh giả", "ép đổi đúng một lần, token sau theo tiền tố mới, reset giữa hai câu")
def _():
    R, recs, *_r = F.fixture()
    goi = []

    def ep(prefix, cand):                                            # dồn vùng về phía ứng viên Notifications
        goi.append(len(prefix))
        A = torch.full((len(cand), 12), -9.)
        for i, v in enumerate(cand):
            A[i, 1 if v == F.ID[" Notifications"] else 0] = 9.
        pi = torch.full((12,), -9.)
        pi[1] = 9.
        return A, pi, 1.0
    out = []
    for i in (0, 0, 2, 1, 3):                                        # khoảng cách .3 .3 .2 đổi được; 2.0 và (1.0, ngoài C) thì không
        c = R.prompt(P.view(recs[i]))
        base = R.greedy(c)[0]
        rw = P.Rewriter(R, ep)
        new = R.greedy(c, rw)[0]
        k = sum(x["doi"] for x in rw.log)
        if i in (0, 2):
            assert k == 1 and new[:3] == base[:3] and new[3] == F.ID[" Notifications"]
            t = 4
            while t < len(new):
                assert new[t] == int(R.logits(c, new[:t]).argmax())
                t += 1
            assert new[4] != base[4] and rw.log[-1]["doi"]
        else:
            assert k == 0 and new == base
        out.append(R.text(new))
    assert out[0] == out[1]
    return f"{out}"


# ── tokenizer giả ───────────────────────────────────────────────────────────────────
@ca("tokenizer giả", "các ca biên của cửa sổ và ứng viên")
def _():
    R = F.fixture()[0]
    I = F.ID
    r = lambda pre, v: W.reject(R.decode(pre), R.decode(pre + [v]), v, R.special, R.eos)
    on = [I["Click"], I[" on"]]
    the = on + [I[" the"]]
    kq = {
        "' the' mở từ 3": (r(on, I[" the"]), None), "nối từ 2": (r(on, I["ification"]), "đổi hai từ đầu"),
        "subword từ 4": (r(the + [I[" Sec"]], I["urity"]), None), "từ 5": (r(the + [I[" Sec"], I["urity"]], I[" tab"]), "chạm từ 5"),
        "token ba từ vượt 5": (r(the, I[" the Menu tab"]), "chạm từ 5"), "dấu câu": (r(the, I["."]), "không chữ/số"),
        "dấu cách": (r(the, I[" "]), "không chữ/số"), "EOS": (r(the, 0), "eos"), "đặc biệt": (r(the, 1), "đặc biệt"),
        "byte dở": (r(the, I[b"\xe2\x9a"]), "byte"), "hồi tố": (W.reject("Click on the", "Clock on the x", 9, set(), set()), "hồi tố"),
        "unicode đổi độ dài": (W.reject("Click on the", "Click on the İx", 9, set(), set()), "unicode")}
    for k, (a, b) in kq.items():
        assert a == b, (k, a, b)
    mo = {"": "<2 từ", "Click": "<2 từ", "Swipe up": "không mở như chạm", "Click on the Sec tab x": "quá từ 4", "Click on\ufffd": "tiền tố có byte dở"}
    for k, v in mo.items():
        assert W.is_open(k) == (False, v), (k, W.is_open(k))
    assert W.is_open("TAP on")[0] and W.is_open("select the")[0]
    top = [(I[" the"], 3.), (I["."], 2.), (I[" Settings"], -math.inf)]
    C_, bad, _w = W.candidates(R.decode, on, top, R.special, R.eos)
    assert C_ == [I[" the"]] and bad[I[" Settings"]] == "mặt nạ"
    return f"{len(kq)} ca loại/nhận, {len(mo) + 2} ca cửa sổ, không bù hạng 17"


@ca("tokenizer giả", "cặp G/D mức chữ và token, nhãn L_read")
def _():
    R = F.fixture()[0]
    tm = D.make_terms(3, ["the", "tab"], "")
    rec = dict(target_instruction="Click on the Security tab", w=300, h=400)
    e = dict(role="x", role_neg="x", name="Security", name_neg="Notifications", box=[0, 0, 90, 90], box_neg=[200, 200, 290, 290])
    p, why = D.pair_text(rec, e, tm)
    assert why is None and p["swap"] == "Click on the Notifications tab"
    q, why = P.pair_token(R.encode, R.decode, "", p, R.special, R.eos)
    assert why is None and [F.PIECES[i] for i in q["prefix"]] == ["Click", " on", " the"] and (q["id_g"], q["id_d"]) == (F.ID[" Sec"], F.ID[" Notifications"])
    ly = [D.pair_text(rec, dict(e, **x), tm)[1] for x in (dict(box_neg=[5, 5, 5, 9]), dict(role_neg="y"), dict(name_neg="Security"), dict(name="Menu"))]
    assert ly == ["hộp", "từ riêng", "từ riêng", "vị trí 3–4"], ly
    ids = R.encode(rec["target_instruction"])
    rd = P.pair_token(R.encode, R.decode, "Tap", p, R.special, R.eos)
    assert rd[0] is not None                                          # tiền tố prompt không tính vào từ của câu trả lời
    nh = C.build_read(R.decode, ids, tm, "vG", q, "vD")
    ten = [(F.PIECES[k[1]], k[2]) for k, _, _ in nh]
    assert ten == [(" Sec", "G"), ("urity", "G"), (" Notifications", "D")], ten
    return f"swap {p['swap']!r} · loại {ly} · nhãn đọc {ten}"


# ── gradient ─────────────────────────────────────────────────────────────────────────
def one(z, Z=2):
    x = torch.zeros(Z)
    x[z] = 1.
    return x


@ca("gradient", "L_swap chưa chạm giới hạn: giảm khi Δ tăng, A có gradient, π nhãn không có")
def _():
    la = torch.log(torch.tensor([[.46, .54], [.54, .46]])).requires_grad_()
    b = torch.tensor([.6, .4], requires_grad=True)
    G, X = one(1), one(0)                                            # từ G gợi vùng 1, từ D gợi vùng 0
    l, d, cap = C.swap_loss(b, la, G, X, 0, 1)
    l.backward()
    g = float(la.grad.abs().max())
    assert not cap and float(d.detach()) > 0 and 0 < g < 1e3 and b.grad is None
    l2, d2, _c = C.swap_loss(b, la.detach(), X, G, 0, 1)
    assert float(d2) < 0 and float(l2) > float(l)                   # đảo vùng thì Δ đổi dấu, loss tăng
    ls = []
    for e in (.01, .03, .05):
        l_, d_, _c = C.swap_loss(b.detach(), torch.log(torch.tensor([[.5 - e, .5 + e], [.5 + e, .5 - e]])), G, X, 0, 1)
        ls.append((float(d_), float(l_)))
    assert ls[0][0] < ls[1][0] < ls[2][0] and ls[0][1] > ls[1][1] > ls[2][1]
    # đối chiếu sai phân trung tâm FP64
    f = lambda x: C.swap_loss(t64([.6, .4]), x, G.double(), X.double(), 0, 1)[0]
    x = torch.log(t64([[.46, .54], [.54, .46]])).requires_grad_()
    f(x).backward()
    e = torch.zeros(2, 2).double()
    e[0, 1] = 1e-6
    # hàng A phải chuẩn hoá: thử theo hướng giữ tổng hàng
    dirn = t64([[-.54 / .46, 1.], [0, 0]]) * 1e-6
    sp = float((f(x.detach() + dirn) - f(x.detach() - dirn)) / 2e-6)
    gt = float((x.grad * dirn / 1e-6).sum())
    assert abs(sp - gt) < 1e-5, (sp, gt)
    return f"Δ {float(d):.4f}, loss {float(l):.4f}, |grad A| max {g:.4f}; đảo vùng Δ {float(d2):.4f}; (Δ, loss) {[(round(a, 3), round(c, 3)) for a, c in ls]}; sai phân {sp:.6f} ≈ {gt:.6f}"


@ca("gradient", "bão hoà: hai ứng viên, cả G và D chạm rho thì gradient bằng 0 dù Δ khác 0")
def _():
    out = []
    for n in (2, 3):
        A = [[.1, .9], [.9, .1], [.5, .5]][:n]
        b = [.6, .4] if n == 2 else [.5, .3, .2]
        x = torch.log(t64(A)).requires_grad_()
        l, d, cap = C.swap_loss(t64(b), x, one(1).double(), one(0).double(), 0, 1)
        l.backward()
        # chiếu lên hướng giữ chuẩn hoá hàng
        gr = x.grad - x.grad.sum(1, keepdim=True) * x.detach().exp()
        out.append((n, cap, round(float(d), 4), float(gr.abs().max())))
    assert out[0][1] and out[0][2] != 0 and out[0][3] < 1e-9
    return f"(số ứng viên, chạm giới hạn, Δ, |grad| max) {out}"


def step(R, recs, i, touch, reg, read, swap):
    c = R.prompt(P.view(recs[i]))
    xy = C.centers(R.grid)
    pre = R.table[[2, 6, 7]]
    rG, rD = C.region([0, 0, 90, 90], 300, 400, R.grid), C.region([200, 200, 290, 290], 300, 400, R.grid)
    x = dict(h=c["h"].clone().requires_grad_(), V=c["V"].clone().requires_grad_(), xy=xy, touch=touch, region=rG if reg else None)
    if read:
        x["read"] = [(((2, 6, 7), 8, "G"), pre, R.table[8], rG), (((2, 6, 7), 8, "G"), pre, R.table[8], rG), (((2, 6, 7), 10, "D"), pre, R.table[10], rD)]
    if swap:
        x["swap"] = dict(E_prefix=pre, E_cand=R.table[[8, 10, 11]], b=torch.tensor([.5, .3, .2]), piG=rG, piD=rD, iG=0, iD=1)
    return x


@ca("gradient", "loss tổng tới P và A; L_swap không tới P; nền không nhận; batch thiếu nhãn ra N/A")
def _():
    R, recs, *_r = F.fixture()
    PH, AH = heads()
    gn = lambda m: sum(float(p.grad.abs().sum()) for p in m.parameters() if p.grad is not None)
    truoc = [p.clone() for m in (PH, AH) for p in m.parameters()]
    xs = [step(R, recs, 0, 1, True, True, True), step(R, recs, 6, 0, False, False, False)]
    L, part = C.total_loss(xs, PH, AH)
    L.backward()
    a = (gn(PH), gn(AH))
    assert all(math.isfinite(v) and v > 0 for v in a) and all(x["h"].grad is None and x["V"].grad is None for x in xs)
    assert {k: n for k, (_, n) in part.items()} == dict(L_touch=2, L_plan=1, L_read=1, L_swap=1)
    assert abs(float(L) - sum(float(v) for v, _ in part.values())) < 1e-5
    PH.zero_grad(set_to_none=True)
    AH.zero_grad(set_to_none=True)
    C.total_loss(xs[:1], PH, AH)[1]["L_swap"][0].backward()
    b = (gn(PH), gn(AH))
    assert b[0] == 0 and b[1] > 0
    assert all(torch.equal(p, q) for p, q in zip(truoc, [p for m in (PH, AH) for p in m.parameters()]))
    # trùng khoá chỉ tính một lần
    x1 = dict(xs[0], read=xs[0]["read"][1:])
    assert torch.equal(C.total_loss([xs[0]], PH, AH)[1]["L_read"][0], C.total_loss([x1], PH, AH)[1]["L_read"][0])
    kq = {}
    for n, x in (("không hộp", step(R, recs, 0, 1, False, True, True)), ("không cặp", step(R, recs, 0, 1, True, True, False)), ("không chạm", xs[1])):
        l, p = C.total_loss([x], PH, AH)
        assert math.isfinite(float(l))
        kq[n] = [k for k, (v, m) in p.items() if v is None and m == 0]
    assert kq == {"không hộp": ["L_plan"], "không cặp": ["L_swap"], "không chạm": ["L_plan", "L_read", "L_swap"]}
    l0, p0 = C.total_loss([], PH, AH)
    assert l0 is None
    # thiếu hộp vẫn là mẫu dương của L_touch
    y = step(R, recs, 0, 1, False, False, False)
    want = -math.log(torch.sigmoid(PH(y["h"], y["V"])[0]).item())
    assert abs(float(C.total_loss([y], PH, AH)[1]["L_touch"][0]) - want) < 1e-5
    return f"grad tổng (P, A) = ({a[0]:.3f}, {a[1]:.3f}) · chỉ L_swap = ({b[0]:.0f}, {b[1]:.4f}) · N/A {kq} · trọng số không đổi"


@ca("gradient", "nhánh so sánh d_simple: Σ b·d = 0")
def _():
    b, A, pi = t64([.5, .3, .2]), torch.softmax(torch.randn(3, 5, generator=torch.Generator().manual_seed(1)).double(), 1), t64([.1, .2, .3, .2, .2])
    d = C.simple_d(b, A, pi)
    assert abs(float(b @ d)) < 1e-12
    return f"d = {[round(x, 4) for x in d.tolist()]}"


# ── lỗi giả lập ──────────────────────────────────────────────────────────────────────
def tmp():
    return Path(tempfile.mkdtemp(prefix="rw1_"))


@ca("lỗi giả lập", "dữ liệu: khoá trùng, shard giao, hash lệch, sent lệch, thiếu executable, ghi vào repo")
def _():
    d = tmp()
    try:
        f = d / "x.jsonl"
        f.write_text('{"episode_id":1,"step_id":0}\n{"episode_id":1,"step_id":0}\n')
        kq = [stops(lambda: D.read(f), "KHOÁ TRÙNG")]
        f.write_text('{"episode_id":1,"step_id":0}\n')
        kq.append(stops(lambda: D.read(f, want="0" * 64), "HASH LỆCH"))
        kq.append(stops(lambda: D.merge({(1, 0): 1}, {(1, 0): 2}), "KHOÁ GIAO"))
        r = dict(episode_id=1, step_id=0)
        kq.append(stops(lambda: D.check_sent(dict(r, sent="Click a "), "Click a"), "SENT LỆCH"))
        kq.append(stops(lambda: D.exec_of(r), "THIẾU executable"))
        assert D.exec_of(dict(r, bo_qua="câu rỗng")) == 0
        (d / "repo" / "a").mkdir(parents=True)
        (d / "lk").symlink_to(d / "repo" / "a")
        kq.append(stops(lambda: D.outside(d / "lk" / "out", d / "repo"), "KHÔNG ghi vào REPO"))
        D.outside(d / "work", d / "repo")
        return f"{len(kq)} lỗi bị chặn (symlink trỏ vào repo cũng bị chặn)"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "trace: nối tiếp đúng, manifest lệch, dòng dở, thiếu khoá, lẫn teacher/greedy, lệch cache")
def _():
    d = tmp()
    try:
        import contextlib, io
        R, recs, truth, pairs = F.fixture()
        with contextlib.redirect_stdout(io.StringIO()):
            F.probe_fixture(d / "a")
            n1 = F.probe_fixture(d / "a", resume=True)
        assert n1 == {"greedy": (9, 0), "teacher": (2, 0)}
        kq = [stops(lambda: F.probe_fixture(d / "a"), "không ghi đè")]
        g, te = d / "a/trace_greedy.jsonl", d / "a/trace_teacher.jsonl"
        full = g.read_text(encoding="utf-8")
        ls = full.splitlines(True)
        g.write_text("".join(ls[:5]), encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "TRACE THIẾU"))
        with contextlib.redirect_stdout(io.StringIO()):
            n2 = F.probe_fixture(d / "a", resume=True)
        assert n2["greedy"] == (5, 4) and g.read_text(encoding="utf-8") == full
        g.write_text(full[:-20], encoding="utf-8")
        kq.append(stops(lambda: F.probe_fixture(d / "a", resume=True), "TRACE DỞ DANG"))
        g.write_text(full + ls[0], encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "KHOÁ TRÙNG"))
        g.write_text(te.read_text(encoding="utf-8"), encoding="utf-8")
        kq.append(stops(lambda: S.summarize(d / "a", truth), "LẪN MODE"))
        g.write_text(full, encoding="utf-8")
        mp = d / "a/manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        mp.write_text(json.dumps(dict(m, torch="khác")), encoding="utf-8")
        kq.append(stops(lambda: F.probe_fixture(d / "a", resume=True), "MANIFEST LỆCH"))
        mp.write_text(json.dumps(m), encoding="utf-8")
        t2 = {k: dict(v) for k, v in truth.items()}
        t2[(1, 0)]["cache"] += " "
        s = S.summarize(d / "a", t2)
        assert s["canh_bao"] == ["INVALID_BASELINE"] and s["lech_cache"] == [[1, 0]]
        s = S.summarize(d / "a", {**truth, (99, 0): dict(truth[(1, 0)])})
        assert any("PARTIAL" in c for c in s["canh_bao"])
        return f"{len(kq)} lỗi bị chặn · nối tiếp 5 cũ + 4 mới ra tệp trùng từng byte · lệch một dấu cách → INVALID_BASELINE"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "bảng B3 trên fixture so đáp án tính tay; logit hỏng; chưa duyệt")
def _():
    d = tmp()
    try:
        import argparse, contextlib, io
        R, recs, truth, pairs = F.fixture()
        with contextlib.redirect_stdout(io.StringIO()):
            F.probe_fixture(d / "a")
        s = S.summarize(d / "a", truth)
        tay = [[9, 2, 4, 3, 1, 4], [6, 1, 3, 2, 1, 4], [6, 1, 3, 2, 1, 4], [5, 1, 3, 1, 0, 4], [4, 1, 2, 1, 0, 3], [3, 1, 1, 1, 0, 2]]
        assert [b[1:] for b in s["bang"]] == tay and s["U"] == 1 and s["canh_bao"] == ["BELOW_1PP_CEILING"]
        assert [c[1] for c in s["cap"]] == [2, 2, 2, 1, 1]
        stops(lambda: P.position(R, [], torch.tensor([math.nan] * 28)), "LOGIT NỀN HỎNG")
        stops(lambda: P.gpu_probe(argparse.Namespace(approved_probe=False)), "CHƯA DUYỆT")
        return f"bảng 6×6 khớp · U={s['U']} · cặp {[c[1] for c in s['cap']]}"
    finally:
        shutil.rmtree(d)


@ca("lỗi giả lập", "logit nền NaN giữa câu: mặc định dừng; --ghi-hong thì đánh dấu, giữ ID nền, không vào U; quá 5 bước thì dừng")
def _():
    d = tmp()
    try:
        import contextlib, io
        R, recs, truth, pairs = F.fixture()
        goc = R.logits

        def nan(im):
            def f(ctx, prefix):
                s = goc(ctx, prefix)
                return torch.full_like(s, math.nan) if ctx["img"] in im and len(prefix) >= 3 else s
            return f
        R.logits = nan({"gia_1.png"})                                # bước 1 là bước duy nhất trong U của fixture
        truth[(1, 0)]["cache"] = P.greedy_row(R, recs[0], True)["text"]
        stops(lambda: P.greedy_row(R, recs[0]), "LOGIT NỀN HỎNG")
        with contextlib.redirect_stdout(io.StringIO()):
            P.run(R, recs, {}, d / "a", F.manifest(), ghi_hong=True)
        s = S.summarize(d / "a", truth)
        assert s["hong"] == [[1, 0]] and s["U"] == 0 and any("BASE_NUMERIC_ERROR" in c for c in s["canh_bao"]) and s["bang"][0][1] == 8
        R.logits = lambda c, p: torch.full((len(F.PIECES),), math.nan)
        with contextlib.redirect_stdout(io.StringIO()):
            stops(lambda: P.run(R, recs, {}, d / "b", F.manifest(), ghi_hong=True), "hơn 5 bước")
        return "1 bước hỏng được đánh dấu, U 1 → 0; 6 bước hỏng thì dừng"
    finally:
        shutil.rmtree(d)


# ── Qwen tí hon ngẫu nhiên (đường transformers thật, trọng số ngẫu nhiên) ─────────────
def tiny_tests(path, repo):
    from PIL import Image
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    sys.path.insert(0, str(Path(repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import pata_model as PM
    d = tmp()
    proc = AutoProcessor.from_pretrained(path, min_pixels=200704, max_pixels=1003520, local_files_only=True)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(path, local_files_only=True, dtype=torch.float32).eval()
    m.requires_grad_(False)
    m.generation_config.repetition_penalty = 1.05                    # như generation_config của Qwen2.5-VL-3B
    im = Image.effect_noise((1080, 2400), 60).convert("RGB")
    im.save(d / "a.png")
    R = P.QwenRunner(m, proc, d, prompt_body, SYS, {})
    v = dict(image="a.png", goal="open the settings", history=["Click on x"])
    x = R.prompt(v)

    @ca("Qwen tí hon", "greedy thường = greedy có trace; argmax(scores) = ID; teacher = greedy tại cùng tiền tố")
    def _():
        a = R.plain(x)
        ids, sc, thw = R.greedy(x)
        assert a == ids and [int(s.argmax()) for s in sc] == ids and thw == x["image_grid_thw"][0].tolist()
        lech = max(float((R.teacher(x, ids[:t]) - sc[t]).abs().max()) for t in (0, 1, 3, 6))
        assert lech < 1e-3
        raw = m(**x).logits[0, -1]
        assert float((raw - sc[0]).abs().max()) > 1e-4               # scores đã qua repetition_penalty, khác logit thô
        r = P.greedy_row(R, dict(v, episode_id=1, step_id=0))
        assert r["ids"] == ids and len(r["pos"]) == len(ids) and len(r["pos"][0]["top"]) == 16
        return f"{len(ids)} ID trùng · lưới {thw} · teacher lệch max {lech:.1e} · điểm khác logit thô {float((raw - sc[0]).abs().max()):.3f}"

    @ca("Qwen tí hon", "can thiệp qua LogitsProcessor: tắt thì trùng ID, ép một lần thì token sau theo tiền tố mới")
    def _():
        base = R.greedy(x)[0]
        assert R.greedy(x, lambda p, s: int(s.argmax()))[0] == base
        alt = int(torch.topk(R.teacher(x, base[:2]), 2).indices[1])
        new = R.greedy(x, lambda p, s: alt if len(p) == 2 else int(s.argmax()))[0]
        assert new[:2] == base[:2] and new[2] == alt
        for t in (3, 4, 5):
            assert int(R.teacher(x, new[:t]).argmax()) == new[t]
        return f"đổi ID tại vị trí 2: {base[2]} → {alt}; 3 token sau khớp lượt tính lại từ tiền tố mới"

    @ca("Qwen tí hon", "h, V: số ô, chiều ẩn, thứ tự raster sau merge")
    def _():
        h, V = R.features(x)
        mh, mw = C.grid_hw(x["image_grid_thw"][0].tolist())
        assert V.shape == (mh * mw, m.config.text_config.hidden_size) and h.shape == (V.shape[1],)
        ok = 0
        pos = [(0, 0), (3, 5), (mh // 2, mw - 1), (mh - 1, 0), (17, 9)]
        for r, c in pos:                                             # sửa đúng một ô ảnh, xem ô đặc trưng nào đổi mạnh nhất
            y = {k: q.clone() for k, q in x.items()}
            i = (r * mw + c) * 4
            y["pixel_values"][i:i + 4] = -y["pixel_values"][i:i + 4] + 1
            dv = (R.features(y)[1] - V).norm(dim=1)
            ok += int(dv.argmax()) == r * mw + c
        assert ok == len(pos)
        return f"V {tuple(V.shape)} · lưới ô {mh}×{mw} · {ok}/{len(pos)} ô sửa đúng vị trí raster"

    @ca("Qwen tí hon", "region() trùng patch_target của harness/pata_model.py")
    def _():
        rng = random.Random(101)
        thw = x["image_grid_thw"][0].tolist()
        for _i in range(500):
            x1, y1 = rng.uniform(0, 1000), rng.uniform(0, 2300)
            b = [x1, y1, x1 + rng.uniform(1, 1080 - x1), y1 + rng.uniform(1, 2400 - y1)]
            assert torch.allclose(C.region(b, 1080, 2400, thw), PM.patch_target(b, 1080, 2400, 1080, 2400, thw))
        return "500/500 hộp ngẫu nhiên"
    return d


def main(a):
    d = None
    if a.tiny:
        if not a.repo:
            raise D.Stop("--tiny cần --repo")
        d = tiny_tests(a.tiny, a.repo)
    dat, trot = {}, []
    for nhom, ten, f in T:
        t0 = time.time()
        try:
            r, ok = f(), True
        except Exception as e:
            r, ok = f"{type(e).__name__}: {e}", False
        dat.setdefault(nhom, [0, 0])[0 if ok else 1] += 1
        if not ok:
            trot.append(ten)
        print(f"{'PASS' if ok else 'FAIL'} [{nhom}] {ten} ({time.time() - t0:.1f}s)\n     {r}", flush=True)
    if d:
        shutil.rmtree(d)
    print("\nTỔNG theo nhóm (đạt, trượt):", dat)
    print("CHƯA THỬ: Qwen2.5-VL-3B thật, SFT-cont, GPU, FP16" + ("" if a.tiny else ", Qwen tí hon (thiếu --tiny)") + "; tokenizer thật ở lệnh tokenizer-check")
    return 1 if trot else 0
