# -*- coding: utf-8 -*-
"""Tính lại kết quả Z1 B từ tệp thô, không dùng z1_sum/z1_model. Thêm chẩn đoán học. Chỉ đọc."""
import json, sys, statistics as st
from pathlib import Path
from collections import Counter, defaultdict
R = Path(sys.argv[1]); REPO = Path(sys.argv[2]); sys.path.insert(0, str(Path(__file__).parent))
import z1; import z1_data as D
task, tap, vao = z1.that(str(REPO))
L, box, base = task["nhom"]["L"], task["box"], task["base"]
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
gen = [r for i in "01" for r in J(R / f"gen_{i}of2.jsonl")]
diem = {((r["episode_id"], r["step_id"]), r["sent"]): r["diem"] for i in "01" for r in J(R / f"diem_{i}of2.jsonl")}
print("câu", len(gen), "· bộ ba khoá duy nhất", len({(r['nhanh'], r['episode_id'], r['step_id'], r['huong']) for r in gen}), "· cặp điểm", len(diem), "· nguồn điểm", Counter(r["nguon"] for i in "01" for r in J(R / f"diem_{i}of2.jsonl")))
print("kết thúc", Counter(r["het"] for r in gen), "· câu rỗng", sum(not r["text"] for r in gen))
print("kiểu box:", type(box), str(next(iter(box.items())))[:200])
T = {(r["nhanh"], (r["episode_id"], r["step_id"]), r["huong"]): r["text"] for r in gen}
def trong(p, b): return p is not None and b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]
def hop(k, h):
    b = box[k]; return b[h] if isinstance(b, dict) else b["GD".index(h)]
for a in ("BASE", "XY", "VIS", "SHUFFLE"):
    c = Counter()
    for k in L:
        s = {h: base[k] if a == "BASE" else T[a, k, h] for h in "GD"}
        p = {h: diem.get((k, s[h])) for h in "GD"}
        c["G→G"] += trong(p["G"], hop(k, "G")); c["D→D"] += trong(p["D"], hop(k, "D")); c["cả hai"] += trong(p["G"], hop(k, "G")) and trong(p["D"], hop(k, "D"))
        c["G→D"] += trong(p["G"], hop(k, "D")); c["D→G"] += trong(p["D"], hop(k, "G"))
        c["câu G≠D"] += s["G"] != s["D"]; c["câu G≠nền"] += s["G"] != base[k]; c["câu D≠nền"] += s["D"] != base[k]
    print(a, dict(c))
print("\nVIS, các bước câu D khác câu nền:")
for k in L:
    s = T["VIS", k, "D"]
    if s != base[k]:
        p = diem.get((k, s)); print(" ", k, "→D" if trong(p, hop(k, "D")) else ("→G" if trong(p, hop(k, "G")) else "ngoài"), "|", len(base[k].split()), "→", len(s.split()), "từ")
tj = json.loads((R / "train.json").read_text(encoding="utf-8"))
print("\nloss trung bình theo epoch · chuẩn dh/h epoch cuối · chuẩn gradient trước clip")
n = {k: 0 for k in ("nen", "G", "D", "SHUFFLE_G")}; N = 0
for w, v in tj.items():
    e = defaultdict(list)
    for l in v["log"]: e[l["ep"]].append(l)
    print(w, [round(sum(x["loss"] * x["n"] for x in e[i]) / sum(x["n"] for x in e[i]), 4) for i in sorted(e)], "·", round(st.mean(x["dh"] / x["h"] for x in e[2]), 5), "·",
          {g: round(st.median(x["grad"][g] for x in v["log"]), 3) for g in v["log"][0]["grad"]}, "· CE giữ lại", {a: round(b, 4) for a, b in v["ce_tf_giu_lai"].items()})
for arm in ("VIS", "XY"):
    m = [len(task["splits"][f][1]) for f in range(5)]
    print(arm, "CE giữ lại gộp trên L:", {q: round(sum(tj[f"{arm}_{f}"]["ce_tf_giu_lai"][q] * m[f] for f in range(5)) / sum(m), 4) for q in tj[f"{arm}_0"]["ce_tf_giu_lai"]})
print("lệch tráo:", {h: round(st.median(r["lech_trao"] for r in gen if r["nhanh"] == "SHUFFLE" and r["huong"] == h), 3) for h in "GD"})
