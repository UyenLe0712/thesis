# -*- coding: utf-8 -*-
"""Cổng L1, bước 2: chấm 9 câu mỗi câu nhắc rồi chọn câu đích cho ba nhánh SFT (người nghe · SPICE · CIDEr-D).

    python l1_chon.py diem --data <ds L1> --bundle <fgrb> --mau 'mau_s*.jsonl' --out diem.jsonl              # CPU (Java)
    python l1_chon.py nghe --data <ds L1> --bundle <fgrb> --diem diem.jsonl --out nghe_s0.jsonl --shard 0/2  # GPU
    python l1_chon.py chon --data <ds L1> --diem diem.jsonl --nghe 'nghe_s*.jsonl' --out <thư mục>           # CPU

Luật chọn (ghi trước khi có số, report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md §3). Ứng viên = câu greedy (k=0) + 8 mẫu
(k=1..8), bỏ câu rỗng, câu trùng giữ k nhỏ nhất. Cổng chung F = đúng loại thao tác (`canon_action`, strict_back) ∧ không đảo
nghĩa bật/tắt so với câu chuẩn.
  spice : trong F, SPICE cao nhất (hoà lấy k nhỏ).
  cider : trong F, CIDEr-D cao nhất (df từ 4.000 câu chuẩn của p1_train_rows, như lượt GRPO + CIDEr-D).
  nghe  : bước chạm: trong F, câu SPICE cao nhất mà người nghe (Qwen2.5-VL-3B gốc, đóng băng, câu nhắc `diem`, độ phân giải
          policy — biến thể L0 chọn) trỏ trúng theo đúng tiêu chí exec (`score_step`). Người nghe đọc lần lượt theo SPICE giảm
          dần, dừng ở câu đầu tiên trúng. Bước không chạm: như spice.
  F rỗng (hoặc, ở nhánh nghe, không câu chạm nào trúng) ⇒ bỏ câu nhắc khỏi nhánh đó.
"""
import argparse, glob, json, os, sys, time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metric_exec as M  # noqa: E402

TAP = ("click", "long_press")


def doc(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def doc_nhieu(mau):
    out = []
    for p in sorted(glob.glob(mau)):
        out += doc(p)
    return out


def act_ok(s, g):
    return bool(s) and M.canon_action(s, strict_back=True) == M.canon_action(g, strict_back=True) and not M.toggle_conflict(s, g)


def ung_vien(d):
    """[(k, câu)] không rỗng, bỏ trùng giữ k nhỏ nhất."""
    seen, out = set(), []
    for k, s in enumerate([d["greedy"]] + d["mau"]):
        s = (s or "").strip()
        if s and s not in seen:
            seen.add(s); out.append((k, s))
    return out


def che_diem(a):
    import grpo_spice as GS
    from grpo_luoi import CiderD
    rows = doc_nhieu(a.mau)
    by = {d["key"]: d for d in rows}
    buoc = {b["key"]: b for b in doc(f"{a.data}/l1_buoc.jsonl")}
    assert set(by) == set(buoc), f"⛔ thiếu câu nhắc: có {len(by)} / {len(buoc)}"
    tr = doc(f"{a.bundle}/p1_train_rows.jsonl")
    refs = [(r.get("target_instruction") or "").strip() for r in tr if (r.get("target_instruction") or "").strip()]
    cd = CiderD(refs)
    print(f"[diem] {len(by)} câu nhắc · CIDEr-D df từ {len(refs)} câu chuẩn", flush=True)
    cap = [(k, s) for k in buoc for _, s in ung_vien(by[k])]
    print(f"[diem] {len(cap)} cặp (câu nhắc, câu) cần SPICE", flush=True)
    sp, t0, B = [], time.time(), 1500
    for i in range(0, len(cap), B):
        ch = cap[i:i + B]
        sp += GS.spice_batch([s for _, s in ch], [by[k]["gold"] for k, _ in ch])
        print(f"  SPICE {min(i + B, len(cap))}/{len(cap)} · {(time.time() - t0) / 60:.1f} phút", flush=True)
    SP = {c: v for c, v in zip(cap, sp)}
    # tự kiểm: câu chuẩn so với chính nó ⇒ SPICE ≈ 1
    tk = GS.spice_batch([buoc[k]["gold"] for k in list(buoc)[:5]], [buoc[k]["gold"] for k in list(buoc)[:5]])
    print(f"[tự kiểm] SPICE câu chuẩn với chính nó: {[round(x, 3) for x in tk]}", flush=True)
    assert all(x > 0.99 for x in tk)
    with open(a.out, "w", encoding="utf-8") as f:
        for k, b in buoc.items():
            d = by[k]
            assert d["gold"].strip() == b["gold"], f"⛔ câu chuẩn lệch ở {k}"
            C = [{"k": j, "s": s, "spice": round(SP[(k, s)], 6), "cider": round(cd.score(s, b["gold"]), 6), "act_ok": act_ok(s, b["gold"])}
                 for j, s in ung_vien(d)]
            f.write(json.dumps({"key": k, "action_type": b["action_type"], "gold": b["gold"], "ung_vien": C}, ensure_ascii=False) + "\n")
    print(f"[diem] ghi {a.out}", flush=True)


def thu_tu_nghe(d):
    C = [c for c in d["ung_vien"] if c["act_ok"]]
    return sorted(C, key=lambda c: (-c["spice"], c["k"]))


def che_nghe(a):
    from PIL import Image
    from l0_nghe import Qwen, CAU_NHAC, doc_so, QWEN
    buoc = {b["key"]: b for b in doc(f"{a.data}/l1_buoc.jsonl")}
    D = [d for d in doc(a.diem) if d["action_type"] in TAP]
    si, sn = map(int, a.shard.split("/"))
    D = [d for j, d in enumerate(D) if j % sn == si]
    da = {}
    if os.path.exists(a.out):
        for o in doc(a.out):
            da[(o["key"], o["s"])] = o
    print(f"[cấu hình] người nghe {QWEN} · câu nhắc diem · pix pol · dừng sau toạ độ · shard {a.shard}: {len(D)} bước chạm · "
          f"đã có {len(da)} lượt đọc", flush=True)
    mo = Qwen(QWEN, "pol", dung_som=True)
    t0, n, n_buoc = time.time(), 0, 0
    with open(a.out, "a", encoding="utf-8") as f:
        for d in D:
            b = buoc[d["key"]]
            img = None
            for c in thu_tu_nghe(d):
                o = da.get((d["key"], c["s"]))
                if o is None:
                    if img is None:
                        img = Image.open(f"{a.bundle}/{b['image']}").convert("RGB")
                    raw, hr, wr = mo.hoi(img, CAU_NHAC["diem"].format(s=c["s"]))
                    _, so = doc_so(raw)
                    pt = [so[0] * b["w"] / wr, so[1] * b["h"] / hr] if so else None
                    trung = bool(pt) and M.score_step(c["s"], b["gold"], tuple(pt), tuple(b["gold_xy"]), [tuple(x) for x in b["buttons"]],
                                                      (b["w"], b["h"]))["executable"]
                    o = {"key": d["key"], "k": c["k"], "s": c["s"], "raw": raw, "pt": pt, "trung": bool(trung)}
                    f.write(json.dumps(o, ensure_ascii=False) + "\n"); f.flush(); n += 1
                    if n % 25 == 0:
                        el = time.time() - t0
                        print(f"  {n} lượt đọc · {n_buoc}/{len(D)} bước · {el / n:.2f} s/lượt · còn ~{el / max(n_buoc, 1) * (len(D) - n_buoc) / 60:.0f} phút",
                              flush=True)
                if o["trung"]:
                    break
            n_buoc += 1
    print(f"xong {n} lượt đọc mới cho {len(D)} bước chạm → {a.out}", flush=True)


def che_chon(a):
    D = doc(a.diem)
    N = {}
    for o in doc_nhieu(a.nghe):
        N[(o["key"], o["s"])] = o
    assert len(D) == 1000
    os.makedirs(a.out, exist_ok=True)
    nhanh = {"nghe": [], "spice": [], "cider": []}
    tk = Counter()
    for d in D:
        F = [c for c in d["ung_vien"] if c["act_ok"]]
        if not F:
            tk["F_rong"] += 1
            continue
        c_sp = max(F, key=lambda c: (c["spice"], -c["k"]))
        c_cd = max(F, key=lambda c: (c["cider"], -c["k"]))
        nhanh["spice"].append((d, c_sp)); nhanh["cider"].append((d, c_cd))
        if d["action_type"] in TAP:
            tk["cham"] += 1
            c_ng = None
            for c in thu_tu_nghe(d):
                o = N.get((d["key"], c["s"]))
                assert o is not None, f"⛔ người nghe chưa đọc {d['key']} k={c['k']} (dừng sớm phải gặp câu trúng trước)"
                if o["trung"]:
                    c_ng = c; break
            tk["luot_doc"] += sum(1 for c in thu_tu_nghe(d) if (d["key"], c["s"]) in N)
            if c_ng is None:
                tk["cham_khong_trung"] += 1
                continue
            tk["cham_doi_so_voi_spice"] += c_ng["k"] != c_sp["k"]
            tk["cham_doi_so_voi_cider"] += c_ng["k"] != c_cd["k"]
            nhanh["nghe"].append((d, c_ng))
        else:
            nhanh["nghe"].append((d, c_sp))
    tom = {"dem": dict(tk)}
    for ten, L in nhanh.items():
        with open(f"{a.out}/dich_{ten}.jsonl", "w", encoding="utf-8") as f:
            for d, c in L:
                f.write(json.dumps({"key": d["key"], "dich": c["s"], "k": c["k"], "action_type": d["action_type"]}, ensure_ascii=False) + "\n")
        cham = [(d, c) for d, c in L if d["action_type"] in TAP]
        tom[ten] = {"n": len(L), "n_cham": len(cham), "la_greedy_%": round(100 * sum(c["k"] == 0 for _, c in L) / len(L), 1),
                    "trung_cau_chuan_%": round(100 * sum(c["s"] == d["gold"] for d, c in L) / len(L), 1),
                    "spice_tb": round(sum(c["spice"] for _, c in L) / len(L), 4), "cider_tb": round(sum(c["cider"] for _, c in L) / len(L), 4),
                    "so_tu_tb": round(sum(len(c["s"].split()) for _, c in L) / len(L), 2),
                    "theo_loai": dict(Counter(d["action_type"] for d, _ in L))}
    tom["cau_chuan_so_tu_tb"] = round(sum(len(d["gold"].split()) for d in D) / len(D), 2)
    json.dump(tom, open(f"{a.out}/chon_tom_tat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(tom, ensure_ascii=False, indent=1), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("che", choices=["diem", "nghe", "chon"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--bundle")
    ap.add_argument("--mau")
    ap.add_argument("--diem")
    ap.add_argument("--nghe")
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    a = ap.parse_args()
    {"diem": che_diem, "nghe": che_nghe, "chon": che_chon}[a.che](a)


if __name__ == "__main__":
    main()
