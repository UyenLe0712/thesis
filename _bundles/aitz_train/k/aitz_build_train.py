# AitZ phần TRAIN → định dạng tập dạy của dự án. Chạy Kaggle CPU, có internet, không GPU.
# Nối tiếp _bundles/aitz/k/aitz_build.py (phần test, 25/10/2026): cùng nguồn zip, cùng cách đọc thao tác, cùng luật OCR.
# Khác bản test: thêm trường target_instruction/w/h; kiểm trùng train với test; có trần giờ và tự thử OCR trước khi chạy hết.
import os, sys, json, glob, time, math, subprocess, collections, zipfile, hashlib, threading, traceback
T0 = time.time()
TRAN_H = 10.5                      # quá mốc này thì tiến trình OCR dừng, vẫn đóng gói phần đã có
WS = "/kaggle/working"; OUT = f"{WS}/out"; os.makedirs(OUT, exist_ok=True)
TOM = open(f"{OUT}/tom_tat.txt", "a")
def gio(): return (time.time() - T0) / 3600
def ghi(*a):
    s = f"[{gio():5.2f} h] " + " ".join(map(str, a)); print(s, flush=True); TOM.write(s + "\n"); TOM.flush()
def sh(c):
    ghi("$", c); r = subprocess.run(c, shell=True, capture_output=True, text=True); ghi((r.stdout + r.stderr)[-1500:]); return r.returncode
def L(v): return json.loads(v) if isinstance(v, str) else v

sh("pip install -q gdown rapidocr_onnxruntime 2>&1 | tail -2")
sh("pip list 2>/dev/null | grep -iE 'rapidocr|onnxruntime|pillow'")
Z = "/kaggle/temp/aitz.zip"; os.makedirs("/kaggle/temp", exist_ok=True)
if not os.path.exists(Z):
    sh(f"gdown --fuzzy 'https://drive.google.com/file/d/12xOV2m62fBUFLhMcWIsFiC6zwV7a2RhI/view' -O {Z} 2>&1 | tail -c 300")
assert os.path.exists(Z), "tải Google Drive không được"
from PIL import Image
zf = zipfile.ZipFile(Z); names = zf.namelist()
ghi("zip", round(os.path.getsize(Z) / 2**30, 3), "GiB · số tệp", len(names))
D = "/kaggle/temp/aitz_train"; os.makedirs(f"{D}/images", exist_ok=True)

hong = []                          # (tệp, kích thước, lỗi, nội dung đầu): tác vụ bị bỏ, khai trong thong_ke.json
def bo(n, e, b=b""):
    hong.append([n, len(b), repr(e)[:160], repr(b[:80])]); ghi("  ⚠️ bỏ tác vụ", *hong[-1])
def doc_json(phan):
    js = sorted(n for n in names if n.endswith(".json") and f"/{phan}/" in n); ghi("json", phan, len(js))
    for n in js:
        b = zf.read(n)
        try: ep = sorted(json.loads(b), key=lambda s: int(s["step_id"]))
        except Exception as e: bo(n, e, b); continue
        yield n, ep

# --- phần test: chỉ lấy khoá để kiểm trùng, không ghi ra tập dạy
test_ep, test_goal, test_md5 = set(), set(), set()
for n, ep in doc_json("test"):
    for s in ep:
        test_ep.add(str(s["episode_id"])); test_goal.add(s["instruction"].strip().lower())
for n in names:
    if n.endswith(".png") and "/test/" in n: test_md5.add(hashlib.md5(zf.read(n)).hexdigest())
ghi("test: tác vụ", len(test_ep), "· mục tiêu khác nhau", len(test_goal), "· ảnh khác nhau", len(test_md5))
assert len(test_ep) == 506, "số tác vụ test khác 506, nguồn đã đổi"

# --- phần train. Tra ảnh theo thư mục của chính tệp json trước, tên tệp chỉ là đường lui
png_train = [n for n in names if n.endswith(".png") and "/train/" in n]
theo_dg = set(png_train); theo_ten = collections.defaultdict(list)
for n in png_train: theo_ten[n.split("/")[-1]].append(n)
ghi("ảnh train", len(png_train), "· tên tệp bị trùng", sum(1 for v in theo_ten.values() if len(v) > 1))
recs, st, cat, sizes = [], collections.Counter(), collections.Counter(), collections.Counter()
khoa, vande = set(), collections.Counter()
def doc_tac_vu(n, ep):
    ra = []; hist = []; nhom = n.split("/")[2]
    for s in ep:
        eid, sid = str(s["episode_id"]), int(s["step_id"])
        desc = (s.get("coat_action_desc") or "").strip()
        ten = s["image_path"].split("/")[-1]
        ung = "/".join(n.split("/")[:-1]) + "/" + ten
        if ung not in theo_dg:
            c = theo_ten.get(ten, [])
            if len(c) != 1:
                vande["thiếu ảnh" if not c else "ảnh mơ hồ"] += 1; hist.append(desc); continue
            ung = c[0]; vande["ảnh lấy theo tên tệp"] += 1
        if (eid, sid) in khoa: vande["trùng khoá (episode, step)"] += 1; continue
        khoa.add((eid, sid))
        b = zf.read(ung); rel = f"images/aitz_{eid}_{sid}.png"
        with open(f"{D}/{rel}", "wb") as f: f.write(b)
        W, H = Image.open(f"{D}/{rel}").size; sizes[f"{W}x{H}"] += 1
        at = int(s["result_action_type"]); t = L(s["result_touch_yx"]); l = L(s["result_lift_yx"])
        if at == 4:
            if math.dist(t, l) <= 0.04: act = {"action_type": "click", "x": round(t[1] * W, 1), "y": round(t[0] * H, 1)}
            else: act = {"action_type": "scroll", "touch_yx": t, "lift_yx": l}
        else:
            act = {"action_type": {3: "input_text", 5: "navigate_back", 6: "navigate_home", 7: "enter", 10: "status_complete", 11: "status_impossible"}.get(at, f"t{at}"),
                   "text": s.get("result_action_text", "")}
        P = L(s.get("ui_positions") or "[]")
        boxes = [[p[1], p[0], p[1] + p[3], p[0] + p[2]] for p in P]   # [y,x,h,w] px → [x1,y1,x2,y2]
        ra.append({"episode_id": eid, "step_id": sid, "image": rel, "goal": s["instruction"], "history": list(hist),
                     "target_instruction": desc, "action": act, "w": W, "h": H, "category": nhom, "boxes": boxes,
                     "ui_text": L(s.get("ui_text") or "[]"), "ui_types": L(s.get("ui_types") or "[]"),
                     "trung_test": {"episode": eid in test_ep, "muc_tieu": s["instruction"].strip().lower() in test_goal,
                                    "anh": hashlib.md5(b).hexdigest() in test_md5}})
        st[act["action_type"]] += 1; cat[nhom] += 1
        if not desc: vande["câu rỗng"] += 1
        hist.append(desc)
    return ra
so_json = 0
for n, ep in doc_json("train"):
    so_json += 1
    try: recs.extend(doc_tac_vu(n, ep))
    except Exception as e: bo(n, e, json.dumps(ep[:1]).encode())
ghi("train: đọc được", so_json, "tệp json · bỏ", len(hong)); assert len(hong) <= 0.02 * (so_json + len(hong)), "quá nhiều tác vụ hỏng, dừng để xem"
zf.close(); os.remove(Z)
with open(f"{D}/train.jsonl", "w", encoding="utf-8") as f:
    for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
taps = [r for r in recs if r["action"]["action_type"] == "click"]
st = collections.Counter(r["action"]["action_type"] for r in recs); cat = collections.Counter(r["category"] for r in recs)   # đếm lại, không tính tác vụ bị bỏ
tk = {"tac_vu": len({r["episode_id"] for r in recs}), "buoc": len(recs), "buoc_cham": len(taps), "loai": dict(st), "nhom": dict(cat),
      "van_de": dict(vande), "tac_vu_bo": hong, "co_anh": sizes.most_common(10),
      "trung_test_buoc": {k: sum(r["trung_test"][k] for r in recs) for k in ("episode", "muc_tieu", "anh")},
      "trung_test_tac_vu": {k: len({r["episode_id"] for r in recs if r["trung_test"][k]}) for k in ("episode", "muc_tieu", "anh")},
      "cham_trong_khung": sum(any(b[0] <= r["action"]["x"] <= b[2] and b[1] <= r["action"]["y"] <= b[3] for b in r["boxes"]) for r in taps),
      "do_dai_cau_tb": round(sum(len(r["target_instruction"].split()) for r in recs) / max(1, len(recs)), 2)}
json.dump(tk, open(f"{OUT}/thong_ke.json", "w"), ensure_ascii=False, indent=1)
for k, v in tk.items(): ghi(k, v)
vd = collections.defaultdict(list)
for r in recs:
    a = r["action"]["action_type"]
    if len(vd[a]) < 8: vd[a].append(r["target_instruction"][:110])
for a, v in vd.items():
    for c in v: ghi("  ví dụ", a, "|", c)
sh(f"cp {D}/train.jsonl {OUT}/")

# --- OCR: cùng luật với bản test (bỏ độ tin cậy < 0,5; lưới 3x3 chữ tiếng Việt)
COLS = ["bên trái", "giữa", "bên phải"]; ROWS = ["trên đỉnh", "giữa màn", "dưới đáy"]
def zone(cx, cy, w, h): return f"{ROWS[min(int(cy / h * 3), 2)]}, {COLS[min(int(cx / w * 3), 2)]}"
def may_ocr():
    os.environ["OMP_NUM_THREADS"] = "1"
    from rapidocr_onnxruntime import RapidOCR
    try: return RapidOCR(intra_op_num_threads=1)
    except TypeError: return RapidOCR()
def doc_anh(ocr, r):
    res, _ = ocr(f"{D}/{r['image']}"); w, h = r["w"], r["h"]; items = []
    for box, txt, conf in (res or []):
        cx = sum(q[0] for q in box) / 4; cy = sum(q[1] for q in box) / 4; t = (txt or "").strip()
        if len(t) < 1 or float(conf) < 0.5: continue
        items.append({"text": t, "cx": round(cx), "cy": round(cy), "zone": zone(cx, cy, w, h)})
    return {"image": r["image"], "w": w, "h": h, "items": items}
def lam(args):
    k, n = args; ocr = may_ocr(); loi = 0
    with open(f"{D}/ocr.part{k}.jsonl", "a", encoding="utf-8") as f:
        for i, r in enumerate(recs):
            if i % n != k: continue
            if gio() > TRAN_H: return k, loi, "chạm trần giờ"
            try: o = doc_anh(ocr, r)
            except Exception: loi += 1; continue
            f.write(json.dumps(o, ensure_ascii=False) + "\n"); f.flush()
    return k, loi, "xong"
def thu_ocr(ds):
    o = may_ocr(); return [len(doc_anh(o, r)["items"]) for r in ds]
from multiprocessing import Pool
with Pool(1) as p1: so = p1.apply(thu_ocr, (recs[:: max(1, len(recs) // 12)][:12],))   # tiến trình con, tránh fork sau khi đã nạp onnxruntime
ghi("thử OCR 12 ảnh, số dòng chữ:", so); assert sum(v > 0 for v in so) >= 8, "OCR gần như không đọc được gì, dừng"
dung = threading.Event()
def nhip():
    while not dung.wait(120):
        c = sum(sum(1 for _ in open(p)) for p in glob.glob(f"{D}/ocr.part*.jsonl"))
        print(f"  {gio():5.2f} h · OCR {c}/{len(recs)}", flush=True)
try:
    N = os.cpu_count() or 4; ghi("OCR", len(recs), "ảnh ·", N, "tiến trình")
    with Pool(N) as pool:
        threading.Thread(target=nhip, daemon=True).start()
        for kq in pool.imap_unordered(lam, [(k, N) for k in range(N)]): ghi("mảnh", kq)
except Exception:
    ghi("OCR LỖI:\n" + traceback.format_exc())
dung.set()
co, trong = set(), 0
with open(f"{D}/ocr.jsonl", "w", encoding="utf-8") as w:
    for p in sorted(glob.glob(f"{D}/ocr.part*.jsonl")):
        for l in open(p, encoding="utf-8"):
            o = json.loads(l)
            if o["image"] not in co: co.add(o["image"]); trong += not o["items"]; w.write(l)
for p in glob.glob(f"{D}/ocr.part*.jsonl"): os.remove(p)
ghi("OCR có", len(co), "/", len(recs), "ảnh · không ra chữ", trong, "· ĐỦ" if len(co) == len(recs) else "· CHƯA ĐỦ")
sh(f"cp {D}/ocr.jsonl {OUT}/ && cd /kaggle/temp && zip -0 -qr {OUT}/aitz_train.zip aitz_train && ls -la {OUT}")
ghi("KẾT THÚC")
