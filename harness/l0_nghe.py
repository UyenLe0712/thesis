# -*- coding: utf-8 -*-
"""Cổng L0 (report/338 §4): cho NGƯỜI NGHE đọc từng câu C1 rồi trỏ — chạy GPU (Kaggle T4), ghi dần, nối tiếp được.

    python l0_nghe.py --backend qwen --prompt diem --data <thư mục ds> --out nghe_qwen_diem.jsonl [--shard 0/2]
    python l0_nghe.py --backend phi4 --data <thư mục ds> --out nghe_phi4.jsonl [--shard 0/2]   # chạy trong venv transformers 4.48.2
    python l0_nghe.py --backend gia ...            # không nạp mô hình, thử đường ống trên CPU

backend:
  qwen  Qwen/Qwen2.5-VL-3B-Instruct GỐC, đóng băng (người nghe ứng viên cho thưởng/lọc; KHÔNG thuộc nhóm bộ chấm).
        `--pix pol`: ảnh ở đúng độ phân giải của policy (min 200.704, max 1.003.520 điểm ảnh, như grpo_spice.PIX), dùng
        được trong vòng RL. `--pix goc`: mặc định của mô hình (ảnh gần cỡ gốc), cho bước lọc ngoài vòng (L1). Hai câu nhắc `diem` (point_2d) và `hop` (bbox_2d → tâm); câu nhắc
        nào dùng tiếp do phân tích chọn theo trần trên câu chuẩn (luật ghi trước, `l0_phan_tich.py`).
        Qwen2.5-VL trả toạ độ TUYỆT ĐỐI trên ảnh đã đổi cỡ (tài liệu Qwen, `process_bbox.ipynb`): quy về ảnh gốc bằng
        x·W/Wr, y·H/Hr với (Hr, Wr) = image_grid_thw[1:]·14. Tệp ra giữ nguyên số thô + Wr/Hr để phân tích tính lại.
  phi4  microsoft/Phi-4-multimodal-instruct trên ảnh vẽ số (Set-of-Mark), dùng NGUYÊN lớp `Phi4`, câu hỏi `CAU_HOI`
        của `som_listener.py` và hàm `ve()` của `som_build.py` (giao thức khoá 14/9/2026) ⇒ người nghe ngoài họ Qwen.
  gia   trả lời ngẫu nhiên, chỉ để thử đường ống.

Đầu vào `<data>/l0_buoc.jsonl`, `<data>/l0_viec.jsonl`, `<data>/images/` do `harness/l0_dung.py` dựng.
Câu rỗng không gọi mô hình (tính trượt). Tràn bộ nhớ ở một câu: ghi `__OOM__`, tính trượt, chạy tiếp.
"""
import argparse, hashlib, json, math, os, random, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

QWEN = "Qwen/Qwen2.5-VL-3B-Instruct"
PIX = dict(min_pixels=200704, max_pixels=1003520)          # = grpo_spice.PIX (độ phân giải policy)
CAU_NHAC = {
    "diem": ('This is a phone screenshot. A user was given this instruction:\n"{s}"\n'
             "Locate the on-screen element the user should interact with to follow the instruction. "
             "Output its point coordinates in JSON format."),
    "hop": ('This is a phone screenshot. A user was given this instruction:\n"{s}"\n'
            "Locate the on-screen element the user should interact with to follow the instruction. "
            "Output its bbox coordinates in JSON format."),
}


def smart_resize(h, w, factor=28, min_pixels=PIX["min_pixels"], max_pixels=PIX["max_pixels"]):
    """Bản chép hàm đổi cỡ của Qwen2.5-VL (tài liệu Qwen, process_bbox.ipynb) — chỉ để đối chiếu và cho backend gia."""
    hb, wb = round(h / factor) * factor, round(w / factor) * factor
    if hb * wb > max_pixels:
        beta = math.sqrt((h * w) / max_pixels)
        hb, wb = math.floor(h / beta / factor) * factor, math.floor(w / beta / factor) * factor
    elif hb * wb < min_pixels:
        beta = math.sqrt(min_pixels / (h * w))
        hb, wb = math.ceil(h * beta / factor) * factor, math.ceil(w * beta / factor) * factor
    return hb, wb


def doc_so(raw):
    """Lấy toạ độ từ câu trả lời: ưu tiên point_2d, rồi bbox_2d (lấy tâm), rồi mọi số trong câu. Trả (loại, [x, y]) trên ảnh đổi cỡ."""
    m = re.search(r'"point_2d"\s*:\s*\[([^\]]*)\]', raw or "")
    if m:
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", m.group(1))]
        if len(v) >= 2:
            return "point", v[:2]
    m = re.search(r'"bbox_2d"\s*:\s*\[([^\]]*)\]', raw or "")
    if m:
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", m.group(1))]
        if len(v) >= 4:
            return "bbox", [(v[0] + v[2]) / 2, (v[1] + v[3]) / 2]
    v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", raw or "")]
    if len(v) >= 4:
        return "so4", [(v[0] + v[2]) / 2, (v[1] + v[3]) / 2]
    if len(v) >= 2:
        return "so2", v[:2]
    return None, None


class Qwen:
    def __init__(self, path, pix, dung_som=False):
        import torch, transformers
        self.dung_som = dung_som          # L1: dừng ngay sau toạ độ (greedy nên toạ độ trùng bản chạy hết câu)
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
        self.torch = torch
        dt = torch.bfloat16 if torch.cuda.get_device_capability()[0] >= 8 else torch.float16
        kw = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): dt}
        kp = PIX if pix == "pol" else {}
        print(f"[qwen] nạp {path} · transformers {transformers.__version__} · {dt} · pix={pix} {kp or 'mặc định của mô hình'}", flush=True)
        self.proc = AutoProcessor.from_pretrained(path, **kp)
        self.m = Qwen2_5_VLForConditionalGeneration.from_pretrained(path, device_map="cuda:0", **kw).eval()
        self.ten = path

    def hoi(self, img, text):
        msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": text}]}]
        t = self.proc.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        x = self.proc(text=[t], images=[img], return_tensors="pt").to(self.m.device)
        thw = [int(v) for v in x["image_grid_thw"][0]]
        with self.torch.no_grad():
            kw = dict(stop_strings=['"label"', "}"], tokenizer=self.proc.tokenizer) if self.dung_som else {}
            g = self.m.generate(**x, max_new_tokens=64, do_sample=False, use_cache=True, **kw)
        raw = self.proc.decode(g[0][len(x["input_ids"][0]):], skip_special_tokens=True)
        return raw, thw[1] * 14, thw[2] * 14


class GiaQwen:
    ten = "gia-qwen (ngẫu nhiên)"

    def hoi(self, img, text):
        hr, wr = smart_resize(img.height, img.width)
        return f'```json\n[{{"point_2d": [{random.randint(0, wr)}, {random.randint(0, hr)}], "label": "x"}}]\n```', hr, wr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["qwen", "phi4", "gia", "gia-som"], required=True)
    ap.add_argument("--prompt", choices=list(CAU_NHAC), default="diem")
    ap.add_argument("--model", default=QWEN)
    ap.add_argument("--pix", choices=["pol", "goc"], default="pol",
                    help="pol = độ phân giải policy (dùng được trong vòng RL); goc = mặc định của mô hình (cho lọc ngoài vòng, L1)")
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chi-gold", action="store_true", help="chỉ đọc câu chuẩn (đo trần để chọn biến thể câu nhắc)")
    a = ap.parse_args()

    from PIL import Image
    buoc = {(str(b["episode_id"]), str(b["step_id"])): b for b in map(json.loads, open(f"{a.data}/l0_buoc.jsonl", encoding="utf-8"))}
    viec = [json.loads(l) for l in open(f"{a.data}/l0_viec.jsonl", encoding="utf-8")]
    si, sn = map(int, a.shard.split("/"))
    viec = [v for j, v in enumerate(viec) if j % sn == si]          # chia shard trên TOÀN danh sách rồi mới lọc
    if a.chi_gold:                                                   # ⇒ lượt chỉ câu chuẩn rồi lượt đủ câu dùng chung tệp ra
        viec = [v for v in viec if "gold" in v["nguon"]]
    if a.limit:
        viec = viec[:a.limit]
    xong = set()
    if os.path.exists(a.out):
        for l in open(a.out, encoding="utf-8"):
            try:
                xong.add(json.loads(l)["id"])
            except (json.JSONDecodeError, KeyError):
                pass
    som = a.backend in ("phi4", "gia-som")
    if som:
        from som_listener import CAU_HOI
        from som_build import ve
        cau_nhac = CAU_HOI
    else:
        cau_nhac = CAU_NHAC[a.prompt]
    h = hashlib.md5(cau_nhac.encode()).hexdigest()[:8]
    print(f"[cấu hình] backend={a.backend} · prompt={'som' if som else a.prompt} (md5 {h}) · pix={'-' if som else a.pix} · "
          f"model={a.model if a.backend == 'qwen' else '-'} · "
          f"ra={a.out} · câu cần={len(viec)} · đã xong={len(xong & {v['id'] for v in viec})} · shard={a.shard} · chi_gold={a.chi_gold}", flush=True)

    if a.backend == "qwen":
        mo = Qwen(a.model, a.pix)
    elif a.backend == "phi4":
        from som_listener import Phi4
        mo = Phi4()
    elif a.backend == "gia":
        mo = GiaQwen()
    else:
        class _G:
            ten = "gia-som"
            def hoi(self, img, text):
                return str(random.randint(1, 20))
        mo = _G()
    print(f"[mô hình] {mo.ten} · [phiên bản mã] l0-10/12", flush=True)

    t0, n, n_oom, doi_chieu = time.time(), 0, 0, False
    with open(a.out, "a", encoding="utf-8") as f:
        for v in viec:
            if v["id"] in xong:
                continue
            b = buoc[(str(v["episode_id"]), str(v["step_id"]))]
            s = v["sent"].strip()
            o = {"id": v["id"], "episode_id": v["episode_id"], "step_id": v["step_id"], "raw": ""}
            if s and (not som or b["boxes"]):
                img = Image.open(f"{a.data}/{b['image']}").convert("RGB")
                try:
                    if som:
                        o["raw"] = mo.hoi(ve(img, b["boxes"]), cau_nhac.format(s=s))
                    else:
                        o["raw"], o["hr"], o["wr"] = mo.hoi(img, cau_nhac.format(s=s))
                except Exception as e:
                    if "out of memory" not in str(e).lower():
                        raise
                    import torch; torch.cuda.empty_cache()
                    o["raw"], n_oom = "__OOM__", n_oom + 1
                    print(f"  ⚠️ OOM ở câu {v['id']} — tính trượt, tổng OOM {n_oom}", flush=True)
                if som:
                    m = re.search(r"\d+", o["raw"]) if o["raw"] != "__OOM__" else None
                    o["chon"] = int(m.group()) if m else None
                elif o["raw"] != "__OOM__":
                    o["loai"], so = doc_so(o["raw"])
                    o["so"] = so
                    o["pt"] = [so[0] * b["w"] / o["wr"], so[1] * b["h"] / o["hr"]] if so else None
                    if not doi_chieu:     # in một lần: cỡ ảnh mô hình thấy so với hàm đổi cỡ trong tài liệu
                        ky = smart_resize(b["h"], b["w"]) if a.pix == "pol" else smart_resize(b["h"], b["w"], max_pixels=12845056)
                        print(f"[đối chiếu cỡ] ảnh {b['w']}×{b['h']} → mô hình thấy {o['wr']}×{o['hr']} · "
                              f"smart_resize cho {ky[::-1]} · raw={o['raw'][:120]!r}", flush=True)
                        doi_chieu = True
            f.write(json.dumps(o, ensure_ascii=False) + "\n"); f.flush(); n += 1
            if n % 25 == 0:
                dt = (time.time() - t0) / n
                tong = len(viec) - len(xong & {v['id'] for v in viec})
                print(f"  {n}/{tong} · {dt:.2f} s/câu · còn ~{dt * (tong - n) / 60:.0f} phút", flush=True)
    print(f"xong {n} câu mới → {a.out} · OOM {n_oom}", flush=True)


if __name__ == "__main__":
    main()
