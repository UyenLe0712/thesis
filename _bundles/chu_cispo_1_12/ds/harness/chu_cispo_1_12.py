# -*- coding: utf-8 -*-
"""Độ đo văn bản TẬP KIỂM cho CISPO + SAPO ck1000 (đợt B5; test Kaggle
uyenle0712/luoi-test-u-8, 30/11–1/12/2026) — CPU + Java 8.

    python -u chu_cispo_1_12.py [--B 2000]     # → runs/chu_cispo_1_12.json

Cùng cách tính với chu_thuong_28_11 / chu_dapo_24_11 (4.463 bước chạm, bootstrap cụm app, CIDEr-D IDF câu chuẩn, METEOR mức
kho không KTC). Nhánh cũ nạp từ cache chu_tt_cache/*.npz (chu_cache.zip của chu-thuat-toan-29-11-cpu). Tự kiểm: mức kho mọi nhánh
cũ phải trùng số đã lưu (report/334) — lệch thì dừng.
"""
import argparse, json

import ktc_chu_27_10 as K

R = K.RUNS
AA, DR, DA_, DP, CH = "GRPO A/A", "Dr.GRPO đầy đủ", "DAPO", "DPO trực tuyến", "GRPO + chrF"
MU, GS, RP = "GRPO μ=2", "GSPO", "REINFORCE++ lô 64"
CI, SA = "CISPO", "SAPO"
NH = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "score_ck500_test_raw.jsonl",
      "SFT tiếp": "rows_sft_tiep_101.jsonl", AA: "score_grpo_spice_aa_101_test_raw.jsonl",
      DR: "score_drgrpo_full_spice_101_test_raw.jsonl", DA_: "score_dapo_ds_spice_101_test_raw.jsonl",
      DP: "score_dpo_on_spice_101_test_raw.jsonl", CH: "score_grpo_chrf_101_test_raw.jsonl",
      MU: "score_grpo_spice_101_mu2g_test_raw.jsonl", GS: "score_gspo_spice_101_s1000g_test_raw.jsonl",
      RP: "score_rpp_spice_101_p8_test_raw.jsonl",
      CI: "score_cispo_test_raw.jsonl", SA: "score_sapo_test_raw.jsonl"}
# (bleu4, rougeL, cider_d, spice, chrf, bert) đã lưu — report/334, chu_dapo_24_11.json, chu_thuong_28_11.json
K.DA.update({"SFT tiếp": (52.07, 68.55, 425.79, 45.33, 62.64, 67.05),
             AA: (52.97, 68.44, 430.92, 46.00, 62.39, 67.09),
             DR: (52.10, 68.24, 428.84, 45.60, 62.56, 66.96),
             DP: (51.93, 67.78, 424.90, 45.42, 62.24, 66.61),
             DA_: (52.45, 68.49, 427.17, 45.50, 62.63, 67.00),
             CH: (49.82, 68.60, 418.16, 43.95, 63.93, 66.89),
             MU: (50.84, 67.0, 416.91, 44.47, 61.87, 65.9), GS: (51.15, 67.39, 420.61, 45.24, 62.22, 66.26), RP: (51.85, 68.26, 427.05, 45.24, 62.59, 66.85)})   # chu_thuat_toan_29_11.json
MOI = (CI, SA)
SO = [(t, m) for t in MOI for m in ("ck500", AA, "S1/101", "SFT tiếp", DR, DA_, MU, GS, RP)] + [(CI, SA)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--B", type=int, default=2000); a = ap.parse_args()
    K.CACHE = R / "chu_tt_cache"
    for t in NH:
        if t not in MOI:
            c = K.CACHE / (t.replace("/", "_").replace(" ", "_") + ".npz")
            assert c.exists(), f"⛔ thiếu cache {c.name}"
    for t in MOI:
        rows = [json.loads(l) for l in open(R / NH[t], encoding="utf-8")]
        assert len(rows) == 4463, (t, len(rows))
        print(f"câu trống {t}:", [K.kh(r) for r in rows if not (r.get("sent") or "").strip()], flush=True)
    app = {K.kh(r): (r.get("app") or f"ep{r['episode_id']}") for r in map(json.loads, open(R / NH["S1/101"], encoding="utf-8"))}
    dich = R / "chu_cispo_1_12.json"
    out = {"B": a.B, "ghi_chu": "TẬP KIỂM 4.463 bước chạm; bootstrap cụm app; CIDEr-D IDF câu chuẩn; METEOR không KTC; một hạt giống"}
    K.nhom("AndroidControl", NH, SO, lambda r: app[K.kh(r)], a.B, out, dich)
    print("→", dich, flush=True)


if __name__ == "__main__":
    main()
