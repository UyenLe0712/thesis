# -*- coding: utf-8 -*-
"""Cổng L1, bước 3: SFT tiếp từ S1 trên câu đích đã chọn — bọc NGUYÊN `sft_tiep.py` (mốc "SFT tiếp", test 60,16).

    python l1_sft.py --dich dich_nghe.jsonl --train --bundle B --merged M --out O --resume auto

Giữ mọi thứ của SFT tiếp (S1 hoà + LoRA mới cùng cỡ, 2 câu nhắc/bước, lr 1e-5, warmup 10, cắt gradient 1,0, AdamW không weight
decay, hạt 101). Khác duy nhất: đích là câu do `l1_chon.py` chọn trong 9 câu S1 tự sinh thay cho câu chuẩn, và chỉ giữ câu nhắc
có câu đích. Mỗi câu nhắc được thấy đúng một lần như SFT tiếp ⇒ số bước = số câu nhắc giữ lại / 2 (lẻ thì bỏ câu nhắc cuối
theo thứ tự ck500). Không sửa `sft_tiep.py` (md5 500da31d… dùng ở lượt SFT tiếp đã chấm).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grpo_spice as GS  # noqa: E402
import sft_tiep as ST    # noqa: E402

MD5_KEYS = "4bf30d816dc531842495535828dcbb43"


def main():
    argv = sys.argv[1:]
    i = argv.index("--dich")
    dich_f = argv[i + 1]
    del argv[i:i + 2]
    bundle = argv[argv.index("--bundle") + 1]
    DICH = {d["key"]: d["dich"] for d in map(json.loads, open(dich_f, encoding="utf-8"))}
    goc = GS.dung_hang
    keys_ck500 = json.load(open(os.path.join(HERE, "prompt_keys_ck500.json")))

    def dung_hang_l1(b, n=GS.N_PROMPT, dai_nhat=0, seed=GS.SEED):
        rows, bo = goc(b, n=GS.N_PROMPT, dai_nhat=dai_nhat, seed=seed)
        if dai_nhat:                       # --probe: 50 câu nhắc dài nhất, đích vẫn thay nếu có
            return [dict(r, gold=DICH.get(r["key"], r["gold"])) for r in rows], bo
        assert [r["key"] for r in rows] == keys_ck500, "⛔ tập câu nhắc khác ck500"
        giu = [dict(r, gold=DICH[r["key"]]) for r in rows if r["key"] in DICH]
        if len(giu) % 2:
            giu = giu[:-1]
        return giu, bo

    rows, _ = dung_hang_l1(bundle)
    thay = sum(r["gold"] != DICH[r["key"]] for r in rows)
    assert thay == 0
    n_buoc = len(rows) // 2
    print(f"[L1] đích từ {dich_f}: {len(DICH)} câu nhắc có đích · giữ {len(rows)} · {n_buoc} bước · "
          f"ví dụ {rows[0]['key']}: {rows[0]['gold']!r}", flush=True)
    if "--chi-dem" in argv:                # tự kiểm: chỉ dựng tập câu nhắc + đích, không nạp mô hình
        print("[L1] --chi-dem: dừng trước khi train", flush=True)
        return
    GS.dung_hang = dung_hang_l1
    for f in ("--max-steps", "--keys-ck500"):
        if f in argv:
            j = argv.index(f); del argv[j:j + 2]
    sys.argv = [os.path.join(HERE, "sft_tiep.py")] + argv + ["--max-steps", str(n_buoc)]
    print("[L1] gọi sft_tiep với", sys.argv[1:], flush=True)
    ST.main()


if __name__ == "__main__":
    main()
