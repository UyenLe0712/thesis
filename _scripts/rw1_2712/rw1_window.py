# -*- coding: utf-8 -*-
"""RW1 · A3: cửa sổ từ 3–4, tập ứng viên C, quyết định đổi ID. Chỉ dùng thư viện chuẩn."""
import math
from rw1_data import OPEN, spans

K, RHO, WIDTH, EPS_MIX, SEED, MAX_NEW = 16, 0.25, 32, 1e-6, 101, 96
LN53 = math.log((1 + RHO) / (1 - RHO))


def is_open(text):
    """Tiền tố đã sinh có ≥2 từ, từ thứ nhất thuộc nhóm mở, chưa vượt từ 4. → (mở?, lý do)."""
    if "\ufffd" in text:
        return False, "tiền tố có byte dở"
    s = spans(text)
    if s is None:
        return False, "unicode"
    if len(s) < 2:
        return False, "<2 từ"
    if s[0][0] not in OPEN:
        return False, "không mở như chạm"
    if len(s) > 4:
        return False, "quá từ 4"
    return True, None


def reject(base, new, vid, special, eos):
    """Lý do loại một token, None nếu nhận. `base`, `new` = giải mã tiền tố ID gốc và tiền tố nối token."""
    if vid in eos:
        return "eos"
    if vid in special:
        return "đặc biệt"
    if "\ufffd" in new:
        return "byte"
    if not new.startswith(base):
        return "hồi tố"
    sb, sn = spans(base), spans(new)
    if sb is None or sn is None:
        return "unicode"
    if not any(e > len(base) for _, _, e in sn):
        return "không chữ/số"
    if [w for w, _, _ in sn[:2]] != [w for w, _, _ in sb[:2]]:
        return "đổi hai từ đầu"
    if len(sn) > 4:
        return "chạm từ 5"
    return None


def candidates(decode, prefix, top, special, eos):
    """`top` = [(id, điểm)] đúng 16 hạng đầu sau xử lý của generation. Không bù hạng 17.
    → (C, {id: lý do}, lý do cửa sổ đóng)."""
    base = decode(prefix)
    ok, why = is_open(base)
    if not ok:
        return [], {}, why
    C, bad = [], {}
    for v, s in top:
        r = "mặt nạ" if s == -math.inf else reject(base, decode(list(prefix) + [v]), v, special, eos)
        if r:
            bad[v] = r
        else:
            C.append(v)
    return C, bad, None


def choose(base_id, C, new_in, out_max, tie=1e-9):
    """new_in: {id: logit sau hiệu chỉnh} trên C (FP64); out_max: logit lớn nhất ngoài C.
    Chỉ đổi khi có đúng một ID trong C đứng đầu, khác nền; hoà hoặc thua ngoài C thì giữ nền."""
    if len(C) < 2 or base_id not in C:
        return base_id
    m = max(new_in.values())
    win = [v for v, s in new_in.items() if s >= m - tie]
    if len(win) != 1 or out_max >= m - tie:
        return base_id
    return win[0]
