# -*- coding: utf-8 -*-
"""A3: phiếu kiểm mù bộ nhận diện eval-action-v1.
  python -B phieu_mu.py --repo REPO --tao                 -> phieu/phieu_mu.html (đưa người chấm) và doi_chieu/doi_chieu.json (giữ riêng)
  python -B phieu_mu.py --repo REPO --doc nhan.csv        -> đối chiếu bộ chấm ↔ người đọc, người đọc ↔ log
"""
import argparse, collections, csv, hashlib, html, json, os, random, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--tao", action="store_true"); ap.add_argument("--doc")
a = ap.parse_args(); sys.path.insert(0, f"{a.repo}/_bundles/ar_b_23_12")
import cham_dev as C
E = C.E; SEED = 20261223
TEP = {"SFT": "runs/sa_spice_v3/dev/a/dev_sftcont.jsonl", "M": "runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl", "AB": "runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl"}
NHAN = (*E.MA, E.UNKNOWN); DC = f"{H}/doi_chieu/doi_chieu.json"


def tao():
    assert not os.path.exists(DC), "phiếu đã tạo, không ghi đè"
    S = C.tu_dien(C.nap_split(a.repo, "dev")[0], "dev"); cap = collections.defaultdict(list)
    for t, p in TEP.items():
        for k, r in C.nap_du_doan(f"{a.repo}/{p}", S, t)[0].items():
            cap[k, (r["pred"] or "").strip()].append(t)
    ch = lambda s: E.chuan_hoa(s).rstrip(" .!"); D = {}
    for (k, y) in sorted(cap):
        x = E.phan_loai(y); D[k, y] = (S[k]["action"]["action_type"], x["ma"], list(x["co"]))
    kc = random.Random(f"{SEED}|chung").sample(sorted(D), 60); da = set(kc)
    lap = lambda k, y: bool(S[k].get("history")) and ch(y) != "" and ch(y) == ch(S[k]["history"][-1])
    N = {"Back hệ thống/nút Back": lambda k, y, l, m, c: "navigate_back" in (l, m) or "back_ui" in c,
         "cuộn/chạm": lambda k, y, l, m, c: "scroll" in (l, m) and {l, m} <= {"scroll", "click"},
         "nhấn giữ": lambda k, y, l, m, c: "long_press" in (l, m),
         "mở app": lambda k, y, l, m, c: "open_app" in (l, m),
         "chạm/nhập": lambda k, y, l, m, c: "input_text" in (l, m) and {l, m} <= {"input_text", "click"},
         "Wait/lặp lịch sử": lambda k, y, l, m, c: l == "wait" or m == "wait" or lap(k, y)}
    chon = [(x, "kiểm chung") for x in kc]
    for t, f in N.items():
        r = random.Random(f"{SEED}|{t}"); ung = [x for x in sorted(D) if x not in da and f(*x, *D[x])]
        khop, lech = [x for x in ung if D[x][0] == D[x][1]], [x for x in ung if D[x][0] != D[x][1]]
        n1 = min(5, len(khop)); n2 = min(10 - n1, len(lech)); n1 = min(10 - n2, len(khop))
        lay = r.sample(khop, n1) + r.sample(lech, n2); da |= set(lay); chon += [(x, t) for x in lay]
        print(f"{t}: ứng viên {len(ung)} (khớp log {len(khop)}, lệch {len(lech)}) · lấy {n1} khớp + {n2} lệch" + ("" if len(lay) == 10 else f" · THIẾU {10 - len(lay)}"))
    random.Random(f"{SEED}|tron").shuffle(chon); os.makedirs(f"{H}/phieu", exist_ok=True); os.makedirs(f"{H}/doi_chieu", exist_ok=True)
    B = [dict(id=f"C{i:03d}", khoa=list(k), cau=y, nhanh=cap[k, y], nhom=g, log=D[k, y][0], bo_cham=D[k, y][1], co=D[k, y][2]) for i, ((k, y), g) in enumerate(chon, 1)]
    json.dump(B, open(DC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hang = "".join(f"<tr data-id='{b['id']}'><td>{b['id']}</td><td class=c>{html.escape(C.che(b['cau'])) or '(câu trống)'}</td><td><select><option value=''>chọn</option>"
                   + "".join(f"<option>{n}</option>" for n in NHAN) + "</select></td>" + "".join(f"<td><label><input type=checkbox name={c}> {t}</label></td>" for c, t in
                   (("mo_ho", "mơ hồ"), ("nhieu", "nhiều thao tác"), ("back_ui", "nút back trên màn"))) + "</tr>\n" for b in B)
    open(f"{H}/phieu/phieu_mu.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Phiếu gán nhãn thao tác</title>
<style>body{{font:16px/1.45 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1c1c1c;background:#fff}}table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid #ddd;padding:8px;vertical-align:top}}
.c{{width:52%}}tr.x{{background:#eef6ee}}select,button{{font:inherit;padding:4px 8px}}#t{{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:2px solid #333}}label{{white-space:nowrap;font-size:14px}}</style>
<h1>Phiếu gán nhãn thao tác</h1><p>Đọc câu và chọn <b>thao tác đầu tiên câu yêu cầu</b>. Chỉ dựa vào chữ trong câu, không đoán thao tác lẽ ra phải làm.</p>
<ul><li>"Tap the back arrow" là <code>click</code>, đánh dấu thêm "nút back trên màn". "Go back" là <code>navigate_back</code>.</li>
<li>Không xác định được thì chọn <code>unknown</code>. Câu hiểu được hai cách thì vẫn chọn một nhãn và đánh dấu "mơ hồ".</li><li>Phiếu tự lưu trong trình duyệt. Xong thì bấm nút tải tệp CSV.</li></ul>
<div id=t><span id=d></span> <button id=b>Tải nhan.csv</button></div><table>{hang}</table>
<script>const K='phieu_ar2x2',R=[...document.querySelectorAll('tr[data-id]')];let S=JSON.parse(localStorage.getItem(K)||'{{}}');
const doc=r=>({{nhan:r.querySelector('select').value,...Object.fromEntries([...r.querySelectorAll('input')].map(i=>[i.name,+i.checked]))}});
function ve(){{let n=0;R.forEach(r=>{{const x=!!r.querySelector('select').value;r.className=x?'x':'';n+=x}});d.textContent='Đã chọn '+n+'/'+R.length}}
R.forEach(r=>{{const s=S[r.dataset.id];if(s){{r.querySelector('select').value=s.nhan;r.querySelectorAll('input').forEach(i=>i.checked=!!s[i.name])}}
r.addEventListener('change',()=>{{S[r.dataset.id]=doc(r);localStorage.setItem(K,JSON.stringify(S));ve()}})}});ve();
b.onclick=()=>{{const t='id,nhan,mo_ho,nhieu,back_ui\\n'+R.map(r=>{{const o=doc(r);return [r.dataset.id,o.nhan,o.mo_ho,o.nhieu,o.back_ui].join(',')}}).join('\\n');
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([t],{{type:'text/csv'}}));l.download='nhan.csv';l.click()}}</script></html>""")
    print("phiếu", len(B), "câu · sha256 đối chiếu", hashlib.sha256(open(DC, "rb").read()).hexdigest()[:16])


def doc():
    B = json.load(open(DC, encoding="utf-8")); N = {r["id"]: r for r in csv.DictReader(open(a.doc, encoding="utf-8-sig"))}
    assert set(N) <= {b["id"] for b in B} and all(r["nhan"] in ("", *NHAN) for r in N.values()), "ID hoặc nhãn lạ"
    for ten, X in (("mẫu kiểm chung", [b for b in B if b["nhom"] == "kiểm chung"]), ("mẫu soi lỗi (không dùng để ước lượng tỷ lệ lỗi)", [b for b in B if b["nhom"] != "kiểm chung"])):
        Y = [(b, N[b["id"]]["nhan"]) for b in X if N.get(b["id"], {}).get("nhan")]
        print(f"#### {ten}: có nhãn {len(Y)}/{len(X)}\n")
        for t, f in (("bộ chấm ↔ người đọc", "bo_cham"), ("log ↔ người đọc", "log")):
            lech = [(b, n) for b, n in Y if b[f] != n]; print(f"- {t}: khớp {len(Y) - len(lech)}/{len(Y)}")
            for lop in ("navigate_back", "scroll"):
                g = lambda p, q: sum((b[f] == lop) == p and (n == lop) == q for b, n in Y)
                print(f"  - {lop}: cả hai {g(1, 1)} · chỉ {t.split(' ↔')[0]} {g(1, 0)} · chỉ người đọc {g(0, 1)}")
            for b, n in lech[:10]:
                print(f"  - {b['id']}: \"{C.che(b['cau'])}\" · {t.split(' ↔')[0]} {b[f]} · người đọc {n}")


if a.tao: tao()
if a.doc: doc()
