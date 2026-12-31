# -*- coding: utf-8 -*-
"""SFT Qwen2.5-VL-3B trên train AitZ, Kaggle T4×2 (30/12/2026). Mã train: harness/sft_aitz.py.

  python3 make_k.py aitz-sft-pb probe 0.8                       # đo VRAM + tốc độ, có và không gradient checkpointing
  GC=1 python3 make_k.py aitz-sft-u-1 train 2.5                 # phiên train đầu
  GC=1 PREV=uyenle0712/aitz-sft-u-1 python3 make_k.py aitz-sft-u-2 train 11
Dữ liệu lấy thẳng từ output kernel CPU trên trang2 (aitz-train-build-cpu, aitz-ocr144-0/1/2). Dataset uyenle0712/aitz-train-v1 hỏng (tên ảnh quá dài).
Phiên đầu tự đo tốc độ rồi chọn có hay không gradient checkpointing; phiên sau phải truyền GC đúng như dòng [chon].
"""
import base64, hashlib, json, os, sys
NAME, CD, TRAN = sys.argv[1], sys.argv[2], float(sys.argv[3]); USER = os.environ.get("USER_K", "trangphuongngoc"); PREV = os.environ.get("PREV", ""); GC = os.environ.get("GC", "1") == "1"
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest(); b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
NHUNG = {"sft_aitz.py": b64(f"{R}/harness/sft_aitz.py"), "build_branch_data.py": b64(f"{R}/harness/build_branch_data.py"),
         "cauhinh/adapter_config.json": b64(f"{R}/runs/s1_seed101/adapter_s1_seed101/adapter_config.json")}
MD5_TRAIN = md5(f"{R}/runs/aitz/build_train_30_12/out/train.jsonl")
OCR144 = f"{R}/runs/aitz/ocr144_30_12/train_ocr144.jsonl"
MD5_OCR = md5(OCR144)
C1 = f'''import subprocess, sys, os, time, glob, json, shutil, hashlib, base64
T_NB = time.time(); W = "/kaggle/working"; md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, errors="replace"); print((r.stdout + r.stderr)[-1200:], flush=True); return r.returncode
sh(f"{{sys.executable}} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate bitsandbytes 2>&1 | tail -3"); sh(f"{{sys.executable}} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f"""{{sys.executable}} -c "import transformers, peft, torch, bitsandbytes; print(transformers.__version__, peft.__version__, torch.__version__, bitsandbytes.__version__); assert (transformers.__version__, peft.__version__) == ('5.20.2', '0.21.2'); assert torch.cuda.device_count() == 2" """) == 0, "DUNG: moi truong"
M = "/tmp/ma"; os.makedirs(f"{{M}}/cauhinh", exist_ok=True)
for f, b in {NHUNG!r}.items(): open(f"{{M}}/{{f}}", "wb").write(base64.b64decode(b))
D = "/tmp/d"
if not os.path.isdir(D):
    z = glob.glob("/kaggle/input/**/aitz_train.zip", recursive=True)
    if z:
        assert len(z) == 1, z
        import zipfile; zipfile.ZipFile(z[0]).extractall("/tmp/g"); os.rename("/tmp/g/aitz_train", D)
    else:
        g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/train.jsonl", recursive=True) if md5(p) == "{MD5_TRAIN}" and os.path.isdir(os.path.dirname(p) + "/images")]; assert g, "DUNG: khong thay anh"
        os.makedirs(D); shutil.copyfile(f"{{g[0]}}/train.jsonl", f"{{D}}/train.jsonl"); os.symlink(f"{{g[0]}}/images", f"{{D}}/images")
assert md5(f"{{D}}/train.jsonl") == "{MD5_TRAIN}"
A = {{}}
for k in range(3):
    o = glob.glob(f"/kaggle/input/**/ocr144_{{k}}.jsonl", recursive=True); assert len(o) == 1, o
    for l in open(o[0], encoding="utf-8"): A[json.loads(l)["image"]] = l
with open(f"{{D}}/ocr.jsonl", "w", encoding="utf-8") as f:
    for l in open(f"{{D}}/train.jsonl", encoding="utf-8"): f.write(A[json.loads(l)["image"]])
assert md5(f"{{D}}/ocr.jsonl") == "{MD5_OCR}", "DUNG: OCR 1.4.4 lech"
n = len(os.listdir(f"{{D}}/images")); print("anh", n, "· dia trong /tmp", shutil.disk_usage("/tmp").free >> 30, "GB", flush=True); assert n == 13915
'''
C2 = f'''def chay(co, log, out):
    env = {{**os.environ, "T_NB": str(T_NB), "TOKENIZERS_PARALLELISM": "false", "OMP_NUM_THREADS": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}}
    with open(log, "a") as f:
        q = subprocess.Popen(["torchrun", "--nproc_per_node", "2", "sft_aitz.py", "--data", D, "--cau-hinh", f"{{M}}/cauhinh", "--out", out] + co, cwd=M, stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        moc = time.time()
        while q.poll() is None:
            time.sleep(3)
            if time.time() - moc >= 120:
                moc = time.time(); L = [l.strip() for l in open(log, errors="ignore") if l.startswith("[")]; print(f"{{(time.time()-T_NB)/3600:5.2f}} h · {{L[-1][:140] if L else 'chua co dong'}}", flush=True)
            if time.time() - T_NB > {TRAN} * 3600 + 900: print("⛔ qua tran", flush=True); q.terminate(); q.wait(); break
    print("ma thoat", q.returncode, flush=True)
    if q.returncode != 0: print(open(log, errors="ignore").read()[-3000:], flush=True)
    return q.returncode
KQ = {{}}
def do_toc_do():
    """đo có và không gradient checkpointing; chọn bản nhanh hơn trong các bản đỉnh VRAM ở mẫu dài nhất ≤ 13,5 GiB"""
    for ten, co in (("co_gc", []), ("khong_gc", ["--no-gc"])):
        rc = chay(["--probe"] + co, f"{{W}}/pb_{{ten}}.log", f"/tmp/pb_{{ten}}")
        L = [l for l in open(f"{{W}}/pb_{{ten}}.log", errors="ignore") if l.startswith("[probe]")]; print(ten, rc, L, flush=True)
        if rc == 0 and len(L) == 2:
            so = [(float(l.split(" · ")[1].split()[0]), float(l.split("VRAM ")[1].split()[0])) for l in L]
            KQ[ten] = (so[1][0], so[0][1])
    assert "co_gc" in KQ, "DUNG: probe loi"
    ok = {{k: v for k, v in KQ.items() if v[1] <= 13.5}}; assert ok, KQ
    c = min(ok, key=lambda k: ok[k][0]); print("[chon]", c, "· s/buoc va dinh VRAM", KQ, "· uoc ca luot", round(KQ[c][0] * 1738 / 3600, 2), "h", flush=True); return c
if "{CD}" == "probe": do_toc_do()
else:
    O = f"{{W}}/sft_aitz_101"; os.makedirs(O, exist_ok=True)
    PREV = {PREV!r}
    if PREV:
        ck = sorted(glob.glob("/kaggle/input/**/sft_aitz_101/checkpoint-*", recursive=True), key=lambda p: int(p.rsplit("-", 1)[1])); assert ck, "DUNG: khong thay diem luu"
        shutil.copytree(ck[-1], f"{{O}}/{{os.path.basename(ck[-1])}}"); print("[lấy điểm lưu]", ck[-1], flush=True)
        for p in glob.glob("/kaggle/input/**/sft_aitz.log", recursive=True): shutil.copy(p, f"{{W}}/sft_aitz_cu.log")
    co_ = [] if PREV else ([] if do_toc_do() == "co_gc" else ["--no-gc"])
    if PREV and {not GC!r}: co_ = ["--no-gc"]
    rc = chay(["--save-every", "50", "--tran-h", "{TRAN}"] + (["--resume"] if PREV else []) + co_, f"{{W}}/sft_aitz.log", O)
    L = open(f"{{W}}/sft_aitz.log").read(); print(L[-600:], flush=True); assert rc == 0, "DUNG: train loi"
    assert ("[tiếp từ] None" in L) == (not PREV), "DUNG: tiep tu sai"
    for d in sorted(os.listdir(O)): print(d, md5(f"{{O}}/{{d}}/adapter_model.safetensors"), flush=True)
    print("TRANG THAI", "DU" if "[ĐỦ]" in L else "CHUA DU", flush=True)
'''
for c in (C1, C2): compile(c, "o", "exec")
d = f"{H}/k_{NAME}"; os.makedirs(d, exist_ok=True)
json.dump({"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)} for c in (C1, C2)],
           "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5}, open(f"{d}/{NAME}.ipynb", "w"), ensure_ascii=False, indent=1)
json.dump({"id": f"{USER}/{NAME}", "title": NAME, "code_file": f"{NAME}.ipynb", "language": "python", "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [], "competition_sources": [], "kernel_sources": [f"trangphuongngoc/{x}" for x in ("aitz-train-build-cpu", "aitz-ocr144-0", "aitz-ocr144-1", "aitz-ocr144-2")] + ([PREV] if PREV else [])}, open(f"{d}/kernel-metadata.json", "w"), indent=1)
print("dựng", d, CD, TRAN, "GC", GC, "PREV", PREV or "-")
