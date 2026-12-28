# -*- coding: utf-8 -*-
"""Z1-2712-v1 · CLI. Không đối số thì chỉ in trợ giúp; không lệnh nào tự nối sang pha kế.

  audit      --repo R --out O                       đối chiếu §2 (thư viện chuẩn)
  selftest   --device cpu [--repo R]                kiểm thử §4
  pilot      --fixture --device cpu --out O         đường B trên dữ liệu giả
  pilot      --stage probe|extract|train|gen ...    đường B thật, cần cờ --approved-probe hoặc --approved-b
  score      ... --approved-score                   gọi UGround trên cặp (ảnh, câu) duy nhất
  summarize  [--fixture] --run O                    PairHit, KTC, trạng thái
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import z1_data as D
from z1_data import Stop


def a_audit(a):
    out = D.outside(a.out, a.repo)
    rows, xuat, _ = D.audit(a.repo)
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(xuat, ensure_ascii=False, indent=1), encoding="utf-8")
    for t, e, r, st in rows:
        print(f"{st:14} {t}: {r}" + ("" if st == "PASS" else f" · kỳ vọng {e}"))
    n = sum(r[3] != "PASS" for r in rows)
    print(f"[audit] {len(rows) - n}/{len(rows)} PASS · {out / 'audit.json'}")
    if n:
        raise Stop("DATA_MISMATCH: chỉ được chạy tiếp fixture, không chạy B")


def that(repo):
    """Tác vụ thật từ REPO; cấu trúc giống z1_fake.fixture()."""
    rows, xuat, x = D.audit(repo)
    if any(r[3] != "PASS" for r in rows):
        raise Stop("DATA_MISMATCH: không chạy B")
    T, E, tr, s, L = x["T"], x["E"], x["tr"], x["s"], sorted(x["s"]["L"])
    P = sorted(s["P"])
    t = dict(P=P, giu=set(L), splits=x["splits"], pkg=x["pkg"], view={k: dict(image=T[k]["image"], goal=T[k]["goal"], history=list(T[k].get("history") or [])) for k in P},
             grid={k: tr[k]["grid"] for k in P}, G={k: x["info"]["G"][k] for k in P}, D={k: x["info"]["N"][k] for k in L},
             gold={k: T[k]["target_instruction"].strip() for k in P}, base={k: tr[k]["text"] for k in P}, base_ids={k: tr[k]["ids"] for k in P},
             pos={k: tr[k]["pos"] for k in P}, box={k: (E[k]["box"], E[k]["box_neg"]) for k in L}, wh={k: (T[k]["w"], T[k]["h"]) for k in P}, Q=x["Q"],
             nhom=dict(L=L, S=sorted(s["S"]), H=sorted(s["H"]), **{f"fold {f}": he for f, (_, he) in enumerate(x["splits"])},
                       **{"hint G": [k for k in L if x["info"]["hint"][k] > 0], "nền không đạt Exec cũ": [k for k in L if not x["ex"][k]]}))
    return t, xuat["dau_kiem"], xuat["hash_vao"]


def a_pilot(a):
    import torch
    import z1_model as M
    torch.manual_seed(D.SEED)
    out = Path(a.out)
    if a.fixture:
        import z1_fake
        R, task = z1_fake.fixture()
        cfg = dict(M.CFG, lr=.02, epoch=40)                            # riêng cho dữ liệu giả
        ver, tap, gd = dict(fixture=True, torch=torch.__version__), {}, ["extract", "train", "gen"]
    else:
        co = a.approved_probe if a.stage == "probe" else a.approved_b
        if not co:
            raise Stop("CHƯA DUYỆT: nạp nền thật cần người dùng duyệt rồi mới thêm " + ("--approved-probe" if a.stage == "probe" else "--approved-b"))
        for n in ("repo", "data", "processor", "merged", "stage"):
            if not getattr(a, n):
                raise Stop(f"thiếu --{n}")
        D.outside(out, a.repo)
        import z1_qwen as Q
        task, tap, vao = that(a.repo)
        R, ver = Q.load_qwen(a, {task["view"][k]["image"] for k in task["P"]})
        cfg, gd = dict(M.CFG), [a.stage]
        ver["vao"] = vao
        if a.stage == "probe":
            Q.probe(R, task, lambda R: M.Head(R.W.shape[1], R.W.shape[1], "VIS").to(R.dev))
            print("[xong] probe đạt; dừng ở đây", flush=True)
            return
    sp = [[[list(k) for k in s] for s in f] for f in task["splits"]]
    ms = M.manifest(out, dict(ma="Z1-2712-v1", cfg=cfg, tap=tap, splits=sp, code=M.code_sha(), **ver), a.resume)
    print("[cấu hình] " + json.dumps(dict(cfg=cfg, stage=gd, device=a.device, P=len(task["P"]), L=len(task["giu"]))), flush=True)
    cp = out / "cache.pt"
    if "extract" in gd:
        if cp.exists():
            raise Stop(f"ĐÃ CÓ {cp}")
        torch.save(dict(manifest=ms, x=M.extract(R, task)), cp)
        print(f"[trích] {cp.stat().st_size / 2**20:.1f} MiB", flush=True)
    c = torch.load(cp, map_location="cpu", weights_only=True)
    if c["manifest"] != ms or set(c["x"]) != set(task["P"]):
        raise Stop("CACHE của lượt khác")
    if "train" in gd:
        M.train_all(R, c["x"], task, cfg, out, ms, a.device)
    if "gen" in gd:
        i, n = (int(v) for v in a.shard.split("/"))
        print("[sinh] cũ, mới =", M.gen_all(R, c["x"], task, cfg, out, ms, a.device, (i, n)), flush=True)
    if a.device.startswith("cuda"):
        print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)


def gom(run, fixture, repo):
    import z1_model as M
    if fixture:
        import z1_fake
        R, task = z1_fake.fixture()
    else:
        R, (task, *_) = None, that(repo)
    if not (Path(run) / "train.json").exists():
        raise Stop("INCOMPLETE: chưa có train.json")
    tj = json.loads((Path(run) / "train.json").read_text(encoding="utf-8"))
    ms = M.sha(Path(run) / "manifest.json")
    for f in range(D.NFOLD):
        for w in ("VIS", "XY"):
            if tj.get(f"{w}_{f}", {}).get("manifest") != ms:
                raise Stop(f"INCOMPLETE: {w}_{f} không thuộc manifest này")
    rows = M.read_gen(run, tj, task)
    return R, task, tj, rows, {k: r["text"] for k, r in rows.items()}


def a_score(a):
    if not a.approved_score:
        raise Stop("CHƯA DUYỆT: gọi UGround cần người dùng duyệt rồi mới thêm --approved-score")
    from PIL import Image
    import z1_score as C
    _, task, _, _, gen = gom(a.run, False, a.repo)
    L = task["nhom"]["L"]
    if len(gen) != 6 * len(L):
        raise Stop(f"INCOMPLETE: {len(gen)}/{6 * len(L)} câu")
    viec = C.cap(gen, task["base"], L)
    old = C.cu(task["Q"], set(viec))
    i, n = (int(v) for v in a.shard.split("/"))
    print(f"[chấm] cặp duy nhất {len(viec)} · có điểm cũ {len(old)} · phải gọi mới {len(viec) - len(old)}", flush=True)
    if a.count_only:
        return
    C.cham(C.uground(a.repo, a.uground), lambda k: Image.open(Path(a.data) / task["view"][k]["image"]).convert("RGB"), task["wh"], viec[i::n], old,
           Path(a.run) / f"diem_{i}of{n}.jsonl")


def a_sum(a):
    import z1_score as C
    import z1_sum as S
    R, task, tj, rows, gen = gom(a.run, a.fixture, a.repo)
    L = task["nhom"]["L"]
    if a.fixture:
        import z1_fake
        pts = {(k, s): z1_fake.fake_point(R, task["view"][k]["image"], s) for k, s in C.cap(gen, task["base"], L)}
        loai = lambda s: s.split()[0]
    else:
        pts = C.doc_diem(a.run)
        sys.path.insert(0, str(Path(a.repo) / "harness"))
        from metric_exec import canon_action
        loai = lambda s: canon_action(s, strict_back=True)
    r = S.report(S.table(L, gen, task["base"], pts, task["box"], loai), task["nhom"], task["pkg"], a.boot)
    r["trao_khong_doi_vector"] = sum(v["lech_trao"] == 0 for (n, _, _), v in rows.items() if n == "SHUFFLE")
    r["het_do_dai"] = {n: sum(v["het"] != "eos" for (m, _, _), v in rows.items() if m == n) for n in S.ARMS}
    r["hoc"] = {k: {f: v[f] for f in ("buoc", "n_hoc", "tham_so", "tham_so_nhan_gradient", "ce_tf_giu_lai", "sha")} |
                dict(loss=[v["log"][0]["loss"], v["log"][-1]["loss"]], ti_le_dh=v["log"][-1]["dh"] / v["log"][-1]["h"]) for k, v in tj.items()}
    (Path(a.run) / "tong_ket.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DỮ LIỆU GIẢ: chỉ kiểm bộ đếm" if a.fixture else "TRAIN-v3, ngoài fold của đầu mới; vùng bị ÉP, không phải kết quả tự chọn vùng")
    print(f"{'nhóm':24}{'n':>4} " + " ".join(f"{x:>16}" for x in ("BASE", "XY", "VIS", "SHUFFLE")) + "   VIS−XY [KTC95]        VIS−SHUFFLE [KTC95]")
    for n in task["nhom"]:
        if n in r:
            o = r[n]
            print(f"{n:24}{o['n']:>4} " + " ".join(f"{o['nhanh'][x]['pair']:>16.2f}" for x in ("BASE", "XY", "VIS", "SHUFFLE")) +
                  f"   {o['VIS-XY'][0]:+.2f} [{o['VIS-XY'][1]:+.2f}; {o['VIS-XY'][2]:+.2f}]   {o['VIS-SHUFFLE'][0]:+.2f} [{o['VIS-SHUFFLE'][1]:+.2f}; {o['VIS-SHUFFLE'][2]:+.2f}]")
    print("Trên L (%): " + " · ".join(f"{x}: " + " ".join(f"{f}={r['L']['nhanh'][x][f]:.1f}" for f in S.LOP) for x in ("BASE", "XY", "VIS", "SHUFFLE")))
    print("ĐỌC:", *r["doc_ket_qua"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lenh", nargs="?", choices=["audit", "selftest", "pilot", "score", "summarize"])
    for n in ("repo", "out", "run", "data", "processor", "merged", "adapter", "uground"):
        p.add_argument(f"--{n}")
    p.add_argument("--stage", choices=["probe", "extract", "train", "gen"])
    p.add_argument("--device", default="cpu")
    p.add_argument("--shard", default="0/1")
    p.add_argument("--boot", type=int, default=10000)
    for n in ("fixture", "resume", "approved-probe", "approved-b", "approved-score", "count-only"):
        p.add_argument(f"--{n}", action="store_true")
    a = p.parse_args()
    if a.lenh is None:
        return p.print_help()
    if a.lenh == "selftest":
        import z1_test
        return z1_test.main(a.repo)
    can = {"audit": ("repo", "out"), "pilot": ("out",), "score": ("repo", "data", "run", "uground"), "summarize": ("run",)}[a.lenh]
    if a.lenh == "summarize" and not a.fixture:
        can += ("repo",)
    for n in can:
        if not getattr(a, n) and not (a.lenh == "score" and a.count_only and n in ("data", "uground")):
            raise Stop(f"thiếu --{n}")
    {"audit": a_audit, "pilot": a_pilot, "score": a_score, "summarize": a_sum}[a.lenh](a)


if __name__ == "__main__":
    main()
