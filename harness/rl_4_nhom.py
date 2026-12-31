# -*- coding: utf-8 -*-
"""Chấm MỌI lượt RL theo 4 nhóm metric (29/12/2026), chỉ từ câu đã sinh. Sinh report/RL_4_NHOM_DAY_DU.md + runs/rl_4_nhom/diem.json.

    ~/.venvs/thesis/bin/python harness/rl_4_nhom.py [--nhanh]

Mở rộng report/RL_4_METRIC.md (17 cấu hình, F1 chỉ trên bước chạm) sang mọi lượt và F1 thao tác trên đủ 6.958 bước.
  nhóm 1 GA            điểm trỏ trong hộp phần tử, không xét câu chữ          4.463 bước chạm
  nhóm 2 đúng thao tác P/R/F1 từng lớp, nhãn = action_type của log, bộ phân loại eval_action_v1   6.958 bước
  nhóm 3 lời văn       chép từ bang_tong_hop.CHU (= report/334 mục 4)          4.463 bước chạm
  nhóm 4 Exec          Exec-Voronoi (chính), Exec-Box (= D.3)                  4.463 bước chạm
Lượt thiếu câu bước không chạm thì ô nhóm 2 để "chờ". Câu mới: chép pred_<mã>_test_nontap.jsonl vào runs/rl_4_nhom/nontap/ rồi chạy lại.
"""
import collections, json, os, sys, time
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
sys.path[:0] = [H, os.path.join(ROOT, "_bundles", "ar_b_23_12")]
import bang_tong_hop as T
import metric_exec as M
import score_run as S
import eval_action_v1 as E

T0 = time.time()
log = lambda *x: print(f"[{time.time() - T0:5.1f}s]", *x, flush=True)
NT = "rl_4_nhom/nontap/pred_{}_test_nontap.jsonl"
A9, B9 = "luoi/9_12/luoi-nt-b5-t-a/pred_{}_test_nontap.jsonl", "luoi/9_12/luoi-nt-b5-t-b/pred_{}_test_nontap.jsonl"
L10 = "luoi/10_12/luoi-nt-b5l-t/pred_{}_test_nontap.jsonl"
FULL = "(đủ)"            # preds_*.jsonl có cả 6.958 bước
# (tên hiện, tên ở bang_tong_hop.TEST, tệp câu bước không chạm, tên ở bang_tong_hop.NONTAP / số đã công bố / None)
# SFT tiếp: dùng câu sinh 9/12 (S1 hoà + adapter, cùng đường với các lượt lưới, 84,49 ở report/320 §37), không dùng bản sft_cont_merged 84,61 của report/334.
NHOM = [
    ("Mốc", [
        ("Câu chuẩn", "Câu chuẩn (trần dụng cụ)", None, None),
        ("Qwen gốc (Base)", "Base 3B", FULL + "preds_base.jsonl", None),
        ("S1", "S1/101", FULL + "preds_s1_seed101.jsonl", "S1/101"),
        ("S1 hạt 202", "S1/202", FULL + "preds_s1_seed202.jsonl", None),
        ("SFT tiếp", "SFT tiếp (= SFT-cont)", "luoi/9_12/luoi-nt-sfttiep-t/pred_sft_tiep_test_nontap.jsonl", 84.49),
        ("SFT-v3 (từ SFT tiếp)", "SFT-v3 ck400", "sft_v3/test_30_12/pred_sft_v3_ck400_test_nontap.jsonl", "SFT-v3 ck400")]),
    ("Đổi thuật toán, thưởng SPICE", [
        ("GRPO lượt gốc", "ck500 (GRPO + SPICE)", "grpo_spice/pred_ck500_test_nontap.jsonl", "ck500 (GRPO + SPICE)"),
        ("GRPO lượt gốc, hạt 202", "ck500 hạt 202", NT.format("ck202"), None),
        ("GRPO chạy lại (A/A)", "GRPO + SPICE chạy lại (A/A)", NT.format("aa"), None),
        ("GRPO μ=2", "GRPO μ=2 (1000 bước)", B9.format("mu2"), "GRPO μ=2"),
        ("GRPO lô 128", "GRPO lô 128 + SPICE", L10.format("grpo_lon_spice_101"), "GRPO lô 128"),
        ("GRPO có câu chuẩn trong nhóm", "GV: GRPO + SPICE có câu chuẩn trong nhóm", "gv/nontap/pred_grpo_vang_spice_101_test_nontap.jsonl", "GV"),
        ("REINFORCE", "REINFORCE + SPICE", NT.format("reinforce"), None),
        ("REINFORCE++ lô 64", "REINFORCE++ lô 64 + SPICE", B9.format("rpp64"), "REINFORCE++ lô 64"),
        ("REINFORCE++ lô 128", "REINFORCE++ lô 128 + SPICE", L10.format("rpp_spice_101"), "REINFORCE++ lô 128"),
        ("SCST", "SCST + SPICE", NT.format("scst"), None),
        ("RLOO", "RLOO + SPICE", NT.format("rloo"), None),
        ("PPO λ=1", "PPO λ=1 (1000 bước)", NT.format("ppo_l1"), None),
        ("PPO λ=0,95", "PPO λ=0,95 (1000 bước)", NT.format("ppo_l95"), None),
        ("Dr.GRPO", "Dr.GRPO đầy đủ + SPICE", A9.format("drgrpo"), "Dr.GRPO"),
        ("DAPO", "DAPO + SPICE", A9.format("dapo"), "DAPO"),
        ("GSPO", "GSPO + SPICE (1000 bước)", B9.format("gspo"), "GSPO"),
        ("CISPO", "CISPO + SPICE (1000 bước)", B9.format("cispo"), "CISPO"),
        ("SAPO", "SAPO + SPICE (1000 bước)", B9.format("sapo"), "SAPO"),
        ("DPO trực tuyến", "DPO trực tuyến + SPICE", A9.format("dpo"), "DPO trực tuyến")]),
    ("Đổi phần thưởng, thuật toán GRPO", [
        ("GRPO + ROUGE-L", "GRPO + ROUGE-L", NT.format("rougel"), None),
        ("GRPO + METEOR", "GRPO + METEOR", NT.format("meteor"), None),
        ("GRPO + CIDEr-D", "GRPO + CIDEr-D", NT.format("cider"), None),
        ("GRPO + CIDEr-D (A2, 1.000 bước)", "GRPO + CIDEr-D (A2, 1000 bước)", "ctg/test_nontap/pred_A2_1000_test_nontap.jsonl", "CTG A2 (CIDEr-D, 1000 bước)"),
        ("GRPO + chrF", "GRPO + chrF", A9.format("chrf"), "GRPO + chrF"),
        ("GRPO + BLEU-4", "GRPO + BLEU-4", A9.format("bleu4"), "GRPO + BLEU-4"),
        ("GRPO + SPIDEr", "GRPO + SPIDEr", A9.format("spider"), "GRPO + SPIDEr"),
        ("GRPO + BERTScore", "GRPO + BERTScore", A9.format("bertscore"), "GRPO + BERTScore"),
        ("GRPO + SA-SPICE-v3 (từ S1)", "SA-SPICE-v3 từ S1", "luoi/30_12/test_sa_u/pred_grpo_sa_v3_101_test_nontap.jsonl", "SA-SPICE-v3 từ S1"),
        ("GRPO + SPICE ghép ngẫu nhiên", "xao101 (SPICE ghép ngẫu nhiên)", NT.format("xao101"), None)]),
    ("GRPO từ SFT tiếp", [
        ("SA-SPICE-v3 (từ SFT tiếp)", "SA-SPICE-v3 ck400", "sa_spice_v3/test/pred_sa_ck400_test_nontap.jsonl", "SA-SPICE-v3 ck400"),
        ("SPICE (từ SFT tiếp)", "SPICE-MATCH ck400", "sa_spice_v3/test/match/pred_match_ck400_test_nontap.jsonl", "SPICE-MATCH ck400")]),
    ("GRPO từ Qwen gốc, không qua SFT", [
        ("SPICE (từ Base)", "GRPO + SPICE từ Base", "luoi/30_12/test_base_t/pred_grpo_spice_101_base_test_nontap.jsonl", "GRPO + SPICE từ Base")]),
]
CH = [c for _, g in NHOM for c in g]
AA, GOC, S1 = "GRPO chạy lại (A/A)", "GRPO lượt gốc", "S1"
MOC = {c[0] for c in NHOM[0][1]}
LOP = ("click", "scroll", "input_text", "open_app", "navigate_back")     # 5 lớp có câu nói thẳng thao tác
TENLOP = ("Chạm", "Scroll", "Nhập chữ", "Mở app", "Back")
COT = (("ga", "GA"), ("box", "Exec-Box"), ("vor", "Exec-Voronoi"))
v, sg = T.v, T.sg
jl = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))


def dung(x):
    raise SystemExit("⛔ DỪNG: " + x)


ok, dong = E.selftest()
if not ok:
    dung("selftest eval_action_v1")
log(dong[-1])
TA = os.path.join(H, "dg1_cache", "test_ac")
REC = {kh(r): r for r in jl(f"{TA}/test.jsonl")}
BOX = {kh(d): d["box"] for d in jl(f"{TA}/descriptors.jsonl") if d.get("box")}
NHAN = {k: r["action"]["action_type"] for k, r in REC.items()}
CHAM = {k for k, a in NHAN.items() if a in ("click", "long_press")}
KHAC = set(REC) - CHAM
if (len(REC), len(CHAM), len(KHAC)) != (6958, 4463, 2495):
    dung(f"số bước {len(REC)} {len(CHAM)} {len(KHAC)}")
APP = {kh(r): r.get("app") for r in jl(os.path.join(T.R, "preds_s1_seed101.jsonl"))}
CUM = {k: APP.get(k) or f"ep{k[0]}" for k in REC}
log("nhãn thao tác", dict(collections.Counter(NHAN.values())), "· cụm app", len(set(CUM.values())))
TEP = {t: p for t, p, _ in T.TEST}
gold = {k: r["gold_instruction"] for k, r in REC.items()}
_pl = {}


def lop(s):
    if s not in _pl:
        _pl[s] = E.phan_loai(s)["ma"]
    return "click" if _pl[s] == "long_press" else _pl[s]                  # long_press (17 bước) gộp vào chạm


D, CAU = {}, {}
for ten, t3, tep, tnt in CH:
    X = {}
    for r in jl(os.path.join(T.R, TEP[t3])):
        p, b = r.get("pred_xy"), BOX.get(kh(r))
        ga = int(bool(p and b) and b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3])
        dk = int(bool(r.get("action_ok", 0) and r.get("toggle_ok", 0)))
        X[kh(r)] = dict(ga=ga, box=dk * ga, vor=int(r.get("executable", 0)), cum=r.get("app") or f"ep{r['episode_id']}", sent=r.get("sent") or "")
    if set(X) != CHAM:
        dung(f"{ten}: tệp thô có {len(X)} bước chạm")
    D[ten] = X
    if ten == "Câu chuẩn":
        CAU[ten] = dict(gold); continue
    day = tep.startswith(FULL)
    f = os.path.join(T.R, tep.replace(FULL, ""))
    if not os.path.exists(f):
        log("⏳ chờ câu bước không chạm:", ten); continue
    P = {kh(r): r.get("pred") or "" for r in jl(f)}
    if not (set(P) == set(REC) if day else set(P) == KHAC):
        dung(f"{ten}: {f} có {len(P)} bước")
    CAU[ten] = {**{k: P[k] for k in KHAC}, **{k: X[k]["sent"] for k in CHAM}}
    if tnt:                                                              # tái lập số noharm đã công bố ⇒ đúng tệp
        c = 100 * np.mean([bool(P[k].strip()) and M.canon_action(P[k], strict_back=True) == M.canon_action(gold[k], strict_back=True) for k in KHAC])
        cu = tnt if isinstance(tnt, float) else T.NONTAP[tnt][0]
        if abs(c - cu) > 0.0051:
            dung(f"{ten}: bước không chạm tính lại {c:.2f}, số đã công bố {cu}")
log(f"nạp {len(D)} lượt, {len(CAU)} lượt đủ câu trên 6.958 bước; các lượt có số cũ đều tái lập đúng")

DIEM = {t: {c: T.tb(D[t], c) for c, _ in COT} for t in D}
for t, neo in {"S1": (66.79, 65.49, 59.11), "SFT tiếp": (67.58, 66.64, 60.16), GOC: (67.94, 67.02, 60.65), AA: (67.42, 66.41, 59.74), "SCST": (67.76, 66.88, 60.54)}.items():
    if any(abs(DIEM[t][c] - x) > 0.0051 for (c, _), x in zip(COT, neo)):
        dung(f"số neo {t}: {DIEM[t]}")
log("✅ 5 số neo của RL_4_METRIC.md khớp")

# ---------------- nhóm 1 và 4: so ghép cặp ----------------
SO = {(t, m, c): T.so(D[t], D[m], c) for c, _ in COT for m in (AA, GOC, S1) for t in D if t != m and t != "Câu chuẩn"}
RL = [t for t in D if t not in MOC and t != AA]
HOLM = {c: T.holm({t: SO[t, AA, c]["p"] for t in RL}) for c, _ in COT}
log("xong so ghép cặp GA / Exec-Box / Exec-Voronoi")

# ---------------- nhóm 2: đếm theo cụm app rồi bootstrap ----------------
KS = sorted(REC); cl = sorted(set(CUM.values())); ci = {c: i for i, c in enumerate(cl)}
gi = np.array([ci[CUM[k]] for k in KS])
nh = np.array(["click" if NHAN[k] == "long_press" else NHAN[k] for k in KS])
rng = np.random.default_rng(S.SEED)
W = rng.multinomial(len(cl), np.full(len(cl), 1 / len(cl)), size=T.B).astype(float)


def dem(t, bo_wait=False):
    du = np.array([lop(CAU[t][k]) for k in KS])
    giu = nh != "wait" if bo_wait else np.ones(len(KS), bool)
    out = np.zeros((len(cl), len(LOP), 3))
    for j, c in enumerate(LOP):
        for q, m in enumerate(((du == c) & (nh == c), (du == c), (nh == c))):
            out[:, j, q] = np.bincount(gi, weights=(m & giu).astype(float), minlength=len(cl))
    return out


def prf(n):                                                              # n[..., 3] = tp, dự đoán, nhãn
    tp, du, co = n[..., 0], n[..., 1], n[..., 2]
    return tuple(100 * np.divide(a, b, out=np.zeros_like(a), where=b > 0) for a, b in ((tp, du), (tp, co), (2 * tp, du + co)))


N2 = {t: dem(t) for t in CAU}
F2 = {t: prf(n.sum(0)) for t, n in N2.items()}
F2b = {t: prf(dem(t, True).sum(0))[2].mean() for t in CAU}
BT = {}


def bt(t):
    if t not in BT:
        f = prf(np.tensordot(W, N2[t], axes=(1, 0)))[2]
        BT[t] = np.concatenate([f, f.mean(1, keepdims=True)], 1)
    return BT[t]


def so2(t, m):
    d = np.append(F2[t][2], F2[t][2].mean()) - np.append(F2[m][2], F2[m][2].mean())
    lo, hi = np.percentile(bt(t) - bt(m), [2.5, 97.5], axis=0)
    return [(float(a), float(b), float(c)) for a, b, c in zip(d, lo, hi)]


SO2 = {(t, m): so2(t, m) for m in (AA, GOC, S1) if m in CAU for t in CAU if t != m and t != "Câu chuẩn"}
log("xong F1 thao tác")

# ---------------- báo cáo ----------------
O = []; w = O.append
sao = lambda lo, hi: "*" if lo > 0 or hi < 0 else ""
o4 = lambda r: f"{sg(r['d'])}{sao(r['lo'], r['hi'])} [{sg(r['lo'])}; {sg(r['hi'])}]"
o2 = lambda x: f"{sg(x[0])}{sao(x[1], x[2])} [{sg(x[1])}; {sg(x[2])}]"
CHUC = ["BLEU-4", "METEOR", "ROUGE-L", "CIDEr-D", "SPICE", "chrF", "BERTScore"]
chu = lambda t3, j: v(T.CHU[t3][j]) if t3 in T.CHU and T.CHU[t3][j] is not None else "chưa có"
thieu = [t for t in D if t not in CAU]
json.dump({"B": T.B, "seed": S.SEED, "eval_action": [E.VERSION, E.ma_bam()], "diem": DIEM,
           "f1": {t: dict(P=dict(zip(LOP, F2[t][0])), R=dict(zip(LOP, F2[t][1])), F1=dict(zip(LOP, F2[t][2])), macro5=F2[t][2].mean(), macro5_bo_wait=F2b[t]) for t in CAU},
           "chu": {c[0]: dict(zip(CHUC, T.CHU[c[1]][:7])) for c in CH if c[1] in T.CHU},
           "so": {f"{t} − {m} | {c}": x for (t, m, c), x in SO.items()},
           "so_f1": {f"{t} − {m}": dict(zip(LOP + ("macro5",), x)) for (t, m), x in SO2.items()},
           "holm_vs_AA": HOLM, "cho_nontap": thieu}, open(os.path.join(T.R, "rl_4_nhom", "diem.json"), "w"), ensure_ascii=False, indent=1, default=float)

w("# Mọi lượt RL chấm theo 4 nhóm metric\n")
w(f"> Tự sinh bởi `harness/rl_4_nhom.py` lúc {time.strftime('%H:%M %d/%m/%Y', time.gmtime(time.time() + 7 * 3600))} (giờ VN); đừng sửa tay. Số máy đọc: `runs/rl_4_nhom/diem.json`. "
  "Mở rộng `report/RL_4_METRIC.md`.\n")
if thieu:
    w(f"> ⏳ **Chưa đủ:** nhóm 2 của {len(thieu)} lượt đang chờ câu ở bước không chạm (GPU): " + ", ".join(thieu) + ".\n")
w("**Cách đọc.** Exec-Voronoi là metric chính. GA, Exec-Box và F1 thao tác được thêm sau khi đã thấy kết quả, chỉ để thăm dò. Mỗi hàng là một lượt train một hạt giống (101, trừ hàng ghi 202). "
  "Hai lượt GRPO cùng công thức đã lệch nhau 0,92 điểm Exec-Voronoi, nên chênh dưới một điểm chưa quy được cho phương pháp.\n")
w("## 1. Bảng chính\n")
w("| Lượt | 1. GA | 2. Macro-F1 thao tác | F1 Back | F1 Scroll | 3. BLEU-4 | ROUGE-L | BERTScore | 4. Exec-Voronoi | Exec-Box |\n|---|" + ":---:|" * 9)
for g, cs in NHOM:
    w(f"| **{g}** |" + " |" * 9)
    for ten, t3, *_ in cs:
        f = F2.get(ten)
        w(f"| {ten} | {v(DIEM[ten]['ga'])} | " + (f"{v(f[2].mean())} | {v(f[2][4])} | {v(f[2][1])}" if f else "chờ | chờ | chờ") +
          f" | {chu(t3, 0)} | {chu(t3, 2)} | {chu(t3, 6)} | {v(DIEM[ten]['vor'])} | {v(DIEM[ten]['box'])} |")
w("\nĐơn vị %. Nhóm 1, 3, 4 trên 4.463 bước chạm; nhóm 2 trên đủ 6.958 bước. Macro-F1 là trung bình F1 của năm lớp: " + ", ".join(TENLOP).lower() + ".\n")

w("## 2. So với GRPO chạy lại (A/A) và GRPO lượt gốc\n")
w("`*`: KTC 95% (bootstrap theo cụm app, B = " + f"{T.B:,}".replace(",", ".") + f") không chứa 0. `†`: còn ý nghĩa sau Holm trên {len(RL)} phép so với A/A, tính riêng từng metric.\n")
for m in (AA, GOC):
    w(f"### So với {m}\n")
    w("| Lượt | Exec-Voronoi | GA | Exec-Box | Macro-F1 thao tác | F1 Back |\n|---|" + ":---:|" * 5)
    for t in D:
        if t in (m, "Câu chuẩn"):
            continue
        d_ = lambda c: "†" if m == AA and t in HOLM[c] and HOLM[c][t] < 0.05 else ""
        x = SO2.get((t, m))
        w(f"| {t} | {o4(SO[t, m, 'vor'])}{d_('vor')} | {o4(SO[t, m, 'ga'])}{d_('ga')} | {o4(SO[t, m, 'box'])}{d_('box')} | " + (f"{o2(x[5])} | {o2(x[4])} |" if x else "chờ | chờ |"))
    w("")

w("## 3. Nhóm 2 đầy đủ: precision, recall, F1 từng lớp\n")
sl = collections.Counter(nh.tolist())
w("Mỗi ô ghi P / R / F1. Số bước có nhãn: " + ", ".join(f"{a} {sl[b]}" for a, b in zip(TENLOP, LOP)) + f"; wait {sl['wait']}" +
  (f", home {sl['navigate_home']}" if sl["navigate_home"] else "") + ".\n")
w("| Lượt | " + " | ".join(TENLOP) + " | Macro-F1 | Macro-F1 khi bỏ bước wait |\n|---|" + ":---:|" * 7)
for t in D:
    if t in F2:
        P, R_, F = F2[t]
        w(f"| {t} | " + " | ".join(f"{v(P[j], 1)} / {v(R_[j], 1)} / **{v(F[j], 1)}**" for j in range(5)) + f" | {v(F.mean())} | {v(F2b[t])} |")
    else:
        w(f"| {t} |" + " chờ |" * 7)
w("")
w("- Nhãn là loại thao tác trong log của AndroidControl. Loại thao tác của câu do bộ phân loại từ khoá `eval_action_v1` đọc; bộ này **chưa có người kiểm định**. Hàng câu chuẩn cho biết mức cao nhất mà cách đo này cho phép.")
w(f"- {sl['wait']} bước wait không nhận ra được từ câu, vì câu chuẩn ở đó thường nhắc lại thao tác trước. Lớp wait không vào Macro-F1, nhưng các bước này vẫn làm giảm precision của lớp khác; cột cuối cho số khi bỏ hẳn chúng.")
w("- long_press chỉ có 17 bước nên gộp vào chạm. Câu \"chạm mũi tên quay lại\" tính là chạm, không phải Back.\n")

w("## 4. Nhóm 3 đầy đủ: lời văn (4.463 bước chạm)\n")
w("| Lượt | " + " | ".join(CHUC) + " |\n|---|" + ":---:|" * 7)
for ten, t3, *_ in CH:
    w(f"| {ten} | " + " | ".join(chu(t3, j) for j in range(7)) + " |")
w("\nChép từ `report/334` mục 4. Độ đo trùng với phần thưởng lúc train (ví dụ SPICE của các lượt thưởng SPICE) không phải bằng chứng độc lập cho lượt đó.\n")
con = {c: [f"{t} ({sg(SO[t, AA, c]['d'])})" for t in RL if HOLM[c][t] < 0.05] for c, _ in COT}
w("## 5. Còn ý nghĩa sau Holm khi so với GRPO chạy lại\n")
for c, tc in COT[::-1]:
    w(f"- {tc}: " + ("; ".join(con[c]) or "không có lượt nào") + ".")
open(os.path.join(ROOT, "report", "RL_4_NHOM_DAY_DU.md"), "w", encoding="utf-8").write("\n".join(O) + "\n")
log("✅ XONG → report/RL_4_NHOM_DAY_DU.md · chờ", len(thieu), "lượt")
