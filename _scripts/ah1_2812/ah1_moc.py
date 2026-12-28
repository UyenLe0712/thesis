# -*- coding: utf-8 -*-
"""AH1 · móc vào decoder Qwen2.5-VL: đọc P ở hai tầng nguồn, đọc A/V và sửa O ở một tầng nhận.

Q/K/V lấy từ chính q_proj/k_proj/v_proj của backbone (hoặc bộ nhớ đệm KV), RoPE đa chiều bằng hàm của transformers,
softmax tính lại FP32 chỉ cho hàng cần. Không đổi backend attention, không xuất ma trận L×L."""
import sys
import torch
from ah1_data import Stop
import ah1_math as T


def lm_of(model):
    return model.model.language_model


def tang(N):
    s, r = (N // 3, N // 2), 2 * N // 3
    if len({*s, r}) != 3 or max(s) >= r:
        raise Stop(f"N={N}: ba tầng không phân biệt hoặc nguồn không sớm hơn tầng nhận")
    return s, r


def xoay(at, q, k, cos, sin):
    """RoPE đa chiều bằng hàm của chính thư viện. Bản cũ (5.14) ghép ba trục trong hàm áp; bản mới (5.20) ghép sẵn trong rotary_emb."""
    md = sys.modules[type(at).__module__]
    if hasattr(md, "apply_multimodal_rotary_pos_emb"):
        return md.apply_multimodal_rotary_pos_emb(q, k, cos, sin, at.config.rope_parameters["mrope_section"])
    if cos.dim() != 3:
        raise Stop(f"dạng RoPE lạ {tuple(cos.shape)}")
    return md.apply_rotary_pos_emb(q, k, cos, sin)


class Moc:
    """Một mẫu, batch 1. L: độ dài prompt (tính cả padding trái); I: vị trí token ảnh trong chuỗi.
    nhanh None: chỉ đọc. OWN/COMMON_MATCHED: sửa mọi hàng ≥ L; hàng L−1 (dự đoán y₁) và hàng prompt không đổi."""

    def __init__(self, model, I, L, nhanh=None, W=None, lam=0., grad=False, rung=None, kiem=False, cho_am=False):
        if lam < 0 and not cho_am:
            raise Stop("λ âm chỉ dùng trong kiểm thử")
        if nhanh not in (None, *T.NHANH):
            raise Stop(f"nhánh lạ {nhanh}")
        self.lm, self.I, self.L = lm_of(model), I, L
        self.src, self.rec = tang(len(self.lm.layers))
        self.nhanh, self.W, self.lam, self.grad, self.rung, self.kiem = nhanh, W, lam, grad, rung, kiem
        self.h, self.tam = [], {}
        self.xoa()

    def xoa(self):
        self.a_src, self.P, self.xau, self.co_P = {}, None, None, False
        self.A, self.V, self.leaf, self.n_sua, self.n_bo, self.lech_O, self.khac = None, None, None, 0, 0, {}, []

    def __enter__(self):
        try:
            return self.gan()
        except BaseException:                                         # lỗi giữa chừng khi gắn thì __exit__ không được gọi
            self.__exit__()
            raise

    def gan(self):
        for i in (*self.src, self.rec):
            at = self.lm.layers[i].self_attn
            if at.sliding_window is not None:
                raise Stop(f"tầng {i} dùng cửa sổ trượt: phần hỗ trợ của ba tầng có thể khác nhau")
            self.h.append(at.register_forward_pre_hook(lambda m, a, kw, i=i: self.tam.__setitem__(i, {"kw": kw}), with_kwargs=True))
            for n in ("q_proj", "k_proj", "v_proj"):
                self.h.append(getattr(at, n).register_forward_hook(lambda m, a, o, i=i, n=n: self.tam[i].__setitem__(n, o.detach())))
            self.h.append(at.o_proj.register_forward_pre_hook(lambda m, a, i=i: self.o(i, a[0])))
        return self

    def __exit__(self, *_):
        for h in self.h:
            h.remove()
        self.h, self.tam = [], {}

    def hang(self, i, x, chon):
        """Hàng attention tuyệt đối thoả `chon` ở tầng i → (chỉ số trong khúc, a [H,R,K], V [H,K,d])."""
        at, t = self.lm.layers[i].self_attn, self.tam.pop(i)
        if x.shape[0] != 1:
            raise Stop("chỉ hỗ trợ batch 1")
        kw, n, hd = t["kw"], x.shape[1], at.head_dim
        nho, mask = kw.get("past_key_values"), kw.get("attention_mask")
        tach = lambda z: z.view(1, n, -1, hd).transpose(1, 2)
        with torch.no_grad():
            q, k = xoay(at, tach(t["q_proj"]), tach(t["k_proj"]), *kw["position_embeddings"])
            v = tach(t["v_proj"])
            if nho is not None:                                       # o_proj chạy sau khi bộ nhớ đệm đã nhận khúc này
                k, v = nho.layers[i].keys, nho.layers[i].values
            K = k.shape[2]
            off = K - n
            if off == 0 and i == self.src[0]:
                self.xoa()                                            # prefill mới ⇒ bỏ P của ảnh trước
            r = [j for j in range(n) if chon(off + j)]
            if not r:
                return r, None, None
            cot = torch.arange(K, device=x.device)
            if mask is None:
                allow = cot[None] <= torch.tensor([off + j for j in r], device=x.device)[:, None]
            elif torch.is_tensor(mask) and mask.dim() == 4:
                mk = mask[0, 0, r, :K]
                allow = mk if mk.dtype == torch.bool else mk == 0
            else:
                raise Stop(f"mặt nạ attention dạng lạ ở tầng {i}")
            if not allow[:, self.I].all():
                raise Stop(f"tầng {i}: có ô ảnh bị che")
            k, v = (z[0].repeat_interleave(at.num_key_value_groups, 0) for z in (k, v))
            a = T.attn_rows(q[0][:, r], k, allow, at.scaling)
            T.huu_han(f"attention tầng {i}", a)
            v = v if v.dtype == torch.float64 else v.float()
            if self.kiem:
                O = x[0, r].view(len(r), -1, hd).to(v.dtype)
                e = (torch.einsum("hrk,hkd->rhd", a, v) - O).norm(dim=-1) / O.norm(dim=-1).clamp_min(1e-12)
                self.lech_O[i] = max(self.lech_O.get(i, 0.), float(e.max()))
            return r, a, v

    def o(self, i, x):
        if i != self.rec:
            r, a, _ = self.hang(i, x, lambda j: j == self.L - 1)
            if r:
                self.a_src[i] = a[:, 0, self.I]
            return None
        r, a, v = self.hang(i, x, lambda j: j >= self.L)
        if not self.co_P:
            if set(self.a_src) != set(self.src):
                raise Stop("chưa đọc đủ hai tầng nguồn trước tầng nhận")
            self.P, self.xau = T.nguon(torch.cat([self.a_src[s] for s in self.src]))
            self.co_P = True
        if r:
            self.A, self.V = a[:, :, self.I].transpose(0, 1), v[:, self.I]
        if self.grad:
            self.leaf = x.detach().requires_grad_(True)
            return (self.leaf,)
        if self.rung is not None and r:                               # nhiễu ±1 ulp FP16 vào O, chỉ để đo sai số làm tròn
            g = torch.Generator().manual_seed(self.rung)
            e = torch.randint(0, 2, (len(r), x.shape[2]), generator=g).to(x.device).float() * 2 - 1
            x = x.clone()
            x[0, r] = (x[0, r].float() * (1 + e * 2 ** -10)).to(x.dtype)
            return (x,)
        if self.nhanh in (None, "OFF") or not r or self.P is None:
            return None
        A2 = T.doi(self.A, self.W, self.P, self.nhanh, self.lam)
        _, D, C, ok = T.tron(self.A, self.W, self.P)
        self.n_sua += len(r)
        self.n_bo += int((~ok).sum())
        m = self.A.sum(-1)
        self.khac.append(float((m[..., None] * (D[None] - C[:, None]).abs()).sum() / 2 / m.sum().clamp_min(T.EPS)))
        dO = T.cong_O(self.A, A2, self.V)
        T.huu_han("phần cộng vào O", dO)
        x = x.clone()
        x[0, r] = x[0, r] + dO.reshape(len(r), -1).to(x.dtype)
        return (x,)
