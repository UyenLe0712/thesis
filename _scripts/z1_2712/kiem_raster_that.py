# -*- coding: utf-8 -*-
"""Chạy đúng hàm z1_qwen.raster mới trên tháp ảnh thật (trọng số gốc, CPU) với chín ảnh của probe."""
import glob, json, sys, types, torch
from pathlib import Path
from PIL import Image
from safetensors import safe_open
from transformers import AutoProcessor, AutoConfig
from transformers.models.qwen2_5_vl.modeling_qwen2_5_vl import Qwen2_5_VisionTransformerPretrainedModel as VT
import z1_qwen as Q
S = glob.glob(str(Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/*"))[0]
v = VT._from_config(AutoConfig.from_pretrained(S).vision_config, dtype=torch.float32).eval()
with safe_open(S + "/model-00001-of-00002.safetensors", "pt") as f:
    v.load_state_dict({k[7:]: f.get_tensor(k).float() for k in f.keys() if k.startswith("visual.")})
pr = AutoProcessor.from_pretrained(S, **Q.PIX)
def vis(ctx, p=None):
    with torch.no_grad(): o = v(ctx["pixel_values"] if p is None else p, grid_thw=ctx["image_grid_thw"])
    return o.pooler_output if not torch.is_tensor(o) else o
R = types.SimpleNamespace(m=types.SimpleNamespace(model=types.SimpleNamespace(visual=v)), vis=vis)
for p in sys.argv[1:]:
    im = Image.open(p); c = pr.image_processor(images=[im.convert("RGB")], return_tensors="pt")
    g = c["image_grid_thw"][0].tolist(); ny, nx = g[1] // 2, g[2] // 2
    print(Path(p).name, g, Q.raster(R, c, ny, nx, [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1], im), "· số khối trả lại", len(v.blocks), flush=True)
