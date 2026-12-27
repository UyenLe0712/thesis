# -*- coding: utf-8 -*-
"""RW1 · mô hình và tokenizer GIẢ cho fixture CPU. Không phải Qwen; số ở đây không nói gì về hiệu quả."""
import hashlib, math
import torch
from rw1_probe import CFG, code_sha, run

PIECES = ["<eos>", "<pad>", "Click", "Tap", "Swipe", "Press", " on", " the", " Sec", "urity", " Notifications", " Settings", " tab", " button",
          ".", " ", b"\xe2\x9a", b"\x99", " up", "ification", " icon", " back", " a", " Menu", " Not", "ifications", " the Menu tab", ","]
ID = {p: i for i, p in enumerate(PIECES)}
H = 24


def seed_of(*x):
    return int(hashlib.sha256(repr(x).encode()).hexdigest()[:12], 16)


def rnd(shape, *x):
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed_of(*x)))


class FakeRunner:
    eos, special = {0}, {0, 1}
    grid = [1, 8, 6]                                                # 4×3 ô sau gộp

    def __init__(self, scripts):
        self.scripts, self.table = scripts, rnd((len(PIECES), H), "emb")

    def decode(self, ids):
        return b"".join(p if isinstance(p, bytes) else p.encode() for p in (PIECES[i] for i in ids)).decode("utf-8", "replace")

    def text(self, ids):
        return self.decode([i for i in ids if i not in self.special]).strip()

    def encode(self, s):
        """Tham lam dài nhất; cho phép một từ nhiều token."""
        b, out = s.encode(), []
        ps = sorted(((p if isinstance(p, bytes) else p.encode(), i) for p, i in ID.items()), key=lambda x: -len(x[0]))
        while b:
            p, i = next((p, i) for p, i in ps if b.startswith(p))
            out.append(i)
            b = b[len(p):]
        return out

    def prompt(self, v):
        return dict(img=v["image"], h=rnd((H,), "h", v["goal"], tuple(v["history"])), V=rnd((12, H), "V", v["image"]))

    def logits(self, ctx, prefix):
        ids, riv = self.scripts[ctx["img"]]
        s = -3 + .5 * torch.tanh(rnd((len(PIECES),), "n", tuple(prefix)))
        t = len(prefix)
        if list(prefix) == ids[:t] and t < len(ids):
            s[ids[t]] = 10.0
            for v, gap in riv.get(t, []):
                s[v] = 10.0 - gap
        else:                                                        # ngoài kịch bản: phụ thuộc đúng tiền tố mới
            s[0 if t >= len(ids) else 12 + seed_of("x", tuple(prefix)) % 2] = 10.0
        return s

    def greedy(self, ctx, hook=None):
        ids, sc = [], []
        while len(ids) < CFG["max_new_tokens"]:
            s = self.logits(ctx, ids)
            sc.append(s)
            ids.append(int(s.argmax()) if hook is None else hook(list(ids), s))
            if ids[-1] in self.eos:
                break
        return ids, sc, self.grid

    def teacher(self, ctx, prefix):
        return self.logits(ctx, prefix)


def fixture():
    c, on, the, sec, ur, noti, st, tab, e = (ID[x] for x in ("Click", " on", " the", " Sec", "urity", " Notifications", " Settings", " tab", "<eos>"))
    base = [c, on, the, sec, ur, tab, e]
    S = {  # khoá: (loại, exec, câu, đối thủ {vị trí: [(id, khoảng cách logit)]})
        1: ("click", 0, base, {3: [(noti, .3)]}), 2: ("click", 0, base, {3: [(noti, 2.0)]}), 3: ("click", 1, base, {3: [(noti, .2)]}),
        4: ("click", 0, base, {3: [(ID["."], .1), (noti, 1.0)]}), 5: ("long_press", 0, [ID["Swipe"], ID[" up"], e], {}),
        6: ("navigate_back", None, [ID["Press"], ID[" back"], e], {}), 7: ("scroll", None, [ID["Swipe"], ID[" up"], e], {}),
        8: ("click", 1, [c, e], {}), 9: ("input_text", None, [ID["Tap"], on, the, st, e], {3: [(sec, .3)]})}
    recs, truth, scr = [], {}, {}
    for k, (loai, ex, ids, riv) in S.items():
        im = f"gia_{k}.png"
        scr[im] = (ids, riv)
        recs.append(dict(episode_id=k, step_id=0, image=im, goal=f"mục tiêu {k}", history=[], action=dict(action_type=loai), package=f"p{k % 4}", w=300, h=400,
                         target_instruction="BẪY"))
        truth[(k, 0)] = dict(loai=loai, exec=ex, package=f"p{k % 4}", w=300, h=400, box=[0, 0, 90, 90], box_neg=[200, 200, 290, 290])
    R = FakeRunner(scr)
    for r in recs:
        truth[(r["episode_id"], 0)]["cache"] = R.text(S[r["episode_id"]][2])
    pairs = {(1, 0): dict(prefix=[c, on, the], id_g=sec, id_d=noti), (3, 0): dict(prefix=[ID["Tap"], on, the], id_g=sec, id_d=noti)}
    return R, recs, truth, pairs


def manifest():
    return dict(cfg=CFG, fixture=True, terms="FIXTURE", code=code_sha(), torch=torch.__version__)


def probe_fixture(out, resume=False):
    R, recs, truth, pairs = fixture()
    return run(R, recs, pairs, out, manifest(), resume)
