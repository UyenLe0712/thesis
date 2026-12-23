# -*- coding: utf-8 -*-
"""eval_action_v1: bộ phân loại thao tác của MỘT câu hướng dẫn tiếng Anh (ACTION AR+B 2×2 pha 0, mục 3.1).

Độc lập với sa3_action_verify.py (bộ đó dùng cho thưởng): không import, không chép biểu thức của nó.
`phan_loai(cau)` chỉ nhận chính câu cần phân loại, trả dict(ma, quy_tac, co):
  ma       một trong tám mã log hoặc "unknown"
  quy_tac  mã quy tắc đã quyết định
  co       danh sách cờ: multi · back_ui · mo_ho (quy tắc suy từ động từ không nói thẳng thao tác, hoặc câu có hai cách đọc)

Quy ước: chấm hành động được yêu cầu ĐẦU TIÊN; động từ đứng đầu mệnh lệnh quyết định loại, tên nút phía sau thì không.
Phát triển trên câu chuẩn TRAIN-v3 và ví dụ tự dựng; không xem câu mô hình trên DEV khi viết quy tắc.

  python -B eval_action_v1.py --selftest
"""
import argparse, hashlib, inspect, re, unicodedata

VERSION = "eval-action-v1"
MA = ("click", "long_press", "scroll", "input_text", "open_app", "navigate_back", "wait", "navigate_home")
UNKNOWN = "unknown"

# ---------------------------------------------------------------- chuẩn hoá
_NHAY = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-"})


def chuan_hoa(cau):
    s = unicodedata.normalize("NFKC", cau or "").translate(_NHAY).lower()
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- quy tắc theo động từ đứng đầu mệnh lệnh
_THE = r"(?:the |your |my |this |that |a |an )?"
_CUOI = r"\s*[.!]*$"
_APP = r"(?:apps?|application|aap)"
_TRONG_APP = r"\b(?:of|in|on|from|within|inside|for) (?:the|this|that|your) " + _APP + r"\b"
_HOME = r"(?:device |phone |android |main )?home ?(?:screen|page)"

# (mã quy tắc, mã thao tác, biểu thức khớp từ ĐẦU mệnh lệnh, có mơ hồ không)
QUY_TAC = [
    ("LP1", "long_press", r"long[- ]?(?:press|tap|click|touch|hold)\b", False),
    ("LP2", "long_press", r"(?:press|tap|touch|click) (?:and )?hold\b", False),
    ("LP3", "long_press", r"hold (?:down|the|on (?:the|to))\b", True),
    ("WA1", "wait", r"wait\b", False),
    ("WA2", "wait", r"(?:let|allow) .{1,60}\bload\b", False),
    ("WA3", "wait", r"pause (?:for|until)\b", False),
    ("BK3", "navigate_back", r"(?:press|use|hit|tap|click)(?: on)? " + _THE + r"(?:system|device|phone|android|hardware)(?:'s)? back\b", False),
    ("BK1", "navigate_back", r"(?:go|get|navigate|move|come|head|switch|turn) ?back\b(?! (?:\d|a few|ten|five|thirty)\S* ?(?:seconds?|minutes?|secs?))", False),
    ("BK2", "navigate_back", r"return(?: back)?(?: to\b|" + _CUOI + ")", False),
    ("BK4", "navigate_back", r"back(?: to\b.*)?" + _CUOI, True),
    ("HM1", "navigate_home", r"(?:go|navigate|head|move|exit|get)(?: directly)? to " + _THE + _HOME + r"\b(?!.*" + _TRONG_APP + r")(?! (?:tab|icon|button|option|menu|section)\b)", False),
    ("HM2", "navigate_home", r"(?:press|use|hit) " + _THE + r"(?:system |device |phone |android )home (?:button|key)\b", False),
    ("SC1", "scroll", r"(?:scroll|swipe|flick|fling)\b", False),
    ("SC2", "scroll", r"(?:drag|slide)\b", True),
    ("OA1", "open_app", r"(?:open|launch|start|run)(?: up)? (?!.*" + _TRONG_APP + r")(?:.+ )?" + _APP + r"(?:" + _CUOI + r"|[,.]? (?:on|in|from|to|for|by|and|then|with|at|using)\b)", False),
    ("OA2", "open_app", r"(?:go to|switch to|visit) (?!.*" + _TRONG_APP + r")(?:.+ )" + _APP + _CUOI, True),
    ("CL1", "click", r"(?:double[- ]?)?(?:click|tap|press|touch|hit)\w{0,2}\b", False),
    ("CL2", "click", r"(?:select|choose|pick|tick|untick|uncheck|toggle|enable|disable|activate|deactivate)\b", False),
    ("CL3", "click", r"(?:turn|switch) (?:on|off)\b|(?:turn|switch) .{1,60}\b(?:on|off)" + _CUOI, False),
    ("IN1", "input_text", r"(?:type|enter|input|write|key in|fill|paste|insert)\b", False),
    ("IN2", "input_text", r"search\b(?! (?:icon|button|bar|box|field|tab)\b)", False),
    ("IN3", "input_text", r"(?:add|put|give|set) (?:the |a |an )?(?:name|title|text|caption|description)\b", True),
    # Lệnh theo mục đích, không nói thẳng thao tác: trên giao diện là một cú chạm vào đối tượng. Luôn gắn cờ mơ hồ.
    ("GM1", "click", r"(?:go|navigate|move|head|proceed|switch) to\b", True),
    ("GM2", "click", r"(?:open|launch|start|run|view|visit|play|pause|resume|stop|close|cancel|dismiss|skip|submit|confirm|"
                     r"apply|accept|agree|allow|deny|continue|save|share|send|delete|remove|add|book|buy|download|upload|"
                     r"install|follow|like|bookmark|check|mark|show|hide|expand|collapse|set|change|increase|decrease|"
                     r"adjust|sort|filter|refresh|sign (?:in|up|out)|log ?(?:in|out)|create|edit|copy|clear|explore)\b", True),
]
QUY_TAC = [(q, m, re.compile(p), h) for q, m, p, h in QUY_TAC]

# Lời dẫn đứng trước mệnh lệnh
_DAN = re.compile(r"^(?:(?:please|kindly|now|then|next|first|firstly|finally|again|after that|and)[, ]+|"
                  r"(?:you|the user|users?) (?:should|can|could|need to|needs to|must|have to|has to|may) |step \d+ ?[:.-] ?|[\"'\-*.:]+ ?)+")
_TRANG_NGU = re.compile(r"^(?:to|at|in|on|from|under|after|if|when|once|before|for|with|using|inside|near)\b")
_DT_RO = (r"(?:long[- ]?press|press and hold|click|tap|press|select|choose|type|enter|input|scroll|swipe|wait|"
          r"search for|go back|return to|open|launch)")
_SAU_TRANG_NGU = re.compile(r"\b(" + _DT_RO + r")\b")
_NHIEU = re.compile(r"(?:, ?(?:and |then |and then )?|; ?|\. ?(?:then,? |and )?| and then | then | and )(?=" + _DT_RO + r"\b)")
_HOAC = re.compile(r" or (?=" + _DT_RO + r"\b)")
_TRICH = re.compile(r'"[^"]*"')

# Chạm nút Back trên giao diện
_BACK_UI = re.compile(r"\bback[- ]?(?:arrow|button|icon|key|option|sign|symbol|navigation)\b"
                      r"|\barrow\b.*\b(?:to go back|go back|top[- ]left|upper[- ]left|left top)\b"
                      r"|\bleft[- ](?:pointing[- ])?arrow\b.*\b(?:top|upper)\b"
                      r"|^\S+ (?:on )?(?:the )?\"?back\"?(?: (?:at|in|on|from|of|to)\b.*)?" + _CUOI)

_CAN_DON = re.compile(r"\bbackspace\b|\bback space\b")


def _mot_menh_lenh(s):
    for q, m, p, h in QUY_TAC:
        if p.match(s):
            return m, q, h
    return UNKNOWN, "UK2", False


def phan_loai(cau):
    s = chuan_hoa(cau)
    if not re.search(r"[a-z0-9]", s):
        return {"ma": UNKNOWN, "quy_tac": "UK0", "co": []}
    s = _DAN.sub("", s)
    co = []
    if _TRANG_NGU.match(s):                      # "At the top right, click on X" · "To view X, tap Y"
        che = _TRICH.sub(lambda m: "_" * len(m.group()), s)
        x = _SAU_TRANG_NGU.search(che)
        if not x:
            return {"ma": UNKNOWN, "quy_tac": "UK1", "co": co}
        s = s[x.start():]
    ma, q, mo_ho = _mot_menh_lenh(s)
    if mo_ho:
        co.append("mo_ho")
    che = _TRICH.sub(lambda m: "_" * len(m.group()), s)
    if ma != UNKNOWN:
        y = _HOAC.search(che)
        if y:
            co.append("multi")
            if _mot_menh_lenh(s[y.end():])[0] != ma:   # hai thao tác thay thế nhau, không biết cái nào được yêu cầu
                return {"ma": UNKNOWN, "quy_tac": "UK3", "co": co}
        elif _NHIEU.search(che):
            co.append("multi")
        if ma == "click" and _BACK_UI.search(che) and not _CAN_DON.search(che):
            co.append("back_ui")
        if ma == "navigate_back" and re.search(r"\b" + _HOME, s) and not re.search(_TRONG_APP, s) and "mo_ho" not in co:
            co.append("mo_ho")                   # "Go back to the home screen": Back hay Home đều đọc được
    return {"ma": ma, "quy_tac": q, "co": co}


# ---------------------------------------------------------------- trạng thái bật/tắt
_BAT = re.compile(r"\b(?:turn|switch|toggle) on\b|\b(?:enable|activate)\b|\b(?:turn|switch|toggle|set) [^,.]{1,60} on" + _CUOI
                  + r"|^(?:click|tap|press|select|choose)(?: on)? (?:the )?on(?: (?:button|option|toggle|switch))?" + _CUOI)
_TAT = re.compile(r"\b(?:turn|switch|toggle) off\b|\b(?:disable|deactivate)\b|\b(?:turn|switch|toggle|set) [^,.]{1,60} off" + _CUOI
                  + r"|^(?:click|tap|press|select|choose)(?: on)? (?:the )?off(?: (?:button|option|toggle|switch))?" + _CUOI)


def trang_thai(cau):
    s = chuan_hoa(cau)
    b, t = bool(_BAT.search(s)), bool(_TAT.search(s))
    return "bat" if b and not t else "tat" if t and not b else None


def trai_trang_thai(a, b):
    x, y = trang_thai(a), trang_thai(b)
    return x is not None and y is not None and x != y


# ---------------------------------------------------------------- selftest
TOI_THIEU = [  # bảng "Selftest tối thiểu" của ACTION
    ("Go back.", "navigate_back", ()), ("Return to the previous screen.", "navigate_back", ()),
    ("Tap the back arrow.", "click", ("back_ui",)), ("Click on Back.", "click", ("back_ui",)),
    ("Tap Background.", "click", ()), ("Tap the pause button.", "click", ()),
    ("Press and hold the playlist.", "long_press", ()), ("Long press the playlist.", "long_press", ()),
    ("Scroll down.", "scroll", ()), ("Type 100 in the field.", "input_text", ()),
    ("Open the Zoom app.", "open_app", ()), ("Tap the Zoom icon.", "click", ()),
    ("Wait for the screen to load.", "wait", ()), ("Go to the home screen.", "navigate_home", ()),
    ("Tap Search, then type Paris.", "click", ("multi",)),
    ("", UNKNOWN, ()), ("   \n", UNKNOWN, ()), ("xyz ???", UNKNOWN, ()),
]
THEM = [  # ví dụ tự dựng
    ("Go Back to the previous page to search for the message.", "navigate_back", ()),
    ("Go back to the home screen of the app.", "navigate_back", ()),
    ("Go back to the home screen.", "navigate_back", ("mo_ho",)),
    ("Get back to the previous page", "navigate_back", ()),
    ("Press the system back button", "navigate_back", ()),
    ("Click on the back button at the top left", "click", ("back_ui",)),
    ("Click on the arrow at the top left corner", "click", ("back_ui",)),
    ("Tap the back icon to go back to the list", "click", ("back_ui",)),
    ("Click on the backspace key", "click", ()),
    ("Click on Back in Black", "click", ("back_ui",)),          # tên bài hát: giới hạn đã biết của cờ, mã vẫn là click
    ("Click on the type filter", "click", ()), ("Click on the Scroll option", "click", ()),
    ("Click on wait list", "click", ()), ("Click on the search bar", "click", ()),
    ("Click on Zoom to open the app", "click", ()),
    ("Click on Save and Continue", "click", ()),
    ("Click on the search bar and type Paris", "click", ("multi",)),
    ("Swipe up and click on the first item", "scroll", ("multi",)),
    ("Scroll down to select the size", "scroll", ()),
    ("Scroll down or click on the arrow", UNKNOWN, ("multi",)),
    ("Swipe left or scroll right", "scroll", ("multi",)),
    ('Type "tap the button, then scroll" in the box', "input_text", ()),
    ("Enter Pete's Kitchen in the search bar.", "input_text", ()),
    ("Search for hotels in Paris.", "input_text", ()),
    ("Please tap on the OK button", "click", ()),
    ("At the top right of the screen, click on Submit.", "click", ()),
    ("to view the cart list click the bucket icon at the bottom", "click", ()),
    ("In the search box, type shoes", "input_text", ()),
    ("On the left side", UNKNOWN, ()),
    ("Open the settings of the app", "click", ("mo_ho",)),
    ("Open Weather&Radar app", "open_app", ()), ("Launch the Calm application on the phone", "open_app", ()),
    ("Open the first email", "click", ("mo_ho",)), ("Go to the Home icon", "click", ("mo_ho",)),
    ("Go to the home screen of the app", "click", ("mo_ho",)),
    ("Turn on Wi-Fi", "click", ()), ("Turn the Wi-Fi off", "click", ()),
    ("Tarmak shoes, and comfortable.", UNKNOWN, ()), ("The page is loading", UNKNOWN, ()),
]
TT = [("Click on Off.", "Click on Off.", False), ("Turn on Wi-Fi.", "Turn off Wi-Fi.", True),
      ("Click on the menu", "Turn off Wi-Fi", False), ("Click on Off", "Click on On", True),
      ("Enable notifications", "Click on disable notifications", True), ("Turn the Wi-Fi on", "Turn on the Wi-Fi", False),
      ("Click on Wi-Fi on the left", "Turn off Wi-Fi", False)]


def selftest():
    dong, sai = [], 0
    for nhom, bo in (("tối thiểu", TOI_THIEU), ("thêm", THEM)):
        for c, m, f in bo:
            k = phan_loai(c)
            dung = k["ma"] == m and set(k["co"]) == set(f)
            sai += not dung
            if not dung or nhom == "tối thiểu":
                dong.append(f"{'PASS' if dung else 'FAIL'} {c!r} -> {k['ma']} {k['quy_tac']} {k['co']}" + ("" if dung else f" (cần {m} {list(f)})"))
    for a, b, w in TT:
        d = trai_trang_thai(a, b)
        sai += d != w
        dong.append(f"{'PASS' if d == w else 'FAIL'} trạng thái {a!r} so {b!r} -> {'xung đột' if d else 'không xung đột'}")
    # Hàm dự đoán chỉ nhận đúng một đối số; đổi tên nhánh, nhãn log, câu chuẩn trong hàng không đổi dự đoán.
    d = list(inspect.signature(phan_loai).parameters) == ["cau"]
    for c, _, _ in TOI_THIEU + THEM:
        kq = {str(phan_loai({"pred": c, "nhanh": n, "action_type": a, "gold": g}["pred"]))
              for n in ("sftcont", "AR+B") for a in MA for g in ("Go back", "Click on OK")}
        d &= len(kq) == 1
    sai += not d
    dong.append(f"{'PASS' if d else 'FAIL'} bất biến theo tên nhánh, nhãn log, câu chuẩn")
    dong.append(f"{VERSION}: {len(TOI_THIEU) + len(THEM) + len(TT) + 1 - sai}/{len(TOI_THIEU) + len(THEM) + len(TT) + 1} phép thử qua"
                f" (tối thiểu {len(TOI_THIEU)}, thêm {len(THEM)}, trạng thái {len(TT)}, bất biến 1)")
    return sai == 0, dong


def ma_bam():
    return hashlib.sha256(open(__file__, "rb").read()).hexdigest()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--selftest", action="store_true"); ap.parse_args()
    ok, L = selftest()
    print("\n".join(L)); print("sha256", ma_bam())
    raise SystemExit(0 if ok else 1)
