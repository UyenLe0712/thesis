# -*- coding: utf-8 -*-
"""Bộ rút quy chiếu `referent(y)` của EA-GRPO (report/ACTION_EA_GRPO_13_12_2026.md §2.5, version `ea-1`, khoá 13/12/2026).

Trả một chuỗi định danh lớp cho câu sinh y. Hai câu cùng lớp được coi là cùng chỉ một phần tử (hoặc cùng một loại thao tác
không chạm). md5 tệp này ghi vào `ea_manifest.json`; KHÔNG sửa sau khi pha 1 bắt đầu.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sa3_action_verify as V    # noqa: E402

RONG = "∅"
# bước 5: (a) "please " tuỳ chọn · (b) động từ theo đúng thứ tự · (c) " on"/" onto"/" at" tuỳ chọn · (d) kết thúc ở ranh giới từ · (e) một dấu cách tuỳ chọn
DONG_TU = ("long press", "double tap", "click", "tap", "press", "select", "choose", "hit", "touch", "open", "go to",
           "navigate to", "turn on", "turn off", "switch on", "switch off", "enable", "disable", "check", "uncheck")
RE_DT = re.compile(r"^(?:please )?(?:" + "|".join(re.escape(v) for v in DONG_TU) + r")(?: on| onto| at)?(?![a-z0-9_]) ?")
# bước 6: vị trí sớm nhất của một cụm nguyên từ
CAT = ("at", "in", "on", "from", "near", "below", "above", "under", "beside", "next", "located", "which", "that", "of the",
       "to view", "to see", "to open", "to check", "to search", "to go", "to get", "to access", "to find", "to select")
RE_CAT = re.compile(r"(?<![a-z0-9_])(?:" + "|".join(re.escape(c) for c in CAT) + r")(?![a-z0-9_])")
BO_TU = {"the", "a", "an", "icon", "button", "option", "options", "tab", "key", "symbol"}


def referent(y):
    # 1. câu rỗng
    if not (y or "").strip():
        return RONG
    # 2. loại thao tác không chạm
    c = V.classify(y)
    if c is not None and c != "tap":
        return "ACT:" + c
    # 3. tách từ như sa3_action_verify.toks
    s = V.toks(y)
    # 4. "to … click …": bỏ mọi thứ trước lần xuất hiện đầu tiên của chuỗi con "click"
    if s.startswith("to ") and " click " in f" {s} ":
        s = s[s.find("click"):]
    # 5. bỏ cụm động từ đứng đầu
    s = RE_DT.sub("", s, count=1)
    # 6. cắt đuôi từ cụm sớm nhất
    m = RE_CAT.search(s)
    if m:
        s = s[:m.start()]
    s = s.strip()
    # 7. lọc từ rồi mới bỏ một chữ "s" cuối ở từ dài hơn 3 ký tự
    w = [t for t in s.split() if t not in BO_TU]
    w = [t[:-1] if len(t) > 3 and t.endswith("s") else t for t in w]
    # 8. nối lại
    return " ".join(w) or RONG


VI_DU = [
    ("Click on the settings icon at the top right corner", "setting"),
    ("Click on the Setting icon in the top right corner", "setting"),
    ('Click on the tab "Explore".', "explore"),
    ("Click on the Explore tab.", "explore"),
    ("Click on the Community tab at the bottom of the screen", "community"),
    ("Tap on Month option", "month"),
    ("Select the month option", "month"),
    ("Go back to the previous screen", "ACT:back"),
    ("Swipe up to see more", "ACT:scroll"),
    ("", RONG),
    ("to view the results,click the search icon in the lower right corner of the keyboard screen", "search"),
    ("Click onto the profile picture", "profile picture"),
    ("Click on the first image of the google photos", "first image"),
    ("Click on the Tabs option", "tab"),
    ("Turn on the Wi-Fi toggle", "wi fi toggle"),
    ("Long press on the message from John", "message"),
    ("Open the Settings app", "ACT:open_app"),
    ("Type hello in the search bar", "ACT:type"),
    ("Click the button which says OK", RONG),
    ("Select Don't allow", "don't allow"),
    ("Please tap on the next button", RONG),
    ("Click on Options", RONG),
    ("Clicked on the item", "clicked"),
    ("Double tap the photo to zoom", "photo to zoom"),
    ("Choose the 2nd address", "2nd addres"),
]


if __name__ == "__main__":
    sai = [(i + 1, y, referent(y), k) for i, (y, k) in enumerate(VI_DU) if referent(y) != k]
    for x in sai:
        print("⛔ ví dụ %d %r → %r, cần %r" % x)
    print(f"{len(VI_DU) - len(sai)}/{len(VI_DU)} ví dụ đúng")
    sys.exit(1 if sai else 0)
