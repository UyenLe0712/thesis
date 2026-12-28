# -*- coding: utf-8 -*-
"""AH1 · nạp SFT-cont thật (chỉ khi có cờ duyệt). Prompt, EOS và cách nạp theo _scripts/z1_2712/z1_qwen.py, chỉ dùng tệp cục bộ."""
import hashlib, json, os, sys
from pathlib import Path
import torch
from ah1_data import Stop, sha_file

MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
PIX = dict(min_pixels=200704, max_pixels=1003520)
GEN = dict(max_new_tokens=96, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)


class ChuVe:
    """Phần chữ: SYS + ảnh + '\\n' + prompt_body. Tách riêng để kiểm độ dài trên CPU mà không nạp mô hình."""

    def __init__(self, repo, data, proc, task):
        sys.path.insert(0, str(Path(repo) / "harness"))
        from build_branch_data import SYS, prompt_body
        self.sys, self.body, self.p, self.task, self.data = SYS, prompt_body, proc, task, Path(data)
        can = {v["image"] for v in task["view"].values()}
        with open(self.data / "ocr.jsonl", encoding="utf-8") as f:
            self.ocr = {o["image"]: o for o in map(json.loads, f) if o["image"] in can}
        if can - set(self.ocr):
            raise Stop(f"THIẾU OCR: {len(can - set(self.ocr))}")
        self.end = proc.tokenizer.convert_tokens_to_ids("<|im_end|>")

    def chat(self, k):
        v = self.task["view"][k]
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr[v["image"]])}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def gold_ids(self, k):
        return self.p.tokenizer(self.task["gold"][k], add_special_tokens=False)["input_ids"] + [self.end]

    def do_dai_prompt(self, k):
        _, h, w = self.task["grid"][k]
        return len(self.p.tokenizer(self.chat(k))["input_ids"]) - 1 + h * w // 4   # một <|image_pad|> nở thành h·w/4

    def do_dai(self, k):
        return self.do_dai_prompt(k) + len(self.gold_ids(k))


class RQwen(ChuVe):
    def __init__(self, model, *a):
        super().__init__(*a)
        self.model = model.eval().requires_grad_(False)
        self.img_id, self.merge = model.config.image_token_id, model.config.vision_config.spatial_merge_size
        e = model.generation_config.eos_token_id
        if self.end not in (e if isinstance(e, (list, tuple)) else [e]):
            raise Stop("<|im_end|> không phải EOS")
        if model.generation_config.repetition_penalty != 1.05:
            raise Stop("repetition_penalty khác 1,05 của trace cũ")

    def prompt(self, k):
        from PIL import Image
        with Image.open(self.data / self.task["view"][k]["image"]) as im:
            return dict(self.p(text=[self.chat(k)], images=[im.convert("RGB")], return_tensors="pt").to(self.model.device))

    def sinh(self, ctx):
        with torch.no_grad():
            g = self.model.generate(**ctx, **GEN)
        return g[0, ctx["input_ids"].shape[1]:].tolist()


def bo_xu_ly(path):
    from transformers import AutoProcessor
    return AutoProcessor.from_pretrained(path, local_files_only=True, **PIX)


def nap(a, task):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import transformers
    from transformers import Qwen2_5_VLForConditionalGeneration
    thieu = [v["image"] for v in task["view"].values() if not (Path(a.data) / v["image"]).exists()]
    if thieu:
        raise Stop(f"THIẾU ẢNH: {len(thieu)}")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt)
    if a.adapter:
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        from peft import PeftModel
        m = PeftModel.from_pretrained(m, a.adapter).merge_and_unload()
    elif not a.merged_sha or sha_dir(a.merged) != a.merged_sha:
        raise Stop("không có --adapter thì phải khai --merged-sha của sft_cont_merged đã kiểm")
    R = RQwen(m, a.repo, a.data, bo_xu_ly(a.processor), task)
    ver = dict(torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0) if a.device != "cpu" else "cpu", dtype="float16",
               backend=m.config._attn_implementation, adapter=MD5_SFT if a.adapter else None, merged=sha_dir(a.merged), tokenizer=sha_file(Path(a.processor) / "tokenizer.json"),
               ocr=sha_file(Path(a.data) / "ocr.jsonl"), pix=PIX, gen={k: v for k, v in GEN.items()})
    return R, ver


def sha_dir(d):
    h = hashlib.sha256()
    for p in sorted(Path(d).glob("*.safetensors")):
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
    return h.hexdigest()
