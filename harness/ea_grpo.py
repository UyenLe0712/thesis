# -*- coding: utf-8 -*-
"""EA-GRPO (report/ACTION_EA_GRPO_13_12_2026.md, version `ea-1`, khoá 13/12/2026).

Dùng lại nguyên vòng train của sa3_grpo.py / ar_grpo.py (GRPO từ sft_cont_merged, 1.000 câu nhắc TRAIN-v3, G 8,
bs 4 × accum 4, 500 update, lr 1e-5, β 0,04, DAPO, scale_rewards group, chặn NaN), chỉ thay ba thứ:
  1. reward nền theo arm: SPICE-MATCH (2.1) · chrF (2.2) · ar-spice-1 (2.3) · ar-chrf-1 (2.4);
  2. RB (2.6): ở câu nhắc chạm, thay reward mỗi câu bằng trung bình reward các câu cùng lớp `referent` (ea_referent.py);
  3. B (2.7): Â_i ← w_k · Â_i, nhân SAU chuẩn hoá nhóm của TRL, không chuẩn hoá lại.

  python -B ea_grpo.py --selftest                                   # CPU, không cần mô hình hay Java
  python -B ea_grpo.py --replay --repo <thư mục repo>               # CPU, dựng lại số mục 5.2 từ tệp sàng mức 1
  python -B ea_grpo.py --train --arm EA --seed 101 --data D --merged W/sft_cont_merged --out W/ea_ea_101 \
      --no-q4 --gen-chunk 8 --bs 4 --accum 4 --max-steps 500 --resume auto
Câu rỗng ⇒ 0; SPICE/chrF None/NaN ⇒ STOP; RB thiếu `key` hoặc key không đúng G lần trong một lần gọi ⇒ STOP.
"""
import os, re, sys, json, math, time, hashlib, argparse, collections

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sa3_reward_screen import rewards, penalty, clip, group_stats  # noqa: E402
import sa3_action_verify as V    # noqa: E402
from ea_referent import referent, VI_DU  # noqa: E402

VERSION = "ea-1"
NGAY_CHOT = "13/12/2026"
# arm → (reward nền, RB, B, thư mục output không kèm seed)
ARM = {"MATCH": ("spice", False, False, "ea_match"),
       "EA": ("ar", True, True, "ea_ea"),
       "AR+B": ("ar", False, True, "ea_arpb"),
       "RB+B": ("spice", True, True, "ea_rbpb"),
       "ARRB": ("ar", True, False, "ea_arrb"),
       "CHRF": ("chrf", False, False, "ea_chrf"),
       "EAC": ("arc", True, True, "ea_eac")}
ARMS = tuple(ARM)
CAN_SPICE = {"spice", "ar"}
SEEDS = (101, 401, 503, 907)
DINH_TUYEN = ("back", "scroll", "type", "open_app")
CHAM = ("click", "long_press")
W_BANG = {"tap": 1.0, "wait": 1.0, "scroll": 2.1465, "open_app": 2.7051, "input_text": 3.0, "navigate_back": 3.0}
THU_TU_IN = ("tap", "scroll", "open_app", "wait", "input_text", "navigate_back")
STAT = {"n": 0, "t": 0.0}


def md5_tep(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


# ============================ công thức (mục 2) ============================
def loai(action_type):
    return "tap" if action_type in CHAM else action_type


def dinh_tuyen(g, action_type):
    """canon ∈ {back, scroll, type, open_app} và câu chuẩn trusted."""
    return V.CANON.get(action_type) in DINH_TUYEN and V.trusted(g, action_type)


def dung_loai(y, canon):
    """t: 1 đúng loại · 0,5 không phân loại được · 0 loại khác."""
    cy = V.classify(y)
    if cy == canon or (canon == "back" and V.BACK_TGT.search(V.toks(y))):
        return 1.0
    return 0.5 if cy is None else 0.0


def spice_match(y, g, s):
    return rewards(y, g, s, 0, 0, 0, 0.5, 0)["SPICE-MATCH"]          # clip(0,8·s + 0,1 − d)


def r_chrf(y, g, c):
    return rewards(y, g, 0.0, c, 0, 0, 0.5, 0)["chrF"]               # clip(c − d)


def r_nen(nen, y, g, action_type, s, c):
    """Reward nền một câu. Trả (R, có định tuyến hay không). s chỉ dùng khi nền cần SPICE; c khi cần chrF."""
    if not (y or "").strip():
        return 0.0, False
    if nen == "spice":
        return spice_match(y, g, s), False
    if nen == "chrf":
        return r_chrf(y, g, c), False
    assert nen in ("ar", "arc"), nen
    if not dinh_tuyen(g, action_type):
        return (spice_match(y, g, s) if nen == "ar" else r_chrf(y, g, c)), False
    canon = V.CANON[action_type]
    t, d = dung_loai(y, canon), penalty(y, g)
    if canon == "back":
        return clip(t - d), True
    return clip(t * (0.5 + 0.5 * c) - d), True


def rb_nhom(R, lop):
    """Mục 2.6: thay mỗi reward bằng trung bình cộng reward các câu cùng lớp."""
    gom = collections.defaultdict(list)
    for r, l in zip(R, lop):
        gom[l].append(r)
    tb = {l: sum(v) / len(v) for l, v in gom.items()}
    return [tb[l] for l in lop]


def tinh_w(action_types, n=1000):
    """w_k = 1 với tap và wait; ngược lại min(3, √(p_tap / p_k)). Assert khớp bảng mục 2.7 (sai số 1e-3)."""
    cnt = collections.Counter(loai(a) for a in action_types)
    assert sum(cnt.values()) == n, (sum(cnt.values()), n)
    p = {k: v / n for k, v in cnt.items()}
    w = {k: (1.0 if k in ("tap", "wait") else min(3.0, math.sqrt(p["tap"] / p[k]))) for k in p}
    assert set(w) == set(W_BANG), f"⛔ loại thao tác lệch bảng: {sorted(w)}"
    for k, v in W_BANG.items():
        assert abs(w[k] - v) < 1e-3, f"⛔ w[{k}] = {w[k]:.4f} ≠ bảng {v}"
    return w, dict(cnt)


# ============================ hàm thưởng ============================
def lam_thuong(arm, spice_fn=None, G=8):
    import sacrebleu
    GS = sys.modules.get("grpo_spice")
    if GS is None:
        import grpo_spice as GS
    import grpo_luoi as GL
    nen, co_rb, _, _ = ARM[arm]
    if spice_fn is None and nen in CAN_SPICE:
        from h4_spice_tuple_7_11 import spice_chi_tiet as spice_fn

    def chrf(y, g):
        c = sacrebleu.sentence_chrf(y, [g]).score / 100
        if c is None or c != c:
            raise SystemExit(f"⛔ STOP: chrF NaN ở câu {y!r}")
        return c

    def thuong(completions, gold, action_type, **kw):
        t0 = time.time()
        ys = [GS._text(c).strip() for c in completions]
        idx = [i for i, y in enumerate(ys) if y]
        SP = {}
        if idx and nen in CAN_SPICE:
            res = spice_fn([ys[i] for i in idx], [gold[i] for i in idx], nhan=f"spice {STAT['n'] + 1}")
            for i, o in zip(idx, res):
                f = o["scores"]["All"]["f"]
                if f is None or f != f:
                    raise SystemExit(f"⛔ STOP: SPICE NaN ở câu {ys[i]!r}")
                SP[i] = float(f)
        out, nd = [], {"SPICE": 0, "định tuyến": 0, "rỗng": len(ys) - len(idx)}
        for i, (y, g, at) in enumerate(zip(ys, gold, action_type)):
            if not y:
                out.append(0.0); continue
            dt_ = dinh_tuyen(g, at) if nen in ("ar", "arc") else False
            can_c = nen in ("chrf", "arc") or dt_
            r, dt = r_nen(nen, y, g, at, SP.get(i, 0.0), chrf(y, g) if can_c else 0.0)
            nd["định tuyến"] += dt
            nd["SPICE"] += (nen in CAN_SPICE) and not dt
            out.append(r)
        rb_tin = ""
        if co_rb:
            if "key" not in kw or kw["key"] is None:
                raise SystemExit("⛔ STOP: arm có RB nhưng hàm thưởng không nhận `key`")
            keys = list(kw["key"])
            assert len(keys) == len(ys), (len(keys), len(ys))
            gom = collections.defaultdict(list)
            for i, k in enumerate(keys):
                gom[k].append(i)
            sai = {k: len(v) for k, v in gom.items() if len(v) != G}
            if sai:
                raise SystemExit(f"⛔ STOP: chốt chặn gom nhóm, key không đúng {G} lần trong một lần gọi: {sai}")
            n_cham, cum, mot = 0, [], 0
            for k, ii in gom.items():
                if action_type[ii[0]] not in CHAM:
                    continue
                lop = [referent(ys[i]) for i in ii]
                for i, r in zip(ii, rb_nhom([out[i] for i in ii], lop)):
                    out[i] = r
                n_cham += 1; cum.append(len(set(lop))); mot += len(set(lop)) == 1
            rb_tin = (f"[RB] {arm} lần {STAT['n'] + 1} · câu nhắc chạm {n_cham}"
                      f" · số cụm TB {sum(cum) / len(cum) if cum else 0:.2f} · nhóm 1 cụm {mot}")
        GL.LAST["r"] = list(out)
        dt = time.time() - t0; STAT["n"] += 1; STAT["t"] += dt
        print(f"[{arm}] lần {STAT['n']} · {len(ys)} câu · {dt:.1f}s · thưởng TB {sum(out) / len(out):.3f}"
              f" · {{SPICE: {nd['SPICE']}, định tuyến: {nd['định tuyến']}, rỗng: {nd['rỗng']}}}"
              f" · số từ TB {sum(map(GS.nwords, ys)) / len(ys):.1f}", flush=True)
        if rb_tin:
            print(rb_tin, flush=True)
        return out
    thuong.__name__ = "r_" + ARM[arm][3]
    return thuong


# ============================ cân bằng advantage (B) ============================
def lop_b(goc, w):
    """Trả hàm dựng lớp con của lớp mà `goc()` trả về (cùng cách grpo_ppo.py / ar_grpo.py)."""
    def lop_trainer():
        import torch
        B = goc()

        class EATrainer(B):
            def _generate_and_score_completions(self, inputs):
                out = super()._generate_and_score_completions(inputs)
                if self.model.training:
                    A = out["advantages"]
                    assert A.numel() == len(inputs), (A.shape, len(inputs))
                    L = [loai(x["action_type"]) for x in inputs]
                    m = torch.tensor([w[k] for k in L], dtype=A.dtype, device=A.device).view_as(A)
                    A2 = A * m
                    out["advantages"] = A2
                    ab = A2.detach().abs().flatten().tolist()
                    tong = sum(ab)
                    mt = self._metrics["train"]
                    for k in w:
                        mt[f"ea/adv_share_{k}"].append(sum(a for a, l in zip(ab, L) if l == k) / tong if tong > 0 else 0.0)
                return out
        return EATrainer
    return lop_trainer


# ============================ train ============================
def train(a):
    import grpo_spice as GS
    import grpo_luoi as GL
    import sa3_grpo as S3
    nen, co_rb, co_b, _ = ARM[a.arm]
    print(f"[EA-GRPO {VERSION}] arm {a.arm} · nền {nen} · RB {'BẬT' if co_rb else 'tắt'} · B {'BẬT' if co_b else 'tắt'}"
          f" · seed {a.seed} · G {a.G} · xuất phát {a.merged}", flush=True)
    rows = S3.dung_hang_v3(a.data)
    w, cnt = tinh_w([r["action_type"] for r in rows])
    print(f"[trọng số] {'BẬT' if co_b else 'tắt'} · " + " · ".join(f"{k} {w[k]:.4f}" for k in W_BANG)
          + f" · số câu nhắc {dict(sorted(cnt.items()))}", flush=True)
    th = lam_thuong(a.arm, G=a.G)
    GS.dung_hang = lambda *x, **k: (rows, {"nguon": "train_v3.jsonl"})
    GL.dung_bo_cham = lambda *x, **k: None
    GL.lam_thuong = lambda name: th
    GL.STAT = STAT
    a.bundle, a.algo, a.reward, a.probe, a.keys_ck500, a.n_prompt = a.data, "grpo", "spice", False, "", 1000
    a.adapter = os.path.join(a.data, "adapter_s1_seed101")      # chỉ lấy cấu hình LoRA (r, alpha, target) cùng cỡ S1
    GS.MODE.update(reward="spice", G=a.G, seed=a.seed)
    if a.chan_nan:
        # chép từ sa3_grpo.train (14/11): remove_invalid_values chỉ thay logit đã hỏng. Bọc NGOÀI bản sinh theo khúc.
        goc_skk = GS.sinh_theo_khuc

        def skk(model, k, pad_id):
            goc_skk(model, k, pad_id)
            g0 = model.generate

            def gen(*ar, **kw):
                kw.setdefault("remove_invalid_values", True)
                return g0(*ar, **kw)
            model.generate = gen
            print("[chặn NaN] remove_invalid_values=True khi sinh", flush=True)
        GS.sinh_theo_khuc = skk
    if co_b:
        GL.lop_trainer = lop_b(GL.lop_trainer, w)
    os.makedirs(a.out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({"version": VERSION, "arm": a.arm, "seed": a.seed, "nen": nen, "w_k": w, "so_cau_nhac": cnt,
               "B": co_b, "RB": co_rb, "md5_ea_grpo": md5_tep(os.path.abspath(__file__)),
               "md5_ea_referent": md5_tep(os.path.join(here, "ea_referent.py")), "ngay_chot": NGAY_CHOT},
              open(os.path.join(a.out, "ea_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    GL.train(a)


# ============================ selftest (CPU, mục 5.1) ============================
def selftest():
    import types
    import sacrebleu
    gs_fake = types.ModuleType("grpo_spice")                    # không nạp torch/transformers
    gs_fake._text = lambda c: c if isinstance(c, str) else c[0]["content"]
    gs_fake.nwords = lambda s: len((s or "").split())
    sys.modules.setdefault("grpo_spice", gs_fake)
    if "grpo_luoi" not in sys.modules:
        gl_fake = types.ModuleType("grpo_luoi"); gl_fake.LAST = {}
        sys.modules["grpo_luoi"] = gl_fake
    GL = sys.modules["grpo_luoi"]
    chrf = lambda y, g: sacrebleu.sentence_chrf(y, [g]).score / 100
    fake = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": 0.5}}, "ref": []} for _ in hyp]

    def cam(hyp, ref, nhan=""):
        raise AssertionError("⛔ SPICE bị gọi ở arm không được gọi SPICE")
    ok = []

    # 1. AR = MATCH ngoài nhánh định tuyến
    for g, at in (("Click on the Settings icon", "click"), ("Wait for the page to load", "wait")):
        for y in ("Click on the Settings icon", "Swipe up on the screen", "Go back", "Tap the search bar"):
            for s in (0.0, 0.37, 1.0):
                r, dt = r_nen("ar", y, g, at, s, chrf(y, g))
                assert r == spice_match(y, g, s) and not dt, (g, y, s, r)
    ok.append("1")
    # 2. câu rỗng ⇒ 0 ở mọi arm
    for nen in ("spice", "chrf", "ar", "arc"):
        assert r_nen(nen, "", "Go back to the previous page", "navigate_back", 1.0, 1.0) == (0.0, False)
        assert r_nen(nen, "   ", "Click on OK", "click", 1.0, 1.0)[0] == 0.0
    ok.append("2")

    def kiem_back_scroll(nen):
        gb = "Go back to the previous page"
        assert abs(chrf("Go back to the previous screen", gb) - 0.79) < 0.01
        assert r_nen(nen, "Go back to the previous screen", gb, "navigate_back", 0.0, 0.79)[0] == 1.0
        assert r_nen(nen, gb, gb, "navigate_back", 0.0, 1.0)[0] == 1.0
        assert r_nen(nen, "Click on the back arrow at the top left", gb, "navigate_back", 0.0, 0.2)[0] == 1.0
        assert r_nen(nen, "Click on the close icon", gb, "navigate_back", 1.0, 0.2)[0] == 0.0
        gsc = "Scroll down to view more"
        ru = r_nen(nen, "Scroll up", gsc, "scroll", 0.0, 0.3)[0]           # c = 0,3 theo đặc tả (chrF thật 0,222)
        rm = r_nen(nen, "Click on the menu", gsc, "scroll", 1.0, 0.5)[0]
        assert ru > rm and rm == 0.0, (ru, rm)
        assert r_nen(nen, "Scroll up", gsc, "scroll", 0.0, chrf("Scroll up", gsc))[0] > 0
        assert r_nen(nen, gsc, gsc, "scroll", 1.0, 1.0)[0] == 1.0
        return [r_nen(nen, y, g, at, s, c)[0] for y, g, at, s, c in (
            ("Go back to the previous screen", gb, "navigate_back", 0.0, 0.79), ("Click on the close icon", gb, "navigate_back", 1.0, 0.2),
            ("Scroll up", gsc, "scroll", 0.0, 0.3), ("Click on the menu", gsc, "scroll", 1.0, 0.5))]
    # 3–4. back, scroll
    kq_ar = kiem_back_scroll("ar")
    ok += ["3", "4"]
    # 5. trọng số B và nhân advantage
    ats = ["click"] * 616 + ["long_press"] * 6 + ["scroll"] * 135 + ["open_app"] * 85 + ["wait"] * 70 \
        + ["input_text"] * 49 + ["navigate_back"] * 39
    w, _ = tinh_w(ats)
    import torch

    class Goc:
        model = types.SimpleNamespace(training=True)

        def __init__(self):
            self._metrics = {"train": collections.defaultdict(list)}

        def _generate_and_score_completions(self, inputs):
            return {"advantages": torch.tensor([1.0, -1.0, 0.5])}
    T = lop_b(lambda: Goc, w)()()
    out = T._generate_and_score_completions([{"action_type": x} for x in ("click", "navigate_back", "scroll")])
    assert torch.allclose(out["advantages"], torch.tensor([1.0, -3.0, 0.5 * w["scroll"]])), out
    assert abs(0.5 * w["scroll"] - 0.5 * 2.1465) < 1e-3
    assert abs(T._metrics["train"]["ea/adv_share_navigate_back"][0] - 3 / (1 + 3 + 0.5 * w["scroll"])) < 1e-6
    ok.append("5")
    # 6. lô giả không RB, SPICE giả f = 0,5
    gb = "Go back to the previous page"
    ys = ["Click on the Settings icon", "", "Go back to the previous screen", "Click on the menu"]
    gold = ["Click on the Settings icon", "Click on the Settings icon", gb, gb]
    at = ["click", "click", "navigate_back", "navigate_back"]
    sm = [spice_match(y, g, 0.5) for y, g in zip(ys, gold)]
    for arm in ("MATCH", "AR+B"):
        r = lam_thuong(arm, spice_fn=fake)(ys, gold, at)
        assert r[1] == 0.0 and r[0] == sm[0], (arm, r)
        if arm == "AR+B":
            assert r[2] == 1.0 and r[3] == 0.0, (arm, r)
        else:
            assert r[2] == sm[2] and r[3] == sm[3], (arm, r)
        assert GL.LAST["r"] == r, (arm, GL.LAST)
    ok.append("6")
    # 7. CHRF bằng đúng sa3_grpo.lam_thuong("chrF"), không gọi SPICE
    import sa3_grpo as S3
    r_ea = lam_thuong("CHRF", spice_fn=cam)(ys, gold, at)
    r_s3 = S3.lam_thuong("chrF", spice_fn=cam)(ys, gold, at)
    assert r_ea == r_s3 and r_ea[1] == 0.0, (r_ea, r_s3)
    lam_thuong("EAC", spice_fn=cam)(ys * 2, gold * 2, at * 2, key=["a"] * 8)     # EAC cũng không gọi SPICE
    ok.append("7")
    # 8. AR-chrF: gold tap ⇒ bằng CHRF; back/scroll như AR
    for y in ("Click on the Settings icon", "Swipe up on the screen", "Go back", "Tap the search bar"):
        g = "Click on the Settings icon"
        assert r_nen("arc", y, g, "click", 0.3, chrf(y, g)) == r_nen("chrf", y, g, "click", 0.3, chrf(y, g))
    assert kiem_back_scroll("arc") == kq_ar
    ok.append("8")
    # 9. referent, 25 ví dụ
    sai = [(y, referent(y), k) for y, k in VI_DU if referent(y) != k]
    assert len(VI_DU) == 25 and not sai, sai
    ok.append("9")
    # 10. RB trên nhóm giả
    rr = rb_nhom([0.9, 0.5, 0.7, 0.1, 0.3, 0.3, 0.6, 0.0], list("aaabbcc") + ["∅"])
    assert all(abs(x - y) < 1e-9 for x, y in zip(rr, [0.7, 0.7, 0.7, 0.2, 0.2, 0.45, 0.45, 0.0])), rr
    ok.append("10")
    # 11. tương đương giữa các arm trên lô 2 key × 8 câu (một câu nhắc chạm, một câu nhắc back)
    gt, gbk = "Click on the Settings icon", "Go back to the previous page"
    yt = ["Click on the Settings icon", "Tap on the settings icon at the top", "Click on the Wi-Fi option", "",
          "Click on the search bar", "Select Settings", "Go back", "Click on the Wi-Fi toggle"]
    yb = ["Go back to the previous screen", "Click on the back arrow at the top left", "Click on the close icon", "",
          "Navigate back", "Swipe up", "Tap the menu", "Go back"]
    sp_gia = {y: (0.1 + 0.07 * i) for i, y in enumerate(yt + yb) if y}
    fk = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": sp_gia[h]}}, "ref": []} for h in hyp]
    YS, GO, AT, KE = yt + yb, [gt] * 8 + [gbk] * 8, ["click"] * 8 + ["navigate_back"] * 8, ["k_tap"] * 8 + ["k_back"] * 8
    R = {arm: lam_thuong(arm, spice_fn=fk)(YS, GO, AT, key=KE) for arm in ARMS}
    lop_t = [referent(y) for y in yt]
    rb_match = rb_nhom(R["MATCH"][:8], lop_t)
    rb_chrf = rb_nhom(R["CHRF"][:8], lop_t)
    arc_back = [r_nen("arc", y, gbk, "navigate_back", 0.0, chrf(y, gbk) if y else 0.0)[0] for y in yb]
    assert R["EA"][8:] == R["AR+B"][8:] and R["EA"][:8] == rb_match, R["EA"]
    assert R["RB+B"][:8] == rb_match and R["RB+B"][8:] == R["MATCH"][8:], R["RB+B"]
    assert R["ARRB"] == R["EA"]
    assert R["EAC"][:8] == rb_chrf and R["EAC"][8:] == arc_back, R["EAC"]
    assert len(set(lop_t)) < 8 and rb_match != R["MATCH"][:8], "lô thử phải có lớp gộp được"
    ok.append("11")
    # 12. chốt chặn gom nhóm
    for kw in ({"key": ["k_tap"] * 7 + ["k_back"] * 9}, {}):
        try:
            lam_thuong("EA", spice_fn=fk)(YS, GO, AT, **kw)
            raise AssertionError(f"⛔ không STOP với {kw}")
        except SystemExit as e:
            assert "STOP" in str(e), e
    ok.append("12")
    print(f"✅ selftest ea_grpo ĐẠT ({VERSION}: {len(ok)}/12 phép thử · {', '.join(ok)})", flush=True)


# ============================ replay (CPU, mục 5.2) ============================
PHAI_RA = """SPICE-MATCH dựng lại khớp 100% · câu nhắc tap AR ≠ MATCH: 0 · ARC ≠ chrF: 0 · EA ≠ RB (tap): 0 · EA ≠ AR (không tap): 0
tap concordance: MATCH 0.6766 · SA-SPICE-v3 0.7708 · AR 0.6766 · chrF 0.7941 · ARC 0.7941 · RB 0.7135 · EA 0.7135 · EAC 0.8179
navigate_back  MATCH 22 nhóm 37/120 · 36.9 · 0.786 | SA 36/120 · 53.3 · 0.948 | chrF 32/120 · 53.7 · 0.936 | AR 0/120 · 72.5 · 1.000
scroll         MATCH 66 nhóm 91/289 · 84.7 · 0.720 | SA 81/289 · 160.2 · 0.964 | chrF 94/289 · 128.6 · 0.871 | AR 12/289 · 205.0 · 1.000
open_app       MATCH 23 nhóm 3/137 · 70.3 · 0.996 | SA 6/137 · 70.2 · 1.000 | chrF 15/137 · 58.5 · 0.928 | AR 1/137 · 71.7 · 1.000
input_text     MATCH 16 nhóm 30/89 · 30.6 · 0.840 | SA 27/89 · 41.2 · 0.983 | chrF 29/89 · 31.2 · 0.857 | AR 5/89 · 49.4 · 1.000
tỉ phần |adv| tự nhiên→×w (std0):
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  chrF  tap 68.5→47.3 · scroll 11.0→16.3 · open_app 7.9→14.7 · wait 3.1→2.1 · input_text 5.5→11.3 · back 4.0→8.2 · std0 94
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139
  ARC   tap 69.6→48.8 · scroll 11.0→16.6 · open_app 7.9→15.0 · wait 3.2→2.2 · input_text 5.3→11.0 · back 3.0→6.3 · std0 105
  RB    tap 67.2→46.0 · scroll 12.3→18.0 · open_app 5.3→9.8 · wait 3.7→2.6 · input_text 6.8→14.0 · back 4.7→9.6 · std0 255
  EA    tap 65.0→43.5 · scroll 12.8→18.3 · open_app 8.8→16.0 · wait 3.6→2.4 · input_text 6.3→12.6 · back 3.6→7.2 · std0 221
  EAC   tap 65.1→43.7 · scroll 12.7→18.2 · open_app 9.1→16.5 · wait 3.6→2.4 · input_text 6.0→12.2 · back 3.5→7.0 · std0 196"""
CO_RB = ("RB", "EA", "EAC")


def adv(R):
    m = sum(R) / len(R)
    sd = math.sqrt(sum((x - m) ** 2 for x in R) / len(R))
    return [(x - m) / (sd + 1e-4) for x in R], max(R) - min(R) < 1e-12


def replay(repo):
    J = lambda p: [json.loads(l) for l in open(os.path.join(repo, p), encoding="utf-8")]
    rows = J("runs/sa_spice_v3/split/train_v3.jsonl")
    assert len(rows) == 1000
    key = lambda r: (r["episode_id"], r["step_id"])
    M = {key(d): d for i in (0, 1) for d in J(f"runs/sa_spice_v3/mau_k1/mau_{i}.jsonl")}
    BU = {key(d): d["R"] for d in J("runs/sa_spice_v3/screen/out/sa3_screen_buoc.jsonl")}
    assert len(M) == 1000 and len(BU) == 1000
    EX = {}
    for k in range(1, 9):
        sub = "k0123" if k <= 3 else "k45678"
        EX[k] = {key(o): int(o.get("executable", 0)) for o in J(f"runs/sa_spice_v3/cham_k2/{sub}/score/score_k{k}_raw.jsonl")}
    w, _ = tinh_w([r["action"]["action_type"] for r in rows])

    lech = n_cau = tap_lech = arc_lech = ea_rb_lech = ea_ar_lech = 0
    NH = {}
    for r in rows:
        k_ = key(r); g = r["target_instruction"]; at = r["action"]["action_type"]
        m = M[k_]; Rf = BU[k_]
        cands = [m["greedy"]] + list(m["mau"])
        assert len(cands) == 9 and len(Rf) == 9
        Rr = {a: [] for a in ("MATCH", "SA", "chrF", "AR", "ARC")}
        lab, lop = [], []
        for j, y in enumerate(cands):
            y = (y or "").strip()
            RR = Rf[j]["R"]
            if not y:
                rm = ra = rc = rac = 0.0
                assert RR["SPICE-MATCH"] == 0.0
            else:
                d = penalty(y, g)
                s = (RR["SPICE-MATCH"] - 0.1 + d) / 0.8
                c = RR["chrF"] + d if RR["chrF"] > 0 else 0.0
                rm = spice_match(y, g, s)
                ra, _ = r_nen("ar", y, g, at, s, c)
                rc, _ = r_nen("chrf", y, g, at, s, c)
                rac, _ = r_nen("arc", y, g, at, s, c)
            n_cau += 1
            lech += abs(rm - RR["SPICE-MATCH"]) > 1e-9
            if loai(at) == "tap":
                tap_lech += ra != rm
                arc_lech += rac != rc
            if j:
                Rr["MATCH"].append(RR["SPICE-MATCH"]); Rr["SA"].append(RR["SA-SPICE-v3"])
                Rr["chrF"].append(rc); Rr["AR"].append(ra); Rr["ARC"].append(rac)
                lop.append(referent(y))
                if dinh_tuyen(g, at):          # khác loại = mọi câu không đúng loại, kể cả rỗng và không phân loại được
                    lab.append("dung" if y and dung_loai(y, V.CANON[at]) == 1.0 else "khac")
                else:
                    lab.append(None)
        cham = at in CHAM
        Rr["RB"] = rb_nhom(Rr["MATCH"], lop) if cham else list(Rr["MATCH"])
        Rr["EA"] = rb_nhom(Rr["AR"], lop) if cham else list(Rr["AR"])
        Rr["EAC"] = rb_nhom(Rr["ARC"], lop) if cham else list(Rr["ARC"])
        if cham:
            ea_rb_lech += sum(a != b for a, b in zip(Rr["EA"], Rr["RB"]))
        else:
            ea_ar_lech += sum(a != b for a, b in zip(Rr["EA"], Rr["AR"]))
        NH[k_] = {"R": Rr, "lab": lab, "at": at, "r": r}
    L = [f"SPICE-MATCH dựng lại khớp {100 * (n_cau - lech) / n_cau:.0f}% · câu nhắc tap AR ≠ MATCH: {tap_lech}"
         f" · ARC ≠ chrF: {arc_lech} · EA ≠ RB (tap): {ea_rb_lech} · EA ≠ AR (không tap): {ea_ar_lech}"]

    T = [x for x in NH.values() if x["at"] in CHAM and "x" in x["r"]["action"]]
    assert len(T) == 622, len(T)
    conc = {}
    for arm in ("MATCH", "SA", "AR", "chrF", "ARC", "RB", "EA", "EAC"):
        n = wn = 0
        for x in T:
            E = [EX[k][key(x["r"])] for k in range(1, 9)]
            a, b, _, _ = group_stats(x["R"][arm], E)
            n += a; wn += b
        conc[arm] = wn / n
    L.append("tap concordance: " + " · ".join(f"{'SA-SPICE-v3' if a == 'SA' else a} {conc[a]:.4f}"
                                             for a in ("MATCH", "SA", "AR", "chrF", "ARC", "RB", "EA", "EAC")))

    for at in ("navigate_back", "scroll", "open_app", "input_text"):
        nh = [x for x in NH.values() if x["at"] == at and "dung" in x["lab"] and "khac" in x["lab"]]
        parts = []
        for arm in ("MATCH", "SA", "chrF", "AR"):
            neg = tot = 0; sa = 0.0; pa = win = 0.0
            for x in nh:
                A, _ = adv(x["R"][arm])
                du = [a for a, l in zip(A, x["lab"]) if l == "dung"]
                kh = [a for a, l in zip(A, x["lab"]) if l == "khac"]
                neg += sum(a < 0 for a in du); tot += len(du); sa += sum(du)
                win += sum((p > q) + 0.5 * (p == q) for p in du for q in kh); pa += len(du) * len(kh)
            parts.append(f"{arm} " + (f"{len(nh)} nhóm " if arm == "MATCH" else "") + f"{neg}/{tot} · {sa:.1f} · {win / pa:.3f}")
        L.append(f"{at:14s} " + " | ".join(parts))

    L.append("tỉ phần |adv| tự nhiên→×w (std0):")
    ten = {"navigate_back": "back"}
    for arm in ("MATCH", "SA", "chrF", "AR", "ARC", "RB", "EA", "EAC"):
        tn, tw, z = collections.Counter(), collections.Counter(), 0
        for x in NH.values():
            A, zs = adv(x["R"][arm]); z += zs
            k = loai(x["at"])
            tn[k] += sum(map(abs, A)); tw[k] += w[k] * sum(map(abs, A))
        sn, sw = sum(tn.values()), sum(tw.values())
        L.append(f"  {arm:5s} " + " · ".join(f"{ten.get(k, k)} {100 * tn[k] / sn:.1f}→{100 * tw[k] / sw:.1f}" for k in THU_TU_IN)
                 + f" · std0 {z}")
    got = "\n".join(L)
    print(got, flush=True)

    num = lambda s: [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]
    lines_g, lines_w = got.splitlines(), PHAI_RA.splitlines()
    bad = []
    if len(lines_g) != len(lines_w):
        bad.append((0, f"{len(lines_g)} dòng", f"{len(lines_w)} dòng"))
    for i, (a, b) in enumerate(zip(lines_g, lines_w)):
        na, nb = num(a), num(b)
        if len(na) != len(nb):
            bad.append((i + 1, a, b)); continue
        tol = [0.0] * len(nb)
        if a.startswith("tap concordance"):              # 8 số theo thứ tự MATCH SA AR chrF ARC RB EA EAC
            tol[5:8] = [0.003] * 3
        nhan = a.split()[0] if a.startswith("  ") else ""
        if nhan in CO_RB:                                 # 12 số tỉ phần + std0 (std0 vẫn so tuyệt đối)
            tol[:12] = [0.1 + 1e-9] * 12
        if any(abs(x - y) > t + 1e-12 for x, y, t in zip(na, nb, tol)):
            bad.append((i + 1, a, b))
    if bad:
        for i, a, b in bad:
            print(f"⛔ dòng {i} LỆCH\n   ra : {a}\n   cần: {b}", flush=True)
        raise SystemExit("⛔ replay LỆCH số mục 5.2 ⇒ không đẩy GPU")
    print("✅ replay ea_grpo ĐẠT: khớp mọi số mục 5.2 (dòng có RB trong dung sai)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    for f in ("--selftest", "--replay", "--train"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--repo"); ap.add_argument("--data"); ap.add_argument("--merged"); ap.add_argument("--out")
    ap.add_argument("--arm", choices=ARMS, default="EA")
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--G", type=int, default=8); ap.add_argument("--bs", type=int, default=4); ap.add_argument("--accum", type=int, default=4)
    ap.add_argument("--beta", type=float, default=0.04); ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--max-steps", type=int, default=500); ap.add_argument("--resume", default=None)
    ap.add_argument("--no-q4", dest="q4", action="store_false"); ap.add_argument("--gen-chunk", type=int, default=0)
    ap.add_argument("--khong-chan-nan", dest="chan_nan", action="store_false")   # mặc định bật (cần --gen-chunk > 0)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.replay:
        assert a.repo, "--replay cần --repo"
        return replay(a.repo)
    assert a.train and a.data and a.merged and a.out
    assert a.seed in SEEDS, f"seed ∈ {SEEDS}"
    train(a)


if __name__ == "__main__":
    main()
