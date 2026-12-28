# -*- coding: utf-8 -*-
"""AH1 · phép toán §3 trên tensor. Chỉ số: r đầu nhận, s đầu nguồn, i ô ảnh, t hàng can thiệp."""
import torch
from ah1_data import Stop

EPS = 1e-6
NHANH = ("OFF", "OWN", "COMMON_MATCHED")


def huu_han(ten, *xs):
    for x in xs:
        if not torch.isfinite(x).all():
            raise Stop(f"NaN/Inf ở {ten}")


def attn_rows(q, k, allow, scale):
    """q [H,R,d], k [H,K,d] (đã lặp KV theo đầu truy vấn), allow bool [R,K] → softmax [H,R,K], tối thiểu FP32."""
    q, k = (x if x.dtype == torch.float64 else x.float() for x in (q, k))
    s = (q @ k.transpose(1, 2)) * scale
    return s.masked_fill(~allow[None], float("-inf")).softmax(-1)


def nguon(a):
    """a [S,|I|]: phần ảnh của hàng cuối prompt ở từng đầu nguồn → (P chuẩn hoá theo hàng, cờ hàng thay thế).
    Hàng có tổng < 1e-6 lấy trung bình các hàng hợp lệ của cùng mẫu; không hàng nào hợp lệ ⇒ P None."""
    huu_han("attention nguồn", a)
    t = a.sum(1)
    xau = t < EPS
    if xau.all():
        return None, xau
    P = a / t.clamp_min(EPS)[:, None]
    if xau.any():
        P[xau] = P[~xau].mean(0)
    return P / P.sum(1, keepdim=True), xau


def tron(A, W, P):
    """A [t,r,i], W [r,s], P [s,i] → m [t,r], D [r,i], C [t,i], cờ hàng dùng được [t]. C tính lại ở từng t, cân theo m."""
    huu_han("attention nhận", A)
    m = A.sum(-1)
    D = W @ P
    tong = m.sum(1)
    ok = tong >= EPS
    C = (m @ D) / torch.where(ok, tong, torch.ones_like(tong))[:, None]
    return m, D, C, ok


def doi(A, W, P, nhanh, lam):
    """A' của nhánh; hàng có tổng m < 1e-6 giữ nguyên ở cả hai nhánh."""
    if nhanh == "OFF":
        return A.clone()
    m, D, C, ok = tron(A, W, P)
    X = D[None] if nhanh == "OWN" else C[:, None]
    A2 = (1 - lam) * A + lam * m[..., None] * X
    return torch.where(ok[:, None, None], A2, A)


def cong_O(A, A2, V):
    """Phần cộng vào O ngay trước o_proj: Σ_i (A' − A)[t,r,i] V[r,i,:] → [t,r,d]."""
    return torch.einsum("tri,rid->trd", A2 - A, V)


def ma_tran_M(g, V, A, P):
    """g = ∂J/∂O [t,r,d]; V [r,i,d]; A [t,r,i]; P [s,i] hoặc None → M [r,s]. J đã là trung bình câu nên không chia thêm."""
    huu_han("gradient", g)
    if P is None:
        return None
    m = A.sum(-1)
    tong = m.sum(1)
    ok = tong >= EPS
    B = torch.einsum("trd,rid->tri", g, V)
    Bg = torch.einsum("tr,tri->ti", m, B) / torch.where(ok, tong, torch.ones_like(tong))[:, None]
    H = torch.einsum("tr,tri->ri", m * ok[:, None], B - Bg[:, None])
    M = H @ P.T
    huu_han("M", M)
    return M


def d_cua(M, W):
    return (W * M).sum()


def onehot(idx, S, like=None):
    W = torch.zeros(len(idx), S, dtype=torch.float32 if like is None else like.dtype, device=None if like is None else like.device)
    W[torch.arange(len(idx)), torch.as_tensor(idx)] = 1
    return W
