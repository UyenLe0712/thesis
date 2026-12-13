"""Dựng notebook Kaggle CHẤM NỐT cho cổng H0 (12/12/2026): lượt sinh đủ câu nhưng chấm UGround bị cắt ở trần giờ.

Không sinh câu, không hoà S1. Đọc từ một dataset các tệp của từng lượt `r`:
  pred_{r}_test.jsonl (đủ 4.463 câu) · score_{r}_test_raw.jsonl (tệp thô dở) · score_{r}_test_raw.jsonl.chua_lai.json
Các bước: môi trường như make_h0 → kiểm bộ chấm 10/10 (GPU 1) → mỗi lượt chia phần CHƯA chấm làm hai nửa xen kẽ,
mỗi nửa chấm trên một GPU (score_run.py với tệp dự đoán con + --n đúng số câu, tệp thô riêng) → gộp tệp thô dở + hai nửa
thành tệp thô đủ → score_run.py trên tệp dự đoán đủ (chỉ gộp số, không nạp bộ trỏ) → tai_dung_cham kiem (40 bước chừa).

python _bundles/h0/make_cham_not.py <user> <kernel> <dataset_tep> <r> [...]
  biến môi trường: CAT_H (trần giờ, mặc định 6) · KIT (mặc định <user>/sft-colab-kit)
ví dụ:
  CAT_H=3 python _bundles/h0/make_cham_not.py trangphuongngoc h0-t2-cn trangphuongngoc/h0-cham-not s1_rong
"""
import json, sys, os

user, name, ds, *LUOT = sys.argv[1:]
assert LUOT
CAT_H = float(os.environ.get("CAT_H", 6))
KIT = os.environ.get("KIT", f"{user}/sft-colab-kit")
H = os.path.dirname(os.path.abspath(__file__))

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
CAT, LUOT = 3600 * {CAT_H}, {LUOT!r}
KIT = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/gen_test_grpo.py", recursive=True)
       if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "adapter_s1_seed101"))]
assert len(KIT) == 1, f"DUNG: can dung mot kit, thay {{KIT}}"
KIT = KIT[0]
assert md5(f"{{KIT}}/tai_dung_cham.py") == "574c56551510e031002a124a83aea6e0", "DUNG: tai_dung_cham.py lech"
S1P = f"{{KIT}}/preds_s1_seed101.jsonl"
assert sum(1 for _ in open(S1P)) == 6958
shutil.copyfile(f"{{KIT}}/tai_dung_cham.py", f"{{W}}/tai_dung_cham.py")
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
# tệp của từng lượt: chép vào W đúng tên make_h0 dùng
for r in LUOT:
    for ten in (f"pred_{{r}}_test.jsonl", f"score_{{r}}_test_raw.jsonl", f"score_{{r}}_test_raw.jsonl.chua_lai.json"):
        c_ = [p for p in glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True) if "/notebooks/" not in p]
        assert len(c_) == 1, f"DUNG: {{ten}} thay {{c_}}"
        shutil.copyfile(c_[0], f"{{W}}/{{ten}}")
    P = [json.loads(l) for l in open(f"{{W}}/pred_{{r}}_test.jsonl")]
    assert len(P) == 4463, f"DUNG: {{r}} pred {{len(P)}}"
    print(r, "· pred", len(P), "· tho do", sum(1 for _ in open(f"{{W}}/score_{{r}}_test_raw.jsonl")), flush=True)
print("KIT", KIT, "· TA", TA, "·", len(NGUON), "tep tho nguon", flush=True)
'''
C3 = '''ENV = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1", "PYTORCH_ALLOC_CONF": "expandable_segments:True"}
HET = threading.Event()
def chay(cmd, log, cwd, gpu):
    t0 = time.time()
    with open(log, "a") as f:
        q = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env={**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)})
        while q.poll() is None:
            time.sleep(120)
            L = [l.strip() for l in open(log, errors="ignore") if l.strip()]
            print(f"{(time.time()-T_NB)/3600:5.2f} h · gpu{gpu} · {os.path.basename(log)} · {L[-1][:110] if L else 'chua co dong'}", flush=True)
            if time.time() - T_NB > CAT:
                print("⛔ het gio, dung de Output kip luu", flush=True); HET.set(); q.terminate(); q.wait(); return None
    print(f"--- {os.path.basename(log)} · ma thoat {q.returncode} · {(time.time()-t0)/3600:.2f} h", flush=True)
    if q.returncode != 0:
        print(open(log, errors="ignore").read()[-2500:], flush=True)
    return q.returncode
# kiểm bộ chấm: 10 bước S1 phải trùng toạ độ tệp thô S1 cũ
S1R = {(x["episode_id"], x["step_id"]): x for x in map(json.loads, open(f"{KIT}/raw_s1.jsonl"))}
ST = f"{W}/kiem_cham.json"; STR = ST.replace(".json", "_raw.jsonl")
if os.path.exists(STR): os.remove(STR)
assert chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", S1P, "--out", ST, "--n", "10"], f"{W}/kiem_cham.log", WS, 1) == 0, "DUNG: bo cham loi"
X = [json.loads(l) for l in open(STR)]
trung = sum(x.get("pred_xy") == S1R[(x["episode_id"], x["step_id"])].get("pred_xy") for x in X)
print(f"[kiem bo cham] {trung}/{len(X)} buoc trung toa do tep tho S1", flush=True)
assert len(X) >= 5 and trung >= len(X) - 1, "DUNG: bo cham khong tai lap ban cu"
'''
C4 = '''def doc_tho(p):
    R = []
    for l in open(p, encoding="utf-8"):
        try: R.append(json.loads(l))
        except Exception: pass   # dòng ghi dở lúc bị cắt
    return R
Q, NUA = queue.Queue(), {}
for r in LUOT:
    P = [json.loads(l) for l in open(f"{W}/pred_{r}_test.jsonl")]
    da = {(x["episode_id"], x["step_id"]) for x in doc_tho(f"{W}/score_{r}_test_raw.jsonl")}
    con = [p for p in P if (p["episode_id"], p["step_id"]) not in da]
    for g in (0, 1):
        sub = con[g::2]
        NUA[(r, g)] = len(sub)
        with open(f"{W}/pred_{r}_h{g}.jsonl", "w") as f:
            for p in sub: f.write(json.dumps(p, ensure_ascii=False) + "\\n")
        if sub: Q.put((r, g))
    print(f"{r}: da cham {len(da)} · con {len(con)} · nua {NUA[(r, 0)]} + {NUA[(r, 1)]}", flush=True)
KQ = {}
def tho(gpu):
    while not HET.is_set():
        try: r, g = Q.get_nowait()
        except queue.Empty: return
        rc = chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground",
                   "--preds", f"{W}/pred_{r}_h{g}.jsonl", "--out", f"{W}/score_{r}_h{g}.json", "--n", str(NUA[(r, g)])],
                  f"{W}/cham_{r}_h{g}.log", WS, gpu)
        KQ[(r, g)] = rc
TH = [threading.Thread(target=tho, args=(g,)) for g in (0, 1)]
for t in TH: t.start(); time.sleep(30)
for t in TH: t.join()
print("nua:", KQ, flush=True)
TOM = {}
for r in LUOT:
    RAW = f"{W}/score_{r}_test_raw.jsonl"
    if any(KQ.get((r, g)) != 0 for g in (0, 1) if NUA[(r, g)]):
        TOM[r] = "cham dung"; continue
    G = {}
    for x in doc_tho(RAW): G[(x["episode_id"], x["step_id"])] = x
    for g in (0, 1):
        if not NUA[(r, g)]: continue
        H = doc_tho(f"{W}/score_{r}_h{g}_raw.jsonl")
        assert len(H) == NUA[(r, g)], f"{r} h{g}: {len(H)} buoc, can {NUA[(r, g)]}"
        for x in H:
            k = (x["episode_id"], x["step_id"]); assert k not in G, f"{r}: trung buoc {k}"
            G[k] = x
    assert len(G) == 4463, f"{r}: gop {len(G)} buoc"
    shutil.copyfile(RAW, RAW + ".do")   # giữ bản dở để đối chiếu
    with open(RAW, "w", encoding="utf-8") as f:
        for k in sorted(G): f.write(json.dumps(G[k], ensure_ascii=False) + "\\n")
    # gộp số: tệp thô đủ ⇒ score_run không nạp bộ trỏ, kiểm luôn câu trong tệp thô khớp tệp dự đoán
    rc = subprocess.run(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground",
                         "--preds", f"{W}/pred_{r}_test.jsonl", "--out", f"{W}/score_{r}_test.json"],
                        cwd=WS, capture_output=True, text=True, env={**ENV, "CUDA_VISIBLE_DEVICES": "0"})
    print(r, rc.stdout[-700:], rc.stderr[-400:], flush=True); assert rc.returncode == 0, f"{r}: gop so loi"
    assert "chỉ gộp lại số" in rc.stdout, f"{r}: score_run lai nap bo tro, tep tho chua du"
    rr = subprocess.run(["python", "tai_dung_cham.py", "kiem", "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(r, rr.stdout[-400:], rr.stderr[-400:], flush=True); assert rr.returncode == 0, "bo cham khong tai lap"
    R = doc_tho(RAW)
    TOM[r] = f"{len(R)} buoc · exec {sum(int(x.get('executable', 0)) for x in R)}"
print("===== KET QUA", TOM, flush=True)
shutil.rmtree(f"{W}/thesis", ignore_errors=True)
fs = [f for f in glob.glob(f"{W}/*") if os.path.isfile(f) and not f.endswith(".zip")]
with zipfile.ZipFile(f"{W}/ket_qua_cham_not.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.write(f, os.path.basename(f))
print("da zip", len(fs), "tep", flush=True)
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
        "dataset_sources": [f"{user}/thesis-score", KIT, ds], "competition_sources": [], "kernel_sources": []}
json.dump(meta, open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
print("đã dựng", d, "·", LUOT, "· trần", CAT_H, "h · dataset", ds)
