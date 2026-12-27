# -*- coding: utf-8 -*-
"""Chẩn đoán sau khi đóng trace B: tại vị trí đổi được, có mẫu nào trong 8 mẫu đã lưu đi qua đúng ID đối thủ không, và mẫu đó đạt hay không.
Không phải kết quả của RW1: phần đuôi câu mẫu do lấy mẫu sinh ra, không phải greedy sau khi đổi ID."""
import json, sys
from collections import Counter
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from transformers import AutoTokenizer
repo, trace, proc = sys.argv[1:4]
d = D.load_all(repo)
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
tok = AutoTokenizer.from_pretrained(proc, local_files_only=True)
dec = lambda i: tok.decode(i, skip_special_tokens=False, clean_up_tokenization_spaces=False)
kq, vd, loai = Counter(), [], Counter()
for k in d["K"]:
    r = G[k]
    if not S.levels(r)[5]:
        continue
    dung = D.exec_of(d["Q"][0][k])
    kq["đạt" if dung else "sai", "bước đổi được"] += 1
    co = set()
    n_doi = 0
    for t, p in enumerate(r["pos"]):
        if p["argmax"] not in p["C"] or len(p["C"]) < 2:
            continue
        s = dict(map(tuple, p["top"]))
        for v in p["C"]:
            if v != p["argmax"] and S.in_margin(p["s1"] - s[v]):
                n_doi += 1
                x = dec(r["ids"][:t] + [v])
                for i, m in enumerate(d["M"][k]["mau"], 1):
                    if m.startswith(x):
                        co.add(D.exec_of(d["Q"][i][k]))
    ten = "đạt" if dung else "sai"
    kq[ten, "có mẫu đi qua chỗ đổi"] += bool(co)
    kq[ten, "có mẫu ĐẠT đi qua chỗ đổi"] += 1 in co
    kq[ten, "có mẫu KHÔNG ĐẠT đi qua chỗ đổi"] += 0 in co
    kq[ten, "chỉ có đúng một phương án đổi"] += n_doi == 1
for a, b in sorted(kq.items()):
    print(*a, b)
