# -*- coding: utf-8 -*-
"""Độ đo văn bản TẬP KIỂM cho 4 lượt thưởng B5 (GRPO + chrF · BLEU-4 · SPIDEr · BERTScore, test Kaggle 28/11/2026) — CPU + Java 8.

    python -u chu_thuong_28_11.py [--B 2000] [--chi-cache]     # → runs/chu_thuong_28_11.json

Cùng cách tính với chu_dapo_24_11 / chu_match_17_11 (4.463 bước chạm, bootstrap cụm app, CIDEr-D IDF câu chuẩn, METEOR mức kho
không KTC). Nhánh cũ nạp từ cache (chu_thuong_cache/*.npz, lấy từ chu-dapo-24-11, chu-sa3-test-15-11, chu-match-17-11; đã kiểm
cùng thứ tự bước). Tự kiểm: mức kho mọi nhánh cũ phải trùng số đã lưu (report/334) — lệch thì dừng.
"""
import argparse, json

import ktc_chu_27_10 as K

R = K.RUNS
AA, SA, MA = "GRPO A/A", "SA-SPICE-v3 ck400", "SPICE-MATCH ck400"
RL, ME, CI = "GRPO + ROUGE-L", "GRPO + METEOR", "GRPO + CIDEr-D"
CH, BL, SP, BE = "GRPO + chrF", "GRPO + BLEU-4", "GRPO + SPIDEr", "GRPO + BERTScore"
NH = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "score_ck500_test_raw.jsonl",
      "SFT tiếp": "rows_sft_tiep_101.jsonl", AA: "score_grpo_spice_aa_101_test_raw.jsonl",
      SA: "score_sa_ck400_test_raw.jsonl", MA: "score_match_ck400_test_raw.jsonl",
      RL: "score_grpo_rougel_101_test_raw.jsonl", ME: "score_grpo_meteor_101_test_raw.jsonl", CI: "score_grpo_cider_101_test_raw.jsonl",
      CH: "score_grpo_chrf_101_test_raw.jsonl", BL: "score_grpo_bleu4_101_test_raw.jsonl",
      SP: "score_grpo_spider_101_test_raw.jsonl", BE: "score_grpo_bertscore_101_test_raw.jsonl"}
# (bleu4, rougeL, cider_d, spice, chrf, bert) đã lưu — report/334
K.DA.update({"SFT tiếp": (52.07, 68.55, 425.79, 45.33, 62.64, 67.05),
             AA: (52.97, 68.44, 430.92, 46.00, 62.39, 67.09),
             SA: (51.24, 69.31, 429.12, 45.76, 64.40, 67.59),
             MA: (52.59, 69.51, 436.26, 46.41, 64.07, 67.96),
             RL: (52.59, 69.27, 432.81, 45.57, 63.42, 67.57),
             ME: (50.76, 69.14, 426.61, 45.13, 64.19, 67.35),
             CI: (51.59, 68.47, 424.52, 44.43, 62.90, 67.03)})
MOI = (CH, BL, SP, BE)
SO = [(t, m) for t in MOI for m in ("ck500", AA, "S1/101", "SFT tiếp", MA, SA)] + \
     [(CH, RL), (CH, ME), (BL, RL), (BE, RL), (SP, CI)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--chi-cache", action="store_true"); a = ap.parse_args()
    K.CACHE = R / "chu_thuong_cache"
    nh, so = dict(NH), list(SO)
    if a.chi_cache:
        for t in MOI:
            nh.pop(t)
        so = [("ck500", "S1/101"), (MA, "ck500")]
    for t in nh:
        if t not in MOI:
            c = K.CACHE / (t.replace("/", "_").replace(" ", "_") + ".npz")
            assert c.exists(), f"⛔ thiếu cache {c.name}"
    for t in MOI if not a.chi_cache else ():
        rows = [json.loads(l) for l in open(R / NH[t], encoding="utf-8")]
        assert len(rows) == 4463, (t, len(rows))
        print(f"câu trống {t}:", [K.kh(r) for r in rows if not (r.get("sent") or "").strip()], flush=True)
    app = {K.kh(r): (r.get("app") or f"ep{r['episode_id']}") for r in map(json.loads, open(R / NH["S1/101"], encoding="utf-8"))}
    dich = R / ("chu_thuong_28_11" + ("_chi_cache" if a.chi_cache else "") + ".json")
    out = {"B": a.B, "ghi_chu": "TẬP KIỂM 4.463 bước chạm; bootstrap cụm app; CIDEr-D IDF câu chuẩn; METEOR không KTC; một hạt giống"}
    K.nhom("AndroidControl", nh, so, lambda r: app[K.kh(r)], a.B, out, dich)
    print("→", dich, flush=True)


if __name__ == "__main__":
    main()
