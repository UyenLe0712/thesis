# -*- coding: utf-8 -*-
"""region_word_v1 (RW1) · CLI. Không đối số thì in trợ giúp. Lệnh `audit` không cần PyTorch."""
import argparse, json, os, sys
from collections import Counter
from pathlib import Path

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rw1_data as D


def cmd_audit(a):
    out = D.outside(a.out, a.repo)
    d = D.load_all(a.repo)
    tm, st = D.load_terms(a.terms)
    rows, early = D.audit(d, tm, st)
    for r in rows:
        print(f"{r[3]:<18} {r[0]}: kỳ vọng {r[1]} · thực {r[2]}")
    fo = D.folds(d["T"])
    f = lambda ks: [sum(fo[d["T"][k]["package"]] == i for k in ks) for i in range(5)]
    print("fold (bước / chạm / package):", f(d["T"]), f(d["K"]), [sum(v == i for v in fo.values()) for i in range(5)])
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(dict(bang=rows, terms=st, hash=d["hs"], fold=fo), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    te = Counter(r[3] for r in rows)
    print("TỔNG:", dict(te))
    return 1 if te["FAIL"] else 0


def cmd_tok(a):
    """Tokenizer thật, không trọng số. Câu lấy từ tệp đã lưu rồi mã hoá lại ⇒ KHÔNG phải ID greedy thật."""
    out = D.outside(a.out, a.repo)
    if not (a.processor and (Path(a.processor) / "tokenizer.json").exists()):
        print("BLOCKED_TOKENIZER")
        return 2
    sys.path.insert(0, str(Path(a.repo) / "harness"))
    from build_branch_data import SYS, prompt_body
    from transformers import AutoProcessor
    from rw1_window import is_open, reject
    from rw1_probe import pair_token, sha, view
    proc = AutoProcessor.from_pretrained(a.processor, local_files_only=True)
    tok = proc.tokenizer
    enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
    dec = lambda i: tok.decode(list(i), skip_special_tokens=False, clean_up_tokenization_spaces=False)
    eos, spe = {tok.eos_token_id, 151643}, set(tok.all_special_ids) | set(tok.get_added_vocab().values())
    one = lambda s: (enc(s)[0] if len(enc(s)) == 1 else None)
    # ca đơn lẻ
    ca = []

    def c(ten, pre, tok_s, want):
        p, v = enc(pre), tok_s if isinstance(tok_s, int) else one(tok_s)
        got = "không phải 1 token" if v is None else reject(dec(p), dec(p + [v]), v, spe, eos)
        ca.append((ten, want, got, got == want))
    c("' the' mở từ 3", "Click on", " the", None)
    c("nối vào từ 2", "Click on", "ion", "đổi hai từ đầu")
    c("subword nối từ 3", "Click on Sec", "urity", None)
    c("từ 5", "Click on the Search", " bar", "chạm từ 5")
    c("dấu câu", "Click on the", ".", "không chữ/số")
    c("dấu cách", "Click on the", " ", "không chữ/số")
    c("EOS", "Click on the", tok.eos_token_id, "eos")
    c("token đặc biệt", "Click on the", tok.convert_tokens_to_ids("<|vision_start|>"), "đặc biệt")
    gear = enc(" ⚙")
    c("byte dở", "Click on the", gear[0] if len(gear) > 1 else enc("🛠")[0], "byte")
    for x in ca:
        print("PASS" if x[3] else "FAIL", *x[:3])
    d = D.load_all(a.repo)
    tm, st = D.load_terms(a.terms)
    _, early = D.audit(d, tm, st)
    chat = lambda r: proc.apply_chat_template([{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "image"}, {"type": "text",
           "text": "\n" + prompt_body(dict(goal=r["goal"], history=r["history"]), None)}]}], tokenize=False, add_generation_prompt=True)
    n = Counter()
    ly = Counter()
    for k, r in d["T"].items():
        s, p = d["M"][k]["greedy"], chat(r)
        b, x = enc(p), enc(p + s)
        n["bước"] += 1
        n["prompt là tiền tố ID"] += x[:len(b)] == b
        x = x[len(b):]
        n["giải mã lại đúng câu"] += dec(x) == s
        mo = nhan = False
        for t in range(len(x) + 1):
            pre = dec(x[:t])
            if not is_open(pre)[0]:
                continue
            mo = True
            v = x[t] if t < len(x) else tok.eos_token_id
            why = reject(pre, dec(x[:t] + [v]), v, spe, eos)
            ly[why or "nhận"] += 1
            nhan |= why is None
        n["có vị trí mở cửa sổ"] += mo
        n["có token kế tiếp được nhận"] += nhan
        n["từ 3–4 gồm nhiều token"] += (lambda w: any(len(enc(" " + q)) > 1 for q in w))(D.words(s)[2:4])
    print("câu greedy đã lưu, mã hoá lại:", dict(n))
    print("token kế tiếp tại vị trí mở:", dict(ly))
    cap = None
    if early is None:
        print("cặp G/D: CHƯA ĐO (BLOCKED_TERMS)")
    else:
        ct, tk, bo = 0, {}, Counter()
        for k in sorted(early):
            p, why = D.pair_text(d["T"][k], d["E"][k], tm)
            if not p:
                bo["chữ: " + why] += 1
                continue
            ct += 1
            q, why = pair_token(enc, dec, chat(d["T"][k]), p, spe, eos)
            if q:
                tk[k] = q
            else:
                bo["token: " + why] += 1
        fo = D.folds(d["T"])
        cap = dict(terms=st, nhan_som=len(early), pair_text=ct, pair_token=len(tk), pair_grid="PENDING_GRID", package=len({d["T"][k]["package"] for k in tk}),
                   fold=[sum(fo[d["T"][k]["package"]] == i for k in tk) for i in range(5)], loai=dict(bo))
        print("cặp G/D:", cap)
    out.mkdir(parents=True, exist_ok=True)
    (out / "tokens.json").write_text(json.dumps(dict(ca=ca, dem=n, ly_do=ly, cap=cap, tokenizer=sha(Path(a.processor) / "tokenizer.json")),
                                                ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if all(x[3] for x in ca) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sp = ap.add_subparsers(dest="cmd")
    p = sp.add_parser("selftest"); p.add_argument("--device", default="cpu", choices=["cpu"]); p.add_argument("--tiny"); p.add_argument("--repo")
    p = sp.add_parser("audit"); p.add_argument("--repo", required=True); p.add_argument("--out", required=True); p.add_argument("--terms")
    p = sp.add_parser("tokenizer-check"); p.add_argument("--repo", required=True); p.add_argument("--processor"); p.add_argument("--out", required=True); p.add_argument("--terms")
    p = sp.add_parser("probe")
    for x in ("--repo", "--data", "--processor", "--merged", "--adapter", "--terms"):
        p.add_argument(x)
    p.add_argument("--out", required=True); p.add_argument("--device", default="cpu"); p.add_argument("--limit", type=int, default=0)
    for x in ("--fixture", "--approved-probe", "--resume", "--small", "--greedy-only", "--ghi-hong"):
        p.add_argument(x, action="store_true")
    p = sp.add_parser("summarize"); p.add_argument("--trace", required=True); p.add_argument("--repo"); p.add_argument("--fixture", action="store_true"); p.add_argument("--terms")
    a = ap.parse_args()
    if not a.cmd:
        ap.print_help()
        return 0
    if a.cmd == "audit":
        return cmd_audit(a)
    if a.cmd == "tokenizer-check":
        return cmd_tok(a)
    if a.cmd == "selftest":
        from rw1_test import main as t
        return t(a)
    if a.cmd == "probe":
        if a.fixture:
            from rw1_fake import probe_fixture
            print(probe_fixture(a.out, a.resume))
        else:
            from rw1_probe import gpu_probe
            gpu_probe(a)
        return 0
    from rw1_sum import real_truth, show, summarize
    man = json.loads((Path(a.trace) / "manifest.json").read_text(encoding="utf-8"))
    if bool(man.get("fixture")) != a.fixture:
        raise D.Stop("LẪN fixture với trace thật")
    if a.fixture:
        from rw1_fake import fixture
        s = summarize(a.trace, fixture()[2])
    else:
        if not a.repo:
            raise D.Stop("thiếu --repo")
        s = summarize(a.trace, *real_truth(a.repo, a.terms))
    show(s)
    (Path(a.trace) / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
