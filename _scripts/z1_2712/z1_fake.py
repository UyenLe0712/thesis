# -*- coding: utf-8 -*-
"""Z1 · mô hình, ảnh và bộ trỏ GIẢ cho fixture CPU. Số ở đây chỉ kiểm đường ống, không nói gì về hiệu quả trên Qwen."""
import random
import torch
from z1_data import NFOLD, cells, fold_of

TEN = ["Alpha", "Bravo", "Coral", "Delta", "Ember", "Frost", "Grove", "Haven", "Ivory", "Jolly", "Karma", "Lunar"]
PIECES = ["<eos>", "<pad>", "Click", " on", " the"] + [" " + t for t in TEN] + [" tab", " icon"]
NV, N0, HV = len(PIECES), 5, 16
H = NV + 6
GRID, W, HH = [1, 8, 6], 300, 400                                    # 3 cột × 4 hàng ô, mỗi ô 100×100


class FakeRunner:
    """h_t chỉ phụ thuộc trạng thái tích luỹ từng ID (như cache KV): đổi token đầu thì phần đuôi đổi theo."""
    eos, rep = {0}, 1.05

    def __init__(self, imgs):
        self.imgs = imgs                                              # tên ảnh → tên phần tử theo ô (raster)
        g = torch.Generator().manual_seed(7)
        self.emb = torch.randn(len(TEN), HV, generator=g)
        self.W = torch.cat([torch.eye(NV), torch.zeros(NV, H - NV)], 1)
        self.b = .1 * torch.randn(NV, generator=g)
        self.n_state = 0

    def prompt(self, v):
        return dict(o=self.imgs[v["image"]], nen=sum(map(ord, v["goal"] + "".join(v["history"]))) % len(TEN), ids=[1])

    def grid(self, ctx):
        return GRID

    def vis(self, ctx):
        return self.emb[torch.tensor(ctx["o"])]

    def new(self, ctx):
        self.n_state += 1
        return dict(t=0, ten=None, nen=ctx["nen"])

    def step(self, st, i):
        st["t"] += 1
        if N0 <= i < N0 + len(TEN) and st["ten"] is None:
            st["ten"] = i - N0

    def hidden(self, st):
        h, t = torch.zeros(H), st["t"]
        if t < 3:
            h[2 + t] = 8
        elif st["ten"] is None:
            h[N0:N0 + len(TEN)] = 3.0
            h[N0 + st["nen"]] = 3.6
        else:
            h[N0 + len(TEN) + st["ten"] % 2 if t == 4 else 0] = 8
        h[NV + min(t, 5)] = 3
        return h

    def teacher(self, ctx, ids):
        st, o = self.new(ctx), []
        for i in ids:
            o.append(self.hidden(st))
            self.step(st, i)
        return torch.stack(o)

    def generate(self, ctx, fn):
        st, ids = self.new(ctx), []
        while len(ids) < 12:
            h = self.hidden(st)
            s = self.W @ (h if fn is None else h + fn(h)) + self.b
            seen = torch.tensor(sorted(set(ctx["ids"] + ids)))
            s[seen] = torch.where(s[seen] < 0, s[seen] * self.rep, s[seen] / self.rep)
            ids.append(int(s.argmax()))
            self.step(st, ids[-1])
            if ids[-1] in self.eos:
                break
        return ids

    def text(self, ids):
        return "".join(PIECES[i] for i in ids if i > 1).strip()

    def gold_ids(self, s):
        w = s.split()
        return [PIECES.index(w[0])] + [PIECES.index(" " + x) for x in w[1:]] + [0]


def cau(t):
    return f"Click on the {TEN[t]} {'icon' if t % 2 else 'tab'}"


def o_hop(z):
    x, y = z % 3 * 100, z // 3 * 100
    return [x + 5, y + 5, x + 95, y + 95]


def fixture(n=100):
    """n bản ghi, 25 package, mọi khoá chẵn vào tập giữ lại L. Vị trí từng tên đổi theo ảnh nên toạ độ một mình không đủ."""
    rng, imgs, t = random.Random(3), {}, dict(view={}, grid={}, G={}, D={}, gold={}, base={}, base_ids={}, box={}, pkg={})
    ks = [(i, i % 3) for i in range(n)]
    for k in ks:
        im = f"gia_{k[0]}.png"
        imgs[im] = rng.sample(range(len(TEN)), len(TEN))
        zg, zd = rng.sample(range(12), 2)
        t["view"][k] = dict(image=im, goal=f"muc tieu {k[0]}", history=["buoc truoc"])
        t["grid"][k], t["box"][k], t["pkg"][k] = GRID, (o_hop(zg), o_hop(zd)), f"p{k[0] % 25}"
        t["G"][k], t["D"][k] = (cells(GRID, b, W, HH) for b in t["box"][k])
        t["gold"][k] = cau(imgs[im][zg])
    R = FakeRunner(imgs)
    for k in ks:
        ids = R.generate(R.prompt(t["view"][k]), None)
        t["base_ids"][k], t["base"][k] = ids, R.text(ids)
    fo = fold_of(t["pkg"].values())
    L = [k for k in ks if k[0] % 2 == 0]
    t.update(P=ks, giu=set(L), splits=[([k for k in ks if fo[t["pkg"][k]] != f], [k for k in L if fo[t["pkg"][k]] == f]) for f in range(NFOLD)],
             nhom=dict(L=L, S=L[::2], H=L[1::3], **{f"fold {f}": [k for k in L if fo[t["pkg"][k]] == f] for f in range(NFOLD)}))
    return R, t


def fake_point(R, image, sent):
    """Bộ trỏ giả: tâm của ô mang đúng tên có trong câu; không thấy tên thì không có toạ độ."""
    z = [i for i, x in enumerate(R.imgs[image]) if TEN[x] in sent.split()]
    return (z[0] % 3 * 100 + 50, z[0] // 3 * 100 + 50) if len(z) == 1 else None
