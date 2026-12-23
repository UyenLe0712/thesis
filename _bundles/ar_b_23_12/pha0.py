# -*- coding: utf-8 -*-
"""Chạy trọn pha 0 của ACTION AR+B 2×2 (23/12/2026) trên CPU và ghi đúng một tệp OUTPUT_AR_B_PHA_0.md.

  python -B pha0.py --repo REPO --out ROOT/OUTPUT_AR_B_PHA_0.md [--goi goi.json]
Thứ tự: khoá bộ chấm (phiên bản, mã băm, selftest) TRƯỚC, rồi mới chấm các nhánh DEV cũ. Không gọi --train.
"""
import argparse, collections, datetime, hashlib, importlib.metadata as im, json, os, platform, subprocess, sys, traceback

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
TEP = ("eval_action_v1.py", "cham_dev.py", "ar_b_grpo.py", "pha0.py")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
gio = lambda: datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d/%m/%Y %H:%M:%S giờ VN")


def goi_lenh(*a):
    print("[chạy]", " ".join(a), flush=True)
    r = subprocess.run([sys.executable, "-B", *a], cwd=H, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    s = (r.stdout + r.stderr).strip()
    print(s, flush=True)
    return r.returncode, s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True); ap.add_argument("--goi")
    a = ap.parse_args(); repo = os.path.abspath(a.repo)
    # 1. khoá bộ chấm trước khi đọc câu của bất kỳ mô hình nào
    rc_e, log_e = goi_lenh("eval_action_v1.py", "--selftest")
    khoa = dict(tep="eval_action_v1.py", sha256=sha(f"{H}/eval_action_v1.py"), selftest="PASS" if rc_e == 0 else "FAIL", luc=gio())
    json.dump(khoa, open(f"{H}/khoa_bo_cham.json", "w"), ensure_ascii=False, indent=1); print("[khoá bộ chấm]", khoa, flush=True)
    import cham_dev as C
    E = C.E
    # 2. đầu vào
    dv, loi, S = [], [], {}
    for t in ("train", "dev"):
        try:
            rows, tt = C.nap_split(repo, t); S[t] = rows; dv.append(tt)
        except Exception as e:
            loi.append(f"{t}: {e!r}")
    chung = len({r["episode_id"] for r in S["train"]} & {r["episode_id"] for r in S["dev"]}) if len(S) == 2 else None
    ok_dv = not loi and chung == 0
    print("[đầu vào]", dv, loi, "episode chung", chung, flush=True)
    # 3. DEV
    print("[DEV] chấm ba nhánh cũ, bootstrap 10.000 lần", flush=True)
    try:
        raw = lambda p: os.path.join(repo, C.D, os.path.dirname(p), "score", "score_" + os.path.basename(p)[:-6] + "_raw.jsonl")
        Ld, kd, chan, tt = C.chay(repo, {t: (os.path.join(repo, C.D, p), raw(p), (v, b)) for t, (p, v, b) in C.CU.items()}, C.SO_CU)
    except Exception:
        tt = {}
        Ld, kd, chan = ["```", traceback.format_exc(), "```"], [], ["mục 3.2 lỗi, xem vết lỗi"]
        print(Ld[1], flush=True)
    tt_dev = "BLOCKED" if chan else "PASS" if kd and all(k[3] for k in kd) else "FAIL"
    for k in kd:
        print("PASS" if k[3] else "FAIL", *k[:3], flush=True)
    # 4. thưởng, B, replay
    rc_s, log_s = goi_lenh("ar_b_grpo.py", "--selftest", "--repo", repo)
    rc_r, log_r = goi_lenh("ar_b_grpo.py", "--replay", "--repo", repo)
    dr = [l for l in log_r.splitlines() if l[:5] in ("PASS ", "FAIL ")]
    phu = next((json.loads(l) for l in log_r.splitlines() if l.startswith("{")), None)

    b = C.bang; F = lambda ok: "PASS" if ok else "FAIL"
    L = ["# OUTPUT · AR+B 2×2 pha 0: bộ chấm trên DEV, selftest và replay", "",
         f"Chạy lúc {gio()} theo `ACTION_AR_B_2X2_PHA_0_23_12_2026.md`. Chỉ CPU. Không huấn luyện, không nạp trọng số, không sinh câu, không gọi bộ trỏ.",
         f"Mọi số trên DEV mang nhãn **{C.NHAN}**.", "",
         "## 1. Trạng thái", ""]
    L += b(["phần", "trạng thái", "phạm vi thực sự đã chạy"], [
        ["Đầu vào TRAIN-v3, DEV-v3", "PASS" if ok_dv else "BLOCKED", "SHA-256, số bước/episode/package, số bước từng loại, khoá trùng, episode chung"],
        ["Bộ chấm eval_action_v1, selftest", F(rc_e == 0), "ví dụ trong ACTION và ví dụ tự dựng; chưa có nhãn người"],
        ["Chấm ba nhánh cũ trên DEV", tt_dev, "2.223 bước mỗi nhánh; tái lập hai cột lịch sử; đối chứng; KTC"],
        ["ar_b_grpo selftest", F(rc_s == 0), "SPICE giả, trainer giả, tensor CPU"],
        ["ar_b_grpo replay", F(rc_r == 0), "8.000 câu TRAIN-v3 đã lưu, điểm SPICE và chrF dựng ngược từ tệp sàng"],
        ["SPICE thật (Java) trong hàm thưởng", "CHƯA CHẠY", "replay không phải xác minh độc lập cho Java SPICE"],
        ["Đường --train trên TRL thật, GPU", "CHƯA CHẠY", "có mã; phần bọc trainer mới kiểm bằng trainer giả"],
        ["Bốn mô hình mới và phép so AR+B − MATCH+B", "CHƯA CHẠY", "chưa có đầu ra"],
        ["Người phân xử lỗi của bộ chấm", "CHƯA CHẠY", "ca đã rút sẵn ở mục 2.7"]])
    L += ["**Lỗi còn mở và chỗ cần biết**", ""]
    L += [f"- {x}" for x in loi + chan + [f"FAIL {k[0]}: đích {k[1]}, thực tế {k[2]}" for k in kd if not k[3]] + [l for l in dr if l.startswith("FAIL")]]
    L += ["- **Lệch chỉ dẫn:** ACTION ghi không tạo phiên Kaggle và không đẩy dữ liệu; người dùng yêu cầu chạy trên Kaggle, nên lượt này chạy bằng notebook CPU riêng tư với dataset riêng tư. "
          "Gói chỉ có các tệp ACTION chỉ định; `descriptors.jsonl` được lọc còn khoá chạm của DEV trước khi đẩy, vì tệp gốc chứa cả bước ngoài DEV. Không có CONFIRM-v3 hay tập test trong gói.",
          "- Bộ chấm mới độc lập về mã với bộ dùng cho thưởng, nhưng cả hai cùng đọc động từ trong câu. Nhánh có AR được thưởng theo tín hiệu gần với thứ bộ chấm đo, nên cần người phân xử trước khi dùng làm thước chính.",
          *([f"- **Lớp `wait` không nhận ra được từ câu:** trong {tt['wait']['n']} bước log `wait` của DEV, câu chuẩn được bộ chấm nhận là wait ở {tt['wait']['nhan_ra']} bước; "
             f"{tt['wait']['lap']} câu chuẩn trùng câu cuối của history, tức chỉ nhắc lại thao tác trước. Macro-F1 8 lớp vì thế bị kéo xuống ở mọi nguồn câu, kể cả câu chuẩn; "
             "FP của click, open_app, input_text cũng phần lớn đến từ các bước này."] if tt.get("wait") else []),
          "- Mã log `click` và câu `Tap the back arrow` cùng dẫn về màn trước; bảng độ nhạy `back_ui` cho biết số Back đổi bao nhiêu nếu coi hai cách nói là một.",
          "- Replay chuẩn hoá bằng độ lệch chuẩn quần thể như ACTION yêu cầu; TRL dùng độ lệch chuẩn mẫu. Tỷ phần theo lớp gần như không đổi, độ lớn |A| khác khoảng 7%.", ""]
    # ---- mục 2
    L += ["## 2. Đầu vào và kết quả bộ chấm", "", "### 2.0. Kiểm đầu vào", ""]
    L += b(["tệp", "bước / episode / package", *E.MA, "SHA-256"], [[t["tệp"], " / ".join(map(str, t["bước/episode/package"])), *(t["loại"][m] for m in E.MA), t["sha256"]] for t in dv])
    L += [f"Episode chung giữa TRAIN và DEV: {chung}. Khoá trùng: 0 ở cả hai tệp (có trùng thì dừng trước khi tới đây)." if not loi else "Đầu vào bị chặn, xem mục 1.", ""]
    if a.goi:
        g = json.load(open(a.goi, encoding="utf-8"))
        L += ["Tệp đã đưa vào gói chạy, so SHA-256 với bản trên máy trước khi chạy:", ""] + b(["tệp trong REPO", "SHA-256", "ghi chú"], [[t, h, n] for t, h, n in g])
    L += [f"Bộ chấm khoá trước khi đọc câu của các mô hình: phiên bản `{E.VERSION}`, SHA-256 `{khoa['sha256']}`, selftest {khoa['selftest']}, lúc {khoa['luc']}. "
          "Quy tắc phát triển trên câu chuẩn TRAIN-v3 và ví dụ tự dựng.", "", "### 2.1–2.7. Kết quả trên DEV", ""]
    L += Ld
    L += ["#### Số thực tế so với đích", ""] + b(["phép kiểm", "đích", "thực tế", "kết quả"], [[t, x, y, F(d)] for t, x, y, d in kd])
    # ---- mục 3
    L += ["## 3. Selftest, replay và B", "", "### 3.1. Replay trên TRAIN-v3, so với đích", "", "Đây là kiểm tra đường tính, không phải F1 của mô hình sau train.", ""]
    h = []
    for l in dr:
        t, x = l[5:].rsplit(": đích ", 1); d, y = x.split(", thực tế ")
        h.append([t, d, y, l[:4]])
    L += b(["phép kiểm", "đích", "thực tế", "kết quả"], h)
    if phu:
        L += ["### 3.2. B hoạt động", "", "Tỷ phần (%) của từng lớp trong tổng |A|, trước và sau khi nhân trọng số, tính từ tổng tích luỹ 1.000 nhóm.", ""]
        lop = list(phu["w"])
        L += b(["nhánh", "lúc", *lop, "tổng |A|"], [["trọng số", "-", *(C.so(phu["w"][k], 4) for k in lop), "-"]] +
               [[n, t, *(C.pt(o[c][k], 1) for k in lop), C.so(o[f"tong_{c}"], 1)] for n, o in phu["ty_phan"].items() for t, c in (("trước B", "truoc"), ("sau B", "sau"))])
        L += [f"Câu trống trong 8.000 mẫu: {phu['cau_trong']}. Câu có điểm chrF đã lưu bằng 0, dùng c = 0 theo quy ước: {phu['chrf_bang_0']}.", ""]
    L += ["### 3.3. Log nguyên văn", ""]
    for t, s in (("eval_action_v1.py --selftest", log_e), ("ar_b_grpo.py --selftest (bỏ dòng log từng lần gọi thưởng)", "\n".join(l for l in log_s.splitlines() if not l.startswith("["))),
                 ("ar_b_grpo.py --replay", log_r)):
        L += [f"`{t}`", "", "```text", s, "```", ""]
    v = lambda p: next((im.version(p) for _ in [0] if _co(p)), "không cài")
    L += ["### 3.4. Môi trường, lệnh tái lập, mã", "",
          f"Python {platform.python_version()} · {platform.platform()} · " + " · ".join(f"{p} {v(p)}" for p in ("numpy", "torch", "sacrebleu", "trl", "transformers")), "",
          "```bash", "# đặt bốn tệp ở phụ lục vào ROOT/_ar_b_2312/", "cd ROOT/_ar_b_2312", "python -B pha0.py --repo ROOT/thesis-master --out ROOT/OUTPUT_AR_B_PHA_0.md", "```", ""]
    L += b(["tệp (ROOT/_ar_b_2312/)", "SHA-256"], [[t, sha(f"{H}/{t}")] for t in TEP])
    L += ["### 3.5. Lệnh dự kiến cho bốn nhánh (CHƯA CHẠY)", "",
          "Đặt phẳng trong W: `ar_b_grpo.py` và các tệp `sa3_grpo.py`, `grpo_luoi.py`, `grpo_spice.py`, `build_branch_data.py`, `sa3_reward_screen.py`, `sa3_action_verify.py`, "
          "`h4_spice_tuple_7_11.py` của `harness/`. D là thư mục có `train_v3.jsonl`, `ocr.jsonl`, `images/`, `adapter_s1_seed101/`, `sft_final/`, `mau_0.jsonl`.", "",
          "```bash", "python grpo_spice.py --merge --bundle D --adapter D/adapter_s1_seed101 --merged W/s1_merged",
          "python sa3_grpo.py --hoa --data D --merged-s1 W/s1_merged --merged W/sft_cont_merged", "python sa3_grpo.py --kiem-hoa --data D --merged W/sft_cont_merged"]
    L += [f"python -B ar_b_grpo.py --train --arm {n} --data D --merged W/sft_cont_merged --out W/{t} --resume auto" for n, (_, _, t) in _arm(repo).items()]
    L += ["# chấm lại đầu ra DEV bằng cùng bộ chấm, sau khi có câu và điểm chạm của từng nhánh",
          "python -B cham_dev.py --repo ROOT/thesis-master --khong-cu --nhanh ab23_match_101=O/dev_match.jsonl --nhanh ab23_matchb_101=O/dev_matchb.jsonl \\",
          "  --nhanh ab23_ar_101=O/dev_ar.jsonl --nhanh ab23_arb_101=O/dev_arb.jsonl \\",
          "  --so ab23_arb_101-ab23_matchb_101 --so ab23_arb_101-ab23_ar_101 --so ab23_arb_101-ab23_match_101", "```", "",
          "Siêu tham số khoá trong mã (`CAU_HINH`), không đổi được từ dòng lệnh; tệp `ab_manifest.json` chặn nối tiếp sai nhánh hoặc khác cấu hình. Mã giữ nền ở fp16, không dùng 4-bit, như các lượt từ SFT-cont trước đây.", "",
          "## 4. Chờ chat phân tích và người dùng quyết", "",
          "- Bộ chấm `eval_action_v1` có đủ tin cậy không, sau khi đọc các ca ở mục 2.7.", "- Có giữ thiết kế 2×2 không.", "- Dùng thước chạm nào.",
          "- Giới hạn số Back báo thừa và mức giảm chấp nhận được ở bước chạm.", "- Tiêu chí chọn điểm lưu.", "- Ngân sách GPU.", "",
          "Để tính ngân sách: repo đã có hai lượt cũ cùng công thức với `MATCH` và `AR+B` (hạt 101, tháng 12/2026, thư mục `runs/ar_spice/g1`). Lượt này không đọc và không dùng số của chúng.", "",
          "Lượt này không áp ngưỡng 72/104, không đặt biên −0,5, không chọn mô hình và không kết luận AR+B hơn nhánh nào.", "",
          "## Phụ lục. Mã nguồn nguyên văn", ""]
    for t in TEP:
        L += [f"### {t}", "", "````python", open(f"{H}/{t}", encoding="utf-8").read().rstrip("\n"), "````", ""]
    open(a.out, "w", encoding="utf-8").write("\n".join(L))
    print("[xong]", a.out, os.path.getsize(a.out), "byte ·", dict(collections.Counter([F(rc_e == 0), tt_dev, F(rc_s == 0), F(rc_r == 0), "PASS" if ok_dv else "BLOCKED"])), flush=True)


def _co(p):
    try:
        im.version(p); return True
    except im.PackageNotFoundError:
        return False


def _arm(repo):
    os.environ["AR_B_REPO"] = repo
    import ar_b_grpo as G
    return G.ARM


if __name__ == "__main__":
    main()
