"""Dựng notebook Kaggle cho cổng H0 (lịch sử tự sinh, 12/12/2026; `report/ACTION_H0_LICH_SU_12_12_2026.md`).

Chép phần môi trường / kit / kiểm bộ chấm / kiểm hoà của `_bundles/luoi/make_test_nb2.py` (giữ nguyên các md5 của kit),
chỉ đổi phần sinh câu: gọi `gen_h0.py` (dataset h0-kit) với `--history rong|k1`, mỗi lượt chia hai phần xen kẽ cho
hai GPU (SPLIT=1, mặc định) rồi gộp đủ 4.463 câu và chấm UGround như lượt test thường (gieo tệp thô cũ → score_run → kiểm).
Thêm một phép kiểm: `gen_h0.py --history gold --n 20` phải trùng S1 ≥ 16/20 (đường sinh mới tương đương đường cũ).

python _bundles/h0/make_h0.py <user> <kernel> <ten:lich_su:ckpt> [...]
  ckpt = S1 (không gắn điểm lưu) hoặc thu_muc@md5 (tìm trong /kaggle/input theo tên thư mục + md5, như make_test_nb2)
  biến môi trường: CAT_H (trần giờ, mặc định 11) · KIT (mặc định <user>/sft-colab-kit) · H0KIT (dataset chứa gen_h0.py)
  · DS_THEM (dataset thêm, vd adapter ck500) · SPLIT (1 = mỗi lượt chia hai GPU; 0 = mỗi GPU một lượt)
  · N (smoke: chỉ sinh + chấm N câu mỗi phần để kiểm đường chạy, KHÔNG dùng số; mặc định 0 = đủ 4.463)
ví dụ:
  CAT_H=3.3 H0KIT=trangphuongngoc/h0-kit python _bundles/h0/make_h0.py trangphuongngoc h0-t2-a s1_rong:rong:S1
  kg trang2 kernels push -p _bundles/h0/k_h0-t2-a --accelerator NvidiaTeslaT4
"""
import json, sys, os, hashlib

user, name, *spec = sys.argv[1:]
assert spec
LUOT = []
for s in spec:
    ten, ls, ck = s.split(":")
    assert ls in ("rong", "k1", "gold"), s
    if ck == "S1":
        LUOT.append((ten, ls, None, None))
    else:
        d, h = ck.split("@"); assert len(h) == 32, s
        LUOT.append((ten, ls, d, h))
CAT_H = float(os.environ.get("CAT_H", 11))
KIT = os.environ.get("KIT", f"{user}/sft-colab-kit")
H0KIT = os.environ["H0KIT"]
DS_THEM = os.environ.get("DS_THEM", "").split()
SPLIT = int(os.environ.get("SPLIT", 1))
N = int(os.environ.get("N", 0))   # smoke: N câu mỗi phần, KHÔNG dùng số
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H))
MD5_GEN = hashlib.md5(open(os.path.join(ROOT, "harness/gen_h0.py"), "rb").read()).hexdigest()

C1 = '''import subprocess, sys, os, time, threading, glob, json, shutil, hashlib, queue, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate bitsandbytes 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
assert sh(f\'\'\'{sys.executable} -c "import trl, transformers, peft, torch; print(trl.__version__, transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), torch.cuda.get_device_name(0)); assert (trl.__version__, transformers.__version__, peft.__version__) == ('0.29.1', '5.20.2', '0.21.2'), 'lech phien ban'; assert torch.cuda.device_count() == 2, 'can 2 GPU'" \'\'\') == 0, "DUNG: moi truong"
print("✅ moi truong", flush=True)
'''
C2 = f'''W = "/kaggle/working"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
CAT, LUOT, SPLIT, N = 3600 * {CAT_H}, {LUOT!r}, {SPLIT}, {N}
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True)
       if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "adapter_s1_seed101"))]
assert len(KIT) == 1, f"DUNG: can dung mot kit, thay {{KIT}}"
KIT = KIT[0]
assert md5(f"{{KIT}}/grpo_spice.py") == "07ea87b6d156d1faa391a4274dffd7cf", "DUNG: grpo_spice.py lech"
assert md5(f"{{KIT}}/gen_test_grpo.py") == "b18ec1aa3fd037ddffb9411db63c2a3f", "DUNG: gen_test_grpo.py lech"
assert md5(f"{{KIT}}/tai_dung_cham.py") == "574c56551510e031002a124a83aea6e0", "DUNG: tai_dung_cham.py lech"
G = [p for p in glob.glob("/kaggle/input/**/gen_h0.py", recursive=True) if md5(p) == "{MD5_GEN}"]
assert G, "DUNG: khong thay gen_h0.py dung md5 {MD5_GEN}"
S1P = f"{{KIT}}/preds_s1_seed101.jsonl"
assert sum(1 for _ in open(S1P)) == 6958
for f in ("grpo_spice.py", "gen_test_grpo.py", "build_branch_data.py", "tai_dung_cham.py"):
    shutil.copyfile(f"{{KIT}}/{{f}}", f"{{W}}/{{f}}")
shutil.copyfile(G[0], f"{{W}}/gen_h0.py")
CK = {{}}
for r, ls, d, h in LUOT:
    if d is None:
        CK[r] = None; print(r, "← S1 hoa (khong gan diem luu) · lich su", ls, flush=True); continue
    c_ = [os.path.dirname(x) for x in glob.glob(f"/kaggle/input/**/{{d}}/adapter_model.safetensors", recursive=True) if md5(x) == h]
    if not c_:
        c_ = [os.path.dirname(x) for x in glob.glob("/kaggle/input/**/adapter_model.safetensors", recursive=True) if md5(x) == h]
    assert c_, f"DUNG: khong thay adapter {{r}} ({{d}})"
    p = c_[0]
    assert json.load(open(f"{{p}}/adapter_config.json"))["base_model_name_or_path"].endswith("s1_merged"), f"DUNG: {{r}} khong gan tren S1 hoa"
    CK[r] = p; print(r, "←", p, "· lich su", ls, flush=True)
NGUON = sorted(glob.glob(f"{{KIT}}/raw_*.jsonl")); assert len(NGUON) == 8, NGUON
TA = None
for t in glob.glob("/kaggle/input/**/test_ac/test.jsonl", recursive=True):
    root = os.path.dirname(t)
    if sum(1 for _ in open(t)) == 6958 and len(glob.glob(f"{{root}}/images/*.png")) >= 4463 and os.path.exists(f"{{root}}/ocr.jsonl"):
        TA = root
assert TA, "DUNG: khong thay test_ac du anh"
assert md5(f"{{TA}}/test.jsonl") == "da58299ee551a926a21cbecb5232bf78", "DUNG: test.jsonl lech"
PKG = os.path.dirname(os.path.dirname(os.path.dirname(TA)))
shutil.copytree(f"{{PKG}}/harness", f"{{W}}/thesis/harness", dirs_exist_ok=True, ignore=shutil.ignore_patterns("images"))
link = f"{{W}}/thesis/harness/dg1_cache/test_ac/images"
if os.path.lexists(link): os.remove(link)
os.symlink(f"{{TA}}/images", link)
WS = f"{{W}}/thesis"
assert os.path.exists(f"{{WS}}/harness/score_run.py")
print("KIT", KIT, "· TA", TA, "·", len(NGUON), "tep tho de dung lai · gen_h0", G[0], flush=True)
'''
C3 = '''MERGED = f"{W}/s1_merged"
ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}
HET = threading.Event()
def chay(cmd, log, cwd, gpu):
    t0 = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)})
        while q.poll() is None:
            time.sleep(30 if N else 120)
            L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
            print(f"{(time.time()-T_NB)/3600:5.2f} h · gpu{gpu} · {os.path.basename(log)} · {L[-1][:110] if L else 'chua co dong'}", flush=True)
            if time.time() - T_NB > CAT:
                print("⛔ het gio, dung de Output kip luu", flush=True); HET.set(); q.terminate(); q.wait(); return None
    print(f"--- {os.path.basename(log)} · ma thoat {q.returncode} · {(time.time()-t0)/3600:.2f} h", flush=True)
    if q.returncode != 0:
        print(open(log, errors="ignore").read()[-2500:], flush=True)
    return q.returncode
r = subprocess.run(["python", "grpo_spice.py", "--merge", "--bundle", KIT, "--merged", MERGED], cwd=W, capture_output=True, text=True, env=ENV)
print((r.stdout + r.stderr)[-800:], flush=True); assert r.returncode == 0, "DUNG: hoa loi"
TA_ARGS = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--images", f"{TA}/images", "--tap-only", "--no-q4"]
# kiểm bộ chấm (GPU 1) song song với kiểm hoà (GPU 0): đường cũ gen_test_grpo, rồi đường mới gen_h0 --history gold
S1R = {(x["episode_id"], x["step_id"]): x for x in map(json.loads, open(f"{KIT}/raw_s1.jsonl"))}
ST = f"{W}/kiem_cham.json"; STR = ST.replace(".json", "_raw.jsonl")
if os.path.exists(STR): os.remove(STR)
KC = {}
def kiem_cham():
    KC["rc"] = chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", S1P, "--out", ST, "--n", "10"], f"{W}/kiem_cham.log", WS, 1)
th = threading.Thread(target=kiem_cham); th.start()
kh, kg = f"{W}/kiem_hoa_test.jsonl", f"{W}/kiem_hoa_gold_h0.jsonl"
for p in (kh, kg):
    if os.path.exists(p): os.remove(p)
assert chay(["python", "gen_test_grpo.py", "--bundle", KIT, "--merged", MERGED, "--s1", S1P, "--n", "20", "--out", kh] + TA_ARGS, f"{W}/kiem_hoa_test.log", W, 0) == 0, "DUNG: kiem hoa loi"
assert chay(["python", "gen_h0.py", "--bundle", KIT, "--merged", MERGED, "--s1", S1P, "--n", "20", "--history", "gold", "--out", kg] + TA_ARGS, f"{W}/kiem_hoa_gold_h0.log", W, 0) == 0, "DUNG: kiem hoa gen_h0 loi"
th.join()
for lg in ("kiem_hoa_test.log", "kiem_hoa_gold_h0.log"):
    dong = [l for l in open(f"{W}/{lg}") if "[kiểm hoà]" in l]; print(lg, dong, flush=True)
    assert dong and int(dong[-1].split("]")[1].split("/")[0]) >= 16, f"DUNG: {lg} duoi 16/20"
A = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(kh))}
B = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(kg))}
print(f"[gen_h0 gold vs gen_test_grpo] {sum(A[k] == B.get(k) for k in A)}/{len(A)} cau trung", flush=True)
assert KC.get("rc") == 0, "DUNG: bo cham loi"
X = [json.loads(l) for l in open(STR)]
trung = sum(x.get("pred_xy") == S1R[(x["episode_id"], x["step_id"])].get("pred_xy") for x in X)
print(f"[kiem bo cham] {trung}/{len(X)} buoc trung toa do tep tho S1", flush=True)
assert len(X) >= 5 and trung >= len(X) - 1, "DUNG: bo cham khong tai lap ban cu"
'''
C4 = '''KQ, XONG, KHOA = {}, {}, threading.Lock()
NP = 2 if SPLIT else 1
Q = queue.Queue()
for r, ls, _, _ in LUOT:
    for p in range(NP): Q.put((r, ls, p))
def cham(r, gpu):
    PRED, SC = f"{W}/pred_{r}_test.jsonl", f"{W}/score_{r}_test.json"
    RAW = SC.replace(".json", "_raw.jsonl")
    P = {}
    for p in range(NP):
        for d in map(json.loads, open(f"{W}/pred_{r}_p{p}.jsonl")): P[(d["episode_id"], d["step_id"])] = d
    TONG = sum(min(N, len(range(p, 4463, NP))) if N else len(range(p, 4463, NP)) for p in range(NP))
    assert len(P) == TONG, f"{r}: gop {len(P)} cau, can {TONG}"
    with open(PRED, "w") as f:
        for k in sorted(P): f.write(json.dumps(P[k], ensure_ascii=False) + "\\n")
    rr = subprocess.run(["python", "tai_dung_cham.py", "gieo", "--preds", PRED, "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(r, rr.stdout[-400:], rr.stderr[-400:], flush=True); assert rr.returncode == 0, "gieo loi"
    if chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", PRED, "--out", SC] + (["--n", str(TONG)] if N else []), f"{W}/cham_{r}.log", WS, gpu) != 0:
        KQ[r] = "cham dung"; return
    rr = subprocess.run(["python", "tai_dung_cham.py", "kiem", "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(r, rr.stdout[-400:], rr.stderr[-400:], flush=True); assert rr.returncode == 0, "bo cham khong tai lap"
    R = [json.loads(l) for l in open(RAW)]
    KQ[r] = f"{len(R)} buoc · exec {sum(int(x.get('executable', 0)) for x in R)}" + (" (SMOKE, khong dung so)" if N else "")
def sinh(r, ls, p, gpu):
    out = f"{W}/pred_{r}_p{p}.jsonl"
    ck = ["--ckpt", CK[r]] if CK[r] else []
    if chay(["python", "gen_h0.py", "--bundle", KIT, "--merged", MERGED, "--history", ls, "--part", f"{p}/{NP}", "--out", out] + ck + (["--n", str(N)] if N else []) + TA_ARGS, f"{W}/gen_{r}_p{p}.log", W, gpu) != 0:
        KQ[r] = f"gen dung p{p}"; return False
    L = open(f"{W}/gen_{r}_p{p}.log").read()
    assert f"lịch sử {ls}" in L, f"{r}: log khong ghi dung che do lich su"
    dongs = [l for l in L.splitlines() if l.startswith("[điểm lưu]")]
    assert dongs and ((CK[r] or "KHÔNG gắn") in dongs[-1]), f"{r}: khong gan dung diem luu {dongs[-1:]}"
    n = sum(1 for _ in open(out)); can = min(N, len(range(p, 4463, NP))) if N else len(range(p, 4463, NP))
    assert n == can, f"{r} p{p}: {n} cau, can {can}"
    return True
def tho(gpu):
    while not HET.is_set():
        try: r, ls, p = Q.get_nowait()
        except queue.Empty: return
        try:
            if not sinh(r, ls, p, gpu): continue
            with KHOA:
                XONG.setdefault(r, set()).add(p); du = len(XONG[r]) == NP
            if du: cham(r, gpu)
        except Exception as e:
            KQ[r] = f"LOI {e}"; print("⚠️", r, e, flush=True)
TH = [threading.Thread(target=tho, args=(g,)) for g in (0, 1)]
for t in TH: t.start(); time.sleep(60)
for t in TH: t.join()
print("===== KET QUA", KQ, flush=True)
shutil.rmtree(MERGED, ignore_errors=True); shutil.rmtree(f"{W}/thesis", ignore_errors=True)
fs = [f for f in glob.glob(f"{W}/*") if os.path.isfile(f) and not f.endswith(".zip")]
with zipfile.ZipFile(f"{W}/ket_qua_h0.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.write(f, os.path.basename(f))
print("da zip", len(fs), "tep", flush=True)
xong = [r for r, v in KQ.items() if "exec" in v]
print(f"xong {len(xong)}/{len(LUOT)} luot ·", "chua xong:", [r for r, *_ in LUOT if r not in xong], flush=True)
assert not any(v.startswith("LOI") for v in KQ.values()), f"co luot loi {KQ}"
'''
cells = [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c.splitlines(True)}
         for c in (C1, C2, C3, C4)]
nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
d = os.path.join(H, f"k_{name}")
os.makedirs(d, exist_ok=True)
json.dump(nb, open(os.path.join(d, f"{name}.ipynb"), "w"), ensure_ascii=False, indent=1)
meta = {"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python",
        "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
        "dataset_sources": [f"{user}/thesis-score", KIT, H0KIT] + DS_THEM, "competition_sources": [], "kernel_sources": []}
json.dump(meta, open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
print("đã dựng", d, "·", LUOT, "· trần", CAT_H, "h · SPLIT", SPLIT, "· N", N or "đủ", "· gen_h0 md5", MD5_GEN)
