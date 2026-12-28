# -*- coding: utf-8 -*-
"""Đường B1→B2→B3 trên Qwen tí hon ở FP16 (CPU): bắt lỗi kiểu số và xem các ngưỡng dừng của probe có hợp lý không. Không nói gì về Qwen thật."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch
import ah1, ah1_chay as C, ah1_data as D, ah1_gia as G, ah1_sum as S
R = G.RGia(30, torch.float16)
t = G.tac_vu(R)
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    q = C.probe(R, t, C.CFG, td, dict(ah1.GIOI_HAN))
    C.do_M(R, t, t["B"], td / "b2.jsonl", "m", C.CFG)
    r = D.doc_nk([td / "b2.jsonl"], "m")
    W = S.ngoai_fold({k: v["M"] for k, v in r.items()}, t["fold"])
    C.replay(R, t, t["B"], {f: v["W"] for f, v in W.items()}, None, td / "b3.jsonl", "m", C.CFG)
    S.in_ra(S.tong_ket(r, W, D.doc_nk([td / "b3.jsonl"], "m"), t, .05, 4, q["sigma_J"], 500))
