# -*- coding: utf-8 -*-
"""Độ đo văn bản TẬP KIỂM cho GRPO + CIDEr-D đợt đầu (A2, điểm lưu 500 và 1000): bổ sung BERTScore còn thiếu — CPU + Java 8.
Chép từ chu_gv_16_12.py, chỉ đổi danh sách nhánh. → runs/chu_a2_29_12.json
Đối chiếu: các độ đo cũ của A2 ở report/299 §3; BERTScore A2_500 đã có 67,26 (doc_299_bert.log).
"""
import argparse, json

import ktc_chu_27_10 as K

R = K.RUNS
AA, A5, A10 = "GRPO A/A", "A2_500", "A2_1000"
NH = {"S1/101": "score_s1_seed101_raw.jsonl", "ck500": "score_ck500_test_raw.jsonl",
      "SFT tiếp": "rows_sft_tiep_101.jsonl", AA: "score_grpo_spice_aa_101_test_raw.jsonl",
      A5: "score_A2_500_test_raw.jsonl", A10: "score_A2_1000_test_raw.jsonl"}
# (bleu4, rougeL, cider_d, spice, chrf, bert) đã lưu — report/334, chu_dapo_24_11.json
K.DA.update({"SFT tiếp": (52.07, 68.55, 425.79, 45.33, 62.64, 67.05),
             AA: (52.97, 68.44, 430.92, 46.00, 62.39, 67.09)})
MOI = (A5, A10)
SO = [(t, m) for t in MOI for m in ("ck500", AA, "S1/101", "SFT tiếp")]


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
    dich = R / "chu_a2_29_12.json"
    out = {"B": a.B, "ghi_chu": "TẬP KIỂM 4.463 bước chạm; bootstrap cụm app; CIDEr-D IDF câu chuẩn; METEOR không KTC; một hạt giống"}
    K.nhom("AndroidControl", NH, SO, lambda r: app[K.kh(r)], a.B, out, dich)
    print("→", dich, flush=True)


if __name__ == "__main__":
    main()
