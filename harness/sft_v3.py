# -*- coding: utf-8 -*-
"""Nhánh so sánh của SA-SPICE-v3 (30/12/2026): SFT từ SFT-cont trên ĐÚNG 1.000 câu nhắc TRAIN-v3 mà GRPO + SA-SPICE-v3 đã dùng.

Bọc nguyên `sft_tiep.py` (md5 500da31d…, lượt SFT tiếp đã chấm test 60,16): LoRA mới cùng cỡ S1, 2 câu nhắc/bước, lr 1e-5, warmup 10,
cắt gradient 1,0, AdamW không weight decay, hạt 101, 500 bước, đích là câu chuẩn. Khác lượt SFT tiếp hai chỗ, đều để khớp SA-SPICE-v3:
xuất phát từ sft_cont_merged thay cho s1_merged, và tập câu nhắc là train_v3.jsonl qua đúng hàm `sa3_grpo.dung_hang_v3`.

  python sft_v3.py --train --bundle D --merged W/sft_cont_merged --out O --save-every 100
  python sft_v3.py --chi-dem --bundle D          # chỉ dựng tập câu nhắc, CPU
Điểm lưu chấm test chốt trước khi train: checkpoint-400 (cùng số bước và số câu nhắc với SA-SPICE-v3 ck400).
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grpo_spice as GS   # noqa: E402
import sa3_grpo as S3     # noqa: E402
import sft_tiep as ST     # noqa: E402

MD5_V3 = "e033ea809a18c0e5e3eb878305396f19"


def main():
    argv = sys.argv[1:]
    D = argv[argv.index("--bundle") + 1]
    h = hashlib.md5(open(os.path.join(D, "train_v3.jsonl"), "rb").read()).hexdigest()
    assert h == MD5_V3, f"⛔ train_v3.jsonl lệch md5 {h}"

    def dung_hang(b, n=1000, dai_nhat=0, seed=101):
        rows = S3.dung_hang_v3(b)
        if dai_nhat:
            rows = sorted(rows, key=lambda r: -r["n_char"])[:dai_nhat]
        return rows, {"nguon": "train_v3.jsonl"}

    GS.dung_hang = dung_hang
    rows, _ = dung_hang(D)
    print(f"[SFT-v3] {len(rows)} câu nhắc TRAIN-v3 · md5 {h} · ví dụ {rows[0]['key']}: {rows[0]['gold']!r}", flush=True)
    if "--chi-dem" in argv:
        return
    assert "sft_cont_merged" in argv[argv.index("--merged") + 1], "⛔ phải xuất phát từ sft_cont_merged"
    ST.main()


if __name__ == "__main__":
    main()
