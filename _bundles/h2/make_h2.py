# -*- coding: utf-8 -*-
"""Dựng dataset mã + notebook Kaggle cho H2 (report/ACTION_H2_GHI_LAI_LICH_SU_13_12_2026.md).

  python3 _bundles/h2/make_h2.py <username> train   → k_h2-train: huấn luyện bộ phận ghi lại, ghi lại cặp màn DEV-v3, S1 sinh câu
                                                      với lịch sử ghi lại, chấm UGround (T4 x2, chia hai GPU)
  python3 _bundles/h2/make_h2.py <username> nen     → k_h2-dev-nen: S1 trên DEV-v3, lịch sử tự sinh (GPU0) và chuẩn (GPU1), chấm UGround
  python3 _bundles/h2/make_h2.py <username> tiep    → k_h2-train-2: nối tiếp từ điểm lưu (dataset h2-train-ck, dựng từ output của h2-train) (bản bỏ qua mẫu có
                                                      loss không hữu hạn, h2_tiep.py), rồi phần DEV như trên
  kg <tk> datasets create -p _bundles/h2/ds_ma                  (mã, nhỏ; lần sau: datasets version -m ...)
  kg <tk> datasets create -p _bundles/h2/ds_anh --dir-mode zip  (4.000 cặp ảnh đã thu nhỏ + cap.jsonl)
  kg <tk> kernels push -p _bundles/h2/k_<tên> --accelerator NvidiaTeslaT4
Dữ liệu DEV, adapter S1, mã chấm lấy từ dataset ar-dev-v3 đã có.
"""
import hashlib, json, os, shutil, sys

user, kieu = sys.argv[1:3]
assert kieu in ("train", "nen", "tiep")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = os.path.dirname(os.path.abspath(__file__))
name = {"train": "h2-train", "nen": "h2-dev-nen", "tiep": "h2-train-2"}[kieu]
K, MA, ANH, AR = f"{H}/k_{name}", f"{H}/ds_ma", f"{H}/ds_anh", f"{R}/_bundles/ar_dev/ds"
os.makedirs(K, exist_ok=True); os.makedirs(MA, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
TEP = ("h2_ghi_lai.py", "grpo_spice.py", "build_branch_data.py") + (("h2_tiep.py",) if kieu == "tiep" else ())
for f in TEP:
    shutil.copy2(f"{R}/harness/{f}", f"{MA}/{f}")
M = {f: md5(f"{MA}/{f}") for f in TEP}
M_AR = {f: md5(f"{AR}/{f}") for f in ("dev_v3.jsonl", "recs_tap.jsonl", "ocr_dev.jsonl", "adapter_s1_seed101/adapter_model.safetensors",
                                     "thesis/harness/score_run.py", "thesis/harness/metric_exec.py")}
assert M_AR["thesis/harness/score_run.py"] == md5(f"{R}/harness/score_run.py") and M_AR["thesis/harness/metric_exec.py"] == md5(f"{R}/harness/metric_exec.py")
json.dump({"title": "h2-ghi-lai-ma", "id": f"{user}/h2-ghi-lai-ma", "licenses": [{"name": "other"}], "isPrivate": True}, open(f"{MA}/dataset-metadata.json", "w"), indent=1)
CAP = ""
if kieu != "nen":
    json.dump({"title": "h2-cap-man", "id": f"{user}/h2-cap-man", "licenses": [{"name": "other"}], "isPrivate": True},
              open(f"{ANH}/dataset-metadata.json", "w"), indent=1)
    assert sum(1 for _ in open(f"{ANH}/cap.jsonl")) == 4000 and len([f for f in os.listdir(f"{ANH}/images") if f.endswith(".png")]) == 8000
    CAP = md5(f"{ANH}/cap.jsonl")
CAT_H = float(os.environ.get("CAT_H", 6 if kieu == "nen" else 11.3))
GIO_TRAIN = float(os.environ.get("GIO_TRAIN", 6.8))

c0 = '''import subprocess, sys, os, time, glob, json, shutil, hashlib, threading, zipfile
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
c1 = f'''W = "/kaggle/working"; CAT = 3600 * {CAT_H}
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def mot(ten, loc=lambda p: True):
    L = sorted({{os.path.dirname(p) for p in glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True) if "/notebooks/" not in p and loc(p)}})
    assert len(L) == 1, (ten, L); return L[0]
D, MA = mot("dev_v3.jsonl"), mot("h2_ghi_lai.py")
for f, h in {M_AR!r}.items(): assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f, h in {M!r}.items():
    assert md5(f"{{MA}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
    shutil.copy(f"{{MA}}/{{f}}", f"{{W}}/{{f}}")
WS = f"{{W}}/pk/thesis"; shutil.copytree(f"{{D}}/thesis", WS, dirs_exist_ok=True)
VD, LOG = f"{{W}}/data", f"{{W}}/log"; os.makedirs(VD, exist_ok=True); os.makedirs(LOG, exist_ok=True); os.makedirs(f"{{W}}/score", exist_ok=True)
if not os.path.lexists(f"{{VD}}/images"): os.symlink(f"{{D}}/images", f"{{VD}}/images")
shutil.copy(f"{{D}}/recs_tap.jsonl", f"{{VD}}/recs_tap.jsonl")
ENV = {{**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1",
        "PYTORCH_ALLOC_CONF": "expandable_segments:True", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}}
def cuoi(nhan, n=1):
    p = f"{{LOG}}/{{nhan}}.log"
    L = [l.rstrip() for l in open(p, errors="ignore") if l.strip()] if os.path.exists(p) else []
    return L[-n:]
def chay(viec, ten, cat=None):
    """viec: {{gpu: [(nhãn, [tham số python], thư mục, biến môi trường thêm), ...]}}. Hai GPU song song, trong một GPU thì tuần tự.
    Một việc lỗi hoặc quá giờ thì dừng cả nhóm (tiến trình kia của lượt huấn luyện sẽ treo nếu để lại)."""
    RC, DANG, HONG = {{}}, {{}}, threading.Event()
    def lam(g, ds):
        for nhan, args, cwd, them in ds:
            if HONG.is_set(): return
            q = subprocess.Popen([sys.executable, "-u", *args], cwd=cwd, stdout=open(f"{{LOG}}/{{nhan}}.log", "a"), stderr=subprocess.STDOUT,
                                 env={{**ENV, "CUDA_VISIBLE_DEVICES": str(g), **them}}, start_new_session=True)
            DANG[g] = nhan
            while q.poll() is None:
                time.sleep(5)
                if HONG.is_set() or time.time() - T_NB > (cat or CAT):
                    q.terminate(); q.wait(); RC[nhan] = "bi dung"; HONG.set(); return
            RC[nhan] = q.returncode
            if q.returncode != 0: HONG.set(); return
    TH = [threading.Thread(target=lam, args=(g, ds)) for g, ds in viec.items()]
    [t.start() for t in TH]; t0 = time.time()
    while any(t.is_alive() for t in TH):
        time.sleep(5)
        if time.time() - t0 > 120:
            t0 = time.time()
            for g, nhan in sorted(DANG.items()): print(f"{{(time.time()-T_NB)/3600:5.2f}} h · GPU{{g}} {{nhan}} · {{' '.join(cuoi(nhan))[:170]}}", flush=True)
    print(f"[{{ten}}] mã thoát {{RC}} · {{(time.time()-T_NB)/3600:.2f}} h", flush=True)
    for nhan, rc in RC.items():
        if rc != 0: print(f"--- {{nhan}}", "\\n".join(cuoi(nhan, 40))[-4000:], flush=True)
    assert all(rc == 0 for rc in RC.values()) and len(RC) == sum(map(len, viec.values())), f"DUNG: {{ten}}"
S1, S1M, MAY = f"{{D}}/adapter_s1_seed101", "/tmp/s1_merged", f"{{W}}/h2_ghi_lai.py"
chay({{0: [("hoa", ["grpo_spice.py", "--merge", "--bundle", D, "--adapter", S1, "--merged", S1M], W, {{}})],
      1: [("tai", ["-c", "from huggingface_hub import snapshot_download as s; print(s('osunlp/UGround-V1-2B'))"], W, {{}})]}}, "hoà S1 + tải UGround")
sys.path.insert(0, f"{{WS}}/harness")
import a11y_inventory as A11Y
names = set(A11Y._zip().namelist())
TAP = [json.loads(l) for l in open(f"{{VD}}/recs_tap.jsonl")]
co = sum(A11Y.key_for(f"episode_{{d['episode_id']}}_screenshot_{{d['step_id']}}.png") in names for d in TAP)
print("bước chạm", len(TAP), "· có cây trợ năng", co, flush=True); assert len(TAP) == co == 1338, "DUNG: thieu cay tro nang"
DL = ["--recs", f"{{D}}/dev_v3.jsonl", "--ocr", f"{{D}}/ocr_dev.jsonl", "--anh", D, "--merged", S1M]
EP = sorted({{json.loads(l)["episode_id"] for l in open(f"{{D}}/dev_v3.jsonl")}})
def gen(mode, shard, out, n=0, them=()):
    return [MAY, "gen", "--mode", mode, *DL, "--out", out, "--shard", shard, "--n", str(n), *them]
def cham(preds, out, recs="recs_tap.jsonl", n=0):
    return ["harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", preds, "--data-root", VD, "--recs-file", recs, "--out", out] + (["--n", str(n)] if n else [])
def dem(p): return sum(1 for _ in open(p))
print("✅ môi trường", f"{{(time.time()-T_NB)/60:.1f}} phút", flush=True)
'''
c_nen = '''# S1 trên DEV-v3: GPU0 lịch sử tự sinh, GPU1 lịch sử chuẩn. Thử 60 bước đầu (đủ cả chạm và không chạm) rồi chạy thật.
T = "/tmp/thu"; os.makedirs(T, exist_ok=True)
chay({g: [(f"thu_gen_{m}", gen(m, "0/1", f"{T}/p_{m}.jsonl", 60), W, {}), (f"thu_cham_{m}", cham(f"{T}/p_{m}.jsonl", f"{T}/s_{m}.json", n=3), WS, {})]
      for g, m in ((0, "self"), (1, "gold"))}, "thử đường chạy")
for m in ("self", "gold"):
    x = json.loads(open(f"{T}/p_{m}.jsonl").readlines()[-1]); print(m, x, flush=True); assert x["pred"]
chay({g: [(f"gen_{m}", gen(m, "0/1", f"{W}/dev_s1_{m}.jsonl"), W, {}), (f"cham_{m}", cham(f"{W}/dev_s1_{m}.jsonl", f"{W}/score/score_dev_s1_{m}.json"), WS, {})]
      for g, m in ((0, "self"), (1, "gold"))}, "S1 trên DEV")
for m in ("self", "gold"):
    assert dem(f"{W}/dev_s1_{m}.jsonl") == 2223 and dem(f"{W}/score/score_dev_s1_{m}_raw.jsonl") == 1338, m
    print(m, {k: v for k, v in json.load(open(f"{W}/score/score_dev_s1_{m}.json")).items() if not isinstance(v, (list, dict))}, flush=True)
'''
c_thu = f'''# Thử trọn đường trước khi tốn giờ: huấn luyện 2 bước (hai GPU), ghi lại, sinh câu với lịch sử ghi lại, chấm
CM = mot("cap.jsonl"); assert md5(f"{{CM}}/cap.jsonl") == "{CAP}", "DUNG: cap.jsonl lech"
n_anh = len(glob.glob(f"{{CM}}/images/*.png")); print("ảnh cặp màn", n_anh, flush=True); assert n_anh == 8000
def tr(out, port, them):
    return {{g: [(f"{{os.path.basename(out)}}_{{g}}", [MAY, "train", "--data", CM, "--merged", S1M, "--adapter-s1", S1, "--out", out, *them], W,
                 {{"RANK": str(g), "WORLD": "2", "MASTER_PORT": str(port), "MASTER_ADDR": "127.0.0.1"}})] for g in (0, 1)}}
T = "/tmp/thu"; os.makedirs(T, exist_ok=True)
for g in (0, 1):
    E = set(EP[g::2])
    with open(f"{{VD}}/recs_tap_{{g}}.jsonl", "w") as f:
        for r in TAP:
            if r["episode_id"] in E: f.write(json.dumps(r, ensure_ascii=False) + "\\n")
chay(tr(f"{{T}}/thutrain", 29541, ["--max-steps", "2"]), "thử huấn luyện")
print("\\n".join(cuoi("thutrain_0", 14)), flush=True)
chay({{g: [(f"thu_ghi_{{g}}", [MAY, "ghi", *DL, "--adapter", f"{{T}}/thutrain/final", "--out", f"{{T}}/ghi_{{g}}.jsonl", "--shard", f"{{g}}/2", "--n", "4"], W, {{}}),
          (f"thu_gen_{{g}}", gen("h2", f"{{g}}/2", f"{{T}}/p_{{g}}.jsonl", 40, ("--ghi", f"{{T}}/ghi_{{g}}.jsonl")), W, {{}}),
          (f"thu_cham_{{g}}", cham(f"{{T}}/p_{{g}}.jsonl", f"{{T}}/s_{{g}}.json", f"recs_tap_{{g}}.jsonl", 3), WS, {{}})] for g in (0, 1)}}, "thử suy luận")
print(open(f"{{T}}/ghi_0.jsonl").read()[:1200], flush=True)
for g in (0, 1):
    X = [json.loads(l) for l in open(f"{{T}}/p_{{g}}.jsonl")]
    assert any("ghi" in x["nguon"] for x in X), "DUNG: lich su ghi lai khong vao cau nhac"
    print([x for x in X if "ghi" in x["nguon"]][0], flush=True)
print("✅ thử xong", f"{{(time.time()-T_NB)/60:.1f}} phút", flush=True)
'''
c_train = f'''# Huấn luyện bộ phận ghi lại (hai GPU, mỗi bước 4 cặp), lưu mỗi 100 bước
chay(tr(f"{{W}}/h2", 29542, ["--gio", "{GIO_TRAIN}"]), "huấn luyện")
for l in open(f"{{LOG}}/h2_0.log", errors="ignore"):
    if l.startswith(("[", "⚠️")): print(l.rstrip()[:300], flush=True)
assert os.path.exists(f"{{W}}/h2/final/adapter_model.safetensors")
shutil.rmtree(f"{{W}}/h2/checkpoint", ignore_errors=True)
print("md5 adapter", md5(f"{{W}}/h2/final/adapter_model.safetensors"), flush=True)
'''
c_tiep = c_thu[:c_thu.index('T = "/tmp/thu"')].replace("[MAY, \"train\"", "[f\"{W}/h2_tiep.py\", \"train\"") + f'''
T = "/tmp/thu"; os.makedirs(T, exist_ok=True)
for g in (0, 1):
    E = set(EP[g::2])
    with open(f"{{VD}}/recs_tap_{{g}}.jsonl", "w") as f:
        for r in TAP:
            if r["episode_id"] in E: f.write(json.dumps(r, ensure_ascii=False) + "\\n")
CK = mot("state.pt"); assert os.path.exists(f"{{CK}}/adapter_model.safetensors"), CK
import torch; S0 = torch.load(f"{{CK}}/state.pt", map_location="cpu", weights_only=False); print("điểm lưu", CK, "bước", S0["step"], "tổng", S0["tong"], flush=True); assert S0["step"] == 300 and S0["tong"] == 1000
ENV["H2_THU_VO_HAN"] = "1"
chay(tr(f"{{T}}/thutiep", 29541, ["--max-steps", "2"]), "thử bỏ mẫu")
ENV.pop("H2_THU_VO_HAN")
assert "[bỏ mẫu]" in open(f"{{LOG}}/thutiep_1.log").read(), "DUNG: nhanh bo mau khong chay"
chay(tr(f"{{W}}/h2", 29542, ["--gio", "{GIO_TRAIN}", "--resume", CK]), "huấn luyện nối tiếp")
for g in (0, 1):
    for l in open(f"{{LOG}}/h2_{{g}}.log", errors="ignore"):
        if l.startswith(("[", "⚠️")): print(g, l.rstrip()[:300], flush=True)
assert os.path.exists(f"{{W}}/h2/final/adapter_model.safetensors")
shutil.rmtree(f"{{W}}/h2/checkpoint", ignore_errors=True)
print("md5 adapter", md5(f"{{W}}/h2/final/adapter_model.safetensors"), flush=True)
'''
c_dev = '''# Ghi lại cặp màn DEV-v3 → S1 sinh câu với lịch sử ghi lại → chấm; mỗi GPU một nửa số tác vụ
chay({g: [(f"ghi_{g}", [MAY, "ghi", *DL, "--adapter", f"{W}/h2/final", "--out", f"{W}/ghi_dev_{g}.jsonl", "--shard", f"{g}/2"], W, {}),
          (f"gen_{g}", gen("h2", f"{g}/2", f"{W}/dev_s1_h2_{g}.jsonl", 0, ("--ghi", f"{W}/ghi_dev_{g}.jsonl")), W, {}),
          (f"cham_{g}", cham(f"{W}/dev_s1_h2_{g}.jsonl", f"{W}/score/score_dev_s1_h2_{g}.json", f"recs_tap_{g}.jsonl"), WS, {})] for g in (0, 1)}, "DEV với lịch sử ghi lại")
print("câu ghi lại", sum(dem(f"{W}/ghi_dev_{g}.jsonl") for g in (0, 1)), "· câu sinh", sum(dem(f"{W}/dev_s1_h2_{g}.jsonl") for g in (0, 1)),
      "· đã chấm", sum(dem(f"{W}/score/score_dev_s1_h2_{g}_raw.jsonl") for g in (0, 1)), flush=True)
assert sum(dem(f"{W}/dev_s1_h2_{g}.jsonl") for g in (0, 1)) == 2223 and sum(dem(f"{W}/score/score_dev_s1_h2_{g}_raw.jsonl") for g in (0, 1)) == 1338
'''
c_zip = f'''# Gói kết quả nhỏ
with zipfile.ZipFile(f"{{W}}/{name.replace("-", "_")}_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{{W}}/*.jsonl") + glob.glob(f"{{LOG}}/*") + glob.glob(f"{{W}}/score/*") + glob.glob(f"{{W}}/h2/final/adapter*"):
        z.write(p, os.path.relpath(p, W))
shutil.rmtree(S1M, ignore_errors=True); shutil.rmtree(f"{{W}}/pk", ignore_errors=True)
print("✅ xong", f"{{(time.time()-T_NB)/3600:.2f}} h", flush=True)
'''
cells = {"nen": (c0, c1, c_nen, c_zip), "train": (c0, c1, c_thu, c_train, c_dev, c_zip), "tiep": (c0, c1, c_tiep, c_dev, c_zip)}[kieu]
for i, c in enumerate(cells):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)} for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/{name}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
           "dataset_sources": [f"{user}/ar-dev-v3", f"{user}/h2-ghi-lai-ma"] + ([f"{user}/h2-cap-man"] if kieu != "nen" else []) + ([f"{user}/h2-train-ck"] if kieu == "tiep" else []),
           "competition_sources": [], "kernel_sources": []}, open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", K, "· trần", CAT_H, "h", M)
