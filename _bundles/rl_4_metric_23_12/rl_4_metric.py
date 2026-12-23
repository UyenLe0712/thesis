# -*- coding: utf-8 -*-
"""Chấm lại 17 cấu hình (2 mốc + 15 lượt RL) theo 4 nhóm metric, chỉ từ tệp có sẵn. Không GPU, không mạng.

    python3 rl_4_metric.py --root <gốc kho> --out RL_4_METRIC.md

Chỉ dẫn: report/ACTION_RL_4_METRIC_23_12_2026.md. Hàm so(), holm(), fp() lấy thẳng từ harness/bang_tong_hop.py,
canon_action() từ harness/metric_exec.py; mã trong harness/ giữ nguyên. Lệch số neo hoặc lệch report/334 thì dừng, không ghi tệp.
"""
import argparse, collections, json, os, re, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
ROOT = os.path.abspath(a.root)
sys.argv = sys.argv[:1]                       # bang_tong_hop đọc sys.argv để chọn B
sys.path.insert(0, os.path.join(ROOT, "harness"))
import bang_tong_hop as T                     # so(), holm(), fp(), v(), sg()
import metric_exec as M
import score_run as S

assert T.B == 10000, T.B
T0 = time.time()
log = lambda *x: print(f"[{time.time() - T0:6.1f}s]", *x, flush=True)
log(f"[cấu hình] root={ROOT} · B={T.B} · seed={S.SEED}")

B1, B2 = "_bundles/chu_thuong_28_11/ds/runs/", "_bundles/chu_thuat_toan_29_11/ds/runs/"
# (mã, tên dễ hiểu, tệp, tên ở report/334 mục 3-4, nhãn ở bảng 1.3, tên ở mục 5 hoặc None)
CH = [
    ("S1", "S1: chỉ học theo câu mẫu (mốc)", "runs/score_s1_seed101_raw.jsonl", "S1/101", "điểm xuất phát", "S1/101"),
    ("SFT-cont", "S1 học tiếp theo câu mẫu, không RL (mốc)", "runs/luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl", "SFT tiếp (= SFT-cont)", "SFT tiếp", "SFT-cont (= SFT tiếp)"),
    ("GRPO lượt gốc", "GRPO, lượt gốc", B1 + "score_ck500_test_raw.jsonl", "ck500 (GRPO + SPICE)", "GRPO (lượt gốc)", "ck500 (GRPO + SPICE)"),
    ("GRPO A/A", "GRPO, chạy lại cùng công thức (A/A)", B1 + "score_grpo_spice_aa_101_test_raw.jsonl", "GRPO + SPICE chạy lại (A/A)", "GRPO (A/A)", None),
    ("GRPO mu=2", "GRPO, học hai lượt trên mỗi lô câu", B2 + "score_grpo_spice_101_mu2g_test_raw.jsonl", "GRPO μ=2 (1000 bước)", "GRPO μ = 2", "GRPO μ=2"),
    ("REINFORCE-EMA", "REINFORCE, mốc là trung bình trượt", "runs/luoi/7_11/test_u_3/score_reinforce_spice_101_test_raw.jsonl", "REINFORCE + SPICE", "REINFORCE (mốc EMA)", None),
    ("SCST", "SCST, mốc là câu viết khi không lấy mẫu", "runs/luoi/test_2_11/score_scst_spice_101_test_raw.jsonl", "SCST + SPICE", "SCST", None),
    ("RLOO", "RLOO, mốc là trung bình các câu còn lại", "runs/luoi/7_11/test_u_3/score_rloo_spice_101_test_raw.jsonl", "RLOO + SPICE", "RLOO", None),
    ("PPO lambda=1", "PPO, λ = 1", "runs/luoi/14_11/test_c_ppo/score_ppo_l1_101_test_raw.jsonl", "PPO λ=1 (1000 bước)", "PPO, GAE λ = 1", None),
    ("PPO lambda=0.95", "PPO, λ = 0,95", "runs/luoi/14_11/test_c_ppo/score_ppo_l95_101_test_raw.jsonl", "PPO λ=0,95 (1000 bước)", "PPO, GAE λ = 0,95", None),
    ("Dr.GRPO", "Dr.GRPO, bỏ chuẩn hoá độ lệch và độ dài", B2 + "score_drgrpo_full_spice_101_test_raw.jsonl", "Dr.GRPO đầy đủ + SPICE", "Dr.GRPO", "Dr.GRPO"),
    ("DAPO", "DAPO, bỏ các nhóm câu bằng điểm", B2 + "score_dapo_ds_spice_101_test_raw.jsonl", "DAPO + SPICE", "DAPO", "DAPO"),
    ("REINFORCE++", "REINFORCE++, chuẩn hoá trên cả lô 64", B2 + "score_rpp_spice_101_p8_test_raw.jsonl", "REINFORCE++ lô 64 + SPICE", "REINFORCE++ (chuẩn hoá", "REINFORCE++ lô 64"),
    ("GSPO", "GSPO, tính tỉ số trên cả câu", B2 + "score_gspo_spice_101_s1000g_test_raw.jsonl", "GSPO + SPICE (1000 bước)", "GSPO", "GSPO"),
    ("CISPO", "CISPO, kẹp trọng số", "runs/luoi/30_11/luoi-test-u-8/score_cispo_test_raw.jsonl", "CISPO + SPICE (1000 bước)", "CISPO", "CISPO"),
    ("SAPO", "SAPO, cổng mềm thay cho kẹp", "runs/luoi/30_11/luoi-test-u-8/score_sapo_test_raw.jsonl", "SAPO + SPICE (1000 bước)", "SAPO", "SAPO"),
    ("DPO trực tuyến", "DPO trực tuyến, học từ cặp câu tốt và kém", B2 + "score_dpo_on_spice_101_test_raw.jsonl", "DPO trực tuyến + SPICE", "DPO trực tuyến", "DPO trực tuyến"),
]
TEN = [c[0] for c in CH]
AA, GOC = "GRPO A/A", "GRPO lượt gốc"
NEO = {"S1": (66.79, 65.49, 59.11), "SFT-cont": (67.58, 66.64, 60.16), "GRPO lượt gốc": (67.94, 67.02, 60.65),
       "GRPO A/A": (67.42, 66.41, 59.74), "SCST": (67.76, 66.88, 60.54)}
COT = (("ga", "GA"), ("box", "Exec-Box"), ("vor", "Exec-Voronoi"))


def dung(cau):
    log("⛔ DỪNG:", cau)
    sys.exit(1)


# ───────── nạp ─────────
def jl(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return [json.loads(l) for l in f]


kh = lambda r: (int(r["episode_id"]), int(r["step_id"]))
BOX = {kh(d): d["box"] for d in jl("harness/dg1_cache/test_ac/descriptors.jsonl") if d.get("box")}
CHAM = {kh(r): r for r in jl("harness/dg1_cache/test_ac/test.jsonl") if r["action"]["action_type"] in ("click", "long_press")}
NHAN = {k: r["action"]["action_type"] for k, r in CHAM.items()}
dem = collections.Counter(NHAN.values())
log("[dữ liệu] bước chạm", len(CHAM), dict(dem), "· có box", sum(k in BOX for k in CHAM))
if len(CHAM) != 4463 or dem["click"] != 4446 or dem["long_press"] != 17:
    dung("số bước chạm khác 4.446 click + 17 long_press")

KHONG_CAU = "(không có câu)"
D, RAW = {}, {}
for ten, _, tep, *_r in CH:
    rows = jl(tep)
    X = {}
    for r in rows:
        k = kh(r)
        p, b = r.get("pred_xy"), BOX.get(k)
        ga = int(bool(p and b) and b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3])
        dk = int(bool(r.get("action_ok", 0) and r.get("toggle_ok", 0)))
        sent = r.get("sent")
        lop = M.canon_action(sent, strict_back=True) if sent else KHONG_CAU
        X[k] = dict(ga=ga, box=dk * ga, vor=int(r.get("executable", 0)), cum=r.get("app") or f"ep{r['episode_id']}",
                    lop="click" if lop == "tap" else lop, sent=sent or "")
    if len(rows) != 4463 or set(X) != set(CHAM):
        dung(f"{ten}: {len(rows)} dòng, tập khoá khác tập bước chạm")
    D[ten] = X
    log(f"[nạp] {ten:16s} {len(X)} bước · không có câu {sum(x['lop'] == KHONG_CAU for x in X.values())} · {tep}")
DIEM = {t: {c: T.tb(D[t], c) for c, _ in COT} for t in TEN}

# ───────── số neo ─────────
for t, neo in NEO.items():
    ra = tuple(DIEM[t][c] for c, _ in COT)
    log(f"[neo] {t:14s} cần {neo} · ra " + " / ".join(f"{x:.2f}" for x in ra))
    if any(abs(x - y) > 0.02 for x, y in zip(ra, neo)):
        dung(f"số neo {t} lệch quá 0,02")
log("✅ 5 số neo khớp")

# ───────── report/334 ─────────
MD = open(os.path.join(ROOT, "report/334_BANG_KET_QUA_TONG_HOP.md"), encoding="utf-8").read()


def muc(dau, cuoi):
    i = MD.index(dau)
    return MD[i:MD.index(cuoi, i + 5)]


def bang(doan):
    out = {}
    for l in doan.splitlines():
        if l.startswith("|"):
            o = [re.sub(r"\*\*|</?u>|<sup>.*?</sup>", "", x).strip() for x in l.strip("|").split("|")]
            out[o[0].strip("*").strip()] = o
    return out


so334 = lambda s: float(s.strip("*").replace("−", "-").replace(",", "."))
B3 = {l[1]: l for l in ([re.sub(r"\*|</?u>", "", x).strip() for x in d.strip("|").split("|")]
                        for d in muc("## 3. Tập kiểm", "### 3b.").splitlines() if d.startswith("|")) if len(l) > 5}
B4, B5 = bang(muc("## 4. Tập kiểm", "## 5. Tập kiểm")), bang(muc("## 5. Tập kiểm", "## 6. DEV-v3"))
B13 = bang(muc("**Bảng 1.3", "a: PPO một câu nhắc"))
for ten, _, _, t3, *_r in CH:
    e, d3 = so334(B3[t3][3]), so334(B3[t3][4])
    if abs(e - DIEM[ten]["vor"]) > 0.0051 or abs(d3 - DIEM[ten]["box"]) > 0.0051:
        dung(f"{ten}: report/334 mục 3 ghi {e} / {d3}, tính ra {DIEM[ten]['vor']:.2f} / {DIEM[ten]['box']:.2f}")
log("✅ Exec-Voronoi và Exec-Box của 17 cấu hình khớp report/334 mục 3 (cột exec và D.3)")
CHU_COT = ["BLEU-4", "METEOR", "ROUGE-L", "CIDEr-D", "SPICE", "chrF", "BERTScore"]
dau4 = [x.replace(" ↑", "") for x in B4["nhánh"][1:8]]
if dau4 != CHU_COT:
    dung(f"thứ tự cột mục 4 đổi: {dau4}")
CHU = {ten: dict(zip(CHU_COT, [x.strip("*") for x in B4[t3][1:8]])) for ten, _, _, t3, *_r in CH}

# ───────── so ghép cặp ─────────
SO = {}
for c, tc in COT:
    for moc in (AA, GOC):
        for t in TEN:
            if t != moc:
                SO[t, moc, c] = T.so(D[t], D[moc], c)
        log(f"[bootstrap] {tc} so {moc}: xong {len(TEN) - 1} phép")
HOLM = {c: T.holm({t: SO[t, AA, c]["p"] for t in TEN if t != AA}) for c, _ in COT}


def o_so(r):
    st = "*" if r["lo"] > 0 or r["hi"] < 0 else ""
    return f"{T.sg(r['d'])}{st} [{T.sg(r['lo'])}; {T.sg(r['hi'])}] ({r['cu']}/{r['ph']}) p={T.fp(r['p'])}"


for ten, _, _, _, n13, _5 in CH:
    hang = [o for k, o in B13.items() if k.startswith(n13)]
    if len(hang) != 1:
        dung(f"{ten}: tìm thấy {len(hang)} hàng ở bảng 1.3")
    for moc, cot in ((AA, 1), (GOC, 2)):
        if ten != moc and o_so(SO[ten, moc, "vor"]) != hang[0][cot]:
            dung(f"{ten} so {moc}: 334 ghi «{hang[0][cot]}», tính ra «{o_so(SO[ten, moc, 'vor'])}»")
log("✅ Δ, KTC, số bước hơn/kém và p của Exec-Voronoi khớp từng ký tự với report/334 bảng 1.3 (32 phép so)")


# ───────── đúng thao tác ─────────
def prf(lop):
    """lop: {khoá: lớp dự đoán} → từng lớp nhãn (n, P, R, F1), Macro-F1 trên hai lớp có nhãn."""
    out = {}
    for c in ("click", "long_press"):
        tp = sum(lop[k] == c and NHAN[k] == c for k in NHAN)
        du = sum(x == c for x in lop.values())
        P = tp / du if du else 0.0
        R = tp / dem[c]
        out[c] = dict(n=dem[c], tp=tp, du=du, P=100 * P, R=100 * R, F=100 * (2 * P * R / (P + R) if P + R else 0.0))
    out["macro"] = (out["click"]["F"] + out["long_press"]["F"]) / 2
    out["sai"] = collections.Counter(x for x in lop.values() if x not in ("click", "long_press"))
    return out


F = {t: prf({k: x["lop"] for k, x in D[t].items()}) for t in TEN}
LG = {k: M.canon_action(r["gold_instruction"], strict_back=True) for k, r in CHAM.items()}
FG = prf({k: "click" if x == "tap" else x for k, x in LG.items()})
if set().union(*(set(F[t]["sai"]) for t in TEN)) - {"type", "scroll", "navigate_back", KHONG_CAU}:
    dung("có lớp dự đoán lạ")
LECH = collections.defaultdict(list)                       # (nhãn, dự đoán) → câu duy nhất
gom = collections.defaultdict(list)
for t in TEN:
    for k, x in D[t].items():
        if x["lop"] not in (NHAN[k], KHONG_CAU):
            gom[NHAN[k], x["lop"], k, x["sent"]].append(t)
for (n, l, k, s), ts in sorted(gom.items(), key=lambda z: (-len(z[1]), z[0][2], z[0][3])):
    if not any(k == kk for kk, _, _ in LECH[n, l]):        # mỗi bước một câu trong từng nhóm
        LECH[n, l].append((k, s, ts))
CAU50, i = [], 0
while len(CAU50) < 50 and any(len(x) > i for x in LECH.values()):   # lấy lần lượt từng nhóm
    for nl in sorted(LECH):
        if len(LECH[nl]) > i and len(CAU50) < 50:
            CAU50.append((nl, *LECH[nl][i]))
    i += 1
CAU50.sort(key=lambda z: z[0])
log(f"[thao tác] {len(gom)} cặp (bước, câu) lệch nhãn khác nhau; xuất {len(CAU50)} câu")

# ───────── ghi báo cáo ─────────
W = []
w = W.append
v, sg = T.v, T.sg
nua = SO[GOC, AA, "vor"]
sao = lambda t, c: "" if t == AA else ("†" if HOLM[c][t] < 0.05 else ("*" if SO[t, AA, c]["lo"] > 0 or SO[t, AA, c]["hi"] < 0 else ""))
con = {c: [t for t in TEN if t != AA and HOLM[c][t] < 0.05] for c, _ in COT}
w("# Các cấu hình RL chấm theo 4 nhóm metric\n")
w("> Sinh tự động trên Kaggle CPU ngày " + time.strftime("%d/%m/%Y", time.gmtime(time.time() + 7 * 3600)) +
  " bằng mã ở phụ lục, theo `report/ACTION_RL_4_METRIC_23_12_2026.md`. Chỉ dùng tệp có sẵn: không GPU, không train, không sinh câu mới.\n")
w("**Cách đọc.** Exec-Voronoi là metric chính đã chọn trước khi chạy. GA và F1 thao tác được thêm sau khi đã xem kết quả, "
  "Exec-Box cũng mới đề xuất, nên các cột này chỉ là phân tích thăm dò. Báo cáo không kết luận phương pháp nào \"tốt nhất\".\n")
w("Tập test có 4.463 bước chạm. Mỗi cấu hình trong bảng là một lượt train (hạt giống 101). Các lượt RL cùng dùng phần thưởng SPICE; hai mốc S1 và SFT-cont không dùng RL.\n")

w("## (a) Bảng ngắn\n")
w("| Phương pháp | Exec-Voronoi (chính) | Chênh so GRPO chạy lại | Đúng chỗ (GA) | Exec-Box | Đúng thao tác: F1 chạm | BLEU-4 | ROUGE-L | BERTScore |")
w("|---|" + ":---:|" * 8)
for t, d, *_r in CH:
    ch = "0 (mốc so)" if t == AA else sg(SO[t, AA, "vor"]["d"]) + sao(t, "vor")
    w(f"| {d} | {v(DIEM[t]['vor'])} | {ch} | {v(DIEM[t]['ga'])} | {v(DIEM[t]['box'])} | {v(F[t]['click']['F'])} | "
      f"{CHU[t]['BLEU-4']} | {CHU[t]['ROUGE-L']} | {CHU[t]['BERTScore']} |")
w("")
w("Đơn vị: %. `*` là khoảng tin cậy 95% không chứa 0; `†` là vẫn còn ý nghĩa sau hiệu chỉnh Holm trên 16 phép so.\n")
w("- **Exec-Voronoi**: câu đúng loại thao tác, không ngược trạng thái bật/tắt, và điểm bộ trỏ chọn lệch điểm chạm chuẩn không quá 14% mỗi cạnh màn hình, đồng thời gần phần tử đích hơn mọi phần tử khác.")
w("- **Đúng chỗ (GA)**: điểm bộ trỏ rơi vào trong hộp của phần tử đích, chưa xét câu chữ.")
w("- **Exec-Box**: như GA nhưng câu còn phải đúng loại thao tác và không ngược trạng thái.")
w("- **F1 chạm**: câu có được nhận ra là câu bảo chạm hay không. Gần như mọi bước ở đây đều là chạm nên cột này luôn cao và ít phân biệt các phương pháp.")
w("- **BLEU-4, ROUGE-L, BERTScore**: câu giống câu chuẩn tới đâu.\n")
w(f"Hai lượt GRPO cùng công thức (lượt gốc và lượt chạy lại) đã lệch nhau {v(abs(nua['d']))} điểm Exec-Voronoi. "
  "Hai lượt này khác mã chạy và phiên bản thư viện. Vì vậy chênh lệch cỡ dưới một điểm, đo trên một lượt train, chưa đủ để quy cho thuật toán.\n")
for c, tc in COT:
    w(f"- {tc}: còn ý nghĩa sau Holm khi so với GRPO chạy lại: " +
      ("; ".join(f"{t} ({sg(SO[t, AA, c]['d'])})" for t in con[c]) if con[c] else "không có cấu hình nào") + ".")
w("")

w("## (b) Bảng đầy đủ\n")
w("### b1. Điểm ba metric theo vị trí (4.463 bước chạm, %)\n")
w("| Cấu hình | GA | Exec-Box | Exec-Voronoi | Tệp thô |\n|---|:---:|:---:|:---:|---|")
for t, _, tep, *_r in CH:
    w(f"| {t} | {v(DIEM[t]['ga'])} | {v(DIEM[t]['box'])} | {v(DIEM[t]['vor'])} | `{tep}` |")
w("")
co_box = sum(k in BOX for k in CHAM)
w(f"{len(CHAM) - co_box} bước không có hộp phần tử nên luôn tính không đạt ở GA và Exec-Box; mẫu số vẫn là 4.463. "
  "Exec-Voronoi và Exec-Box khớp cột exec và D.3 ở `report/334` mục 3 cho cả 17 cấu hình.\n")
w("Các ô ở b2 đến b4 ghi: chênh lệch [KTC 95%] (số bước hơn/số bước kém) p McNemar chính xác. KTC lấy bằng bootstrap ghép cặp theo cụm app, "
  f"B = 10.000, seed {S.SEED}. `*` là KTC không chứa 0. Holm tính riêng cho từng metric, trên 16 phép so với A/A.\n")
for n, (c, tc) in zip(("b2", "b3", "b4"), (COT[2], COT[0], COT[1])):
    w(f"### {n}. {tc}{' (metric chính)' if c == 'vor' else ' (thăm dò)'}\n")
    w("| Cấu hình | So GRPO A/A (chính) | p Holm | So GRPO lượt gốc (phụ) |\n|---|:---:|:---:|:---:|")
    for t in TEN:
        w(f"| {t} | {'-' if t == AA else o_so(SO[t, AA, c])} | {'-' if t == AA else T.fp(HOLM[c][t])} | {'-' if t == GOC else o_so(SO[t, GOC, c])} |")
    w("")
w("Với Exec-Voronoi, chênh lệch, KTC và p khớp từng ký tự với `report/334` bảng 1.3. Cột p Holm có thể khác vì "
  "`report/334` hiệu chỉnh trên 18 phép so (có thêm hai lượt lô 128), ở đây là 16.\n")

w("### b5. Đúng thao tác trên bước chạm (thăm dò)\n")
w("| Cấu hình | click: P | click: R | click: F1 | long_press: số câu dự đoán (đúng) | long_press: P | long_press: R | long_press: F1 | Macro-F1 |")
w("|---|" + ":---:|" * 8)
for t, f in [(t, F[t]) for t in TEN] + [("*Câu chuẩn (để đối chiếu)*", FG)]:
    c, l = f["click"], f["long_press"]
    w(f"| {t} | {v(c['P'])} | {v(c['R'])} | {v(c['F'])} | {l['du']} ({l['tp']}) | {v(l['P']) if l['du'] else '-'} | {v(l['R'])} | {v(l['F'])} | {v(f['macro'])} |")
w("")
w("Số mẫu: 4.446 click và 17 long_press. **Macro-F1 rất bấp bênh**: một nửa giá trị của nó đến từ 17 bước long_press, "
  "đúng thêm hay sai thêm một câu là Macro-F1 đổi khoảng vài điểm. Không nên dùng cột này để xếp hạng. "
  "Precision của click cũng gần 100% theo cấu tạo của dữ liệu, vì chỉ có 17 bước không phải click. `-` là không dự đoán câu nào.\n")
w("Số lần câu bị nhận thành thao tác khác trên bước chạm (mọi lần đều là sai):\n")
w("| Cấu hình | type | scroll | navigate_back | Tổng | Không có câu |\n|---|:---:|:---:|:---:|:---:|:---:|")
for t, f in [(t, F[t]) for t in TEN] + [("*Câu chuẩn (để đối chiếu)*", FG)]:
    s = f["sai"]
    w(f"| {t} | {s['type']} | {s['scroll']} | {s['navigate_back']} | {s['type'] + s['scroll'] + s['navigate_back']} | {s[KHONG_CAU]} |")
w("")
w("Ba lớp type, scroll, navigate_back không có nhãn nào trên bước chạm: precision bằng 0, recall và F1 không xác định, nên không đưa vào Macro-F1. "
  "Bước không có câu tính là sai cho lớp nhãn, không gán cho lớp nào.\n")
w("**Bộ phân loại chưa được kiểm định.** `canon_action` là bảng từ khoá: dừng ở động từ đầu tiên nhận ra được, câu không có từ nào trong bảng thì mặc định là chạm, "
  "câu có chữ \"back\" ở bất kỳ đâu thì thành navigate_back. Hàng câu chuẩn cho biết chính câu chuẩn cũng bị nhận sai bao nhiêu lần.\n")

w("### b6. Lời văn (chép từ `report/334` mục 4, không tính lại)\n")
w("| Cấu hình | BLEU-4 | ROUGE-L | BERTScore | METEOR | CIDEr-D | SPICE | chrF |\n|---|" + ":---:|" * 7)
for t in TEN:
    w(f"| {t} | " + " | ".join(CHU[t][x] for x in ("BLEU-4", "ROUGE-L", "BERTScore", "METEOR", "CIDEr-D", "SPICE", "chrF")) + " |")
w("")
w("Bảng này không có KTC vì chỉ chép điểm. SPICE là phần thưởng lúc train nên không phải thước độc lập với các lượt RL.\n")

w(f"### b7. {len(CAU50)} câu lệch nhãn để người dùng duyệt (thăm dò)\n")
w(f"Có {len(gom)} cặp (bước, câu) lệch nhãn khác nhau trên 17 cấu hình. Danh sách lấy lần lượt từng nhóm (nhãn, dự đoán), "
  "ưu tiên câu xuất hiện ở nhiều cấu hình, mỗi bước một câu trong một nhóm. Đây không phải mẫu ngẫu nhiên nên không dùng để ước lượng tỉ lệ sai. Cột cuối để trống cho người duyệt.\n")
w("| # | Bước (episode, step) | Nhãn | Bộ phân loại | Câu mô hình | Câu chuẩn | Số cấu hình | Bộ phân loại đúng? |\n|---|---|---|---|---|---|:---:|---|")
sach = lambda s: re.sub(r"\s+", " ", s).replace("|", "\\|").strip()
for i, ((n, l), k, s, ts) in enumerate(CAU50, 1):
    w(f"| {i} | {k[0]}, {k[1]} | {n} | {l} | {sach(s)} | {sach(CHAM[k]['gold_instruction'])} | {len(ts)} | |")
w("")

w("## (c) Phần chưa chấm được và vì sao\n")
thieu = [c for c in CH if c[5] is None]
co5 = [c for c in CH if c[5] is not None]
w(f"1. **Recall của Back, scroll, nhập chữ ở {len(thieu)} cấu hình: chưa có, cần GPU.** " + ", ".join(c[0] for c in thieu) +
  " chưa sinh câu trên 2.495 bước không chạm. Không tự chạy.")
w(f"2. **{len(co5)} cấu hình còn lại đã có số ở `report/334` mục 5.** Chỉ dẫn ghi các cấu hình RL chưa sinh câu trên bước không chạm; "
  "điều này đã cũ với các cấu hình trong bảng dưới. Số được chép lại, không tính lại. Đây là tỉ lệ câu mô hình cùng loại thao tác với câu chuẩn, "
  "theo từng loại bước, nên gần với recall nhưng không trùng định nghĩa ở b5 (b5 so với nhãn thao tác).\n")
w("| Cấu hình | scroll (n=755) | input_text (n=494) | navigate_back (n=270) |\n|---|:---:|:---:|:---:|")
if [x.split(" ")[0] for x in B5["nhánh"][2:7]] != ["scroll", "wait", "input_text", "open_app", "navigate_back"]:
    dung("thứ tự cột mục 5 đổi")
for c in CH:
    w(f"| {c[0]} | " + (" | ".join(B5[c[5]][j] for j in (2, 4, 6)) if c[5] else "chưa có, cần GPU | chưa có, cần GPU | chưa có, cần GPU") + " |")
w("")
w("3. **Precision, F1 của Back, scroll, nhập chữ: chưa có** cho mọi cấu hình. Cần gộp câu trên cả bước chạm và không chạm rồi chấm bằng một bộ phân loại đã kiểm định.")
w("4. **Lớp wait và open_app: chưa có.** `canon_action` không có hai lớp này; câu \"open ...\" bị gộp vào chạm.")
w("5. **Độ chính xác của bộ phân loại thao tác: chưa có.** Cần người duyệt danh sách b7 và một mẫu ngẫu nhiên.")
w("6. **KTC cho F1 thao tác và cho lời văn: chưa có.** Chỉ dẫn chỉ yêu cầu KTC cho GA, Exec-Box và Exec-Voronoi.")
w("7. **Dao động giữa các hạt giống: chưa có cho các thuật toán so với GRPO.** Riêng S1 và GRPO lượt gốc có thêm hạt giống 202 ở `report/334` mục 3 (Exec-Voronoi 59,62 và 59,94), không nằm trong danh sách 17 cấu hình này. KTC ở trên chỉ phản ánh việc chọn bước test, không phản ánh việc train lại.\n")

w("## (d) Phụ lục: mã script nguyên văn\n")
w("Chạy: `python3 rl_4_metric.py --root <gốc kho> --out RL_4_METRIC.md`. Bản trong kho: `_bundles/rl_4_metric_23_12/rl_4_metric.py`.\n")
w("~~~~python\n" + open(os.path.abspath(__file__), encoding="utf-8").read().rstrip("\n") + "\n~~~~")
with open(a.out, "w", encoding="utf-8") as f:
    f.write("\n".join(W) + "\n")
log("✅ XONG →", a.out, os.path.getsize(a.out), "byte")
