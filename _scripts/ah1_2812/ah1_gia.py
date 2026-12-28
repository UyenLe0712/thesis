# -*- coding: utf-8 -*-
"""AH1 · Qwen2.5-VL tí hon trọng số ngẫu nhiên dựng từ config (không tải gì) và tác vụ giả. Số ở đây chỉ kiểm đường ống."""
import random
import torch
from ah1_data import fold_of

V, ANH, VS, VE, EOS = 64, 60, 61, 62, 1
LUOI = [[1, 4, 6], [1, 4, 8], [1, 6, 4]]


def qwen(seed=0, dtype=torch.float32, backend="sdpa", N=6):
    from transformers import Qwen2_5_VLConfig, Qwen2_5_VLForConditionalGeneration
    c = Qwen2_5_VLConfig(
        text_config=dict(vocab_size=V, hidden_size=32, intermediate_size=48, num_hidden_layers=N, num_attention_heads=4, num_key_value_heads=2, rms_norm_eps=1e-6,
                         rope_parameters=dict(rope_type="default", rope_theta=1e4, mrope_section=[1, 1, 2]), bos_token_id=None, eos_token_id=EOS, pad_token_id=0),
        vision_config=dict(depth=2, hidden_size=16, intermediate_size=24, num_heads=2, out_hidden_size=32, fullatt_block_indexes=[1], window_size=56),
        image_token_id=ANH, video_token_id=63, vision_start_token_id=VS, vision_end_token_id=VE, tie_word_embeddings=False)
    c._attn_implementation = backend
    torch.manual_seed(seed)
    m = Qwen2_5_VLForConditionalGeneration(c)
    g = torch.Generator().manual_seed(seed + 1)
    for n, p in m.named_parameters():                                 # trọng số lớn hơn mặc định để attention không phẳng
        if p.dim() > 1:
            p.data = torch.randn(p.shape, generator=g) * (1.5 / p.shape[-1] ** .5 if "visual" not in n else .2)
    m.set_attn_implementation(backend)
    if dtype == torch.float64:                                        # RMSNorm của thư viện ép về FP32, làm hỏng sai phân h=1e-5
        for x in m.modules():
            if type(x).__name__ == "Qwen2_5_VLRMSNorm":
                x.forward = lambda h, x=x: x.weight * h * torch.rsqrt(h.pow(2).mean(-1, keepdim=True) + x.variance_epsilon)
    return m.to(dtype).eval().requires_grad_(False)


def dau_vao(rng, luoi, dtype=torch.float32, trai=0, chu=(6, 14)):
    """ctx như processor trả về; trai: số token padding trái."""
    n = luoi[0] * luoi[1] * luoi[2]
    ids = [rng.randrange(2, 58) for _ in range(3)] + [VS] + [ANH] * (n // 4) + [VE] + [rng.randrange(2, 58) for _ in range(rng.randint(*chu))]
    g = torch.Generator().manual_seed(rng.randrange(10 ** 6))
    x = torch.tensor([[0] * trai + ids])
    return dict(input_ids=x, attention_mask=torch.tensor([[0] * trai + [1] * len(ids)]), mm_token_type_ids=(x == ANH).long(),
                pixel_values=torch.randn(n, 1176, generator=g).to(dtype), image_grid_thw=torch.tensor([luoi]))


class RGia:
    img_id, merge = ANH, 2

    def __init__(self, n=60, dtype=torch.float32, backend="sdpa", seed=0):
        self.model = qwen(seed, dtype, backend)
        rng = random.Random(2812)
        self.ks = [(i + 1, i % 3) for i in range(n)]
        self.x = {k: dau_vao(rng, LUOI[k[0] % 3], dtype) for k in self.ks}
        self.y = {k: [rng.randrange(2, 58) for _ in range(rng.randint(2, 6))] + [EOS] for k in self.ks}

    def prompt(self, k):
        return self.x[k]

    def gold_ids(self, k):
        return self.y[k]

    def do_dai(self, k):
        return self.x[k]["input_ids"].shape[1] + len(self.y[k])

    def sinh(self, ctx):
        with torch.no_grad():
            g = self.model.generate(**ctx, max_new_tokens=8, do_sample=False, use_cache=True, repetition_penalty=1.05, pad_token_id=0)
        return g[0, ctx["input_ids"].shape[1]:].tolist()


def tac_vu(R, so_package=25):
    pkg = {k: f"goi{k[0] % so_package}" for k in R.ks}
    fo = fold_of(pkg.values())
    return dict(B=sorted(R.ks), pkg=pkg, fold={k: fo[pkg[k]] for k in R.ks}, touch={k for k in R.ks if k[0] % 5 < 3}, hash={"giả": "-"},
                grid={k: R.x[k]["image_grid_thw"][0].tolist() for k in R.ks}, base={k: R.sinh(R.x[k]) for k in R.ks})
