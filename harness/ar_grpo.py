# -*- coding: utf-8 -*-
"""AR-SPICE giai đoạn 1 (report/ACTION_AR_SPICE_GRPO_9_12_2026.md, công thức `ar-spice-1`, đã khoá).

Dùng lại nguyên vòng train của sa3_grpo.py (GRPO từ sft_cont_merged, 1.000 câu nhắc TRAIN-v3, G 8, bs 4 × accum 4,
500 update, lr 1e-5, β 0,04, DAPO, scale_rewards group, chặn NaN), chỉ thay hai thứ:
  1. hàm thưởng: MATCH = SPICE-MATCH mọi câu; AR = định tuyến theo loại thao tác (back · scroll · type · open_app khi
     câu chuẩn trusted), câu còn lại SPICE-MATCH;
  2. arm có hậu tố +B: Â_i ← w_k · Â_i, nhân SAU chuẩn hoá nhóm của TRL, không chuẩn hoá lại.

  python -B ar_grpo.py --selftest                                   # CPU, không cần mô hình hay Java
  python -B ar_grpo.py --replay --repo <thư mục repo>               # CPU, dựng lại số mục 5.2 từ tệp sàng mức 1
  python -B ar_grpo.py --train --arm AR+B --seed 101 --data D --merged W/sft_cont_merged --out W/ar_arpb_101 \
      --no-q4 --gen-chunk 8 --bs 4 --accum 4 --max-steps 500 --resume auto
Câu rỗng ⇒ 0; SPICE None/NaN ⇒ STOP.
"""
import os, re, sys, json, math, time, hashlib, argparse, collections

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sa3_reward_screen import rewards, penalty, clip, group_stats  # noqa: E402
import sa3_action_verify as V    # noqa: E402

VERSION = "ar-spice-1"
ARMS = ("MATCH", "MATCH+B", "AR", "AR+B")
SEEDS = (101, 401, 503, 907)
TAG = {"MATCH": "match", "MATCH+B": "matchpb", "AR": "ar", "AR+B": "arpb"}
DINH_TUYEN = ("back", "scroll", "type", "open_app")
W_BANG = {"tap": 1.0, "wait": 1.0, "scroll": 2.1465, "open_app": 2.7051, "input_text": 3.0, "navigate_back": 3.0}
THU_TU_IN = ("tap", "scroll", "open_app", "wait", "input_text", "navigate_back")
STAT = {"n": 0, "t": 0.0}


# ============================ công thức ============================
def loai(action_type):
    return "tap" if action_type in ("click", "long_press") else action_type


def dinh_tuyen(g, action_type):
    """Câu nhắc thuộc nhánh định tuyến: canon ∈ {back, scroll, type, open_app} và câu chuẩn trusted."""
    return V.CANON.get(action_type) in DINH_TUYEN and V.trusted(g, action_type)


def dung_loai(y, canon):
    """Trả t: 1 đúng loại · 0,5 không phân loại được · 0 loại khác."""
    cy = V.classify(y)
    if cy == canon or (canon == "back" and V.BACK_TGT.search(V.toks(y))):
        return 1.0
    return 0.5 if cy is None else 0.0


def spice_match(y, g, s):
    return rewards(y, g, s, 0, 0, 0, 0.5, 0)["SPICE-MATCH"]          # = clip(0,8·s + 0,1 − d)


def r_ar(y, g, action_type, s, c):
    """AR-SPICE cho một câu; c chỉ dùng ở nhánh định tuyến. Trả (R, có định tuyến hay không)."""
    if not (y or "").strip():
        return 0.0, False
    if not dinh_tuyen(g, action_type):
        return spice_match(y, g, s), False
    canon = V.CANON[action_type]
    t, d = dung_loai(y, canon), penalty(y, g)
    if canon == "back":
        return clip(t - d), True
    return clip(t * (0.5 + 0.5 * c) - d), True


def tinh_w(action_types, n=1000):
    """w_k = 1 với tap và wait; ngược lại min(3, √(p_tap / p_k)). Assert khớp bảng mục 2 (sai số 1e-3)."""
    cnt = collections.Counter(loai(a) for a in action_types)
    assert sum(cnt.values()) == n, (sum(cnt.values()), n)
    p = {k: v / n for k, v in cnt.items()}
    w = {k: (1.0 if k in ("tap", "wait") else min(3.0, math.sqrt(p["tap"] / p[k]))) for k in p}
    assert set(w) == set(W_BANG), f"⛔ loại thao tác lệch bảng: {sorted(w)}"
    for k, v in W_BANG.items():
        assert abs(w[k] - v) < 1e-3, f"⛔ w[{k}] = {w[k]:.4f} ≠ bảng {v}"
    return w, dict(cnt)


# ============================ hàm thưởng ============================
def lam_thuong(arm, spice_fn=None):
    import sacrebleu
    GS = sys.modules.get("grpo_spice")
    if GS is None:
        import grpo_spice as GS
    import grpo_luoi as GL
    if spice_fn is None:
        from h4_spice_tuple_7_11 import spice_chi_tiet as spice_fn
    co_ar = arm in ("AR", "AR+B")

    def thuong(completions, gold, action_type, **kw):
        t0 = time.time()
        ys = [GS._text(c).strip() for c in completions]
        idx = [i for i, y in enumerate(ys) if y]
        SP = {}
        if idx:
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
            if co_ar and dinh_tuyen(g, at):
                c = sacrebleu.sentence_chrf(y, [g]).score / 100
                if c is None or c != c:
                    raise SystemExit(f"⛔ STOP: chrF NaN ở câu {y!r}")
                r, _ = r_ar(y, g, at, SP[i], c)
                nd["định tuyến"] += 1
            else:
                r = spice_match(y, g, SP[i])
                nd["SPICE"] += 1
            out.append(r)
        GL.LAST["r"] = list(out)
        dt = time.time() - t0; STAT["n"] += 1; STAT["t"] += dt
        print(f"[{arm}] lần {STAT['n']} · {len(ys)} câu · {dt:.1f}s · thưởng TB {sum(out) / len(out):.3f}"
              f" · {{SPICE: {nd['SPICE']}, định tuyến: {nd['định tuyến']}, rỗng: {nd['rỗng']}}}"
              f" · số từ TB {sum(map(GS.nwords, ys)) / len(ys):.1f}", flush=True)
        return out
    thuong.__name__ = "r_" + TAG[arm]
    return thuong


# ============================ cân bằng advantage (+B) ============================
def lop_b(goc, w):
    """Trả hàm dựng lớp con của lớp mà `goc()` trả về (cùng cách grpo_ppo.py)."""
    def lop_trainer():
        import torch
        B = goc()

        class ARBTrainer(B):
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
                        mt[f"ar/adv_share_{k}"].append(sum(a for a, l in zip(ab, L) if l == k) / tong if tong > 0 else 0.0)
                return out
        return ARBTrainer
    return lop_trainer


# ============================ train ============================
def train(a):
    import grpo_spice as GS
    import grpo_luoi as GL
    import sa3_grpo as S3
    print(f"[AR-SPICE {VERSION}] arm {a.arm} · seed {a.seed} · xuất phát {a.merged}", flush=True)
    rows = S3.dung_hang_v3(a.data)
    w, cnt = tinh_w([r["action_type"] for r in rows])
    can = a.arm.endswith("+B")
    print(f"[trọng số] {'BẬT' if can else 'tắt'} · " + " · ".join(f"{k} {w[k]:.4f}" for k in W_BANG)
          + f" · số câu nhắc {dict(sorted(cnt.items()))}", flush=True)
    th = lam_thuong(a.arm)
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
    if can:
        GL.lop_trainer = lop_b(GL.lop_trainer, w)
    os.makedirs(a.out, exist_ok=True)
    json.dump({"version": VERSION, "arm": a.arm, "seed": a.seed, "w_k": w, "so_cau_nhac": cnt, "can_bang": can,
               "md5_script": hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()},
              open(os.path.join(a.out, "ar_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    GL.train(a)


# ============================ selftest (CPU) ============================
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

    # 1. tap và wait: AR bằng đúng SPICE-MATCH
    for g, at in (("Click on the Settings icon", "click"), ("Wait for the page to load", "wait")):
        for y in ("Click on the Settings icon", "Swipe up on the screen", "Go back", "Tap the search bar"):
            for s in (0.0, 0.37, 1.0):
                r, dt = r_ar(y, g, at, s, chrf(y, g))
                assert r == spice_match(y, g, s) and not dt, (g, y, s, r)
    # 2. câu rỗng
    assert r_ar("", "Go back to the previous page", "navigate_back", 1.0, 1.0) == (0.0, False)
    assert r_ar("   ", "Click on OK", "click", 1.0, 1.0)[0] == 0.0
    # 3. back
    gb = "Go back to the previous page"
    assert abs(chrf("Go back to the previous screen", gb) - 0.79) < 0.01
    assert r_ar("Go back to the previous screen", gb, "navigate_back", 0.0, 0.79)[0] == 1.0
    assert r_ar(gb, gb, "navigate_back", 0.0, 1.0)[0] == 1.0
    assert r_ar("Click on the back arrow at the top left", gb, "navigate_back", 0.0, 0.2)[0] == 1.0
    assert r_ar("Click on the close icon", gb, "navigate_back", 1.0, 0.2)[0] == 0.0
    # 4. scroll
    gsc = "Scroll down to view more"
    ru = r_ar("Scroll up", gsc, "scroll", 0.0, 0.3)[0]          # c = 0,3 theo đặc tả (chrF thật 0,222, cũng > 0)
    assert ru > 0 and r_ar("Scroll up", gsc, "scroll", 0.0, chrf("Scroll up", gsc))[0] > 0
    assert ru > 0 and r_ar("Click on the menu", gsc, "scroll", 1.0, 0.5)[0] == 0.0, ru
    assert r_ar(gsc, gsc, "scroll", 1.0, 1.0)[0] == 1.0
    # 5. trọng số và nhân advantage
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
    sh = T._metrics["train"]
    assert abs(sh["ar/adv_share_navigate_back"][0] - 3 / (1 + 3 + 0.5 * w["scroll"])) < 1e-6
    # 6. hàm thưởng với SPICE giả f = 0,5
    fake = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": 0.5}}, "ref": []} for _ in hyp]
    ys = ["Click on the Settings icon", "", "Go back to the previous screen", "Click on the menu"]
    gold = ["Click on the Settings icon", "Click on the Settings icon", gb, gb]
    at = ["click", "click", "navigate_back", "navigate_back"]
    sm = [spice_match(y, g, 0.5) for y, g in zip(ys, gold)]
    for arm in ARMS:
        r = lam_thuong(arm, spice_fn=fake)(ys, gold, at)
        assert r[1] == 0.0 and r[0] == sm[0], (arm, r)
        if arm.startswith("AR"):
            assert r[2] == 1.0 and r[3] == 0.0, (arm, r)
        else:
            assert r[2] == sm[2] and r[3] == sm[3], (arm, r)
        assert GL.LAST["r"] == r, (arm, GL.LAST)
    print(f"✅ selftest ar_grpo ĐẠT ({VERSION}: tap/wait = SPICE-MATCH, rỗng 0, back, scroll, w_k, ×w_k, 4 arm, LAST)", flush=True)


# ============================ replay (CPU, mục 5.2) ============================
PHAI_RA = """SPICE-MATCH dựng lại khớp 100% · câu nhắc tap AR ≠ MATCH: 0
tap concordance: MATCH 0.6766 · SA-SPICE-v3 0.7708 · AR 0.6766
navigate_back  MATCH 22 nhóm 37/120 · 36.9 · 0.786 | SA 36/120 · 53.3 · 0.948 | AR 0/120 · 72.5 · 1.000
scroll         MATCH 66 nhóm 91/289 · 84.7 · 0.720 | SA 81/289 · 160.2 · 0.964 | AR 12/289 · 205.0 · 1.000
open_app       MATCH 23 nhóm 3/137 · 70.3 · 0.996 | SA 6/137 · 70.2 · 1.000 | AR 1/137 · 71.7 · 1.000
input_text     MATCH 16 nhóm 30/89 · 30.6 · 0.840 | SA 27/89 · 41.2 · 0.983 | AR 5/89 · 49.4 · 1.000
tỉ phần |adv| tự nhiên→×w (std0):
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139"""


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
    import sacrebleu

    lech = n_cau = tap_lech = 0
    NH = {}                                   # key → dict(arm → 8 reward), nhãn loại 8 câu
    for r in rows:
        k_ = key(r); g = r["target_instruction"]; at = r["action"]["action_type"]
        m = M[k_]; Rf = BU[k_]
        cands = [m["greedy"]] + list(m["mau"])
        assert len(cands) == 9 and len(Rf) == 9
        RM, RS, RA, lab = [], [], [], []
        for j, y in enumerate(cands):
            y = (y or "").strip()
            RR = Rf[j]["R"]
            if not y:
                rm = ra = 0.0
                assert RR["SPICE-MATCH"] == 0.0
            else:
                d = penalty(y, g)
                s = (RR["SPICE-MATCH"] - 0.1 + d) / 0.8
                c = RR["chrF"] + d if RR["chrF"] > 0 else 0.0
                rm = spice_match(y, g, s)
                ra, _ = r_ar(y, g, at, s, c)
            n_cau += 1
            lech += abs(rm - RR["SPICE-MATCH"]) > 1e-9
            if loai(at) == "tap":
                tap_lech += ra != rm
            if j:
                RM.append(RR["SPICE-MATCH"]); RS.append(RR["SA-SPICE-v3"]); RA.append(ra)
                if dinh_tuyen(g, at):          # khác loại = mọi câu không đúng loại, kể cả rỗng và không phân loại được
                    lab.append("dung" if y and dung_loai(y, V.CANON[at]) == 1.0 else "khac")
                else:
                    lab.append(None)
        NH[k_] = {"R": {"MATCH": RM, "SA": RS, "AR": RA}, "lab": lab, "at": at, "r": r}
    L = [f"SPICE-MATCH dựng lại khớp {100 * (n_cau - lech) / n_cau:.0f}% · câu nhắc tap AR ≠ MATCH: {tap_lech}"]

    # concordance tap (622 câu nhắc có toạ độ)
    T = [x for x in NH.values() if x["at"] in ("click", "long_press") and "x" in x["r"]["action"]]
    conc = {}
    for arm in ("MATCH", "SA", "AR"):
        n = wn = 0
        for x in T:
            E = [EX[k][key(x["r"])] for k in range(1, 9)]
            a, b, _, _ = group_stats(x["R"][arm], E)
            n += a; wn += b
        conc[arm] = wn / n
    L.append(f"tap concordance: MATCH {conc['MATCH']:.4f} · SA-SPICE-v3 {conc['SA']:.4f} · AR {conc['AR']:.4f}")

    # nhóm gold trusted có cả câu đúng loại lẫn khác loại
    for at in ("navigate_back", "scroll", "open_app", "input_text"):
        nh = [x for x in NH.values() if x["at"] == at and "dung" in x["lab"] and "khac" in x["lab"]]
        parts = []
        for arm in ("MATCH", "SA", "AR"):
            neg = tot = 0; sa = 0.0; pa = win = 0.0
            for x in nh:
                A, _ = adv(x["R"][arm])
                du = [a for a, l in zip(A, x["lab"]) if l == "dung"]
                kh = [a for a, l in zip(A, x["lab"]) if l == "khac"]
                neg += sum(a < 0 for a in du); tot += len(du); sa += sum(du)
                win += sum((p > q) + 0.5 * (p == q) for p in du for q in kh); pa += len(du) * len(kh)
            parts.append(f"{arm} " + (f"{len(nh)} nhóm " if arm == "MATCH" else "") + f"{neg}/{tot} · {sa:.1f} · {win / pa:.3f}")
        L.append(f"{at:14s} " + " | ".join(parts))

    # tỉ phần |advantage| theo loại, tự nhiên và × w_k
    L.append("tỉ phần |adv| tự nhiên→×w (std0):")
    ten = {"navigate_back": "back"}
    for arm in ("MATCH", "SA", "AR"):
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
    num = lambda s: re.findall(r"-?\d+(?:\.\d+)?", s)
    lines_g, lines_w = got.splitlines(), PHAI_RA.splitlines()
    bad = [(i + 1, a, b) for i, (a, b) in enumerate(zip(lines_g, lines_w)) if num(a) != num(b)]
    if len(lines_g) != len(lines_w):
        bad.append((0, f"{len(lines_g)} dòng", f"{len(lines_w)} dòng"))
    if bad:
        for i, a, b in bad:
            print(f"⛔ dòng {i} LỆCH\n   ra : {a}\n   cần: {b}", flush=True)
        raise SystemExit("⛔ replay LỆCH số mục 5.2 ⇒ không đẩy GPU")
    print("✅ replay ar_grpo ĐẠT: khớp mọi số mục 5.2", flush=True)


def main():
    ap = argparse.ArgumentParser()
    for f in ("--selftest", "--replay", "--train"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--repo"); ap.add_argument("--data"); ap.add_argument("--merged"); ap.add_argument("--out")
    ap.add_argument("--arm", choices=ARMS, default="AR+B")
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
