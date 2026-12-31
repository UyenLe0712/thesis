# -*- coding: utf-8 -*-
"""GUIOdyssey: cổng câu chuẩn (G5) rồi sinh + chấm S1, SFT tiếp, SA-SPICE-v3 ck400 (G6). Kaggle T4×2, tài khoản trang (30/12/2026).

  CAT_H=3.4 python3 _bundles/guiodyssey/cham/make_k.py ody-cham-t-1
  CAT_H=8 PREV=trangphngngc/ody-cham-t-1 python3 _bundles/guiodyssey/cham/make_k.py ody-cham-t-2     # nối tiếp
Dataset: ody-test-30-12 (tập test) · sa3-dev-v3 (adapter, mã hoà) · sft-colab-kit (sinh câu, dùng lại điểm) · thesis-score (test_ac, bộ chấm).
Bộ này không có danh sách nút ⇒ buttons = [] ⇒ `executable` = đúng loại thao tác ∧ không đảo nghĩa ∧ ±14% (KHÔNG có điều kiện Voronoi).
Cổng: câu chuẩn dưới 50% thì dừng, không chấm nhánh nào.
"""
import hashlib, json, os, sys

NAME = sys.argv[1]; USER = "trangphngngc"; PREV = os.environ.get("PREV", ""); CAT_H = float(os.environ.get("CAT_H", 3.4))
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
FS = ("sa3_grpo.py", "grpo_spice.py", "build_branch_data.py", "grpo_luoi.py", "sa3_reward_screen.py", "sa3_action_verify.py", "h4_spice_tuple_7_11.py")
MD5_SA3 = {f: md5(f"{R}/harness/{f}") for f in FS}
MD5_ODY = md5(f"{R}/runs/guiodyssey/build_30_12/test.jsonl")
MD5_CHAM = {f: md5(f"{R}/harness/{f}") for f in ("score_run.py", "metric_exec.py")}
import base64
NHUNG = {f: base64.b64encode(open(f"{R}/harness/{f}", "rb").read()).decode() for f in MD5_CHAM}
GEN = base64.b64encode(open(f"{R}/_bundles/aitz_gen/kit/gen_aitz.py", "rb").read()).decode()
TAPT = ("click", "long_press")
test = [json.loads(l) for l in open(f"{R}/harness/dg1_cache/test_ac/test.jsonl", encoding="utf-8")]
tap20 = [(r["episode_id"], r["step_id"]) for r in test if r["action"].get("action_type") in TAPT and "x" in r["action"]][:20]
def cau20(p):
    S = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(p, encoding="utf-8"))}
    return "".join(json.dumps({"episode_id": k[0], "step_id": k[1], "pred": S[k]}, ensure_ascii=False) + "\n" for k in tap20)
SFT20 = cau20(f"{R}/runs/luoi/7_11/test_u_3/pred_sft_tiep_101_test.jsonl")
SA_P = [p for p in (f"{R}/runs/sa_spice_v3/test/pred_sa_ck400_test.jsonl",) if os.path.exists(p)]
assert SA_P, "không thấy câu SA ck400 trên test"
SA20 = cau20(SA_P[0])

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
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/sa3_grpo.py", recursive=True) if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "ad"))]
assert len(D) == 1, D; D = D[0]
W3 = f"{{W}}/sa3"; os.makedirs(W3, exist_ok=True)
for f, h in {MD5_SA3!r}.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech"
    shutil.copyfile(f"{{D}}/{{f}}", f"{{W3}}/{{f}}")
SA = f"{{D}}/ad/sa_ck400"
assert md5(f"{{SA}}/adapter_model.safetensors") == "73e2e842ac50eff0b7b5be16bcd8a80e", "DUNG: SA ck400 lech"
assert json.load(open(f"{{SA}}/adapter_config.json"))["base_model_name_or_path"].endswith("sft_cont_merged")
assert md5(f"{{D}}/sft_final/adapter_model.safetensors") == "113e2a3e6a0781fd5121acda99962d1b", "DUNG: sft_final lech"
assert md5(f"{{D}}/adapter_s1_seed101/adapter_model.safetensors") == "0c60a4418d54eaf27bf1d27b895538b7", "DUNG: S1 lech"
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True)
       if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "adapter_s1_seed101")) and os.path.exists(os.path.join(os.path.dirname(p), "tai_dung_cham.py"))]
assert len(KIT) == 1, KIT; KIT = KIT[0]
for f, h in (("grpo_spice.py", "07ea87b6d156d1faa391a4274dffd7cf"), ("tai_dung_cham.py", "574c56551510e031002a124a83aea6e0")):
    assert md5(f"{{KIT}}/{{f}}") == h, f
for f in ("grpo_spice.py", "build_branch_data.py", "tai_dung_cham.py"): shutil.copyfile(f"{{KIT}}/{{f}}", f"{{W}}/{{f}}")
open(f"{{W}}/gen_aitz.py", "wb").write(base64.b64decode({GEN!r}))
TA = None
for t in glob.glob("/kaggle/input/**/test_ac/test.jsonl", recursive=True):
    root = os.path.dirname(t)
    if sum(1 for _ in open(t)) == 6958 and len(glob.glob(f"{{root}}/images/*.png")) >= 4463 and os.path.exists(f"{{root}}/ocr.jsonl"): TA = root
assert TA and md5(f"{{TA}}/test.jsonl") == "da58299ee551a926a21cbecb5232bf78", "DUNG: test.jsonl"
PKG = os.path.dirname(os.path.dirname(os.path.dirname(TA)))
shutil.copytree(f"{{PKG}}/harness", f"{{W}}/thesis/harness", dirs_exist_ok=True, ignore=shutil.ignore_patterns("images"))
for f, b in {NHUNG!r}.items(): open(f"{{W}}/thesis/harness/{{f}}", "wb").write(base64.b64decode(b))
link = f"{{W}}/thesis/harness/dg1_cache/test_ac/images"
if os.path.lexists(link): os.remove(link)
os.symlink(f"{{TA}}/images", link)
WS = f"{{W}}/thesis"
S1P = f"{{KIT}}/preds_s1_seed101.jsonl"; assert sum(1 for _ in open(S1P)) == 6958
# ---- GUIOdyssey
O = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/test.jsonl", recursive=True) if md5(p) == "{MD5_ODY}"]
assert len(O) == 1, O; O = O[0]
ODY = "/tmp/ody"; os.makedirs(ODY, exist_ok=True)
Ro = [json.loads(l) for l in open(f"{{O}}/test.jsonl")]
TAPO = [r for r in Ro if r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"]]
assert len(Ro) == 2292 and len(TAPO) == 1502 and all(os.path.exists(f"{{O}}/{{r['image']}}") for r in TAPO)
assert all(r["gold_instruction"].strip() for r in TAPO)
with open(f"{{ODY}}/test.jsonl", "w") as f:          # buttons rỗng: bộ này không có danh sách nút, không để bộ chấm đi tìm cây trợ năng của AndroidControl
    for r in Ro: f.write(json.dumps({{**r, "buttons": []}}, ensure_ascii=False) + "\\n")
shutil.copyfile(f"{{O}}/ocr.jsonl", f"{{ODY}}/ocr.jsonl")
if not os.path.lexists(f"{{ODY}}/images"): os.symlink(f"{{O}}/images", f"{{ODY}}/images")
OUT = f"{{W}}/out"; os.makedirs(OUT, exist_ok=True)
PREV = {PREV!r}
if PREV:
    P = [d for d in glob.glob("/kaggle/input/**/out", recursive=True) if os.path.exists(f"{{d}}/score_gold_ody_raw.jsonl")]
    assert len(P) == 1, P
    for p in glob.glob(P[0] + "/*"):
        if os.path.isfile(p) and ("_ody" in p) and p.endswith((".jsonl", ".json")): shutil.copy(p, OUT)
    print("[nối tiếp] từ", P[0], {{os.path.basename(p): sum(1 for _ in open(p)) for p in glob.glob(OUT + "/*.jsonl")}}, flush=True)
gp = f"{{OUT}}/pred_gold_ody.jsonl"
with open(gp, "w") as f:
    for r in TAPO: f.write(json.dumps({{"episode_id": r["episode_id"], "step_id": r["step_id"], "pred": r["gold_instruction"]}}, ensure_ascii=False) + "\\n")
open("/tmp/sft20.jsonl", "w").write({SFT20!r}); open("/tmp/sa20.jsonl", "w").write({SA20!r})
print("D", D, "· KIT", KIT, "· TA", TA, "· ODY", O, flush=True)
'''
C3 = '''ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8",
       "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
gio = lambda: (time.time() - T_NB) / 3600
def chay(cmd, log, cwd, gpu):
    t0 = moc = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)}, start_new_session=True)
        while q.poll() is None:
            time.sleep(3)
            if time.time() - moc >= 120:
                moc = time.time()
                L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
                print(f"{gio():5.2f} h · gpu{gpu} · {os.path.basename(log)} · {L[-1][:120] if L else 'chua co dong'}", flush=True)
            if time.time() - T_NB > CAT:
                print("⛔ het gio", os.path.basename(log), flush=True); q.terminate(); q.wait(); return None
    print(f"--- {os.path.basename(log)} · ma thoat {q.returncode} · {(time.time()-t0)/3600:.2f} h", flush=True)
    if q.returncode != 0: print(open(log, errors="ignore").read()[-2500:], flush=True)
    return q.returncode
S1M, SFTM = "/tmp/s1_merged", "/tmp/sft_cont_merged"
CHAM = ["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground"]
KQ = {}
def kiem_cham():          # GPU1: bộ chấm tái lập điểm trỏ S1 trên AndroidControl, rồi tới cổng câu chuẩn
    ST = f"{OUT}/kiem_cham.json"
    assert chay(CHAM + ["--preds", S1P, "--out", ST, "--n", "10"], f"{OUT}/kiem_cham.log", WS, 1) == 0
    S1R = {(x["episode_id"], x["step_id"]): x for x in map(json.loads, open(f"{KIT}/raw_s1.jsonl"))}
    X = [json.loads(l) for l in open(ST.replace(".json", "_raw.jsonl"))]
    t = sum(x.get("pred_xy") == S1R[(x["episode_id"], x["step_id"])].get("pred_xy") for x in X)
    print(f"[kiem bo cham] {t}/{len(X)}", flush=True); assert len(X) == 10 and t >= 9, "DUNG: bo cham khong tai lap"
    KQ["bo_cham"] = True
def hoa_kiem():           # GPU0: hoà hai nền, kiểm từng nền và SA trên 20 bước AndroidControl đã có câu
    assert chay(["python", "grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{D}/adapter_s1_seed101", "--merged", S1M], f"{OUT}/hoa.log", W3, 0) == 0
    assert chay(["python", "sa3_grpo.py", "--hoa", "--data", D, "--merged-s1", S1M, "--merged", SFTM], f"{OUT}/hoa.log", W3, 0) == 0
    AC = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--images", f"{TA}/images", "--tap-only", "--no-q4", "--n", "20"]
    for ten, nen, ck, so in (("s1", S1M, None, S1P), ("sft_tiep", SFTM, None, "/tmp/sft20.jsonl"), ("sa", SFTM, SA, "/tmp/sa20.jsonl")):
        o = f"{OUT}/kiem20_{ten}.jsonl"
        assert chay(["python", "gen_aitz.py", "--bundle", D, "--merged", nen, "--s1", so, "--out", o] + (["--ckpt", ck] if ck else []) + AC, o.replace(".jsonl", ".log"), W, 0) == 0
        d = [l for l in open(o.replace(".jsonl", ".log")) if "[kiểm hoà]" in l][-1]; n = int(d.split("]")[1].split("/")[0])
        print(f"[kiểm 20 bước AC] {ten} {n}/20", flush=True); assert n >= 16, f"DUNG: {ten} khong tai lap"
    KQ["hoa"] = True
TH = [threading.Thread(target=f) for f in (kiem_cham, hoa_kiem)]
for t in TH: t.start()
for t in TH: t.join()
assert KQ.get("bo_cham") and KQ.get("hoa"), KQ
'''
C4 = '''MO = {"sft_tiep": (SFTM, None), "sa_ck400": (SFTM, SA), "s1": (S1M, None)}          # thứ tự ưu tiên: hai nhánh của phép so chính trước
N = 1502
dem = lambda p: sum(1 for _ in open(p)) if os.path.exists(p) else 0
P_ = lambda n: f"{OUT}/pred_{n}_ody.jsonl"
S_ = lambda n: f"{OUT}/score_{n}_ody.json"
RAW = lambda n: f"{OUT}/score_{n}_ody_raw.jsonl"
def ty(n):
    X = [json.loads(l) for l in open(RAW(n))]
    return len(X), 100 * sum(int(x.get("executable", 0)) for x in X) / max(1, len(X))
def gen(n, gpu):
    nen, ck = MO[n]
    if dem(P_(n)) == N: return True
    rc = chay(["python", "gen_aitz.py", "--bundle", D, "--merged", nen, "--recs", f"{ODY}/test.jsonl", "--ocr", f"{ODY}/ocr.jsonl", "--images", f"{ODY}/images",
               "--tap-only", "--no-q4", "--expect-rows", "2292", "--expect-taps", str(N), "--out", P_(n)] + (["--ckpt", ck] if ck else []), f"{OUT}/gen_{n}.log", W, gpu)
    if rc is None: return False
    L = [l for l in open(f"{OUT}/gen_{n}.log") if l.startswith("[điểm lưu]")][-1]
    assert rc == 0 and dem(P_(n)) == N and (ck in L if ck else "KHÔNG gắn" in L), (n, rc, L)
    return True
def cham(n, gpu):
    nguon = [RAW(m) for m in ["gold"] + list(MO) if m != n and dem(RAW(m)) == N]
    def td(lenh):
        r = subprocess.run(["python", "tai_dung_cham.py", lenh, "--preds", P_(n), "--raw", RAW(n), "--nguon"] + nguon, cwd=W, capture_output=True, text=True)
        print(n, r.stdout[-300:], r.stderr[-400:], flush=True); assert r.returncode == 0, (n, lenh)
    if n != "gold" and not os.path.exists(RAW(n)): td("gieo")
    rc = chay(CHAM + ["--data-root", ODY, "--preds", P_(n), "--out", S_(n)], f"{OUT}/cham_{n}.log", WS, gpu)
    if rc is None: return False
    assert rc == 0 and dem(RAW(n)) == N, (n, rc, dem(RAW(n)))
    if n != "gold" and os.path.exists(RAW(n) + ".chua_lai.json") and nguon: td("kiem")
    print(f"===== {n}: {ty(n)}", flush=True); return True
GATE = threading.Event(); DUNG = threading.Event(); xong = {}; loi = []; khoa = threading.Lock()
viec = [("cham", "gold")] + [("gen", n) for n in MO] + [("cham", n) for n in MO]
def san(v):
    if v == ("cham", "gold") or v[0] == "gen": return True
    if not GATE.is_set() or not xong.get(("gen", v[1])): return False
    truoc = list(MO)[:list(MO).index(v[1])]          # chấm lần lượt khi còn dùng lại được điểm của nhánh trước
    return True
def tho(gpu):
    while not DUNG.is_set():
        with khoa:
            if not viec: return
            v = next((x for x in viec if san(x)), None)
            if v: viec.remove(v)
        if v is None:
            if time.time() - T_NB > CAT: return
            time.sleep(10); continue
        try:
            ok = (gen if v[0] == "gen" else cham)(v[1], gpu)
        except BaseException as e:
            loi.append((v, repr(e)[:300])); DUNG.set(); print("⛔", v, repr(e)[:300], flush=True); return
        if not ok: DUNG.set(); return
        xong[v] = True
        if v == ("cham", "gold"):
            n, x = ty("gold"); print(f"[CỔNG] câu chuẩn {x:.2f} trên {n} bước · ngưỡng 50", flush=True)
            if x < 50: print("⛔ CỔNG KHÔNG ĐẠT, dừng", flush=True); DUNG.set(); return
            GATE.set()
TH = [threading.Thread(target=tho, args=(g,)) for g in (1, 0)]
for t in TH: t.start(); time.sleep(20)
for t in TH: t.join()
TOM = {"xong": [list(k) for k in xong], "con": [list(v) for v in viec], "loi": loi, "gio": round(gio(), 2),
       "so_cau": {n: dem(P_(n)) for n in MO}, "so_cham": {n: dem(RAW(n)) for n in ["gold"] + list(MO)},
       "exec_khong_voronoi": {n: ty(n)[1] for n in ["gold"] + list(MO) if dem(RAW(n)) == N}}
json.dump(TOM, open(f"{OUT}/tom_tat.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(TOM, ensure_ascii=False, indent=1), flush=True)
for d in (WS, W3): shutil.rmtree(d, ignore_errors=True)
with zipfile.ZipFile(f"{W}/ody_cham_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob(f"{OUT}/*"): z.write(f, "out/" + os.path.basename(f))
assert not loi, loi
print("KET THUC", flush=True)
'''
CS = (C1, C2, C3, C4)
for c in CS: compile(c, "o", "exec")
d = f"{H}/k_{NAME}"; os.makedirs(d, exist_ok=True)
json.dump({"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)} for c in CS],
           "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 5},
          open(f"{d}/{NAME}.ipynb", "w"), ensure_ascii=False, indent=1)
json.dump({"id": f"{USER}/{NAME}", "title": NAME, "code_file": f"{NAME}.ipynb", "language": "python", "kernel_type": "notebook", "is_private": "true",
           "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{USER}/{x}" for x in ("ody-test-30-12", "sa3-dev-v3", "sft-colab-kit", "thesis-score")],
           "competition_sources": [], "kernel_sources": [PREV] if PREV else []}, open(f"{d}/kernel-metadata.json", "w"), indent=1)
print("dựng", d, "· trần", CAT_H, "h")
