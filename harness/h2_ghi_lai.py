# -*- coding: utf-8 -*-
"""H2 — viết lại lịch sử từ hai màn hình liền nhau (report/ACTION_H2_GHI_LAI_LICH_SU_13_12_2026.md).

Bộ phận ghi lại = S1 đã hoà + một LoRA mới cùng cỡ S1. Đầu vào: mục tiêu, chữ OCR của màn trước, ảnh màn t-1, ảnh màn t.
Đích: câu chuẩn của bước t-1. Khi sinh câu cho bước t, câu ghi lại thay câu mô hình tự viết trong ô lịch sử.

  python h2_ghi_lai.py dung  --train T --ocr O --anh DIR --cam dev.jsonl confirm.jsonl test.jsonl --out DS   # máy nhà, không GPU
  RANK=0 WORLD=2 python h2_ghi_lai.py train --data DS --merged M --adapter-s1 A --out O --gio 6.5        # chạy hai tiến trình
  python h2_ghi_lai.py ghi   --recs R --ocr O --anh DIR --merged M --adapter O/final --out ghi.jsonl --shard 0/2
  python h2_ghi_lai.py gen   --mode h2|self|gold --recs R --ocr O --anh DIR --merged M [--ghi ghi.jsonl ...] [--ckpt CK] --out P --shard 0/2
"""
import argparse, collections, json, math, os, random, sys, time, types

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_branch_data import prompt_body, SYS  # noqa: E402

SEED = 101
PX1, PX2 = 1003520, 602112          # trần điểm ảnh của màn trước và màn sau
SYS2 = ("Bạn nhìn hai ảnh màn hình điện thoại liền nhau, chụp trước và sau một thao tác, và viết MỘT câu ngắn bằng tiếng Anh "
        "nói đúng thao tác vừa thực hiện trên màn thứ nhất.")
DUOI = ("Ảnh 1 là màn trước khi thao tác, ảnh 2 là màn sau khi thao tác. "
        "Viết câu hướng dẫn của thao tác đã thực hiện trên ảnh 1.")
rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))


def than(goal, ocr_rec):
    """Phần chữ: cùng dòng mục tiêu và dòng OCR với câu nhắc của S1, chỉ thay dòng yêu cầu cuối, không có lịch sử."""
    return prompt_body({"goal": goal, "history": []}, ocr_rec).rsplit("\n", 1)[0] + "\n" + DUOI


def co(img, tran, san=200704, f=28):
    """Thu ảnh về bội của 28 trong khoảng điểm ảnh cho phép (cùng luật smart_resize của Qwen2.5-VL). Gọi lại lần hai thì không đổi."""
    from PIL import Image
    w, h = img.size
    H, W = max(f, round(h / f) * f), max(f, round(w / f) * f)
    if H * W > tran:
        b = math.sqrt(h * w / tran)
        H, W = max(f, math.floor(h / b / f) * f), max(f, math.floor(w / b / f) * f)
    elif H * W < san:
        b = math.sqrt(san / (h * w))
        H, W = math.ceil(h * b / f) * f, math.ceil(w * b / f) * f
    return img.resize((W, H), Image.BICUBIC)


def nap_ocr(p):
    return {o["image"]: o for o in rd(p)}


# ───────────────────────── dựng dữ liệu (máy nhà) ─────────────────────────
def _thu(v):
    src, dst, tran = v
    from PIL import Image
    if not os.path.exists(dst):
        co(Image.open(src).convert("RGB"), tran).save(dst + ".tmp", "PNG")
        os.replace(dst + ".tmp", dst)
    return os.path.getsize(dst)


def dung(a):
    from multiprocessing import Pool
    cam = {int(r["episode_id"]) for p in a.cam for r in rd(p)}
    T = {kh(r): r for r in rd(a.train)}
    cap = [k for k in sorted(T) if k[0] not in cam and (k[0], k[1] + 1) in T and (T[k]["target_instruction"] or "").strip()]
    random.Random(SEED).shuffle(cap)
    dem, chon = collections.Counter(), []
    for k in cap:
        if dem[k[0]] < 2:
            dem[k[0]] += 1
            chon.append(k)
        if len(chon) == a.n:
            break
    assert len(chon) == a.n and not {k[0] for k in chon} & cam
    ocr = nap_ocr(a.ocr)
    os.makedirs(f"{a.out}/images", exist_ok=True)
    viec, loai = [], collections.Counter()
    with open(f"{a.out}/cap.jsonl", "w", encoding="utf-8") as f:
        for e, s in chon:
            r, q = T[(e, s)], T[(e, s + 1)]
            assert r["image"] in ocr, r["image"]
            A, B = f"images/ep{e}_s{s}_a.png", f"images/ep{e}_s{s}_b.png"
            viec += [(os.path.join(a.anh, r["image"]), f"{a.out}/{A}", PX1), (os.path.join(a.anh, q["image"]), f"{a.out}/{B}", PX2)]
            loai[r["action"]["action_type"]] += 1
            f.write(json.dumps({"episode_id": e, "step_id": s, "a": A, "b": B, "than": than(r["goal"], ocr[r["image"]]),
                                "dich": r["target_instruction"].strip(), "loai": r["action"]["action_type"]}, ensure_ascii=False) + "\n")
    print(f"[dựng] {len(chon)} cặp · {len(dem)} tác vụ · cấm {len(cam)} tác vụ · loại {dict(loai.most_common())}", flush=True)
    t0, b = time.time(), 0
    with Pool(a.luong) as P:
        for i, z in enumerate(P.imap_unordered(_thu, viec, 8)):
            b += z
            if (i + 1) % 500 == 0:
                print(f"  ảnh {i+1}/{len(viec)} · {b/2**30:.2f} GiB · {(time.time()-t0)/60:.1f} phút", flush=True)
    print(f"[dựng] xong {len(viec)} ảnh · {b/2**30:.2f} GiB", flush=True)


# ───────────────────────── mô hình ─────────────────────────
def nap(merged):
    import grpo_spice as GS
    return GS.nap(types.SimpleNamespace(merged=merged, q4=False))


def vao(proc, hai_anh, text, dich=None):
    """Token hoá một cặp màn. Có `dich` thì nối câu đích + <|im_end|> và trả số token phải học."""
    msg = [{"role": "system", "content": SYS2},
           {"role": "user", "content": [{"type": "image"}, {"type": "image"}, {"type": "text", "text": "\n" + text}]}]
    p = proc.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
    inp = proc(text=[p], images=list(hai_anh), return_tensors="pt")
    assert inp["image_grid_thw"].shape[0] == 2, "⛔ câu nhắc không nhận đủ hai ảnh"
    if dich is None:
        return inp, 0
    du = proc(text=[p + dich + "<|im_end|>"], images=list(hai_anh), return_tensors="pt")
    a, b = inp["input_ids"][0].tolist(), du["input_ids"][0].tolist()
    assert b[:len(a)] == a, "⛔ token câu nhắc đổi khi nối câu đích"
    return du, len(b) - len(a)


# ───────────────────────── huấn luyện (mỗi GPU một tiến trình, gộp gradient qua gloo) ─────────────────────────
def train(a):
    import torch
    import torch.distributed as dist
    import torch.nn.functional as F
    from PIL import Image
    from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
    from safetensors.torch import load_file
    t00 = time.time()
    rank, world = int(os.environ.get("RANK", 0)), int(os.environ.get("WORLD", 1))
    if world > 1:
        os.environ.setdefault("MASTER_ADDR", "127.0.0.1")
        os.environ.setdefault("MASTER_PORT", "29531")
        dist.init_process_group("gloo", rank=rank, world_size=world)

    def gop(t, op="sum"):
        if world > 1:
            dist.all_reduce(t, op=dist.ReduceOp.SUM if op == "sum" else dist.ReduceOp.MIN)
        return t
    rows = rd(f"{a.data}/cap.jsonl")
    order = list(range(len(rows)))
    random.Random(SEED).shuffle(order)
    moi = a.moi_gpu * world
    tong = len(rows) // moi if not a.max_steps else a.max_steps
    print(f"[dữ liệu] {a.data}/cap.jsonl · {len(rows)} cặp · rank {rank}/{world} · {a.moi_gpu} cặp mỗi GPU mỗi bước · {tong} bước · "
          f"lr {a.lr} · trần {a.gio} h", flush=True)

    proc, model, dt = nap(a.merged)
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    s1 = json.load(open(os.path.join(a.adapter_s1, "adapter_config.json"), encoding="utf-8"))
    torch.manual_seed(SEED)
    model = get_peft_model(model, LoraConfig(r=s1["r"], lora_alpha=s1["lora_alpha"], lora_dropout=0.0, bias="none",
                                             target_modules=s1["target_modules"], task_type="CAUSAL_LM"))
    params = []
    for n, p in model.named_parameters():
        if p.requires_grad:
            assert "visual" not in n, f"⛔ tháp thị giác đang học: {n}"
            p.data = p.data.float()
            params.append(p)
    print(f"[LoRA mới] {sum(p.numel() for p in params):,} tham số học · r {s1['r']}", flush=True)
    opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.0)
    scaler = torch.amp.GradScaler("cuda", enabled=dt == torch.float16, init_scale=1024.0)

    def mat(r):
        hai = [co(Image.open(f"{a.data}/{r[x]}").convert("RGB"), t) for x, t in (("a", PX1), ("b", PX2))]
        inp, n = vao(proc, hai, r["than"], r["dich"])
        inp = {k: v.to(model.device) for k, v in inp.items()}
        inp["pixel_values"] = inp["pixel_values"].to(dt)
        with torch.autocast("cuda", dtype=dt):
            lo = model(**inp, logits_to_keep=n + 1, use_cache=False).logits
        assert lo.shape[1] == n + 1, f"⛔ logits_to_keep không có tác dụng: {lo.shape}"
        return F.cross_entropy(lo[0, :-1].float(), inp["input_ids"][0, -n:]), n, inp["input_ids"].shape[1]

    step, ck = 0, os.path.join(a.out, "checkpoint")
    if a.resume and os.path.exists(os.path.join(a.resume, "state.pt")):
        kq = set_peft_model_state_dict(model, load_file(os.path.join(a.resume, "adapter_model.safetensors")), adapter_name="default")
        assert not [k for k in getattr(kq, "unexpected_keys", []) if "lora" in k], "⛔ khoá lạ khi nạp điểm lưu"
        S = torch.load(os.path.join(a.resume, "state.pt"), map_location="cpu", weights_only=False)
        opt.load_state_dict(S["opt"]); scaler.load_state_dict(S["scaler"])
        step, tong = S["step"], S["tong"]
    print("[tiếp từ]", a.resume if step else None, "bước", step, flush=True)

    def luu(d):
        if rank == 0:
            model.save_pretrained(d)
            torch.save(dict(opt=opt.state_dict(), scaler=scaler.state_dict(), step=step, tong=tong), os.path.join(d, "state.pt"))

    # mẫu dài nhất trước: đo VRAM và kiểm nhãn
    model.train()
    dai = max(rows, key=lambda r: len(r["than"]) + len(r["dich"]))
    l, n, L = mat(dai)
    scaler.scale(l).backward()
    opt.zero_grad(set_to_none=True)
    print(f"[mẫu dài nhất] {L} token · học {n} token · loss {l.item():.3f} · đỉnh VRAM {torch.cuda.max_memory_allocated()/2**30:.2f} GiB", flush=True)

    def lr_o(s):
        return a.lr * ((s + 1) / 20 if s < 20 else 0.5 * (1 + math.cos(math.pi * min(1.0, (s - 20) / max(1, tong - 20)))))
    t0, b0, tb = time.time(), step, collections.deque(maxlen=50)
    while step < tong:
        t1, tl = time.time(), 0.0
        for j in range(a.moi_gpu):
            l, _, _ = mat(rows[order[(step * moi + rank * a.moi_gpu + j) % len(rows)]])
            if not torch.isfinite(l):
                raise SystemExit(f"⛔ loss không hữu hạn ở bước {step}")
            scaler.scale(l / a.moi_gpu).backward()
            tl += l.item() / a.moi_gpu
        if world > 1:
            g = torch.cat([p.grad.view(-1) for p in params]).cpu()
            gop(g)
            g /= world
            i = 0
            for p in params:
                p.grad.copy_(g[i:i + p.numel()].view_as(p))
                i += p.numel()
        for gr in opt.param_groups:
            gr["lr"] = lr_o(step)
        scaler.unscale_(opt)
        gn = torch.nn.utils.clip_grad_norm_(params, 1.0).item()
        scaler.step(opt)
        scaler.update()
        opt.zero_grad(set_to_none=True)
        step += 1
        v = gop(torch.tensor([tl, time.time() - t1])) / world
        tb.append(v[0].item())
        if rank == 0 and (step % 10 == 0 or step <= 5):
            s = (time.time() - t0) / (step - b0)
            print(f"  bước {step}/{tong} · loss {v[0].item():.3f} (TB 50 bước {sum(tb)/len(tb):.3f}) · |g| {gn:.2f} · lr {lr_o(step-1):.2e} · "
                  f"{s:.1f} s/bước · còn ~{s*(tong-step)/60:.0f} phút · VRAM {torch.cuda.max_memory_allocated()/2**30:.1f} GiB", flush=True)
        if step - b0 in (12, 100, 300) and a.gio:
            s = (time.time() - t0) / (step - b0)
            con = int((a.gio * 3600 - (time.time() - t00)) / s)
            moi_tong = int(gop(torch.tensor([min(tong, step + max(con, 1))]), "min").item())
            if moi_tong != tong:
                print(f"⚠️ {s:.1f} s/bước không đủ giờ: giảm từ {tong} xuống {moi_tong} bước ({moi_tong*moi} cặp)", flush=True)
                tong = moi_tong
        if step % 100 == 0 and step < tong:
            luu(ck)
    # hai tiến trình phải có cùng trọng số
    c = torch.tensor([sum(p.detach().double().abs().sum().item() for p in params)], dtype=torch.float64)
    d = gop(c.clone()) / world
    print(f"[kiểm đồng bộ] rank {rank} |θ| {c.item():.6f} · trung bình {d.item():.6f}", flush=True)
    assert abs(c.item() - d.item()) < 1e-6 * abs(d.item()), "⛔ hai GPU lệch trọng số"
    luu(os.path.join(a.out, "final"))
    print(f"[xong] {step - b0} bước · {step*moi} cặp · {(time.time()-t0)/60:.1f} phút · đỉnh VRAM {torch.cuda.max_memory_allocated()/2**30:.2f} GiB", flush=True)
    if world > 1:
        dist.barrier()
        dist.destroy_process_group()


# ───────────────────────── suy luận ─────────────────────────
def gan(model, d):
    from peft import PeftModel
    m = PeftModel.from_pretrained(model, d)
    B = [p.float().norm().item() for n, p in m.named_parameters() if "lora_B" in n]
    print(f"[nạp adapter] {d} · {len(B)} lora_B · |lora_B| TB {sum(B)/max(1,len(B)):.4f}", flush=True)
    assert B and sum(B) > 0, "⛔ adapter không nạp đúng"
    return m


def doc_recs(a):
    rows = sorted(rd(a.recs), key=kh)
    i, n = map(int, a.shard.split("/"))
    ep = set(sorted({r["episode_id"] for r in rows})[i::n])
    for r in rows:
        assert len(r.get("history") or []) == int(r["step_id"]), f"⛔ lịch sử chuẩn ở {kh(r)}"
    return [r for r in rows if r["episode_id"] in ep]


def noi_tiep(p):
    return {kh(d): d for d in rd(p)} if os.path.exists(p) else {}


def sinh(proc, model, inp, n):
    import torch
    L = inp["input_ids"].shape[1]
    with torch.no_grad():
        g = model.generate(**inp.to(model.device), max_new_tokens=n, do_sample=False, use_cache=True, temperature=None, top_p=None, top_k=None)
    return proc.decode(g[0][L:], skip_special_tokens=True).strip()


def ghi(a):
    from PIL import Image
    rows, ocr = doc_recs(a), nap_ocr(a.ocr)
    co_anh = {kh(r): r for r in rows}
    cap = [r for r in rows if (kh(r)[0], kh(r)[1] + 1) in co_anh]
    cap = cap[:a.n] if a.n else cap
    xong = noi_tiep(a.out)
    print(f"[dữ liệu] {a.recs} · phần {a.shard} · {len(rows)} bước · {len(cap)} cặp màn liền nhau · đã có {len(xong)}", flush=True)
    proc, model, _ = nap(a.merged)
    model = gan(model, a.adapter) if a.adapter else model
    model.eval()
    fo, t0, m = open(a.out, "a", encoding="utf-8"), time.time(), 0
    for i, r in enumerate(cap):
        if kh(r) in xong:
            continue
        q = co_anh[(kh(r)[0], kh(r)[1] + 1)]
        hai = [co(Image.open(os.path.join(a.anh, x["image"])).convert("RGB"), t) for x, t in ((r, PX1), (q, PX2))]
        inp, _ = vao(proc, hai, than(r["goal"], ocr.get(r["image"])))
        s = sinh(proc, model, inp, 64)
        fo.write(json.dumps({"episode_id": r["episode_id"], "step_id": r["step_id"], "ghi": s}, ensure_ascii=False) + "\n")
        fo.flush()
        m += 1
        if m % 25 == 0:
            s1 = (time.time() - t0) / m
            print(f"  ghi {i+1}/{len(cap)} · {s1:.2f} s/cặp · còn ~{s1*(len(cap)-i-1)/60:.0f} phút · {s[:70]!r}", flush=True)
    print(f"[xong] ghi lại {len(cap)} cặp", flush=True)


def gen(a):
    from PIL import Image
    rows, ocr = doc_recs(a), nap_ocr(a.ocr)
    co_anh = {kh(r) for r in rows}
    rows = rows[:a.n] if a.n else rows
    G = {kh(d): d["ghi"] for p in (a.ghi or []) for d in rd(p)}
    assert (a.mode == "h2") == bool(G), "⛔ --ghi chỉ đi với --mode h2"
    D = noi_tiep(a.out)
    P = {k: d["pred"] for k, d in D.items()}
    print(f"[dữ liệu] {a.recs} · phần {a.shard} · {len(rows)} bước · lịch sử {a.mode} · câu ghi lại {len(G)} · đã có {len(P)}", flush=True)

    def lich_su(r):
        e, k = kh(r)
        g = r.get("history") or []
        if a.mode == "gold":
            return list(g), ["chuan"] * k
        h, ng = [], []
        for j in range(k):
            if (e, j) not in co_anh:
                h.append(g[j]); ng.append("chuan")             # thiếu ảnh: câu chuẩn, đúng giao thức 26/10
            elif a.mode == "h2" and G.get((e, j)):
                h.append(G[(e, j)]); ng.append("ghi")
            else:
                h.append(P[(e, j)]); ng.append("tu")
        return h, ng
    proc, model, _ = nap(a.merged)
    if a.ckpt:
        model = gan(model, a.ckpt)
    else:
        print("[điểm lưu] KHÔNG gắn, đây là S1 hoà", flush=True)
    model.eval()
    fo, t0, m, dem = open(a.out, "a", encoding="utf-8"), time.time(), 0, collections.Counter()
    for i, r in enumerate(rows):
        if kh(r) in P:
            continue
        h, ng = lich_su(r)
        dem.update(ng[-3:])
        msg = [{"role": "system", "content": SYS},
               {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "\n" + prompt_body({"goal": r["goal"], "history": h}, ocr.get(r["image"]))}]}]
        text = proc.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        img = Image.open(os.path.join(a.anh, r["image"])).convert("RGB")
        s = sinh(proc, model, proc(text=[text], images=[img], return_tensors="pt"), 96)
        P[kh(r)] = s
        fo.write(json.dumps({"episode_id": r["episode_id"], "step_id": r["step_id"], "pred": s, "history": h, "nguon": ng}, ensure_ascii=False) + "\n")
        fo.flush()
        m += 1
        if m % 50 == 0:
            s1 = (time.time() - t0) / m
            print(f"  gen {a.mode} {i+1}/{len(rows)} · {s1:.2f} s/bước · còn ~{s1*(len(rows)-i-1)/60:.0f} phút · {s[:60]!r}", flush=True)
    print(f"[xong] {len(P)} câu · rỗng {sum(not v for v in P.values())} · nguồn ba câu cuối {dict(dem)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="lenh", required=True)
    q = sp.add_parser("dung")
    for f in ("--train", "--ocr", "--anh", "--out"):
        q.add_argument(f, required=True)
    q.add_argument("--cam", nargs="+", required=True); q.add_argument("--n", type=int, default=4000); q.add_argument("--luong", type=int, default=7)
    q = sp.add_parser("train")
    for f in ("--data", "--merged", "--adapter-s1", "--out"):
        q.add_argument(f, required=True)
    q.add_argument("--lr", type=float, default=1e-4); q.add_argument("--moi-gpu", type=int, default=2); q.add_argument("--max-steps", type=int, default=0)
    q.add_argument("--gio", type=float, default=0); q.add_argument("--resume", default="")
    for t in ("ghi", "gen"):
        q = sp.add_parser(t)
        for f in ("--recs", "--ocr", "--anh", "--merged", "--out"):
            q.add_argument(f, required=True)
        q.add_argument("--shard", default="0/1"); q.add_argument("--n", type=int, default=0)
        if t == "ghi":
            q.add_argument("--adapter", default="")
        else:
            q.add_argument("--mode", choices=("h2", "self", "gold"), required=True); q.add_argument("--ghi", nargs="*"); q.add_argument("--ckpt", default="")
    a = ap.parse_args()
    {"dung": dung, "train": train, "ghi": ghi, "gen": gen}[a.lenh](a)


if __name__ == "__main__":
    main()
