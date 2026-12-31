# -*- coding: utf-8 -*-
"""GUIOdyssey: chấm nốt phần còn lại của ody-cham-t-1 (câu đã sinh đủ), Kaggle T4×2, tài khoản uyenle (31/12/2026)."""
import hashlib, json, os
H = os.path.dirname(os.path.abspath(__file__)); md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
R = os.path.dirname(os.path.dirname(os.path.dirname(H))); MD5_ODY = md5(f"{R}/runs/guiodyssey/build_30_12/test.jsonl")
C = f'''import subprocess, sys, os, time, threading, glob, json, shutil, hashlib, zipfile
T_NB = time.time(); CAT = 2.5 * 3600; W = "/kaggle/working"; OUT = f"{{W}}/out"; os.makedirs(OUT, exist_ok=True); md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, errors="replace"); print((r.stdout + r.stderr)[-1200:], flush=True); return r.returncode
sh(f"{{sys.executable}} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' accelerate 2>&1 | tail -3"); sh(f"{{sys.executable}} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f"""{{sys.executable}} -c "import transformers, torch; print(transformers.__version__, torch.__version__); assert transformers.__version__ == '5.20.2' and torch.cuda.device_count() == 2" """) == 0, "DUNG: moi truong"
K = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/pred_gold_ody.jsonl", recursive=True)]; assert len(K) == 1, K; K = K[0]
O = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/test.jsonl", recursive=True) if md5(p) == "{MD5_ODY}"]; assert len(O) == 1, O; O = O[0]
S = "/tmp/s"; shutil.copytree(f"{{K}}/harness", f"{{S}}/harness", dirs_exist_ok=True)
ODY = "/tmp/ody"; os.makedirs(ODY, exist_ok=True)
with open(f"{{ODY}}/test.jsonl", "w") as f:
    for l in open(f"{{O}}/test.jsonl"): f.write(json.dumps({{**json.loads(l), "buttons": []}}, ensure_ascii=False) + "\\n")
if not os.path.lexists(f"{{ODY}}/images"): os.symlink(f"{{O}}/images", f"{{ODY}}/images")
for p in glob.glob(f"{{K}}/*_ody*"): shutil.copy(p, OUT)
P = [l for l in open(f"{{OUT}}/pred_s1_ody.jsonl")]; assert len(P) == 1502
for t, x in (("a", P[:751]), ("b", P[751:])): open(f"{{OUT}}/pred_s1{{t}}_ody.jsonl", "w").writelines(x)
''' + r'''dem = lambda p: sum(1 for _ in open(p)) if os.path.exists(p) else 0
ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
def lenh(gpu, preds, out, them, log):
    moc = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--data-root", ODY, "--preds", preds, "--out", out] + them, cwd=S, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)}, start_new_session=True)
        while q.poll() is None:
            time.sleep(3)
            if time.time() - moc >= 120:
                moc = time.time(); L = [l.strip() for l in open(log, errors="ignore") if l.strip()]; print(f"{(time.time()-T_NB)/3600:5.2f} h · gpu{gpu} · {os.path.basename(log)} · {L[-1][:110] if L else ''}", flush=True)
            if time.time() - T_NB > CAT: q.terminate(); q.wait(); raise SystemExit("het gio")
    if q.returncode: print(open(log, errors="ignore").read()[-2500:], flush=True)
    assert q.returncode == 0, log
RAW = lambda n: f"{OUT}/score_{n}_ody_raw.jsonl"
def td(l, n, nguon):
    r = subprocess.run(["python", "harness/tai_dung_cham.py", l, "--preds", f"{OUT}/pred_{n}_ody.jsonl", "--raw", RAW(n), "--nguon"] + nguon, cwd=S, capture_output=True, text=True); print(n, r.stdout[-250:], r.stderr[-300:], flush=True); assert r.returncode == 0, (l, n)
# kiểm bộ chấm: 10 câu chuẩn chấm lại phải ra đúng điểm trỏ của phiên trước
lenh(0, f"{OUT}/pred_gold_ody.jsonl", f"{OUT}/kiem.json", ["--n", "10"], f"{OUT}/kiem.log")
G = {(d["episode_id"], d["step_id"]): d for d in map(json.loads, open(RAW("gold")))}; X = [json.loads(l) for l in open(f"{OUT}/kiem_raw.jsonl")]
t = sum(x["pred_xy"] == G[(x["episode_id"], x["step_id"])]["pred_xy"] for x in X); print("[kiem bo cham]", t, "/", len(X), flush=True); assert len(X) == 10 and t >= 9
LOI = []
def tho(gpu, ds):
    try:
        for n in ds:
            du = 751 if n in ("s1a", "s1b") else 1502
            if n[:2] == "s1": td("gieo", n, [RAW("gold")])
            print(n, "da co", dem(RAW(n)), "/", du, flush=True)
            lenh(gpu, f"{OUT}/pred_{n}_ody.jsonl", f"{OUT}/score_{n}_ody.json", ["--n", "1502"] if du == 751 else [], f"{OUT}/cham_{n}.log"); assert dem(RAW(n)) == du, n
            td("kiem", n, [RAW("gold")])
    except BaseException as e: LOI.append((gpu, repr(e)[:300])); print("⛔", LOI, flush=True)
TH = [threading.Thread(target=tho, args=(0, ["sft_tiep", "s1a"])), threading.Thread(target=tho, args=(1, ["sa_ck400", "s1b"]))]
for t in TH: t.start(); time.sleep(20)
for t in TH: t.join()
if dem(RAW("s1a")) == dem(RAW("s1b")) == 751: open(RAW("s1"), "w").write(open(RAW("s1a")).read() + open(RAW("s1b")).read())
for n in ("gold", "sft_tiep", "sa_ck400", "s1"):
    if os.path.exists(RAW(n)): Y = [json.loads(l) for l in open(RAW(n))]; print("=====", n, len(Y), round(100 * sum(int(y.get("executable", 0)) for y in Y) / len(Y), 2), flush=True)
with zipfile.ZipFile(f"{W}/ody_cham2_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob(f"{OUT}/*"): z.write(f, "out/" + os.path.basename(f))
assert not LOI, LOI
'''
compile(C, "o", "exec"); os.makedirs(f"{H}/k", exist_ok=True)
json.dump({"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": C.splitlines(True)}], "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5}, open(f"{H}/k/ody-cham-u-2.ipynb", "w"), ensure_ascii=False, indent=1)
json.dump({"id": "uyenle0712/ody-cham-u-2", "title": "ody-cham-u-2", "code_file": "ody-cham-u-2.ipynb", "language": "python", "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": ["uyenle0712/ody-test-30-12", "uyenle0712/ody-cham2-kit"], "competition_sources": [], "kernel_sources": []}, open(f"{H}/k/kernel-metadata.json", "w"), indent=1); print("ok")
