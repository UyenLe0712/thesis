# -*- coding: utf-8 -*-
"""AR-SPICE giai đoạn 1 (report/ACTION_AR_SPICE_GRPO_9_12_2026.md §4.2), chép từ _bundles/sa3_grpo/make_k4.py.
Một kernel Kaggle T4×2 train hai arm song song, mỗi arm một GPU, cùng seed.
Hoà S1 → hoà SFT-cont (kiểm greedy trùng kernel 1) → GRPO `harness/ar_grpo.py` từ sft_cont_merged, 500 update, chạy tiếp được.
Giữ điểm lưu bước chia hết cho 100 + 2 điểm lưu mới nhất (để chạy tiếp).

  ARMS="AR+B,MATCH" SEED=101 CAT_H=11 python3 _bundles/ar_grpo/make_k4.py <username> <tên kernel> [kernel trước]
  biến môi trường: CAT_H (trần giờ, giai đoạn 1 dùng 11) · ARMS (mặc định "AR+B,MATCH") · SEED (mặc định 101) · DS_THEM (dataset điểm lưu phiên trước)
  kg <tk> datasets create -p _bundles/ar_grpo/ds --dir-mode zip      (chỉ lần đầu cho mỗi tài khoản)
  kg <tk> kernels push -p _bundles/ar_grpo/k_<tên kernel> --accelerator NvidiaTeslaT4
Khác bản gốc ngoài §4.2: thư mục images/adapter/sft_final và ocr.jsonl lấy từ _bundles/sa3_grpo/ds (đúng dataset lượt SA),
vì _bundles/sa3_mau/ds đã dọn ba thư mục đó (ocr.jsonl hai nơi cùng md5 f934eede…).
"""
import json, os, sys, shutil, hashlib, subprocess

user, name = sys.argv[1:3]
prev = sys.argv[3] if len(sys.argv) > 3 else None
CAT_H = float(os.environ.get("CAT_H", 7.5))
ARMS = os.environ["ARMS"].split(",")
assert ARMS == ["AR", "MATCH+B"], "2x2: chỉ được chạy AR,MATCH+B"
SEED = int(os.environ.get("SEED", 101))
DS_THEM = os.environ.get("DS_THEM", "").split()
FP16 = os.environ.get("FP16", "0") == "1"
assert 1 <= len(ARMS) <= 2
R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này
DS, K = f"{R}/_bundles/ar_grpo/ds", os.path.join(H, f"k_{name}")   # dataset G1 đã có trên trang2, chỉ kiểm lại, không chép
os.makedirs(K, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()

PY = ("ar_grpo.py", "sa3_grpo.py", "grpo_luoi.py", "grpo_spice.py", "build_branch_data.py", "sa3_reward_screen.py", "sa3_action_verify.py", "h4_spice_tuple_7_11.py")
for f in PY:
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
assert len(os.listdir(f"{DS}/images")) == 1000
assert md5(f"{DS}/train_v3.jsonl") == "e033ea809a18c0e5e3eb878305396f19"
assert md5(f"{DS}/sft_final/adapter_model.safetensors") == "113e2a3e6a0781fd5121acda99962d1b"
assert subprocess.run([sys.executable, "-B", f"{DS}/sa3_grpo.py", "--selftest"], capture_output=True).returncode == 0, "selftest sa3_grpo WSL"
assert subprocess.run([sys.executable, "-B", f"{DS}/ar_grpo.py", "--selftest"], capture_output=True).returncode == 0, "selftest ar_grpo WSL"
M = {f: md5(f"{DS}/{f}") for f in PY + ("train_v3.jsonl", "mau_0.jsonl", "ocr.jsonl")}
TAG = {a: {"MATCH": "match", "MATCH+B": "matchpb", "AR": "ar", "AR+B": "arpb"}[a] for a in ARMS}

c0 = '''import subprocess, sys, os, time, glob, json, shutil, hashlib, re, ast, statistics as st
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh("apt-get -qq update && apt-get -qq install -y openjdk-8-jre-headless")
sh("update-alternatives --set java /usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java")
sh("java -version")
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate pycocoevalcap sacrebleu -U torchao 2>&1 | tail -3")
import trl, transformers, peft, torch
import importlib.metadata as im; print("sacrebleu", im.version("sacrebleu"), "accelerate", im.version("accelerate"), flush=True)
print(trl.__version__, transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), flush=True)
assert (trl.__version__, transformers.__version__, peft.__version__) == ("0.29.1", "5.20.2", "0.21.2"), "DUNG: lech phien ban"
assert torch.cuda.device_count() == 2, "DUNG: can 2 GPU T4"
'''
c1 = f'''W = "/kaggle/working"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/ar_grpo.py", recursive=True) if "/notebooks/" not in p and os.path.isdir(os.path.join(os.path.dirname(p), "sft_final"))]
assert len(D) == 1, D; D = D[0]
for f, h in {M!r}.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f in {PY!r}:
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
if {FP16!r}:   # 15/11: card >= Ampere (L4/A100) tự chọn bf16; ép fp16 cho giống lượt SA trên T4
    _p = f"{{W}}/grpo_spice.py"; _s = open(_p, encoding="utf-8").read()
    _o = "return torch.bfloat16 if torch.cuda.get_device_capability()[0] >= 8 else torch.float16"
    assert _s.count(_o) == 1, "DUNG: khong thay dong chon dtype"
    open(_p, "w", encoding="utf-8").write(_s.replace(_o, "return torch.float16  # ép fp16 (FP16=1)"))
    print("[ép fp16] grpo_spice.py ban chep trong W", flush=True)
QW = {{'chat_template.json': 'ad60d90252ed0b0705ba14e2d0ad0fec0beac1ea955642b54059b36052d8bc96', 'config.json': '7ed3eed5be6924cc800e8a5e53fc405c1aab1aaf36bad65c33403b36c56827f5', 'generation_config.json': '533f191cc257b7de37a4fccd0a7a1706d75e1aa660f93efaa54e5a2a9f9aace9', 'merges.txt': '599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3', 'model-00001-of-00002.safetensors': '41a8895c164b4d32bae6b302f4603fcbc1797f32dafa45c7e9bcda23c6755df8', 'model-00002-of-00002.safetensors': '365531ff8752420e89dee707b79d021fb2d6e25abafe486f080555a4fe6972e4', 'model.safetensors.index.json': 'c7dd78a4c6bea60b51332f1baf37b8f8124ecab2c35395a29a29825bf2619768', 'preprocessor_config.json': 'f2058c716eef96ccaed1cc1e2d0c08306b62586d535b28d9d08e691b2fab7ca0', 'tokenizer.json': 'c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539', 'tokenizer_config.json': '4abd3520120e266da84c0864fee064d1fb10806f02225911a47253dd38dc5f56', 'vocab.json': 'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910'}}
NHO = {{'generation_config.json': '{{\\n  "bos_token_id": 151643,\\n  "pad_token_id": 151643,\\n  "do_sample": true,\\n  "eos_token_id": [\\n    151645,\\n    151643\\n  ],\\n  "repetition_penalty": 1.05,\\n  "temperature": 0.000001,\\n  "transformers_version": "4.49.0"\\n}}', 'preprocessor_config.json': '{{\\n  "min_pixels": 3136,\\n  "max_pixels": 12845056,\\n  "patch_size": 14,\\n  "temporal_patch_size": 2,\\n  "merge_size": 2,\\n  "image_mean": [\\n    0.48145466,\\n    0.4578275,\\n    0.40821073\\n  ],\\n  "image_std": [\\n    0.26862954,\\n    0.26130258,\\n    0.27577711\\n  ],\\n  "image_processor_type": "Qwen2VLImageProcessor",\\n  "processor_class": "Qwen2_5_VLProcessor"\\n}}'}}
_g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/model-00001-of-00002.safetensors", recursive=True) if "3b-instruct" in p]
assert len(_g) == 1, _g; _g = _g[0]
def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
_r = "/tmp/hf/hub/models--Qwen--Qwen2.5-VL-3B-Instruct"; _v = "66285546d2b821cf421d4f5eb2576359d3770cd3"
os.makedirs(f"{{_r}}/refs", exist_ok=True); os.makedirs(f"{{_r}}/snapshots/{{_v}}", exist_ok=True); open(f"{{_r}}/refs/main", "w").write(_v)
for f, h in QW.items():
    _d = f"{{_r}}/snapshots/{{_v}}/{{f}}"
    if f in NHO: open(_d, "w", encoding="utf-8", newline="").write(NHO[f])
    elif not os.path.lexists(_d): os.symlink(f"{{_g}}/{{f}}", _d)
    assert _sha(_d) == h, f"DUNG: Qwen {{f}} khac ban G1 dung"
os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
import importlib.util
SPL = list(importlib.util.find_spec("pycocoevalcap").submodule_search_locations)[0] + "/spice/lib"
for j, sz in {{"stanford-corenlp-3.6.0.jar": 7270741, "stanford-corenlp-3.6.0-models.jar": 378116526}}.items():
    dst = f"{{SPL}}/{{j}}"
    if os.path.exists(dst) and os.path.getsize(dst) == sz: continue
    src = [p for p in glob.glob(f"/kaggle/input/**/{{j}}", recursive=True) if os.path.getsize(p) == sz]; assert src, f"DUNG: thieu {{j}}"
    shutil.copy(src[0], dst)
def py(*a):
    r = subprocess.run(["python", *a], cwd=W, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-2500:], flush=True); return r.returncode
assert py("sa3_grpo.py", "--selftest") == 0, "DUNG: selftest sa3_grpo"
assert py("-B", "ar_grpo.py", "--selftest") == 0, "DUNG: selftest ar_grpo"
assert py("grpo_luoi.py", "--selftest-algo") == 0, "DUNG: selftest algo"
ARMS, SEED, TAG = {ARMS!r}, {SEED}, {TAG!r}
OUT = {{a: f"{{W}}/ar_{{TAG[a]}}_{{SEED}}" for a in ARMS}}
for a, o in OUT.items():
    os.makedirs(o, exist_ok=True)
    ck = [p for p in glob.glob(f"/kaggle/input/**/{{os.path.basename(o)}}/checkpoint-*", recursive=True) if os.path.isdir(p)]
    for p in ck:
        shutil.copytree(p, os.path.join(o, os.path.basename(p)), dirs_exist_ok=True)
    print(a, "→", o, "· diem luu da chep:", sorted(os.path.basename(p) for p in ck), flush=True)
    assert ck or not {bool(prev)!r}, f"DUNG: co kernel truoc ma khong thay diem luu cua {{o}}"
S1M, SFTM = "/tmp/s1_merged", "/tmp/sft_cont_merged"
print(sh("df -h /tmp /kaggle/working | tail -2"))
assert py("grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", S1M) == 0, "DUNG: hoa S1"
assert py("sa3_grpo.py", "--hoa", "--data", D, "--merged-s1", S1M, "--merged", SFTM) == 0, "DUNG: hoa SFT-cont"
shutil.rmtree(S1M, ignore_errors=True)
assert py("sa3_grpo.py", "--kiem-hoa", "--data", D, "--merged", SFTM) == 0, "DUNG: kiem hoa"
print("✅ moi truong + hoa + kiem hoa", flush=True)
'''
c2 = f'''CAT = 3600 * {CAT_H}
P = []
for g, a in enumerate(ARMS):
    o = OUT[a]
    cmd = ["python", "-B", "ar_grpo.py", "--train", "--arm", a, "--seed", str(SEED), "--data", D, "--merged", SFTM, "--out", o,
           "--no-q4", "--gen-chunk", "8", "--bs", "4", "--accum", "4", "--max-steps", "500", "--resume", "auto"]
    P.append((a, o, subprocess.Popen(cmd, cwd=W, stdout=open(f"{{o}}/train.log", "a"), stderr=subprocess.STDOUT, text=True,
        env={{**os.environ, "CUDA_VISIBLE_DEVICES": str(g), "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1",
             "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}})))
    time.sleep(90)
def cks(o):
    return sorted(glob.glob(f"{{o}}/checkpoint-*"), key=lambda s: int(s.rsplit("-", 1)[1]))
def tinh_trang(a, o):
    L = open(f"{{o}}/train.log", encoding="utf-8", errors="ignore").read().splitlines()
    tiep = [l for l in L if l.startswith("[tiếp từ]")]
    goc = int(re.findall(r"checkpoint-(\\d+)", tiep[-1])[0]) if tiep and "checkpoint-" in tiep[-1] else 0
    Dl = []
    for l in L:
        if l.startswith("{{'loss'"):
            try: Dl.append({{k: float(v) for k, v in ast.literal_eval(l).items() if re.match(r"^[-\\d.e+na]+$", str(v))}})
            except Exception: pass
    c = cks(o)
    msg = f"  [{{a}}] buoc {{goc + len([d for d in Dl if 'reward' in d])}}/500 (tiep tu {{goc}}) · luu {{os.path.basename(c[-1]) if c else 'chua co'}}"
    x = [d for d in Dl if "reward" in d][-10:]
    if x:
        msg += f" · {{st.mean(d.get('step_time', 0) for d in Dl[-20:]):.0f}} s/lan · thuong {{st.mean(d['reward'] for d in x):.3f}} · kl {{st.mean(d.get('kl', 0) for d in x):.4f}}"
        sb = [d["ar/adv_share_navigate_back"] for d in x if "ar/adv_share_navigate_back" in d]
        msg += f" · adv_share_back {{st.mean(sb):.3f}}" if sb else " · adv_share_back -"
    for k in ("[xong]", "[nạp default]", "[LoRA mới]", "[câu nhắc]", "[trọng số]", "[chặn NaN]", "[tiếp từ]"):
        y = [l for l in L if l.startswith(k)]
        if y: msg += "\\n      " + y[-1][:150]
    if any("Traceback" in l or "OutOfMemory" in l or "Killed" in l or "STOP" in l for l in L[-80:]): msg += "\\n      ⚠️ Traceback/OOM/STOP o cuoi log"
    return msg
while any(p.poll() is None for _, _, p in P):
    time.sleep(120)
    for _, o, _ in P:
        c = cks(o)
        for x in c[:-2]:
            if int(x.rsplit("-", 1)[1]) % 100:
                shutil.rmtree(x, ignore_errors=True); print("  [xoa diem luu]", os.path.basename(x), flush=True)
    m = subprocess.run("free -g | awk '/Mem/{{print $3\\"/\\"$2\\" GB RAM\\"}}'; nvidia-smi --query-gpu=memory.used --format=csv,noheader | tr '\\\\n' ' '",
                       shell=True, capture_output=True, text=True).stdout.strip()
    print(f"{{(time.time()-T_NB)/3600:5.2f}} h · {{m}}", flush=True)
    for a, o, p in P: print(tinh_trang(a, o), flush=True)
    for a, o, p in P:     # 2x2: chỉ cần ck400; learning rate hằng số nên dừng ở đây không đổi điểm lưu ck400
        x = f"{{o}}/checkpoint-400/trainer_state.json"
        if p.poll() is None and os.path.exists(x) and time.time() - os.path.getmtime(x) > 60:
            p.terminate(); p.wait(); print(f"  [{{a}}] da co ck400, dung nhanh nay", flush=True)
    if time.time() - T_NB > CAT:
        print("⛔ het gio, dung de Output kip luu", flush=True)
        for _, _, p in P:
            if p.poll() is None: p.terminate()
        for _, _, p in P: p.wait()
for a, o, p in P:
    c = cks(o)
    print(f"\\n===== {{a}} · ma thoat {{p.returncode}} · diem luu {{[os.path.basename(x) for x in c]}}")
    print("\\n".join(l for l in open(f"{{o}}/train.log", encoding="utf-8", errors="ignore").read().splitlines()[-25:]
                    if not l.startswith(("PTB", "Parsing", "Threads", "Loading", "[main]"))))
shutil.rmtree(SFTM, ignore_errors=True)
'''
cells = (c0, c1, c2)
for i, c in enumerate(cells):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)}
                for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/{name}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [f"{user}/ar-spice-v1", f"{user}/grpo-luoi-script"] + DS_THEM + ([prev] if False else []),
           "competition_sources": [], "kernel_sources": [],
           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", name, ARMS, "seed", SEED, "trần", CAT_H, "h ·", len(M), "tệp md5")
