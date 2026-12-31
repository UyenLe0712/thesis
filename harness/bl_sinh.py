# -*- coding: utf-8 -*-
"""Baseline bên ngoài (30/12/2026): cho mô hình GUI đã công bố viết câu thao tác kế tiếp trên đúng các bước ta chấm.

  aguvis : xlangai/Aguvis-7B-720P (Xu et al., ICML 2025). Câu nhắc gốc của kho xlang-ai/aguvis (constants.py, serve/cli.py). Mô hình tự sinh
           'Action: <low-level instruction>' trước khi gọi hàm; lấy đúng câu đó. Chế độ:
             self = 'self-plan' của kho gốc · plan = 'force-plan' (mồi 'Thought: ') · action = mồi thẳng 'Action: '
  owl    : mPLUG/GUI-Owl-7B (Mobile-Agent-v3, arXiv 2508.15144, preprint). Chế độ:
             exec     = câu nhắc Executor của Mobile-Agent-v3, bỏ các mục do tác nhân khác viết (Overall Plan, Subgoal, Progress); lấy mục Description
             cungnhac = đúng câu nhắc của Base/S1 (kèm OCR), như mốc Qwen2.5-VL-7B
Lịch sử là câu chuẩn các bước trước, như mọi nhánh. fp16, greedy, device_map auto (2×T4). Ghi dần, nối tiếp được.

  python bl_sinh.py --model aguvis --mode self --rows test.jsonl --tap-only --images IMG --out p.jsonl [--ocr ocr.jsonl] [--batch 4]
  python bl_sinh.py --selftest
"""
import argparse, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TAPT = ("click", "long_press")
REPO = {"aguvis": "xlangai/Aguvis-7B-720P", "owl": "mPLUG/GUI-Owl-7B"}
PIX = {"aguvis": dict(min_pixels=200704, max_pixels=937664),      # preprocessor_config.json của Aguvis-7B-720P
       "owl": dict(min_pixels=200704, max_pixels=1003520)}        # như Base/S1/Qwen2.5-VL-7B
MAX_NEW = {"self": 256, "plan": 256, "action": 96, "exec": 320, "cungnhac": 96}
MODES = {"aguvis": ("self", "plan", "action"), "owl": ("exec", "cungnhac")}


def _f(name, desc, props=None, req=None):
    d = {"name": name, "description": desc}
    if props:
        d["parameters"] = {"type": "object", "properties": props, "required": req}
    return d


def _num(d):
    return {"type": "number", "description": d}


def _arr(d):
    return {"type": "array", "items": {"type": "number"}, "description": d}


AG_FUNCS = [
    _f("mobile.swipe", "Swipe on the screen", {"from_coord": _arr("The starting coordinates of the swipe"),
                                               "to_coord": _arr("The ending coordinates of the swipe")}, ["from_coord", "to_coord"]),
    _f("mobile.home", "Press the home button"),
    _f("mobile.back", "Press the back button"),
    _f("mobile.wait", "wait for the change to happen", {"seconds": _num("The seconds to wait")}, ["seconds"]),
    _f("mobile.long_press", "Long press on the screen", {"x": _num("The x coordinate of the long press"),
                                                         "y": _num("The y coordinate of the long press")}, ["x", "y"]),
    _f("mobile.open_app", "Open an app on the device", {"app_name": {"type": "string", "description": "The name of the app to open"}}, ["app_name"]),
]
AG_SYS = ("You are a GUI agent. You are given a task and a screenshot of the screen. You need to perform a series of pyautogui actions to complete the task."
          "\n\nYou have access to the following functions:\n" + "".join(f"- {json.dumps(f)}\n" for f in AG_FUNCS))
AG_USER = ("Please generate the next move according to the ui screenshot, instruction and previous actions.\n\nInstruction: {goal}\n\n"
           "Previous actions:\n{prev}\n")
AG_MOI = {"self": "", "plan": "all\nThought: ", "action": "all\nAction: "}

OWL_ACT = [
    ("answer", "text", "Answer user's question. Usage example: {\"action\": \"answer\", \"text\": \"the content of your answer\"}"),
    ("click", "coordinate", "Click the point on the screen with specified (x, y) coordinates. Usage Example: {\"action\": \"click\", \"coordinate\": [x, y]}"),
    ("long_press", "coordinate", "Long press on the position (x, y) on the screen. Usage Example: {\"action\": \"long_press\", \"coordinate\": [x, y]}"),
    ("type", "text", "Type text into current activated input box or text field. If you have activated the input box, you can see the words "
                     "\"ADB Keyboard {on}\" at the bottom of the screen. If not, click the input box to confirm again. Please make sure the correct "
                     "input box has been activated before typing. Usage Example: {\"action\": \"type\", \"text\": \"the text you want to type\"}"),
    ("system_button", "button", "Press a system button, including back, home, and enter. Usage example: {\"action\": \"system_button\", \"button\": \"Home\"}"),
    ("swipe", "coordinate, coordinate2", "Scroll from the position with coordinate to the position with coordinate2. Please make sure the start and end "
                                         "points of your swipe are within the swipeable area and away from the keyboard (y1 < 1400). Usage Example: "
                                         "{\"action\": \"swipe\", \"coordinate\": [x1, y1], \"coordinate2\": [x2, y2]}"),
]


def owl_exec(goal, hist):
    p = ("You are an agent who can operate an Android phone on behalf of a user. Your goal is to decide the next action to perform based on the "
         "current state of the phone and the user's request.\n\n### User Request ###\n" + goal + "\n\n---\n"
         "Carefully examine all the information provided above and decide on the next action to perform. If you notice an unsolved error in the "
         "previous action, think as a human user and attempt to rectify them. You must choose your action from one of the atomic actions.\n\n"
         "#### Atomic Actions ####\nThe atomic action functions are listed in the format of `action(arguments): description` as follows:\n")
    p += "".join(f"- {n}({a}): {d}\n" for n, a, d in OWL_ACT)
    p += "\n### Latest Action History ###\n"
    if hist:
        p += "Recent actions you took previously and whether they were successful:\n"
        p += "".join(f"Description: {h} | Outcome: Successful\n" for h in hist[-5:]) + "\n"
    else:
        p += "No actions have been taken yet.\n\n"
    p += ("---\nIMPORTANT:\n1. Do NOT repeat previously failed actions multiple times. Try changing to another action.\n\n"
          "Provide your output in the following format, which contains three parts:\n"
          "### Thought ###\nProvide a detailed explanation of your rationale for the chosen action.\n\n### Action ###\n"
          "Choose only one action or shortcut from the options provided.\nYou must provide your decision using a valid JSON format specifying the "
          "`action` and the arguments of the action. For example, if you want to type some text, you should write "
          "{\"action\":\"type\", \"text\": \"the text you want to type\"}.\n\n### Description ###\n"
          "A brief description of the chosen action. Do not describe expected outcome.\n")
    return p


ANH = "<|vision_start|><|image_pad|><|vision_end|>"


def cau_nhac(model, mode, r, ocr):
    goal, hist = r["goal"].strip(), [h.strip() for h in (r.get("history") or [])]
    if model == "aguvis":
        prev = "\n".join(f"Step {i + 1}: {h}" for i, h in enumerate(hist)) or "None"
        return (f"<|im_start|>system\n{AG_SYS}<|im_end|>\n<|im_start|>user\n{ANH}{AG_USER.format(goal=goal, prev=prev)}<|im_end|>\n"
                f"<|im_start|>assistant<|recipient|>{AG_MOI[mode]}")
    if mode == "exec":
        return (f"<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n{owl_exec(goal, hist)}{ANH}<|im_end|>\n"
                f"<|im_start|>assistant\n")
    from build_branch_data import prompt_body, SYS
    body = prompt_body({"goal": r["goal"], "history": r.get("history") or []}, ocr.get(r["image"]))
    return f"<|im_start|>system\n{SYS}<|im_end|>\n<|im_start|>user\n{ANH}\n{body}<|im_end|>\n<|im_start|>assistant\n"


def lay_cau(model, mode, raw):
    """Câu hướng dẫn trong đầu ra thô; '' nếu mô hình không viết câu nào."""
    if model == "aguvis":
        s = re.split(r"<\|im_end\|>|<\|diff_marker\|>|<\|im_start\|>|<\|endoftext\|>", AG_MOI[mode] + raw)[0]
        m = re.search(r"(?:^|\n)[ \t]*Action:[ \t]*(.*)", s)
        return m.group(1).strip() if m else ""
    s = re.split(r"<\|im_end\|>|<\|endoftext\|>", raw)[0]
    if mode == "exec":
        if "### Description" not in s:
            return ""
        return " ".join(s.split("### Description")[-1].replace("###", "").split())
    return s.strip()


def selftest():
    r = {"goal": " Turn on alerts ", "history": ["Open the app", "Click Menu"], "image": "x"}
    a = cau_nhac("aguvis", "self", r, {})
    assert a.endswith("<|im_start|>assistant<|recipient|>") and "Step 1: Open the app\nStep 2: Click Menu\n" in a and a.count("<|image_pad|>") == 1
    assert "Previous actions:\nNone\n" in cau_nhac("aguvis", "self", {**r, "history": []}, {})
    assert cau_nhac("aguvis", "action", r, {}).endswith("<|recipient|>all\nAction: ")
    assert lay_cau("aguvis", "self", "all\nThought: x\nAction: Click on Menu\n<|im_end|>") == "Click on Menu"
    assert lay_cau("aguvis", "self", "all\nAction: Click on Menu\n<|im_end|>") == "Click on Menu"
    assert lay_cau("aguvis", "self", "os\npyautogui.click(x=0.1, y=0.2)<|diff_marker|>") == ""
    assert lay_cau("aguvis", "action", "Click on Menu\n<|im_end|>") == "Click on Menu"
    e = cau_nhac("owl", "exec", r, {})
    assert "Description: Click Menu | Outcome: Successful" in e and "{on}" in e and e.count("<|image_pad|>") == 1
    assert lay_cau("owl", "exec", "### Thought ###\na\n### Action ###\n{}\n### Description ###\nTap the\n menu.<|im_end|>") == "Tap the menu."
    assert lay_cau("owl", "exec", "### Thought ###\na") == ""
    assert "Chữ đọc được trên màn: OK" in cau_nhac("owl", "cungnhac", r, {"x": {"items": [{"text": "OK"}]}})
    print("✅ selftest bl_sinh ĐẠT", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--model", choices=REPO); ap.add_argument("--mode", choices=MAX_NEW)
    ap.add_argument("--rows"); ap.add_argument("--images"); ap.add_argument("--ocr"); ap.add_argument("--out")
    ap.add_argument("--tap-only", action="store_true"); ap.add_argument("--non-tap", action="store_true")
    ap.add_argument("--batch", type=int, default=4); ap.add_argument("--n", type=int, default=0)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    assert a.mode in MODES[a.model], (a.model, a.mode)
    import torch
    from PIL import Image
    from transformers import AutoProcessor, AutoModelForImageTextToText
    rows = [json.loads(l) for l in open(a.rows, encoding="utf-8")]
    la = lambda r: r["action"].get("action_type") in TAPT and "x" in r["action"]
    if a.tap_only:
        rows = [r for r in rows if la(r)]
    if a.non_tap:
        rows = [r for r in rows if not la(r)]
    if a.n:
        rows = rows[:a.n]
    ocr = {o["image"]: o for o in map(json.loads, open(a.ocr, encoding="utf-8"))} if a.ocr else {}
    assert a.mode != "cungnhac" or ocr, "cungnhac cần --ocr"
    anh = lambda r: os.path.join(a.images, os.path.basename(r["image"]))
    thieu = [r["image"] for r in rows if not os.path.exists(anh(r))]
    assert not thieu, f"⛔ thiếu {len(thieu)} ảnh, ví dụ {thieu[:3]}"
    done = {(d["episode_id"], d["step_id"]) for d in map(json.loads, open(a.out, encoding="utf-8"))} if os.path.exists(a.out) else set()
    con = [r for r in rows if (r["episode_id"], r["step_id"]) not in done]
    con.sort(key=lambda r: len(r.get("history") or []))          # gom bước có câu nhắc dài gần nhau
    print(f"[dữ liệu] {a.model}/{a.mode} · {len(rows)} bước · đã có {len(done)} · còn {len(con)}", flush=True)
    proc = AutoProcessor.from_pretrained(REPO[a.model], **PIX[a.model])
    proc.tokenizer.padding_side = "left"
    if proc.tokenizer.pad_token_id is None:
        proc.tokenizer.pad_token = "<|endoftext|>"
    model = AutoModelForImageTextToText.from_pretrained(REPO[a.model], dtype=torch.float16, device_map="auto").eval()
    eos = [proc.tokenizer.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>") + (("<|diff_marker|>",) if a.model == "aguvis" else ())]
    assert all(isinstance(e, int) and e > 0 for e in eos), eos
    print(f"[nạp] {REPO[a.model]} · {type(model).__name__} · eos {eos} · {PIX[a.model]} · thiết bị {sorted(set(map(str, model.hf_device_map.values())))}", flush=True)
    t0, moi = time.time(), 0
    with open(a.out, "a", encoding="utf-8") as fo:
        for i in range(0, len(con), a.batch):
            lo = con[i:i + a.batch]
            inp = proc(text=[cau_nhac(a.model, a.mode, r, ocr) for r in lo], images=[Image.open(anh(r)).convert("RGB") for r in lo],
                       padding=True, return_tensors="pt").to("cuda:0")
            inp["pixel_values"] = inp["pixel_values"].to(torch.float16)
            with torch.no_grad():
                g = model.generate(**inp, max_new_tokens=MAX_NEW[a.mode], do_sample=False, temperature=None, top_p=None, top_k=None,
                                   eos_token_id=eos, pad_token_id=proc.tokenizer.pad_token_id, use_cache=True)
            for r, o in zip(lo, proc.batch_decode(g[:, inp["input_ids"].shape[1]:], skip_special_tokens=False)):
                fo.write(json.dumps({"episode_id": r["episode_id"], "step_id": r["step_id"], "pred": lay_cau(a.model, a.mode, o),
                                     "raw": o.replace("<|endoftext|>", "")}, ensure_ascii=False) + "\n")
            fo.flush()
            moi += len(lo)
            if (i // a.batch) % 25 == 0:
                dt = time.time() - t0
                print(f"  {moi}/{len(con)} · {dt / moi:.2f} s/bước · còn ~{(len(con) - moi) * dt / moi / 60:.0f} phút · {o[:80]!r}", flush=True)
    P = [json.loads(l) for l in open(a.out, encoding="utf-8")]
    print(f"[xong] {len(P)} câu · không có câu {sum(not d['pred'] for d in P)} · {(time.time() - t0) / max(moi, 1):.2f} s/bước · "
          f"VRAM {[round(torch.cuda.max_memory_allocated(k) / 2**30, 1) for k in range(torch.cuda.device_count())]} GiB", flush=True)


if __name__ == "__main__":
    main()
