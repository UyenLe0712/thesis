# -*- coding: utf-8 -*-
"""Dựng gói Kaggle cho AH1 pha B1 (probe ≤ 9 khoá). CHỈ dựng tệp trên máy, không đẩy lên. Chạy: python -B make_nb.py REPO"""
import hashlib, json, shutil, sys
from pathlib import Path
H, REPO = Path(__file__).resolve().parent, Path(sys.argv[1]).resolve()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
TEP = ["runs/sa_spice_v3/split/train_v3.jsonl", "runs/rw1/probe_v1/trace_greedy.jsonl", "harness/build_branch_data.py"]
ds, kn = H / "ds", H / "k_b1"
for d in (ds, kn):
    d.mkdir(exist_ok=True)
    for p in d.iterdir():
        p.unlink()
M = {t.replace("/", "__"): t for t in TEP}
for n, t in M.items():
    shutil.copyfile(REPO / t, ds / n)
for p in sorted(H.parent.glob("ah1*.py")):
    shutil.copyfile(p, ds / p.name)
HS = {p.name: sha(p) for p in sorted(ds.iterdir())}
U = "trangphuongngoc"
(ds / "dataset-metadata.json").write_text(json.dumps({"title": "ah1-b-ds", "id": f"{U}/ah1-b-ds", "licenses": [{"name": "other"}], "isPrivate": True}, indent=1))
BASE = {"model-00001-of-00002.safetensors": "41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8",
        "model-00002-of-00002.safetensors": "365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4",
        "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "preprocessor_config.json": "f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0",
        "chat_template.json": "ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96",
        "generation_config.json": "533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9"}
c0 = '''import subprocess, sys, os, time, glob, shutil, hashlib, zipfile
T_NB = time.time(); W = "/kaggle/working"
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import transformers, peft, torch; print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.get_device_name(0)); assert (transformers.__version__, peft.__version__) == ('5.20.2', '0.21.2')" \'\'\') == 0, "DUNG: moi truong"
'''
c1 = f'''def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
def mot(ten):
    L = [os.path.dirname(p) for p in glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True) if "/notebooks/" not in p]; assert len(L) == 1, L; return L[0]
D, G = mot("sa3_mau.py"), mot("ah1_moc.py")
R, C = "/kaggle/temp/repo", "/kaggle/temp/ah1"; os.makedirs(C, exist_ok=True)
for f, h in {HS!r}.items():
    assert sha(f"{{G}}/{{f}}") == h, f"DUNG: {{f}} lech hash"
for f, t in {M!r}.items():
    os.makedirs(os.path.dirname(f"{{R}}/{{t}}"), exist_ok=True); shutil.copyfile(f"{{G}}/{{f}}", f"{{R}}/{{t}}")
for p in glob.glob(f"{{G}}/ah1*.py"): shutil.copy(p, C)
print("goi du lieu OK", flush=True)
ENV = {{**os.environ, "TQDM_DISABLE": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTORCH_ALLOC_CONF": "expandable_segments:True", "CUDA_VISIBLE_DEVICES": "0"}}
def chay(ten, *a, tran=2700):
    """Mot tien trinh, nhip song moi phut, dung khi qua tran giay."""
    t0 = time.time(); p = subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/ah1.py", *a], cwd=W, stdout=open(f"{{W}}/{{ten}}.log", "w"), stderr=subprocess.STDOUT, env=ENV)
    while p.poll() is None:
        time.sleep(10)
        if int(time.time() - t0) % 60 < 10:
            L = [l.strip() for l in open(f"{{W}}/{{ten}}.log", errors="ignore") if l.strip()]
            print(f"{{(time.time()-T_NB)/60:5.1f}} phut · {{ten}} · {{L[-1][:200] if L else 'chua co dong'}}", flush=True)
        if time.time() - t0 > tran: p.terminate(); print("QUA TRAN GIO", flush=True)
    print(f"--- {{ten}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/{{ten}}.log", errors="ignore").read()[-9000:], flush=True)
    return p.returncode == 0
OK = chay("audit", "audit", "--repo", R, "--out", f"{{W}}/audit") and chay("selftest", "selftest", "--device", "cpu", "--repo", R)
assert OK and "PASS 21 · FAIL 0 · BLOCKED 0" in open(f"{{W}}/selftest.log", encoding="utf-8").read(), "DUNG truoc khi nap mo hinh"
'''
c2 = f'''from huggingface_hub import snapshot_download
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
Q = snapshot_download("Qwen/Qwen2.5-VL-3B-Instruct", revision="66285546d2b821cf421d4f5eb2576359d3770cd3")
for f, h in {BASE!r}.items():
    assert sha(f"{{Q}}/{{f}}") == h, f"DUNG: {{f}} lech ban tren may"
M = "/kaggle/temp/s1_merged"
r = subprocess.run([sys.executable, f"{{D}}/grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", M], cwd=W, capture_output=True, text=True, env=ENV)
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa S1 loi"
'''
c3 = '''OK = chay("probe", "probe", "--approved-b1", "--repo", R, "--data", D, "--processor", Q, "--merged", M, "--adapter", f"{D}/sft_final", "--device", "cuda:0", "--out", f"{W}/ah1_b")
with zipfile.ZipFile(f"{W}/ah1_b1_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{W}/ah1_b/*") + glob.glob(f"{W}/*.log") + glob.glob(f"{W}/audit/*"): z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/ah1_b1_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem probe.log"
'''
cs = (c0, c1, c2, c3)
for i, c in enumerate(cs):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cs)]}
T = "ah1-b1-28-12"
(kn / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
(kn / "kernel-metadata.json").write_text(json.dumps({"id": f"{U}/{T}", "title": T, "code_file": f"{T}.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{U}/sa3-mau-train-v3", f"{U}/ah1-b-ds"], "competition_sources": [], "kernel_sources": []}, indent=1))
print("ok", len(HS), "tệp", round(sum(p.stat().st_size for p in ds.iterdir()) / 2**20, 1), "MiB · chưa đẩy")
