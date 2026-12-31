# -*- coding: utf-8 -*-
"""SFT-v3: train + chấm tập kiểm trong một kernel T4×2 (trang2, 30/12/2026). Đường hoà mô hình và đường chấm chép từ _bundles/sa3_test/make_k.py.

  python3 _bundles/sft_v3/make_k.py && kg trang2 kernels push -p _bundles/sft_v3/k_sft-v3-t2-1 --accelerator NvidiaTeslaT4
GPU0: SFT 500 bước. GPU1 cùng lúc: kiểm SFT-cont trên 20 bước test + kiểm bộ chấm 10 bước.
Sau đó ck400: bước chạm chia hai GPU, bước không chạm ở GPU1, rồi UGround ở GPU0. Bước không chạm chấm ở máy nhà (strict_back).
"""
import base64, hashlib, json, os

USER, NAME, CAT_H = "trangphuongngoc", "sft-v3-t2-1", 11.0
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
MA = ("sa3_grpo.py", "grpo_spice.py", "build_branch_data.py", "grpo_luoi.py", "sa3_reward_screen.py", "sa3_action_verify.py", "h4_spice_tuple_7_11.py")
for f in MA:
    assert md5(f"{R}/_bundles/ar_grpo/ds/{f}") == md5(f"{R}/harness/{f}"), f
MD5_MA = {f: md5(f"{R}/harness/{f}") for f in MA}
assert md5(f"{R}/harness/sft_tiep.py") == "500da31dbe8d46505abc717be956926f"
NHUNG = {f: base64.b64encode(open(f"{R}/harness/{f}", "rb").read()).decode() for f in ("sft_tiep.py", "sft_v3.py")}
TAPT = ("click", "long_press")
test = [json.loads(l) for l in open(f"{R}/harness/dg1_cache/test_ac/test.jsonl", encoding="utf-8")]
tap20 = [(r["episode_id"], r["step_id"]) for r in test if r["action"].get("action_type") in TAPT and "x" in r["action"]][:20]
SP = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(f"{R}/runs/luoi/7_11/test_u_3/pred_sft_tiep_101_test.jsonl", encoding="utf-8"))}
SFT20 = "".join(json.dumps({"episode_id": k[0], "step_id": k[1], "pred": SP[k]}, ensure_ascii=False) + "\n" for k in tap20)

C1 = '''import subprocess, sys, os, time, threading, glob, json, shutil, hashlib, zipfile, base64
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate bitsandbytes pycocoevalcap sacrebleu 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import trl, transformers, peft, torch; print(trl.__version__, transformers.__version__, peft.__version__, torch.__version__); assert (trl.__version__, transformers.__version__, peft.__version__) == ('0.29.1', '5.20.2', '0.21.2'); assert torch.cuda.device_count() == 2" \'\'\') == 0, "DUNG: moi truong"
'''
C2 = f'''W = "/kaggle/working"; CAT = 3600 * {CAT_H}
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/ar_grpo.py", recursive=True) if "/notebooks/" not in p and os.path.exists(os.path.join(os.path.dirname(p), "train_v3.jsonl"))]
assert len(D) == 1, D; D = D[0]
W3 = f"{{W}}/sa3"; os.makedirs(W3, exist_ok=True)
for f, h in {MD5_MA!r}.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech"
    shutil.copyfile(f"{{D}}/{{f}}", f"{{W3}}/{{f}}")
for f, b in {NHUNG!r}.items():
    open(f"{{W3}}/{{f}}", "wb").write(base64.b64decode(b))
assert md5(f"{{W3}}/sft_tiep.py") == "500da31dbe8d46505abc717be956926f"
assert md5(f"{{D}}/sft_final/adapter_model.safetensors") == "113e2a3e6a0781fd5121acda99962d1b", "DUNG: sft_final lech"
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True)
       if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "adapter_s1_seed101")) and os.path.exists(os.path.join(os.path.dirname(p), "tai_dung_cham.py"))]
assert len(KIT) == 1, KIT; KIT = KIT[0]
for f, h in dict(zip(("grpo_spice.py", "gen_test_grpo.py", "tai_dung_cham.py"), ("07ea87b6d156d1faa391a4274dffd7cf", "b18ec1aa3fd037ddffb9411db63c2a3f", "574c56551510e031002a124a83aea6e0"))).items():
    assert md5(f"{{KIT}}/{{f}}") == h, f
for f in ("grpo_spice.py", "gen_test_grpo.py", "build_branch_data.py", "tai_dung_cham.py"):
    shutil.copyfile(f"{{KIT}}/{{f}}", f"{{W}}/{{f}}")
S1P = f"{{KIT}}/preds_s1_seed101.jsonl"; assert sum(1 for _ in open(S1P)) == 6958
NGUON = sorted(glob.glob(f"{{KIT}}/raw_*.jsonl")); assert len(NGUON) >= 8, NGUON
TA = None
for t in glob.glob("/kaggle/input/**/test_ac/test.jsonl", recursive=True):
    root = os.path.dirname(t)
    if sum(1 for _ in open(t)) == 6958 and len(glob.glob(f"{{root}}/images/*.png")) >= 4463 and os.path.exists(f"{{root}}/ocr.jsonl"): TA = root
assert TA and md5(f"{{TA}}/test.jsonl") == "da58299ee551a926a21cbecb5232bf78", "DUNG: test.jsonl"
PKG = os.path.dirname(os.path.dirname(os.path.dirname(TA)))
shutil.copytree(f"{{PKG}}/harness", f"{{W}}/thesis/harness", dirs_exist_ok=True, ignore=shutil.ignore_patterns("images"))
link = f"{{W}}/thesis/harness/dg1_cache/test_ac/images"
if os.path.lexists(link): os.remove(link)
os.symlink(f"{{TA}}/images", link)
WS = f"{{W}}/thesis"
IMG_NT = None
for d in glob.glob("/kaggle/input/**/images", recursive=True):
    if "thesis-score" not in d and len(glob.glob(f"{{d}}/ep*_s*.png")) == 2495: IMG_NT = d
assert IMG_NT, "DUNG: khong co thu muc 2.495 anh khong cham"
SFT20 = f"{{W}}/sft_tiep_20.jsonl"; open(SFT20, "w").write({SFT20!r})
print("D", D, "· KIT", KIT, "· TA", TA, "· IMG_NT", IMG_NT, "· nguon", len(NGUON), flush=True)
'''
C3 = '''ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8",
       "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
def chay(cmd, log, cwd, gpu):
    t0 = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)}, start_new_session=True)
        moc = time.time()
        while q.poll() is None:
            time.sleep(5)
            if time.time() - moc >= 120:
                moc = time.time()
                L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
                print(f"{(time.time()-T_NB)/3600:5.2f} h · gpu{gpu} · {os.path.basename(log)} · {L[-1][:130] if L else 'chua co dong'}", flush=True)
            if time.time() - T_NB > CAT:
                print("⛔ het gio", flush=True); q.terminate(); q.wait(); return None
    print(f"--- {os.path.basename(log)} · ma thoat {q.returncode} · {(time.time()-t0)/3600:.2f} h", flush=True)
    if q.returncode != 0: print(open(log, errors="ignore").read()[-2500:], flush=True)
    return q.returncode
S1M, SFTM = "/tmp/s1_merged", "/tmp/sft_cont_merged"
assert chay(["python", "sft_v3.py", "--chi-dem", "--bundle", D], f"{W}/dem.log", W3, 0) == 0
print(open(f"{W}/dem.log").read()[-400:], flush=True)
assert chay(["python", "grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{D}/adapter_s1_seed101", "--merged", S1M], f"{W}/hoa.log", W3, 0) == 0, "DUNG: hoa S1"
assert chay(["python", "sa3_grpo.py", "--hoa", "--data", D, "--merged-s1", S1M, "--merged", SFTM], f"{W}/hoa.log", W3, 0) == 0, "DUNG: hoa SFT-cont"
shutil.rmtree(S1M, ignore_errors=True)
assert chay(["python", "sa3_grpo.py", "--kiem-hoa", "--data", D, "--merged", SFTM], f"{W}/hoa.log", W3, 0) == 0, "DUNG: kiem hoa 3/3"
RC = {}
O = "/tmp/sft_v3"
CHEP = ("checkpoint-400", "final")
def tr():
    rc = chay(["python", "sft_v3.py", "--train", "--bundle", D, "--merged", SFTM, "--out", O, "--save-every", "100"], f"{W}/sft_v3.log", W3, 0)
    for b in CHEP:          # chép ra ngoài NGAY, trước mọi phép kiểm: lượt 30/12 mất adapter vì dừng ở ô đọc nhật ký
        if os.path.isdir(f"{O}/{b}"): shutil.copytree(f"{O}/{b}", f"{W}/sft_v3_101/{b}", ignore=shutil.ignore_patterns("state.pt"), dirs_exist_ok=True)
    RC["sft"] = rc
TH_SFT = threading.Thread(target=tr, daemon=True); TH_SFT.start()
TAP = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--images", f"{TA}/images", "--tap-only", "--no-q4"]
NT = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--images", IMG_NT, "--non-tap", "--no-q4"]
assert chay(["python", "gen_test_grpo.py", "--bundle", KIT, "--merged", SFTM, "--s1", SFT20, "--n", "20", "--out", f"{W}/kiem_sftcont.jsonl"] + TAP, f"{W}/kiem_sftcont.log", W, 1) == 0
dong = [l for l in open(f"{W}/kiem_sftcont.log") if "[kiểm hoà]" in l]; print(dong, flush=True)
assert dong and int(dong[-1].split("]")[1].split("/")[0]) >= 16, "DUNG: sft_cont_merged lech SFT tiep da cham"
ST = f"{W}/kiem_cham.json"
assert chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", S1P, "--out", ST, "--n", "10"], f"{W}/kiem_cham.log", WS, 1) == 0
S1R = {(x["episode_id"], x["step_id"]): x for x in map(json.loads, open(f"{KIT}/raw_s1.jsonl"))}
X = [json.loads(l) for l in open(ST.replace(".json", "_raw.jsonl"))]
trung = sum(x.get("pred_xy") == S1R[(x["episode_id"], x["step_id"])].get("pred_xy") for x in X)
print(f"[kiem bo cham] {trung}/{len(X)}", flush=True); assert len(X) >= 5 and trung >= len(X) - 1, "DUNG: bo cham khong tai lap"
TH_SFT.join()
assert RC.get("sft") == 0, "DUNG: SFT loi"
L = open(f"{W}/sft_v3.log").read()
assert "[xong] 500 bước" in L and "[tiếp từ] None" in L
import re, math
los = [float(m) for m in re.findall(r"^\\{'loss': ([^,]+),", L, re.M)]          # grad_norm có thể là nan nên không đọc bằng JSON
print("grad_norm nan", L.count("'grad_norm': nan"), "buoc", flush=True)
assert len(los) == 500 and not any(map(math.isnan, los)), "DUNG: loss hong"
print("so buoc", len(los), "· loss TB 50 dau/50 cuoi", sum(los[:50])/50, sum(los[-50:])/50, flush=True)
for b in CHEP:
    print(b, md5(f"{W}/sft_v3_101/{b}/adapter_model.safetensors"), flush=True)
CK = f"{W}/sft_v3_101/checkpoint-400"
'''
C4 = '''T = [json.loads(l) for l in open(f"{TA}/test.jsonl")]
KT = [(r["episode_id"], r["step_id"]) for r in T if r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]]
assert len(KT) == 4463
CHO = "\\u0000CHO"          # câu giữ chỗ: gen_test_grpo.py bỏ qua khoá đã có, nhờ vậy chia được hai GPU mà không sửa mã
A_, B_ = KT[:3380], KT[3380:]
def gen(ten, them, gpu, bo=()):
    p = f"{W}/{ten}.jsonl"
    if not os.path.exists(p):
        with open(p, "w") as f:
            for e, s in bo: f.write(json.dumps({"episode_id": e, "step_id": s, "pred": CHO}) + "\\n")
    rc = chay(["python", "gen_test_grpo.py", "--bundle", KIT, "--merged", SFTM, "--ckpt", CK, "--out", p] + them, f"{W}/{ten}.log", W, gpu)
    assert rc == 0, ten
    assert any(l.startswith("[điểm lưu]") and CK in l for l in open(f"{W}/{ten}.log")), "khong gan adapter"
def g0(): gen("p_a", TAP, 0, B_); RC["a"] = 0
def g1(): gen("p_nt", NT, 1); gen("p_b", TAP, 1, A_); RC["b"] = 0
TH = [threading.Thread(target=f) for f in (g0, g1)]
for t in TH: t.start(); time.sleep(45)
for t in TH: t.join()
assert RC.get("a") == 0 and RC.get("b") == 0, RC
P = {}
for f in ("p_a", "p_b"):
    for d in map(json.loads, open(f"{W}/{f}.jsonl")):
        if d["pred"] != CHO: P[(d["episode_id"], d["step_id"])] = d
assert set(P) == set(KT), len(P)
PRED = f"{W}/pred_sft_v3_ck400_test.jsonl"
with open(PRED, "w") as f:
    for k in KT: f.write(json.dumps(P[k], ensure_ascii=False) + "\\n")
os.rename(f"{W}/p_nt.jsonl", f"{W}/pred_sft_v3_ck400_test_nontap.jsonl")
assert sum(1 for _ in open(f"{W}/pred_sft_v3_ck400_test_nontap.jsonl")) == 2495
for f in ("p_a", "p_b"): os.remove(f"{W}/{f}.jsonl")
SC = f"{W}/score_sft_v3_ck400_test.json"; RAW = SC.replace(".json", "_raw.jsonl")
def td(*a):
    r = subprocess.run(["python", "tai_dung_cham.py", *a, "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(r.stdout[-400:], r.stderr[-400:], flush=True); assert r.returncode == 0, a
td("gieo", "--preds", PRED)
assert chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", PRED, "--out", SC], f"{W}/cham.log", WS, 0) == 0
td("kiem")
Rr = [json.loads(l) for l in open(RAW)]
print("===== KET QUA", len(Rr), "buoc · exec", sum(int(x.get("executable", 0)) for x in Rr), flush=True)
for d in (WS, W3): shutil.rmtree(d, ignore_errors=True)
fs = [f for f in glob.glob(f"{W}/*") if os.path.isfile(f) and not f.endswith(".zip")]
with zipfile.ZipFile(f"{W}/sft_v3_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.write(f, os.path.basename(f))
print("da zip", len(fs), "tep", flush=True)
'''
for c in (C1, C2, C3, C4):
    compile(c, "o", "exec")
cells = [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)} for c in (C1, C2, C3, C4)]
d = f"{H}/k_{NAME}"; os.makedirs(d, exist_ok=True)
json.dump({"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5},
          open(f"{d}/{NAME}.ipynb", "w"), ensure_ascii=False, indent=1)
json.dump({"id": f"{USER}/{NAME}", "title": NAME, "code_file": f"{NAME}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [f"{USER}/{x}" for x in ("ar-spice-v1", "sft-colab-kit", "thesis-score", "thesis-nontap-images")],
           "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"), indent=1)
print("dựng", d)
