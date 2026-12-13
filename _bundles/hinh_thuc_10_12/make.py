# -*- coding: utf-8 -*-
"""R1 phần hình thức câu (report/320 §36 "chưa làm", cách đo như §14.7): chạy harness/hinh_thuc_cau.py (spaCy) trên Kaggle CPU
cho SA-SPICE-v3 ck400, SPICE-MATCH ck400, SFT tiếp, A/A và mọi lượt lưới RL có số test. Không GPU.

  python3 _bundles/hinh_thuc_10_12/make.py <username>
  kg <tk> datasets create -p _bundles/hinh_thuc_10_12/ds -r zip
  kg <tk> kernels push -p _bundles/hinh_thuc_10_12/k
Tự kiểm: các nhánh đã có trong runs/hinh_thuc_cau/ket_qua.json (S1/101, ck500, ck500/202, xao101, A2_500, ACE, câu chuẩn)
phải ra đúng số cũ (khác phiên bản spaCy có thể lệch nhẹ ở ba cột ngữ pháp ⇒ in ra, không dừng).
"""
import json, os, sys, shutil, hashlib

user = sys.argv[1]
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = os.path.dirname(os.path.abspath(__file__))
DS, K = f"{H}/ds", f"{H}/k"
shutil.rmtree(DS, ignore_errors=True); os.makedirs(f"{DS}/harness"); os.makedirs(K, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
# tên nhánh không được chứa "=" (hinh_thuc_cau.py tách --them theo dấu = đầu tiên)
THEM = {
    "SFT tiếp": "luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl",
    "GRPO A/A": "luoi/8_11/test_u_4/score_grpo_spice_aa_101_test_raw.jsonl",
    "SA-SPICE-v3 ck400": "sa_spice_v3/test/score_sa_ck400_test_raw.jsonl",
    "SPICE-MATCH ck400": "sa_spice_v3/test/match/score_match_ck400_test_raw.jsonl",
    "GRPO + ROUGE-L": "luoi/test_2_11/score_grpo_rougel_101_test_raw.jsonl",
    "SCST + SPICE": "luoi/test_2_11/score_scst_spice_101_test_raw.jsonl",
    "GRPO + METEOR": "luoi/test_2_11/score_grpo_meteor_101_test_raw.jsonl",
    "GRPO + CIDEr-D": "luoi/test_2_11/score_grpo_cider_101_test_raw.jsonl",
    "REINFORCE + SPICE": "luoi/7_11/test_u_3/score_reinforce_spice_101_test_raw.jsonl",
    "RLOO + SPICE": "luoi/7_11/test_u_3/score_rloo_spice_101_test_raw.jsonl",
    "PPO lambda 1": "luoi/14_11/test_c_ppo/score_ppo_l1_101_test_raw.jsonl",
    "PPO lambda 0,95": "luoi/14_11/test_c_ppo/score_ppo_l95_101_test_raw.jsonl",
    "Dr.GRPO": "luoi/20_11/luoi-test-u-5/score_drgrpo_full_spice_101_test_raw.jsonl",
    "DPO trực tuyến": "luoi/20_11/luoi-test-c-dpo/kq/score_dpo_on_spice_101_test_raw.jsonl",
    "DAPO": "luoi/20_11/luoi-test-c-dapo/kq/score_dapo_ds_spice_101_test_raw.jsonl",
    "GRPO + chrF": "luoi/28_11/luoi-test-u-6/score_grpo_chrf_101_test_raw.jsonl",
    "GRPO + BLEU-4": "luoi/28_11/luoi-test-u-6/score_grpo_bleu4_101_test_raw.jsonl",
    "GRPO + SPIDEr": "luoi/28_11/luoi-test-t2-1/score_grpo_spider_101_test_raw.jsonl",
    "GRPO + BERTScore": "luoi/28_11/luoi-test-t2-1/score_grpo_bertscore_101_test_raw.jsonl",
    "GRPO mu 2": "luoi/28_11/luoi-test-t2-2/score_grpo_spice_101_mu2g_test_raw.jsonl",
    "GSPO": "luoi/28_11/luoi-test-t2-2/score_gspo_spice_101_s1000g_test_raw.jsonl",
    "REINFORCE++ lô 64": "luoi/28_11/luoi-test-u-7/score_rpp_spice_101_p8_test_raw.jsonl",
    "CISPO": "luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl",
    "SAPO": "luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl",
    "GRPO lô 128": "luoi/10_12/luoi-test-u-9/score_grpo_lon_spice_101_test_raw.jsonl",
    "REINFORCE++ lô 128": "luoi/10_12/luoi-test-u-9/score_rpp_spice_101_test_raw.jsonl",
}
GOC = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "grpo_spice/score_ck500_test_raw.jsonl",
       "ck500/202": "grpo_spice/s202_24_10/score_ck500_s202_test_raw.jsonl", "xao101": "xao101/test/score_ck500_xao101_test_raw.jsonl",
       "A2_500": "a2_test299/score_A2_500_test_raw.jsonl", "ACE": "ra304_luat/score_R3_test_raw.jsonl"}
M = {}
for rel in list(THEM.values()) + list(GOC.values()) + ["hinh_thuc_cau/ket_qua.json"]:
    src, dst = f"{R}/runs/{rel}", f"{DS}/runs/{rel}"
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
    if rel.endswith(".jsonl"):
        n = sum(1 for _ in open(src)); assert n == 4463, (rel, n)
    M[f"runs/{rel}"] = md5(src)
shutil.copy2(f"{R}/harness/hinh_thuc_cau.py", f"{DS}/harness/hinh_thuc_cau.py")
M["harness/hinh_thuc_cau.py"] = md5(f"{R}/harness/hinh_thuc_cau.py")
json.dump({"title": "hinh-thuc-10-12", "id": f"{user}/hinh-thuc-10-12", "licenses": [{"name": "other"}], "isPrivate": True},
          open(f"{DS}/dataset-metadata.json", "w"), indent=1)

c0 = '''import subprocess, sys, os, glob, json, hashlib, time, shutil
T0 = time.time()
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
try:
    import spacy; spacy.load("en_core_web_sm")
except Exception:
    sh(f"{sys.executable} -m pip install -q spacy"); sh(f"{sys.executable} -m spacy download en_core_web_sm")
import spacy; print("[spaCy]", spacy.__version__, spacy.load("en_core_web_sm").meta["version"], flush=True)
'''
c1 = f'''md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
D = [os.path.dirname(os.path.dirname(p)) for p in glob.glob("/kaggle/input/**/harness/hinh_thuc_cau.py", recursive=True)]
assert len(D) == 1, D; D = D[0]
for f, h in {M!r}.items():
    assert md5(f"{{D}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
print("[dữ liệu]", D, "·", {len(M)}, "tệp khớp md5", flush=True)
THEM = {THEM!r}
OUT = "/kaggle/working/hinh_thuc_10_12.json"
cmd = [sys.executable, f"{{D}}/harness/hinh_thuc_cau.py", "--out", OUT] + sum([["--them", f"{{k}}={{v and 'runs/' + v}}"] for k, v in THEM.items()], [])
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for l in p.stdout:
    print(f"{{(time.time()-T0)/60:5.1f}} ph · {{l.rstrip()[:400]}}", flush=True)
assert p.wait() == 0, "DUNG: hinh_thuc_cau.py loi"
cu = json.load(open(f"{{D}}/runs/hinh_thuc_cau/ket_qua.json"))["nhanh"]
moi = json.load(open(OUT))["nhanh"]
lech = [(t, m, cu[t][m], moi[t][m]) for t in cu for m in cu[t] if abs(cu[t][m] - moi[t][m]) > 1e-9]
print("✅ tái lập số cũ" if not lech else f"⚠️ lệch số cũ ở {{len(lech)}} ô: {{lech[:20]}}", len(cu), "nhánh cũ", flush=True)
shutil.copy(f"{{D}}/harness/hinh_thuc_cau.py", "/kaggle/working/")
'''
cells = (c0, c1)
for i, c in enumerate(cells):
    compile(c, f"o{i}", "exec")
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}},
      "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "id": f"o{i}", "source": c.splitlines(keepends=True)}
                for i, c in enumerate(cells)]}
json.dump(nb, open(f"{K}/hinh-thuc-10-12.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": f"{user}/hinh-thuc-10-12-cpu", "title": "hinh-thuc-10-12-cpu", "code_file": "hinh-thuc-10-12.ipynb", "language": "python",
           "kernel_type": "notebook", "is_private": "true", "enable_gpu": "false", "enable_internet": "true",
           "dataset_sources": [f"{user}/hinh-thuc-10-12"], "competition_sources": [], "kernel_sources": []},
          open(f"{K}/kernel-metadata.json", "w"), indent=1)
print("ok", len(M), "tệp ·", len(THEM), "nhánh thêm")
