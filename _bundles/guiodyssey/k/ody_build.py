# GUIOdyssey phần test của random_split → định dạng tập kiểm của dự án (G1–G3 + số liệu cho G4,
# report/ACTION_GUIODYSSEY_30_12_2026.md). Chạy Kaggle CPU, có internet, không GPU.
# Ảnh lấy lẻ từ bộ zip nhiều phần bằng Range, kiểm CRC từng ảnh, không tải cả 86 GB.
# OCR: rapidocr_onnxruntime 1.4.4 trong venv Python 3.12, dừng nếu không tái lập 20/20 ảnh tập kiểm cũ (như acu_ocr144.py).
import os, sys, json, glob, time, struct, zlib, random, shutil, subprocess, collections, concurrent.futures as F, urllib.request as U
T0 = time.time(); WS = "/kaggle/working"; TMP = "/kaggle/temp"; os.makedirs(TMP, exist_ok=True)
O = f"{WS}/ody_test"; os.makedirs(f"{O}/images", exist_ok=True)
TOM = open(f"{WS}/tom_tat.txt", "a")
HAT, DICH, TRAN_H = 101, 1500, 10.5
REV = "61632d0f3f4d51d7e9561ce4f84347dd06b2019d"; HF = f"https://huggingface.co/datasets/hflqf88888/GUIOdyssey/resolve/{REV}"
LOAI_MAY = ("Pixel Tablet", "Pixel Fold")            # khác khổ màn hình điện thoại
def ghi(*a):
    s = f"[{(time.time()-T0)/3600:5.2f} h] " + " ".join(map(str, a)); print(s, flush=True); TOM.write(s + "\n"); TOM.flush()
def sh(c): ghi("$", c[:300]); r = subprocess.run(c, shell=True, capture_output=True, text=True); ghi((r.stdout + r.stderr)[-1200:]); return r.returncode
def tai(url, a=None, n=None):
    for lan in range(6):
        try:
            d = U.urlopen(U.Request(url, headers={"Range": f"bytes={a}-{a+n-1}"} if n else {}), timeout=90).read()
            assert n is None or len(d) == n, (url, a, n, len(d)); return d
        except Exception as e:
            loi = e; time.sleep(3 * 2 ** lan)
    raise RuntimeError(f"tải không được {url}: {loi!r}")

# ---- G3a: dựng OCR 1.4.4 và kiểm tái lập TRƯỚC, hỏng thì dừng sớm
V = f"{TMP}/v312"; PY = f"{V}/bin/python"
assert sh(f"{sys.executable} -m pip install -q uv") == 0
assert sh(f"uv venv -q -p 3.12 {V}") == 0, "DỪNG: không dựng được venv 3.12"
assert sh(f"uv pip install -q -p {PY} 'rapidocr_onnxruntime==1.4.4' pillow numpy") == 0, "DỪNG: không cài được 1.4.4"
sh(f"uv pip show -p {PY} rapidocr_onnxruntime onnxruntime | grep -E 'Name|Version'")
OCR_PY = r'''
import os, sys, json, time
os.environ["OMP_NUM_THREADS"] = "1"
from rapidocr_onnxruntime import RapidOCR
from PIL import Image
import numpy as np
COLS = ["bên trái", "giữa", "bên phải"]; ROWS = ["trên đỉnh", "giữa màn", "dưới đáy"]
zone = lambda cx, cy, w, h: f"{ROWS[min(int(cy / h * 3), 2)]}, {COLS[min(int(cx / w * 3), 2)]}"
root, imgs, out, han = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], float(sys.argv[4])
try: ocr = RapidOCR(intra_op_num_threads=1)
except TypeError: ocr = RapidOCR()
done = {json.loads(l)["image"] for l in open(out)} if os.path.exists(out) else set()
with open(out, "a", encoding="utf-8") as f:
    for rel in imgs:
        if rel in done: continue
        if time.time() > han: print("chạm trần giờ", flush=True); break
        im = Image.open(os.path.join(root, rel)).convert("RGB"); w, h = im.size
        try: res, _ = ocr(im)
        except Exception: res, _ = ocr(np.array(im))
        items = []
        for box, txt, conf in (res or []):
            xs = [p[0] for p in box]; ys = [p[1] for p in box]; cx, cy = sum(xs) / 4, sum(ys) / 4; t = (txt or "").strip()
            if len(t) < 1 or float(conf) < 0.5: continue
            items.append({"text": t, "cx": round(cx), "cy": round(cy), "zone": zone(cx, cy, w, h)})
        f.write(json.dumps({"image": rel, "w": w, "h": h, "items": items}, ensure_ascii=False) + "\n"); f.flush()
'''
open(f"{TMP}/ocr_one.py", "w").write(OCR_PY); HAN = T0 + TRAN_H * 3600
co = [p for p in glob.glob("/kaggle/input/**/kiem_ac/ocr.jsonl", recursive=True)]; assert co, "DỪNG: không thấy kiem_ac"
KA = os.path.dirname(co[0]); cu = {json.loads(l)["image"]: json.loads(l) for l in open(co[0])}
json.dump(sorted(cu), open(f"{TMP}/kiem.json", "w")); ghi("kiểm OCR trên", KA, len(cu), "ảnh"); assert len(cu) == 20
sh(f"{PY} {TMP}/ocr_one.py {KA} {TMP}/kiem.json {WS}/kiem_ocr.jsonl {HAN}")
moi = {json.loads(l)["image"]: json.loads(l) for l in open(f"{WS}/kiem_ocr.jsonl")}
tr = sum(k in moi and moi[k]["items"] == cu[k]["items"] for k in cu); ghi(f"[kiểm OCR] {tr}/20 ảnh trùng tuyệt đối")
assert tr == 20, "DỪNG: OCR 1.4.4 không tái lập tập kiểm cũ"

# ---- G1: chọn tác vụ (thứ tự xáo bằng hạt cố định, chỉ phụ thuộc danh sách split)
sp = json.loads(tai(f"{HF}/splits/random_split.json")); te = sorted(x.replace(".json", "") for x in sp["test"])
assert len(te) == 1666 and not set(te) & {x.replace(".json", "") for x in sp["train"]}, "split khác lúc thiết kế hoặc rò rỉ"
random.Random(HAT).shuffle(te)
PHIM = {"KEY_HOME": "navigate_home", "KEY_BACK": "navigate_back", "KEY_APPSELECT": "app_switch"}
def diem(v):
    """[[x1,y1],[x2,y2]] theo thang 0–1000 → hai điểm, hoặc None"""
    try: p = [(float(a), float(b)) for a, b in v]; return p if p else None
    except Exception: return None
def hanh_dong(s):
    a, i = s["action"], s.get("info")
    phim = next((PHIM[k] for k in PHIM if k in json.dumps(i)), None)
    if a in ("CLICK", "LONG_PRESS"):
        if phim: return {"action_type": phim}
        p = diem(i)
        if not p: return {"action_type": "khong_ro", "tho": i}
        return {"action_type": "click" if a == "CLICK" else "long_press", "x1000": p[0][0], "y1000": p[0][1]}
    if a == "SCROLL": return {"action_type": "scroll", "tho": i}
    if a == "TEXT" or a == "TYPE": return {"action_type": "input_text", "text": i}
    return {"action_type": {"COMPLETE": "status_complete", "INCOMPLETE": "status_impossible"}.get(a, a.lower())}
chon, bo, n_cham, dem = [], collections.Counter(), 0, 0
with F.ThreadPoolExecutor(12) as ex:
    while n_cham < DICH and dem < len(te):
        lo = te[dem:dem + 24]
        for eid, b in zip(lo, ex.map(lambda e: tai(f"{HF}/annotations/{e}.json"), lo)):
            if n_cham >= DICH: break
            dem += 1; e = json.loads(b); m = e["device_info"]["device_name"]
            if m in LOAI_MAY: bo[m] += 1; continue
            chon.append(e); n_cham += sum(hanh_dong(s)["action_type"] in ("click", "long_press") for s in e["steps"])
ghi("tác vụ đã duyệt", dem, "· chọn", len(chon), "· bỏ theo máy", dict(bo), "· bước chạm", n_cham); assert n_cham >= DICH
json.dump([e["episode_id"] for e in chon], open(f"{WS}/tac_vu_da_chon.json", "w"))

# ---- G2: mục lục zip64 của bộ nhiều phần rồi lấy lẻ từng ảnh
API = json.loads(tai(f"https://huggingface.co/api/datasets/hflqf88888/GUIOdyssey/tree/{REV}/screenshots"))
sc = {x["path"].split(".")[-1]: x["size"] for x in API}; ZB = f"{HF}/screenshots/screenshots."
tail = tai(ZB + "zip", sc["zip"] - 70000, 70000); j = tail.rfind(b"PK\x06\x07"); assert j >= 0
_, dk, off, nd = struct.unpack("<4sLQL", tail[j:j + 20]); ext = lambda k: "zip" if k == nd - 1 else f"z{k+1:02d}"
q = struct.unpack("<4sQ2H2L4Q", tai(ZB + ext(dk), off, 56)); assert q[0] == b"PK\x06\x06"
k, o, con, n_muc, cd = q[5], q[9], q[8], q[7], b""
while len(cd) < con:
    m = min(con - len(cd), sc[ext(k)] - o); cd += tai(ZB + ext(k), o, m); k += 1; o = 0
M, p = {}, 0
while p < len(cd):
    s = struct.unpack("<4s6H3L5H2L", cd[p:p + 46]); assert s[0] == b"PK\x01\x02"
    nl, xl, cl, d_, lo, cs, us = s[10], s[11], s[12], s[13], s[16], s[8], s[9]
    x = cd[p + 46 + nl:p + 46 + nl + xl]; a = 0
    while a + 4 <= len(x):
        t_, l_ = struct.unpack("<2H", x[a:a + 4]); v = x[a + 4:a + 4 + l_]; b = 0
        if t_ == 1:
            if us == 0xffffffff: us = struct.unpack("<Q", v[b:b + 8])[0]; b += 8
            if cs == 0xffffffff: cs = struct.unpack("<Q", v[b:b + 8])[0]; b += 8
            if lo == 0xffffffff: lo = struct.unpack("<Q", v[b:b + 8])[0]; b += 8
            if d_ == 0xffff: d_ = struct.unpack("<L", v[b:b + 4])[0]
        a += 4 + l_
    M[cd[p + 46:p + 46 + nl].decode().split("/")[-1]] = (s[4], s[7], cs, us, d_, lo, nl); p += 46 + nl + xl + cl
ghi("mục lục zip", len(M), "/", n_muc)
def lay(nm):
    cm, crc, cs, us, k, o, nl = M[nm]; can = cs + 30 + nl + 300; b = b""
    while len(b) < can and k < nd:
        m = min(can - len(b), sc[ext(k)] - o); b += tai(ZB + ext(k), o, m); k += 1; o = 0
    h = struct.unpack("<4s5H3L2H", b[:30]); assert h[0] == b"PK\x03\x04", nm
    st = 30 + h[9] + h[10]; d = b[st:st + cs]; assert len(d) == cs, nm
    d = zlib.decompress(d, -15) if cm == 8 else d; assert zlib.crc32(d) == crc and len(d) == us, nm; return d
from PIL import Image, ImageDraw
viec = [(e["episode_id"], int(s["step"]), s["screenshot"]) for e in chon for s in e["steps"]]
def mot(v):
    eid, sid, nm = v; rel = f"images/ody_{eid}_{sid}.png"
    if nm not in M: return v, None, "không có trong zip"
    try:
        with open(f"{O}/{rel}", "wb") as f: f.write(lay(nm))
        return v, Image.open(f"{O}/{rel}").size, None
    except Exception as ex_: return v, None, repr(ex_)[:160]
sizes, loi_anh = {}, []
with F.ThreadPoolExecutor(12) as ex:
    for i, (v, sz, er) in enumerate(ex.map(mot, viec), 1):
        if er: loi_anh.append([*v, er])
        else: sizes[v[:2]] = sz
        if i % 200 == 0: ghi("ảnh", i, "/", len(viec))
ghi("ảnh lấy được", len(sizes), "/", len(viec), "· lỗi", loi_anh[:5]); assert len(loi_anh) <= 0.01 * len(viec)

# ---- ghi bản ghi
recs, vd = [], collections.Counter()
for e in chon:
    hist = []; ti = e["task_info"]
    for s in sorted(e["steps"], key=lambda s: int(s["step"])):
        key = (e["episode_id"], int(s["step"])); cau = (s.get("low_level_instruction") or "").strip()
        if key in sizes:
            W, H = sizes[key]; act = hanh_dong(s)
            if "x1000" in act: act["x"] = round(act.pop("x1000") * W / 1000, 1); act["y"] = round(act.pop("y1000") * H / 1000, 1)
            b = s.get("sam2_bbox") or []; hop = [round(b[0]*W/1000, 1), round(b[1]*H/1000, 1), round(b[2]*W/1000, 1), round(b[3]*H/1000, 1)] if len(b) == 4 else None
            recs.append({"episode_id": key[0], "step_id": key[1], "image": f"images/ody_{key[0]}_{key[1]}.png", "goal": ti["instruction"],
                         "gold_instruction": cau, "action": act, "app": "+".join(ti["app"]), "category": ti["category"], "history": list(hist),
                         "app_seen_in_train": None, "w": W, "h": H, "may": e["device_info"]["device_name"], "boxes": [hop] if hop else []})
            if not cau: vd["câu rỗng"] += 1
            if W > H: vd["ảnh nằm ngang"] += 1
        hist.append(cau)
with open(f"{O}/test.jsonl", "w", encoding="utf-8") as f:
    for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
taps = [r for r in recs if r["action"]["action_type"] in ("click", "long_press")]
json.dump([[r["episode_id"], r["step_id"]] for r in taps], open(f"{O}/only_tap.json", "w"))
def trong(r): b = r["boxes"][0]; return b[0] <= r["action"]["x"] <= b[2] and b[1] <= r["action"]["y"] <= b[3]
dt = lambda r: (r["boxes"][0][2]-r["boxes"][0][0]) * (r["boxes"][0][3]-r["boxes"][0][1]) / (r["w"]*r["h"])
ch = [r for r in taps if r["boxes"]]; ds = sorted(dt(r) for r in ch); mau = collections.Counter(r["gold_instruction"].lower() for r in taps)
tk = {"rev": REV, "hat": HAT, "tac_vu": len(chon), "buoc": len(recs), "buoc_cham": len(taps), "cham_co_hop": len(ch),
      "loai": dict(collections.Counter(r["action"]["action_type"] for r in recs)), "may": dict(collections.Counter(r["may"] for r in taps)),
      "nhom": dict(collections.Counter(r["category"] for r in taps)), "bo_theo_may": dict(bo), "van_de": dict(vd), "loi_anh": loi_anh,
      "diem_trong_hop": sum(map(trong, ch)), "hop_qua_nua_man": sum(x > .5 for x in ds), "hop_qua_20pt_man": sum(x > .2 for x in ds),
      "dien_tich_hop_trung_vi": round(ds[len(ds)//2], 5), "tu_tb": round(sum(len(r["gold_instruction"].split()) for r in taps)/len(taps), 2),
      "app_khac_nhau": len({a for r in recs for a in r["app"].split("+")}), "cau_lap_nhieu": mau.most_common(12)}
json.dump(tk, open(f"{WS}/thong_ke.json", "w"), ensure_ascii=False, indent=1)
for a_, b_ in tk.items(): ghi(a_, b_)
# G4: 30 bước chạm lấy ngẫu nhiên, vẽ điểm chạm (đỏ) và hộp (xanh) để xem tay
xem = random.Random(HAT + 1).sample(ch, 30); json.dump(xem, open(f"{WS}/xem_30.json", "w"), ensure_ascii=False, indent=1)
for t in range(3):
    im = Image.new("RGB", (10 * 300, 660), "white")
    for i, r in enumerate(xem[t*10:t*10+10]):
        a = Image.open(f"{O}/{r['image']}").convert("RGB"); d = ImageDraw.Draw(a); lw = max(4, r["w"] // 150)
        d.rectangle(r["boxes"][0], outline=(0, 90, 255), width=lw); x, y = r["action"]["x"], r["action"]["y"]; R_ = r["w"] // 45
        d.ellipse([x-R_, y-R_, x+R_, y+R_], outline=(255, 0, 0), width=lw); a.thumbnail((292, 630)); im.paste(a, (i*300, 24)); ImageDraw.Draw(im).text((i*300+4, 6), str(t*10+i+1), fill="black")
    im.save(f"{WS}/xem_{t+1}.jpg", quality=88)

# ---- G3b: OCR mọi ảnh
imgs = [r["image"] for r in taps] + [r["image"] for r in recs if r["action"]["action_type"] not in ("click", "long_press")]   # bước chạm trước
NP = os.cpu_count() or 4; ghi("OCR", len(imgs), "ảnh ·", NP, "tiến trình"); ps = []
for k in range(NP):
    json.dump(imgs[k::NP], open(f"{TMP}/imgs{k}.json", "w"))
    ps.append(subprocess.Popen([PY, f"{TMP}/ocr_one.py", O, f"{TMP}/imgs{k}.json", f"{TMP}/ocr.part{k}.jsonl", str(HAN)], stdout=open(f"{WS}/ocr{k}.log", "a"), stderr=subprocess.STDOUT))
dem_ = lambda: sum(sum(1 for _ in open(p)) for p in glob.glob(f"{TMP}/ocr.part*.jsonl"))
i = 0
while any(p.poll() is None for p in ps):
    time.sleep(10); i += 1
    if i % 12 == 0: ghi("OCR", dem_(), "/", len(imgs))
co_ = {}
for p in glob.glob(f"{TMP}/ocr.part*.jsonl"):
    for l in open(p, encoding="utf-8"): x = json.loads(l); co_[x["image"]] = l
with open(f"{O}/ocr.jsonl", "w", encoding="utf-8") as f:
    for r in recs:
        if r["image"] in co_: f.write(co_[r["image"]])
ghi("OCR có", len(co_), "/", len(imgs), "· bước chạm thiếu", sum(r["image"] not in co_ for r in taps), "· ĐỦ" if len(co_) == len(imgs) else "· CHƯA ĐỦ")
for f in ("test.jsonl", "ocr.jsonl", "only_tap.json"): shutil.copy(f"{O}/{f}", f"{WS}/{f}")
sh(f"cd {WS} && zip -0 -qr ody_test.zip ody_test && rm -rf ody_test && ls -la {WS}")
ghi("KẾT THÚC")
