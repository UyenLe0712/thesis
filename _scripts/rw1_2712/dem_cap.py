# -*- coding: utf-8 -*-
"""Đếm hao hụt cặp G/D (A6) trên trace B thật, CPU. Bộ lọc terms là bản TỰ VIẾT, kèm hai bản khác để xem độ nhạy."""
import json, sys
from collections import Counter
from pathlib import Path
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from rw1_core import region
from transformers import AutoProcessor
repo, trace, procp = sys.argv[1:4]
sys.path.insert(0, repo + "/harness")
from build_branch_data import SYS, prompt_body
d = D.load_all(repo)
T, E = d["T"], d["E"]
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
proc = AutoProcessor.from_pretrained(procp, local_files_only=True)
tok = proc.tokenizer
enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
dec = lambda i: tok.decode(list(i), skip_special_tokens=False, clean_up_tokenization_spaces=False)
eos, spe = {tok.eos_token_id, 151643}, set(tok.all_special_ids) | set(tok.get_added_vocab().values())
chat = lambda r: proc.apply_chat_template([{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "image"}, {"type": "text",
       "text": "\n" + prompt_body(dict(goal=r["goal"], history=r["history"]), None)}]}], tokenize=False, add_generation_prompt=True)
fo = D.folds(T)
ex = {k: D.exec_of(d["Q"][0][k]) for k in d["K"]}
doi = {k for k in d["K"] if S.levels(G[k])[5]}
mao = "the a an of to on in at for and or by with from".split()
c = json.load(open(Path(__file__).with_name("terms_tu_viet.json"), encoding="utf-8"))
BO = {"tự viết": D.make_terms(c["min_len"], c["stop"], c["drop_digit"]), "chỉ bỏ mạo từ và giới từ": D.make_terms(1, mao, ""),
      "chặt: thêm từ thao tác, vị trí": D.make_terms(3, mao + "button icon option tab text image item menu screen page app bar click tap select press open top bottom left right".split(), "any")}
for ten, tm in BO.items():
    _, som = D.audit(d, tm, "TU_VIET")
    text, token, grid, tt, gr, bien, ly = set(), {}, set(), set(), set(), set(), Counter()
    for k in sorted(som):
        p, why = D.pair_text(T[k], E[k], tm)
        if not p:
            ly["chữ: " + why] += 1
            continue
        text.add(k)
        q, why = P.pair_token(enc, dec, chat(T[k]), p, spe, eos)
        if not q:
            ly["token: " + why] += 1
            continue
        token[k] = q
        a, b = (region(E[k][x], T[k]["w"], T[k]["h"], G[k]["grid"]) > 0 for x in ("box", "box_neg"))
        if (a & b).any():
            ly["lưới: trùng ô"] += 1
            continue
        grid.add(k)
        n = len(q["prefix"])
        if G[k]["ids"][:n] != q["prefix"] or n >= len(G[k]["pos"]):
            ly["greedy: khác tiền tố (cần teacher)"] += 1
            continue
        tt.add(k)
        pos = G[k]["pos"][n]
        if not {q["id_g"], q["id_d"]} <= set(pos["C"]):
            ly["greedy: G ngoài C" if q["id_g"] not in pos["C"] else "greedy: chỉ D ngoài C"] += 1
            continue
        gr.add(k)
        s = dict(map(tuple, pos["top"]))
        if pos["argmax"] in pos["C"] and S.in_margin(pos["s1"] - max(s[v] for v in pos["C"] if v != pos["argmax"])):
            bien.add(k)
    print(f"\n== bộ lọc: {ten}")
    for n, ks in (("nhãn sớm (A2)", som), ("pair_text", text), ("pair_token", set(token)), ("pair_grid", grid), ("cùng tiền tố với greedy", tt),
                  ("pair_greedy_top16", gr), ("  và đạt biên", bien)):
        print(f"{n}: {len(ks)} · package {len({T[k]['package'] for k in ks})} · fold {[sum(fo[T[k]['package']] == i for k in ks) for i in range(5)]}"
              f" · đang đúng/sai {sum(ex[k] for k in ks)}/{sum(1 - ex[k] for k in ks)} · thuộc 66 sai đổi được {len({k for k in ks if k in doi and not ex[k]})}"
              f" · thuộc 104 đúng đổi được {len({k for k in ks if k in doi and ex[k]})}")
    print("loại:", dict(ly))
