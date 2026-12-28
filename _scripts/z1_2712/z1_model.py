# -*- coding: utf-8 -*-
"""Z1 · đặc trưng vùng, đầu phần dư hạng 16, huấn luyện CE toàn câu và sinh tự do. Dùng chung cho Qwen thật và mô hình giả.

Giao diện bộ chạy R (không biết G/D, câu chuẩn, tên phần tử hay fold):
  prompt(view) → ctx · grid(ctx) → [1, gh, gw] · vis(ctx) → V[Z, Hv] FP32 thứ tự raster
  teacher(ctx, ids) → h[T, H] FP32, hàng t là hidden sau chuẩn hoá cuối tại vị trí DỰ ĐOÁN ids[t]
  generate(ctx, fn) → ids; fn(h FP32) → delta_h, None là nền; xử lý logits của generation chạy SAU phần dư, một lần
  W[Vocab, H] FP32 · b hoặc None · gold_ids(câu) → ids gồm EOS · text(ids)
"""
import hashlib, json, random, time
from pathlib import Path
import torch
import torch.nn.functional as F
from z1_data import NFOLD, SEED, Stop, shuffle_perm

R16 = 16
CFG = dict(r=R16, seed=SEED, lr=3e-4, wd=.01, batch=16, clip=1.0, epoch=3)
HERE = Path(__file__).resolve().parent


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def code_sha():
    return {p.name: sha(p) for p in sorted(HERE.glob("z1*.py"))}


# ── đặc trưng ────────────────────────────────────────────────────────────────────────
def feats(V, grid):
    """[V_z ; m_z ; a_z] cho mọi ô, thứ tự raster. m_z: trung bình lân cận 3×3 gồm z, chỉ ô trong lưới."""
    _, gh, gw = grid
    ny, nx = gh // 2, gw // 2
    V = V.float()
    if V.shape[0] != ny * nx:
        raise Stop(f"SỐ Ô {V.shape[0]} ≠ {ny}×{nx}")
    if not torch.isfinite(V).all():
        raise Stop("ĐẶC TRƯNG ẢNH NaN/Inf")
    x = V.T.reshape(1, -1, ny, nx)
    m = F.avg_pool2d(x, 3, 1, 1, count_include_pad=False).reshape(V.shape[1], -1).T
    j, i = torch.meshgrid(torch.arange(ny), torch.arange(nx), indexing="ij")
    a = torch.stack([(i.flatten() + .5) / nx, (j.flatten() + .5) / ny], 1).to(V)
    return torch.cat([V, m, a], 1)


def shuffled(f, k):
    """SHUFFLE: hoán vị cặp (V_z, m_z) cùng nhau trên chính ảnh, giữ nguyên a_z."""
    p = torch.tensor(shuffle_perm(k, len(f)), device=f.device)
    return torch.cat([f[p, :-2], f[:, -2:]], 1)


def gop(f, R):
    """mean_{z∈R} − mean_{z trên màn}. Wv tuyến tính nên c_R = Wv·gop. Mặt nạ rỗng thì dừng, không trả NaN."""
    if not R:
        raise Stop("MẶT NẠ RỖNG")
    f = f.double()
    return (f[torch.tensor(sorted(R), device=f.device)].mean(0) - f.mean(0)).float()


# ── đầu phần dư ──────────────────────────────────────────────────────────────────────
class Head(torch.nn.Module):
    def __init__(self, Hv, H, arm, r=R16, seed=SEED):
        super().__init__()
        assert arm in ("VIS", "XY")
        self.arm, self.Hv = arm, Hv
        g = torch.Generator().manual_seed(seed)
        xa = lambda n, m: torch.nn.init.xavier_uniform_(torch.empty(n, m), generator=g)
        self.Wv = torch.nn.Parameter(xa(r, 2 * Hv + 2))
        self.Wh = torch.nn.Parameter(xa(r, H))
        self.U = torch.nn.Parameter(torch.zeros(H, r))

    def forward(self, h, d):
        """h[..., H]; d[2Hv+2] hoặc [..., 2Hv+2] là vector gộp của mặt nạ. → delta_h"""
        if self.arm == "XY":
            d = torch.cat([torch.zeros_like(d[..., :-2]), d[..., -2:]], -1)
        c = d @ self.Wv.T
        return (c * torch.tanh(h @ self.Wh.T)) @ self.U.T


def logits(R, h, dh):
    """LM_head(h + delta_h), bias gốc cộng đúng một lần."""
    return F.linear(h + dh, R.W, R.b)


def ce(lg, y, sent, n):
    """Trung bình theo token hợp lệ của từng câu, rồi trung bình câu."""
    l = F.cross_entropy(lg, y, reduction="none")
    s = torch.zeros(n, device=l.device).index_add(0, sent, l)
    c = torch.zeros(n, device=l.device).index_add(0, sent, torch.ones_like(l))
    return (s / c).mean()


# ── trích đặc trưng ──────────────────────────────────────────────────────────────────
def extract(R, task, log=print):
    """{khoá: h theo tiền tố chuẩn, ids, vector gộp G; khoá L thêm D và hai bản SHUFFLE}. h ở đây chỉ dùng để học, không dùng để sinh."""
    out, t0 = {}, time.time()
    for n, k in enumerate(task["P"], 1):
        ctx = R.prompt(task["view"][k])
        if list(R.grid(ctx)) != list(task["grid"][k]):
            raise Stop(f"LƯỚI LỆCH trace tại {k}: {R.grid(ctx)}")
        f = feats(R.vis(ctx), R.grid(ctx))
        ids = R.gold_ids(task["gold"][k])
        h = R.teacher(ctx, ids)
        if not torch.isfinite(h).all():
            raise Stop(f"HIDDEN NaN/Inf tại {k}")
        o = dict(ids=ids, h=h.cpu(), G=gop(f, task["G"][k]).cpu())
        if k in task["giu"]:
            s = shuffled(f, k)
            o.update(D=gop(f, task["D"][k]).cpu(), sG=gop(s, task["G"][k]).cpu(), sD=gop(s, task["D"][k]).cpu())
        out[k] = o
        if n % 25 == 0 or n == len(task["P"]):
            s = (time.time() - t0) / n
            log(f"  trích {n}/{len(task['P'])} · {s:.2f} s/bước · còn ~{s * (len(task['P']) - n) / 60:.1f} phút", flush=True)
    return out


# ── huấn luyện ───────────────────────────────────────────────────────────────────────
def batch(cache, ks, dev, mat="G"):
    n = [len(cache[k]["ids"]) for k in ks]
    sent = torch.repeat_interleave(torch.arange(len(ks)), torch.tensor(n)).to(dev)
    return (torch.cat([cache[k]["h"] for k in ks]).to(dev), torch.tensor([i for k in ks for i in cache[k]["ids"]], device=dev), sent,
            torch.stack([cache[k][mat] for k in ks]).to(dev))


def train(R, cache, ks, arm, cfg, dev):
    """Học trên đúng danh sách ks với mặt nạ G. Thứ tự xáo và khởi tạo chỉ phụ thuộc seed ⇒ VIS và XY giống nhau."""
    k0 = ks[0]
    hd = Head((len(cache[k0]["G"]) - 2) // 2, cache[k0]["h"].shape[1], arm, cfg["r"], cfg["seed"]).to(dev)
    opt = torch.optim.AdamW(hd.parameters(), lr=cfg["lr"], weight_decay=cfg["wd"])
    rng, log, nhan = random.Random(cfg["seed"]), [], {n: torch.zeros_like(p, dtype=torch.bool) for n, p in hd.named_parameters()}
    for ep in range(cfg["epoch"]):
        o = list(ks)
        rng.shuffle(o)
        for a in range(0, len(o), cfg["batch"]):
            b = o[a:a + cfg["batch"]]
            h, y, s, d = batch(cache, b, dev)
            dh = hd(h, d[s])
            loss = ce(logits(R, h, dh), y, s, len(b))
            if not torch.isfinite(loss):
                raise Stop(f"LOSS NaN/Inf ({arm}, epoch {ep})")
            opt.zero_grad()
            loss.backward()
            for n, p in hd.named_parameters():
                nhan[n] |= p.grad != 0
            gn = {n: float(p.grad.norm()) for n, p in hd.named_parameters()}
            torch.nn.utils.clip_grad_norm_(hd.parameters(), cfg["clip"])
            opt.step()
            log.append(dict(ep=ep, n=len(b), loss=float(loss.detach()), grad=gn, dh=float(dh.detach().norm(dim=1).mean()), h=float(h.norm(dim=1).mean())))
    return hd, dict(buoc=len(log), n_hoc=len(ks), tham_so=sum(p.numel() for p in hd.parameters()),
                    tham_so_nhan_gradient={n: int(v.sum()) for n, v in nhan.items()}, log=log)


@torch.no_grad()
def ce_tf(R, cache, ks, hd, mat, dev):
    """CE của câu chuẩn khi đưa sẵn tiền tố (teacher forcing), chẩn đoán sau khi chốt trọng số; hd None = nền."""
    v = []
    for a in range(0, len(ks), 16):
        b = ks[a:a + 16]
        h, y, s, d = batch(cache, b, dev, mat)
        dh = torch.zeros_like(h) if hd is None else hd(h, d[s])
        v.append(float(ce(logits(R, h, dh), y, s, len(b))) * len(b))
    return sum(v) / len(ks)


# ── ghi/nối tiếp ─────────────────────────────────────────────────────────────────────
def js(o):
    return json.loads(json.dumps(o))


def manifest(out, man, resume):
    """Tạo manifest, hoặc so từng trường với bản đã có. Lệch thì từ chối nối tiếp."""
    p, man = Path(out) / "manifest.json", js(man)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
        return sha(p)
    if not resume:
        raise Stop(f"ĐÃ CÓ {p}: dùng --resume hoặc thư mục khác")
    cu = json.loads(p.read_text(encoding="utf-8"))
    l = [k for k in sorted(set(cu) | set(man)) if cu.get(k) != man.get(k)]
    if l:
        raise Stop(f"MANIFEST LỆCH ở {l}: không nối tiếp")
    return sha(p)


def read_rows(path, kf):
    out = {}
    if not Path(path).exists():
        return out
    raw = Path(path).read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise Stop(f"TỆP DỞ DANG: {path}")
    for l in raw.splitlines():
        r = json.loads(l)
        if kf(r) in out:
            raise Stop(f"KHOÁ TRÙNG {kf(r)} trong {path}")
        out[kf(r)] = r
    return out


def train_all(R, cache, task, cfg, out, ms, dev, log=print):
    ck = Path(out) / "ck"
    ck.mkdir(parents=True, exist_ok=True)
    fp = Path(out) / "train.json"
    if fp.exists():
        raise Stop(f"ĐÃ CÓ {fp}: không học đè")
    tj = {}
    for f, (hoc, giu) in enumerate(task["splits"]):
        if {task["pkg"][k] for k in hoc} & {task["pkg"][k] for k in giu}:
            raise Stop(f"RÒ package ở fold {f}")
        for arm in ("VIS", "XY"):
            t0 = time.time()
            hd, info = train(R, cache, hoc, arm, cfg, dev)
            p = ck / f"{arm}_{f}.pt"
            torch.save(dict(sd={n: v.cpu() for n, v in hd.state_dict().items()}, arm=arm, fold=f, manifest=ms), p)
            info.update(sha=sha(p), manifest=ms, giay=round(time.time() - t0, 1), ce_tf_giu_lai=dict(
                nen=ce_tf(R, cache, giu, None, "G", dev), G=ce_tf(R, cache, giu, hd, "G", dev), D=ce_tf(R, cache, giu, hd, "D", dev),
                **({"SHUFFLE_G": ce_tf(R, cache, giu, hd, "sG", dev)} if arm == "VIS" else {})))
            tj[f"{arm}_{f}"] = info
            log(f"  [{arm} fold {f}] {info['buoc']} bước cập nhật · loss {info['log'][0]['loss']:.3f} → {info['log'][-1]['loss']:.3f} · "
                f"|dh|/|h| {info['log'][-1]['dh'] / info['log'][-1]['h']:.4f} · CE giữ lại nền/G/D "
                f"{info['ce_tf_giu_lai']['nen']:.3f}/{info['ce_tf_giu_lai']['G']:.3f}/{info['ce_tf_giu_lai']['D']:.3f} · {info['giay']} s", flush=True)
    fp.write_text(json.dumps(tj, ensure_ascii=False, indent=1), encoding="utf-8")
    return tj


def load_head(out, arm, f, ms, Hv, H, cfg, dev):
    tj = json.loads((Path(out) / "train.json").read_text(encoding="utf-8"))
    p = Path(out) / "ck" / f"{arm}_{f}.pt"
    if sha(p) != tj[f"{arm}_{f}"]["sha"]:
        raise Stop(f"CHECKPOINT LỆCH HASH: {p.name}")
    c = torch.load(p, map_location="cpu", weights_only=True)
    if (c["arm"], c["fold"], c["manifest"]) != (arm, f, ms):
        raise Stop(f"CHECKPOINT SAI nhánh/fold/manifest: {p.name}")
    hd = Head(Hv, H, arm, cfg["r"], cfg["seed"])
    hd.load_state_dict(c["sd"])
    return hd.to(dev).eval().requires_grad_(False), tj[f"{arm}_{f}"]["sha"]


# ── sinh tự do ───────────────────────────────────────────────────────────────────────
def sinh(R, view, hd, d):
    """Một đường sinh từ đầu. Chỉ thấy view (ảnh, mục tiêu, lịch sử), trọng số đầu và vector gộp của mặt nạ."""
    if hd is None:
        return R.generate(R.prompt(view), None)
    d = d.to(hd.U.device)
    return R.generate(R.prompt(view), lambda h: hd(h, d))


NHANH = (("VIS", "VIS", "G", "D"), ("XY", "XY", "G", "D"), ("SHUFFLE", "VIS", "sG", "sD"))


def gen_all(R, cache, task, cfg, out, ms, dev, shard=(0, 1), log=print):
    fp = Path(out) / f"gen_{shard[0]}of{shard[1]}.jsonl"
    kf = lambda r: (r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"])
    old = read_rows(fp, kf)
    viec = sorted((k, f) for f, (_, giu) in enumerate(task["splits"]) for k in giu)[shard[0]::shard[1]]
    if set(old) - {(a, k, h) for k, _ in viec for a, *_ in NHANH for h in "GD"}:
        raise Stop("KHOÁ LẠ trong tệp sinh")
    hs, n, moi, t0 = {}, 0, 0, time.time()
    with open(fp, "a", encoding="utf-8") as fo:
        for k, f in viec:
            for ten, w, g, d in NHANH:
                if (w, f) not in hs:
                    hs[w, f] = load_head(out, w, f, ms, (len(cache[k]["G"]) - 2) // 2, cache[k]["h"].shape[1], cfg, dev)
                hd, cs = hs[w, f]
                for h, m in (("G", g), ("D", d)):
                    if (ten, k, h) in old:
                        if old[ten, k, h]["ck"] != cs:
                            raise Stop(f"CÂU CŨ sinh từ checkpoint khác: {ten} {k}")
                        continue
                    ids = sinh(R, task["view"][k], hd, cache[k][m])
                    fo.write(json.dumps(dict(episode_id=k[0], step_id=k[1], nhanh=ten, huong=h, fold=f, ck=cs, ids=ids, text=R.text(ids),
                                             het="eos" if ids and ids[-1] in R.eos else "độ dài",
                                             lech_trao=float((cache[k][m] - cache[k][h]).norm() / cache[k][h].norm())), ensure_ascii=False) + "\n")
                    fo.flush()
                    moi += 1
            n += 1
            if n % 5 == 0 or n == len(viec):
                s = (time.time() - t0) / n
                log(f"  sinh {n}/{len(viec)} khoá · {s:.1f} s/khoá · còn ~{s * (len(viec) - n) / 60:.1f} phút", flush=True)
    return len(old), moi


def read_gen(out, tj, task):
    """Gộp các shard; câu phải đến từ đúng checkpoint của fold giữ lại khoá đó."""
    f_of = {k: f for f, (_, giu) in enumerate(task["splits"]) for k in giu}
    g = {}
    for p in sorted(Path(out).glob("gen_*of*.jsonl")):
        for kk, r in read_rows(p, lambda r: (r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"])).items():
            if kk in g:
                raise Stop(f"KHOÁ TRÙNG giữa hai shard: {kk}")
            k = kk[1]
            w = "XY" if kk[0] == "XY" else "VIS"
            if k not in f_of or r["fold"] != f_of[k] or r["ck"] != tj[f"{w}_{f_of[k]}"]["sha"]:
                raise Stop(f"INCOMPLETE: sai fold hoặc checkpoint ở {kk}")
            g[kk] = r
    return g
