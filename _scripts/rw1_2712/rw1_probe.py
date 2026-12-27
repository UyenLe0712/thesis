# -*- coding: utf-8 -*-
"""RW1 · thu trace greedy/teacher trên mô hình đóng băng. Một giao diện cho Qwen thật và mô hình giả."""
import hashlib, json, math, os, platform, sys, time
from pathlib import Path
import torch
from rw1_data import DESC, HASH, TOUCH, TRAIN, Stop, folds, key, load_terms, outside, pair_text, read
from rw1_window import EPS_MIX, K, LN53, MAX_NEW, RHO, SEED, WIDTH, candidates, reject
from rw1_core import decide

HERE = Path(__file__).resolve().parent
CFG = dict(K=K, rho=RHO, width=WIDTH, eps_mix=EPS_MIX, seed=SEED, max_new_tokens=MAX_NEW)
MD5_SFT = "113e2a3e6a0781fd5121acda99962d1b"
GEN = dict(max_new_tokens=MAX_NEW, do_sample=False, temperature=None, top_p=None, top_k=None, use_cache=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def code_sha():
    return {p.name: sha(p) for p in sorted(HERE.glob("rw1*.py"))}


def view(rec):
    """Phần duy nhất của bản ghi mà đường sinh được thấy: ảnh, mục tiêu, lịch sử."""
    return dict(image=rec["image"], goal=rec["goal"], history=list(rec.get("history") or []))


# ── một vị trí ───────────────────────────────────────────────────────────────────────
def position(R, prefix, scores):
    s = scores.detach().float()
    if torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any():
        raise Stop("LOGIT NỀN HỎNG (NaN/+inf/toàn -inf)")
    val, idx = torch.topk(s, min(K, s.numel()))
    top = list(zip(idx.tolist(), val.tolist()))
    am = int(torch.argmax(s))
    C, bad, why = candidates(R.decode, prefix, top, R.special, R.eos)
    second = next((v, x) for v, x in top if v != am)
    return dict(top=top, lse=float(torch.logsumexp(s.double(), 0)), argmax=am, s1=float(s[am]), id2=second[0], s2=second[1],
                C=C, loai={str(k): v for k, v in bad.items()}, dong=why)


MAX_HONG = 5                                                        # quá số này thì coi như hỏng hệ thống, dừng cả lượt


def broken(s):
    return bool(torch.isnan(s).any() or (s == math.inf).any() or not torch.isfinite(s).any())


def greedy_row(R, rec, ghi_hong=False):
    """ghi_hong: gặp logit nền hỏng thì đánh dấu `hong` và giữ nguyên ID nền (không làm sạch, không can thiệp được);
    mặc định vẫn dừng cả lượt."""
    ids, scores, thw = R.greedy(R.prompt(view(rec)))
    pos, hong = [], None
    for t, s in enumerate(scores):
        if ghi_hong and broken(s):
            hong = t
            break
        p = position(R, ids[:t], s)
        if p["argmax"] != ids[t]:
            raise Stop(f"ARGMAX ≠ ID đã sinh tại {key(rec)} vị trí {t}")
        pos.append(p)
    return dict(episode_id=rec["episode_id"], step_id=rec["step_id"], mode="greedy", ids=ids, text=R.text(ids), pos=pos,
                grid=thw, hong=hong, het="eos" if ids and ids[-1] in R.eos else ("độ dài" if len(ids) >= MAX_NEW else "khác"))


def teacher_row(R, rec, pr):
    s = R.teacher(R.prompt(view(rec)), pr["prefix"])
    return dict(episode_id=rec["episode_id"], step_id=rec["step_id"], mode="teacher", prefix=pr["prefix"], id_g=pr["id_g"],
                id_d=pr["id_d"], pos=position(R, pr["prefix"], s))


# ── can thiệp (chỉ dùng trong fixture ở A; dành cho C/D) ─────────────────────────────
class Rewriter:
    """Một đối tượng cho MỘT câu: tắt sau lần đổi ID đầu tiên."""

    def __init__(self, R, heads):
        self.R, self.heads, self.done, self.log = R, heads, False, []

    def __call__(self, prefix, scores):
        am = int(torch.argmax(scores))
        if self.done:
            return am
        p = position(self.R, prefix, scores)
        if len(p["C"]) < 2 or am not in p["C"]:
            return am
        logA, logpi, g = self.heads(prefix, p["C"])
        v, info = decide(scores.float(), p["C"], logA, logpi, g)
        self.log.append(dict(t=len(prefix), nen=am, moi=v, **info))
        self.done = v != am
        return v


# ── cặp ở mức token (A6 bước 3) ──────────────────────────────────────────────────────
def pair_token(encode, decode, prompt, p, special, eos):
    """Mã hoá hai câu trong đúng ngữ cảnh prompt/assistant, tìm ID khác đầu tiên. → (dict | None, lý do)."""
    base = encode(prompt)
    a, b = encode(prompt + p["gold"]), encode(prompt + p["swap"])
    n = len(base)
    if a[:n] != base or b[:n] != base:
        return None, "prompt đổi token"
    a, b = a[n:], b[n:]
    i = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), None)
    if i is None:
        return None, "không có ID khác"
    pre = a[:i]
    t0 = decode(pre)
    for ids, end in ((a, p["end_g"]), (b, p["end_d"])):
        if len(decode(ids[: i + 1])) <= p["start"] or len(t0) >= end:
            return None, "khác biệt ngoài từ thay"
        r = reject(t0, decode(ids[: i + 1]), ids[i], special, eos)
        if r:
            return None, "A3: " + r
    from rw1_window import is_open
    ok, why = is_open(t0)
    if not ok:
        return None, "cửa sổ: " + why
    return dict(prefix=pre, id_g=a[i], id_d=b[i]), None


# ── ghi/nối tiếp ─────────────────────────────────────────────────────────────────────
def load_trace(path, mode):
    """Đọc tệp trace; dòng dở, sai mode hay trùng khoá đều bị từ chối."""
    out = {}
    if not Path(path).exists():
        return out
    raw = Path(path).read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise Stop(f"TRACE DỞ DANG: dòng cuối bị cắt trong {path}")
    for i, l in enumerate(raw.splitlines()):
        try:
            r = json.loads(l)
        except ValueError:
            raise Stop(f"TRACE DỞ DANG: dòng {i + 1} không đọc được trong {path}")
        if r.get("mode") != mode:
            raise Stop(f"LẪN MODE: {r.get('mode')} trong tệp {mode}")
        if key(r) in out:
            raise Stop(f"KHOÁ TRÙNG {key(r)} trong {path}")
        out[key(r)] = r
    return out


def run(R, recs, pairs, out, man, resume=False, ghi_hong=False):
    out = Path(out)
    man = json.loads(json.dumps(dict(man, khoa=[list(key(r)) for r in recs], khoa_teacher=[list(k) for k in pairs])))
    mp = out / "manifest.json"
    if mp.exists():
        if not resume:
            raise Stop(f"ĐÃ CÓ {mp}: dùng --resume hoặc thư mục khác (không ghi đè)")
        cu = json.loads(mp.read_text(encoding="utf-8"))
        lech = [k for k in sorted(set(cu) | set(man)) if cu.get(k) != man.get(k)]
        if lech:
            raise Stop(f"MANIFEST LỆCH ở {lech}: không nối tiếp")
    else:
        out.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    dem = {}
    for mode, todo in (("greedy", [(r, None) for r in recs]), ("teacher", [(r, pairs[key(r)]) for r in recs if key(r) in pairs])):
        fp = out / f"trace_{mode}.jsonl"
        old = load_trace(fp, mode)
        la = set(old) - {key(r) for r, _ in todo}
        if la:
            raise Stop(f"KHOÁ LẠ trong {fp}: {sorted(la)[:3]}")
        moi, t0, n_hong = 0, time.time(), sum(v.get('hong') is not None for v in old.values())
        with open(fp, "a", encoding="utf-8") as f:
            for r, p in todo:
                if key(r) in old:
                    continue
                row = greedy_row(R, r, ghi_hong) if mode == "greedy" else teacher_row(R, r, p)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                moi += 1
                if row.get("hong") is not None:
                    n_hong += 1
                    print(f"  ⚠️ LOGIT NỀN HỎNG {key(r)} từ vị trí {row['hong']}: ghi dấu, giữ ID nền", flush=True)
                    if n_hong > MAX_HONG:
                        raise Stop(f"LOGIT NỀN HỎNG ở hơn {MAX_HONG} bước")
                if moi % 25 == 0:
                    s = (time.time() - t0) / moi
                    print(f"  {mode} {len(old) + moi}/{len(todo)} · {s:.2f} s/bước · còn ~{s * (len(todo) - len(old) - moi) / 60:.1f} phút", flush=True)
        dem[mode] = (len(old), moi)
        print(f"[{mode}] bước cũ {len(old)} · bước mới {moi} · cần {len(todo)}", flush=True)
    return dem


# ── Qwen ─────────────────────────────────────────────────────────────────────────────
class QwenRunner:
    def __init__(self, model, proc, data, prompt_body, sys_text, ocr):
        self.m, self.p, self.data, self.body, self.sys, self.ocr = model, proc, Path(data), prompt_body, sys_text, ocr
        tok = proc.tokenizer
        e = model.generation_config.eos_token_id
        self.eos = set(e if isinstance(e, (list, tuple)) else [e]) | {tok.eos_token_id}
        self.special = set(tok.all_special_ids) | set(tok.get_added_vocab().values())
        self.dev = next(model.parameters()).device

    def decode(self, ids):
        return self.p.tokenizer.decode(list(ids), skip_special_tokens=False, clean_up_tokenization_spaces=False)

    def text(self, ids):
        return self.p.decode(ids, skip_special_tokens=True).strip()

    def chat(self, v):
        msg = [{"role": "system", "content": self.sys}, {"role": "user", "content": [{"type": "image"}, {"type": "text", "text":
               "\n" + self.body({"goal": v["goal"], "history": v["history"]}, self.ocr.get(v["image"]))}]}]
        return self.p.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def prompt(self, v):
        from PIL import Image
        img = Image.open(self.data / v["image"]).convert("RGB")
        return self.p(text=[self.chat(v)], images=[img], return_tensors="pt").to(self.dev)

    def _gen(self, inp, **kw):
        with torch.no_grad():
            return self.m.generate(**inp, **{**GEN, **kw})

    def plain(self, inp):
        return self._gen(inp)[0][inp["input_ids"].shape[1]:].tolist()

    def greedy(self, inp, hook=None):
        L = inp["input_ids"].shape[1]
        kw = {}
        if hook is not None:
            from transformers import LogitsProcessor, LogitsProcessorList

            class Proc(LogitsProcessor):
                def __call__(s_, ids, sc):
                    v = hook(ids[0][L:].tolist(), sc[0])
                    if v != int(sc[0].argmax()):
                        sc = torch.full_like(sc, -math.inf)
                        sc[0, v] = 0.0
                    return sc
            kw = dict(logits_processor=LogitsProcessorList([Proc()]))
        g = self._gen(inp, output_scores=True, return_dict_in_generate=True, **kw)
        return g.sequences[0][L:].tolist(), [s[0].float().cpu() for s in g.scores], inp["image_grid_thw"][0].tolist()

    def teacher(self, inp, prefix):
        """Điểm quyết định ngay trước ID phân biệt: nối tiền tố vào prompt rồi xin đúng một token, cùng xử lý logit."""
        x = dict(inp)
        if prefix:
            add = torch.tensor([prefix], device=self.dev)
            x["input_ids"] = torch.cat([x["input_ids"], add], 1)
            for k in ("attention_mask", "mm_token_type_ids"):
                if k in x:
                    x[k] = torch.cat([x[k], torch.full_like(add, 1 if k == "attention_mask" else 0)], 1)
        g = self._gen(x, output_scores=True, return_dict_in_generate=True, max_new_tokens=1)
        return g.scores[0][0].float().cpu()

    def features(self, inp):
        """h tại token cuối của prompt sau prefill; V = đầu ra tháp ảnh đã chiếu về chiều văn bản, trước khi trộn chữ."""
        got = {}
        vis = self.m.model.visual if hasattr(self.m.model, "visual") else self.m.visual

        def hk(_, __, o):
            got["V"] = o if torch.is_tensor(o) else (o.pooler_output if getattr(o, "pooler_output", None) is not None else o[0])
        hd = vis.register_forward_hook(hk)
        try:
            with torch.no_grad():
                o = self.m(**inp, output_hidden_states=True, use_cache=True)
        finally:
            hd.remove()
        t, gh, gw = inp["image_grid_thw"][0].tolist()
        Z = t * gh * gw // vis.config.spatial_merge_size ** 2
        if got["V"].shape[0] != Z:
            raise Stop(f"SỐ Ô {got['V'].shape[0]} ≠ {Z}")
        return o.hidden_states[-1][0, -1].float(), got["V"].float()


def gpu_probe(a):
    """Đường B. Chỉ chạy sau khi người dùng duyệt trong chat và có --approved-probe."""
    if not a.approved_probe:
        raise Stop("CHƯA DUYỆT: đo trên mô hình thật cần người dùng duyệt, rồi mới thêm --approved-probe")
    for n in ("repo", "data", "processor", "merged", "out"):
        if not getattr(a, n):
            raise Stop(f"thiếu --{n}")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    out = outside(a.out, a.repo)
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    import transformers
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    T, _ = read(Path(a.repo) / TRAIN, want=HASH[TRAIN])
    rows = list(T.values())
    need = {r["image"] for r in rows}
    ocr = {o["image"]: o for o in map(json.loads, open(Path(a.data) / "ocr.jsonl", encoding="utf-8")) if o["image"] in need}
    thieu = [r["image"] for r in rows if r["image"] not in ocr or not (Path(a.data) / r["image"]).exists()]
    if thieu:
        raise Stop(f"THIẾU ảnh/OCR: {len(thieu)}")
    tm, st = load_terms(a.terms)
    if tm is None and not a.greedy_only:
        raise Stop("BLOCKED_TERMS: chưa có quy tắc terms nên không dựng được cặp teacher; thêm --terms hoặc --greedy-only")
    dt = {("dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"): torch.float16}
    proc = AutoProcessor.from_pretrained(a.processor, min_pixels=200704, max_pixels=1003520, local_files_only=True)
    m = Qwen2_5_VLForConditionalGeneration.from_pretrained(a.merged, device_map={"": a.device}, local_files_only=True, **dt).eval()
    mk = lambda mm: QwenRunner(mm, proc, a.data, prompt_body, SYS, ocr)
    dau = rows[0::2][:8]                                              # 8 câu đầu shard 0 của sa3_mau.py
    if a.adapter:                                                     # s1_merged + sft_final → hoà, kiểm trước/sau
        from peft import PeftModel
        md5 = hashlib.md5((Path(a.adapter) / "adapter_model.safetensors").read_bytes()).hexdigest()
        if md5 != MD5_SFT:
            raise Stop(f"MD5 adapter {md5} ≠ {MD5_SFT}")
        m = PeftModel.from_pretrained(m, a.adapter).eval()
        R0 = mk(m)
        with torch.no_grad():
            truoc = [(m(**(x := R0.prompt(view(r)))).logits[0, -1].float().cpu(), R0.text(R0.plain(x))) for r in dau]
        m = m.merge_and_unload().eval()
        R0 = mk(m)
        with torch.no_grad():
            lech = [((m(**(x := R0.prompt(view(r)))).logits[0, -1].float().cpu() - l).abs().max().item(), R0.text(R0.plain(x)) == g)
                    for r, (l, g) in zip(dau, truoc)]
        print(f"[hoà] max|Δlogit| {max(d for d, _ in lech):.4f} · greedy trùng {sum(s for _, s in lech)}/8", flush=True)
        if max(d for d, _ in lech) > .15 or not all(s for _, s in lech):
            raise Stop("INVALID_BASELINE: hoà adapter lệch")
    m.requires_grad_(False)
    R = mk(m)
    # mẫu nặng nhất: số ô ảnh (theo processor) + chiều dài prompt
    from PIL import Image
    from transformers.models.qwen2_vl.image_processing_qwen2_vl import smart_resize

    def nang(r):
        w, h = Image.open(Path(a.data) / r["image"]).size
        rh, rw = smart_resize(h, w, factor=28, min_pixels=200704, max_pixels=1003520)
        return rh * rw // 784 + len(proc.tokenizer(R.chat(view(r)))["input_ids"])
    top = max(rows, key=nang)
    torch.cuda.reset_peak_memory_stats()
    from rw1_data import MAU, merge
    cache = merge(*(read(Path(a.repo) / p, want=HASH[p])[0] for p in MAU))
    for r in dau + [top]:
        x = R.prompt(view(r))
        p0 = R.plain(x)
        t0 = time.time()
        ids, sc, thw = R.greedy(x)
        ok = ids == p0 and [int(s.argmax()) for s in sc] == ids
        print(f"[nền] {key(r)} · lưới {thw} · prompt {x['input_ids'].shape[1]} · {len(ids)} ID · {time.time() - t0:.2f} s · ID trùng {ok} · "
              f"câu trùng cache {R.text(ids) == cache[key(r)]['greedy']}", flush=True)
        if not ok or R.text(ids) != cache[key(r)]["greedy"]:
            raise Stop("INVALID_BASELINE")
    print(f"[bộ nhớ] đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
    recs = rows[: a.limit] if a.limit else rows
    if a.small:
        recs = dau + ([top] if top not in dau else [])
    pairs = {}
    if tm is not None and not a.greedy_only:
        from rw1_data import audit, load_all
        d = load_all(a.repo)
        _, early = audit(d, tm, st)
        enc = lambda s: proc.tokenizer(s, add_special_tokens=False)["input_ids"]
        for r in recs:
            if key(r) in early:
                p, _ = pair_text(r, d["E"][key(r)], tm)
                q = pair_token(enc, R.decode, R.chat(view(r)), p, R.special, R.eos)[0] if p else None
                if q:
                    pairs[key(r)] = q
    man = dict(cfg=CFG, gen={k: v for k, v in GEN.items()}, generation_config=m.generation_config.to_dict(), fixture=False, terms=st,
               code=code_sha(), torch=torch.__version__, transformers=transformers.__version__, may=torch.cuda.get_device_name(0),
               dtype="float16", tokenizer=sha(Path(a.processor) / "tokenizer.json"),
               ghi_hong=a.ghi_hong, model={p.name: sha(p) for p in sorted(Path(a.merged).glob("*.safetensors"))}, adapter=MD5_SFT if a.adapter else None,
               data={TRAIN: HASH[TRAIN], "ocr.jsonl": sha(Path(a.data) / "ocr.jsonl")}, limit=a.limit, small=a.small,
               python=platform.python_version())
    print("[cấu hình] " + json.dumps({k: man[k] for k in ("cfg", "gen", "torch", "transformers", "may", "dtype")}, ensure_ascii=False), flush=True)
    dem = run(R, recs, pairs, out, man, a.resume, a.ghi_hong)
    print(f"[xong] {dem} · trace {sum(p.stat().st_size for p in out.glob('trace_*')) / 2**20:.1f} MiB · đỉnh {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
