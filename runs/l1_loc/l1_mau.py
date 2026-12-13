# -*- coding: utf-8 -*-
"""Cổng L1, bước 1 (Kaggle T4): S1/101 sinh 1 câu greedy + 8 câu lấy mẫu cho đúng 1.000 câu nhắc của ck500.

    python l1_mau.py --bundle <fgrb-p1-bundle> --keys prompt_keys_ck500.json --out mau_s0.jsonl --shard 0/2
    python l1_mau.py ... --n 3 --out thu.jsonl                      # thử nhanh

Giống `c1_mau_s1.py` (nguồn của C1 và cổng L0): Qwen2.5-VL-3B + adapter S1/101 chưa hoà, fp16 trên T4, cùng ngân sách điểm
ảnh, max_new 96; greedy rồi 8 mẫu nhiệt độ 1,0 · top_p 1,0 · top_k 0. Câu nhắc lấy từ `grpo_spice.dung_hang` (đúng hàm
GRPO/SFT tiếp dùng), kiểm thứ tự khoá trùng ck500. In cấu hình thật sự dùng. Ghi dần, nối tiếp được theo khoá.
"""
import argparse, json, os, sys, time

os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grpo_spice as GS  # noqa: E402

BASE = "Qwen/Qwen2.5-VL-3B-Instruct"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--keys", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--max-new", type=int, default=96)
    a = ap.parse_args()

    rows, bo = GS.dung_hang(a.bundle, n=GS.N_PROMPT, seed=GS.SEED)
    assert [r["key"] for r in rows] == json.load(open(a.keys)), "⛔ tập câu nhắc khác ck500"
    si, sn = map(int, a.shard.split("/"))
    rows = [r for j, r in enumerate(rows) if j % sn == si]
    if a.n:
        rows = rows[:a.n]
    done = set()
    if os.path.exists(a.out):
        for l in open(a.out, encoding="utf-8"):
            try:
                done.add(json.loads(l)["key"])
            except (json.JSONDecodeError, KeyError):
                pass
    todo = [r for r in rows if r["key"] not in done]
    print(f"[dữ liệu] câu nhắc ck500 trùng thứ tự ✓ · bỏ {bo} · shard {a.shard}: {len(rows)} · đã có {len(done)} · còn {len(todo)}", flush=True)
    if not todo:
        print("Xong sẵn.", flush=True)
        return

    import torch
    import transformers
    from PIL import Image
    from peft import PeftModel
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    dt = torch.bfloat16 if torch.cuda.get_device_capability()[0] >= 8 else torch.float16
    kw = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): dt}
    proc = AutoProcessor.from_pretrained(BASE, **GS.PIX)
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(BASE, device_map={"": 0}, **kw)
    model = PeftModel.from_pretrained(model, os.path.join(a.bundle, "adapter_s1_seed101")).eval()
    samp = dict(do_sample=True, temperature=a.temp, top_p=1.0, top_k=0, repetition_penalty=1.0,
                num_return_sequences=a.k, max_new_tokens=a.max_new, use_cache=True)
    print(f"[cấu hình] dtype={dt} · PIX={GS.PIX} · greedy max_new={a.max_new} · lấy mẫu {samp} · transformers {transformers.__version__}", flush=True)

    torch.manual_seed(101 + si)
    t0 = time.time()
    with open(a.out, "a", encoding="utf-8") as f:
        for i, r in enumerate(todo):
            msg = [r["prompt"][0], {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": r["prompt"][1]["content"]}]}]
            text = proc.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
            img = Image.open(r["image"]).convert("RGB")
            inp = proc(text=[text], images=[img], return_tensors="pt").to(model.device)
            L = inp["input_ids"].shape[1]
            with torch.no_grad():
                g = model.generate(**inp, max_new_tokens=a.max_new, use_cache=True, do_sample=False,
                                   temperature=None, top_p=None, top_k=None)
                s = model.generate(**inp, **samp)
            greedy = proc.decode(g[0][L:], skip_special_tokens=True).strip()
            mau = [proc.decode(x[L:], skip_special_tokens=True).strip() for x in s]
            f.write(json.dumps({"key": r["key"], "action_type": r["action_type"], "gold": r["gold"], "greedy": greedy, "mau": mau},
                               ensure_ascii=False) + "\n")
            f.flush()
            if (i + 1) % 20 == 0 or i == len(todo) - 1:
                el = time.time() - t0
                print(f"  {i+1}/{len(todo)} · {el/(i+1):.1f} s/câu nhắc · còn ~{el/(i+1)*(len(todo)-i-1)/60:.0f} phút · "
                      f"greedy {greedy[:50]!r}", flush=True)
    print("XONG", flush=True)


if __name__ == "__main__":
    main()
