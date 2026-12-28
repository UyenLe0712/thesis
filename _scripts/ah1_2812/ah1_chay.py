# -*- coding: utf-8 -*-
"""AH1 · probe B1, đo M (B2), replay (B3). Dùng chung cho Qwen thật và mô hình giả; không optimizer, không cập nhật tham số."""
import contextlib, json, math, time
from pathlib import Path
import torch
from ah1_data import Stop
import ah1_math as T
from ah1_moc import Moc, lm_of, tang

CFG = dict(lam=.05, he_so=1024, he_so_2=8192, lam_probe=[.0125, .025, .05], rung=[1, 2, 3, 4])


class Mau:
    """Một khoá: đầu vào teacher = prompt + y₁…y_{T−1}."""

    def __init__(self, R, k):
        self.R, self.k, self.ids = R, k, R.gold_ids(k)
        c = self.ctx = R.prompt(k)
        ip = c["input_ids"]
        am = c.get("attention_mask")
        if ip.shape[0] != 1 or (am is not None and not am[0, -1]):
            raise Stop("cần batch 1, không padding phải")
        self.L, self.I = ip.shape[1], (ip[0] == R.img_id).nonzero()[:, 0]
        g = c["image_grid_thw"]
        if len(g) != 1 or len(self.I) != int(g[0].prod()) // R.merge ** 2:
            raise Stop(f"{k}: số token ảnh {len(self.I)} ≠ lưới {g.tolist()}")
        self.grid = g[0].tolist()
        if len(self.ids) < 2:
            raise Stop(f"{k}: câu chuẩn trống")

    def moc(self, **kw):
        return Moc(self.R.model, self.I, self.L, **kw)

    def logits(self, moc=None, n=None):
        """Logits thô tại n vị trí dự đoán y₁…y_n (mặc định cả câu). Không dùng bộ nhớ đệm, không repetition penalty."""
        n = n or len(self.ids)
        x = dict(self.ctx)
        if n > 1:
            add = torch.tensor([self.ids[:n - 1]], device=x["input_ids"].device)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for a, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                if a in x:
                    x[a] = torch.cat([x[a], torch.full_like(x[a][:, :1], v).expand(-1, n - 1)], 1)
        with torch.set_grad_enabled(moc is not None and moc.grad), (moc or contextlib.nullcontext()):
            lg = self.R.model(**x, logits_to_keep=n, use_cache=False).logits[0]
        if lg.shape[0] != n:
            raise Stop("LỆCH VỊ TRÍ logits")
        return lg

    def lp(self, lg):
        y = torch.tensor(self.ids, device=lg.device)
        v = (lg if lg.dtype == torch.float64 else lg.float()).log_softmax(-1).gather(1, y[:, None])[:, 0]
        T.huu_han("log-prob", v)
        return v

    def J(self, **kw):
        """(J, log-prob từng token, móc) của một lượt không gradient."""
        mo = self.moc(**kw)
        v = self.lp(self.logits(mo))
        return float(v.double().mean()), v, mo

    def grad(self, he_so):
        """OFF kèm M [r,s]. Gradient theo đúng leaf đã dùng trong forward; J nhân he_so rồi chia lại một lần."""
        mo = self.moc(grad=True, kiem=True)
        v = self.lp(self.logits(mo))
        g, = torch.autograd.grad(v.mean() * he_so, mo.leaf)
        if any(p.grad is not None or p.requires_grad for p in self.R.model.parameters()):
            raise Stop("tham số nền có gradient")
        r = g[0, self.L:]
        r = (r if r.dtype == torch.float64 else r.float()) / he_so
        g = r.view(r.shape[0], mo.A.shape[1], -1)
        return float(v.detach().double().mean()), v.detach(), T.ma_tran_M(g, mo.V, mo.A, mo.P), mo, g


def cuda_cho(R):
    if R.model.device.type == "cuda":
        torch.cuda.synchronize()
    return time.time()


def kich_thuoc(R):
    c = lm_of(R.model).config
    s, r = tang(c.num_hidden_layers)
    return dict(N=c.num_hidden_layers, tang_nguon=list(s), tang_nhan=r, query_heads=c.num_attention_heads, kv_heads=c.num_key_value_heads,
                head_dim=c.hidden_size // c.num_attention_heads, backend=c._attn_implementation, S=2 * c.num_attention_heads)


def ghi(f, r):
    f.write(json.dumps(r, ensure_ascii=False) + "\n")
    f.flush()


def do_M(R, task, ks, path, ms, cfg, xong=()):
    """B2: mỗi khoá một lượt forward + gradient. NaN/Inf hay lệch lưới: dừng ngay, không ghi số thay thế."""
    t0, n = time.time(), 0
    with open(path, "a", encoding="utf-8") as f:
        for k in ks:
            if k in xong:
                continue
            a = cuda_cho(R)
            u = Mau(R, k)
            if u.grid != task["grid"][k]:
                raise Stop(f"INCOMPLETE: lưới lệch ở {k}")
            J, v, M, mo, g = u.grad(cfg["he_so"])
            b = cuda_cho(R)
            m, S = mo.A.sum(-1), 2 * mo.A.shape[1]
            P = mo.P
            r = dict(k=list(k), ms=ms, T=len(u.ids), L=u.L, nI=len(u.I), J=J, lp=v.double().tolist(),
                     M=(torch.zeros(mo.A.shape[1], S) if M is None else M).double().tolist(), khong_nguon=M is None,
                     nguon_thay=int(mo.xau.sum()), hang_bo=int((m.sum(1) < T.EPS).sum()), m_q=torch.quantile(m.flatten().float(), torch.tensor([0., .25, .5, .75, 1.], device=m.device)).tolist(),
                     P_tv=None if P is None else float((P - P.mean(0)).abs().sum(1).mean() / 2), lech_O=max(mo.lech_O.values()),
                     cot=None if M is None else float(M.sum(0).abs().max()), g_max=float(g.abs().max()), giay=b - a)
            if M is not None and not float(g.abs().max()) > 0:
                raise Stop(f"INCOMPLETE: gradient bằng 0 ở {k}")
            ghi(f, r)
            n += 1
            if n % 25 == 0 or time.time() - t0 > 120 * (1 + n // 25):
                print(f"[B2] {n + len(xong)}/{len(ks)} · {(time.time() - t0) / n:.2f} s/khoá", flush=True)
    return n


def replay(R, task, ks, Wf, J_off, path, ms, cfg, xong=()):
    """B3: OWN và COMMON_MATCHED ở cùng tiền tố chuẩn với W của fold giữ lại chính khoá đó.
    J_off: J của OFF từ B2, hoặc None để đo lại OFF (khi probe thấy lượt có gradient lệch lượt thường)."""
    t0, n = time.time(), 0
    dt = next(R.model.parameters()).dtype
    dt = torch.float64 if dt == torch.float64 else torch.float32
    with open(path, "a", encoding="utf-8") as f:
        for k in ks:
            if k in xong:
                continue
            u = Mau(R, k)
            r = dict(k=list(k), ms=ms, J=dict(OFF=u.J()[0] if J_off is None else J_off[k]), lp={})
            W = T.onehot(Wf[task["fold"][k]], kich_thuoc(R)["S"]).to(R.model.device, dt)
            for a in T.NHANH[1:]:
                J, v, mo = u.J(nhanh=a, W=W, lam=cfg["lam"])
                if mo.P is not None and mo.n_sua != len(u.ids) - 1:
                    raise Stop(f"INVALID: móc sửa {mo.n_sua} hàng, cần {len(u.ids) - 1}")
                r["J"][a], r["lp"][a], r["khac"] = J, v.double().tolist(), max(mo.khac, default=0.)
            ghi(f, r)
            n += 1
            if n % 50 == 0:
                print(f"[B3] {n + len(xong)}/{len(ks)} · {(time.time() - t0) / n:.2f} s/khoá", flush=True)
    return n


def khoa_probe(R, task):
    """8 khoá đầu của B theo thứ tự số + khoá có prompt đã xử lý cộng đáp án dài nhất (hoà: khoá nhỏ nhất)."""
    B = sorted(task["B"])
    nang = max(B, key=lambda k: (R.do_dai(k), [-v for v in k]))
    return B[:8] + ([nang] if nang not in B[:8] else [])


def probe(R, task, cfg, out, gioi_han):
    """B1. gioi_han: ngưỡng dừng kỹ thuật, đặt trước khi chạy. Không chọn λ hay W từ đây để dùng cho B2/B3."""
    kt = kich_thuoc(R)
    print("[kiến trúc] " + json.dumps(kt), flush=True)
    H, S = kt["query_heads"], kt["S"]
    dev, fl = R.model.device, torch.float64 if next(R.model.parameters()).dtype == torch.float64 else torch.float32
    Wc = T.onehot([r * 5 % S for r in range(H)], S).to(dev, fl)       # W cố định, định trước, không nhìn số
    ra = []
    for k in khoa_probe(R, task):
        gi, u = {}, Mau(R, k)
        def do(ten, fn):
            a = cuda_cho(R)
            x = fn()
            gi.setdefault(ten, []).append(cuda_cho(R) - a)
            return x
        if u.grid != task["grid"][k]:
            raise Stop(f"LƯỚI LỆCH {k}: {u.grid}")
        g0 = do("sinh", lambda: R.sinh(u.ctx))
        mo = u.moc(nhanh="OWN", W=Wc, lam=0.)
        with mo:
            g1 = do("sinh_moc", lambda: R.sinh(u.ctx))
        if not g0 == g1 == task["base"][k]:
            raise Stop(f"SAI NỀN {k}: không móc=trace {g0 == task['base'][k]}, móc λ=0=trace {g1 == task['base'][k]}")
        if mo.P is not None and mo.n_sua != len(g1) - 1:
            raise Stop(f"MÓC KHÔNG TÁC DỤNG {k}: {mo.n_sua} hàng, cần {len(g1) - 1}")
        l0, l1 = do("forward", lambda: u.logits()), do("forward", lambda: u.logits())
        l2 = u.logits(u.moc(nhanh="OWN", W=Wc, lam=0.))
        if not torch.equal(l0, l2):
            raise Stop(f"λ=0 LÀM ĐỔI LOGIT {k}: {float((l0 - l2).abs().max()):.3g}")
        J0 = float(u.lp(l0).double().mean())
        tt = 0.
        for n in sorted({1, (len(u.ids) + 1) // 2, len(u.ids)}):
            tt = max(tt, float((u.logits(n=n)[-1].float() - l0[n - 1].float()).abs().max()))
        J, _, M, mo, g = do("grad", lambda: u.grad(cfg["he_so"]))
        _, _, M2, _, _ = u.grad(cfg["he_so_2"])
        if M is None:
            raise Stop(f"{k}: không nguồn nào hợp lệ")
        r = dict(k=list(k), T=len(u.ids), L=u.L, nI=len(u.I), luoi=u.grid, J_OFF=J0, lap_lai=float((l0 - l1).abs().max()), tien_to=tt,
                 J_grad_lech=abs(J - J0), lech_O=mo.lech_O, he_so_lech=float((M - M2).norm() / M.norm()), cot=float(M.sum(0).abs().max() / M.abs().max()),
                 g=[float(g.abs().max()), float((g == 0).double().mean())], nguon_thay=int(mo.xau.sum()), hang_bo=int((mo.A.sum((1, 2)) < T.EPS).sum()),
                 m_q=torch.quantile(mo.A.sum(-1).flatten().float(), torch.tensor([0., .25, .5, .75, 1.], device=dev)).tolist(),
                 P_tv=float((mo.P - mo.P.mean(0)).abs().sum(1).mean() / 2))
        Jr = [u.J(rung=s)[0] - J0 for s in cfg["rung"]]
        r["rung"] = math.sqrt(sum(v * v for v in Jr) / len(Jr))        # nhiễu làm tròn 1 ulp ở O, đơn vị nat/token
        Wm = T.onehot(M.argmax(1).tolist(), S).to(dev, fl)             # chọn trên chính khoá này: CHỈ để đối chiếu số học
        r["sai_phan"] = {}
        for ten, W in (("W cố định", Wc), ("W khớp M của khoá (chỉ kiểm số)", Wm)):
            d = float(T.d_cua(M, W))
            o = dict(d=d)
            for lam in cfg["lam_probe"]:
                a, b = (do("forward_moc", lambda: u.J(nhanh=x, W=W, lam=lam))[0] for x in T.NHANH[1:])
                o[str(lam)] = dict(OWN_COMMON=a - b, bac_mot=lam * d, OWN_OFF=a - J0)
            r["sai_phan"][ten] = o
        r["giay"] = {a: min(b) for a, b in gi.items()}
        ra.append(r)
        s = r["sai_phan"]["W khớp M của khoá (chỉ kiểm số)"][str(cfg["lam"])]
        print(f"  {k} lưới {u.grid} L={u.L} T={len(u.ids)} · ID = móc λ=0 = trace · lặp {r['lap_lai']:.2g} · tiền tố {tt:.2g} · O lệch {max(mo.lech_O.values()):.2g} · "
              f"M hai hệ số lệch {r['he_so_lech']:.2g} · cột {r['cot']:.2g} · rung {r['rung']:.2g} · OWN−COMMON {s['OWN_COMMON']:+.3g} (bậc một {s['bac_mot']:+.3g}) · "
              + " ".join(f"{a} {b:.2f}s" for a, b in r["giay"].items()), flush=True)
        for ten, v in (("lap_lai", r["lap_lai"]), ("tien_to", tt), ("lech_O", max(mo.lech_O.values())), ("he_so_lech", r["he_so_lech"]), ("cot", r["cot"])):
            if not v <= gioi_han[ten]:
                raise Stop(f"PROBE DỪNG tại {k}: {ten} = {v:.3g} > {gioi_han[ten]}")
    sig = math.sqrt(sum(r["rung"] ** 2 for r in ra) / len(ra))
    ch = sorted(abs(r["sai_phan"]["W khớp M của khoá (chỉ kiểm số)"][str(cfg["lam"])]["OWN_COMMON"]) for r in ra)
    med = ch[len(ch) // 2]
    q = dict(kien_truc=kt, gioi_han=gioi_han, khoa=ra, sigma_J=sig, ket_luan="PROBE_OK" if med > 2 * math.sqrt(2) * sig else "NUMERICALLY_UNRESOLVED",
             vram_GiB=torch.cuda.max_memory_allocated() / 2 ** 30 if dev.type == "cuda" else None)
    (Path(out) / "probe.json").write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(task["B"])
    tb = lambda x: sum(r["giay"][x] for r in ra) / len(ra)
    print(f"[probe] {q['ket_luan']} · σ_J {sig:.3g} · |OWN−COMMON| trung vị {med:.3g} · đỉnh VRAM {q['vram_GiB']} GiB · ước tính B2 {n * tb('grad') / 3600:.2f} h, "
          f"B3 {n * 2 * tb('forward_moc') / 3600:.2f} h trên một GPU (chưa tính nạp ảnh)", flush=True)
    return q
