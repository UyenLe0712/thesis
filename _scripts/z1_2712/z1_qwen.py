# -*- coding: utf-8 -*-
"""Z1 · bộ chạy Qwen2.5-VL đóng băng, probe nền B1 và nạp tài sản. Chỉ gọi mô hình 3B khi có cờ duyệt."""
import hashlib, json, os, sys, time
from pathlib import Path
import torch
import torch.nn.functional as F
from z1_data import Stop

MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
GEN = dict(max_new_tokens=96, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)
PIX = dict(min_pixels=200704, max_pixels=1003520)


class QwenRunner:
    def __init__(self, model, proc, data, body, sys_text, ocr):
        self.m, self.p, self.data, self.body, self.sys, self.ocr = model.eval().requires_grad_(False), proc, Path(data), body, sys_text, ocr
        e = model.generation_config.eos_token_id
        self.eos = set(e if isinstance(e, (list, tuple)) else [e]) | {proc.tokenizer.eos_token_id}
        self.end = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")
        if self.end not in self.eos:
            raise Stop("<|im_end|> không phải EOS của generation_config")
        self.dev = next(model.parameters()).device
        self.lm = model.lm_head
        self.W = self.lm.weight.detach().float()                      # một bản FP32 dùng cho học và cho phần dư
        self.b = None if self.lm.bias is None else self.lm.bias.detach().float()

    def chat(self, v):
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr.get(v["image"]))}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def prompt(self, v):
        from PIL import Image
        img = Image.open(self.data / v["image"]).convert("RGB")
        return self.p(text=[self.chat(v)], images=[img], return_tensors="pt").to(self.dev)

    def grid(self, ctx):
        return ctx["image_grid_thw"][0].tolist()

    def text(self, ids):
        return self.p.decode(ids, skip_special_tokens=True).strip()

    def gold_ids(self, s):
        """Câu chuẩn (strip như dữ liệu SFT) + <|im_end|>; ký tự xuống dòng sau im_end không phải nhãn."""
        return self.p.tokenizer(s.strip(), add_special_tokens=False)["input_ids"] + [self.end]

    @torch.no_grad()
    def vis(self, ctx, pixel=None):
        """Đầu ra tháp ảnh sau gộp 2×2 và chiếu về chiều mô hình, đã hoàn nguyên cửa sổ (raster), trước khi trộn chữ."""
        v = self.m.model.visual
        o = v(ctx["pixel_values"].to(v.dtype) if pixel is None else pixel.to(v.dtype), grid_thw=ctx["image_grid_thw"])
        V = o if torch.is_tensor(o) else o.pooler_output
        t, gh, gw = self.grid(ctx)
        n = int((ctx["input_ids"] == self.m.config.image_token_id).sum())
        if not V.shape[0] == t * gh * gw // 4 == n:
            raise Stop(f"SỐ Ô {V.shape[0]} ≠ lưới {t * gh * gw // 4} hoặc số token ảnh {n}")
        return V.float()

    def _forward(self, ctx, ids):
        """→ (h đầu vào LM head FP32, logits thô) tại T vị trí dự đoán ids[0..T-1]."""
        x = dict(ctx)
        if len(ids) > 1:
            add = torch.tensor([ids[:-1]], device=self.dev)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for k, v in (("attention_mask", 1), ("mm_token_type_ids", 0)):
                if k in x:
                    x[k] = torch.cat([x[k], torch.full_like(add, v)], 1)
        got = {}
        hk = self.lm.register_forward_pre_hook(lambda _, a: got.update(h=a[0]))
        try:
            with torch.no_grad():
                lg = self.m(**x, logits_to_keep=len(ids), use_cache=False).logits
        finally:
            hk.remove()
        if got["h"].shape[1] != len(ids):
            raise Stop("LỆCH VỊ TRÍ hidden")
        return got["h"][0], lg[0]

    def teacher(self, ctx, ids):
        return self._forward(ctx, ids)[0].float()

    def generate(self, ctx, fn, **kw):
        """fn(h FP32) → delta_h. Phần dư vào logits THÔ ngay tại LM head; repetition penalty của generate chạy sau, một lần."""
        def hk(_, a, out):
            if fn is not None:
                out = out.float() + F.linear(fn(a[0].float()), self.W)
            if not torch.isfinite(out[:, -1]).all():
                raise Stop("LOGIT NaN/Inf khi sinh")
            return out
        h = self.lm.register_forward_hook(hk)
        try:
            with torch.no_grad():
                g = self.m.generate(**ctx, **{**GEN, **kw})
        finally:
            h.remove()
        if kw.get("return_dict_in_generate"):
            return g
        return g[0][ctx["input_ids"].shape[1]:].tolist()


def penal(R, ctx, ids, lg):
    """Áp xử lý logits của generation lên logits thô tại từng vị trí (tiền tố thật)."""
    from transformers import RepetitionPenaltyLogitsProcessor
    rp = R.m.generation_config.repetition_penalty
    if not rp or rp == 1:
        return lg.float()
    pr = RepetitionPenaltyLogitsProcessor(rp)
    p = ctx["input_ids"][0].tolist()
    return torch.stack([pr(torch.tensor([p + ids[:t]], device=lg.device), lg[t][None].float().clone())[0] for t in range(len(ids))])


def raster(R, ctx, ny, nx, zs, img=None):
    """Thứ tự ô. Bỏ tạm các khối attention/MLP của tháp ảnh: khi đó vector một ô chỉ phụ thuộc pixel của đúng một ô, nên thứ tự kiểm được chính xác.
    → (số ô trong zs mà đổi pixel thì chỉ chính nó đổi, sai lệch tương đối khi hoán vị ngẫu nhiên MỌI ô, tương quan độ sáng ô với ảnh gốc).
    Bản 27/12 giữ nguyên các khối và đòi ô bị đổi pixel phải đổi mạnh nhất; điều đó sai trên mô hình thật vì attention lan sang ô khác."""
    px, tower = ctx["pixel_values"], R.m.model.visual
    n, dung, bl = ny * nx, 0, tower.blocks
    tower.blocks = torch.nn.ModuleList()
    try:
        V0 = R.vis(ctx)
        for z in zs:
            q = px.clone()
            q[4 * z:4 * z + 4] = -q[4 * z:4 * z + 4] + .7             # processor xếp patch theo khối gộp 2×2, khối theo raster
            d = (R.vis(ctx, q) - V0).norm(dim=1)
            khac = torch.cat([d[:z], d[z + 1:]]).max()
            dung += bool(d[z] > 0 and khac <= 1e-3 * d[z])
        pi = torch.randperm(n, generator=torch.Generator().manual_seed(101)).to(px.device)
        lech = float((R.vis(ctx, px[(pi[:, None] * 4 + torch.arange(4, device=px.device)).reshape(-1)]) - V0[pi]).norm(dim=1).max() / V0.norm(dim=1).median())
    finally:
        tower.blocks = bl
    r = 1.
    if img is not None:
        import numpy as np
        a = torch.tensor(np.asarray(img.convert("RGB").resize((nx * 28, ny * 28), 3))[..., 0].copy()).float()
        a = a.view(ny, 28, nx, 28).mean((1, 3)).flatten()              # độ sáng kênh đỏ từng ô, tính thẳng từ ảnh theo raster
        b = px.view(n, 4, -1)[..., :px.shape[1] // 3].float().mean((1, 2)).cpu()
        r = float(torch.corrcoef(torch.stack([a, b]))[0, 1])
    return dung, lech, r


def load_qwen(a, need):
    """Nạp s1_merged + sft_final (hoà một lần, FP16) hoặc bản đã hoà. Chỉ dùng tài sản cục bộ."""
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import transformers
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    ocr = {o["image"]: o for o in map(json.loads, open(Path(a.data) / "ocr.jsonl", encoding="utf-8")) if o["image"] in need}
    thieu = [i for i in need if i not in ocr or not (Path(a.data) / i).exists()]
    if thieu:
        raise Stop(f"THIẾU ảnh/OCR: {len(thieu)}")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    proc = AutoProcessor.from_pretrained(a.processor, local_files_only=True, **PIX)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt).eval()
    if a.adapter:
        from peft import PeftModel
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        m = PeftModel.from_pretrained(m, a.adapter).merge_and_unload().eval()
    from z1_model import sha
    ver = dict(torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0) if a.device != "cpu" else "cpu",
               dtype="float16", adapter=MD5_SFT if a.adapter else None, merged={p.name: sha(p) for p in sorted(Path(a.merged).glob("*.safetensors"))},
               tokenizer=sha(Path(a.processor) / "tokenizer.json"), ocr=sha(Path(a.data) / "ocr.jsonl"), gen=GEN, pix=PIX,
               repetition_penalty=m.generation_config.repetition_penalty, eos=m.generation_config.eos_token_id)
    return QwenRunner(m, proc, a.data, prompt_body, SYS, ocr), ver


def probe(R, task, Hv_head):
    """B1: 8 khoá P đầu theo thứ tự số + khoá P có prompt dài nhất. Bất kỳ lệch nào ⇒ dừng."""
    P = sorted(task["P"])
    dai = max(P, key=lambda k: task["grid"][k][1] * task["grid"][k][2] // 4 + len(R.p.tokenizer(R.chat(task["view"][k]))["input_ids"]))
    ks = P[:8] + ([dai] if dai not in P[:8] else [])
    rp = R.m.generation_config.repetition_penalty
    print(f"[probe] {len(ks)} khoá · repetition_penalty {rp} · EOS {sorted(R.eos)} · bias LM head {R.b is not None}", flush=True)
    if rp != 1.05:
        raise Stop(f"repetition_penalty {rp} ≠ 1,05 của trace cũ")
    for k in ks:
        ctx = R.prompt(task["view"][k])
        g, cu = R.grid(ctx), task["base_ids"][k]
        if list(g) != list(task["grid"][k]):
            raise Stop(f"LƯỚI LỆCH {k}: {g}")
        t0 = time.time()
        a = R.generate(ctx, None)
        t1 = time.time()
        hd = Hv_head(R)
        d = torch.ones(2 * R.W.shape[1] + 2, device=R.dev)
        b = R.generate(ctx, lambda h: hd(h, d))
        if not a == b == cu:
            raise Stop(f"SAI ID tại {k}: thường=trace {a == cu} · đầu tắt=trace {b == cu}")
        h, lg = R._forward(ctx, cu)
        lai = (F.linear(h, R.lm.weight, R.lm.bias).float() - lg.float()).abs().max().item()
        s = penal(R, ctx, cu, lg)
        am = s.argmax(-1)
        y = torch.tensor(cu, device=s.device)
        hut = (s.max(-1).values - s.gather(1, y[:, None])[:, 0]).max().item()          # 0 nếu argmax = ID đã sinh
        lech = max(abs(dict(map(tuple, p["top"])).get(i, 1e9) - float(s[t, i])) for t, p in enumerate(task["pos"][k]) for i in [p["argmax"]])
        ny, nx = g[1] // 2, g[2] // 2
        zs = [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1]
        from PIL import Image
        ra, hv, tq = raster(R, ctx, ny, nx, zs, Image.open(R.data / task["view"][k]["image"]))
        print(f"  {k} · lưới {g} · prompt {ctx['input_ids'].shape[1]} · {len(cu)} ID · {t1 - t0:.2f} s · ID thường = đầu tắt = trace · "
              f"LM_head(h) lệch {lai:.2g} · argmax trùng {int((am == y).sum())}/{len(cu)} (hụt lớn nhất {hut:.3f}) · điểm so trace lệch {lech:.3f} · "
              f"raster {ra}/{len(zs)}, hoán vị mọi ô lệch {hv:.2g}, tương quan với ảnh {tq:.4f}", flush=True)
        if lai > 1e-3 or hut > .3 or ra < len(zs) or not hv <= 1e-2 or not tq >= .99:
            raise Stop(f"INVALID_BASELINE tại {k}: LM_head/căn vị trí/thứ tự ô")
    if R.dev.type == "cuda":
        print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated(R.dev) / 2**30:.2f} GiB", flush=True)
