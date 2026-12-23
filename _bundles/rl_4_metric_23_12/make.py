# -*- coding: utf-8 -*-
"""Dựng gói Kaggle CPU cho rl_4_metric.py (chỉ dẫn: report/ACTION_RL_4_METRIC_23_12_2026.md).

  python3 _bundles/rl_4_metric_23_12/make.py <username> <thư mục dataset, ngoài kho>
  kg <tk> datasets create -p <thư mục dataset> -r zip
  kg <tk> kernels push -p _bundles/rl_4_metric_23_12/k
"""
import hashlib, json, os, re, shutil, sys

user, DS = sys.argv[1], os.path.abspath(sys.argv[2])
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); K = f"{H}/k"
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
src = open(f"{H}/rl_4_metric.py", encoding="utf-8").read()
B = {"B1": "_bundles/chu_thuong_28_11/ds/runs/", "B2": "_bundles/chu_thuat_toan_29_11/ds/runs/"}
TEP = [B[b] + f for b, f in re.findall(r'(B[12]) \+ "([^"]+_raw\.jsonl)"', src)] + re.findall(r'"(runs/[^"]+_raw\.jsonl)"', src)
assert len(TEP) == 17 and len(set(TEP)) == 17, len(TEP)
TEP += [f"harness/{f}.py" for f in ("bang_tong_hop", "luat_d3", "luat_aitw_day_du", "score_run", "metric_exec", "a11y_inventory")]
TEP += ["harness/dg1_cache/test_ac/descriptors.jsonl", "harness/dg1_cache/test_ac/test.jsonl", "report/334_BANG_KET_QUA_TONG_HOP.md"]
assert not os.path.exists(DS), DS
MAP = {}
for f in TEP:                                   # đặt phẳng tên tệp, notebook dựng lại cây thư mục
    g = f.replace("/", "__"); os.makedirs(DS, exist_ok=True); shutil.copyfile(f"{R}/{f}", f"{DS}/{g}"); MAP[g] = (f, md5(f"{R}/{f}"))
shutil.copyfile(f"{H}/rl_4_metric.py", f"{DS}/rl_4_metric.py"); MAP["rl_4_metric.py"] = ("rl_4_metric.py", md5(f"{H}/rl_4_metric.py"))
json.dump({"title": "rl-4-metric-23-12", "id": f"{user}/rl-4-metric-23-12", "licenses": [{"name": "other"}], "isPrivate": True},
          open(f"{DS}/dataset-metadata.json", "w"), indent=1)
o = f'''import glob, hashlib, os, shutil, subprocess, sys
MAP = {MAP!r}
g = glob.glob("/kaggle/input/**/rl_4_metric.py", recursive=True); assert len(g) == 1, g
D = os.path.dirname(g[0]); R = "/kaggle/tmp/kho"
for a, (b, h) in MAP.items():
    assert hashlib.md5(open(f"{{D}}/{{a}}", "rb").read()).hexdigest() == h, f"DUNG: {{a}} lech ban may nha"
    os.makedirs(os.path.dirname(f"{{R}}/{{b}}"), exist_ok=True); shutil.copyfile(f"{{D}}/{{a}}", f"{{R}}/{{b}}")
print("[dữ liệu]", D, len(MAP), "tệp khớp md5", flush=True)
p = subprocess.Popen([sys.executable, "-u", f"{{R}}/rl_4_metric.py", "--root", R, "--out", "/kaggle/working/RL_4_METRIC.md"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
for l in p.stdout:
    print(l.rstrip()[:500], flush=True)
assert p.wait() == 0, "DUNG: rl_4_metric.py bao loi, xem dong tren"
'''
compile(o, "o0", "exec")
os.makedirs(K, exist_ok=True)
json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
           "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": "o0", "source": o.splitlines(keepends=True)}]},
          open(f"{K}/rl-4-metric.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/rl-4-metric-23-12-cpu", "title": "rl-4-metric-23-12-cpu", "code_file": "rl-4-metric.ipynb", "language": "python",
           "kernel_type": "notebook", "is_private": "true", "enable_gpu": "false", "enable_internet": "false",
           "dataset_sources": [f"{user}/rl-4-metric-23-12"], "competition_sources": [], "kernel_sources": []}, open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", len(MAP), "tệp")
