# -*- coding: utf-8 -*-
"""Baseline ngoài trên tập kiểm: sinh 4.463 bước chạm rồi chấm UGround (chia hai GPU). Kaggle T4×2.

  python3 _bundles/baseline/make_test.py                      # dựng cả hai kernel, KHÔNG đẩy
  kg trang2 kernels push -p _bundles/baseline/k_bl-test-aguvis-t2-1 --accelerator NvidiaTeslaT4
Hết giờ giữa chừng: lượt sau thêm kernel này vào kernel_sources, mã tự chép tệp dở dang rồi chạy tiếp.
"""
import base64, hashlib, json, os

USER, CAT_H = "trangphuongngoc", 11.2
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
MA = {f: open(f"{R}/harness/{f}", "rb").read() for f in ("bl_sinh.py", "build_branch_data.py")}
NHUNG = {f: base64.b64encode(b).decode() for f, b in MA.items()}
LUOT = {"bl-test-aguvis-t2-1": ("aguvis", "self"), "bl-test-owl-t2-1": ("owl", "exec")}

C1 = '''import subprocess, sys, os, time, threading, glob, json, shutil, hashlib, zipfile, base64
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout + r.stderr)[-1200:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' accelerate bitsandbytes 2>&1 | tail -2"); sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f"{sys.executable} -c 'import transformers, torch; print(transformers.__version__, torch.__version__); assert transformers.__version__ == \\"5.20.2\\"; assert torch.cuda.device_count() == 2'") == 0
'''
def c2(model, mode):
    return f'''W = "/kaggle/working"; CAT = 3600 * {CAT_H}; MODEL, MODE = {model!r}, {mode!r}
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
for f, b in {NHUNG!r}.items(): open(f"{{W}}/{{f}}", "wb").write(base64.b64decode(b))
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True)
       if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "adapter_s1_seed101"))]
assert len(KIT) == 1, KIT; KIT = KIT[0]
S1P = f"{{KIT}}/preds_s1_seed101.jsonl"; assert sum(1 for _ in open(S1P)) == 6958
TA = None
for t in glob.glob("/kaggle/input/**/test_ac/test.jsonl", recursive=True):
    root = os.path.dirname(t)
    if sum(1 for _ in open(t)) == 6958 and len(glob.glob(f"{{root}}/images/*.png")) >= 4463 and os.path.exists(f"{{root}}/ocr.jsonl"): TA = root
assert TA and md5(f"{{TA}}/test.jsonl") == "da58299ee551a926a21cbecb5232bf78", "DUNG: test.jsonl"
PKG = os.path.dirname(os.path.dirname(os.path.dirname(TA))); WS = f"{{W}}/thesis"
shutil.copytree(f"{{PKG}}/harness", f"{{WS}}/harness", dirs_exist_ok=True, ignore=shutil.ignore_patterns("images"))
link = f"{{WS}}/harness/dg1_cache/test_ac/images"
if os.path.lexists(link): os.remove(link)
os.symlink(f"{{TA}}/images", link)
TEN = f"{{MODEL}}_{{MODE}}"; PRED = f"{{W}}/pred_{{TEN}}_test.jsonl"
for ten in (f"pred_{{TEN}}_test.jsonl", f"score_{{TEN}}_test_a_raw.jsonl", f"score_{{TEN}}_test_b_raw.jsonl"):
    cu = sorted(glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True), key=lambda p: sum(1 for _ in open(p)))
    if cu: shutil.copyfile(cu[-1], f"{{W}}/{{ten}}"); print("[noi tiep]", cu[-1], sum(1 for _ in open(cu[-1])), flush=True)
assert sh(f"cd {{W}} && {{sys.executable}} bl_sinh.py --selftest") == 0
print("KIT", KIT, "· TA", TA, "·", TEN, flush=True)
'''
C3 = '''ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}
def chay(cmd, log, cwd, gpu):
    t0 = moc = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": gpu}, start_new_session=True)
        while q.poll() is None:
            time.sleep(5)
            if time.time() - moc >= 120:
                moc = time.time(); L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
                print(f"{(time.time()-T_NB)/3600:5.2f} h · {os.path.basename(log)} · {L[-1][:130] if L else 'chua co dong'}", flush=True)
            if time.time() - T_NB > CAT: print("⛔ het gio, giu tep do dang", flush=True); q.terminate(); q.wait(); return None
    print(f"--- {os.path.basename(log)} · ma thoat {q.returncode} · {(time.time()-t0)/3600:.2f} h", flush=True)
    if q.returncode: print(open(log, errors="ignore").read()[-2500:], flush=True)
    return q.returncode
def cham(p, out, gpu, *a): return chay([sys.executable, "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", p, "--out", out, *a], out.replace(".json", ".log"), WS, gpu)
def gop():
    fs = [f for f in glob.glob(f"{W}/*") if os.path.isfile(f) and not f.endswith(".zip")]
    with zipfile.ZipFile(f"{W}/{TEN}_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in fs: z.write(f, os.path.basename(f))
    print("da zip", len(fs), "tep", flush=True)
# kiểm bộ chấm trước, tránh sinh xong mới biết hỏng
ST = f"{W}/kiem_cham.json"; assert cham(S1P, ST, "0", "--n", "10") == 0
S1R = {(x["episode_id"], x["step_id"]): x for x in map(json.loads, open(f"{KIT}/raw_s1.jsonl"))}
X = [json.loads(l) for l in open(ST.replace(".json", "_raw.jsonl"))]
trung = sum(x.get("pred_xy") == S1R[(x["episode_id"], x["step_id"])].get("pred_xy") for x in X)
print(f"[kiem bo cham] {trung}/{len(X)}", flush=True); assert len(X) >= 5 and trung >= len(X) - 1, "DUNG: bo cham khong tai lap"
rc = chay([sys.executable, "bl_sinh.py", "--model", MODEL, "--mode", MODE, "--rows", f"{TA}/test.jsonl", "--images", f"{TA}/images", "--ocr", f"{TA}/ocr.jsonl", "--tap-only", "--out", PRED], f"{W}/sinh.log", W, "0,1")
print(open(f"{W}/sinh.log", errors="ignore").read()[-500:], flush=True); assert rc in (0, None), "DUNG: sinh cau loi"
'''
C4 = '''KT = [(r["episode_id"], r["step_id"]) for r in map(json.loads, open(f"{TA}/test.jsonl")) if r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]]
P = {(d["episode_id"], d["step_id"]): d for d in map(json.loads, open(PRED))}
print("co", len(P), "/ 4463 cau · rong", sum(not d["pred"] for d in P.values()), flush=True)
if rc == 0:
    assert len(KT) == 4463 and set(P) == set(KT); KQ = {}
    def phan(t, ks, gpu):
        p = f"/tmp/pred_{t}.jsonl"
        with open(p, "w") as f:
            for k in ks: f.write(json.dumps({"episode_id": k[0], "step_id": k[1], "pred": P[k]["pred"]}, ensure_ascii=False) + "\\n")
        KQ[t] = cham(p, f"{W}/score_{TEN}_test_{t}.json", gpu, "--n", "4463")   # tệp chia đôi: thiếu --n thì score_run.py dừng; --n lớn hơn số bước nên chỉ đổi thứ tự
    TH = [threading.Thread(target=phan, args=a) for a in (("a", KT[::2], "0"), ("b", KT[1::2], "1"))]
    for t in TH: t.start(); time.sleep(45)
    for t in TH: t.join()
    print("cham", KQ, flush=True)
    if KQ == {"a": 0, "b": 0}:
        A = {(x["episode_id"], x["step_id"]): x for t in "ab" for x in map(json.loads, open(f"{W}/score_{TEN}_test_{t}_raw.jsonl"))}
        assert set(A) == set(KT), len(A)
        with open(f"{W}/score_{TEN}_test_raw.jsonl", "w") as f:
            for k in KT: f.write(json.dumps(A[k], ensure_ascii=False) + "\\n")
        print("===== KET QUA", len(A), "buoc · exec", sum(int(x.get("executable", 0)) for x in A.values()), flush=True)
shutil.rmtree(WS, ignore_errors=True); gop(); print(f"tong {(time.time()-T_NB)/3600:.2f} h", flush=True)
'''
for NAME, (m, mo) in LUOT.items():
    cs = (C1, c2(m, mo), C3, C4)
    for c in cs: compile(c, "o", "exec")
    d = f"{H}/k_{NAME}"; os.makedirs(d, exist_ok=True)
    json.dump({"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)} for c in cs],
               "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5}, open(f"{d}/{NAME}.ipynb", "w"), ensure_ascii=False, indent=1)
    json.dump({"id": f"{USER}/{NAME}", "title": NAME, "code_file": f"{NAME}.ipynb", "language": "python", "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true",
               "enable_internet": "true", "dataset_sources": [f"{USER}/sft-colab-kit", f"{USER}/thesis-score"], "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"), indent=1)
    print("dựng", d)
