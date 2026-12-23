# -*- coding: utf-8 -*-
"""AR+B 2×2 (ACTION 23/12/2026, mục 4): hai thay đổi tách riêng trên GRPO từ sft_cont_merged.

  AR: ở bước back/scroll/type/open_app có câu chuẩn đáng tin, thưởng nhận loại thao tác (công thức ar-spice-1); còn lại đúng SPICE-MATCH.
  B : nhân trọng số lớp vào advantage MỘT lần, sau khi TRL đã chuẩn hoá trong nhóm; không đụng reward và KL.

  python -B ar_b_grpo.py --selftest --repo REPO        # CPU, SPICE giả, trainer giả
  python -B ar_b_grpo.py --replay   --repo REPO        # CPU, dựng lại từ mẫu đã lưu trên TRAIN-v3
  python -B ar_b_grpo.py --train --arm AR+B --data D --merged W/sft_cont_merged --out W/ab23_arb_101 --resume auto   # GPU, CHƯA CHẠY
Hàm thưởng (`thuong_mot`, `lam_thuong`) và hàm nhân B (`nhan_b`) dùng chung cho cả ba đường.
"""
import argparse, collections, glob, hashlib, json, math, os, sys, time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def _tim_harness():
    r = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv[:-1] else os.environ.get("AR_B_REPO", "")
    for p in (os.path.join(r, "harness") if r else "", HERE):       # lúc train, mọi tệp nằm phẳng cùng thư mục
        if p and os.path.exists(os.path.join(p, "sa3_action_verify.py")):
            return os.path.abspath(p)
    raise SystemExit("DỪNG: không thấy sa3_action_verify.py, cần --repo")


HARNESS = _tim_harness()
sys.path.insert(0, HARNESS)
import sa3_action_verify as V                          # noqa: E402  (chỉ dùng cho thưởng)
from sa3_reward_screen import clip, penalty            # noqa: E402

VERSION = "ar-b-2x2-1"
# arm: (AR, B, thư mục dự kiến)
ARM = {"MATCH": (False, False, "ab23_match_101"), "MATCH+B": (False, True, "ab23_matchb_101"),
       "AR": (True, False, "ab23_ar_101"), "AR+B": (True, True, "ab23_arb_101")}
CO_AR = {"back", "scroll", "type", "open_app"}
CHAM = ("click", "long_press")
LOP = ("tap", "scroll", "open_app", "wait", "input_text", "navigate_back")
W_DICH = {"tap": 1.0, "wait": 1.0, "scroll": 2.1465, "open_app": 2.7051, "input_text": 3.0, "navigate_back": 3.0}
N_LORA = 14_966_784
CAU_HINH = dict(seed=101, G=8, bs=4, accum=4, max_steps=500, lr=1e-5, beta=0.04, gen_chunk=8, q4=False, loss_type="dapo", scale_rewards="group",
                num_iterations=1, max_completion_length=96, temperature=1.0, save_steps=25, remove_invalid_values=True, xuat_phat="sft_cont_merged")
EPS0 = 1e-9
STAT = {"n": 0, "t": 0.0}


def dung(msg):
    raise SystemExit("DỪNG: " + msg)


def huu_han(x, ten, y):
    if x is None or isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        dung(f"{ten} không hữu hạn ({x!r}) ở câu {y!r}")
    return float(x)


# ================================================================ thưởng
def loai(at):
    return "tap" if at in CHAM else at


def dinh_tuyen(g, at):
    """Bước này có đổi sang thưởng AR hay không."""
    return V.CANON[at] in CO_AR and V.trusted(g, at)


def do_t(y, canon):
    """1 đúng loại · 0,5 không phân loại được · 0 khác loại."""
    c = V.classify(y)
    if c == canon or (canon == "back" and V.BACK_TGT.search(V.toks(y))):
        return 1.0
    return 0.5 if c is None else 0.0


def thuong_mot(ar, y, g, at, s, c):
    """Thưởng một câu. s = SPICE F1; c = chrF/100, chỉ cần ở ba loại scroll/type/open_app được định tuyến."""
    if at not in V.CANON:
        dung(f"nhãn thao tác lạ {at!r}")
    if not (y or "").strip():
        return 0.0
    d = penalty(y, g)
    if not (ar and dinh_tuyen(g, at)):
        return clip(0.8 * huu_han(s, "SPICE", y) + 0.1 - d)
    canon = V.CANON[at]
    t = do_t(y, canon)
    if canon == "back":
        return clip(t - d)
    return clip(t * (0.5 + 0.5 * huu_han(c, "chrF", y)) - d)


def _chrf(y, g):
    import sacrebleu
    return sacrebleu.sentence_chrf(y, [g]).score / 100


def lam_thuong(arm, spice_fn=None, chrf_fn=_chrf):
    """Hàm thưởng cho GRPOTrainer: nhận completions, gold, action_type, **kw."""
    if arm not in ARM:
        dung(f"nhánh lạ {arm!r}")
    import grpo_spice as GS
    import grpo_luoi as GL
    ar = ARM[arm][0]
    if spice_fn is None:
        from h4_spice_tuple_7_11 import spice_chi_tiet as spice_fn

    def thuong(completions, gold=None, action_type=None, **kw):
        t0 = time.time()
        if gold is None or action_type is None:
            dung("hàm thưởng thiếu gold hoặc action_type")
        if not len(completions) == len(gold) == len(action_type):
            dung(f"lệch số hàng: {len(completions)} câu, {len(gold)} gold, {len(action_type)} nhãn")
        for g, at in zip(gold, action_type):
            if at not in V.CANON:
                dung(f"nhãn thao tác thiếu hoặc lạ {at!r}")
            if not (g or "").strip():
                dung("câu chuẩn trống")
        ys = [(GS._text(c) or "").strip() for c in completions]
        ix = [i for i, y in enumerate(ys) if y]
        res = spice_fn([ys[i] for i in ix], [gold[i] for i in ix], nhan=f"spice {STAT['n'] + 1}") if ix else []
        if len(res) != len(ix):
            dung(f"SPICE trả {len(res)} kết quả cho {len(ix)} câu")
        S = {i: huu_han(o["scores"]["All"]["f"], "SPICE", ys[i]) for i, o in zip(ix, res)}
        out, nd = [], 0
        for i, (y, g, at) in enumerate(zip(ys, gold, action_type)):
            dt = bool(y) and ar and dinh_tuyen(g, at)
            nd += dt
            out.append(thuong_mot(ar, y, g, at, S.get(i), chrf_fn(y, g) if dt and at != "navigate_back" else None))
        GL.LAST["r"] = list(out)
        STAT["n"] += 1; STAT["t"] += time.time() - t0
        STAT["dinh_tuyen"] = STAT.get("dinh_tuyen", 0) + nd
        print(f"[{arm}] lần {STAT['n']} · {len(ys)} câu · {time.time() - t0:.1f}s · thưởng TB {sum(out) / max(len(out), 1):.3f}"
              f" · định tuyến {nd} (cộng dồn {STAT['dinh_tuyen']}) · rỗng {len(ys) - len(ix)}", flush=True)
        return out
    thuong.__name__ = "r_" + ARM[arm][2]
    return thuong


# ================================================================ B
def tinh_w(action_types):
    """Trọng số từ tần suất CÂU NHẮC TRAIN (không phải số câu sinh)."""
    n = collections.Counter(map(loai, action_types))
    if set(n) != set(LOP) or n["tap"] != 622 or sum(n.values()) != 1000:
        dung(f"tần suất câu nhắc lệch TRAIN-v3: {dict(n)}")
    w = {k: 1.0 if k in ("tap", "wait") else min(3.0, math.sqrt(n["tap"] / n[k])) for k in LOP}
    for k, v in W_DICH.items():
        if abs(w[k] - v) > 5e-5:
            dung(f"trọng số {k} = {w[k]:.4f}, cần {v}")
    return w


def nhan_b(A, action_types, w):
    """Nhân trọng số lớp vào advantage đã chuẩn hoá. A là list số hoặc tensor 1 chiều; giữ shape, device, dtype."""
    m = [w[loai(a)] for a in action_types]
    if isinstance(A, list):
        if len(A) != len(m):
            dung(f"advantage {len(A)} phần tử, có {len(m)} hàng")
        return [a * x for a, x in zip(A, m)]
    if A.dim() != 1 or A.shape[0] != len(m):
        dung(f"advantage shape {tuple(A.shape)}, có {len(m)} hàng")
    if getattr(A, "_ab_da_nhan", False):
        dung("advantage đã nhân B một lần")
    R = A * A.new_tensor(m)
    assert R.shape == A.shape and R.dtype == A.dtype and R.device == A.device
    R._ab_da_nhan = True
    return R


def ty_phan(T):
    """Tỷ phần từng lớp từ tổng |A| tích luỹ; tổng bằng 0 thì trả None, không chia."""
    s = sum(T.values())
    return {k: T.get(k, 0.0) / s for k in LOP} if s > 0 else None


class SoCai:
    """Cộng dồn tổng |A| theo lớp trước và sau B, ghi từng lần gọi ra tệp để chạy nối tiếp không mất."""

    def __init__(self, tep=None, tu_buoc=0):
        self.tep, self.n, self.truoc, self.sau = tep, 0, collections.Counter(), collections.Counter()
        if tep and os.path.exists(tep):
            giu = [r for r in map(json.loads, open(tep, encoding="utf-8")) if r["buoc"] < tu_buoc]   # bỏ phần sau điểm lưu, sẽ sinh lại
            with open(tep, "w", encoding="utf-8") as f:
                for r in giu:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n"); self._cong(r)

    def _cong(self, r):
        self.n += 1; self.truoc.update(r["truoc"]); self.sau.update(r["sau"])

    def ghi(self, buoc, ats, truoc, sau):
        r = {"buoc": buoc, "truoc": {}, "sau": {}}
        for a, x, y in zip(ats, truoc, sau):
            k = loai(a)
            r["truoc"][k] = r["truoc"].get(k, 0.0) + abs(x); r["sau"][k] = r["sau"].get(k, 0.0) + abs(y)
        self._cong(r)
        if self.tep:
            with open(self.tep, "a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


def lop_ab(goc, co_b, w, key_loai, so_cai):
    """Bọc lớp trainer do `goc()` trả về. key_loai: key câu nhắc TRAIN thành action_type."""
    def lop_trainer():
        Cha = goc()
        if getattr(Cha, "_ab", False):
            dung("trainer đã bọc AR+B một lần")

        class ABTrainer(Cha):
            _ab = True

            def _generate_and_score_completions(self, inputs):
                out = super()._generate_and_score_completions(inputs)
                if not self.model.training:
                    return out
                A, G = out["advantages"], self.num_generations
                if A.dim() != 1 or A.shape[0] != len(inputs) or len(inputs) % G:
                    dung(f"advantage shape {tuple(A.shape)}, {len(inputs)} hàng, G={G}")
                for i in range(0, len(inputs), G):
                    ks = {x.get("key") for x in inputs[i:i + G]}
                    if len(ks) != 1 or next(iter(ks)) not in key_loai:
                        dung(f"nhóm {i // G}: key sai hoặc không cùng câu nhắc {sorted(map(str, ks))}")
                    if {x.get("action_type") for x in inputs[i:i + G]} != {key_loai[next(iter(ks))]}:
                        dung(f"nhóm {i // G}: action_type lệch với TRAIN")
                ats = [x["action_type"] for x in inputs]
                if co_b:
                    out["advantages"] = nhan_b(A, ats, w)
                so_cai.ghi(int(getattr(self.state, "global_step", 0)), ats, A.detach().float().tolist(), out["advantages"].detach().float().tolist())
                if so_cai.n % 10 == 1:
                    in_ = lambda T: " ".join(f"{k} {100 * v:.1f}%" for k, v in (ty_phan(T) or {}).items()) or "tổng |A| = 0"
                    print(f"[tỷ phần |A| tích luỹ] {so_cai.n} lần · tổng {sum(so_cai.truoc.values()):.1f} thành {sum(so_cai.sau.values()):.1f}"
                          f" · trước: {in_(so_cai.truoc)} · sau: {in_(so_cai.sau)}", flush=True)
                return out
        return ABTrainer
    return lop_trainer


# ================================================================ train (KHÔNG gọi trong pha 0)
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def kiem_manifest(out, moi):
    """Có điểm lưu thì manifest cũ phải tồn tại và trùng cấu hình; trả bước của điểm lưu đủ tệp mới nhất (điểm mà GL.train sẽ nối tiếp)."""
    p = os.path.join(out, "ab_manifest.json")
    ck = glob.glob(os.path.join(out, "checkpoint-*"))
    du = [int(c.rsplit("-", 1)[1]) for c in ck if all(os.path.exists(os.path.join(c, f)) for f in ("trainer_state.json", "optimizer.pt", "adapter_model.safetensors"))]
    if os.path.exists(p):
        cu = json.load(open(p, encoding="utf-8"))
        lech = sorted(k for k in set(cu) | set(moi) if cu.get(k) != moi.get(k))
        if lech:
            dung(f"{out} thuộc lượt khác, lệch {lech}: cũ {[cu.get(k) for k in lech]}, mới {[moi.get(k) for k in lech]}")
    elif ck:
        dung(f"{out} có điểm lưu nhưng không có ab_manifest.json")
    os.makedirs(out, exist_ok=True)
    json.dump(moi, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return max(du, default=0)


def train(a):
    if a.arm not in ARM:
        dung(f"nhánh lạ {a.arm!r}")
    ar, co_b, thu_muc = ARM[a.arm]
    if os.path.basename(os.path.normpath(a.out)) != thu_muc:
        dung(f"--out phải kết thúc bằng {thu_muc}")
    if os.path.basename(os.path.normpath(a.merged)) != CAU_HINH["xuat_phat"] or not os.path.exists(os.path.join(a.merged, "config.json")):
        dung("--merged phải là sft_cont_merged đã hoà (sa3_grpo.py --hoa rồi --kiem-hoa)")
    import importlib.metadata as im
    import grpo_spice as GS
    import grpo_luoi as GL
    import sa3_grpo as S3
    rows = S3.dung_hang_v3(a.data)
    w = tinh_w([r["action_type"] for r in rows])
    key_loai = {r["key"]: r["action_type"] for r in rows}
    assert len(key_loai) == 1000
    a.adapter = os.path.join(a.data, "adapter_s1_seed101")          # chỉ lấy cấu hình LoRA; trọng số LoRA khởi tạo mới
    if GS._n_s1(a.adapter) != N_LORA:
        dung("adapter mẫu không đúng 14.966.784 tham số")            # GL.train kiểm tiếp LoRA mới cùng cỡ
    man = {"version": VERSION, "arm": a.arm, "AR": ar, "B": co_b, "w": w, "cau_hinh": CAU_HINH,
           "phien_ban": {p: im.version(p) for p in ("trl", "transformers", "peft", "torch", "sacrebleu")},
           "sha256": {f: sha(os.path.join(HARNESS, f)) for f in ("grpo_spice.py", "grpo_luoi.py", "sa3_grpo.py", "sa3_action_verify.py",
                                                                  "sa3_reward_screen.py", "h4_spice_tuple_7_11.py")}
           | {"ar_b_grpo.py": sha(os.path.abspath(__file__)), "train_v3.jsonl": sha(os.path.join(a.data, "train_v3.jsonl"))}}
    buoc = kiem_manifest(a.out, man)
    if buoc and a.resume != "auto":
        dung("thư mục có điểm lưu, cần --resume auto")
    print(f"[AR+B] {json.dumps(man, ensure_ascii=False)}", flush=True)
    print(f"[trọng số B] {'BẬT' if co_b else 'tắt'} · " + " · ".join(f"{k} {w[k]:.4f}" for k in LOP), flush=True)
    th = lam_thuong(a.arm)
    GS.dung_hang = lambda *x, **k: (rows, {"nguon": "train_v3.jsonl"})
    GL.dung_bo_cham = lambda *x, **k: None
    GL.lam_thuong = lambda ten: th
    GL.STAT = STAT
    GL.lop_trainer = lop_ab(GL.lop_trainer, co_b, w, key_loai, SoCai(os.path.join(a.out, "ab_so_cai.jsonl"), buoc))
    for k in ("seed", "G", "bs", "accum", "max_steps", "lr", "beta", "gen_chunk", "q4"):
        setattr(a, k, CAU_HINH[k])
    a.bundle, a.algo, a.reward, a.probe, a.keys_ck500, a.n_prompt = a.data, "grpo", "spice", False, "", 1000
    GS.MODE.update(reward="spice", G=a.G, seed=a.seed)
    goc = GS.sinh_theo_khuc

    def sinh_chan_nan(model, k, pad_id):                              # như sa3_grpo.train: bọc ngoài bản sinh theo khúc
        goc(model, k, pad_id)
        g0 = model.generate
        model.generate = lambda *x, **kw: g0(*x, **{"remove_invalid_values": True, **kw})
        print("[chặn NaN] remove_invalid_values=True khi sinh", flush=True)
    GS.sinh_theo_khuc = sinh_chan_nan
    GL.train(a)       # phần còn lại (GRPOConfig, LoRA mới, nạp adapter default khi nối tiếp, lưu mỗi 25 bước) dùng nguyên bản


# ================================================================ selftest
def selftest():
    import tempfile
    import torch
    import grpo_luoi as GL
    ok = []
    qua = lambda t: ok.append(t)

    def phai_dung(f, chua=""):
        try:
            f()
        except SystemExit as e:
            assert str(e).startswith("DỪNG") and chua in str(e), e
            return
        raise AssertionError(f"phải DỪNG ({chua})")
    spice = lambda gia: (lambda hyp, ref, nhan="": [{"scores": {"All": {"f": gia}}, "ref": []} for _ in hyp])
    gb, gs, gt = "Go back to the previous page", "Scroll down to view more", "Click on the Settings icon"
    R1 = lambda ar, y, g, at, s=0.5, c=0.3: thuong_mot(ar, y, g, at, s, c)

    assert all(R1(ar, y, g, at) == 0.0 for ar in (0, 1) for y in ("", "  \n") for g, at in ((gb, "navigate_back"), (gt, "click"), (gs, "scroll")))
    qua("câu trống nhận 0 ở mọi nhánh")
    for g, at in ((gt, "click"), ("Long press on the mail", "long_press"), ("Wait for the page to load", "wait"), (gt, "navigate_back"), ("Open Gmail", "open_app")):
        for y in (gt, "Swipe up", "Go back", "Hmm"):
            for s in (0.0, 0.37, 1.0):
                assert R1(1, y, g, at, s) == R1(0, y, g, at, s) == clip(0.8 * s + 0.1 - penalty(y, g))
    qua("AR = MATCH ở chạm, nhấn giữ, wait và khi câu chuẩn không đáng tin")
    assert R1(1, "Go back to the previous screen", gb, "navigate_back") == 1.0 and R1(1, "Click on the close icon", gb, "navigate_back", 1.0) == 0.0
    assert R1(1, "Navigate back", gb, "navigate_back") == 1.0
    qua("Back đồng nghĩa nhận 1, Click on the close icon nhận 0")
    assert R1(1, "Click on the back arrow", gb, "navigate_back") == 1.0
    qua("nút Back nhận t = 1")
    assert R1(1, "Hmm", gb, "navigate_back") == 0.5 and abs(R1(1, "Hmm", gs, "scroll") - 0.5 * 0.65) < 1e-12
    qua("không phân loại được nhận t = 0,5")
    assert R1(1, "Click on the menu", gs, "scroll", 1.0, 1.0) == 0.0 and abs(R1(1, "Scroll up", gs, "scroll") - 0.65) < 1e-12
    qua("sai loại nhận 0; Scroll up và Scroll down cùng loại")
    dai = "Go back to the previous page now and then stay there for a while please"
    assert penalty(dai, gb) == 0.05 and abs(R1(1, dai, gb, "navigate_back") - 0.95) < 1e-12
    assert abs(R1(0, gt + " at the top right corner", gt, "click") - (0.5 - penalty(gt + " at the top right corner", gt))) < 1e-12
    qua("phạt dài")
    for x in (None, float("nan"), float("inf")):
        phai_dung(lambda: lam_thuong("MATCH", spice(x))([gt], [gt], ["click"]), "SPICE")
        phai_dung(lambda: lam_thuong("AR", spice(0.5), lambda y, g: x)([gs], [gs], ["scroll"]), "chrF")
    phai_dung(lambda: lam_thuong("AR", lambda h, r, nhan="": [])([gt], [gt], ["click"]), "kết quả")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt, gt], [gt], ["click"]), "số hàng")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt], [gt], [None]), "nhãn")
    phai_dung(lambda: lam_thuong("AR", spice(0.5))([gt], [gt]), "thiếu")
    phai_dung(lambda: lam_thuong("ABC"), "nhánh lạ")
    qua("dừng khi None/NaN/Inf, thiếu kết quả, lệch số hàng, thiếu nhãn, nhánh lạ")

    # Hai nhóm 8 mẫu khác loại qua trainer giả
    yt = [gt, "Tap the settings icon", "", "Swipe up", "Click on the search bar", "Go back", "Select Settings", "Click on Wi-Fi"]
    yb = ["Go back to the previous screen", "Click on the close icon", "", "Navigate back", "Swipe up", "Hmm", "Tap the back arrow", "Go back"]
    Y, GO, AT, KE = yt + yb, [gt] * 8 + [gb] * 8, ["click"] * 8 + ["navigate_back"] * 8, ["1_1"] * 8 + ["2_2"] * 8
    diem = {y: 0.1 + 0.05 * i for i, y in enumerate(Y) if y}
    fk = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": diem[h]}}, "ref": []} for h in hyp]
    R = {}
    for arm in ARM:
        R[arm] = lam_thuong(arm, fk)([[{"role": "assistant", "content": y}] for y in Y], GO, AT, key=KE)
        assert GL.LAST["r"] == R[arm]
        assert R[arm] == [thuong_mot(ARM[arm][0], y, g, at, diem.get(y), None) for y, g, at in zip(Y, GO, AT)]
    assert R["MATCH"] == R["MATCH+B"] and R["AR"] == R["AR+B"] and R["AR"][:8] == R["MATCH"][:8] and R["AR"][8:] != R["MATCH"][8:]
    qua("bốn nhánh: LAST khớp danh sách trả ra; cặp có B và không B cùng vector thưởng")
    w = tinh_w(["click"] * 616 + ["long_press"] * 6 + ["scroll"] * 135 + ["open_app"] * 85 + ["wait"] * 70 + ["input_text"] * 49 + ["navigate_back"] * 39)
    qua("trọng số B khớp 2,1465 · 2,7051 · 3 · 3")

    class St:
        global_step = 0

    def goc(kieu):
        class Goc:
            num_generations = 8

            def __init__(self, th, training=True):
                self.th, self.state = th, St()
                self.model = type("M", (), {"training": training})()

            def _generate_and_score_completions(self, inputs):
                r = torch.tensor(self.th(Y[:len(inputs)], [x["gold"] for x in inputs], [x["action_type"] for x in inputs]), dtype=torch.float64).view(-1, 8)
                A = ((r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + 1e-4)).flatten().to(kieu)
                self.A0, self.kl0 = A.clone(), torch.arange(len(inputs), dtype=torch.float32)
                return {"advantages": A, "ref_per_token_logps": self.kl0.clone()}
        return Goc
    vao = [dict(gold=g, action_type=a, key=k) for g, a, k in zip(GO, AT, KE)]
    kl = {"1_1": "click", "2_2": "navigate_back"}
    for arm, (_, co_b, _) in ARM.items():
        for kieu in (torch.float32, torch.float16):
            sc = SoCai(); T = lop_ab(lambda: goc(kieu), co_b, w, kl, sc)()
            t = T(lam_thuong(arm, fk)); o = t._generate_and_score_completions(vao); A = o["advantages"]
            he = torch.tensor([1.0] * 8 + [3.0 if co_b else 1.0] * 8, dtype=kieu)
            assert A.dtype == kieu and torch.equal(A, t.A0 * he) and torch.equal(o["ref_per_token_logps"], t.kl0) and GL.LAST["r"] == R[arm]
            b0, b1 = sc.truoc["navigate_back"], sc.sau["navigate_back"]
            assert abs(b1 - (3 if co_b else 1) * b0) < 1e-2 and sc.sau["tap"] == sc.truoc["tap"]
            t = T(lam_thuong(arm, fk), training=False)
            assert torch.equal(t._generate_and_score_completions(vao)["advantages"], t.A0) and sc.n == 1
    qua("trainer giả: B nhân đúng một lần sau chuẩn hoá, tắt khi eval, reward và phần KL không đổi, giữ dtype")
    T = lop_ab(lambda: goc(torch.float32), True, w, kl, SoCai())()
    tr = lambda: T(lam_thuong("AR+B", fk))
    phai_dung(lambda: nhan_b(torch.zeros(15), AT, w), "15")
    phai_dung(lambda: nhan_b(torch.zeros(16, 1), AT, w), "shape")
    phai_dung(lambda: nhan_b([0.0] * 15, AT, w), "15")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "key": "9_9"} for x in vao]), "key")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "key": KE[(i + 1) % 16]} for i, x in enumerate(vao)]), "key")
    phai_dung(lambda: tr()._generate_and_score_completions([{**x, "action_type": "scroll"} if i < 8 else x for i, x in enumerate(vao)]), "action_type")
    phai_dung(lambda: nhan_b(nhan_b(torch.ones(16), AT, w), AT, w), "một lần")
    phai_dung(lambda: lop_ab(lambda: T, True, w, kl, SoCai())(), "đã bọc")

    class Thieu(goc(torch.float32)):
        def _generate_and_score_completions(self, inputs):
            o = super()._generate_and_score_completions(inputs); o["advantages"] = o["advantages"][:-1]; return o
    phai_dung(lambda: lop_ab(lambda: Thieu, True, w, kl, SoCai())()(lam_thuong("AR+B", fk))._generate_and_score_completions(vao), "15")
    qua("dừng khi thiếu hàng, sai shape, sai key, trộn nhóm, sai nhãn, nhân hoặc bọc lần hai")
    sc = SoCai(); sc.ghi(0, AT, [0.0] * 16, [0.0] * 16)
    assert ty_phan(sc.sau) is None
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "so.jsonl"); s1 = SoCai(p)
        for b, x in ((0, 1.0), (1, 2.0), (2, 5.0)):
            s1.ghi(b, ["click", "navigate_back"], [x, x], [x, 3 * x])
        s2 = SoCai(p, tu_buoc=2)
        assert s2.n == 2 and s2.sau == {"tap": 3.0, "navigate_back": 9.0} and abs(ty_phan(s2.sau)["navigate_back"] - 0.75) < 1e-12
        qua("tỷ phần tính từ tổng tích luỹ, lô toàn 0 không chia, nối tiếp không đếm trùng")
        o = os.path.join(td, "ab"); m = {"arm": "AR+B", "w": w}
        assert kiem_manifest(o, m) == 0 and kiem_manifest(o, m) == 0
        for b in (25, 50):                                             # checkpoint-50 thiếu tệp nên không được tính
            os.makedirs(os.path.join(o, f"checkpoint-{b}"))
            for f in ("trainer_state.json", "optimizer.pt", "adapter_model.safetensors")[:3 if b == 25 else 1]:
                open(os.path.join(o, f"checkpoint-{b}", f), "w").close()
        assert kiem_manifest(o, m) == 25
        phai_dung(lambda: kiem_manifest(o, {**m, "arm": "AR"}), "arm")
        os.remove(os.path.join(o, "ab_manifest.json")); phai_dung(lambda: kiem_manifest(o, m), "manifest")
    qua("chặn nối tiếp sai nhánh hoặc khác cấu hình")
    try:
        import sacrebleu  # noqa: F401
        r = lam_thuong("AR", spice(0.5))(["Scroll up", gs, "Click on the menu"], [gs] * 3, ["scroll"] * 3)
        assert 0.5 < r[0] < 1 and r[1] == 1.0 and r[2] == 0.0
        qua(f"chrF thật ({sacrebleu.__version__}) ở nhánh scroll")
    except ImportError:
        print("CHƯA CHẠY: chrF thật, máy không có sacrebleu", flush=True)
    for i, t in enumerate(ok, 1):
        print(f"PASS {i}. {t}")
    print(f"selftest ar_b_grpo {VERSION}: {len(ok)} nhóm phép thử qua · SPICE giả · trainer giả · không nạp mô hình", flush=True)


# ================================================================ replay
SHA_TRAIN = "aa56b209ac7e486b45f4556752384b2c040a558aae8a3b52a92b871bf31503aa"
DICH = {"ty_phan": ("4,1", "8,8", "3,1", "6,6"), "nhom0": (173, 173, 139, 139), "cu": ("37/120", "37/120", "0/120", "0/120"),
        "chat": ("27/6/59", "27/6/59", "0/0/92", "0/0/92")}


def chuan_hoa_nhom(R):
    """Chuẩn hoá nhóm 8 theo quy ước replay: độ lệch chuẩn quần thể + 1e-4 (TRL dùng độ lệch chuẩn mẫu)."""
    m = sum(R) / len(R)
    return [(x - m) / (math.sqrt(sum((v - m) ** 2 for v in R) / len(R)) + 1e-4) for x in R]


def replay(repo):
    """Trả danh sách (mục, đích, thực tế, khớp)."""
    D = os.path.join(repo, "runs/sa_spice_v3")

    def doc(p):
        rows = [json.loads(l) for l in open(os.path.join(D, p), encoding="utf-8")]
        return rows
    k_ = lambda r: (r["episode_id"], r["step_id"])

    def td(rows, ten):
        if len({k_(r) for r in rows}) != len(rows):
            dung(f"{ten}: khoá trùng")
        return {k_(r): r for r in rows}
    assert sha(os.path.join(D, "split/train_v3.jsonl")) == SHA_TRAIN, "sai hash train_v3"
    S = td(doc("split/train_v3.jsonl"), "train")
    M = td(doc("mau_k1/mau_0.jsonl") + doc("mau_k1/mau_1.jsonl"), "mau")
    Q = td(doc("screen/out/sa3_screen_buoc.jsonl"), "sàng")
    if not set(S) == set(M) == set(Q) or len(S) != 1000:
        dung(f"lệch khoá: TRAIN {len(S)}, mẫu {len(M)}, sàng {len(Q)}")
    lech = sum(M[k]["gold"].strip() != S[k]["target_instruction"].strip() or M[k]["action_type"] != S[k]["action"]["action_type"] for k in S)
    if lech or any(len(m["mau"]) != 8 for m in M.values()) or any(len(q["R"]) != 9 for q in Q.values()):
        dung(f"mẫu lệch split ({lech}) hoặc không đủ 8 câu")
    w = tinh_w([r["action"]["action_type"] for r in S.values()])
    lm, trong, chrf0, cham_khac = 0.0, 0, 0, 0
    KQ = {a: dict(sc=SoCai(), n0=0, cu=[0, 0], chat=[0, 0, 0]) for a in ARM}
    ncu = nchat = 0
    for k in sorted(S):
        g, at, ys = S[k]["target_instruction"].strip(), S[k]["action"]["action_type"], [(y or "").strip() for y in M[k]["mau"]]
        R = {}
        for ar in (False, True):
            v = []
            for y, q in zip(ys, Q[k]["R"][1:9]):
                rm, rc = q["R"]["SPICE-MATCH"], q["R"]["chrF"]
                s = c = None
                if y:
                    d = penalty(y, g); s = (rm - 0.1 + d) / 0.8; c = rc + d if rc > 0 else 0.0
                v.append(thuong_mot(ar, y, g, at, s, c))
                if not ar:
                    lm = max(lm, abs(v[-1] - rm)); trong += not y; chrf0 += bool(y) and rc <= 0
            R[ar] = v
        cham_khac += at in CHAM and R[True] != R[False]
        # bộ lọc cũ và bộ lọc chặt (chỉ để chẩn đoán)
        cu = chat = None
        if at == "navigate_back":
            if dinh_tuyen(g, at):
                x = [bool(y) and do_t(y, "back") == 1.0 for y in ys]
                cu = x if any(x) and not all(x) else None
            nh = lambda y: None if V.BACK_TGT.search(V.toks(y)) else V.classify(y)
            x = [nh(y) for y in ys]
            if nh(g) == "back" and "back" in x and any(l in V.ACTIVE and l != "back" for l in x):
                chat = [l == "back" for l in x]
        ncu += cu is not None; nchat += chat is not None
        for arm, (ar, co_b, _) in ARM.items():
            A0 = chuan_hoa_nhom(R[ar]); A = nhan_b(A0, [at] * 8, w) if co_b else A0
            o = KQ[arm]; o["sc"].ghi(0, [at] * 8, A0, A); o["n0"] += sum(map(abs, A0)) < EPS0
            if cu:
                o["cu"][0] += sum(b and a < -EPS0 for a, b in zip(A, cu)); o["cu"][1] += sum(cu)
            if chat:
                for a, b in zip(A, chat):
                    if b:
                        o["chat"][0 if a < -EPS0 else 1 if abs(a) <= EPS0 else 2] += 1
    ph = lambda x: f"{x:.1f}".replace(".", ",")
    B_ = {a: 100 * ty_phan(o["sc"].sau)["navigate_back"] for a, o in KQ.items()}
    H = [("đủ khoá: TRAIN = mẫu = sàng, mỗi khoá 8 mẫu", "1.000", "1.000", True),
         ("MATCH dựng lại, sai số lớn nhất so với điểm đã lưu", "≤ 1e-8", f"{lm:.1e}", lm <= 1e-8),
         ("số nhóm chạm có thưởng AR khác MATCH", "0/622", f"{cham_khac}/622", cham_khac == 0),
         ("số nhóm, bộ lọc cũ / bộ lọc chặt", "22 / 18", f"{ncu} / {nchat}", (ncu, nchat) == (22, 18))]
    for i, arm in enumerate(ARM):
        o = KQ[arm]
        for t, d, x in (("Back trong tổng |A| (%)", DICH["ty_phan"][i], ph(B_[arm])), ("nhóm không tín hiệu trước B", DICH["nhom0"][i], o["n0"]),
                        ("Back đúng loại có A âm, bộ lọc cũ", DICH["cu"][i], "/".join(map(str, o["cu"]))),
                        ("Back đúng loại, bộ lọc chặt âm/0/dương", DICH["chat"][i], "/".join(map(str, o["chat"])))):
            H.append((f"{arm}: {t}", d, x, str(d) == str(x)))
        t, s = o["sc"].truoc, o["sc"].sau
        dung_b = all(abs(s[k] - (w[k] if ARM[arm][1] else 1.0) * t[k]) < 1e-6 for k in LOP)
        H.append((f"{arm}: tổng |A| sau = trọng số × trước, từng lớp", "đúng 6 lớp", "đúng 6 lớp" if dung_b else "lệch", dung_b))
    phu = {arm: dict(truoc=ty_phan(o["sc"].truoc), sau=ty_phan(o["sc"].sau), tong_truoc=sum(o["sc"].truoc.values()), tong_sau=sum(o["sc"].sau.values()))
           for arm, o in KQ.items()}
    return H, phu, dict(cau_trong=trong, chrf_bang_0=chrf0, w=w)


def main():
    ap = argparse.ArgumentParser()
    for f in ("--selftest", "--replay", "--train"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--repo"); ap.add_argument("--arm", choices=list(ARM)); ap.add_argument("--data"); ap.add_argument("--merged")
    ap.add_argument("--out"); ap.add_argument("--resume", choices=["auto"], default=None)
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if a.replay:
        if not a.repo:
            dung("--replay cần --repo")
        H, phu, tt = replay(a.repo)
        for t, d, x, ok in H:
            print(f"{'PASS' if ok else 'FAIL'} {t}: đích {d}, thực tế {x}")
        print(json.dumps({"ty_phan": phu, **tt}, ensure_ascii=False))
        if not all(h[3] for h in H):
            raise SystemExit(1)
    if a.train:
        if not (a.arm and a.data and a.merged and a.out):
            dung("--train cần --arm --data --merged --out")
        train(a)


if __name__ == "__main__":
    main()
