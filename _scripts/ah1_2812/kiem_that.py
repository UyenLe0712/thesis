# -*- coding: utf-8 -*-
"""Đối chiếu đường vào thật trên CPU, KHÔNG nạp mô hình 3B: tokenizer/processor cục bộ, độ dài, số token ảnh, khoá probe.
Chạy: python -B kiem_that.py REPO THƯ_MỤC_ẢNH_OCR SNAPSHOT_QWEN"""
import json, os, statistics as st, sys
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ah1_data as D, ah1_qwen as Q
from ah1_moc import tang
repo, data, snap = sys.argv[1:4]
t = D.task(repo)
c = json.load(open(Path(snap) / "config.json"))
s, r = tang(c["num_hidden_layers"])
print(f"config: N={c['num_hidden_layers']} · nguồn {s} · nhận {r} · query heads {c['num_attention_heads']} · KV heads {c['num_key_value_heads']} · head_dim {c['hidden_size'] // c['num_attention_heads']} "
      f"· use_sliding_window {c['use_sliding_window']} · M cỡ {c['num_attention_heads']}×{2 * c['num_attention_heads']}")
V = Q.ChuVe(repo, data, Q.bo_xu_ly(snap), t)
B = t["B"]
L, T = {k: V.do_dai_prompt(k) for k in B}, {k: len(V.gold_ids(k)) for k in B}
I = {k: t["grid"][k][1] * t["grid"][k][2] // 4 for k in B}
f = lambda d: f"nhỏ nhất {min(d.values())}, trung vị {st.median(d.values())}, lớn nhất {max(d.values())}"
print(f"prompt đã nở token ảnh: {f(L)}\ntoken câu chuẩn gồm EOS: {f(T)}, tổng {sum(T.values())}\ntoken ảnh: {f(I)} · hàng can thiệp tổng {sum(T.values()) - len(B)}")
nang = max(B, key=lambda k: (L[k] + T[k], [-v for v in k]))
print(f"khoá probe: 8 khoá đầu {B[:8]} + khoá nặng nhất {nang} (L {L[nang]}, T {T[nang]}, lưới {t['grid'][nang]})")
co = [k for k in B if (Path(data) / t["view"][k]["image"]).exists()]
print(f"ảnh có trên máy: {len(co)}/{len(B)} · OCR đủ {len(V.ocr)}")
from PIL import Image
n = 0
for k in [k for k in dict.fromkeys(B[:8] + [nang]) if k in co]:
    x = V.p(text=[V.chat(k)], images=[Image.open(Path(data) / t["view"][k]["image"]).convert("RGB")], return_tensors="pt")
    assert x["image_grid_thw"][0].tolist() == t["grid"][k] and x["input_ids"].shape[1] == L[k] and int((x["input_ids"] == c["image_token_id"]).sum()) == I[k], k
    n += 1
print(f"processor thật trên {n} khoá probe: lưới = trace, độ dài và số token ảnh khớp cách tính")
