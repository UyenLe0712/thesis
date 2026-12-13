# -*- coding: utf-8 -*-
"""Dựng dataset + notebook Kaggle cho cổng L0 (report/338 §4, report/ACTION_L0_NGUOI_NGHE_10_12_2026.md).

    python3 _bundles/l0_nghe/make_k.py <tài khoản kaggle>      # vd trangphngngc
Trước đó chạy `harness/l0_dung.py` (dựng `_bundles/l0_nghe/ds/`). Đẩy:
    kg trang datasets create -p _bundles/l0_nghe/ds -r zip
    kg trang kernels push -p _bundles/l0_nghe/k_l0-nghe --accelerator NvidiaTeslaT4

Notebook (2 × T4):
  Ô 0  cài transformers 5.20.2 (Qwen) + venv riêng transformers 4.48.2 (Phi-4); tải hai mô hình ở nền.
  Ô 1  kiểm md5; tự kiểm CPU: người nghe giả trên đủ 1.900 câu → phân tích phải chạy hết, ra kết luận.
  Ô 2  pha A1: Qwen đọc 249 câu chuẩn × 4 biến thể (diem/hop × pol/goc) → chọn biến thể theo trần (luật 1).
       pha A2: biến thể đã chọn đọc đủ 1.900 câu. Pha B: Phi-4 (SoM, 16 mảnh, sdpa) đọc đủ 1.900 câu.
  Ô 3  phân tích đầy đủ (bootstrap 10.000) + zip.
"""
import hashlib, json, os, sys

user = sys.argv[1] if len(sys.argv) > 1 else "trangphngngc"
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DS = f"{R}/_bundles/l0_nghe/ds"
name = "l0-nghe"
K = f"{R}/_bundles/l0_nghe/k_{name}"
os.makedirs(K, exist_ok=True)
CAT_H = 9.0
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
M = json.load(open(f"{DS}/md5.json"))
for f, h in M.items():
    assert md5(f"{DS}/{f}") == h, f"DUNG: {f} lech md5.json — chạy lại harness/l0_dung.py"
assert len(os.listdir(f"{DS}/images")) == 249
json.dump({"title": "l0-nghe-c1", "id": f"{user}/l0-nghe-c1", "licenses": [{"name": "other"}], "isPrivate": True},
          open(f"{DS}/dataset-metadata.json", "w"), indent=1)

c0 = '''# Ô 0 — cài đặt + tải mô hình ở nền
import subprocess, sys, os, time, glob, json, shutil, hashlib, threading, zipfile
T_NB = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
sh(f"{sys.executable} -m pip install -q 'transformers==5.20.2' accelerate 2>&1 | tail -3")
sh(f"{sys.executable} -m pip uninstall -y torchao 2>&1 | tail -1")
import transformers, torch
print("transformers", transformers.__version__, "· torch", torch.__version__, "· GPU", torch.cuda.device_count(), flush=True)
assert transformers.__version__ == "5.20.2", "DUNG: lech phien ban transformers"
assert torch.cuda.device_count() == 2, "DUNG: can 2 GPU T4"
VPY = "/tmp/vphi/bin/python"
if not os.path.exists("/tmp/vphi/bin/pip"):
    sh(f"{sys.executable} -m pip install -q virtualenv && {sys.executable} -m virtualenv -q --system-site-packages /tmp/vphi")
assert os.path.exists("/tmp/vphi/bin/pip"), "DUNG: chua dung duoc venv phi4"
sh("/tmp/vphi/bin/pip install -q transformers==4.48.2 peft==0.13.2 accelerate==1.3.0 backoff soundfile scipy 2>&1 | tail -3")
r = subprocess.run([VPY, "-c", "import sys; sys.modules['torchao'] = None; import transformers, peft, accelerate, torch; "
                    "print(transformers.__version__, peft.__version__, accelerate.__version__, torch.__version__)"],
                   capture_output=True, text=True)
print("venv phi4:", r.stdout.strip(), r.stderr[-800:], flush=True)
assert r.stdout.split()[:3] == ["4.48.2", "0.13.2", "1.3.0"], "DUNG: venv phi4 lech phien ban"
ENV_Q = {"TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1", "PYTHONUNBUFFERED": "1"}
TAI_Q = subprocess.Popen([sys.executable, "-c", "from huggingface_hub import snapshot_download as s; print(s('Qwen/Qwen2.5-VL-3B-Instruct'))"],
                         stdout=open("/tmp/tai_qwen.log", "w"), stderr=subprocess.STDOUT, env={**os.environ, **ENV_Q})
TAI_P = subprocess.Popen([VPY, "-c", "from huggingface_hub import snapshot_download as s; print(s('microsoft/Phi-4-multimodal-instruct'))"],
                         stdout=open("/tmp/tai_phi4.log", "w"), stderr=subprocess.STDOUT, env={**os.environ, **ENV_Q})
print(f"Ô 0 xong · {(time.time()-T_NB)/60:.1f} phút · đang tải Qwen (PID {TAI_Q.pid}) và Phi-4 (PID {TAI_P.pid}) ở nền", flush=True)
'''

c1 = f'''# Ô 1 — kiểm md5, chép mã, tự kiểm CPU bằng người nghe giả (đường ống + phân tích chạy hết mới đi tiếp)
W = "/kaggle/working"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/l0_viec.jsonl", recursive=True)]
assert len(D) == 1, D; D = D[0]
M = {M!r}
for f, h in M.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f in ("l0_nghe.py", "l0_phan_tich.py", "metric_exec.py", "som_listener.py", "som_build.py"):
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
print(f"[dữ liệu] {{D}} · {{len(M)}} tệp đúng md5 · ảnh {{len(os.listdir(D + '/images'))}}", flush=True)
ENV = {{**os.environ, **ENV_Q, "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}}
def py(*a, exe=sys.executable, env=None, log=None):
    r = subprocess.run([exe, "-u", *a], cwd=W, capture_output=True, text=True, env=env or ENV)
    out = r.stdout + r.stderr
    if log: open(log, "w").write(out)
    print(out[-3000:], flush=True); return r.returncode
GIA = f"{{W}}/thu_gia"; shutil.rmtree(GIA, ignore_errors=True); os.makedirs(GIA)
assert py("l0_nghe.py", "--backend", "gia", "--data", D, "--out", f"{{GIA}}/nghe_qwen_diem_pol_s0.jsonl") == 0, "DUNG: thu gia qwen"
assert py("l0_nghe.py", "--backend", "gia-som", "--data", D, "--out", f"{{GIA}}/nghe_phi4_s0.jsonl") == 0, "DUNG: thu gia som"
assert py("l0_phan_tich.py", "--nghe", GIA, "--ds", D, "--c1", f"{{D}}/c1", "--picks", f"{{D}}/c1/c1_picks.json",
          "--out", f"{{GIA}}/phan_tich.json", "--B", "200") == 0, "DUNG: thu phan tich"
G = json.load(open(f"{{GIA}}/phan_tich.json"))
assert G["bien_the_chon"] == "diem_pol" and "ket_luan" in G["bien_the"]["diem_pol"], "DUNG: phan tich gia thieu ket luan"
print("✅ tự kiểm CPU xong (số của người nghe giả, bỏ đi) ·", G["bien_the"]["diem_pol"]["ket_luan"], f"· {{(time.time()-T_NB)/60:.1f}} phút", flush=True)
'''

c2 = f'''# Ô 2 — người nghe thật trên 2 GPU: A1 (câu chuẩn × 4 biến thể) → chọn biến thể → A2 (đủ câu) → B (Phi-4)
for t, lg in ((TAI_Q, "/tmp/tai_qwen.log"), (TAI_P, "/tmp/tai_phi4.log")):
    while t.poll() is None: time.sleep(20)
    print(open(lg).read()[-300:], flush=True); assert t.returncode == 0, f"DUNG: tai mo hinh loi ({{lg}})"
NG = f"{{W}}/nghe"; os.makedirs(NG, exist_ok=True)
CAT = 3600 * {CAT_H}
def chay(viec_gpu, ten):
    """viec_gpu: {{gpu: [(nhãn, exe, args, env thêm), ...]}} — mỗi GPU chạy tuần tự danh sách của mình; nhịp sống 2 phút."""
    RC = {{}}
    def mot(g, ds):
        for nhan, exe, args, ex in ds:
            lg = f"{{NG}}/{{nhan}}.log"
            q = subprocess.Popen([exe, "-u", *args], cwd=W, stdout=open(lg, "a"), stderr=subprocess.STDOUT,
                                 env={{**ENV, **ex, "CUDA_VISIBLE_DEVICES": str(g)}}, start_new_session=True)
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
        for p in sorted(glob.glob(f"{{NG}}/*.log")):
            L = [l.strip() for l in open(p, errors="ignore") if l.strip()]
            if L and time.time() - os.path.getmtime(p) < 900:
                print(f"{{(time.time()-T_NB)/3600:5.2f}} h · {{os.path.basename(p)}} · {{L[-1][:150]}}", flush=True)
    print(f"[{{ten}}] mã thoát", RC, flush=True)
    for nhan, rc in RC.items():
        if rc != 0: print(open(f"{{NG}}/{{nhan}}.log", errors="ignore").read()[-3000:], flush=True)
    assert all(rc == 0 for rc in RC.values()), f"DUNG: {{ten}} loi"
def q_args(v, si, chi_gold):
    pr, px = v.split("_")
    return ["l0_nghe.py", "--backend", "qwen", "--prompt", pr, "--pix", px, "--data", D,
            "--out", f"{{NG}}/nghe_qwen_{{v}}_s{{si}}.jsonl", "--shard", f"{{si}}/2"] + (["--chi-gold"] if chi_gold else [])
BT = ["diem_pol", "hop_pol", "diem_goc", "hop_goc"]
chay({{g: [(f"A1_{{v}}_s{{g}}", sys.executable, q_args(v, g, True), {{}}) for v in BT] for g in (0, 1)}}, "A1")
assert py("l0_phan_tich.py", "--nghe", NG, "--ds", D, "--c1", f"{{D}}/c1", "--picks", f"{{D}}/c1/c1_picks.json",
          "--out", f"{{NG}}/chon_bien_the.json", "--B", "200") == 0, "DUNG: phan tich A1"
V = json.load(open(f"{{NG}}/chon_bien_the.json"))["bien_the_chon"]
print(f"✅ A1 xong · {{(time.time()-T_NB)/3600:.2f}} h · biến thể chọn theo trần câu chuẩn: {{V}}", flush=True)
chay({{g: [(f"A2_{{V}}_s{{g}}", sys.executable, q_args(V, g, False), {{}})] for g in (0, 1)}}, "A2")
PH = {{"SOM_PHI4_CROPS": "16", "SOM_PHI4_ATTN": "sdpa"}}
chay({{g: [(f"B_phi4_s{{g}}", VPY, ["l0_nghe.py", "--backend", "phi4", "--data", D, "--out", f"{{NG}}/nghe_phi4_s{{g}}.jsonl",
                                   "--shard", f"{{g}}/2"], PH)] for g in (0, 1)}}, "B")
for p in sorted(glob.glob(f"{{NG}}/nghe_*.jsonl")):
    print(os.path.basename(p), sum(1 for _ in open(p)), "dòng", flush=True)
print(f"✅ người nghe xong · {{(time.time()-T_NB)/3600:.2f}} h", flush=True)
'''

c3 = '''# Ô 3 — phân tích đầy đủ (bootstrap 10.000) + zip
rc = py("l0_phan_tich.py", "--nghe", NG, "--ds", D, "--c1", f"{D}/c1", "--picks", f"{D}/c1/c1_picks.json",
        "--out", f"{NG}/phan_tich.json", log=f"{NG}/phan_tich.log")
print("phân tích mã thoát", rc, flush=True)
with zipfile.ZipFile(f"{W}/l0_nghe_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{NG}/*"):
        z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{W}/l0_nghe_out.zip") // 1024, "KB", f"· tổng {(time.time()-T_NB)/3600:.2f} h", flush=True)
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
           "dataset_sources": [f"{user}/l0-nghe-c1"], "competition_sources": [], "kernel_sources": []},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", K, "· tài khoản", user, "· trần", CAT_H, "h")
