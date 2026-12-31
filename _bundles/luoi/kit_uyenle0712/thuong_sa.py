# -*- coding: utf-8 -*-
"""Phần thưởng SA-SPICE-v3 chạy TỪ S1 trong lưới RL (29/12/2026): một hàng nữa cho bảng so phần thưởng.

Khác lượt SA-SPICE-v3 đã có (sa3_grpo.py, từ SFT-cont, 1.000 câu nhắc TRAIN-v3): ở đây mọi thứ giữ như ck500
(S1 hoà + LoRA mới, cùng 1.000 câu nhắc và thứ tự, hạt 101, G 8, lr 1e-5, β 0,04, 500 bước), chỉ đổi phần thưởng:
  R = clip(0,8·[α·SPICE + (1−α)·chrF/100] + 0,2·A − d),  α = 0,8·min(1, K_g/3),  d = min(0,05; 0,02·max(0, từ câu − từ câu chuẩn − 3))
Công thức lấy thẳng từ sa3_reward_screen.rewards, A từ sa3_action_verify (sa3-verify-3), nên trùng lượt cũ.

Hai điểm khác mã phải khai:
  - SPICE NaN/None ⇒ 0 như grpo_spice.spice_batch của ck500 (sa3_grpo.py thì dừng hẳn). Có đếm trong log ("NaN n").
  - remove_invalid_values=True lúc sinh (như sa3_grpo.py từ 14/11): chỉ thay logit đã NaN/inf, phân phối lành giữ nguyên.

  python thuong_sa.py --selftest-sa [--gia]        # CPU; --gia: SPICE giả, không cần Java
  python thuong_sa.py --train --reward sa_v3 --bundle B --merged M --out O --resume auto     (cờ khác như grpo_luoi.py)
"""
import os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grpo_luoi as GL          # noqa: E402
import grpo_spice as GS         # noqa: E402
import sa3_action_verify as V   # noqa: E402
from sa3_reward_screen import rewards, k_gold  # noqa: E402

TEN, ARM = "sa_v3", "SA-SPICE-v3"
STAT = {"n": 0, "nan": 0}
_dung, _lam, _skk = GL.dung_bo_cham, GL.lam_thuong, GS.sinh_theo_khuc


def dung_bo_cham(name, bundle):
    return None if name == TEN else _dung(name, bundle)


def lam_thuong(name, spice_fn=None):
    if name != TEN:
        return _lam(name)
    import sacrebleu
    if spice_fn is None:
        from h4_spice_tuple_7_11 import spice_chi_tiet as spice_fn

    def thuong(completions, gold, action_type, **kw):
        t0 = time.time()
        ys = [GS._text(c).strip() for c in completions]
        assert len(ys) == len(gold) == len(action_type) and all(action_type), "⛔ thiếu action_type"
        idx = [i for i, y in enumerate(ys) if y]
        SP = {}
        if idx:
            for i, o in zip(idx, spice_fn([ys[i] for i in idx], [gold[i] for i in idx], nhan=f"spice {STAT['n'] + 1}")):
                f = o["scores"]["All"]["f"]
                if f is None or f != f:
                    f = 0.0; STAT["nan"] += 1
                SP[i] = (float(f), k_gold(o["ref"]))
        out, nA = [], {0.0: 0, 0.5: 0, 1.0: 0}
        for i, (y, g, at) in enumerate(zip(ys, gold, action_type)):
            if not y:
                out.append(0.0); continue
            A, _ = V.score_action(y, g, at); nA[A] += 1
            s, K = SP[i]
            out.append(rewards(y, g, s, sacrebleu.sentence_chrf(y, [g]).score / 100, 0.0, 0.0, A, K)[ARM])
        GL.LAST["r"] = list(out)
        dt = time.time() - t0
        STAT["n"] += 1
        GL.STAT["n"] += 1; GL.STAT["t"] += dt
        print(f"[{TEN}] lần {STAT['n']} · {len(ys)} câu · {dt:.1f}s · thưởng TB {sum(out) / len(out):.3f}"
              f" · SPICE TB {sum(x[0] for x in SP.values()) / max(len(SP), 1):.3f} · A=1/0,5/0 {nA[1.0]}/{nA[0.5]}/{nA[0.0]}"
              f" · số từ TB {sum(map(GS.nwords, ys)) / len(ys):.1f} · rỗng {len(ys) - len(idx)} · NaN {STAT['nan']}", flush=True)
        return out
    thuong.__name__ = f"r_{TEN}"
    return thuong


def sinh_theo_khuc(model, k, pad_id):
    _skk(model, k, pad_id)
    g0 = model.generate

    def gen(*ar, **kw):
        kw.setdefault("remove_invalid_values", True)
        return g0(*ar, **kw)
    model.generate = gen
    print("[chặn NaN] remove_invalid_values=True khi sinh", flush=True)


def cai():
    if TEN not in GL.REWARDS:
        GL.REWARDS = tuple(GL.REWARDS) + (TEN,)
    GL.dung_bo_cham, GL.lam_thuong, GS.sinh_theo_khuc = dung_bo_cham, lam_thuong, sinh_theo_khuc


def selftest(gia):
    import sacrebleu
    cai()
    V.selftest()
    fake = lambda hyp, ref, nhan="": [{"scores": {"All": {"f": float("nan") if h == "nan" else 0.5}},
                                       "ref": ["button", "button | ok"]} for h in hyp]
    g, at = "Click on the OK button", "click"
    y = ["Click the OK button", "", "Scroll down", "nan"]
    r = lam_thuong(TEN, spice_fn=fake)(y, [g] * 4, [at] * 4)
    al = 0.8 * 2 / 3                                     # K_g = 2
    c = lambda s: sacrebleu.sentence_chrf(s, [g]).score / 100
    assert abs(r[0] - min(1, 0.8 * (al * 0.5 + (1 - al) * c(y[0])) + 0.2)) < 1e-12, r
    assert r[1] == 0.0
    assert abs(r[2] - (0.8 * (al * 0.5 + (1 - al) * c(y[2])) + 0.1)) < 1e-12, r      # sai loại ⇒ A = 0,5
    assert STAT["nan"] == 1 and abs(r[3] - (0.8 * (1 - al) * c("nan") + 0.1)) < 1e-12, r
    dai = "Click on the OK button at the very bottom of this screen and then wait"
    r2 = lam_thuong(TEN, spice_fn=fake)([dai], [g], [at])[0]
    assert abs(r2 - (0.8 * (al * 0.5 + (1 - al) * c(dai)) + 0.2 - 0.05)) < 1e-12, r2  # phạt chặn ở 0,05
    assert GL.LAST["r"] == [r2] and TEN in GL.REWARDS and GL.lam_thuong is lam_thuong
    if not gia:                                          # SPICE thật; so thẳng với hàm của ck500
        ys = ["Click on the search bar", "Click on the play button", "Swipe up"]
        gs = ["Click on the search bar"] * 3
        from h4_spice_tuple_7_11 import spice_chi_tiet
        ct = [o["scores"]["All"]["f"] for o in spice_chi_tiet(ys, gs)]
        assert all(abs(a - b) < 1e-9 for a, b in zip(ct, GS.spice_batch(ys, gs))), ct
        r3 = GL.lam_thuong(TEN)(ys, gs, ["click"] * 3)
        assert r3[0] > 0.95 and r3[0] > r3[1] > r3[2], r3
        print("  thưởng SPICE thật:", [round(x, 4) for x in r3], flush=True)
    print(f"✅ selftest thưởng SA ĐẠT · SPICE {'GIẢ' if gia else 'THẬT'}", flush=True)


if __name__ == "__main__":
    if "--selftest-sa" in sys.argv:
        selftest("--gia" in sys.argv)
    else:
        cai()
        GL.main()
