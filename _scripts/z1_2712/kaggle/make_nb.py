# -*- coding: utf-8 -*-
"""Dựng gói Kaggle cho Z1 pha B. CHỈ dựng tệp trên máy, không đẩy lên. Chạy: python make_nb.py REPO probe|full"""
import hashlib, json, shutil, sys
from pathlib import Path
H = Path(__file__).resolve().parent
REPO, DEN = Path(sys.argv[1]).resolve(), sys.argv[2]
assert DEN in ("probe", "full")
sys.path.insert(0, str(H.parent))
import z1_data as D
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
TEP = list(D.rw1(REPO).HASH) + [D.TRACE, "_scripts/rw1_2712/rw1_data.py", "harness/build_branch_data.py", "harness/score_run.py", "harness/metric_exec.py",
                               "harness/a11y_inventory.py"]
ds, kn = H / "ds", H / f"k_{DEN}"
for d in (ds, kn):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
M = {}                                                                # tên phẳng trong dataset → đường dẫn trong REPO rút gọn
for t in TEP:
    n = t.replace("/", "__")
    shutil.copyfile(REPO / t, ds / n)
    M[n] = t
for p in sorted(H.parent.glob("z1*.py")):
    shutil.copyfile(p, ds / p.name)
HS = {p.name: sha(p) for p in sorted(ds.iterdir())}
U = "trangphuongngoc"
(ds / "dataset-metadata.json").write_text(json.dumps({"title": "z1-b-ds", "id": f"{U}/z1-b-ds", "licenses": [{"name": "other"}], "isPrivate": True}, indent=1))
BASE = {"model-00001-of-00002.safetensors": "41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8",
        "model-00002-of-00002.safetensors": "365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4",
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
import torch; NGPU = torch.cuda.device_count(); assert NGPU >= 1
'''
c1 = f'''W = "/kaggle/working"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/sa3_mau.py", recursive=True) if "/notebooks/" not in p]; assert len(D) == 1, D; D = D[0]
G = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/z1_model.py", recursive=True) if "/notebooks/" not in p]; assert len(G) == 1, G; G = G[0]
R = "/kaggle/temp/repo"; C = "/kaggle/temp/z1"; os.makedirs(C, exist_ok=True)
for f, h in {HS!r}.items():
    assert sha(f"{{G}}/{{f}}") == h, f"DUNG: {{f}} lech hash"
for f, t in {M!r}.items():
    os.makedirs(os.path.dirname(f"{{R}}/{{t}}"), exist_ok=True); shutil.copyfile(f"{{G}}/{{f}}", f"{{R}}/{{t}}")
for p in glob.glob(f"{{G}}/z1*.py"): shutil.copy(p, C)
assert len(glob.glob(f"{{D}}/images/*.png")) == 1000
print("goi du lieu OK", flush=True)
from huggingface_hub import snapshot_download
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
Q = snapshot_download("Qwen/Qwen2.5-VL-3B-Instruct", revision="66285546d2b821cf421d4f5eb2576359d3770cd3")
for f, h in {BASE!r}.items():
    assert sha(f"{{Q}}/{{f}}") == h, f"DUNG: {{f}} lech ban tren may"
ENV = {{**os.environ, "TQDM_DISABLE": "1", "PYTHONUNBUFFERED": "1", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}}
M = "/kaggle/temp/s1_merged"
r = subprocess.run([sys.executable, f"{{D}}/grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", M], cwd=W, capture_output=True, text=True, env={{**ENV, "CUDA_VISIBLE_DEVICES": "0"}})
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa S1 loi"
def chay(viec):
    """viec: [(ten log, gpu, doi so z1.py)], chay song song; tra ve True neu moi tien trinh thoat 0."""
    P = [(n, subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/z1.py", *a], cwd=W, stdout=open(f"{{W}}/{{n}}.log", "a"), stderr=subprocess.STDOUT, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(g)}})) for n, g, a in viec]
    while any(p.poll() is None for _, p in P):
        time.sleep(60)
        for n, _ in P:
            L = [l.strip() for l in open(f"{{W}}/{{n}}.log", errors="ignore") if l.strip()]
            print(f"{{(time.time()-T_NB)/60:6.1f}} phut · {{n}} · {{L[-1][:160] if L else 'chua co dong'}}", flush=True)
        if time.time() - T_NB > 5 * 3600: [p.terminate() for _, p in P]
    for n, p in P:
        print(f"--- {{n}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/{{n}}.log", errors="ignore").read()[-5000:], flush=True)
    return all(p.returncode == 0 for _, p in P)
O = f"{{W}}/z1_b"
NEN = ["--repo", R, "--data", D, "--processor", Q, "--merged", M, "--adapter", f"{{D}}/sft_final", "--device", "cuda:0", "--out", O]
'''
c2 = '''OK = chay([("audit", 0, ["audit", "--repo", R, "--out", f"{W}/audit"])]) and chay([("probe", 0, ["pilot", "--stage", "probe", "--approved-probe", *NEN])])
print("probe", OK, flush=True)
'''
c3 = '''OK = OK and chay([("extract", 0, ["pilot", "--stage", "extract", "--approved-b", *NEN])])
OK = OK and chay([("train", 0, ["pilot", "--stage", "train", "--approved-b", "--resume", *NEN])])
OK = OK and chay([(f"gen_{i}", i, ["pilot", "--stage", "gen", "--approved-b", "--resume", "--shard", f"{i}/{NGPU}", *NEN]) for i in range(NGPU)])
print("sinh", OK, flush=True)
'''
c4 = '''if OK:
    UG = snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
    OK = chay([(f"score_{i}", i, ["score", "--approved-score", "--repo", R, "--data", D, "--run", O, "--uground", UG, "--shard", f"{i}/{NGPU}"]) for i in range(NGPU)])
OK = OK and chay([("summarize", 0, ["summarize", "--repo", R, "--run", O])])
'''
c5 = '''with zipfile.ZipFile(f"{W}/z1_b_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{O}/**", recursive=True) + glob.glob(f"{W}/*.log") + glob.glob(f"{W}/audit/*"):
        if os.path.isfile(p) and not p.endswith("cache.pt"): z.write(p, os.path.relpath(p, W))
if os.path.exists(f"{O}/cache.pt"): os.remove(f"{O}/cache.pt")
print("zip", os.path.getsize(f"{W}/z1_b_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem log"
'''
cs = (c0, c1, c2, c5) if DEN == "probe" else (c0, c1, c2, c3, c4, c5)
for i, c in enumerate(cs):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cs)]}
T = f"z1-b-{DEN}-27-12"
(kn / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
(kn / "kernel-metadata.json").write_text(json.dumps({"id": f"{U}/{T}", "title": T, "code_file": f"{T}.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{U}/sa3-mau-train-v3", f"{U}/z1-b-ds"], "competition_sources": [], "kernel_sources": []}, indent=1))
print("ok", len(HS), "tệp", sum(p.stat().st_size for p in ds.iterdir()) // 2**20, "MiB")
