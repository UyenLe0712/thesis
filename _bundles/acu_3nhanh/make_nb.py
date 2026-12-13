# Notebook acu-3nhanh (trang2, 13/12/2026): sinh + chấm UGround trên 1.484 bước chạm ACU cho ba nhánh chưa có số:
# SFT tiếp (sft_final) · A/A (GRPO + SPICE train lại) · xao101 (điểm SPICE ghép ngẫu nhiên). Không train.
# Cùng mã, cùng OCR 1.4.4, cùng phiên bản thư viện với lượt acu-gen 26/10. Luật đọc: report/ACTION_ACU_BA_NHANH_13_12_2026.md
import json
C = []
C.append(r'''import subprocess, sys, os, time
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate bitsandbytes 2>&1 | tail -3")
sh(f'{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1')
sh(f'{sys.executable} -c "import transformers, peft, torch, PIL; print(transformers.__version__, peft.__version__, torch.__version__, PIL.__version__, torch.cuda.device_count(), torch.cuda.get_device_name(0))"')''')
C.append(r'''import os, glob, json, shutil, hashlib, threading
W = "/kaggle/working"; TMP = "/kaggle/temp"; os.makedirs(TMP, exist_ok=True)
OUT = f"{W}/out"; os.makedirs(OUT, exist_ok=True)
T0 = time.time(); TOM = open(f"{OUT}/tom_tat.txt", "a")
def ghi(*a):
    s = f"[{(time.time()-T0)/3600:5.2f} h] " + " ".join(map(str, a)); print(s, flush=True); TOM.write(s + "\n"); TOM.flush()
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
import torch
assert torch.cuda.device_count() == 2, "DỪNG: cần 2 GPU (T4 x2)"
def mot(mau):
    L = glob.glob(f"/kaggle/input/**/{mau}", recursive=True); assert len(L) == 1, (mau, L); return L[0]
G = os.path.dirname(mot("gen_aitz.py"))                       # aitz-gen-kit
SRC = os.path.dirname(mot("acu_test/test.jsonl"))             # ảnh + bản ghi: output acu-build-cpu
O144 = os.path.dirname(mot("ocr_acu_144.jsonl"))              # OCR rapidocr 1.4.4
CU = os.path.dirname(mot("cu/pred_ck500_acu.jsonl")); KIT = os.path.dirname(CU)   # acu-3nhanh-kit
ACU = f"{W}/acu"; os.makedirs(ACU, exist_ok=True)
shutil.copy(f"{SRC}/test.jsonl", f"{ACU}/test.jsonl"); shutil.copy(f"{O144}/ocr_acu_144.jsonl", f"{ACU}/ocr.jsonl")
if not os.path.exists(f"{ACU}/images"): os.symlink(f"{SRC}/images", f"{ACU}/images")
assert md5(f"{ACU}/ocr.jsonl") == "8b0a50cf19f274a1767c5a8997cc323a", "DỪNG: OCR lệch"
for f in ("grpo_spice.py", "build_branch_data.py", "gen_aitz.py"): shutil.copy(f"{G}/{f}", f"{W}/{f}")
os.makedirs(f"{W}/harness", exist_ok=True)
for f in glob.glob(f"{G}/harness/*.py"): shutil.copy(f, f"{W}/harness/")
MD5 = {"grpo_spice.py": "07ea87b6d156d1faa391a4274dffd7cf", "build_branch_data.py": "619e63e123a6dbf60086e65ee94a3912",
       "gen_aitz.py": "@GEN@", "harness/score_run.py": "07a44b36b9699f63d4d3d009585469c6", "harness/metric_exec.py": "9bf0b84145458fd55919a5e161b9766f"}
for f, h in MD5.items(): assert md5(f"{W}/{f}") == h, f"DỪNG: {f} lệch"
AD = f"{G}/adapters"
CK = {n: f"{KIT}/adapters/{n}" for n in ("sft_tiep", "aa", "xao101")}
MA = {"sft_tiep": "113e2a3e6a0781fd5121acda99962d1b", "aa": "e6e656e0182d60ce0c5a9d8f080c7717", "xao101": "d6ff6487195d96a6b25c2d35ad88f6d9"}
assert md5(f"{AD}/adapter_s1_seed101/adapter_model.safetensors") == "0c60a4418d54eaf27bf1d27b895538b7"
assert md5(f"{AD}/ck500/adapter_model.safetensors") == "491fa6677340393f1e4464c08a0cec98"
for n, p in CK.items(): assert md5(f"{p}/adapter_model.safetensors") == MA[n], f"DỪNG: adapter {n} lệch"
assert md5(f"{CU}/pred_ck500_acu.jsonl") == "27f27c51425bb80fd570ca48c0e847e2" and md5(f"{CU}/score_ck500_acu_raw.jsonl") == "09d38d820b2c9aac1a4b2c23fadc6834"
R = [json.loads(l) for l in open(f"{ACU}/test.jsonl")]
TAP = [r for r in R if r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]]
n_img = sum(os.path.exists(f"{ACU}/{r['image']}") for r in TAP)
ghi("ACU", ACU, "· bản ghi", len(R), "· chạm", len(TAP), "· ảnh", n_img, "· adapter khớp md5:", list(CK))
assert len(R) == 3103 and len(TAP) == 1484 and n_img == 1484
MERGED = f"{TMP}/s1_merged"
def chay(ten, cmd, gpu, cwd=W):
    log = f"{OUT}/{ten}.log"; t = time.time()
    env = {**os.environ, "CUDA_VISIBLE_DEVICES": str(gpu), "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1"}
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        n = 0
        while q.poll() is None:
            time.sleep(5); n += 1
            if n % 24: continue
            L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
            print(f"  {(time.time()-T0)/3600:5.2f} h · GPU{gpu} · {ten} · {L[-1][:100] if L else ''}", flush=True)
            if time.time() - T0 > 11.2 * 3600: q.terminate(); ghi("chạm trần giờ,", ten); break
    ghi(ten, "GPU", gpu, "mã thoát", q.returncode, f"· {(time.time()-t)/3600:.2f} h")
    return q.returncode''')
C.append(r'''r = subprocess.run(["python", "grpo_spice.py", "--merge", "--bundle", AD, "--merged", MERGED], cwd=W, capture_output=True, text=True,
                   env={**os.environ, "CUDA_VISIBLE_DEVICES": "0"})
print((r.stdout + r.stderr)[-1200:]); assert r.returncode == 0, "DỪNG: hoà lỗi"
# ba phép kiểm: S1 hoà trên 20 bước AC cũ · ck500 sinh lại 20 bước ACU so câu 26/10 · bộ trỏ chấm lại 10 bước ck500 ACU so toạ độ 26/10
ARGS = ["--recs", f"{ACU}/test.jsonl", "--ocr", f"{ACU}/ocr.jsonl", "--images", f"{ACU}/images"]
KG = f"{G}/kiem_ac"
for p in ("kiem_hoa_ac.jsonl", "kiem_ck500_acu.jsonl", "kiem_cham_raw.jsonl"):
    if os.path.exists(f"{OUT}/{p}"): os.remove(f"{OUT}/{p}")
RC = {}
def g0():
    RC["hoa"] = chay("kiem_hoa_ac", ["python", "gen_aitz.py", "--bundle", AD, "--merged", MERGED, "--s1", f"{KG}/preds_s1_seed101.jsonl", "--recs", f"{KG}/test.jsonl",
        "--ocr", f"{KG}/ocr.jsonl", "--images", f"{KG}/images", "--tap-only", "--no-q4", "--expect-rows", "20", "--expect-taps", "20", "--out", f"{OUT}/kiem_hoa_ac.jsonl"], 0)
    RC["ck"] = chay("kiem_ck500_acu", ["python", "gen_aitz.py", "--bundle", AD, "--merged", MERGED, "--ckpt", f"{AD}/ck500", "--s1", f"{CU}/pred_ck500_acu.jsonl", *ARGS,
        "--tap-only", "--no-q4", "--expect-rows", "3103", "--expect-taps", "1484", "--n", "20", "--out", f"{OUT}/kiem_ck500_acu.jsonl"], 0)
def g1():
    RC["cham"] = chay("kiem_cham", ["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--data-root", ACU,
        "--preds", f"{CU}/pred_ck500_acu.jsonl", "--out", f"{OUT}/kiem_cham.json", "--n", "10"], 1)
th = [threading.Thread(target=f) for f in (g0, g1)]
for t in th: t.start()
for t in th: t.join()
assert all(v == 0 for v in RC.values()) and len(RC) == 3, f"DỪNG: phép kiểm lỗi {RC}"
def dem(log):
    d = [l.strip() for l in open(f"{OUT}/{log}.log") if "[kiểm hoà]" in l]; ghi(log, d[-1]); return int(d[-1].split("]")[1].split("/")[0])
x, y = dem("kiem_hoa_ac"), dem("kiem_ck500_acu")
doc = lambda p: {(d["episode_id"], d["step_id"]): d for d in map(json.loads, open(p))}
A, B = doc(f"{OUT}/kiem_cham_raw.jsonl"), doc(f"{CU}/score_ck500_acu_raw.jsonl")
z = sum(A[k].get("pred_xy") == B[k].get("pred_xy") for k in A)
ghi(f"[kiểm] S1 hoà {x}/20 · ck500 ACU {y}/20 · bộ trỏ {z}/{len(A)}")
assert x >= 16 and y >= 16 and len(A) == 10 and z >= 9, "DỪNG: không tái lập lượt 26/10"''')
C.append(r'''def gen(nh):
    return ["python", "gen_aitz.py", "--bundle", AD, "--merged", MERGED, "--ckpt", CK[nh], *ARGS, "--tap-only", "--no-q4",
            "--expect-rows", "3103", "--expect-taps", "1484", "--out", f"{OUT}/pred_{nh}_acu.jsonl"]
def score(nh):
    return ["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--data-root", ACU,
            "--preds", f"{OUT}/pred_{nh}_acu.jsonl", "--out", f"{OUT}/score_{nh}_acu.json"]
def du(nh):
    p = f"{OUT}/pred_{nh}_acu.jsonl"; return os.path.exists(p) and sum(1 for _ in open(p)) == 1484
viec = [("gen", n) for n in CK] + [("score", n) for n in CK]     # SFT tiếp trước, rồi A/A, xao101
khoa = threading.Lock(); xong = set(); hong = set()
def tho(gpu):
    while True:
        with khoa:
            if not viec: return
            san = [v for v in viec if v[0] == "gen" or ("gen", v[1]) in xong]
            v = san[0] if san else None
            if v: viec.remove(v)
        if v is None: time.sleep(30); continue
        if time.time() - T0 > 10.5 * 3600: ghi("bỏ", v, "vì gần trần giờ"); continue
        rc = chay(f"{v[0]}_{v[1]}", gen(v[1]) if v[0] == "gen" else score(v[1]), gpu)
        if v[0] == "gen":
            L = [l for l in open(f"{OUT}/gen_{v[1]}.log") if l.startswith("[điểm lưu]")]
            tot = rc == 0 and du(v[1]) and L and CK[v[1]] in L[-1]
            ghi(v[1], "đủ câu, gắn đúng điểm lưu" if tot else f"HỎNG {L[-1:]}")
            with khoa:
                if tot: xong.add(v)
                else: viec[:] = [u for u in viec if u != ("score", v[1])]
ts = [threading.Thread(target=tho, args=(g,)) for g in (0, 1)]
for t in ts: t.start()
for t in ts: t.join()
for nh in CK:
    p = f"{OUT}/score_{nh}_acu_raw.jsonl"
    if os.path.exists(p):
        Rr = [json.loads(l) for l in open(p)]
        ghi(f"== {nh}: {len(Rr)} bước · exec {sum(int(r.get('executable', 0)) for r in Rr)} · {100*sum(int(r.get('executable', 0)) for r in Rr)/max(len(Rr),1):.2f}")''')
C.append(r'''if os.path.islink(f"{ACU}/images"): os.remove(f"{ACU}/images")
sh(f"cd {W} && zip -qr acu_3nhanh_out.zip out && ls -la {W}")
ghi("KẾT THÚC")''')
import hashlib, os
R = os.path.dirname(os.path.abspath(__file__))
C = [c.replace("@GEN@", hashlib.md5(open(f"{R}/../aitz_gen/kit/gen_aitz.py", "rb").read()).hexdigest()) for c in C]
for c in C: compile(c, "o", "exec")
nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in C],
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open(f"{R}/k/acu-3nhanh.ipynb", "w"), ensure_ascii=False, indent=1); print("ok")
