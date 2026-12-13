# -*- coding: utf-8 -*-
"""
Cổng H0 của hướng lịch sử tự sinh (12/12/2026, `report/ACTION_H0_LICH_SU_12_12_2026.md`): sinh greedy trên 4.463 bước
chạm của tập kiểm với ô lịch sử bị đổi, để tách phần hụt do MẤT thông tin lịch sử khỏi phần hụt do lịch sử SAI dẫn lệch.

Chép nguyên `gen_test_grpo.py` (md5 b18ec1aa…), chỉ thêm hai thứ, không đổi gì khác trên đường sinh:
  --history gold   lịch sử = câu chuẩn (đúng lượt test cũ; `prompt_body` chỉ đọc 3 câu cuối)
  --history rong   lịch sử rỗng: câu nhắc không có dòng "Đã làm"
  --history k1     chỉ giữ 1 câu chuẩn cuối cùng
  --part i/n       chỉ sinh phần i trong n phần xen kẽ (rows[i::n]) để hai GPU chia một lượt; gộp lại trước khi chấm

  python gen_h0.py --bundle B --merged M [--ckpt CK] --recs test.jsonl --ocr ocr.jsonl --images IMG \
         --tap-only --history rong --part 0/2 --out pred_s1_rong_p0.jsonl --no-q4
  python gen_h0.py ... --selftest      # máy nhà, không nạp mô hình: so câu nhắc với gen_test_grpo.py
"""
import os, sys, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_branch_data import prompt_body, SYS

TAPT = ("click", "long_press")


def doi_lich_su(h, kieu):
    h = list(h or [])
    if kieu == "gold":
        return h
    if kieu == "rong":
        return []
    if kieu == "k1":
        return h[-1:]
    raise ValueError(kieu)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--merged", required=True)
    ap.add_argument("--ckpt", default=None)
    ap.add_argument("--recs", required=True)
    ap.add_argument("--ocr", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--s1", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--tap-only", action="store_true")
    ap.add_argument("--history", choices=["gold", "rong", "k1"], required=True)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--no-q4", dest="q4", action="store_false")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    a.adapter = os.path.join(a.bundle, "adapter_s1_seed101")

    rows = [json.loads(l) for l in open(a.recs, encoding="utf-8")]
    assert len(rows) == 6958, f"⛔ test.jsonl có {len(rows)} dòng, cần 6958"
    assert a.tap_only, "⛔ H0 chỉ chấm bước chạm"
    rows = [r for r in rows if r["action"].get("action_type") in TAPT and "x" in r["action"]]
    assert len(rows) == 4463, len(rows)
    pi, pn = map(int, a.part.split("/"))
    assert 0 <= pi < pn
    rows = rows[pi::pn]
    if a.n:
        rows = rows[:a.n]
    ocr = {o["image"]: o for o in map(json.loads, open(a.ocr, encoding="utf-8"))}

    def msg_of(r, kieu=a.history):
        body = prompt_body({"goal": r["goal"], "history": doi_lich_su(r.get("history"), kieu)}, ocr.get(r["image"]))
        return [{"role": "system", "content": SYS},
                {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "\n" + body}]}]

    if a.selftest:
        # (1) gold phải ra đúng câu nhắc của gen_test_grpo.py (cùng prompt_body, cùng history gốc)
        n_doi = 0
        for r in rows:
            goc = prompt_body({"goal": r["goal"], "history": r.get("history") or []}, ocr.get(r["image"]))
            assert msg_of(r, "gold")[1]["content"][1]["text"] == "\n" + goc
            t = msg_of(r)[1]["content"][1]["text"]
            if a.history == "rong":
                assert "Đã làm:" not in t
            if a.history == "k1" and r.get("history"):   # đọc đúng dòng "Đã làm" (khối OCR có thể chứa " → ")
                dl = [x for x in t.split("\n") if x.startswith("Đã làm")]
                assert dl == ["Đã làm: " + r["history"][-1].strip()], dl
            n_doi += t != "\n" + goc
        print(f"[tự kiểm] {len(rows)} bước · lịch sử {a.history} · gold khớp gen_test_grpo 100% · câu nhắc đổi {n_doi}", flush=True)
        return

    thieu = [r["image"] for r in rows if not os.path.exists(os.path.join(a.images, os.path.basename(r["image"])))]
    doi = sum(msg_of(r)[1]["content"][1]["text"] != msg_of(r, "gold")[1]["content"][1]["text"] for r in rows)
    print(f"[dữ liệu] {a.recs} · {len(rows)} bước (phần {a.part}) · lịch sử {a.history} · câu nhắc khác lượt test cũ {doi}"
          f" · thiếu OCR {sum(r['image'] not in ocr for r in rows)} · thiếu ảnh {len(thieu)}", flush=True)
    assert not thieu, f"⛔ thiếu ảnh, ví dụ {thieu[:3]}"
    assert a.history == "gold" or doi > 0, "⛔ lịch sử không đổi gì: phép thử không diễn ra"

    if a.dry:
        print("[khô] câu nhắc bước đầu:", json.dumps(msg_of(rows[0]), ensure_ascii=False)[:700], flush=True)
        return

    import grpo_spice
    proc, model, _ = grpo_spice.nap(a)
    if a.ckpt:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, a.ckpt)
        print("[điểm lưu]", a.ckpt, flush=True)
    else:
        print("[điểm lưu] KHÔNG gắn — đây là S1 hoà", flush=True)
    model.eval()

    done = set()
    if os.path.exists(a.out):
        done = {(d["episode_id"], d["step_id"]) for d in map(json.loads, open(a.out, encoding="utf-8"))}
    print(f"[nối tiếp] đã có {len(done)}/{len(rows)}", flush=True)

    import torch
    from PIL import Image
    fo = open(a.out, "a", encoding="utf-8")
    t0, moi = time.time(), 0
    for i, r in enumerate(rows):
        k = (r["episode_id"], r["step_id"])
        if k in done:
            continue
        text = proc.apply_chat_template(msg_of(r), tokenize=False, add_generation_prompt=True)
        img = Image.open(os.path.join(a.images, os.path.basename(r["image"]))).convert("RGB")
        inp = proc(text=[text], images=[img], return_tensors="pt").to(model.device)
        L = inp["input_ids"].shape[1]
        with torch.no_grad():
            g = model.generate(**inp, max_new_tokens=96, do_sample=False, use_cache=True,
                               temperature=None, top_p=None, top_k=None)
        s = proc.decode(g[0][L:], skip_special_tokens=True).strip()
        fo.write(json.dumps({"episode_id": k[0], "step_id": k[1], "pred": s}, ensure_ascii=False) + "\n")
        fo.flush()
        moi += 1
        if (i + 1) % 50 == 0:
            dt = time.time() - t0
            print(f"  {i+1}/{len(rows)} · {dt/60:.1f} phút · {dt/moi:.2f} s/bước · {s[:60]!r}", flush=True)
    fo.close()

    P = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(a.out, encoding="utf-8"))}
    print(f"[xong] {len(P)} câu · rỗng {sum(not v for v in P.values())}", flush=True)
    if a.s1:
        S = {(d["episode_id"], d["step_id"]): d["pred"] for d in map(json.loads, open(a.s1, encoding="utf-8"))}
        same = sum(P[k] == S.get(k) for k in P)
        print(f"[kiểm hoà] {same}/{len(P)} trùng preds_s1_seed101", flush=True)


if __name__ == "__main__":
    main()
