# -*- coding: utf-8 -*-
"""Z1 · gọi bộ trỏ UGround-V1-2B trên cặp (ảnh, câu) duy nhất. Bộ trỏ chỉ thấy ảnh gốc và câu; không thấy log, hộp hay hướng ép."""
import json, sys, time
from pathlib import Path
from z1_data import Stop


def cap(gen_text, base, L):
    """Cặp (khoá, câu) duy nhất cần điểm; câu rỗng không gọi."""
    return sorted({(k, s) for (_, k, _), s in gen_text.items() if s} | {(k, base[k]) for k in L if base[k]})


def cu(Q, can):
    """Điểm cũ (UGround-V1-2B, cùng ảnh, trùng câu từng ký tự): {(khoá, câu): [x, y] đã làm tròn 0,1 px}."""
    out = {}
    for q in Q:
        for k, r in q.items():
            if "sent" in r and (k, r["sent"]) in can:
                p = r.get("pred_xy")
                if out.setdefault((k, r["sent"]), p) != p:
                    raise Stop(f"ĐIỂM CŨ TỰ MÂU THUẪN tại {k}")
    return out


def quy(p, img_wh, wh):
    """Toạ độ trên ảnh → hệ toạ độ của hộp (w×h trong bản ghi)."""
    return None if p is None else [p[0] * wh[0] / img_wh[0], p[1] * wh[1] / img_wh[1]]


def cham(point, mo_anh, wh, viec, old, fp, n_kiem=20, log=print):
    """point(img, câu) → toạ độ trên ảnh hoặc None. Gọi lại n_kiem cặp cũ trước; trùng hết mới dùng lại điểm cũ."""
    from z1_model import read_rows
    kf = lambda r: ((r["episode_id"], r["step_id"]), r["sent"])
    da = read_rows(fp, kf)
    chung = [v for v in viec if v in old]
    lech = 0
    for k, s in chung[:n_kiem]:
        im = mo_anh(k)
        p, c = point(im, s), old[k, s]
        lech += (p is None) != (c is None) or (p is not None and max(abs(p[0] - c[0]), abs(p[1] - c[1])) > .11)
    dung = bool(chung) and lech == 0
    log(f"[điểm cũ] trùng cặp {len(chung)} · gọi lại {min(n_kiem, len(chung))} · lệch {lech} · dùng lại {dung}", flush=True)
    t0, n = time.time(), 0
    with open(fp, "a", encoding="utf-8") as f:
        for i, v in enumerate(viec, 1):
            if v in da:
                continue
            k, s = v
            im = mo_anh(k)
            la = dung and v in old
            p = old[v] if la else point(im, s)
            f.write(json.dumps(dict(episode_id=k[0], step_id=k[1], sent=s, diem=quy(p, im.size, wh[k]), nguon="cũ" if la else "mới"), ensure_ascii=False) + "\n")
            f.flush()
            n += not la
            if i % 25 == 0 or i == len(viec):
                g = (time.time() - t0) / max(n, 1)
                log(f"  chấm {i}/{len(viec)} · {g:.2f} s/lần gọi", flush=True)


def doc_diem(out):
    from z1_model import read_rows
    pts = {}
    for p in sorted(Path(out).glob("diem_*of*.jsonl")):
        for v, r in read_rows(p, lambda r: ((r["episode_id"], r["step_id"]), r["sent"])).items():
            if v in pts:
                raise Stop("CẶP TRÙNG giữa hai shard điểm")
            pts[v] = r["diem"]
    return pts


def uground(repo, path):
    sys.path.insert(0, str(Path(repo) / "harness"))
    import score_run
    return score_run.UGround(path).point
