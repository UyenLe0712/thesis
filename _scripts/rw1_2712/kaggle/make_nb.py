# -*- coding: utf-8 -*-
"""Kernel Kaggle T4 cho RW1 pha B: tải Qwen gốc (HF, user cho phép 27/12), hoà S1, probe nhỏ, đạt thì trace 1.000 bước (chỉ greedy)."""
import hashlib, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
DS = {p.name: sha(p) for p in sorted((H / "ds").glob("*")) if p.name != "dataset-metadata.json"}
W1, W2 = sys.argv[1:3]
BASE = {"model-00001-of-00002.safetensors": W1, "model-00002-of-00002.safetensors": W2,
        "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "preprocessor_config.json": "f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0",
        "chat_template.json": "ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96",
        "generation_config.json": "533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9"}
c0 = '''import subprocess, sys, os, time, glob, json, shutil, hashlib, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import transformers, peft, torch; print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), torch.cuda.get_device_name(0)); assert (transformers.__version__, peft.__version__) == ('5.20.2', '0.21.2')" \'\'\') == 0, "DUNG: moi truong"
'''
c1 = f'''W = "/kaggle/working"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/sa3_mau.py", recursive=True) if "/notebooks/" not in p]; assert len(D) == 1, D; D = D[0]
G = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/rw1_probe.py", recursive=True) if "/notebooks/" not in p]; assert len(G) == 1, G; G = G[0]
for f, h in {DS!r}.items():
    assert sha(f"{{G}}/{{f}}") == h, f"DUNG: {{f}} lech hash"
assert len(glob.glob(f"{{D}}/images/*.png")) == 1000
# REPO rut gon chi doc: dung duong dan ma RW1 can
R = "/kaggle/temp/repo"; C = "/kaggle/temp/rw1"
for d in ("harness", "runs/sa_spice_v3/split", "runs/sa_spice_v3/mau_k1"): os.makedirs(f"{{R}}/{{d}}", exist_ok=True)
shutil.copyfile(f"{{D}}/build_branch_data.py", f"{{R}}/harness/build_branch_data.py")
shutil.copyfile(f"{{D}}/train_v3.jsonl", f"{{R}}/runs/sa_spice_v3/split/train_v3.jsonl")
for i in (0, 1): shutil.copyfile(f"{{G}}/mau_{{i}}.jsonl", f"{{R}}/runs/sa_spice_v3/mau_k1/mau_{{i}}.jsonl")
os.makedirs(C, exist_ok=True)
for p in glob.glob(f"{{G}}/rw1*.py"): shutil.copy(p, C)
print("goi du lieu OK", D, G, flush=True)
from huggingface_hub import snapshot_download
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
Q = snapshot_download("Qwen/Qwen2.5-VL-3B-Instruct", revision="66285546d2b821cf421d4f5eb2576359d3770cd3")
for f, h in {BASE!r}.items():
    assert sha(f"{{Q}}/{{f}}") == h, f"DUNG: {{f}} lech ban tren may"
print("Qwen goc trung hash ban tren may", flush=True)
ENV = {{**os.environ, "TQDM_DISABLE": "1", "PYTHONUNBUFFERED": "1", "CUDA_VISIBLE_DEVICES": "0", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}}
M = "/kaggle/temp/s1_merged"
r = subprocess.run([sys.executable, f"{{D}}/grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", M], cwd=W, capture_output=True, text=True, env=ENV)
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa S1 loi"
def chay(ten, *them):
    log = f"{{W}}/{{ten}}.log"; t0 = time.time()
    cmd = [sys.executable, "-B", "-u", f"{{C}}/rw1.py", "probe", "--repo", R, "--data", D, "--processor", Q, "--merged", M, "--adapter", f"{{D}}/sft_final",
           "--device", "cuda:0", "--approved-probe", "--greedy-only", "--out", f"{{W}}/{{ten}}", *them]
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=W, stdout=f, stderr=subprocess.STDOUT, env=ENV)
        while q.poll() is None:
            time.sleep(60)
            L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
            print(f"{{(time.time()-T_NB)/60:6.1f}} phut · {{ten}} · {{L[-1][:160] if L else 'chua co dong'}}", flush=True)
            if time.time() - T_NB > 5 * 3600: q.terminate()
    print(open(log, errors="ignore").read()[-5000:], flush=True)
    print(f"--- {{ten}} · ma thoat {{q.returncode}} · {{(time.time()-t0)/60:.1f}} phut", flush=True)
    return q.returncode
'''
c2 = '''RC_NHO = chay("probe_small", "--small")
'''
c3 = '''RC_DU = chay("probe_v1", "--ghi-hong") if RC_NHO == 0 else None
print("probe nho", RC_NHO, "· du", RC_DU, flush=True)
'''
c4 = '''with zipfile.ZipFile(f"{W}/rw1_b_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for t in ("probe_small", "probe_v1"):
        for p in glob.glob(f"{W}/{t}/*") + glob.glob(f"{W}/{t}.log"): z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/rw1_b_out.zip") // 1024, "KB", flush=True)
assert RC_NHO == 0 and RC_DU == 0, "DUNG: xem log"
'''
cs = (c0, c1, c2, c3, c4)
for i, c in enumerate(cs):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cs)]}
(H / "k/rw1-b-27-12.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
U = "trangphuongngoc"
(H / "k/kernel-metadata.json").write_text(json.dumps({"id": f"{U}/rw1-b-27-12", "title": "rw1-b-27-12", "code_file": "rw1-b-27-12.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{U}/sa3-mau-train-v3", f"{U}/rw1-b-ds"], "competition_sources": [], "kernel_sources": []}, indent=1))
(H / "ds/dataset-metadata.json").write_text(json.dumps({"title": "rw1-b-ds", "id": f"{U}/rw1-b-ds", "licenses": [{"name": "other"}]}, indent=1))
print("ok", list(DS))
