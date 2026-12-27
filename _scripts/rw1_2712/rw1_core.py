# -*- coding: utf-8 -*-
"""RW1 · A4, A5, A7: hai đầu P/A, tầng ghép có giới hạn, loss. Cần PyTorch."""
import math
import torch
import torch.nn as nn
import torch.nn.functional as tF
from rw1_data import box_ok
from rw1_window import EPS_MIX, RHO, WIDTH, choose


class NumErr(ValueError):
    """Lỗi số ở đầu mới: ghi lại và trả nguyên quyết định nền."""


class BaseLogitErr(RuntimeError):
    """Logit nền hỏng (NaN/+inf/toàn -inf): dừng, không làm sạch."""


# ── lưới ảnh ─────────────────────────────────────────────────────────────────────────
def grid_hw(thw, merge=2):
    t, gh, gw = [int(x) for x in thw]
    if t != 1 or gh % merge or gw % merge:
        raise ValueError(f"lưới không hợp lệ {thw}")
    return gh // merge, gw // merge


def centers(thw, merge=2):
    """Tâm ô chuẩn hoá [0,1], raster theo hàng. → [Z,2] (x, y)."""
    mh, mw = grid_hw(thw, merge)
    y, x = torch.meshgrid((torch.arange(mh) + .5) / mh, (torch.arange(mw) + .5) / mw, indexing="ij")
    return torch.stack([x.flatten(), y.flatten()], 1)


def region(box, w, h, thw, merge=2):
    """Phân phối đều trên các ô có diện tích giao dương với hộp (cùng quy tắc patch_target của PATA)."""
    if not box_ok(box, w, h):
        raise ValueError(f"hộp sai/suy biến {box}")
    mh, mw = grid_hw(thw, merge)
    x1, x2 = box[0] * mw / w, box[2] * mw / w
    y1, y2 = box[1] * mh / h, box[3] * mh / h
    c, r = torch.arange(mw, dtype=torch.float64), torch.arange(mh, dtype=torch.float64)
    m = (((r < y2) & (r + 1 > y1))[:, None] & ((c < x2) & (c + 1 > x1))[None]).flatten().float()
    return m / m.sum()


# ── hai đầu ──────────────────────────────────────────────────────────────────────────
class PHead(nn.Module):
    """h (có mục tiêu) + V → logit cần chạm, log π trên ô. Không nhận nhãn."""

    def __init__(self, H, width=WIDTH):
        super().__init__()
        self.touch = nn.Linear(H, 1)
        self.q, self.k = nn.Linear(H, width, bias=False), nn.Linear(H, width, bias=False)
        self.width = width

    def forward(self, h, V):
        h, V = h.detach().float(), V.detach().float()
        return self.touch(h).squeeze(-1), tF.log_softmax(self.k(V) @ self.q(h) / math.sqrt(self.width), -1)


class AHead(nn.Module):
    """Ảnh + các ID đã sinh → phân phối ô cho từng ứng viên. Chữ ký không có h, goal, lịch sử, OCR, π."""

    def __init__(self, H, width=WIDTH):
        super().__init__()
        self.emb, self.gru, self.key = nn.Linear(H, width), nn.GRUCell(width, width), nn.Linear(H + 2, width)
        self.width = width

    def start(self):
        return self.key.weight.new_zeros(1, self.width)

    def step(self, state, e):
        return self.gru(self.emb(e.detach().float()).view(1, -1), state)

    def prefix(self, E):
        s = self.start()
        for e in E:
            s = self.step(s, e)
        return s

    def forward(self, state, E_cand, V, xy):
        """state [1,32] sau tiền tố; E_cand [n,H]; → log A [n,Z]. Không cập nhật state."""
        n = E_cand.shape[0]
        s = self.gru(self.emb(E_cand.detach().float()), state.expand(n, -1))
        k = self.key(torch.cat([V.detach().float(), xy.to(V.device).float()], 1))
        return tF.log_softmax(s @ k.T / math.sqrt(self.width), -1)


# ── A5 ───────────────────────────────────────────────────────────────────────────────
def fuse(b, A, pi, g, rho=RHO, eps_mix=EPS_MIX, valid=None):
    """b [n] (Σ=1), A [n,Z], π [Z] → dict(mult = 1+η·d, d, η, q, cap). Tính ở kiểu ≥ FP32 của đầu vào.
    max|d| ≤ 1e-7 ⇒ mult = 1 đúng tuyệt đối."""
    if valid is not None:
        A, pi = A[:, valid], pi[valid]
    Z = A.shape[1] if A.dim() == 2 else 0
    if b.numel() == 0 or Z == 0:
        raise NumErr("hỗ trợ rỗng")
    for n, x in (("b", b), ("A", A), ("π", pi), ("g", torch.as_tensor(g))):
        if x.is_floating_point() and torch.finfo(x.dtype).bits < 32:
            raise NumErr(f"{n} dưới FP32")
        if not torch.isfinite(x).all():
            raise NumErr(f"{n} không hữu hạn")
    for n, s in (("b", b.sum()), ("A", A.sum(1)), ("π", pi.sum())):
        if ((s - 1).abs() > 1e-4).any():
            raise NumErr(f"{n} không chuẩn hoá trên ô hợp lệ")
    A = (1 - eps_mix) * A + eps_mix / Z
    q = b @ A
    if (q <= 0).any():
        raise NumErr("q có ô bằng 0")
    d = A @ (pi / q - 1)
    m = d.abs().max()
    if m <= 1e-7:
        return dict(mult=torch.ones_like(b), d=d, eta=d.new_zeros(()), q=q, cap=False)
    r = rho / m
    eta = g * torch.clamp(r, max=1.0)
    return dict(mult=1 + eta * d, d=d, eta=eta, q=q, cap=bool(r < 1))


def simple_d(b, A, pi):
    """Nhánh so sánh ở C: d_simple[v] = s[v]/Σ_j b[j]s[j] − 1, s = A·π."""
    s = A @ pi
    return s / (b @ s) - 1


def split_logits(scores, C):
    """scores [V] → (b [n] FP64, M, logit C FP64, logit lớn nhất ngoài C). -inf là mặt nạ hợp lệ."""
    s = scores.detach().double()
    if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
        raise BaseLogitErr("logit nền NaN/+inf hoặc toàn -inf")
    idx = torch.tensor(C, dtype=torch.long, device=s.device)
    lc = s[idx]
    if not torch.isfinite(lc).all():
        raise NumErr("M bằng 0 hoặc ứng viên bị mặt nạ")
    M = (torch.logsumexp(lc, 0) - torch.logsumexp(s, 0)).exp()
    rest = s.clone()
    rest[idx] = -math.inf
    return torch.softmax(lc, 0), M, lc, rest.max().item()


def decide(scores, C, logA, logpi, g, rho=RHO):
    """Một quyết định greedy. → (ID, thông tin). Lỗi số ở đầu mới ⇒ trả nền + 'loi'; logit nền hỏng ⇒ BaseLogitErr."""
    base = int(torch.argmax(scores))
    if len(C) < 2 or base not in C:
        s = scores.detach()
        if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
            raise BaseLogitErr("logit nền NaN/+inf hoặc toàn -inf")
        return base, dict(ly_do="C không đủ")
    try:
        b, M, lc, rest = split_logits(scores, C)
        A, pi = (torch.softmax(x.detach().double(), -1).to(b.device) for x in (logA, logpi))
        f = fuse(b, A, pi, torch.as_tensor(float(g), dtype=torch.float64, device=b.device), rho)
        new = lc + torch.log(f["mult"])
        if not torch.isfinite(new).all():
            raise NumErr("logit mới không hữu hạn")
    except NumErr as e:
        return base, dict(loi=str(e))
    v = choose(base, C, {c: x for c, x in zip(C, new.tolist())}, rest)
    return v, dict(M=float(M), eta=float(f["eta"]), cap=f["cap"], doi=v != base)


# ── A7 ───────────────────────────────────────────────────────────────────────────────
def soft_ce(logq, t):
    return -(t.to(logq) * logq).sum(-1)


def swap_loss(b, logA, piG, piD, iG, iD, rho=RHO):
    """Giữ ảnh, tiền tố, b, A, C; đặt g=1; thay π bằng nhãn G rồi D. → (loss, Δ, cả hai chạm giới hạn?)."""
    b, A = b.detach(), logA.exp()
    fG, fD = (fuse(b, A, p.detach().to(A), 1.0, rho) for p in (piG, piD))
    lg, ld = torch.log(fG["mult"]), torch.log(fD["mult"])
    delta = (lg[iG] - lg[iD]) - (ld[iG] - ld[iD])
    return tF.softplus(-delta), delta, fG["cap"] and fD["cap"]


def total_loss(steps, P, A):
    """steps: mỗi bước một dict
       h, V, xy, touch(0/1), region (hoặc None),
       read: [(khoá, E_prefix, e_id, vùng)], khoá = (tiền tố, ID, tên vùng), trùng thì tính một lần
       swap: None | dict(E_prefix, E_cand, b, piG, piD, iG, iD)
    → (tổng hoặc None, {thành phần: (giá trị hoặc None = N/A, mẫu số)}). L_swap không đi qua P."""
    t, p, r, s = [], [], [], []
    for x in steps:
        lt, lpi = P(x["h"], x["V"])
        t.append(tF.binary_cross_entropy_with_logits(lt, lt.new_tensor(float(x["touch"]))))
        if x["touch"] and x.get("region") is not None:
            p.append(soft_ce(lpi, x["region"]))
        seen, one = set(), []
        for kh, Ep, e, reg in x.get("read") or []:
            if kh in seen:
                continue
            seen.add(kh)
            one.append(soft_ce(A(A.prefix(Ep), e[None], x["V"], x["xy"])[0], reg))
        if one:
            r.append(torch.stack(one).mean())
        w = x.get("swap")
        if w:
            la = A(A.prefix(w["E_prefix"]), w["E_cand"], x["V"], x["xy"])
            s.append(swap_loss(w["b"], la, w["piG"], w["piD"], w["iG"], w["iD"])[0])
    part = {n: (torch.stack(v).mean() if v else None, len(v)) for n, v in
            (("L_touch", t), ("L_plan", p), ("L_read", r), ("L_swap", s))}
    use = [v for v, _ in part.values() if v is not None]
    return (sum(use) if use else None), part


def read_tokens(decode, ids, terms):
    """Chỉ số token nằm trong từ 3–4 của câu và từ đó qua bộ lọc `terms` (mạo từ bị bỏ)."""
    from rw1_data import spans
    out, prev = [], ""
    for i in range(len(ids)):
        cur = decode(ids[: i + 1])
        sp = spans(cur)
        full = spans(decode(ids))
        if sp and full and cur.startswith(prev):
            hit = [j for j, (_, a, e) in enumerate(full) if a < len(cur) and e > len(prev)]
            if hit and all(j in (2, 3) for j in hit) and any(terms(full[j][0]) for j in hit):
                out.append(i)
        prev = cur
    return out


def build_read(decode, gold_ids, terms, regG, pair=None, regD=None):
    """Nhãn L_read của một bước: token nội dung từ 3–4 câu chuẩn → vùng G; cặp hợp lệ thêm ID phân biệt → vùng D.
    → [((tiền tố, ID, tên vùng), vị trí, vùng)] không trùng khoá."""
    out, seen = [], set()

    def add(pre, v, name, reg):
        k = (tuple(pre), v, name)
        if k not in seen:
            seen.add(k)
            out.append((k, len(pre), reg))
    for i in read_tokens(decode, gold_ids, terms):
        add(gold_ids[:i], gold_ids[i], "G", regG)
    if pair is not None:
        add(pair["prefix"], pair["id_d"], "D", regD)
    return out
