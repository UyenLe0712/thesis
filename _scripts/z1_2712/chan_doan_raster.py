# -*- coding: utf-8 -*-
"""Chẩn đoán lỗi probe raster 2/5 tại (99, 2): thứ tự ô sai thật hay phép kiểm sai. CPU, chỉ tháp ảnh gốc, chỉ đọc."""
import json, sys, time, glob, torch
from pathlib import Path
from PIL import Image
from safetensors import safe_open
from transformers import AutoProcessor, AutoConfig
from transformers.models.qwen2_5_vl.modeling_qwen2_5_vl import Qwen2_5_VisionTransformerPretrainedModel as VT
torch.set_num_threads(8)
S = glob.glob(str(Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/*"))[0]
cfg = AutoConfig.from_pretrained(S).vision_config
v = VT._from_config(cfg, dtype=torch.float32).eval()
sd = {}
with safe_open(S + "/model-00001-of-00002.safetensors", "pt") as f:
    for k in f.keys():
        if k.startswith("visual."): sd[k[7:]] = f.get_tensor(k).float()
print("nạp:", v.load_state_dict(sd, strict=False), "· full-attention ở lớp", v.fullatt_block_indexes, flush=True)
proc = AutoProcessor.from_pretrained(S, min_pixels=200704, max_pixels=1003520)
img = Image.open(sys.argv[1]).convert("RGB")
x = proc.image_processor(images=[img], return_tensors="pt")
px, thw = x["pixel_values"], x["image_grid_thw"]
ny, nx = int(thw[0, 1]) // 2, int(thw[0, 2]) // 2; n = ny * nx
print("ô", ny, "×", nx, "· ảnh", img.size, flush=True)
def vis(p):
    with torch.no_grad(): o = v(p, grid_thw=thw)
    return o if torch.is_tensor(o) else o.pooler_output
def doi(z):
    q = px.clone(); q[4*z:4*z+4] = -q[4*z:4*z+4] + .7; return q
# --- 1. bỏ mọi khối attention/MLP: mỗi ô đầu ra chỉ phụ thuộc pixel của một ô ⇒ kiểm chính xác thứ tự cho mọi ô
bl = v.blocks; v.blocks = torch.nn.ModuleList()
V = vis(px)
g = torch.Generator().manual_seed(0); pi = torch.randperm(n, generator=g)
idx = (pi[:, None] * 4 + torch.arange(4)).reshape(-1)
print("1a. hoán vị ngẫu nhiên các ô đầu vào ⇒ đầu ra hoán vị y hệt: lệch lớn nhất", float((vis(px[idx]) - V[pi]).abs().max()))
dung = 0
for z in range(0, n, 7):
    d = (vis(doi(z)) - V).norm(dim=1); dung += int(d.argmax()) == z and int((d > 0).sum()) == 1
print(f"1b. đổi một ô ⇒ đúng một ô đầu ra đổi và là chính nó: {dung}/{len(range(0, n, 7))}", flush=True)
v.blocks = bl
# 1c. ô z trong pixel_values có phải ô raster z của ảnh: dựng lại từ ảnh đã resize
R = torch.arange(n).view(ny, nx).float()
im2 = Image.fromarray((R / n * 255).byte().numpy()).resize((nx * 28, ny * 28), 0).convert("RGB")
p2 = proc.image_processor(images=[im2], return_tensors="pt"); m = p2["pixel_values"].view(n, 4, -1).mean((1, 2))
print("1c. processor xếp ô theo raster: lưới", p2["image_grid_thw"].tolist(), "· độ sáng tăng dần theo z:", bool((m[1:] >= m[:-1] - 1e-4).all()), flush=True)
# --- 2. tháp đầy đủ, đúng năm ô của probe
t = time.time(); V = vis(px); nm = V.norm(dim=1)
print(f"2. chuẩn vector ô: trung vị {nm.median():.1f} · lớn nhất {nm.max():.1f} · {time.time()-t:.0f} s/lượt", flush=True)
yx = lambda z: (z // nx, z % nx)
ds = {}
for z in [0, nx - 1, nx, ny * nx // 2 + nx // 3, ny * nx - 1]:
    d = (vis(doi(z)) - V).norm(dim=1); ds[z] = d; a = int(d.argmax()); r = d / nm
    print(f"  ô {yx(z)}: |ΔV| tại ô {d[z]:.1f}, hạng {int((d > d[z]).sum()) + 1}/{n} · lớn nhất ở {yx(a)} = {d[a]:.1f} (chuẩn gốc {nm[a]:.1f}) · "
          f"tương đối: tại ô {r[z]:.2f}, hạng {int((r > r[z]).sum()) + 1} · đạt argmax: {a == z} · pixel ô gốc lệch chuẩn {px[4*z:4*z+4].std():.3f}", flush=True)
torch.save(dict(V=V, ds=ds, ny=ny, nx=nx), sys.argv[2])
