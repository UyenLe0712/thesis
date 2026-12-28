# -*- coding: utf-8 -*-
"""Dựng kernel Kaggle cho AH1 pha B2: ba ô đầu lấy nguyên từ kernel B1 v2 (cùng dataset, cùng mã), ô cuối chạy measure rồi select. CHỈ dựng tệp, không đẩy."""
import base64, hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
nb = json.loads((H / "k_b1/ah1-b1-28-12.ipynb").read_text(encoding="utf-8"))
B1 = H / "out_v2/ah1_b"
ms = hashlib.sha256((B1 / "manifest.json").read_bytes()).hexdigest()
assert json.loads((B1 / "probe.json").read_text(encoding="utf-8"))["ms"] == ms
code = json.loads((B1 / "manifest.json").read_text(encoding="utf-8"))["code"]
for n, h in code.items():
    assert hashlib.sha256((H / "ds" / n).read_bytes()).hexdigest() == h == hashlib.sha256((H.parent / n).read_bytes()).hexdigest(), n
TEP = {n: base64.b64encode((B1 / n).read_bytes()).decode() for n in ("manifest.json", "probe.json")}
c3 = f'''import base64
O = f"{{W}}/ah1_b"; os.makedirs(O, exist_ok=True)
for f, b in {TEP!r}.items(): open(f"{{O}}/{{f}}", "wb").write(base64.b64decode(b))
assert sha(f"{{O}}/manifest.json") == "{ms}"
def song_song(n, tran=7200):
    """Moi GPU mot nua tap B. Mot tien trinh loi thi dung ca hai."""
    t0, P, moc = time.time(), [], 0
    for i in range(n):
        P.append(subprocess.Popen([sys.executable, "-B", "-u", f"{{C}}/ah1.py", "measure", "--approved-b2", "--resume", "--shard", f"{{i}}/{{n}}", "--repo", R, "--data", D, "--processor", Q,
            "--merged", M, "--adapter", f"{{D}}/sft_final", "--device", "cuda:0", "--out", O], cwd=W, stdout=open(f"{{W}}/b2_{{i}}.log", "w"), stderr=subprocess.STDOUT, env={{**ENV, "CUDA_VISIBLE_DEVICES": str(i)}}))
    while any(p.poll() is None for p in P):
        time.sleep(5)
        if time.time() - moc > 60:
            moc = time.time()
            for i in range(n):
                L = [l.strip() for l in open(f"{{W}}/b2_{{i}}.log", errors="ignore") if l.strip()]
                print(f"{{(time.time()-T_NB)/60:5.1f}} phut · GPU {{i}} · {{L[-1][:200] if L else 'chua co dong'}}", flush=True)
        if any(p.poll() not in (None, 0) for p in P) or time.time() - t0 > tran:
            print("DUNG CA HAI: loi hoac qua tran gio", flush=True)
            for p in P:
                if p.poll() is None: p.terminate()
            for p in P: p.wait()
    for i, p in enumerate(P): print(f"--- b2_{{i}} · ma thoat {{p.returncode}}\\n" + open(f"{{W}}/b2_{{i}}.log", errors="ignore").read()[-3000:], flush=True)
    return all(p.returncode == 0 for p in P)
import torch
N = min(2, torch.cuda.device_count()); print("so GPU", N, flush=True)
OK = song_song(N) and chay("select", "select", "--repo", R, "--run", O)
with zipfile.ZipFile(f"{{W}}/ah1_b2_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(f"{{O}}/*") + glob.glob(f"{{W}}/*.log") + glob.glob(f"{{W}}/audit/*"): z.write(p, os.path.relpath(p, W))
print("zip", os.path.getsize(f"{{W}}/ah1_b2_out.zip") // 1024, "KB", flush=True)
assert OK, "DUNG: xem b2_*.log, select.log"
'''
compile(c3, "o3", "exec")
nb["cells"][3]["source"] = c3.splitlines(keepends=True)
K, T = H / "k_b2", "ah1-b2-28-12"
K.mkdir(exist_ok=True)
(K / f"{T}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
m = json.loads((H / "k_b1/kernel-metadata.json").read_text())
m.update(id=m["id"].split("/")[0] + "/" + T, title=T, code_file=f"{T}.ipynb")
(K / "kernel-metadata.json").write_text(json.dumps(m, indent=1))
print("ok", T, "· manifest", ms[:12], "· chưa đẩy")
