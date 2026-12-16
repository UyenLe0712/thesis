# -*- coding: utf-8 -*-
"""Notebook Kaggle cho H2-A (report/ACTION_H2A_SOAN_TU_CAP_MAN_13_12_2026.md).
  python3 _bundles/h2a/make_h2a.py <username> mot                      → k_h2a-mot: train nhánh một màn + sinh + chấm trên tập kiểm
  python3 _bundles/h2a/make_h2a.py <username> noi <thư mục điểm lưu> <dataset>  → k_h2a-mot-2: nối tiếp nhánh một màn từ điểm lưu (14/12, lượt đầu dừng ở bước 333)
  python3 _bundles/h2a/make_h2a.py <username> hai <md5 adapter h2> [nguồn kernel/dataset]  → k_h2a-hai: nhánh hai màn + màn sau lấy nhầm
Dataset cần: thesis-score, sft-colab-kit (đã có), h2a-kit (mã + cap.jsonl + ảnh màn trước của cặp dạy + ảnh bước không chạm của tập kiểm)."""
import hashlib, json, os, shutil, sys

user, kieu = sys.argv[1:3]
assert kieu in ("mot", "noi", "hai")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = os.path.dirname(os.path.abspath(__file__)); DS = f"{H}/ds_kit"; name = "h2a-mot-2" if kieu == "noi" else f"h2a-{kieu}"; K = f"{H}/k_{name}"
os.makedirs(K, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
MA = ("h2_ghi_lai.py", "h2a_man.py", "grpo_spice.py", "build_branch_data.py")
M = {f: md5(f"{DS}/{f}") for f in MA}
for f in MA: assert f == "h2a_man.py" or M[f] == md5(f"{R}/harness/{f}"), f"{f}: bản trong gói lệch harness/"
MAN = open(f"{R}/harness/h2a_man.py", encoding="utf-8").read()   # bản có vá loss vô hạn, nhúng thẳng vào notebook (gói ảnh 1,9 GB giữ nguyên)
MC = {f: md5(f"{DS}/cham/{f}") for f in ("score_run.py", "metric_exec.py")}   # thesis-score trên trang2 giữ bản cũ, không có --recs-file
for f in MC: assert MC[f] == md5(f"{R}/harness/{f}"), f
CAP = md5(f"{DS}/cap.jsonl"); N_NT = len([f for f in os.listdir(f"{DS}/nontap") if f.endswith(".png")])
N_A = len([f for f in os.listdir(f"{DS}/images") if f.endswith("_a.png")]); assert N_A == 4000 and sum(1 for _ in open(f"{DS}/cap.jsonl")) == 4000
MH = sys.argv[3] if kieu == "hai" else ""
NG = sys.argv[4:] if kieu in ("hai", "noi") else []
MCK = {f: md5(f"{sys.argv[3]}/{f}") for f in ("adapter_model.safetensors", "state.pt")} if kieu == "noi" else {}
CAT_H = 9.0 if kieu == "hai" else 11.3

c0 = r'''import subprocess, sys, os, time, glob, json, shutil, hashlib, threading, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate bitsandbytes 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
import transformers, peft, torch
print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), flush=True)
assert (transformers.__version__, peft.__version__) == ("5.20.2", "0.21.2"), "DUNG: lech phien ban"
assert torch.cuda.device_count() == 2, "DUNG: can 2 GPU T4"
'''
c1 = r'''W = "/kaggle/working"; CAT = 3600 * @CAT@; TMP = "/tmp/h2a"; os.makedirs(TMP, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def mot(ten):
    L = sorted({p for p in glob.glob(f"/kaggle/input/**/{ten}", recursive=True) if "/notebooks/" not in p})
    assert len(L) == 1, (ten, L); return os.path.dirname(L[0])
D = mot("h2a_man.py")
for f, h in @M@.items():
    assert md5(f"{D}/{f}") == h, f"DUNG: {f} lech ban may nha"
    shutil.copy(f"{D}/{f}", f"{W}/{f}")
open(f"{W}/h2a_man.py", "w", encoding="utf-8").write(@MAN@)
assert md5(f"{W}/h2a_man.py") == "@MMAN@", "DUNG: h2a_man.py nhung bi lech"; print("h2a_man.py", "@MMAN@", flush=True)
assert md5(f"{D}/cap.jsonl") == "@CAP@", "DUNG: cap.jsonl lech"
def thu_muc(mau, n):
    L = [d for d in {os.path.dirname(p) for p in glob.glob(f"/kaggle/input/**/{mau}", recursive=True)} if len(glob.glob(f"{d}/{mau}")) == n]
    assert len(L) == 1, (mau, n, L); return L[0]
NTAP = thu_muc("ep*_[ab].png", @N_NT@); print("ảnh bước không chạm", NTAP, flush=True)
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True) if "/notebooks/" not in p and os.path.isdir(f"{os.path.dirname(p)}/adapter_s1_seed101")]
assert len(KIT) == 1, KIT; KIT = KIT[0]; S1 = f"{KIT}/adapter_s1_seed101"
assert md5(f"{S1}/adapter_model.safetensors") == "0c60a4418d54eaf27bf1d27b895538b7", "DUNG: adapter S1 lech"
assert md5(f"{KIT}/tai_dung_cham.py") == "574c56551510e031002a124a83aea6e0"; shutil.copy(f"{KIT}/tai_dung_cham.py", W)
NGUON = sorted(glob.glob(f"{KIT}/raw_*.jsonl")); assert len(NGUON) == 8, NGUON
TA = [os.path.dirname(t) for t in glob.glob("/kaggle/input/**/test_ac/test.jsonl", recursive=True) if os.path.exists(f"{os.path.dirname(t)}/ocr.jsonl")]
assert len(TA) == 1, TA; TA = TA[0]
assert md5(f"{TA}/test.jsonl") == "da58299ee551a926a21cbecb5232bf78" and len(glob.glob(f"{TA}/images/*.png")) >= 4463, "DUNG: tap kiem lech"
WS = f"{W}/pk/thesis"; shutil.copytree(f"{os.path.dirname(os.path.dirname(TA))}", f"{WS}/harness", dirs_exist_ok=True, ignore=shutil.ignore_patterns("images"))
for f, h in @MC@.items():
    assert md5(f"{D}/cham/{f}") == h, f"DUNG: {f} lech"; shutil.copy(f"{D}/cham/{f}", f"{WS}/harness/{f}")
VD = f"{W}/data"; LOG = f"{W}/log"; SC = f"{W}/score"
for d in (VD, LOG, SC): os.makedirs(d, exist_ok=True)
if not os.path.lexists(f"{VD}/images"): os.symlink(f"{TA}/images", f"{VD}/images")
T = {(r["episode_id"], r["step_id"]): r for r in map(json.loads, open(f"{TA}/test.jsonl"))}
CAP = [k for k in sorted(T) if (k[0], k[1] + 1) in T]
CH = [k for k in CAP if T[k]["action"].get("action_type") in ("click", "long_press") and "x" in T[k]["action"]]
assert (len(T), len(CAP), len(CH)) == (6958, 5318, 3356), (len(T), len(CAP), len(CH))
import random
LAT = sorted(random.Random(101).sample(CH, 1000))
def chia(L, ten):   # chia theo tác vụ đúng như h2a_man.sinh
    E = sorted({k[0] for k in L})
    for g in (0, 1):
        S = set(E[g::2])
        with open(f"{VD}/{ten}_{g}.jsonl", "w") as f:
            for k in L:
                if k[0] in S: f.write(json.dumps(T[k], ensure_ascii=False) + "\n")
chia(CH, "cham"); chia(LAT, "lat")
sys.path.insert(0, f"{WS}/harness")
import a11y_inventory as A11Y
names = set(A11Y._zip().namelist()); n_cay = sum(A11Y.key_for(f"episode_{e}_screenshot_{s}.png") in names for e, s in CH)
print("bước chạm có cây trợ năng", n_cay, "/", len(CH), flush=True); assert n_cay == @CAY@, "DUNG: cay tro nang lech may nha"
dem = lambda p: sum(1 for _ in open(p))
print({f: dem(f"{VD}/{f}.jsonl") for f in ("cham_0", "cham_1", "lat_0", "lat_1")}, flush=True)
ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1",
       "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
def cuoi(nhan, n=1):
    p = f"{LOG}/{nhan}.log"; L = [l.rstrip() for l in open(p, errors="ignore") if l.strip()] if os.path.exists(p) else []
    return L[-n:]
def chay(viec, ten):
    """viec: {gpu: [(nhãn, tham số python, thư mục, biến môi trường), ...]}; hai GPU song song, trong một GPU tuần tự; một việc lỗi thì dừng cả hai."""
    RC, HONG, DANG = {}, threading.Event(), {}
    def lam(g, ds):
        for nhan, args, cwd, them in ds:
            if HONG.is_set(): return
            q = subprocess.Popen([sys.executable, "-u", *args], cwd=cwd, stdout=open(f"{LOG}/{nhan}.log", "a"), stderr=subprocess.STDOUT,
                                 env={**ENV, "CUDA_VISIBLE_DEVICES": str(g), **them}, start_new_session=True)
            DANG[g] = nhan
            while q.poll() is None:
                time.sleep(5)
                if HONG.is_set() or time.time() - T_NB > CAT:
                    q.terminate(); q.wait(); RC[nhan] = "bi dung"; HONG.set(); return
            RC[nhan] = q.returncode
            if q.returncode != 0: HONG.set(); return
    TH = [threading.Thread(target=lam, args=(g, ds)) for g, ds in viec.items()]
    [t.start() for t in TH]; t0 = time.time()
    while any(t.is_alive() for t in TH):
        time.sleep(5)
        if time.time() - t0 > 120:
            t0 = time.time()
            for g, nhan in sorted(DANG.items()): print(f"{(time.time()-T_NB)/3600:5.2f} h · GPU{g} {nhan} · {' '.join(cuoi(nhan))[:170]}", flush=True)
    print(f"[{ten}] mã thoát {RC} · {(time.time()-T_NB)/3600:.2f} h", flush=True)
    for nhan, rc in RC.items():
        if rc != 0: print(f"--- {nhan}", "\n".join(cuoi(nhan, 40))[-4000:], flush=True)
    tot = all(rc == 0 for rc in RC.values()) and len(RC) == sum(map(len, viec.values()))
    if not tot: goi()      # vẫn gói phần đã có để lượt sau nối tiếp
    assert tot, f"DUNG: {ten}"
def goi():
    with zipfile.ZipFile(f"{W}/@TEN@_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in glob.glob(f"{W}/*.jsonl") + glob.glob(f"{LOG}/*") + glob.glob(f"{SC}/*") + glob.glob(f"{W}/mot/final/*"): z.write(p, os.path.relpath(p, W))
S1M, MAY = f"{TMP}/s1_merged", f"{W}/h2a_man.py"
chay({0: [("hoa", ["grpo_spice.py", "--merge", "--bundle", KIT, "--adapter", S1, "--merged", S1M], W, {})],
      1: [("tai", ["-c", "from huggingface_hub import snapshot_download as s; print(s('osunlp/UGround-V1-2B'))"], W, {})]}, "hoà S1 + tải UGround")
DL = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--anh", TA, "--nontap", NTAP, "--merged", S1M]
def sinh(che_do, loai, adapter, g, out, n=0, lat=0):
    return [MAY, "sinh", "--che-do", che_do, "--loai", loai, "--adapter", adapter, *DL, "--out", out, "--shard", f"{g}/2", "--n", str(n), "--lat", str(lat)]
def cham(preds, out, recs, n=0):
    return ["harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", preds, "--data-root", VD, "--recs-file", recs, "--out", out] + (["--n", str(n)] if n else [])
def ca_nhanh(nh, adapter, lat=0, khong=True):
    """Một nhánh, mỗi GPU một nửa số tác vụ: sinh bước chạm → dùng lại điểm của câu trùng → chấm → kiểm lại 40 câu dùng lại → sinh bước không chạm."""
    V, ten = {}, "lat" if lat else "cham"
    for g in (0, 1):
        P, S = f"{W}/pred_{nh}_cham_{g}.jsonl", f"{SC}/score_{nh}_{g}"
        V[g] = [(f"sinh_{nh}_{g}", sinh(nh, "cham", adapter, g, P, lat=lat), W, {}),
                (f"gieo_{nh}_{g}", ["tai_dung_cham.py", "gieo", "--preds", P, "--raw", f"{S}_raw.jsonl", "--nguon", *NGUON], W, {}),
                (f"cham_{nh}_{g}", cham(P, f"{S}.json", f"{ten}_{g}.jsonl"), WS, {}),
                (f"kiem_{nh}_{g}", ["tai_dung_cham.py", "kiem", "--raw", f"{S}_raw.jsonl", "--nguon", *NGUON], W, {})]
        if khong: V[g].append((f"khong_{nh}_{g}", sinh(nh, "khong", adapter, g, f"{W}/pred_{nh}_khong_{g}.jsonl"), W, {}))
    chay(V, f"nhánh {nh}")
    for g in (0, 1): print(cuoi(f"gieo_{nh}_{g}"), cuoi(f"kiem_{nh}_{g}"), flush=True)
    X = [json.loads(l) for g in (0, 1) for l in open(f"{SC}/score_{nh}_{g}_raw.jsonl")]
    assert len(X) == (lat or 3356), f"{nh}: {len(X)} bước đã chấm"
    if khong: assert sum(dem(f"{W}/pred_{nh}_khong_{g}.jsonl") for g in (0, 1)) == 1962
    print(f"== {nh}: {len(X)} bước · exec {100*sum(int(x.get('executable', 0)) for x in X)/len(X):.2f}", flush=True); goi()
def thu(nh, adapter):
    """Thử trọn đường trên vài bước trước khi tốn giờ."""
    chay({g: [(f"thu_sinh_{nh}_{g}", sinh(nh, "cham", adapter, g, f"{TMP}/p_{nh}_{g}.jsonl", n=4), W, {}),
              (f"thu_khong_{nh}_{g}", sinh(nh, "khong", adapter, g, f"{TMP}/pk_{nh}_{g}.jsonl", n=3), W, {}),
              (f"thu_cham_{nh}_{g}", cham(f"{TMP}/p_{nh}_{g}.jsonl", f"{TMP}/s_{nh}_{g}.json", f"cham_{g}.jsonl", 3), WS, {})] for g in (0, 1)}, f"thử {nh}")
    for l in cuoi(f"thu_sinh_{nh}_0", 12): print("  ", l[:220], flush=True)
    for f in (f"{TMP}/p_{nh}_0.jsonl", f"{TMP}/pk_{nh}_1.jsonl"): print(open(f).read()[:700], flush=True)
print("✅ môi trường", f"{(time.time()-T_NB)/60:.1f} phút", flush=True)
'''
c_mot = r'''# Nhánh MỘT MÀN: thử 2 bước huấn luyện + sinh + chấm, rồi huấn luyện thật (hai GPU, mỗi bước 4 mẫu)
DL_TRAIN = f"{TMP}/cap"; os.makedirs(DL_TRAIN, exist_ok=True)
shutil.copy(f"{D}/cap.jsonl", f"{DL_TRAIN}/cap.jsonl")
AN = thu_muc("ep*_s*_a.png", 4000)
# h2_ghi_lai.train mở cả hai ảnh; nhánh này bỏ ảnh thứ hai, nên trỏ tên _b vào chính ảnh _a (không vào câu nhắc)
os.makedirs(f"{DL_TRAIN}/images", exist_ok=True)
for p in glob.glob(f"{AN}/*_a.png"):
    b = os.path.basename(p)
    for t in (b, b.replace("_a.png", "_b.png")):
        if not os.path.lexists(f"{DL_TRAIN}/images/{t}"): os.symlink(p, f"{DL_TRAIN}/images/{t}")
assert len(os.listdir(f"{DL_TRAIN}/images")) == 8000
NOI = @MCK@; CK = []
if NOI:
    CK = [os.path.dirname(q) for q in glob.glob("/kaggle/input/**/state.pt", recursive=True) if md5(q) == NOI["state.pt"]]
    assert len(CK) == 1 and md5(f"{CK[0]}/adapter_model.safetensors") == NOI["adapter_model.safetensors"], ("DUNG: diem luu", CK)
    assert torch.load(f"{CK[0]}/state.pt", map_location="cpu", weights_only=False)["step"] == 300; CK = ["--resume", CK[0]]; print("nối tiếp", CK, flush=True)
def tr(nhan, out, port, them, env={}):
    return {g: [(f"{nhan}_{g}", [MAY, "train", "--data", DL_TRAIN, "--merged", S1M, "--adapter-s1", S1, "--out", out, *them], W,
                 {"RANK": str(g), "WORLD": "2", "MASTER_PORT": str(port), "MASTER_ADDR": "127.0.0.1", **env})] for g in (0, 1)}
chay(tr("thu_train", f"{TMP}/thu_mot", 29541, ["--max-steps", "2"], {"H2A_THU_VO_HAN": "1"}), "thử huấn luyện (giả lập 2 mẫu loss vô hạn ở GPU 1)")
assert open(f"{LOG}/thu_train_1.log").read().count("[bỏ mẫu]") == 2, "DUNG: nhanh bo mau khong chay"
print("\n".join(cuoi("thu_train_0", 14)), flush=True)
thu("mot", f"{TMP}/thu_mot/final")
chay(tr("train_mot", f"{W}/mot", 29542, ["--gio", "6.0", *CK]), "huấn luyện nhánh một màn")
for l in open(f"{LOG}/train_mot_0.log", errors="ignore"):
    if l.startswith(("[", "⚠️")): print(l.rstrip()[:300], flush=True)
print("mẫu bị bỏ", [l.strip() for g in (0, 1) for l in open(f"{LOG}/train_mot_{g}.log", errors="ignore") if "[bỏ mẫu]" in l], flush=True)
shutil.rmtree(f"{W}/mot/checkpoint", ignore_errors=True); goi()
print("md5 adapter", md5(f"{W}/mot/final/adapter_model.safetensors"), flush=True)
'''
c_mot2 = r'''ca_nhanh("mot", f"{W}/mot/final")
'''
c_hai = r'''AD = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/adapter_model.safetensors", recursive=True) if md5(p) == "@MH@"]
assert AD, "DUNG: khong thay adapter cua h2-train"; AD = AD[0]; print("adapter hai màn", AD, flush=True)
thu("hai", AD); thu("nham", AD)
ca_nhanh("hai", AD)
ca_nhanh("nham", AD, lat=1000, khong=False)
'''
c_cuoi = r'''goi(); shutil.rmtree(f"{W}/pk", ignore_errors=True); shutil.rmtree(VD, ignore_errors=True)
print("✅ xong", f"{(time.time()-T_NB)/3600:.2f} h", os.listdir(W), flush=True)
'''
sys.path.insert(0, f"{R}/harness")
import a11y_inventory as A11Y
names = set(A11Y._zip().namelist()); TT = {(r["episode_id"], r["step_id"]): r for r in map(json.loads, open(f"{R}/harness/dg1_cache/test_ac/test.jsonl", encoding="utf-8"))}
CAY = sum(A11Y.key_for(f"episode_{e}_screenshot_{s}.png") in names for (e, s), r in TT.items() if (e, s + 1) in TT and r["action"].get("action_type") in ("click", "long_press") and "x" in r["action"])
print("cây trợ năng máy nhà", CAY)
T = {"@CAT@": str(CAT_H), "@M@": repr({f: h for f, h in M.items() if f != "h2a_man.py"}), "@MAN@": repr(MAN), "@MMAN@": md5(f"{R}/harness/h2a_man.py"), "@MCK@": repr(MCK), "@CAP@": CAP, "@N_NT@": str(N_NT), "@TEN@": name.replace("-", "_"), "@MH@": MH, "@MC@": repr(MC), "@CAY@": str(CAY)}
def thay(c):
    for a, b in T.items(): c = c.replace(a, b)
    return c
cells = [thay(c) for c in ((c0, c1, c_mot, c_mot2, c_cuoi) if kieu != "hai" else (c0, c1, c_hai, c_cuoi))]
for i, c in enumerate(cells): compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/{name}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook", "is_private": "true",
           "enable_gpu": "true", "enable_internet": "true", "dataset_sources": [f"{user}/thesis-score", f"{user}/sft-colab-kit", f"{user}/h2a-kit"] + [x for x in NG if not x.startswith("kernel:")],
           "competition_sources": [], "kernel_sources": [x[7:] for x in NG if x.startswith("kernel:")]}, open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", K, "· trần", CAT_H, "h ·", N_NT, "ảnh không chạm ·", M)
