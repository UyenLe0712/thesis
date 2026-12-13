# -*- coding: utf-8 -*-
"""Cổng L0 (report/338 §4): dựng dữ liệu cho phép thử NGƯỜI NGHE trên 249 bước chạm C1 — chạy CPU máy nhà, 0 GPU.

    PYTHONIOENCODING=utf-8 ~/.venvs/thesis/bin/python harness/l0_dung.py

Đọc:
  runs/c1/exec8/c1data/c1_recs.jsonl   400 bước val (C1), thứ tự gốc
  runs/c1/exec8/c1preds/k{0..8}.jsonl  9 câu mỗi bước (k0 = greedy S1, k1..k8 = mẫu nhiệt độ 1,0)
  runs/c1/exec8/c1score/score_k*_raw.jsonl   điểm UGround từng câu (249 bước chạm)
  runs/c1/exec8/metric_tung_cau.json   SPICE / CIDEr-D từng câu (9 × 400)
  runs/c1/c1_picks.json                lựa chọn oracle SPICE của report/252
Ghi vào `_bundles/l0_nghe/ds/`:
  l0_buoc.jsonl   một dòng một bước chạm: ảnh, w/h, điểm vàng, tâm nút (Voronoi), hộp SoM + đáp án (Phi-4)
  l0_viec.jsonl   một dòng một câu DUY NHẤT cần người nghe đọc (gộp trùng trong cùng bước), có câu chuẩn
  images/         249 ảnh gốc
  + chép các tệp mã cần trên Kaggle.

Tự kiểm (dừng nếu sai): đủ 249 bước · greedy 63,45 · oracle SPICE 68,67 · oracle CIDEr-D 73,09 (report/252) ·
chấm lại `executable` của UGround từ `pred_xy` bằng tâm nút dựng ở đây khớp 2.241/2.241 tệp thô ⇒ đường chấm
dùng cho người nghe là đúng đường chấm exec.
"""
import hashlib, json, os, shutil, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "harness"))
import metric_exec as M
import score_run as SR
from som_build import ung_vien

C1 = f"{R}/runs/c1/exec8"
TA = f"{R}/harness/dg1_cache/train_ac"
DS = f"{R}/_bundles/l0_nghe/ds"
K = 9


def doc(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def main():
    os.makedirs(f"{DS}/images", exist_ok=True)
    recs = doc(f"{C1}/c1data/c1_recs.jsonl")
    assert len(recs) == 400
    preds = [doc(f"{C1}/c1preds/k{k}.jsonl") for k in range(K)]
    for k in range(K):
        assert [(p["episode_id"], p["step_id"]) for p in preds[k]] == [(r["episode_id"], r["step_id"]) for r in recs], k
    raws = [{(o["episode_id"], o["step_id"]): o for o in doc(f"{C1}/c1score/score_k{k}_raw.jsonl")} for k in range(K)]
    mt = json.load(open(f"{C1}/metric_tung_cau.json"))
    assert mt["ids"] == list(range(400))
    picks = json.load(open(f"{R}/runs/c1/c1_picks.json"))["picks"]
    assert len(picks) == 400

    tap_i = [i for i, r in enumerate(recs) if (r["episode_id"], r["step_id"]) in raws[0]]
    assert len(tap_i) == 249, len(tap_i)
    for k in range(K):
        assert set(raws[k]) == {(recs[i]["episode_id"], recs[i]["step_id"]) for i in tap_i}, k

    # ---- tự kiểm số của report/252 ----
    ex = lambda i, k: raws[k][(recs[i]["episode_id"], recs[i]["step_id"])]["executable"]
    greedy = sum(ex(i, 0) for i in tap_i) / 249
    o_spice = sum(ex(i, int(picks[i])) for i in tap_i) / 249

    def argmax_k(arr, i):
        best = 0
        for k in range(1, K):
            if arr[k][i] > arr[best][i]:
                best = k
        return best
    o_cider = sum(ex(i, argmax_k(mt["ciderD"], i)) for i in tap_i) / 249
    cuu = [i for i in tap_i if not ex(i, 0) and any(ex(i, k) for k in range(1, K))]
    print(f"[tự kiểm 252] greedy {greedy:.2%} · oracle SPICE {o_spice:.2%} · oracle CIDEr-D {o_cider:.2%} · "
          f"bước cứu được {len(cuu)}", flush=True)
    assert round(greedy * 100, 2) == 63.45 and round(o_spice * 100, 2) == 68.67 and round(o_cider * 100, 2) == 73.09
    assert len(cuu) == 39

    # ---- bước: tâm nút + hộp SoM ----
    buoc, n_khop, n_tong = [], 0, 0
    for i in tap_i:
        r = recs[i]
        assert r["action"]["action_type"] in ("click", "long_press") and "x" in r["action"]
        btn = SR.buttons_of(r)
        W, H = r["w"], r["h"]
        rel = f"episode_{r['episode_id']}_screenshot_{r['step_id']}.png"
        bx = ung_vien(rel, W, H)
        gx, gy = float(r["action"]["x"]), float(r["action"]["y"])
        dap = [j for j, b in enumerate(bx, 1) if b[0] <= gx <= b[2] and b[1] <= gy <= b[3]]
        # chấm lại UGround từ pred_xy bằng đúng tâm nút này ⇒ phải khớp tệp thô
        for k in range(K):
            o = raws[k][(r["episode_id"], r["step_id"])]
            pt = tuple(o["pred_xy"]) if o.get("pred_xy") else None
            s = M.score_step(o["sent"], r["gold_instruction"], pt, (gx, gy), btn, (W, H)) if o["sent"] else None
            ok = int(bool(s and s["executable"]))
            n_khop += ok == int(o["executable"]); n_tong += 1
        src = f"{TA}/{r['image']}"
        assert os.path.exists(src), src
        dst = f"{DS}/{r['image']}"
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
        buoc.append({"i": i, "episode_id": r["episode_id"], "step_id": r["step_id"], "image": r["image"], "w": W, "h": H,
                     "gold_xy": [gx, gy], "gold_instruction": r["gold_instruction"], "buttons": [list(b) for b in btn],
                     "boxes": bx, "dap_an": dap})
    print(f"[tự kiểm chấm] executable UGround tính lại khớp {n_khop}/{n_tong}", flush=True)
    assert n_khop == n_tong == 249 * K

    # ---- việc: câu duy nhất trong mỗi bước (câu chuẩn + 9 câu) ----
    viec, n_lan = [], 0
    for b in buoc:
        i = b["i"]
        cau = {}
        cau.setdefault(b["gold_instruction"], []).append("gold")
        for k in range(K):
            s = preds[k][i]["pred"] or ""
            n_lan += 1
            cau.setdefault(s, []).append(f"k{k}")
        for s, nguon in cau.items():
            viec.append({"id": f"j{len(viec):05d}", "episode_id": b["episode_id"], "step_id": b["step_id"], "sent": s, "nguon": nguon})
    n_rong = sum(1 for v in viec if not v["sent"].strip())
    with open(f"{DS}/l0_buoc.jsonl", "w", encoding="utf-8") as f:
        for b in buoc:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")
    with open(f"{DS}/l0_viec.jsonl", "w", encoding="utf-8") as f:
        for v in viec:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    so_bx = sorted(len(b["boxes"]) for b in buoc)
    print(f"[ghi] {len(buoc)} bước · {len(viec)} câu duy nhất (từ {n_lan} câu mô hình + 249 câu chuẩn; {n_rong} câu rỗng) · "
          f"hộp SoM trung vị {so_bx[len(so_bx)//2]}, max {so_bx[-1]} · bước có đáp án SoM {sum(bool(b['dap_an']) for b in buoc)}/249",
          flush=True)

    MA = ("l0_nghe.py", "l0_phan_tich.py", "metric_exec.py", "som_listener.py", "som_build.py")
    for f in MA:
        shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")
    # dữ liệu C1 cho phân tích chạy trên Kaggle
    C1F = ["c1data/c1_recs.jsonl", "metric_tung_cau.json"] + [f"c1preds/k{k}.jsonl" for k in range(K)] + \
          [f"c1score/score_k{k}_raw.jsonl" for k in range(K)]
    for f in C1F:
        os.makedirs(os.path.dirname(f"{DS}/c1/{f}"), exist_ok=True)
        shutil.copy2(f"{C1}/{f}", f"{DS}/c1/{f}")
    shutil.copy2(f"{R}/runs/c1/c1_picks.json", f"{DS}/c1/c1_picks.json")
    md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
    man = {f: md5(f"{DS}/{f}") for f in MA + ("l0_buoc.jsonl", "l0_viec.jsonl")}
    man.update({f"c1/{f}": md5(f"{DS}/c1/{f}") for f in C1F + ["c1_picks.json"]})
    json.dump(man, open(f"{DS}/md5.json", "w"), indent=1)
    print(f"[md5] {len(man)} tệp → {DS}/md5.json", flush=True)


if __name__ == "__main__":
    main()
