"""python ram.py <pil|fast> <goc|va> <thư mục ảnh> <tệp json ra>"""
import sys, os, time, json, hashlib, resource, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grpo_moi_b5 as B
from grpo_spice import PIX
from transformers import AutoProcessor
from PIL import Image
kieu, bien, D, ra = sys.argv[1:5]
P = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-3B-Instruct", use_fast=(kieu == "fast"), **PIX)
fs = sorted(os.listdir(D))[:16]
imgs = [Image.open(os.path.join(D, f)).convert("RGB") for f in fs for _ in range(8)]   # 8 bản giải mã riêng mỗi ảnh
r0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
if bien == "va":
    B.va_anh_trung(P.image_processor, torch.float16, log=lambda *a, **k: None)
msg = lambda im: [{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": "Describe the next step."}]}]
t = time.time()
c = P.apply_chat_template([msg(im) for im in imgs], add_generation_prompt=True, tokenize=True, return_dict=True, padding=True)
txt = [P.apply_chat_template(msg(im), add_generation_prompt=True, tokenize=False) for im in imgs]
o = P(images=[[im] for im in imgs], text=txt, padding=True, return_tensors="pt")
giay = time.time() - t
r1 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
def h(x, k):
    v = torch.as_tensor(x[k])
    if k == "pixel_values":
        v = v.to(torch.float16)
    return hashlib.md5(v.contiguous().numpy().tobytes()).hexdigest()
kq = dict(lop=type(P.image_processor).__name__, bien=bien, so_anh=len(imgs), giay=round(giay, 1), rss_dinh_gb=round(r1, 2),
          rss_truoc_gb=round(r0, 2), pv_dtype=[str(torch.as_tensor(c["pixel_values"]).dtype), str(o["pixel_values"].dtype)],
          pv_shape=list(o["pixel_values"].shape),
          md5={f"{ten}.{k}": h(x, k) for ten, x in (("act", c), ("proc", o)) for k in sorted(x.keys())})
json.dump(kq, open(ra, "w"), indent=1)
print(json.dumps(kq, ensure_ascii=False), flush=True)
