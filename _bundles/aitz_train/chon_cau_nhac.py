# -*- coding: utf-8 -*-
"""Chọn hai tập câu nhắc AitZ (hạt 101): P2 = 1.000 tác vụ × 1 bước (GRPO và SFT đối chiếu), P1 = 1.000 bước từ các tác vụ còn lại (SFT tiếp)."""
import collections, hashlib, json, os, random
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f"{R}/runs/aitz/cau_nhac_30_12"; os.makedirs(O, exist_ok=True)
rows = [json.loads(l) for l in open(f"{R}/runs/aitz/build_train_30_12/out/train.jsonl", encoding="utf-8")]
ep = collections.defaultdict(list)
for r in rows: ep[r["episode_id"]].append(r)
rd = random.Random(101); E = sorted(ep); rd.shuffle(E)
P2 = [rd.choice(sorted(ep[e], key=lambda r: r["step_id"])) for e in E[:1000]]
con = sorted((r for e in E[1000:] for r in ep[e]), key=lambda r: (r["episode_id"], r["step_id"])); P1 = rd.sample(con, 1000)
assert not {r["episode_id"] for r in P1} & {r["episode_id"] for r in P2}
for ten, P in (("P1", P1), ("P2", P2)):
    p = f"{O}/{ten}.jsonl"
    with open(p, "w", encoding="utf-8") as f:
        for r in P: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(ten, len(P), "bước ·", len({r["episode_id"] for r in P}), "tác vụ ·", dict(collections.Counter(r["action"]["action_type"] for r in P)), "· md5", hashlib.md5(open(p, "rb").read()).hexdigest())
