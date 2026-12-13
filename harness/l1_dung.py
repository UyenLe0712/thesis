# -*- coding: utf-8 -*-
"""Cổng L1 (report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md): dựng gói cho Kaggle — máy nhà, chỉ đọc tệp, 0 GPU.

    PYTHONIOENCODING=utf-8 ~/.venvs/thesis/bin/python harness/l1_dung.py [--bundle /home/uyenle/fgrb_p1/bundle]

Đọc 1.000 khoá câu nhắc của ck500 (`_bundles/luoi/ds/prompt_keys_ck500.json`, đúng thứ tự) và `p1_train_rows.jsonl` của
`fgrb-p1-bundle`. Ghi vào `_bundles/l1_loc/ds/`:
  l1_buoc.jsonl  một dòng một câu nhắc: key, loại thao tác, câu chuẩn; bước chạm thêm ảnh, w/h, điểm vàng, tâm nút (Voronoi)
  mã: l1_mau.py · l1_chon.py · l1_sft.py · l0_nghe.py · metric_exec.py · grpo_spice.py · grpo_luoi.py · build_branch_data.py ·
      sft_tiep.py · prompt_keys_ck500.json · md5.json
Ảnh, OCR, adapter S1 lấy từ dataset `fgrb-p1-bundle` trên Kaggle (không chép lại).
Tự kiểm: 1.000 khoá, 630 bước chạm, bước chạm thiếu cây trợ năng ≤ 5 (như kit DEV-v3), ảnh tồn tại ở dg1_cache để đọc w/h.
"""
import argparse, hashlib, json, os, shutil, sys
from collections import Counter

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "harness"))
import score_run as SR

DS = f"{R}/_bundles/l1_loc/ds"
MA = ("l1_mau.py", "l1_chon.py", "l1_sft.py", "l0_nghe.py", "metric_exec.py", "grpo_spice.py", "grpo_luoi.py",
      "build_branch_data.py", "sft_tiep.py")
MD5_KEYS = "4bf30d816dc531842495535828dcbb43"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", default="/home/uyenle/fgrb_p1/bundle")
    a = ap.parse_args()
    md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
    KF = f"{R}/_bundles/luoi/ds/prompt_keys_ck500.json"
    assert md5(KF) == MD5_KEYS
    keys = json.load(open(KF))
    tr = {f"{r['episode_id']}_{r['step_id']}": r for r in map(json.loads, open(f"{a.bundle}/p1_train_rows.jsonl", encoding="utf-8"))}
    assert len(keys) == 1000 and all(k in tr for k in keys)
    os.makedirs(DS, exist_ok=True)
    TA = f"{R}/harness/dg1_cache/train_ac"
    out, rong = [], 0
    for k in keys:
        r = tr[k]
        act = r["action"]
        o = {"key": k, "episode_id": r["episode_id"], "step_id": r["step_id"], "action_type": act["action_type"],
             "gold": r["target_instruction"].strip(), "image": r["image"]}
        if act["action_type"] in ("click", "long_press"):
            from PIL import Image
            W, H = Image.open(f"{TA}/{r['image']}").size
            assert (W, H) == (r["w"], r["h"]), (k, W, H, r["w"], r["h"])
            btn = SR.buttons_of(r)
            rong += not btn
            o.update(w=W, h=H, gold_xy=[float(act["x"]), float(act["y"])], buttons=[list(b) for b in btn])
        out.append(o)
    n_tap = sum("gold_xy" in o for o in out)
    print(f"[bước] {len(out)} câu nhắc · {Counter(o['action_type'] for o in out)} · bước chạm {n_tap} · không có tâm nút {rong}", flush=True)
    assert n_tap == 630 and rong <= 5          # như kit DEV-v3: bước không có cây thì Voronoi lùi về luật hình chữ nhật
    with open(f"{DS}/l1_buoc.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    for f in MA:
        shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")
    shutil.copy2(KF, f"{DS}/prompt_keys_ck500.json")
    man = {f: md5(f"{DS}/{f}") for f in MA + ("l1_buoc.jsonl", "prompt_keys_ck500.json")}
    json.dump(man, open(f"{DS}/md5.json", "w"), indent=1)
    print(f"[md5] {len(man)} tệp → {DS}/md5.json", flush=True)


if __name__ == "__main__":
    main()
