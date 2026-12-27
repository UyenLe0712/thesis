# -*- coding: utf-8 -*-
"""Phân tích thêm từ trace B (CPU): vì sao bước sai không đổi được, độ nhạy theo rho, từ đối thủ có khớp câu chuẩn không.
Ghi buoc_doi_duoc.jsonl. Câu chuẩn và điểm chỉ được nối sau khi trace đã đóng; đây là chẩn đoán, không phải kết quả của RW1."""
import json, math, sys
from collections import Counter
import rw1_data as D
import rw1_probe as P
import rw1_sum as S
from transformers import AutoTokenizer
repo, trace, proc, out = sys.argv[1:5]
d = D.load_all(repo)
T, M, Q = d["T"], d["M"], d["Q"]
G = P.load_trace(trace + "/trace_greedy.jsonl", "greedy")
tok = AutoTokenizer.from_pretrained(proc, local_files_only=True)
dec = lambda i: tok.decode(i, skip_special_tokens=False, clean_up_tokenization_spaces=False)
CHUC = set("the a an of to on in at for and or by with from".split())
ex = {k: D.exec_of(Q[0][k]) for k in d["K"]}


def cho_doi(k):
    """[(khoảng cách logit, t, id nền, id đối thủ)] tại mọi vị trí hợp lệ, trong top 16."""
    r = []
    for t, p in enumerate(G[k]["pos"]):
        if p["argmax"] in p["C"] and len(p["C"]) >= 2:
            s = dict(map(tuple, p["top"]))
            r += [(p["s1"] - s[v], t, p["argmax"], v) for v in p["C"] if v != p["argmax"]]
    return r


CD = {k: cho_doi(k) for k in G}
print("1) Bước chạm sai, lý do không đổi được (một bước một nhóm):")
ly = Counter()
for k in d["K"]:
    if ex[k]:
        continue
    L = S.levels(G[k])
    ly["logit nền hỏng" if not L[0] else "câu không mở như chạm" if not L[1] else "không đủ ứng viên" if not L[3] else "cách biệt vượt ln(5/3)" if not L[5] else "ĐỔI ĐƯỢC"] += 1
print("  ", dict(ly))
print("2) Độ nhạy theo rho (K=16 giữ nguyên; chỉ để thiết kế lại, ACTION cấm tự nới):")
for rho in (.1, .25, .4, .5, .6, .75, .9):
    b = math.log((1 + rho) / (1 - rho)) + 1e-6
    n = [sum(1 for k in d["K"] if ex[k] == e and any(g <= b for g, *_ in CD[k])) for e in (0, 1)]
    nt = sum(1 for k in G if k not in d["K"] and any(g <= b for g, *_ in CD[k]))
    print(f"   rho {rho:<4} biên {b:.3f}: sai {n[0]} · đúng {n[1]} · không chạm {nt} · tỉ lệ sai trong nhóm chạm đổi được {n[0] / sum(n):.3f}")
print(f"   (tỉ lệ sai trong nhóm mở như chạm: {sum(1 for k in d['K'] if S.levels(G[k])[3] and not ex[k]) / sum(1 for k in d['K'] if S.levels(G[k])[3]):.3f})")


def tu(k, t, v):
    """Từ mà token v đang viết: từ cuối của tiền tố nối token."""
    w = D.words(dec(G[k]["ids"][:t] + [v]))
    return w[-1] if w else ""


def hop(w, gold):
    """Từ (có thể mới viết dở) là phần đầu của một từ trong câu chuẩn."""
    return bool(w) and any(g.startswith(w) for g in gold)


print("3) Tại chỗ đổi được (biên ln(5/3)), so từ nền và từ đối thủ với câu chuẩn:")
with open(out, "w", encoding="utf-8") as f:
    tong = {0: Counter(), 1: Counter()}
    for k in sorted(d["K"]):
        x = sorted(c for c in CD[k] if S.in_margin(c[0]))
        if not x:
            continue
        gold = D.words(T[k]["target_instruction"])
        ds = []
        for g, t, a, v in x:
            wa, wv = tu(k, t, a), tu(k, t, v)
            pre = dec(G[k]["ids"][:t] + [v])
            mau = [D.exec_of(Q[i][k]) for i, m in enumerate(M[k]["mau"], 1) if m.startswith(pre)]
            ds.append(dict(vi_tri=t, khoang_cach=round(g, 4), nen=wa, doi_thu=wv, nen_trong_cau_chuan=hop(wa, gold), doi_thu_trong_cau_chuan=hop(wv, gold), mau_di_qua=len(mau), mau_dat=sum(mau)))
        c = tong[ex[k]]
        c["bước"] += 1
        nd = [y for y in ds if y["doi_thu"] not in CHUC]
        c["có đối thủ là từ nội dung"] += bool(nd)
        c["có đối thủ nội dung trong câu chuẩn, nền thì không"] += any(y["doi_thu_trong_cau_chuan"] and not y["nen_trong_cau_chuan"] for y in nd)
        c["mọi chỗ đổi: nền trong câu chuẩn, đối thủ thì không"] += all(y["nen_trong_cau_chuan"] and not y["doi_thu_trong_cau_chuan"] for y in ds)
        f.write(json.dumps(dict(episode_id=k[0], step_id=k[1], package=T[k]["package"], exec_nen=ex[k], cau_nen=G[k]["text"], cau_chuan=T[k]["target_instruction"], cho_doi=ds), ensure_ascii=False) + "\n")
for e, c in tong.items():
    print("  ", "đang đúng" if e else "đang sai", dict(c))
