# -*- coding: utf-8 -*-
"""H2-A — soạn hướng dẫn từ chuỗi màn đã ghi lại (report/ACTION_H2A_SOAN_TU_CAP_MAN_13_12_2026.md).

Dùng lại nguyên h2_ghi_lai.py (không sửa tệp đó). Hai việc thêm:
  train : nhánh so sánh `mot` — cùng công thức, cùng cap.jsonl, cùng thứ tự mẫu, nhưng câu nhắc chỉ có MÀN TRƯỚC.
          RANK=0 WORLD=2 python h2a_man.py train --data DS --merged M --adapter-s1 A --out O --gio 6
  sinh  : viết câu cho các bước của tập kiểm có ảnh màn kế tiếp.
          python h2a_man.py sinh --che-do hai|mot|nham --loai cham|khong --adapter O/final ... --shard 0/2
  goi   : dựng gói ảnh (máy nhà, không GPU).
Không chế độ nào nhận câu lịch sử, câu chuẩn hay toạ độ chạm.
"""
import argparse, json, os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_ghi_lai as H  # noqa: E402

SYS1 = ("Bạn nhìn một ảnh màn hình điện thoại, chụp trước một thao tác, và viết MỘT câu ngắn bằng tiếng Anh "
        "nói đúng thao tác cần thực hiện trên màn đó.")
DUOI1 = "Ảnh là màn trước khi thao tác. Viết câu hướng dẫn của thao tác cần thực hiện trên ảnh này."
CHAM = ("click", "long_press")


def va_loss_vo_han():
    """Lượt h2a-mot 14/12 dừng ở bước 333 vì một mẫu cho loss không hữu hạn (fp16), trong khi h2_ghi_lai.train thoát hẳn ở ca đó.
    Vá trong bộ nhớ, không sửa tệp gốc: mẫu như vậy đóng góp gradient 0, mọi mẫu khác giữ nguyên; quá 20 mẫu trên một GPU thì vẫn dừng.
    H2A_THU_VO_HAN=1 coi mọi mẫu của bước đầu trên GPU 1 là vô hạn, để thử đúng nhánh mã này."""
    ma = open(H.__file__, encoding="utf-8").read()
    cu = """            if not torch.isfinite(l):
                raise SystemExit(f"⛔ loss không hữu hạn ở bước {step}")
"""
    moi = """            if not torch.isfinite(l) or (os.environ.get("H2A_THU_VO_HAN") == "1" and rank == 1 and step == b0):
                bo_mau = globals().setdefault("BO_MAU", [])
                r_ = rows[order[(step * moi + rank * a.moi_gpu + j) % len(rows)]]
                bo_mau.append((step, r_["episode_id"], r_["step_id"]))
                print(f"⚠️ [bỏ mẫu] bước {step} · rank {rank} · ep{r_['episode_id']} s{r_['step_id']} · loss {l.item()} · đã bỏ {len(bo_mau)}", flush=True)
                if len(bo_mau) > 20:
                    raise SystemExit("⛔ quá 20 mẫu có loss không hữu hạn")
                for p in params:
                    if p.grad is None:
                        p.grad = torch.zeros_like(p)
                del l
                continue
"""
    assert ma.count(cu) == 1, "⛔ h2_ghi_lai.py đã đổi, không vá được"
    exec(compile(ma.replace(cu, moi), H.__file__, "exec"), H.__dict__)


def vao_mot(proc, hai_anh, text, dich=None):
    """Như H.vao nhưng chỉ đưa màn trước vào câu nhắc; ảnh thứ hai bị bỏ."""
    assert text.endswith(H.DUOI), "⛔ phần chữ không kết thúc bằng dòng yêu cầu hai màn"
    text, anh = text[:-len(H.DUOI)] + DUOI1, [hai_anh[0]]
    msg = [{"role": "system", "content": SYS1},
           {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "\n" + text}]}]
    p = proc.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
    inp = proc(text=[p], images=anh, return_tensors="pt")
    assert inp["image_grid_thw"].shape[0] == 1, "⛔ nhánh một màn lại nhận nhiều ảnh"
    if dich is None:
        return inp, 0
    du = proc(text=[p + dich + "<|im_end|>"], images=anh, return_tensors="pt")
    a, b = inp["input_ids"][0].tolist(), du["input_ids"][0].tolist()
    assert b[:len(a)] == a, "⛔ token câu nhắc đổi khi nối câu đích"
    return du, len(b) - len(a)


def cap_test(recs):
    """Các bước có bản ghi bước kế tiếp, theo thứ tự tác vụ, bước."""
    T = {H.kh(r): r for r in H.rd(recs)}
    return T, [k for k in sorted(T) if (k[0], k[1] + 1) in T]


def la_cham(r):
    return r["action"].get("action_type") in CHAM and "x" in r["action"]


def man_nham(cap):
    """Màn sau lấy nhầm: màn kế tiếp của một bước thuộc tác vụ khác, hạt cố định, không phụ thuộc cách chia GPU."""
    rng, ra = random.Random(H.SEED), {}
    for k in cap:
        while True:
            q = cap[rng.randrange(len(cap))]
            if q[0] != k[0]:
                break
        ra[k] = (q[0], q[1] + 1)
    return ra


def goi(a):
    """Ảnh bước không chạm của tập kiểm (màn trước cỡ PX1, màn sau cỡ PX2); ảnh bước chạm đã có trong thesis-score."""
    from multiprocessing import Pool
    T, cap = cap_test(a.recs)
    os.makedirs(f"{a.out}/nontap", exist_ok=True)
    viec = []
    for k in cap:
        q = (k[0], k[1] + 1)
        if not la_cham(T[k]):
            viec.append((f"{a.anh}/{T[k]['image']}", f"{a.out}/nontap/ep{k[0]}_s{k[1]}_a.png", H.PX1))
        if not la_cham(T[q]):
            viec.append((f"{a.anh}/{T[q]['image']}", f"{a.out}/nontap/ep{q[0]}_s{q[1]}_b.png", H.PX2))
    t0, b = time.time(), 0
    with Pool(a.luong) as P:
        for i, z in enumerate(P.imap_unordered(H._thu, viec, 8)):
            b += z
            if (i + 1) % 500 == 0:
                print(f"  ảnh {i+1}/{len(viec)} · {b/2**30:.2f} GiB · {(time.time()-t0)/60:.1f} phút", flush=True)
    print(f"[gói] {len(cap)} cặp màn kiểm ({sum(la_cham(T[k]) for k in cap)} chạm) · {len(viec)} ảnh · {b/2**30:.2f} GiB", flush=True)


def sinh(a):
    from PIL import Image
    T, cap = cap_test(a.recs)
    ocr, nham = H.nap_ocr(a.ocr), man_nham(cap)
    viec = [k for k in cap if la_cham(T[k]) == (a.loai == "cham")]
    if a.lat:
        viec = sorted(random.Random(H.SEED).sample(viec, a.lat))
    i, n = map(int, a.shard.split("/"))
    ep = set(sorted({k[0] for k in viec})[i::n])
    viec = [k for k in viec if k[0] in ep]
    viec = viec[:a.n] if a.n else viec
    if a.che_do == "mot":
        H.vao = vao_mot

    def anh(k, vai):
        if la_cham(T[k]):
            p = os.path.join(a.anh, T[k]["image"])
        else:
            p = os.path.join(a.nontap, f"ep{k[0]}_s{k[1]}_{vai}.png")
        return H.co(Image.open(p).convert("RGB"), H.PX1 if vai == "a" else H.PX2)
    xong = H.noi_tiep(a.out)
    print(f"[dữ liệu] {a.recs} · chế độ {a.che_do} · loại {a.loai} · phần {a.shard} · {len(viec)} bước · đã có {len(xong)}", flush=True)
    proc, model, _ = H.nap(a.merged)
    model = H.gan(model, a.adapter)
    model.eval()
    fo, t0, m = open(a.out, "a", encoding="utf-8"), time.time(), 0
    for j, k in enumerate(viec):
        if k in xong:
            continue
        sau = nham[k] if a.che_do == "nham" else (k[0], k[1] + 1)
        A = anh(k, "a")
        B = A if a.che_do == "mot" else anh(sau, "b")
        inp, _ = H.vao(proc, [A, B], H.than(T[k]["goal"], ocr.get(T[k]["image"])))
        if m == 0:
            print(f"[câu nhắc] {inp['image_grid_thw'].shape[0]} ảnh · lưới {inp['image_grid_thw'].tolist()} · bước {k} · màn sau {None if a.che_do == 'mot' else sau}", flush=True)
        s = H.sinh(proc, model, inp, 64)
        fo.write(json.dumps({"episode_id": k[0], "step_id": k[1], "pred": s, "man_sau": None if a.che_do == "mot" else list(sau)}, ensure_ascii=False) + "\n")
        fo.flush()
        m += 1
        if m % 25 == 0:
            s1 = (time.time() - t0) / m
            print(f"  sinh {a.che_do}/{a.loai} {j+1}/{len(viec)} · {s1:.2f} s/bước · còn ~{s1*(len(viec)-j-1)/60:.0f} phút · {s[:60]!r}", flush=True)
    print(f"[xong] {len(viec)} câu", flush=True)


def main():
    if sys.argv[1] == "train":
        va_loss_vo_han()
        H.vao = vao_mot
        print("[nhánh mot] câu nhắc chỉ có màn trước; mọi thứ khác theo h2_ghi_lai.py", flush=True)
        H.main()
        return
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="lenh", required=True)
    q = sp.add_parser("goi")
    for f in ("--recs", "--anh", "--out"):
        q.add_argument(f, required=True)
    q.add_argument("--luong", type=int, default=6)
    q = sp.add_parser("sinh")
    for f in ("--recs", "--ocr", "--anh", "--nontap", "--merged", "--adapter", "--out"):
        q.add_argument(f, required=True)
    q.add_argument("--che-do", choices=("hai", "mot", "nham"), required=True)
    q.add_argument("--loai", choices=("cham", "khong"), required=True)
    q.add_argument("--shard", default="0/1"); q.add_argument("--n", type=int, default=0); q.add_argument("--lat", type=int, default=0)
    a = ap.parse_args()
    {"goi": goi, "sinh": sinh}[a.lenh](a)


if __name__ == "__main__":
    main()
