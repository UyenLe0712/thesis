# -*- coding: utf-8 -*-
"""OCR lại toàn bộ ảnh AitZ (train + test) bằng rapidocr_onnxruntime 1.4.4, cùng bản với tập dạy và tập kiểm AndroidControl (30/12/2026).
Bản dựng train và test AitZ cài rapidocr không ghim; Kaggle Python 3.13 chỉ cài được 1.2.3. CPU, chia 3 mảnh, tài khoản trang2.
Khoá ảnh images/aitz_{episode}_{step}.png như hai bản dựng. Dùng lại ocr_one.py của _bundles/guiodyssey/k/ody_build.py.

  python3 _bundles/aitz_train/ocr/make_k.py && for k in 0 1 2; do kg trang2 kernels push -p _bundles/aitz_train/ocr/k$k; done
"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
goc = open(f"{R}/_bundles/guiodyssey/k/ody_build.py", encoding="utf-8").read()
OCR_PY = re.search(r"OCR_PY = r'''(.*?)'''", goc, re.S).group(1)
K = 3
M = r'''# OCR lại ảnh AitZ bằng rapidocr 1.4.4, mảnh @k@/@K@. Sinh bởi _bundles/aitz_train/ocr/make_k.py
import os, sys, json, glob, time, subprocess, collections, zipfile, hashlib
T0 = time.time(); WS = "/kaggle/working"; TMP = "/kaggle/temp"; os.makedirs(TMP, exist_ok=True)
TOM = open(f"{WS}/tom_tat_@k@.txt", "a"); HAN = T0 + 10.5 * 3600
def ghi(*a):
    s = f"[{(time.time()-T0)/3600:5.2f} h] " + " ".join(map(str, a)); print(s, flush=True); TOM.write(s + "\n"); TOM.flush()
def sh(c): ghi("$", c[:300]); r = subprocess.run(c, shell=True, capture_output=True, text=True, errors="replace"); ghi((r.stdout + r.stderr)[-600:]); return r.returncode
V = f"{TMP}/v312"; PY = f"{V}/bin/python"
assert sh(f"{sys.executable} -m pip install -q uv gdown") == 0
assert sh(f"uv venv -q -p 3.12 {V}") == 0, "DỪNG: không dựng được venv 3.12"
assert sh(f"uv pip install -q -p {PY} 'rapidocr_onnxruntime==1.4.4' pillow numpy") == 0, "DỪNG: không cài được 1.4.4"
sh(f"uv pip show -p {PY} rapidocr_onnxruntime onnxruntime | grep -E 'Name|Version'")
open(f"{TMP}/ocr_one.py", "w").write(@OCR@)
co = glob.glob("/kaggle/input/**/kiem_ac/ocr.jsonl", recursive=True); assert co, "DỪNG: không thấy kiem_ac"
KA = os.path.dirname(co[0]); cu = {json.loads(l)["image"]: json.loads(l) for l in open(co[0])}; assert len(cu) == 20
json.dump(sorted(cu), open(f"{TMP}/kiem.json", "w"))
sh(f"{PY} {TMP}/ocr_one.py {KA} {TMP}/kiem.json {TMP}/kiem_ocr.jsonl {HAN}")
moi = {json.loads(l)["image"]: json.loads(l) for l in open(f"{TMP}/kiem_ocr.jsonl")}
tr = sum(k in moi and moi[k]["items"] == cu[k]["items"] for k in cu); ghi(f"[kiểm OCR] {tr}/20 ảnh trùng tuyệt đối"); assert tr == 20
Z = f"{TMP}/aitz.zip"
for lan in range(4):
    if sh(f"gdown -q --fuzzy 'https://drive.google.com/file/d/12xOV2m62fBUFLhMcWIsFiC6zwV7a2RhI/view' -O {Z}") == 0 and os.path.exists(Z) and zipfile.is_zipfile(Z): break
    time.sleep(60 * (lan + 1))
zf = zipfile.ZipFile(Z); names = zf.namelist(); co_png = {n for n in names if n.endswith(".png") and "__MACOSX" not in n}
ten = collections.defaultdict(list)
for n in co_png: ten[(n.split("/")[1], n.split("/")[-1])].append(n)
viec, hong, thieu = {}, [], 0
for n in sorted(x for x in names if x.endswith(".json") and "__MACOSX" not in x and x.split("/")[1] in ("train", "test")):
    try: ep = json.loads(zf.read(n))
    except Exception as e: hong.append([n, repr(e)[:80]]); continue
    for s in ep:
        t = s["image_path"].split("/")[-1]; u = "/".join(n.split("/")[:-1]) + "/" + t
        if u not in co_png:
            c = ten.get((n.split("/")[1], t), [])
            if len(c) != 1: thieu += 1; continue
            u = c[0]
        viec.setdefault((n.split("/")[1], f"images/aitz_{s['episode_id']}_{int(s['step_id'])}.png"), u)
xau = [v for v in viec if v[1].count("/") != 1]          # mã tác vụ chứa "/": bản dựng train cũng bỏ đúng hai tác vụ này
for v in xau: del viec[v]
ghi("bỏ vì mã có dấu /", len(xau)); dem_ = collections.Counter(k[0] for k in viec); assert dem_ == {"train": 13915, "test": 4724}, dem_
ghi("bước có ảnh", collections.Counter(k[0] for k in viec), "· json hỏng", hong, "· thiếu ảnh", thieu)
DS = sorted(viec)[@k@::@K@]; O = f"{TMP}/anh"; os.makedirs(f"{O}/images", exist_ok=True)
with open(f"{WS}/anh_@k@.jsonl", "w") as f:
    for p, rel in DS:
        b = zf.read(viec[(p, rel)]); open(f"{O}/{rel}", "wb").write(b)
        f.write(json.dumps({"image": rel, "phan": p, "md5": hashlib.md5(b).hexdigest(), "zip": viec[(p, rel)]}) + "\n")
ghi("mảnh @k@/@K@:", len(DS), "ảnh")
N = os.cpu_count() or 4; ps = []; rels = [r for _, r in DS]
for k in range(N):
    json.dump(rels[k::N], open(f"{TMP}/i{k}.json", "w"))
    ps.append(subprocess.Popen([PY, f"{TMP}/ocr_one.py", O, f"{TMP}/i{k}.json", f"{TMP}/p{k}.jsonl", str(HAN)], stdout=open(f"{WS}/ocr@k@_{k}.log", "a"), stderr=subprocess.STDOUT))
dem = lambda: sum(sum(1 for _ in open(p)) for p in glob.glob(f"{TMP}/p*.jsonl"))
moc = time.time()
while any(p.poll() is None for p in ps):
    time.sleep(5)
    if time.time() - moc > 180: moc = time.time(); ghi("OCR", dem(), "/", len(rels))
co = {}
for p in glob.glob(f"{TMP}/p*.jsonl"):
    for l in open(p): o = json.loads(l); co[o["image"]] = o
with open(f"{WS}/ocr144_@k@.jsonl", "w", encoding="utf-8") as f:
    for r in rels:
        if r in co: f.write(json.dumps(co[r], ensure_ascii=False) + "\n")
ghi("mã thoát", [p.returncode for p in ps], "· có", len(co), "/", len(rels), "· không ra chữ", sum(not o["items"] for o in co.values()), "· ĐỦ" if len(co) == len(rels) else "· CHƯA ĐỦ")
ghi("KẾT THÚC")
'''
for k in range(K):
    c = M.replace("@k@", str(k)).replace("@K@", str(K)).replace("@OCR@", repr(OCR_PY)); compile(c, "o", "exec")
    d = f"{H}/k{k}"; os.makedirs(d, exist_ok=True); open(f"{d}/aitz_ocr144_{k}.py", "w", encoding="utf-8").write(c); t = f"aitz-ocr144-{k}"
    json.dump({"id": f"trangphuongngoc/{t}", "title": t, "code_file": f"aitz_ocr144_{k}.py", "language": "python", "kernel_type": "script", "is_private": "true",
               "enable_gpu": "false", "enable_internet": "true", "dataset_sources": ["trangphuongngoc/aitz-gen-kit"], "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"))
print("dựng xong", K, "mảnh")
