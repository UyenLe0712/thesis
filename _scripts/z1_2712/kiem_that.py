# -*- coding: utf-8 -*-
"""Kiểm đường dữ liệu thật trên CPU, không nạp mô hình: tokenizer cục bộ, độ dài, bộ đếm trên câu nền, số cặp phải chấm.
Chạy: python -B kiem_that.py REPO SNAPSHOT_QWEN"""
import os, statistics as st, sys, time
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import z1, z1_score as C, z1_sum as S
repo, snap = sys.argv[1:3]
t, *_ = z1.that(repo)
sys.path.insert(0, repo + "/harness")
from metric_exec import canon_action
L = t["nhom"]["L"]
gen = {(a, k, h): t["base"][k] for a in S.ARMS for k in L for h in "GD"}
viec = C.cap(gen, t["base"], L)
old = C.cu(t["Q"], set(viec))
print(f"câu nền L: {len(viec)} cặp duy nhất, {len(old)} cặp đã có điểm cũ, {sum(v is None for v in old.values())} không có toạ độ")
r = S.report(S.table(L, gen, t["base"], old, t["box"], lambda s: canon_action(s, strict_back=True)), t["nhom"], t["pkg"], 200)
n = r["L"]["dem"]["BASE"]
print(f"BASE trên L (điểm cũ, điểm trong hộp thuần): trúng G {n['g']}/142 · trúng D {n['d']}/142 · ngoài cả hai {n['ngoai']} · PairHit {n['pair']}")
assert all(r["L"]["dem"][a] == n for a in S.ARMS) and n["pair"] == n["doi_cau"] == 0
nG, nD = [len(t["G"][k]) for k in t["P"]], [len(t["D"][k]) for k in L]
print(f"ô mỗi hộp, trung vị: G trên P {st.median(nG)} · G trên L {st.median(len(t['G'][k]) for k in L)} · D trên L {st.median(nD)} · tỉ lệ ô G/toàn màn trung vị "
      f"{st.median(len(t['G'][k]) * 4 / t['grid'][k][1] / t['grid'][k][2] for k in t['P']):.4f}")
from transformers import AutoTokenizer
tk = AutoTokenizer.from_pretrained(snap, local_files_only=True)
enc = lambda s: tk(s, add_special_tokens=False)["input_ids"]
dau = "<|im_start|>assistant\n"
ids = {k: enc(t["gold"][k]) + [tk.convert_tokens_to_ids("<|im_end|>")] for k in t["P"]}
gop = sum(enc(dau + t["gold"][k] + "<|im_end|>") == enc(dau) + ids[k] for k in t["P"])
d = [len(v) for v in ids.values()]
print(f"tokenizer {tk.vocab_size} · câu chuẩn P gồm EOS: tổng {sum(d)} token, trung vị {st.median(d)}, dài nhất {max(d)} · mã hoá riêng = mã hoá trong template {gop}/610")
Z = [t["grid"][k][1] * t["grid"][k][2] // 4 for k in t["P"]]
print(f"ô mỗi ảnh: trung vị {st.median(Z)}, lớn nhất {max(Z)} · cache dự kiến {(sum(d) * 2048 + (610 + 3 * 142) * 4098) * 4 / 2**20:.0f} MiB (H = Hv = 2048, FP32)")
print("token câu nền L: trung vị", st.median(len(t["base_ids"][k]) for k in L))
