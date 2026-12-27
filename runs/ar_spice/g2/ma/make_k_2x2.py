# -*- coding: utf-8 -*-
"""AR-SPICE giai đoạn 1 — chấm DEV-v3 (report/ACTION_AR_SPICE_GRPO_9_12_2026.md §4.3), chép từ _bundles/sa3_dev/make_k.py.
Mô hình mới <tên>_ck<N> ∈ m0t4 · matchpb · ar · arpb lấy adapter từ CK_AR/<thư mục>/checkpoint-N/ (biến môi trường CK_AR).
  CK_AR=<thư mục chứa ar_arpb_101/ ar_match_101/> python3 _bundles/ar_dev/make_k.py <username> <tên kernel> arpb_ck300 arpb_ck400
  kg <tk> datasets create -p _bundles/ar_dev/ds --dir-mode zip      (lần thứ hai: datasets version)
  kg <tk> kernels push -p _bundles/ar_dev/k_<tên kernel> --accelerator NvidiaTeslaT4
Bản gốc: SA-SPICE-v3 — chấm DEV-v3 (report/333 §11): kernel Kaggle T4×2, mỗi GPU một mô hình: greedy 2.223 bước DEV-v3
(sa3_dev.py) rồi UGround chấm exec 1.338 bước chạm (score_run.py, recs_tap.jsonl). Bước không chạm đọc ở máy nhà từ tệp câu.

  python3 _bundles/sa3_dev/make_k.py <username> <tên kernel> <mô hình GPU0> <mô hình GPU1>
     mô hình ∈ sftcont · sa_ck400 · sa_ck500 · chrf_ck400 · …   (adapter lấy từ _bundles/sa3_grpo/ck_u3)
  kg <tk> datasets create -p _bundles/sa3_dev/ds --dir-mode zip
  kg <tk> kernels push -p _bundles/sa3_dev/k_<tên kernel> --accelerator NvidiaTeslaT4
"""
import json, os, sys, shutil, hashlib

user, name, *MODELS = sys.argv[1:]
assert MODELS == ["ar_ck400", "matchpb_ck400"], MODELS
assert os.environ.get("UGROUND") == "hf", "2x2: UGround chỉ có trên Hugging Face, cần người dùng duyệt rồi đặt UGROUND=hf"
import zipfile
CAT_H = float(os.environ.get("CAT_H", 10.5))
R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này
DS, DA, K = f"{R}/_bundles/ar_dev/ds", os.path.join(H, "ds_dev_ad"), os.path.join(H, f"k_{name}")   # DS: dataset ar-dev-v3 đã có; DA: adapter mới + cây trợ năng DEV
os.makedirs(DA, exist_ok=True); os.makedirs(K, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
TAPT = ("click", "long_press")
CK = {"sa": "sa3_saspicev3_101", "chrf": "sa3_chrf_101"}
CK_AR_DIR = {"m0t4": "ar_match_101", "matchpb": "ar_matchpb_101", "ar": "ar_ar_101", "arpb": "ar_arpb_101"}
CK_AR = os.environ.get("CK_AR", "")

assert hashlib.sha256(open(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", "rb").read()).hexdigest() == "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"
assert md5(f"{DS}/dev_v3.jsonl") == md5(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl")
taps = [json.loads(l) for l in open(f"{DS}/recs_tap.jsonl", encoding="utf-8")]; NT = len(taps); assert NT == 1338
sys.path.insert(0, f"{R}/harness")
import a11y_inventory as A11Y
os.environ["HF_HUB_OFFLINE"] = "1"
z = A11Y._zip(); need = sorted({A11Y.key_for(f"episode_{r['episode_id']}_screenshot_{r['step_id']}.png") for r in taps}); assert len(need) == NT
with zipfile.ZipFile(f"{DA}/a11y_dev.bin", "w", zipfile.ZIP_DEFLATED) as o:     # đuôi .bin để Kaggle không tự bung
    for n in need: o.writestr(zipfile.ZipInfo(n), z.read(n), zipfile.ZIP_DEFLATED)
# ---- adapter GRPO ----
for mo in MODELS:
    if mo != "sftcont":
        arm, ck = mo.split("_ck")
        # match = SPICE-MATCH chạy Colab L4 15–16/11 (điểm lưu ở ck_match, không nằm trong ck_u3)
        if arm in CK_AR_DIR:
            assert CK_AR, "DUNG: mo hinh AR-SPICE can bien moi truong CK_AR"
            s = f"{CK_AR}/{CK_AR_DIR[arm]}/checkpoint-{ck}"
        else:
            s = f"{R}/_bundles/sa3_grpo/ck_match/checkpoint-{ck}" if arm == "match" else f"{R}/_bundles/sa3_grpo/ck_u3/{CK[arm]}/checkpoint-{ck}"
        assert os.path.exists(f"{s}/adapter_model.safetensors"), f"DUNG: thieu {s}/adapter_model.safetensors"
        d = f"{DA}/ad/{mo}"
        os.makedirs(d, exist_ok=True)
        for f in ("adapter_config.json", "adapter_model.safetensors"):
            shutil.copy2(f"{s}/{f}", f"{d}/{f}")
PY = ("sa3_dev.py", "sa3_grpo.py", "grpo_luoi.py", "grpo_spice.py", "build_branch_data.py", "sa3_reward_screen.py",
      "sa3_action_verify.py", "h4_spice_tuple_7_11.py")
for f in PY:
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
for f in ("score_run.py", "metric_exec.py", "a11y_inventory.py"):
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/thesis/harness/{f}"), f
assert md5(f"{DS}/sft_final/adapter_model.safetensors") == "113e2a3e6a0781fd5121acda99962d1b"
assert len([i for i in os.listdir(f"{DS}/images")]) >= 2223
M = {f: md5(f"{DS}/{f}") for f in PY + ("dev_v3.jsonl", "recs_tap.jsonl", "ocr_dev.jsonl")}
MA = {f: md5(f"{DA}/{f}") for f in ["a11y_dev.bin"] + [f"ad/{mo}/adapter_model.safetensors" for mo in MODELS]}
json.dump({"title": "ar-dev-2x2-ad", "id": f"{user}/ar-dev-2x2-ad", "licenses": [{"name": "other"}], "isPrivate": True},
          open(f"{DA}/dataset-metadata.json", "w"), indent=1)

c0 = '''import subprocess, sys, os, time, glob, json, shutil, hashlib, threading, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' 'peft==0.21.2' 'trl==0.29.1' accelerate bitsandbytes pycocoevalcap sacrebleu 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
import transformers, peft, torch
print(transformers.__version__, peft.__version__, torch.__version__, torch.cuda.device_count(), flush=True)
assert (transformers.__version__, peft.__version__) == ("5.20.2", "0.21.2"), "DUNG: lech phien ban"
assert torch.cuda.device_count() == 2, "DUNG: can 2 GPU T4"
'''
c1 = f'''W = "/kaggle/working"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/sa3_dev.py", recursive=True) if "/notebooks/" not in p]
assert len(D) == 1, D; D = D[0]
for f, h in {M!r}.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
DA = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/a11y_dev.bin", recursive=True)]; assert len(DA) == 1, DA; DA = DA[0]
for f, h in {MA!r}.items():
    assert md5(f"{{DA}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f in {PY!r}:
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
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
from huggingface_hub import snapshot_download
print("UGround:", snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06", cache_dir="/tmp/hf/hub"), flush=True)   # ngoại lệ đã duyệt; sau dòng này là offline
os.makedirs("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs", exist_ok=True); open("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs/main", "w").write("ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
_a = "/tmp/hf/hub/datasets--HarrytheOrange--parsed_AndroidControl"; _w = "131de08594daf4deb1b10091d50ec4cfc576b397"
os.makedirs(f"{{_a}}/refs", exist_ok=True); os.makedirs(f"{{_a}}/snapshots/{{_w}}", exist_ok=True); open(f"{{_a}}/refs/main", "w").write(_w)
shutil.copy(f"{{DA}}/a11y_dev.bin", f"{{_a}}/snapshots/{{_w}}/all_forest_dict.zip")
os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
WS = f"{{W}}/pk/thesis"; shutil.copytree(f"{{D}}/thesis", WS, dirs_exist_ok=True)
VD = f"{{W}}/data"; os.makedirs(VD, exist_ok=True)
shutil.copy(f"{{D}}/recs_tap.jsonl", f"{{VD}}/recs_tap.jsonl")
if not os.path.lexists(f"{{VD}}/images"): os.symlink(f"{{D}}/images", f"{{VD}}/images")
ENV = {{**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1",
        "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}}
def py(*a, gpu=0):
    r = subprocess.run(["python", *a], cwd=W, capture_output=True, text=True, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(gpu)}})
    print((r.stdout + r.stderr)[-2500:], flush=True); return r.returncode
S1M, SFTM = "/tmp/s1_merged", "/tmp/sft_cont_merged"
assert py("grpo_spice.py", "--merge", "--bundle", D, "--adapter", f"{{D}}/adapter_s1_seed101", "--merged", S1M) == 0, "DUNG: hoa S1"
assert py("sa3_grpo.py", "--hoa", "--data", D, "--merged-s1", S1M, "--merged", SFTM) == 0, "DUNG: hoa SFT-cont"
shutil.rmtree(S1M, ignore_errors=True)
assert py("sa3_grpo.py", "--kiem-hoa", "--data", D, "--merged", SFTM) == 0, "DUNG: kiem hoa"
sys.path.insert(0, f"{{WS}}/harness")
import a11y_inventory as A11Y, score_run as SR
A11Y._ZIP = zipfile.ZipFile(f"{{DA}}/a11y_dev.bin")   # tiến trình này nạp huggingface_hub trước khi bật offline, nên trỏ thẳng
recs = [json.loads(l) for l in open(f"{{VD}}/recs_tap.jsonl")]
names = set(A11Y._zip().namelist())
co = sum(A11Y.key_for(f"episode_{{d['episode_id']}}_screenshot_{{d['step_id']}}.png") in names for d in recs)
rong = sum(len(SR.buttons_of(d)) == 0 for d in recs)
print(f"buoc cham {{len(recs)}} · cay tro nang {{co}}/{NT} · rong nut {{rong}}", flush=True)
assert len(recs) == {NT} and co == {NT} and rong <= 5, "DUNG: thieu cay tro nang"
print("✅ moi truong + hoa + kiem hoa + UGround", flush=True)
'''
c2 = f'''MODELS = {MODELS!r}
def gen_cmd(mo, out, n=0):
    c = ["python", "-u", "sa3_dev.py", "--data", D, "--merged", SFTM, "--out", out]
    if mo != "sftcont": c += ["--adapter", f"{{DA}}/ad/{{mo}}"]
    return c + (["--n", str(n)] if n else [])
score = lambda mo, out: ["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", f"{{W}}/dev_{{mo}}.jsonl",
                         "--data-root", VD, "--recs-file", "recs_tap.jsonl", "--out", out]
# thử 3 bước mỗi mô hình (sinh) + 3 bước chấm
for g, mo in enumerate(MODELS):
    assert py(*gen_cmd(mo, f"{{W}}/thu_{{mo}}.jsonl", 3)[1:], gpu=g) == 0, f"DUNG: thu sinh {{mo}}"
    T = [json.loads(l) for l in open(f"{{W}}/thu_{{mo}}.jsonl")]
    assert len(T) == 3 and all(t["pred"] for t in T), f"DUNG: thu {{mo}} sai"
    print("✅ thu", mo, [(t["gold"], t["pred"]) for t in T], flush=True)
CAT = 3600 * {CAT_H}
RC = {{}}
def chay(g, mo):
    lg = open(f"{{W}}/{{mo}}.log", "a")
    for buoc, cmd, cwd in (("sinh", gen_cmd(mo, f"{{W}}/dev_{{mo}}.jsonl"), W), ("cham", score(mo, f"{{W}}/score/score_dev_{{mo}}.json"), WS)):
        os.makedirs(f"{{W}}/score", exist_ok=True)
        q = subprocess.Popen(cmd, cwd=cwd, stdout=lg, stderr=subprocess.STDOUT, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(g)}}, start_new_session=True)
        while q.poll() is None:
            time.sleep(60)
            if time.time() - T_NB > CAT:
                q.terminate(); q.wait(); RC[mo] = f"het gio o {{buoc}}"; return
        if q.returncode != 0:
            RC[mo] = f"loi {{buoc}} {{q.returncode}}"; return
        if buoc == "sinh":
            n = sum(1 for _ in open(f"{{W}}/dev_{{mo}}.jsonl")); assert n == 2223, n
    RC[mo] = 0
TH = [threading.Thread(target=chay, args=(g, mo)) for g, mo in enumerate(MODELS)]
[t.start() for t in TH]
while any(t.is_alive() for t in TH):
    time.sleep(120)
    for mo in MODELS:
        L = [l.strip() for l in open(f"{{W}}/{{mo}}.log", errors="ignore") if l.strip()] if os.path.exists(f"{{W}}/{{mo}}.log") else []
        print(f"{{(time.time()-T_NB)/3600:5.2f}} h · {{mo}} · {{L[-1][:140] if L else 'chua co dong'}}", flush=True)
print("ket qua", RC, flush=True)
for mo in MODELS:
    if RC.get(mo) != 0: print(open(f"{{W}}/{{mo}}.log", errors="ignore").read()[-2500:], flush=True)
    p = f"{{W}}/score/score_dev_{{mo}}.json"
    if os.path.exists(p): print(mo, {{k: v for k, v in json.load(open(p)).items() if not isinstance(v, (list, dict))}}, flush=True)
'''
c3 = '''with zipfile.ZipFile(f"{W}/sa3_dev_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{W}/*.jsonl") + glob.glob(f"{W}/*.log") + glob.glob(f"{W}/score/*"):
        z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/sa3_dev_out.zip") // 1024, "KB", flush=True)
shutil.rmtree(SFTM, ignore_errors=True)
'''
cells = (c0, c1, c2, c3)
for i, c in enumerate(cells):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)}
                for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/{name}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [f"{user}/ar-dev-v3", f"{user}/ar-dev-2x2-ad"], "competition_sources": [], "kernel_sources": [],
           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", name, MODELS, "· bước chạm", NT, "· trần", CAT_H, "h")
