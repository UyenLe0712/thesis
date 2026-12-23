# -*- coding: utf-8 -*-
"""Dựng gói Kaggle CPU cho pha 0 AR+B 2×2 (chỉ dẫn: report/ACTION_AR_B_2X2_PHA_0_23_12_2026.md).

  python3 _bundles/ar_b_23_12/make.py <username> <thư mục dataset, ngoài kho>
  kg <tk> datasets create -p <thư mục dataset>
  kg <tk> kernels push -p _bundles/ar_b_23_12/k
Gói chỉ có tệp ACTION chỉ định. descriptors.jsonl gốc chứa cả bước ngoài DEV nên lọc còn khoá chạm của DEV-v3. Không có CONFIRM-v3, không có tập test.
"""
import hashlib, json, os, shutil, sys

user, DS = sys.argv[1], os.path.abspath(sys.argv[2])
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); K = f"{H}/k"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
D = "runs/sa_spice_v3"
TEP = [f"{D}/split/train_v3.jsonl", f"{D}/split/dev_v3.jsonl", f"{D}/mau_k1/mau_0.jsonl", f"{D}/mau_k1/mau_1.jsonl", f"{D}/screen/out/sa3_screen_buoc.jsonl"]
for t, n in (("a", "sftcont"), ("match", "match_ck400"), ("b", "sa_ck400")):
    TEP += [f"{D}/dev/{t}/dev_{n}.jsonl", f"{D}/dev/{t}/score/score_dev_{n}_raw.jsonl"]
TEP += [f"harness/{f}.py" for f in ("sa3_action_verify", "sa3_reward_screen", "metric_exec", "grpo_spice", "grpo_luoi", "build_branch_data")]
MA = ("eval_action_v1.py", "cham_dev.py", "ar_b_grpo.py", "pha0.py")
assert not os.path.exists(DS), DS
os.makedirs(DS); MAP, GOI = {}, []


def them(src, dich, ghi=""):
    g = dich.replace("/", "__"); shutil.copyfile(src, f"{DS}/{g}"); MAP[g] = (dich, sha(f"{DS}/{g}"))
    if ghi is not None:
        GOI.append([dich, MAP[g][1], ghi])


for f in TEP:
    them(f"{R}/{f}", f, "nguyên bản")
hop, dev = "harness/dg1_cache/train_ac/descriptors.jsonl", {(r["episode_id"], r["step_id"]) for r in map(json.loads, open(f"{R}/{D}/split/dev_v3.jsonl", encoding="utf-8"))}
tam = f"{DS}/tam"; n = 0
with open(tam, "w", encoding="utf-8") as o:
    for l in open(f"{R}/{hop}", encoding="utf-8"):
        r = json.loads(l)
        if (r["episode_id"], r["step_id"]) in dev:
            o.write(l); n += 1
assert n == 1338, n
them(tam, hop, f"chỉ giữ {n} dòng thuộc khoá DEV, chép nguyên dòng; tệp gốc có SHA-256 {sha(f'{R}/{hop}')}"); os.remove(tam)
assert not any("confirm" in f.lower() or "test_ac" in f for f in MAP), "lọt tệp cấm"
json.dump(GOI, open(f"{DS}/goi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for f in MA:
    shutil.copyfile(f"{H}/{f}", f"{DS}/{f}"); MAP[f] = (f"../_ar_b_2312/{f}", sha(f"{H}/{f}"))
MAP["goi.json"] = ("../_ar_b_2312/goi.json", sha(f"{DS}/goi.json"))
json.dump({"title": "ar-b-pha0-23-12", "id": f"{user}/ar-b-pha0-23-12", "licenses": [{"name": "other"}], "isPrivate": True}, open(f"{DS}/dataset-metadata.json", "w"), indent=1)
o = f'''import glob, hashlib, os, shutil, subprocess, sys
MAP = {MAP!r}
print(subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sacrebleu==2.6.0"], capture_output=True, text=True).stderr[-500:], flush=True)
g = glob.glob("/kaggle/input/**/pha0.py", recursive=True); assert len(g) == 1, g
D, ROOT = os.path.dirname(g[0]), "/kaggle/tmp/goc"; REPO = ROOT + "/thesis-master"
for a, (b, h) in MAP.items():
    assert hashlib.sha256(open(f"{{D}}/{{a}}", "rb").read()).hexdigest() == h, f"DUNG: {{a}} lech ban may nha"
    p = os.path.normpath(f"{{REPO}}/{{b}}"); os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copyfile(f"{{D}}/{{a}}", p)
print("[dữ liệu]", D, len(MAP), "tệp khớp sha256", flush=True)
W = ROOT + "/_ar_b_2312"
p = subprocess.Popen([sys.executable, "-B", "-u", "pha0.py", "--repo", REPO, "--out", ROOT + "/OUTPUT_AR_B_PHA_0.md", "--goi", W + "/goi.json"], cwd=W,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
for l in p.stdout:
    print(l.rstrip()[:600], flush=True)
assert p.wait() == 0, "DUNG: pha0.py bao loi, xem dong tren"
shutil.copy(ROOT + "/OUTPUT_AR_B_PHA_0.md", "/kaggle/working/OUTPUT_AR_B_PHA_0.md")
'''
compile(o, "o0", "exec")
os.makedirs(K, exist_ok=True)
json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
           "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": "o0", "source": o.splitlines(keepends=True)}]},
          open(f"{K}/ar-b-pha0.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/ar-b-pha0-23-12-cpu", "title": "ar-b-pha0-23-12-cpu", "code_file": "ar-b-pha0.ipynb", "language": "python", "kernel_type": "notebook",
           "is_private": "true", "enable_gpu": "false", "enable_internet": "true", "dataset_sources": [f"{user}/ar-b-pha0-23-12"], "competition_sources": [], "kernel_sources": []},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", len(MAP), "tệp")
