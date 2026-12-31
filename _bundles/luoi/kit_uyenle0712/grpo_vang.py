"""GV (13/12/2026): GRPO + SPICE có CÂU CHUẨN trong nhóm, theo LUFFY (NeurIPS 2025) / CHORD (ICLR 2026).
Luật + thiết kế: report/ACTION_GV_GRPO_CAU_VANG_13_12_2026.md. Không sửa grpo_luoi.py (các lượt đã chạy vẫn tái lập).

Đúng một thay đổi so với ck500: mỗi câu nhắc vẫn lấy mẫu G = 8 câu, rồi câu THỨ 8 (chỉ số G−1) bị thay bằng câu chuẩn
(token của câu chuẩn + <|im_end|>) trước khi giải mã, chấm thưởng, tính lợi thế nhóm, KL và gradient. Sinh đủ 8 rồi mới thay để
chuỗi ngẫu nhiên của 7 câu đầu không đổi so với lượt thường cùng hạt.
  thưởng  câu chuẩn = 1,0 theo định nghĩa (câu chuẩn là câu đúng). SPICE(chuẩn, chuẩn) = 0 ở câu không có bộ ba ngữ nghĩa
          ("Swipe up", "go back"), nên không lấy SPICE của chính nó. Câu tự sinh: SPICE − 0,02·phạt dài như ck500.
  lợi thế TRL scale_rewards="group" trên cả 8 (không đổi).
  mất mát num_iterations = 1 ⇒ tỉ số π/π_cũ = 1 lúc tính gradient ⇒ gradient câu chuẩn = A·∇log π(chuẩn); không cần trọng số
          quan trọng hay hàm định hình như LUFFY, phép cắt không kích hoạt.

  python grpo_vang.py --selftest-algo                        # CPU, không mạng: phép thay câu + thưởng
  python grpo_vang.py --selftest-cpu --out D                 # CPU, cần mạng: 3 bước trên mô hình tí hon
  python grpo_vang.py --train --algo grpo_vang --reward spice --bundle B --merged M --out O --resume auto
"""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grpo_luoi as GL                                    # noqa: E402

TEN = "grpo_vang"
_lam, _lop = GL.lam_thuong, GL.lop_trainer
IN_NHOM = 4                                               # in chi tiết mấy nhóm đầu để kiểm tận mắt


# ============================ phép thay (thuần, kiểm không cần mạng) ============================
def vi_tri_vang(n, G):
    assert n % G == 0, (n, G)
    return list(range(G - 1, n, G))


def thay_vang(completion_ids, golds, G, ma_hoa):
    """completion_ids: danh sách token (nhóm G câu liền nhau). Trả bản mới, câu thứ G của mỗi nhóm là câu chuẩn."""
    assert len(completion_ids) == len(golds)
    out = [list(x) for x in completion_ids]
    for i in vi_tri_vang(len(out), G):
        out[i] = ma_hoa(golds[i])
    return out


def thuong_vang(r, sents, golds, G):
    """Đặt thưởng câu chuẩn = 1,0; kiểm câu ở vị trí đó đúng là câu chuẩn."""
    r = list(r)
    for i in vi_tri_vang(len(r), G):
        assert sents[i].strip() == golds[i].strip(), f"⛔ vị trí câu chuẩn {i} lại là {sents[i]!r} ≠ {golds[i]!r}"
        r[i] = 1.0
    return r


# ============================ thưởng ============================
def lam_thuong(name):
    base = _lam(name)

    def thuong(completions, gold, **kw):
        out = base(completions, gold, **kw)
        sents = [GL.GS._text(c) for c in completions]
        out = thuong_vang(out, sents, list(gold), GL.GS.MODE["G"])
        GL.LAST["r"], GL.LAST["sents"] = list(out), sents
        return out
    thuong.__name__ = f"r_{name}_vang"
    return thuong


# ============================ lớp trainer ============================
def lop_trainer():
    import torch
    B = _lop()

    class VangTrainer(B):
        _vang = None
        _da_in = 0

        def _ma_hoa(self, s):
            tk = getattr(self.processing_class, "tokenizer", self.processing_class)
            ids = tk(s, add_special_tokens=False)["input_ids"] + [self.eos_token_id]
            assert tk.decode(ids, skip_special_tokens=True).strip() == s.strip(), f"⛔ mã hoá câu chuẩn không khứ hồi: {s!r}"
            return ids

        def _generate_single_turn(self, prompt_ids, images, multimodal_fields):
            ids, logprobs, extra = super()._generate_single_turn(prompt_ids, images, multimodal_fields)
            if self._vang is None:
                return ids, logprobs, extra
            assert logprobs is None, "⛔ chỉ hỗ trợ sinh bằng transformers"
            return thay_vang(ids, self._vang, self.num_generations, self._ma_hoa), logprobs, extra

        def _generate_and_score_completions(self, inputs):
            G = self.num_generations
            keys = [x["key"] for x in inputs]
            assert len(keys) % G == 0 and all(len(set(keys[i:i + G])) == 1 for i in range(0, len(keys), G)), \
                "⛔ các câu cùng nhóm không cùng câu nhắc"
            assert self.model.training, "⛔ GV chỉ dùng lúc train"
            golds = [x["gold"].strip() for x in inputs]
            assert all(golds), "⛔ câu chuẩn rỗng"
            self._vang = golds
            try:
                out = super()._generate_and_score_completions(inputs)
            finally:
                self._vang = None
            A = out["advantages"].detach().float().cpu().view(-1, G)
            r = torch.tensor(GL.LAST["r"], dtype=torch.float32).view(-1, G)
            S = GL.LAST["sents"]
            mt = self._metrics["train"]
            mt["vang/adv_chuan"].append(float(A[:, G - 1].mean()))
            mt["vang/adv_duong_tu_sinh"].append(float(A[:, :G - 1].clamp(min=0).sum(1).mean()))
            mt["vang/thuong_tu_sinh"].append(float(r[:, :G - 1].mean()))
            mt["vang/so_cau_trung_chuan"].append(float(sum(S[i].strip() == golds[i] for i in range(len(S)) if i % G != G - 1))
                                                / max(len(keys) // G, 1))
            mt["vang/nhom_hoa"].append(float((A.abs().max(1).values < 1e-6).float().mean()))
            for j in range(A.shape[0]):
                if self._da_in >= IN_NHOM:
                    break
                self._da_in += 1
                print(f"[vang] nhóm {self._da_in} · {keys[j * G]} · chuẩn {golds[j * G]!r}", flush=True)
                for k in range(G):
                    print(f"    {'★' if k == G - 1 else ' '} r {r[j, k]:+.3f} · A {A[j, k]:+.3f} · {S[j * G + k].strip()[:90]!r}", flush=True)
            return out

    return VangTrainer


# ============================ tự kiểm ============================
def selftest_algo(_):
    G, golds = 4, ["a b", "a b", "a b", "a b", "go back", "go back", "go back", "go back"]
    enc = lambda s: [ord(c) for c in s] + [0]
    cu = [[1, 2], [3], [4, 5, 6], [7], [8], [9], [10], [11]]
    moi = thay_vang(cu, golds, G, enc)
    assert moi[3] == enc("a b") and moi[7] == enc("go back"), moi
    assert [moi[i] for i in (0, 1, 2, 4, 5, 6)] == [cu[i] for i in (0, 1, 2, 4, 5, 6)] and cu[3] == [7], "⛔ đổi nhầm câu tự sinh"
    s = ["x", "y", "z", "a b", "x", "y", "z", "go back "]
    r = thuong_vang([0.1, 0.2, 0.3, 0.9, 0.0, 0.0, 0.0, 0.0], s, golds, G)
    assert r == [0.1, 0.2, 0.3, 1.0, 0.0, 0.0, 0.0, 1.0], r
    try:
        thuong_vang([0.0] * 4, ["x", "y", "z", "w"], golds[:4], G)
        raise SystemExit("⛔ không bắt được câu sai vị trí")
    except AssertionError:
        pass
    A, _ = GL.loi_the("grpo", [0.0] * 7 + [1.0], 8)       # 7 câu sụp về cùng điểm ⇒ A(chuẩn) = 7√8/8 = 2,4749
    assert abs(float(A[7]) - 2.4742) < 2e-3 and abs(float(A[0]) + 0.3535) < 1e-3, A
    print("✅ selftest GV ĐẠT: thay đúng câu thứ G, thưởng chuẩn = 1, A(chuẩn) khi nhóm sụp = 2,474")


def selftest_cpu(a):
    """3 bước trên Qwen2 tí hon: mỗi nhóm đúng một câu chuẩn, thưởng 1,0, A(chuẩn) > 0, log π(chuẩn) tăng sau train."""
    import re, json, math, shutil, torch, transformers, trl, peft
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import LoraConfig, get_peft_model
    from trl import GRPOConfig
    from datasets import Dataset
    print(f"trl {trl.__version__} · transformers {transformers.__version__} · peft {peft.__version__} · torch {torch.__version__}",
          flush=True)
    Mten = "trl-internal-testing/tiny-Qwen2ForCausalLM-2.5"
    golds = ["Click on the search bar", "Open the Clock app", "Swipe up", "Go back"]
    rows = [dict(key=f"k{i}", prompt=[{"role": "user", "content": f"Describe step {i}"}], gold=golds[i % 4],
                 action_type="") for i in range(16)]
    W = re.compile(r"[a-z0-9]+")

    def r_gia(completions, gold, **kw):                   # F1 từ đơn thay cho SPICE (không cần Java)
        out = []
        for c, g in zip(completions, gold):
            x, y = set(W.findall(GL.GS._text(c).lower())), set(W.findall(g.lower()))
            k = len(x & y)
            out.append(0.0 if not k else 2 * k / (len(x) + len(y)))
        GL.LAST["r"] = list(out)
        return out

    G = 4
    GL.GS.MODE.update(G=G)
    transformers.set_seed(101)
    out = a.out or "/tmp/gv_cpu"
    shutil.rmtree(out, ignore_errors=True)
    tk = AutoTokenizer.from_pretrained(Mten)
    tk.padding_side = "left"
    m = AutoModelForCausalLM.from_pretrained(Mten, dtype=torch.float32)
    m = get_peft_model(m, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.0, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM"))
    args = GRPOConfig(output_dir=out, seed=101, num_generations=G, per_device_train_batch_size=4, gradient_accumulation_steps=2,
                      max_completion_length=12, temperature=1.0, top_p=1.0, top_k=0, beta=0.04, learning_rate=1e-2, max_steps=3,
                      logging_steps=1, save_steps=10 ** 6, report_to="none", remove_unused_columns=False, use_cpu=True, bf16=False,
                      fp16=False, lr_scheduler_type="constant", disable_tqdm=True, mask_truncated_completions=True,
                      scale_rewards="group", loss_type="dapo", num_iterations=1)

    def thuong(completions, gold, **kw):
        r_gia(completions, gold)
        sents = [GL.GS._text(c) for c in completions]
        GL.LAST["r"], GL.LAST["sents"] = thuong_vang(GL.LAST["r"], sents, list(gold), G), sents
        return list(GL.LAST["r"])
    T = lop_trainer()
    tr = T(model=m, reward_funcs=[thuong], args=args, train_dataset=Dataset.from_list(rows), processing_class=tk)
    tr.algo = "grpo"

    def lp_chuan():
        tr.model.eval()
        s = 0.0
        with torch.no_grad():
            for r in rows[:4]:
                p = tk.apply_chat_template(r["prompt"], add_generation_prompt=True, tokenize=False)
                x = tk(p, add_special_tokens=False)["input_ids"]
                y = tk(r["gold"], add_special_tokens=False)["input_ids"] + [tk.eos_token_id]
                ids = torch.tensor([x + y])
                lg = tr.model(ids).logits[0, len(x) - 1:-1].log_softmax(-1)
                s += float(lg.gather(1, torch.tensor(y)[:, None]).sum())
        tr.model.train()
        return s
    truoc = lp_chuan()
    tr.train()
    sau = lp_chuan()
    H = tr.state.log_history
    loss = [h["loss"] for h in H if "loss" in h]
    adv = [h["vang/adv_chuan"] for h in H if "vang/adv_chuan" in h]
    ok = len(loss) >= 3 and all(math.isfinite(x) for x in loss) and adv and min(adv) > 0 and sau > truoc
    kq = dict(dat=bool(ok), loss=[round(x, 5) for x in loss], adv_chuan=[round(x, 4) for x in adv],
              logp_chuan=[round(truoc, 3), round(sau, 3)],
              log={k: [round(h[k], 4) for h in H if k in h] for k in ("vang/adv_duong_tu_sinh", "vang/thuong_tu_sinh", "vang/nhom_hoa", "kl")})
    print(json.dumps(kq, ensure_ascii=False), flush=True)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        json.dump(kq, open(os.path.join(a.out, "selftest_gv.json"), "w"), ensure_ascii=False, indent=1)
    assert ok, "⛔ selftest GV không đạt"
    print("✅ selftest CPU GV ĐẠT", flush=True)


# ============================ chạy ============================
def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--algo", default=TEN)
    ap.add_argument("--reward", default="spice")
    ap.add_argument("--selftest-cpu", action="store_true")
    ap.add_argument("--out", default="")
    a, rest = ap.parse_known_args()
    if "--selftest-algo" in rest:
        return selftest_algo(a)
    if a.selftest_cpu:
        return selftest_cpu(a)
    assert a.algo == TEN and a.reward == "spice", f"GV chỉ chạy {TEN} + spice, nhận {a.algo} + {a.reward}"
    GL.lam_thuong, GL.lop_trainer = lam_thuong, lop_trainer
    print("[vang] mỗi nhóm G câu: câu thứ G thay bằng câu chuẩn, thưởng 1,0; phần còn lại y như ck500 (algo grpo, thưởng spice)", flush=True)
    sys.argv = [sys.argv[0]] + rest + ["--algo", "grpo", "--reward", "spice"] + (["--out", a.out] if a.out else [])
    GL.main()


if __name__ == "__main__":
    main()
