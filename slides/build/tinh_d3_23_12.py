# Tính Exec D.3 cho deck 23/12: so ghép cặp với GRPO lượt gốc, tách loại lỗi so với S1. Đọc tệp thô, 0 GPU.
# Chạy: PYTHONIOENCODING=utf-8 ~/.venvs/thesis/bin/python -I slides/build/tinh_d3_23_12.py  → d3_23_12.json
import json, os, sys
from multiprocessing import Pool
O = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(O, "..", "..", "harness"))
import bang_tong_hop as B

F = {t: f for t, f, _ in B.TEST}
G, S1, SFT = "ck500 (GRPO + SPICE)", "S1/101", "SFT tiếp (= SFT-cont)"
VIEC = [(t, G) for t in ["GRPO + chrF", "GRPO + ROUGE-L", "GRPO + BLEU-4", "GRPO + METEOR", "GRPO + CIDEr-D", "GRPO + BERTScore",
        "GRPO + SPIDEr", B.AA, "xao101 (SPICE ghép ngẫu nhiên)", "SA-SPICE-v3 ck400", "SPICE-MATCH ck400", "GRPO lô 128 + SPICE",
        "L1 lọc bằng người nghe + SFT tiếp", "L1 lọc bằng SPICE + SFT tiếp", "GV: GRPO + SPICE có câu chuẩn trong nhóm"]]
VIEC += [(G, S1), ("ck500 hạt 202", "S1/202"), ("GRPO + chrF", B.AA), ("GRPO + ROUGE-L", B.AA)]
RA = [G, "GRPO + ROUGE-L", "SCST + SPICE", SFT, B.AA, "xao101 (SPICE ghép ngẫu nhiên)", "ck500 hạt 202"]


def mot(v):
    X, Y = B.nap_test(F[v[0]]), B.nap_test(F[v[1]])
    z = B.so(X, Y, "d3")
    return f"{v[0]} − {v[1]}", dict(diem=B.tb(X, "d3"), vor=B.tb(X, "vor"), **{k: float(z[k]) for k in ("d", "lo", "hi", "p")}, cu=z["cu"], ph=z["ph"], n=z["n"])


def ra(t):
    tho = lambda u: B.L.nap(os.path.join(B.R, F[u]))
    X, Y, x, y = B.nap_test(F[t]), B.nap_test(F[S1]), tho(t), tho(S1)
    o = {}
    for c in ("vor", "d3"):
        l = p = 0
        for k in Y:
            d = X[k][c] - Y[k][c]
            sai = not (y if d > 0 else x)[k]["action_ok"]   # cứu: S1 sai loại; phá: nhánh sai loại
            if sai: l += d
            else: p += d
        o[c] = [int(l), int(p)]
    return t, o


if __name__ == "__main__":
    with Pool(min(8, os.cpu_count())) as P:
        rr = P.map(ra, RA, chunksize=1)
        for r in rr: print(*r, flush=True)
        ss = {}
        for k, z in P.imap_unordered(mot, VIEC):
            ss[k] = z; print(k, f"{z['diem']:.2f} | {z['d']:+.2f} [{z['lo']:+.2f}; {z['hi']:+.2f}] p={z['p']:.3g} n={z['n']}", flush=True)
    assert dict(rr)[G]["vor"] == [28, 41], "tự kiểm tách lỗi"
    json.dump(dict(so=ss, ra=dict(rr)), open(os.path.join(O, "d3_23_12.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("XONG")
