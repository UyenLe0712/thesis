# -*- coding: utf-8 -*-
"""Dựng dataset + notebook Kaggle cho cổng L1 (report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md).

    PYTHONIOENCODING=utf-8 ~/.venvs/thesis/bin/python harness/l1_dung.py
    python3 _bundles/l1_loc/make_k.py trangphngngc
    kg trang datasets create -p _bundles/l1_loc/ds --dir-mode zip
    kg trang kernels push -p _bundles/l1_loc/k_l1-loc --accelerator NvidiaTeslaT4

Notebook (2 × T4), dataset: l1-loc (mã + l1_buoc.jsonl) · fgrb-p1-bundle (ảnh, OCR, adapter S1) · corenlp-360-jars (SPICE).
  Ô 0  cài (Java 8, transformers 5.20.2, peft 0.21.2, trl 0.29.1, pycocoevalcap); tải Qwen2.5-VL-3B ở nền.
  Ô 1  md5, chép mã, jar SPICE, tự kiểm SPICE, hoà S1 (fp16, /tmp).
  Ô 2  S1 sinh greedy + 8 mẫu cho 1.000 câu nhắc ck500 (2 GPU) → SPICE/CIDEr-D/cổng loại (CPU) → người nghe (2 GPU) → chọn đích.
  Ô 3  SFT ba nhánh (GPU0: nghe rồi cider · GPU1: spice), lưu mỗi 25 bước, nối tiếp được.
  Ô 4  dọn điểm lưu trung gian của nhánh đã xong, zip kết quả nhỏ.
"""
import hashlib, json, os, sys

user = sys.argv[1] if len(sys.argv) > 1 else "trangphngngc"
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DS = f"{R}/_bundles/l1_loc/ds"
name = "l1-loc-sft"
K = f"{R}/_bundles/l1_loc/k_{name}"
os.makedirs(K, exist_ok=True)
CAT_H = 11.3
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
M = json.load(open(f"{DS}/md5.json"))
for f, h in M.items():
    assert md5(f"{DS}/{f}") == h, f"DUNG: {f} lech md5.json — chạy lại harness/l1_dung.py"
json.dump({"title": "l1-loc", "id": f"{user}/l1-loc", "licenses": [{"name": "other"}], "isPrivate": True},
          open(f"{DS}/dataset-metadata.json", "w"), indent=1)

c0 = '''# Ô 0 — cài đặt + tải Qwen2.5-VL-3B ở nền
import subprocess, sys, os, time, glob, json, shutil, hashlib, threading, zipfile, re, ast
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh("apt-get -qq update && apt-get -qq install -y openjdk-8-jre-headless")
sh("update-alternatives --set java /usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java")
sh("java -version")
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate pycocoevalcap sacrebleu 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
import transformers, peft, trl, torch
print(transformers.__version__, peft.__version__, trl.__version__, torch.__version__, torch.cuda.device_count(), flush=True)
assert (transformers.__version__, peft.__version__, trl.__version__) == ("5.20.2", "0.21.2", "0.29.1"), "DUNG: lech phien ban"
assert torch.cuda.device_count() == 2, "DUNG: can 2 GPU T4"
ENV_Q = {"TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1"}
TAI = subprocess.Popen([sys.executable, "-c", "from huggingface_hub import snapshot_download as s; print(s('Qwen/Qwen2.5-VL-3B-Instruct'))"],
                       stdout=open("/tmp/tai_qwen.log", "w"), stderr=subprocess.STDOUT, env={**os.environ, **ENV_Q})
print(f"Ô 0 xong · {(time.time()-T_NB)/60:.1f} phút", flush=True)
'''

c1 = f'''# Ô 1 — md5, chép mã, jar SPICE, tự kiểm SPICE, hoà S1
W = "/kaggle/working"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/l1_buoc.jsonl", recursive=True)]
assert len(D) == 1, D; D = D[0]
M = {M!r}
for f, h in M.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
BUNDLE = next(r for r, d, f in os.walk("/kaggle/input") if "adapter_s1_seed101" in d and "images" in d and "p1_train_rows.jsonl" in f)
import importlib.util
SPL = list(importlib.util.find_spec("pycocoevalcap").submodule_search_locations)[0] + "/spice/lib"
for j, sz in {{"stanford-corenlp-3.6.0.jar": 7270741, "stanford-corenlp-3.6.0-models.jar": 378116526}}.items():
    src = glob.glob(f"/kaggle/input/**/{{j}}", recursive=True); assert src, f"DUNG: thieu {{j}}"
    shutil.copyfile(src[0], f"{{SPL}}/{{j}}"); assert os.path.getsize(f"{{SPL}}/{{j}}") == sz
ENV = {{**os.environ, **ENV_Q, "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}}
def py(*a, gpu=""):
    r = subprocess.run([sys.executable, "-u", *a], cwd=W, capture_output=True, text=True, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)}})
    print((r.stdout + r.stderr)[-3000:], flush=True); return r.returncode
assert py("-c", "import grpo_spice as GS; x = GS.spice_batch(['Click on the search bar', 'Open the Clock app'], "
          "['Click on the search bar', 'Click on the Settings icon']); print('SPICE thu', x); assert x[0] > 0.99 and x[1] < 0.5") == 0, "DUNG: SPICE"
# tự kiểm CPU bước chọn đích + bọc SFT bằng dữ liệu giả (luật chọn đúng trên ca dựng tay)
import random
TG = f"{{W}}/thu_chon"; os.makedirs(TG, exist_ok=True)
B1 = [json.loads(l) for l in open(f"{{W}}/l1_buoc.jsonl")]
rd = random.Random(0)
with open(f"{{TG}}/diem.jsonl", "w") as f1, open(f"{{TG}}/nghe_s0.jsonl", "w") as f2:
    for b in B1:
        uv = [{{"k": k, "s": f"cau {{k}} {{b['key']}}", "spice": rd.random(), "cider": rd.random(), "act_ok": k != 3}} for k in range(9)]
        f1.write(json.dumps({{"key": b["key"], "action_type": b["action_type"], "gold": b["gold"], "ung_vien": uv}}) + "\\n")
        if b["action_type"] == "click":
            for c in sorted([c for c in uv if c["act_ok"]], key=lambda c: (-c["spice"], c["k"])):
                t = c["k"] in (5, 7)
                f2.write(json.dumps({{"key": b["key"], "k": c["k"], "s": c["s"], "trung": t}}) + "\\n")
                if t: break
assert py("l1_chon.py", "chon", "--data", W, "--diem", f"{{TG}}/diem.jsonl", "--nghe", f"{{TG}}/nghe_s0.jsonl", "--out", TG) == 0, "DUNG: thu chon"
DG = {{d["key"]: d for d in (json.loads(l) for l in open(f"{{TG}}/diem.jsonl"))}}
for l in open(f"{{TG}}/dich_nghe.jsonl"):
    o = json.loads(l); uv = DG[o["key"]]["ung_vien"]
    if o["action_type"] == "click":
        ok = [c for c in uv if c["act_ok"] and c["k"] in (5, 7)]
        assert o["k"] == max(ok, key=lambda c: (c["spice"], -c["k"]))["k"], "DUNG: luat nghe sai"
    else:
        assert o["k"] == max((c for c in uv if c["act_ok"]), key=lambda c: (c["spice"], -c["k"]))["k"], "DUNG: luat khong cham sai"
for l in open(f"{{TG}}/dich_cider.jsonl"):
    o = json.loads(l); uv = DG[o["key"]]["ung_vien"]
    assert o["k"] == max((c for c in uv if c["act_ok"]), key=lambda c: (c["cider"], -c["k"]))["k"], "DUNG: luat cider sai"
assert py("l1_sft.py", "--dich", f"{{TG}}/dich_nghe.jsonl", "--chi-dem", "--train", "--bundle", BUNDLE, "--out", f"{{TG}}/sft") == 0, "DUNG: thu l1_sft"
print("✅ tự kiểm chọn đích + bọc SFT", flush=True)
while TAI.poll() is None: time.sleep(15)
print(open("/tmp/tai_qwen.log").read()[-200:], flush=True); assert TAI.returncode == 0, "DUNG: tai Qwen loi"
MERGED = "/tmp/s1_merged"
assert py("grpo_spice.py", "--merge", "--bundle", BUNDLE, "--merged", MERGED, gpu=0) == 0, "DUNG: hoa S1"
print(f"[dữ liệu] {{D}} · BUNDLE {{BUNDLE}} · {{len(M)}} tệp đúng md5 · ✅ Ô 1 xong · {{(time.time()-T_NB)/60:.1f}} phút", flush=True)
'''

c2 = f'''# Ô 2 — sinh mẫu (2 GPU) → điểm (CPU) → người nghe (2 GPU) → chọn đích
OUT = f"{{W}}/l1"; os.makedirs(OUT, exist_ok=True)
CAT = 3600 * {CAT_H}
def chay(viec_gpu, ten):
    """viec_gpu: {{gpu: [(nhãn, args), ...]}} — mỗi GPU chạy tuần tự; nhịp sống 2 phút; quá trần thì dừng gọn (nối tiếp được)."""
    RC = {{}}
    def mot(g, ds):
        for nhan, args in ds:
            q = subprocess.Popen([sys.executable, "-u", *args], cwd=W, stdout=open(f"{{OUT}}/{{nhan}}.log", "a"), stderr=subprocess.STDOUT,
                                 env={{**ENV, "CUDA_VISIBLE_DEVICES": str(g)}}, start_new_session=True)
            while q.poll() is None:
                time.sleep(30)
                if time.time() - T_NB > CAT:
                    q.terminate(); q.wait(); RC[nhan] = "het gio"; return
            RC[nhan] = q.returncode
            if q.returncode != 0: return
    TH = [threading.Thread(target=mot, args=(g, ds)) for g, ds in viec_gpu.items()]
    [t.start() for t in TH]
    while any(t.is_alive() for t in TH):
        time.sleep(120)
        m = subprocess.run("free -g | awk '/Mem/{{print $3\\"/\\"$2\\" GB RAM\\"}}'; nvidia-smi --query-gpu=memory.used --format=csv,noheader | tr '\\\\n' ' '",
                           shell=True, capture_output=True, text=True).stdout.strip()
        print(f"{{(time.time()-T_NB)/3600:5.2f}} h · {{m}}", flush=True)
        for g, ds in viec_gpu.items():
            for nhan, _ in ds:
                p = f"{{OUT}}/{{nhan}}.log"
                if os.path.exists(p) and time.time() - os.path.getmtime(p) < 900:
                    L = [l.strip() for l in open(p, errors="ignore") if l.strip()]
                    if L: print(f"    {{nhan}} · {{L[-1][:160]}}", flush=True)
    print(f"[{{ten}}] mã thoát", RC, flush=True)
    for nhan, rc in RC.items():
        if rc != 0: print(open(f"{{OUT}}/{{nhan}}.log", errors="ignore").read()[-3000:], flush=True)
    assert all(rc == 0 for rc in RC.values()), f"DUNG: {{ten}} loi"
KEYS = f"{{W}}/prompt_keys_ck500.json"
chay({{g: [(f"mau_s{{g}}", ["l1_mau.py", "--bundle", BUNDLE, "--keys", KEYS, "--out", f"{{OUT}}/mau_s{{g}}.jsonl", "--shard", f"{{g}}/2"])]
      for g in (0, 1)}}, "sinh mẫu")
assert sum(1 for p in glob.glob(f"{{OUT}}/mau_s*.jsonl") for _ in open(p)) == 1000, "DUNG: thieu mau"
assert py("l1_chon.py", "diem", "--data", W, "--bundle", BUNDLE, "--mau", f"{{OUT}}/mau_s*.jsonl", "--out", f"{{OUT}}/diem.jsonl") == 0, "DUNG: diem"
chay({{g: [(f"nghe_s{{g}}", ["l1_chon.py", "nghe", "--data", W, "--bundle", BUNDLE, "--diem", f"{{OUT}}/diem.jsonl",
                           "--out", f"{{OUT}}/nghe_s{{g}}.jsonl", "--shard", f"{{g}}/2"])] for g in (0, 1)}}, "người nghe")
assert py("l1_chon.py", "chon", "--data", W, "--diem", f"{{OUT}}/diem.jsonl", "--nghe", f"{{OUT}}/nghe_s*.jsonl", "--out", OUT) == 0, "DUNG: chon"
TOM = json.load(open(f"{{OUT}}/chon_tom_tat.json"))
for t in ("nghe", "spice", "cider"):
    assert TOM[t]["n"] >= 600, f"DUNG: nhanh {{t}} chi con {{TOM[t]['n']}} cau nhac"
print(f"✅ đích xong · {{(time.time()-T_NB)/3600:.2f}} h · nghe {{TOM['nghe']['n']}} · spice {{TOM['spice']['n']}} · cider {{TOM['cider']['n']}}", flush=True)
'''

c3 = '''# Ô 3 — SFT ba nhánh: GPU0 nghe → cider · GPU1 spice (đúng công thức SFT tiếp, đích = câu đã chọn)
def sft(t):
    o = f"{W}/sft_{t}"; os.makedirs(o, exist_ok=True)
    return (f"sft_{t}", ["l1_sft.py", "--dich", f"{OUT}/dich_{t}.jsonl", "--train", "--no-q4", "--bundle", BUNDLE,
                         "--merged", MERGED, "--out", o, "--resume", "auto", "--seed", "101"])
chay({0: [sft("nghe"), sft("cider")], 1: [sft("spice")]}, "SFT")
for t in ("nghe", "spice", "cider"):
    L = open(f"{OUT}/sft_{t}.log", errors="ignore").read()
    print(t, [l for l in L.splitlines() if l.startswith(("[L1]", "[xong]", "[kiểm nhãn]", "[LoRA mới]"))], flush=True)
    assert os.path.exists(f"{W}/sft_{t}/final/adapter_model.safetensors"), f"DUNG: thieu adapter {t}"
    print(t, "md5 final", md5(f"{W}/sft_{t}/final/adapter_model.safetensors"), flush=True)
'''

c4 = '''# Ô 4 — dọn điểm lưu trung gian (đã có final), zip phần nhỏ
for t in ("nghe", "spice", "cider"):
    if os.path.exists(f"{W}/sft_{t}/final/adapter_model.safetensors"):
        for p in glob.glob(f"{W}/sft_{t}/checkpoint-*"): shutil.rmtree(p, ignore_errors=True)
shutil.rmtree(MERGED, ignore_errors=True)
with zipfile.ZipFile(f"{W}/l1_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{OUT}/*"):
        z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/l1_out.zip") // 1024, "KB", f"· tổng {(time.time()-T_NB)/3600:.2f} h", flush=True)
'''
cells = (c0, c1, c2, c3, c4)
for i, c in enumerate(cells):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)}
                for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/{name}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [f"{user}/l1-loc", f"{user}/fgrb-p1-bundle", f"{user}/corenlp-360-jars"],
           "competition_sources": [], "kernel_sources": []},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", K, "· tài khoản", user, "· trần", CAT_H, "h")
