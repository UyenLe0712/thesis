"""Notebook chấm TEST đủ hai phần cho MỘT lượt vừa train xong (30/12/2026): 4.463 bước chạm (sinh + UGround) và 2.495 bước không chạm (sinh).

Dùng nguyên ô cài đặt, ô kiểm md5 và ô kiểm hoà / kiểm bộ chấm của make_test_nb2.py; khác ở:
  · adapter lấy thẳng từ output kernel train cùng tài khoản (kernel_sources), vẫn kiểm md5 và global_step
  · GPU 0 sinh bước chạm; GPU 1 sinh bước không chạm rồi chấm phần câu đã sinh; phần còn lại chia khúc cho hai GPU
  · xuất phát "base": gắn adapter vào Qwen gốc, KHÔNG vào S1 hoà; kiểm adapter có tác dụng (khác câu Qwen gốc)

python make_test_nb3.py <user> <kernel> <kernel train> <tên lượt> <thư mục adapter> <md5> <s1|base> <trần giờ>
"""
import json, os, subprocess, sys
user, name, prev, ten, thu_muc, h, tu, cap = sys.argv[1:]
assert tu in ("s1", "base") and len(h) == 32
H = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, f"{H}/make_test_nb2.py", user, name, "full", f"{ten}={thu_muc}:{h}"], check=True,
               env={**os.environ, "CAT_H": cap, "PREV": prev, "DS_THEM": f"{user}/thesis-nontap-images"})
d = f"{H}/k_{name}"
C = ["".join(c["source"]) for c in json.load(open(f"{d}/{name}.ipynb"))["cells"]]
assert len(C) == 4
def thay(i, a, b):
    assert C[i].count(a) == 1, (C[i].count(a), a); C[i] = C[i].replace(a, b)
thay(1, "IMG_NT = None\nif NT:", "IMG_NT = None\nif True:")
if tu == "base":
    thay(1, '.endswith("s1_merged"), f"DUNG: {r} khong gan tren S1 hoa"', '== "Qwen/Qwen2.5-VL-3B-Instruct", f"DUNG: {r} khong gan tren Qwen goc"')
C[3] = f'''TU = {tu!r}; THU = LUOT[0][0]; NEN = "Qwen/Qwen2.5-VL-3B-Instruct" if TU == "base" else MERGED
DAU, KHUC = 2300, 545
''' + r'''PRED, PNT = f"{W}/pred_{THU}_test.jsonl", f"{W}/pred_{THU}_test_nontap.jsonl"
KQ, LOI, XONG_GEN, Q, RAWS = {}, [], threading.Event(), queue.Queue(), []
dem = lambda p: sum(1 for _ in open(p)) if os.path.exists(p) else 0
def gen(out, args, log, gpu, ck=True):
    rc = chay(["python", "gen_test_grpo.py", "--bundle", KIT, "--merged", NEN] + (["--ckpt", CK[THU]] if ck else []) + ["--out", out] + args, f"{W}/{log}", W, gpu)
    if rc is None: return False
    assert rc == 0, f"{log} loi"
    t = open(f"{W}/{log}", errors="ignore").read()
    assert f"[nạp] {NEN} " in t, f"{log}: nap sai mo hinh nen"
    assert ("[điểm lưu] " + CK[THU] if ck else "KHÔNG gắn") in t, f"{log}: sai diem luu"
    assert "missing adapter keys" not in t.lower(), f"{log}: adapter thieu khoa"
    return True
def cham(i, dong, gpu):
    P, SC = f"{W}/khuc{i}_pred.jsonl", f"{W}/khuc{i}_score.json"; RAW = SC.replace(".json", "_raw.jsonl")
    open(P, "w").writelines(dong)
    r = subprocess.run(["python", "tai_dung_cham.py", "gieo", "--preds", P, "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(i, r.stdout[-300:], r.stderr[-300:], flush=True); assert r.returncode == 0, "gieo loi"
    rc = chay(["python", "-u", "harness/score_run.py", "--mode", "score", "--grounder", "uground", "--preds", P, "--out", SC, "--n", str(len(dong))], f"{W}/cham_khuc{i}.log", WS, gpu)
    if rc is None: return
    assert rc == 0, f"cham khuc {i} loi"
    r = subprocess.run(["python", "tai_dung_cham.py", "kiem", "--raw", RAW, "--nguon"] + NGUON, cwd=W, capture_output=True, text=True)
    print(i, r.stdout[-300:], r.stderr[-300:], flush=True); assert r.returncode == 0, "bo cham khong tai lap"
    assert dem(RAW) == len(dong), f"khuc {i}: {dem(RAW)}/{len(dong)}"
    RAWS.append(RAW)
def nuoc_rut(gpu):
    while not HET.is_set() and not LOI:
        try: i, dong = Q.get_nowait()
        except queue.Empty: return
        cham(i, dong, gpu)
def gpu0():
    try:
        if not gen(PRED, TA_ARGS, f"gen_{THU}.log", 0): return
        L = open(PRED).readlines(); assert len(L) == 4463, len(L)
        L = L[DAU:]
        for i in range(0, len(L), KHUC): Q.put((2 + i // KHUC, L[i:i + KHUC]))
        XONG_GEN.set(); nuoc_rut(0)
    finally: XONG_GEN.set()
def gpu1():
    NT_ARGS = ["--recs", f"{TA}/test.jsonl", "--ocr", f"{TA}/ocr.jsonl", "--images", IMG_NT, "--non-tap", "--no-q4"]
    if TU == "base":
        if not gen(f"{W}/kiem_nen.jsonl", TA_ARGS + ["--n", "20"], "kiem_nen.log", 1, ck=False): return
    if not gen(PNT, NT_ARGS, f"gen_nt_{THU}.log", 1): return
    assert dem(PNT) == 2495, dem(PNT)
    KQ["khong cham"] = "2495 cau, cham lai o may bang strict_back"
    while dem(PRED) < DAU + 1 and not XONG_GEN.is_set() and not HET.is_set(): time.sleep(30)
    L = open(PRED).readlines()[:DAU]
    if TU == "base":
        a = [json.loads(l)["pred"] for l in open(f"{W}/kiem_nen.jsonl")]; b = [json.loads(l)["pred"] for l in L[:20]]
        k = sum(x == y for x, y in zip(a, b)); print(f"[kiem adapter] {k}/20 cau trung Qwen goc", flush=True); assert k < 20, "adapter khong co tac dung"
    if len(L) < DAU: return
    cham(1, L, 1)
    while not XONG_GEN.is_set() and not HET.is_set(): time.sleep(30)
    nuoc_rut(1)
def boc(f):
    try: f()
    except Exception as e:
        LOI.append(f"{f.__name__}: {e}"); print("⚠️", LOI[-1], flush=True)
TH = [threading.Thread(target=boc, args=(f,)) for f in (gpu0, gpu1)]
for t in TH: t.start(); time.sleep(60)
for t in TH: t.join()
if not LOI and dem(PRED) == 4463 and sum(map(dem, RAWS)) == 4463:
    R = [json.loads(l) for p in sorted(RAWS) for l in open(p)]
    P = {(x["episode_id"], x["step_id"]): x["pred"] for x in map(json.loads, open(PRED))}
    assert len({(x["episode_id"], x["step_id"]) for x in R}) == 4463 and all(x.get("sent", "") == P[(x["episode_id"], x["step_id"])] for x in R), "ghep khuc sai"
    with open(f"{W}/score_{THU}_test_raw.jsonl", "w") as f:
        for x in R: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    KQ["cham"] = f"{len(R)} buoc · exec {sum(int(x.get('executable', 0)) for x in R)}"
print("===== KET QUA", THU, KQ, "· loi", LOI, flush=True)
shutil.rmtree(MERGED, ignore_errors=True); shutil.rmtree(f"{W}/thesis", ignore_errors=True); shutil.rmtree(f"{W}/nontap", ignore_errors=True)
fs = [f for f in glob.glob(f"{W}/*") if os.path.isfile(f) and not f.endswith(".zip")]
with zipfile.ZipFile(f"{W}/ket_qua_test.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.write(f, os.path.basename(f))
print("da zip", len(fs), "tep", flush=True)
assert not LOI and "cham" in KQ and "khong cham" in KQ, f"chua xong {KQ} {LOI}"
'''
for c in C: compile(c, "o", "exec")
nb = json.load(open(f"{d}/{name}.ipynb"))
for c, s in zip(nb["cells"], C): c["source"] = s.splitlines(True)
json.dump(nb, open(f"{d}/{name}.ipynb", "w"), ensure_ascii=False, indent=1)
print("đủ hai phần · xuất phát", tu, "· trần", cap, "h")
