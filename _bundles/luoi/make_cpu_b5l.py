"""Notebook Kaggle CPU kiểm bản sửa lô 128 (grpo_lon, rpp) của grpo_moi_b5.py trước khi tốn giờ GPU (29/11/2026).

Chạy trên đúng phiên bản của notebook GPU (transformers 5.20.2, TRL 0.29.1, PEFT 0.21.2); máy nhà chỉ kiểm được 5.14.1.
  P1  grpo_moi_b5.py --selftest-algo · --selftest-cpu · --selftest-vl (vá ảnh trùng cho cùng số, fp32 + bf16)
  P2  đường train thật (grpo_moi_b5.py --train qua thu.py, Qwen2.5-VL tí hon, ảnh màu riêng từng câu nhắc):
      grpo_lon và rpp, P 16 × G 8 = 128 câu/lô, 2 bước, có vá và B5_KHONG_VA=1 ⇒ log_history phải TRÙNG, log phải có
      `[b5 ảnh] 128 ảnh → xử lý 16 ảnh duy nhất`.
  P3  processor Qwen2.5-VL-3B thật (min/max_pixels như train) trên 16 ảnh màn hình thật × 8: mỗi biến thể một tiến
      trình con, đủ hai lần gọi như TRL (apply_chat_template rồi processor) ⇒ đỉnh RSS, thời gian, md5 đầu ra
      (pixel_values ép fp16 ở cả hai bên) phải trùng; bộ PIL và bộ nhanh.
KHÔNG bắt được: đỉnh VRAM T4, tốc độ trên GPU — phần đó cần probe k_luoi-b5l-pb-u.

python make_cpu_b5l.py <tài khoản> <tên kernel>
"""
import json, sys, os, hashlib

user, name = sys.argv[1:3]
H = os.path.dirname(os.path.abspath(__file__))
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
FILES = ["grpo_luoi.py", "grpo_spice.py", "build_branch_data.py", "grpo_codien.py", "grpo_moi_b5.py"]
MD5 = {f: md5(os.path.join(H, "ds", f) if os.path.exists(os.path.join(H, "ds", f)) else os.path.join(H, f"kit_{user}", f))
       for f in FILES}
assert MD5["grpo_moi_b5.py"] == md5(os.path.join(H, "..", "..", "harness", "grpo_moi_b5.py")), "kit chưa dựng lại"

WRAP = r'''"""python thu.py <file script> <cờ...>: chạy script như __main__ nhưng nạp mô hình tí hon."""
import os, sys, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
import grpo_spice as GS
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
TINY = "trl-internal-testing/tiny-Qwen2_5_VLForConditionalGeneration"
class AnyEq(int):
    def __eq__(self, o): return True
    __hash__ = int.__hash__
def nap(a):
    return AutoProcessor.from_pretrained(TINY), Qwen2_5_VLForConditionalGeneration.from_pretrained(TINY, dtype=torch.float32), torch.float32
GS.nap = nap
GS._n_s1 = lambda p: AnyEq(0)
f = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(f, run_name="__main__")
'''

RAM = r'''"""python ram.py <pil|fast> <goc|va> <thư mục ảnh> <tệp json ra>"""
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
'''

C1 = f'''import subprocess, sys, os, time, glob, shutil, hashlib, json
T0 = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh("apt-get -qq update && apt-get -qq install -y openjdk-8-jre-headless")
sh("update-alternatives --set java /usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java")
sh(f"{{sys.executable}} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate pycocoevalcap sacrebleu 2>&1 | tail -3")
sh(f"{{sys.executable}} -m pip uninstall -y -q torchao")
r = subprocess.run([sys.executable, "-c", "import trl, transformers, peft; print(trl.__version__, transformers.__version__, peft.__version__)"], capture_output=True, text=True)
print(r.stdout, r.stderr[-500:], flush=True)
assert r.stdout.split() == ["0.29.1", "5.20.2", "0.21.2"], "DUNG: lech phien ban"
W = "/kaggle/working"; S = f"{{W}}/s"; OUT = f"{{W}}/out"
os.makedirs(S, exist_ok=True); os.makedirs(OUT, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
MD5 = {MD5!r}
for f, h in MD5.items():
    k = [p for p in glob.glob(f"/kaggle/input/**/{{f}}", recursive=True) if "/notebooks/" not in p]
    if len(k) > 1: k = [p for p in k if md5(p) == MD5[f]]
    assert len(k) == 1, f"DUNG: can dung mot {{f}}, thay {{k}}"
    shutil.copyfile(k[0], f"{{S}}/{{f}}"); assert md5(f"{{S}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
open(f"{{S}}/thu.py", "w").write({WRAP!r})
open(f"{{S}}/ram.py", "w").write({RAM!r})
import importlib.util
SPL = list(importlib.util.find_spec("pycocoevalcap").submodule_search_locations)[0] + "/spice/lib"
for j, sz in {{"stanford-corenlp-3.6.0.jar": 7270741, "stanford-corenlp-3.6.0-models.jar": 378116526}}.items():
    src = glob.glob(f"/kaggle/input/**/{{j}}", recursive=True); assert src, f"DUNG: thieu {{j}}"
    shutil.copyfile(src[0], f"{{SPL}}/{{j}}"); assert os.path.getsize(f"{{SPL}}/{{j}}") == sz
REAL = next(r for r, d, f in os.walk("/kaggle/input") if "adapter_s1_seed101" in d and "images" in d)
# bundle nhỏ cho P2: dữ liệu thật (câu nhắc, câu chuẩn, OCR), ảnh 112x224 MÀU RIÊNG từng tệp (để thấy 16 ảnh duy nhất/lô)
B = "/tmp/bundle_thu"
os.makedirs(f"{{B}}/adapter_s1_seed101", exist_ok=True)
for f in ("p1_train_rows.jsonl", "p1_val_rows.jsonl", "ocr.jsonl"):
    shutil.copyfile(f"{{REAL}}/{{f}}", f"{{B}}/{{f}}")
from PIL import Image
for l in open(f"{{B}}/p1_train_rows.jsonl"):
    rel = json.loads(l)["image"]; p = f"{{B}}/" + rel; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        d = hashlib.md5(rel.encode()).digest()
        Image.new("RGB", (112, 224), (d[0], d[1], d[2])).save(p)
json.dump({{"r": 8, "lora_alpha": 16, "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj"]}}, open(f"{{B}}/adapter_s1_seed101/adapter_config.json", "w"))
# 16 ảnh màn hình thật cho P3
A3 = "/tmp/anh_that"; os.makedirs(A3, exist_ok=True)
for p in sorted(x for x in glob.glob(f"{{REAL}}/images/**/*", recursive=True) if x.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))[:16]:
    shutil.copyfile(p, f"{{A3}}/{{os.path.basename(p)}}")
print("anh that:", len(os.listdir(A3)), "· chuan bi xong", round(time.time() - T0), "s", flush=True)
assert len(os.listdir(A3)) == 16
ENV = {{**os.environ, "CUDA_VISIBLE_DEVICES": "", "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONIOENCODING": "utf-8"}}
KQ = {{}}
'''

C2 = '''# P1: ba selftest của grpo_moi_b5.py
for a in (["--selftest-algo"], ["--selftest-cpu", "--out", f"{OUT}/p1_cpu"], ["--selftest-vl", "--out", f"{OUT}/p1_vl"]):
    t = time.time()
    r = subprocess.run([sys.executable, "grpo_moi_b5.py", *a], cwd=S, capture_output=True, text=True, env=ENV)
    L = (r.stdout + r.stderr).splitlines()
    open(f"{OUT}/p1{a[0]}.log", "w").write("\\n".join(L))
    for l in L:
        if l.startswith(("✅", "⛔", "[float32", "[bfloat16", "{\\"float32", "trl ")): print("     ", l[:400], flush=True)
    KQ["P1 " + a[0]] = dat = r.returncode == 0 and any(l.startswith("✅") for l in L)
    print(f"{(time.time()-T0)/60:5.1f} ph · {'DAT' if dat else 'LOI'} P1 {a[0]} · {time.time()-t:.0f} s", flush=True)
    if not dat: print("\\n".join("      | " + l for l in L[-30:]), flush=True)
'''

C3 = '''# P2: đường train thật, lô 128 câu (P 16 × G 8), 2 bước; có vá và không vá phải cho cùng log_history
LH = {}
for al in ("grpo_lon", "rpp"):
    for va in (True, False):
        tag = f"{al}_{'va' if va else 'goc'}"
        o = f"{OUT}/p2_{tag}"; shutil.rmtree(o, ignore_errors=True)
        cmd = [sys.executable, "thu.py", "grpo_moi_b5.py", "--train", "--no-q4", "--bs", "4", "--accum", "4", "--gen-chunk", "8",
               "--algo", al, "--reward", "spice", "--seed", "101", "--bundle", B, "--merged", "x", "--out", o,
               "--b5-prompts", "16", "--b5-max-steps", "2"]
        t = time.time()
        with open(f"{OUT}/p2_{tag}.log", "w") as lg:
            p = subprocess.run(cmd, cwd=S, stdout=lg, stderr=subprocess.STDOUT, text=True, env={**ENV, "B5_KHONG_VA": "0" if va else "1"})
        L = open(f"{OUT}/p2_{tag}.log", errors="ignore").read().splitlines()
        hp = f"{o}/log_history.json"
        h = json.load(open(hp)) if os.path.exists(hp) else []
        LH[tag] = [{k: v for k, v in x.items() if not k.endswith(("time", "runtime", "_per_second"))} for x in h]
        buoc = max([x.get("step", 0) for x in h] or [0])
        anh = [l for l in L if l.startswith("[b5 ảnh]")]
        dat = p.returncode == 0 and buoc >= 2 and not any("Traceback" in l for l in L) and \\
            (any("128 ảnh → xử lý 16 ảnh duy nhất" in l for l in anh) if va else not anh)
        KQ[f"P2 {tag}"] = dat
        print(f"{(time.time()-T0)/60:5.1f} ph · {'DAT' if dat else 'LOI'} P2 {tag} · ma {p.returncode} · buoc {buoc} · {time.time()-t:.0f} s", flush=True)
        for l in L:
            if l.startswith(("[b5]", "[b5 ảnh]", "[cấu hình]", "[đè cấu hình]")): print("     ", l[:300], flush=True)
        if h:
            print("      log cuoi:", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in h[-1].items()
                  if k.startswith(("reward", "luoi", "loss", "kl", "step"))}, flush=True)
        if not dat: print("\\n".join("      | " + l for l in L[-30:]), flush=True)
    trung = LH[f"{al}_va"] == LH[f"{al}_goc"] and len(LH[f"{al}_va"]) > 0
    KQ[f"P2 {al}: vá = gốc"] = trung
    print(f"      {al}: log_history có vá {'TRÙNG' if trung else 'KHÁC'} không vá", flush=True)
    if not trung:
        for x, y in zip(LH[f"{al}_va"], LH[f"{al}_goc"]):
            print("        va ", {k: v for k, v in x.items() if x.get(k) != y.get(k)}, "\\n        goc", {k: v for k, v in y.items() if x.get(k) != y.get(k)})
'''

C4 = '''# P3: processor Qwen2.5-VL-3B thật, 16 ảnh màn hình thật × 8, đủ hai lần gọi như TRL
R3 = {}
for kieu in ("pil", "fast"):
    for bien in ("goc", "va"):
        t = time.time()
        f = f"{OUT}/p3_{kieu}_{bien}.json"
        r = subprocess.run([sys.executable, "ram.py", kieu, bien, A3, f], cwd=S, capture_output=True, text=True, env=ENV)
        open(f"{OUT}/p3_{kieu}_{bien}.log", "w").write(r.stdout + r.stderr)
        R3[(kieu, bien)] = json.load(open(f)) if r.returncode == 0 and os.path.exists(f) else None
        x = R3[(kieu, bien)]
        print(f"{(time.time()-T0)/60:5.1f} ph · P3 {kieu} {bien} · " + (f"{x['lop']} · {x['giay']} s · đỉnh RSS {x['rss_dinh_gb']} GB (trước {x['rss_truoc_gb']}) · pv {x['pv_shape']} {x['pv_dtype']}" if x else "LOI\\n" + (r.stdout + r.stderr)[-1500:]), flush=True)
    g, v = R3[(kieu, "goc")], R3[(kieu, "va")]
    KQ[f"P3 {kieu}: chạy được"] = bool(g and v)
    KQ[f"P3 {kieu}: md5 trùng"] = bool(g and v) and g["md5"] == v["md5"]
    KQ[f"P3 {kieu}: RAM giảm"] = bool(g and v) and v["rss_dinh_gb"] < g["rss_dinh_gb"]
    if g and v and g["md5"] != v["md5"]:
        print("      khác:", [k for k in g["md5"] if g["md5"][k] != v["md5"].get(k)], flush=True)
json.dump({"kq": KQ, "p3": {f"{a}_{b}": x for (a, b), x in R3.items()}}, open(f"{OUT}/ket_qua.json", "w"), indent=1, ensure_ascii=False)
shutil.make_archive(f"{W}/thu_cpu_b5l", "zip", OUT)
print("\\n".join(f"  {'DAT' if v else 'LOI'}  {k}" for k, v in KQ.items()))
print("\\nTONG:", sum(KQ.values()), "/", len(KQ), "dat ·", round((time.time() - T0) / 60, 1), "ph", flush=True)
assert all(KQ.values()), [k for k, v in KQ.items() if not v]
'''

C3B = '''# P2b (29/11 tối): grad_norm P2 lệch giữa có vá và không vá dù loss/thưởng/lợi thế trùng ⇒ kiểm có phải bất định CPU
# (a) lô 128, không vá chạy HAI lần: grad_norm lệch nhau ⇒ bất định, không do vá
# (b) OMP_NUM_THREADS=1, lô 32 (P 4): có vá vs không vá phải trùng TUYỆT ĐỐI cả grad_norm
LH = {}
def chay(tag, al, va, P, mot_luong):
    o = f"{OUT}/p2b_{tag}"; shutil.rmtree(o, ignore_errors=True)
    cmd = [sys.executable, "thu.py", "grpo_moi_b5.py", "--train", "--no-q4", "--bs", "4", "--accum", "4", "--gen-chunk", "8",
           "--algo", al, "--reward", "spice", "--seed", "101", "--bundle", B, "--merged", "x", "--out", o,
           "--b5-prompts", str(P), "--b5-max-steps", "2"]
    env = {**ENV, "B5_KHONG_VA": "0" if va else "1"}
    if mot_luong: env.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    t = time.time()
    with open(f"{o}.log", "w") as lg:
        p = subprocess.run(cmd, cwd=S, stdout=lg, stderr=subprocess.STDOUT, text=True, env=env)
    h = json.load(open(f"{o}/log_history.json")) if os.path.exists(f"{o}/log_history.json") else []
    LH[tag] = [{k: v for k, v in x.items() if not k.endswith(("time", "runtime", "_per_second"))} for x in h]
    KQ[f"P2b {tag} chạy"] = p.returncode == 0 and len(h) > 0
    print(f"{(time.time()-T0)/60:5.1f} ph · P2b {tag} · ma {p.returncode} · {time.time()-t:.0f} s · grad_norm {[round(x['grad_norm'], 7) for x in h if 'grad_norm' in x]}", flush=True)
def khac(a, b):
    return sorted({k for x, y in zip(LH[a], LH[b]) for k in set(x) | set(y) if x.get(k) != y.get(k)}) + ([] if len(LH[a]) == len(LH[b]) else ["<số dòng>"])
chay("goc1", "rpp", False, 16, False)
chay("goc2", "rpp", False, 16, False)
d = khac("goc1", "goc2")
print("      (a) không vá × 2, lô 128: khác ở", d or "KHÔNG trường nào", flush=True)
KQ["P2b (a) đã chạy so"] = True
chay("l1_goc", "rpp", False, 4, True)
chay("l1_va", "rpp", True, 4, True)
chay("l1_goc2", "rpp", False, 4, True)
d1 = khac("l1_goc", "l1_va"); d0 = khac("l1_goc", "l1_goc2")
print("      (b) một luồng, lô 32: gốc vs gốc khác ở", d0 or "KHÔNG trường nào", "· vá vs gốc khác ở", d1 or "KHÔNG trường nào", flush=True)
KQ["P2b (b) một luồng: vá = gốc"] = not d1 or d1 == d0
json.dump({"kq": KQ, "khac_a": d, "khac_b_va": d1, "khac_b_goc": d0}, open(f"{OUT}/ket_qua_p2b.json", "w"), indent=1, ensure_ascii=False)
shutil.make_archive(f"{W}/thu_cpu_b5l_p2b", "zip", OUT)
print("\\n".join(f"  {'DAT' if v else 'LOI'}  {k}" for k, v in KQ.items()))
assert all(KQ.values()), [k for k, v in KQ.items() if not v]
'''

CAC = (C1, C3B) if os.environ.get("P2B") == "1" else (C1, C2, C3, C4)
cells = [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)}
         for c in CAC]
nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
d = os.path.join(H, f"k_{name}")
os.makedirs(d, exist_ok=True)
json.dump(nb, open(os.path.join(d, f"{name}.ipynb"), "w"), ensure_ascii=False, indent=1)
meta = {"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python",
        "kernel_type": "notebook", "is_private": "true", "enable_gpu": "false", "enable_internet": "true",
        "dataset_sources": [f"{user}/fgrb-p1-bundle", f"{user}/grpo-luoi-script", f"{user}/luoi-kit"],
        "competition_sources": [], "kernel_sources": []}
json.dump(meta, open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
print("đã dựng", d, "· md5 grpo_moi_b5.py", MD5["grpo_moi_b5.py"][:8])
