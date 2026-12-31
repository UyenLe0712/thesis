# -*- coding: utf-8 -*-
"""Độ đo văn bản tập kiểm cho SFT-v3 ck400, SA-SPICE-v3 từ S1, GRPO + SPICE từ Base (31/12/2026). Chép từ chu_a2_29_12.py, đổi danh sách nhánh. CPU + Java 8."""
import argparse, json

import ktc_chu_27_10 as K

R = K.RUNS
V3, SAS1, BASE_RL, SA = "SFT-v3", "SA từ S1", "GRPO từ Base", "SA-SPICE-v3 ck400"
NH = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "score_ck500_test_raw.jsonl", "SFT tiếp": "rows_sft_tiep_101.jsonl",
      SA: "score_sa_ck400_test_raw.jsonl", V3: "score_sft_v3_ck400_test_raw.jsonl", SAS1: "score_grpo_sa_v3_101_test_raw.jsonl",
      BASE_RL: "score_grpo_spice_101_base_test_raw.jsonl", "Base 3B": "score_base_raw.jsonl"}
# (bleu4, rougeL, cider_d, spice, chrf, bert) đã lưu — report/334
K.DA.update({"SFT tiếp": (52.07, 68.55, 425.79, 45.33, 62.64, 67.05), SA: (51.24, 69.31, 429.12, 45.76, 64.4, 67.59)})
MOI = (V3, SAS1, BASE_RL, "Base 3B")
SO = [(SA, V3), (V3, "SFT tiếp"), (V3, "S1/101"), (SAS1, "S1/101"), (SAS1, "ck500"), (SAS1, "SFT tiếp"), (SA, SAS1), (BASE_RL, "Base 3B"), (BASE_RL, "S1/101")]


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
    dich = R / "chu_31_12.json"
    out = {"B": a.B, "ghi_chu": "TẬP KIỂM 4.463 bước chạm; bootstrap cụm app; CIDEr-D IDF câu chuẩn; METEOR không KTC; một hạt giống"}
    K.nhom("AndroidControl", NH, SO, lambda r: app[K.kh(r)], a.B, out, dich)
    print("→", dich, flush=True)


if __name__ == "__main__":
    main()
