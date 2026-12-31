# -*- coding: utf-8 -*-
"""Thử hai baseline trên 60 bước TRAIN-v3 (44 chạm + 16 không chạm), không đụng tập kiểm. Kaggle T4×2, trang2.

  python3 _bundles/baseline/make_thu.py && kg trang2 kernels push -p _bundles/baseline/k_bl-thu-t2-1 --accelerator NvidiaTeslaT4
Đo: tỉ lệ viết được câu và tốc độ của từng chế độ câu nhắc; câu ở lô 4 có trùng câu ở lô 1 không. Không chấm điểm.
"""
import base64, hashlib, json, os, random

USER, NAME = "trangphuongngoc", "bl-thu-t2-1"
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
NHUNG = {f: base64.b64encode(open(f"{R}/harness/{f}", "rb").read()).decode() for f in ("bl_sinh.py", "build_branch_data.py")}
D = [json.loads(l) for l in open(f"{R}/_bundles/ar_grpo/ds/train_v3.jsonl", encoding="utf-8")]
la = lambda r: r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]
rd = random.Random(20261230)
ROWS = rd.sample([r for r in D if la(r)], 44) + rd.sample([r for r in D if not la(r)], 16)
rd.shuffle(ROWS)
ROWS_S = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ROWS)

C1 = '''import subprocess, sys, os, time, glob, json, base64, shutil, zipfile
T0 = time.time(); W = "/kaggle/working"
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout + r.stderr)[-1200:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' accelerate 2>&1 | tail -2"); sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f"{sys.executable} -c 'import transformers, torch; print(transformers.__version__, torch.__version__); assert torch.cuda.device_count() == 2'") == 0
'''
C2 = f'''for f, b in {NHUNG!r}.items(): open(f"{{W}}/{{f}}", "wb").write(base64.b64decode(b))
open(f"{{W}}/rows.jsonl", "w").write({ROWS_S!r})
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/ar_grpo.py", recursive=True) if os.path.exists(os.path.join(os.path.dirname(p), "train_v3.jsonl"))]
assert len(D) == 1, D; D = D[0]
assert sh(f"cd {{W}} && {{sys.executable}} bl_sinh.py --selftest") == 0
'''
C3 = '''ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}
def chay(ten, *a):
    log = f"{W}/{ten}.log"; t = time.time()
    q = subprocess.Popen([sys.executable, "bl_sinh.py", "--rows", "rows.jsonl", "--images", f"{D}/images", "--ocr", f"{D}/ocr.jsonl", "--out", f"{ten}.jsonl", *a],
                         cwd=W, stdout=open(log, "w"), stderr=subprocess.STDOUT, env=ENV)
    m = time.time()
    while q.poll() is None:
        time.sleep(3)
        if time.time() - m > 60:
            m = time.time(); L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
            print(f"{(time.time()-T0)/60:5.1f} phut · {ten} · {L[-1][:150] if L else ''}", flush=True)
        if time.time() - t > 2400: q.kill(); print("⛔ qua 40 phut", ten, flush=True); return 1
    print(f"--- {ten} · ma thoat {q.returncode} · {(time.time()-t)/60:.1f} phut", flush=True)
    print(open(log, errors="ignore").read()[-(900 if q.returncode == 0 else 3000):], flush=True)
    return q.returncode
RC = {}
for m, mode in (("aguvis", "self"), ("aguvis", "action"), ("aguvis", "plan"), ("owl", "cungnhac"), ("owl", "exec")):
    if m == "owl":
        shutil.rmtree(os.path.expanduser("~/.cache/huggingface/hub/models--xlangai--Aguvis-7B-720P"), ignore_errors=True)
    RC[f"{m}_{mode}"] = chay(f"{m}_{mode}", "--model", m, "--mode", mode)
    if mode in ("self", "cungnhac"):
        RC[f"{m}_{mode}_b1"] = chay(f"{m}_{mode}_b1", "--model", m, "--mode", mode, "--batch", "1", "--n", "16")
print(RC, flush=True)
'''
C4 = '''R = {(r["episode_id"], r["step_id"]): r for r in map(json.loads, open(f"{W}/rows.jsonl"))}
doc = lambda t: {(d["episode_id"], d["step_id"]): d for d in map(json.loads, open(f"{W}/{t}.jsonl"))} if os.path.exists(f"{W}/{t}.jsonl") else {}
for t in RC:
    P = doc(t); co = sum(bool(d["pred"]) for d in P.values()); print(f"== {t}: {len(P)} buoc · co cau {co} ({100*co/max(len(P),1):.0f}%)", flush=True)
for t in ("aguvis_self", "owl_cungnhac"):
    A, B = doc(t), doc(t + "_b1"); print(f"[lo 4 so lo 1] {t}: trung {sum(A[k]['pred'] == B[k]['pred'] for k in B if k in A)}/{len(B)}", flush=True)
for k in list(R)[:12]:
    print("\\nCHUAN:", R[k]["target_instruction"], "|", R[k]["action"]["action_type"], flush=True)
    for t in RC:
        if not t.endswith("_b1"): print("   ", t, "->", repr(doc(t).get(k, {}).get("pred", "")[:140]), flush=True)
with zipfile.ZipFile(f"{W}/bl_thu.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob(f"{W}/*.jsonl") + glob.glob(f"{W}/*.log"): z.write(f, os.path.basename(f))
print(f"tong {(time.time()-T0)/60:.0f} phut", flush=True)
assert any(v == 0 for v in RC.values()), RC
'''
for c in (C1, C2, C3, C4):
    compile(c, "o", "exec")
cells = [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)} for c in (C1, C2, C3, C4)]
d = f"{H}/k_{NAME}"; os.makedirs(d, exist_ok=True)
json.dump({"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5},
          open(f"{d}/{NAME}.ipynb", "w"), ensure_ascii=False, indent=1)
json.dump({"id": f"{USER}/{NAME}", "title": NAME, "code_file": f"{NAME}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{USER}/ar-spice-v1"],
           "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"), indent=1)
print("dựng", d, "·", len(ROWS), "bước")
