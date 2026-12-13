# -*- coding: utf-8 -*-
"""R1 (report/336 §2b, 9/12/2026): phân rã mức tăng exec của SA-SPICE-v3 ck400 so với SFT tiếp, ck500, S1/101.

Dùng lại nguyên `giai_thich_7_11.py` (cùng hàm phan_ra/ktc/so, cùng tự kiểm ck500 +28/+41 và
ck500 − SFT tiếp +0,49 [−0,09; +1,07]); chỉ thêm hai nhánh SA ck400 và SPICE-MATCH ck400 vào NHANH và thêm các
cặp so vào CAP. 0 GPU, không gọi bộ trỏ, chỉ đọc tệp raw đã chấm bằng UGround.

  python harness/r1_sa_phan_ra.py --out runs/sa_spice_v3/r1/r1_phan_ra.json

Lưu ý khi đọc: SA và SPICE-MATCH xuất phát từ SFT-cont (không phải S1), nên "SA − SFT tiếp" gộp cả phần do SFT-cont
lẫn phần do RL. Số hậu kiểm, một hạt giống.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giai_thich_7_11 as G

G.NHANH.update({
    "SA ck400": "sa_spice_v3/test/score_sa_ck400_test_raw.jsonl",
    "SPICE-MATCH ck400": "sa_spice_v3/test/match/score_match_ck400_test_raw.jsonl",
})
G.CAP[:0] = [("SA ck400", "SFT tiếp"), ("SPICE-MATCH ck400", "SFT tiếp"), ("SA ck400", "ck500"),
             ("SPICE-MATCH ck400", "ck500")]
G.CAP += [("SA ck400", "S1/101"), ("SA ck400", "SPICE-MATCH ck400")]

if __name__ == "__main__":
    G.main()
