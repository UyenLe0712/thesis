# -*- coding: utf-8 -*-
"""AH1-2812-v1 · CLI. Không đối số thì chỉ in trợ giúp; không lệnh nào tự nối sang pha kế.

  audit      --repo R --out O                     đối chiếu §2 (thư viện chuẩn)
  selftest   --device cpu [--repo R] [--phan i/n] kiểm thử §4
  probe      --fixture --device cpu --out O       cả đường B1→B2→B3 trên mô hình giả
  probe      ... --approved-b1                    B1 thật: tối đa 9 khoá rồi dừng
  measure    ... --approved-b2                    B2 thật: M trên 999 khoá
  select     --repo R --run O                     B2: chốt W từng fold (CPU)
  replay     ... --approved-b3                    B3 thật: OWN và COMMON_MATCHED
  summarize  [--fixture] [--repo R] --run O       bảng và nhãn đọc kết quả
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ah1_data as D
from ah1_data import Stop

# Ngưỡng dừng kỹ thuật của B1, đặt trước khi có số thật. "tien_to" là logit thô, FP16.
GIOI_HAN = dict(lap_lai=0., tien_to=.5, lech_O=.01, he_so_lech=.05, cot=.01)


def viet(p, o):
    Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def a_audit(a):
    out = D.outside(a.out, a.repo)
    x = D.load(a.repo)
    rows = D.audit(x)
    out.mkdir(parents=True, exist_ok=True)
    viet(out / "audit.json", dict(hash=x["hash"], kiem=[dict(ten=t, ky_vong=e, thuc=r, kq=s) for t, e, r, s in rows], khoa={n: sorted(v) for n, v in x["tap"].items()},
                                  fold={f"{k[0]}_{k[1]}": f for k, f in sorted(x["fold"].items())}))
    for t, e, r, s in rows:
        print(f"{s:14} {t}: {r}" + ("" if s == "PASS" else f" · kỳ vọng {e}"))
    n = sum(r[3] != "PASS" for r in rows)
    print(f"[audit] {len(rows) - n}/{len(rows)} PASS")
    if n:
        raise Stop("DATA_MISMATCH: không chạy B; vẫn được chạy test giả độc lập")


def chuan_bi(a):
    """→ (R, task, manifest hash, cfg, out)"""
    import torch
    import ah1_chay as C
    cfg, out = dict(C.CFG), Path(a.out)
    if a.fixture:
        import ah1_gia
        torch.manual_seed(0)
        R = ah1_gia.RGia()
        task, ver = ah1_gia.tac_vu(R), dict(torch=torch.__version__)
    else:
        for n in ("repo", "data", "processor", "merged"):
            if not getattr(a, n):
                raise Stop(f"thiếu --{n}")
        D.outside(out, a.repo)
        import ah1_qwen
        task = D.task(a.repo)
        R, ver = ah1_qwen.nap(a, task)
    ms = D.manifest(out, dict(ma="AH1-2812-v1", fixture=bool(a.fixture), cfg=cfg, gioi_han=GIOI_HAN, kien_truc=C.kich_thuoc(R), khoa_B=D.sig(task["B"]), vao=task["hash"],
                              code=D.code_sha(), **ver), a.resume)
    print("[cấu hình] " + json.dumps(dict(cfg=cfg, lenh=a.lenh, fixture=bool(a.fixture), device=a.device, B=len(task["B"]), manifest=ms[:12])), flush=True)
    return R, task, ms, cfg, out


def shard(a, ks):
    i, n = (int(v) for v in a.shard.split("/"))
    return ks[i::n], f"{i}of{n}"


def b1(R, task, ms, cfg, out):
    import ah1_chay as C
    q = C.probe(R, task, cfg, out, GIOI_HAN)
    q["ms"] = ms
    viet(out / "probe.json", q)


def b2(a, R, task, ms, cfg, out):
    import ah1_chay as C
    ks, t = shard(a, task["B"])
    p = out / f"b2_{t}.jsonl"
    C.do_M(R, task, ks, p, ms, cfg, D.doc_nk([p] if p.exists() else [], ms, True))


def b_chon(task, ms, out):
    import ah1_sum as S
    r = D.doc_nk(out.glob("b2_*.jsonl"), ms)
    if set(r) != set(task["B"]):
        raise Stop(f"INCOMPLETE: B2 có {len(r)}/{len(task['B'])} khoá")
    if list(out.glob("b3_*.jsonl")):
        raise Stop("đã có B3; không chốt lại W")
    W = S.ngoai_fold({k: v["M"] for k, v in r.items()}, task["fold"])
    viet(out / "W.json", dict(ms=ms, fold=W))
    for f, v in W.items():
        print(f"[W] fold {f}: chọn trên {v['n_chon']} khoá ({v['hash_khoa_chon'][:12]}) · nguồn " + " ".join(map(str, v["W"])), flush=True)


def doc_W(out, ms):
    p = out / "W.json"
    if not p.exists():
        raise Stop("INCOMPLETE: chưa chốt W")
    w = json.loads(p.read_text(encoding="utf-8"))
    if w["ms"] != ms:
        raise Stop("INVALID: W thuộc manifest khác")
    return {int(f): v for f, v in w["fold"].items()}


def doc_probe(out, ms):
    p = out / "probe.json"
    if not p.exists():
        raise Stop("INCOMPLETE: chưa có probe.json")
    q = json.loads(p.read_text(encoding="utf-8"))
    if q.get("ms") != ms:
        raise Stop("INVALID: probe thuộc manifest khác")
    return q


def b3(a, R, task, ms, cfg, out):
    import ah1_chay as C
    Wf, q = doc_W(out, ms), doc_probe(out, ms)
    trung = all(r["J_grad_lech"] == 0 for r in q["khoa"])
    J = {k: v["J"] for k, v in D.doc_nk(out.glob("b2_*.jsonl"), ms).items()} if trung else None
    print(f"[B3] J_OFF {'dùng lại từ B2 (probe trùng tuyệt đối)' if trung else 'đo lại'}", flush=True)
    ks, t = shard(a, task["B"])
    p = out / f"b3_{t}.jsonl"
    C.replay(R, task, ks, {f: v["W"] for f, v in Wf.items()}, J, p, ms, cfg, D.doc_nk([p] if p.exists() else [], ms, True))


def a_b(a):
    co = dict(probe="approved_b1", measure="approved_b2", replay="approved_b3")[a.lenh]
    if a.fixture:
        if a.lenh != "probe":
            raise Stop("--fixture chỉ đi với probe và summarize")
    elif not getattr(a, co):
        raise Stop(f"CHƯA DUYỆT: nạp nền thật cần người dùng duyệt rồi mới thêm --{co.replace('_', '-')}")
    x = chuan_bi(a)
    if a.lenh == "probe":
        b1(*x)
    if a.lenh == "measure" or a.fixture:
        b2(a, *x)
    if a.fixture:
        b_chon(x[1], x[2], x[4])
    if a.lenh == "replay" or a.fixture:
        b3(a, *x)
    print("[xong] dừng ở đây", flush=True)


def mo_run(a):
    out = Path(a.run)
    m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    if m["fixture"] != bool(a.fixture):
        raise Stop("INVALID: nhầm dữ liệu giả với dữ liệu thật")
    if a.fixture:
        import ah1_gia
        return out, m, ah1_gia.tac_vu(ah1_gia.RGia())
    D.outside(out, a.repo)
    return out, m, D.task(a.repo)


def a_select(a):
    out, m, task = mo_run(a)
    b_chon(task, D.sha_file(out / "manifest.json"), out)


def a_sum(a):
    import ah1_sum as S
    out, m, task = mo_run(a)
    ms = D.sha_file(out / "manifest.json")
    q = doc_probe(out, ms)
    o = S.tong_ket(D.doc_nk(out.glob("b2_*.jsonl"), ms), doc_W(out, ms), D.doc_nk(out.glob("b3_*.jsonl"), ms), task, m["cfg"]["lam"], m["kien_truc"]["query_heads"], q["sigma_J"], a.boot)
    viet(out / "tong_ket.json", o)
    print("DỮ LIỆU GIẢ: chỉ kiểm đường ống, không nói gì về Qwen" if a.fixture else "TRAIN-v3, W chọn ngoài fold, tiền tố chuẩn; đơn vị nat/token, KHÔNG phải độ chính xác hay định vị")
    S.in_ra(o)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lenh", nargs="?", choices=["audit", "selftest", "probe", "measure", "select", "replay", "summarize"])
    for n in ("repo", "out", "run", "data", "processor", "merged", "merged-sha", "adapter"):
        p.add_argument(f"--{n}")
    p.add_argument("--device", default="cpu")
    p.add_argument("--shard", default="0/1")
    p.add_argument("--phan", default="0/1")
    p.add_argument("--boot", type=int, default=10000)
    for n in ("fixture", "resume", "approved-b1", "approved-b2", "approved-b3"):
        p.add_argument(f"--{n}", action="store_true")
    a = p.parse_args()
    if a.lenh is None:
        return p.print_help()
    if a.lenh == "selftest":
        import ah1_test
        return ah1_test.main(a.repo, a.phan)
    can = dict(audit=("repo", "out"), select=("run",), summarize=("run",)).get(a.lenh, ("out",)) + (("repo",) if a.lenh in ("select", "summarize") and not a.fixture else ())
    for n in can:
        if not getattr(a, n):
            raise Stop(f"thiếu --{n}")
    {"audit": a_audit, "select": a_select, "summarize": a_sum}.get(a.lenh, a_b)(a)


if __name__ == "__main__":
    main()
