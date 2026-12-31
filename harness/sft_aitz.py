# -*- coding: utf-8 -*-
"""SFT Qwen2.5-VL-3B từ mô hình gốc trên phần train của AitZ, cùng công thức S1 (report/112 §4, thesis bảng 4.1), hai GPU T4 (30/12/2026).

Giống S1: QLoRA NF4, LoRA r 8 / α 16 / dropout 0,05 trên đúng danh sách mô-đun của S1, tháp thị giác đóng băng, lô hiệu dụng 16, lr 1e-4,
cosine, khởi động 5%, 2 lượt duyệt, cắt gradient 1,0, câu nhắc `prompt_body` + SYS. Khác S1: fp16 (T4 không có bf16), chia mẫu cho hai tiến trình
rồi cộng gradient (mỗi tiến trình lô 1, mất mát lấy trung bình theo token của cả lô 16), không dùng LLaMA-Factory.

  torchrun --nproc_per_node 2 sft_aitz.py --data D --cau-hinh D/adapter_s1_seed101 --out O [--resume] [--tran-h 10.5]
  torchrun --nproc_per_node 2 sft_aitz.py --data D --cau-hinh ... --out /tmp/p --probe [--no-gc]      # đo VRAM và tốc độ
D: train.jsonl (episode_id, step_id, image, goal, history, target_instruction) · ocr.jsonl · images/
"""
import argparse, glob, json, math, os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_branch_data import SYS, prompt_body   # noqa: E402

BASE = "Qwen/Qwen2.5-VL-3B-Instruct"
PIX = dict(min_pixels=200704, max_pixels=1003520)
T0 = float(os.environ.get("T_NB", time.time()))


def thu_tu(n, epochs, lo, seed):
    """Thứ tự mẫu cho cả lượt: mỗi lượt duyệt xáo lại, bỏ phần dư không đủ một lô."""
    ra = []
    for e in range(epochs):
        p = list(range(n)); random.Random(seed * 100 + e).shuffle(p)
        ra += p[: n // lo * lo]
    return ra


class DuLieu:
    """Trả về mẫu đã mã hoá; nhãn chỉ là câu đích + <|im_end|>."""
    def __init__(self, rows, ocr, goc, chi_so, proc):
        self.r, self.o, self.g, self.i, self.p = rows, ocr, goc, chi_so, proc

    def __len__(self):
        return len(self.i)

    def __getitem__(self, j):
        from PIL import Image
        r = self.r[self.i[j]]
        body = prompt_body({"goal": r["goal"], "history": r.get("history") or []}, self.o.get(r["image"]))
        msg = [{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "\n" + body}]}]
        text = self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        dich = self.p.tokenizer(r["target_instruction"].strip() + "<|im_end|>", add_special_tokens=False)["input_ids"]
        img = Image.open(os.path.join(self.g, r["image"])).convert("RGB")
        inp = dict(self.p(text=[text + r["target_instruction"].strip() + "<|im_end|>"], images=[img], return_tensors="pt"))
        k = len(dich)
        assert inp["input_ids"][0, -k:].tolist() == dich, "⛔ token câu đích đổi khi nối vào câu nhắc"
        return inp, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--cau-hinh", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=2); ap.add_argument("--lo", type=int, default=16); ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--seed", type=int, default=101); ap.add_argument("--save-every", type=int, default=100); ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--tran-h", type=float, default=0); ap.add_argument("--resume", action="store_true")
    ap.add_argument("--probe", action="store_true"); ap.add_argument("--no-gc", dest="gc", action="store_false")
    ap.add_argument("--thu-tiny", default="", help="chỉ để kiểm trên CPU: tên mô hình tí hon")
    ap.add_argument("--max-steps", type=int, default=0, help="chỉ để kiểm: dừng sớm, lịch lr vẫn theo tổng thật")
    a = ap.parse_args()

    import torch, torch.distributed as dist
    from transformers import AutoProcessor, BitsAndBytesConfig, Qwen2_5_VLForConditionalGeneration, get_cosine_schedule_with_warmup
    from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
    rank, W = int(os.environ.get("RANK", 0)), int(os.environ.get("WORLD_SIZE", 1))
    gpu = torch.cuda.is_available(); dev = torch.device("cuda", rank) if gpu else torch.device("cpu")
    if gpu: torch.cuda.set_device(dev)
    if W > 1: dist.init_process_group("nccl" if gpu else "gloo")
    noi = lambda *x: print(*x, flush=True) if rank == 0 else None
    assert a.lo % W == 0; moi = a.lo // W

    rows = [json.loads(l) for l in open(f"{a.data}/train.jsonl", encoding="utf-8")]
    ocr = {o["image"]: o for o in map(json.loads, open(f"{a.data}/ocr.jsonl", encoding="utf-8"))}
    assert all(r["target_instruction"].strip() for r in rows), "⛔ có câu đích rỗng"
    assert not [r["image"] for r in rows if r["image"] not in ocr], "⛔ thiếu OCR"
    order = thu_tu(len(rows), a.epochs, a.lo, a.seed); tong = len(order) // a.lo
    noi(f"[dữ liệu] {a.data} · {len(rows)} bước · {len({r['episode_id'] for r in rows})} tác vụ · {tong} bước tối ưu · lô {a.lo} = {W} tiến trình × {moi}")
    if a.probe:           # 8 bước dài nhất rồi 8 bước ngẫu nhiên
        d = sorted(range(len(rows)), key=lambda i: -min(1280, ocr[rows[i]["image"]]["w"] * ocr[rows[i]["image"]]["h"] / 784) - len(prompt_body(rows[i], ocr[rows[i]["image"]])) / 2)[: 8 * a.lo]
        order = d + order[: 8 * a.lo]

    ten = a.thu_tiny or BASE; dt = torch.float16 if gpu else torch.float32
    proc = AutoProcessor.from_pretrained(ten, **({} if a.thu_tiny else PIX))
    kw = dict(dtype=dt)
    if gpu:
        kw.update(device_map={"": rank}, quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=dt, bnb_4bit_use_double_quant=True))
    torch.manual_seed(a.seed)          # mô hình tí hon để kiểm thiếu vài trọng số, chúng được khởi tạo ngẫu nhiên lúc nạp
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(ten, **kw); model.config.use_cache = False
    if a.gc: model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    c = json.load(open(f"{a.cau_hinh}/adapter_config.json", encoding="utf-8"))
    torch.manual_seed(a.seed)
    model = get_peft_model(model, LoraConfig(r=c["r"], lora_alpha=c["lora_alpha"], lora_dropout=c["lora_dropout"], bias="none", target_modules=c["target_modules"], task_type="CAUSAL_LM"))
    P = []
    for n, p in model.named_parameters():
        if p.requires_grad:
            assert "visual" not in n and "lora_" in n, f"⛔ tham số lạ đang học: {n}"
            p.data = p.data.float(); P.append(p)
    ntr = sum(p.numel() for p in P); noi(f"[LoRA] tham số học {ntr:,} · r {c['r']} · α {c['lora_alpha']} · dropout {c['lora_dropout']} · {ten}")
    assert a.thu_tiny or ntr == 14966784, "⛔ LoRA không cùng cỡ S1"
    if W > 1:
        for p in P: dist.broadcast(p.data, 0)          # hai tiến trình phải xuất phát cùng một LoRA
    opt = torch.optim.AdamW(P, lr=a.lr, weight_decay=0.0)
    sched = get_cosine_schedule_with_warmup(opt, math.ceil(0.05 * tong), tong)
    scaler = torch.amp.GradScaler("cuda", enabled=gpu)

    step = 0; os.makedirs(a.out, exist_ok=True)
    ck = sorted((d for d in glob.glob(f"{a.out}/checkpoint-*") if os.path.exists(f"{d}/state.pt") and os.path.exists(f"{d}/adapter_model.safetensors")), key=lambda d: int(d.rsplit("-", 1)[1]))
    if a.resume and ck:
        from safetensors.torch import load_file
        sd = load_file(f"{ck[-1]}/adapter_model.safetensors"); kq = set_peft_model_state_dict(model, sd, adapter_name="default")
        assert not [k for k in getattr(kq, "unexpected_keys", []) if "lora" in k], "⛔ khoá lạ khi nạp điểm lưu"
        S = torch.load(f"{ck[-1]}/state.pt", map_location="cpu", weights_only=False)
        assert S["n"] == len(rows) and S["tong"] == tong and S["W"] == W, "⛔ điểm lưu của tập dữ liệu hay cấu hình khác"
        opt.load_state_dict(S["opt"]); sched.load_state_dict(S["sched"]); step = S["step"]
        if gpu: scaler.load_state_dict(S["scaler"])
        nb = sum(p.norm().item() for n, p in model.named_parameters() if "lora_B" in n); noi(f"[nạp default] |lora_B| {nb:.4f}"); assert nb > 0
    noi("[tiếp từ]", ck[-1] if step else None)
    assert step or not ck or a.probe, "⛔ thư mục ra đã có điểm lưu mà không bật --resume"

    het = len(order) // a.lo
    if a.max_steps: het = min(het, a.max_steps)
    # mẫu của tiến trình này, từ bước đang đứng tới hết
    chi_so = [order[s * a.lo + rank + W * j] for s in range(step, het) for j in range(moi)]
    dl = iter(torch.utils.data.DataLoader(DuLieu(rows, ocr, a.data, chi_so, proc), batch_size=None, shuffle=False, num_workers=a.workers, prefetch_factor=8 if a.workers else None))

    def luu(ten_):
        if rank: return
        d = f"{a.out}/{ten_}"; model.save_pretrained(d)
        torch.save(dict(opt=opt.state_dict(), sched=sched.state_dict(), scaler=scaler.state_dict() if gpu else None, step=step, n=len(rows), tong=tong, W=W), f"{d}/state.pt")
        for c_ in sorted(glob.glob(f"{a.out}/checkpoint-*"), key=lambda d_: int(d_.rsplit("-", 1)[1]))[:-2]:
            import shutil; shutil.rmtree(c_)

    model.train(); b0, t0 = step, time.time(); bo_qua = 0; dai = 0
    if gpu: torch.cuda.reset_peak_memory_stats()
    while step < het:
        t1 = time.time(); torch.manual_seed(a.seed * 1_000_003 + step * W + rank)      # dropout lặp lại được khi chạy tiếp
        lo = [next(dl) for _ in range(moi)]
        ntok = torch.tensor([float(sum(k for _, k in lo))], device=dev)
        if W > 1: dist.all_reduce(ntok)
        tl = torch.zeros(1, device=dev)
        for inp, k in lo:
            dai = max(dai, inp["input_ids"].shape[1]); dich = inp["input_ids"][0, -k:].to(dev)
            inp = {x: v.to(dev) for x, v in inp.items()}; inp["pixel_values"] = inp["pixel_values"].to(dt)
            with torch.autocast("cuda", dtype=dt, enabled=gpu):
                lg = model(**inp, logits_to_keep=k + 1).logits[0, :-1]
            loss = torch.nn.functional.cross_entropy(lg.float(), dich, reduction="sum") / ntok[0]
            scaler.scale(loss).backward(); tl += loss.detach()
        if W > 1:
            for p in P: dist.all_reduce(p.grad)
            dist.all_reduce(tl)
        assert torch.isfinite(tl).item(), f"⛔ loss không hữu hạn ở bước {step}"
        scaler.unscale_(opt); gn = torch.nn.utils.clip_grad_norm_(P, 1.0).item()
        s0 = scaler.get_scale(); scaler.step(opt); scaler.update(); bo_qua += scaler.get_scale() < s0 if gpu else 0
        opt.zero_grad(set_to_none=True); sched.step(); step += 1
        noi(f"[bước] {step}/{tong} loss {tl.item():.4f} grad {gn:.3f} lr {sched.get_last_lr()[0]:.2e} {time.time()-t1:.2f}s · còn ~{(het-step)*(time.time()-t0)/max(1,step-b0)/3600:.2f} h")
        if a.probe and step in (8, 16) and rank == 0:
            v = torch.cuda.max_memory_allocated() / 2**30 if gpu else 0
            print(f"[probe] {'8 bước DÀI NHẤT' if step == 8 else '8 bước ngẫu nhiên'} · {(time.time()-t0)/8:.2f} s/bước · đỉnh VRAM {v:.2f} GiB · chuỗi dài nhất {dai} token · gc {a.gc}", flush=True)
            t0 = time.time(); dai = 0; b0 = step
        if a.probe: continue
        dung = torch.tensor([float(a.tran_h > 0 and time.time() - T0 > a.tran_h * 3600)], device=dev)
        if W > 1: dist.all_reduce(dung)
        if dung.item() or (step % a.save_every == 0 and step < het): luu(f"checkpoint-{step}")
        if dung.item(): noi(f"[chạm trần giờ] dừng ở bước {step}/{tong}, chạy tiếp bằng --resume"); break
    noi(f"[xong] {step}/{tong} bước · {(time.time()-t0)/60:.1f} phút · bước bị bỏ vì tràn số {bo_qua} · chuỗi dài nhất {dai}")
    if step == tong and not a.probe: luu("final"); noi("[ĐỦ]")
    elif a.max_steps and not a.probe: luu(f"checkpoint-{step}")
    if W > 1: dist.barrier(); dist.destroy_process_group()


if __name__ == "__main__":
    main()
