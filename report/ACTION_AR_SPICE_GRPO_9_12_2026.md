# ACTION — Implement và chạy giai đoạn 1: GRPO + AR-SPICE ± cân bằng advantage theo loại thao tác — 9/12/2026

> Chép lại từ 7 ảnh chụp màn hình (Cursor, bản Preview `ACTION_AR_SPICE_GRPO_9_12_2026.md`, gửi 9/12/2026 18:04).
> Đã đối chiếu lại từng vùng ảnh cắt phóng to: công thức mục 2, bảng trọng số, mục 5.1 và khối "Phải ra" mục 5.2.
> Kiểm số học: tổng câu nhắc 616+6+135+85+70+49+39 = 1.000; √(0,622/0,135) = 2,1465 và √(0,622/0,085) = 2,7051, khớp bảng.
> Chỗ có thể sót khi chụp: giữa đầu mục 5 và mục 5.1 (nếu có một đoạn dẫn ngắn). Các ảnh còn lại nối liền nhau.

> **Việc của chat này:**
> 1. Viết mã theo mục 2–4.
> 2. Qua phép thử chấp nhận ở mục 5.
> 3. Chạy giai đoạn 1 (mục 6).
> 4. Lưu kết quả đúng chỗ ở mục 7.
>
> Không phân tích kết quả, không chọn arm. Một chat khác sẽ đọc kết quả rồi quyết bước sau.
>
> Đường dẫn trong file là tương đối trong repo `thesis-master`, ví dụ `harness/…`, `runs/sa_spice_v3/…`, `_bundles/…`.

## 1. Bối cảnh tối thiểu

- Lượt GRPO + SA-SPICE-v3 đã chạy bằng `harness/sa3_grpo.py`. Lượt mới dùng lại nguyên vòng train đó: xuất phát từ
  `sft_cont_merged`, 1.000 câu nhắc TRAIN-v3, Kaggle T4×2, mỗi GPU một arm.
- Chỉ thay hai thứ:
  - hàm thưởng (AR-SPICE);
  - trọng số advantage theo loại thao tác (B), chỉ ở arm có hậu tố `+B`.
- Mã phải hỗ trợ đủ 4 arm. **Giai đoạn 1 chỉ chạy 2 arm: `AR+B` và `MATCH`.**

## 2. Công thức (`ar-spice-1`, đã khoá, không đổi)

Ký hiệu chung:

- s = SPICE F1(y, g)
- c = `sacrebleu.sentence_chrf(y, [g]).score / 100`
- d = `penalty(y, g)` của `harness/sa3_reward_screen.py`
- câu rỗng (sau strip) ⇒ R = 0
- `CANON`, `trusted`, `classify`, `BACK_TGT`, `toks` lấy từ `harness/sa3_action_verify.py`

```
canon = CANON[action_type]

nếu canon ∈ {back, scroll, type, open_app} VÀ trusted(gold, action_type):
    cy = classify(y)
    đúng loại ⇔ cy == canon, HOẶC (canon == back VÀ BACK_TGT.search(toks(y)) tìm thấy)
    t = 1 nếu đúng loại; 0,5 nếu cy is None; 0 nếu là loại khác
    back:                     R = clip(t − d)
    scroll / type / open_app: R = clip(t·(0,5 + 0,5·c) − d)
còn lại (tap, wait, gold không trusted):
    R = sa3_reward_screen.rewards(y, g, s, 0, 0, 0, 0.5, 0)["SPICE-MATCH"]   # = clip(0,8·s + 0,1 − d)
```

`clip` là `sa3_reward_screen.clip`, kẹp vào [0, 1].

Trọng số B. Loại lấy từ `action_type` của dòng TRAIN-v3, không qua verifier:

```
loại = "tap" nếu action_type ∈ {click, long_press}, ngược lại = action_type
p_k  = số câu nhắc loại k / 1.000
w_k  = 1 với tap và wait; ngược lại w_k = min(3, √(p_tap / p_k))
     ⇒ tap 1 · wait 1 · scroll 2,1465 · open_app 2,7051 · input_text 3 · navigate_back 3
Â_i ← w_k · Â_i, nhân SAU chuẩn hoá nhóm của TRL; không chuẩn hoá lại
```

## 3. Arm và cấu hình

| arm | reward | advantage | thư mục output | tên khi chấm DEV | giai đoạn 1 |
|---|---|---|---|---|---|
| `MATCH` | SPICE-MATCH | tự nhiên | `ar_match_101` | `m0t4_ckN` | chạy |
| `MATCH+B` | SPICE-MATCH | × w_k | `ar_matchpb_101` | `matchpb_ckN` | không |
| `AR` | AR-SPICE | tự nhiên | `ar_ar_101` | `ar_ckN` | không |
| `AR+B` | AR-SPICE | × w_k | `ar_arpb_101` | `arpb_ckN` | chạy |

Cấu hình giống hệt lượt SA:

| hạng mục | giá trị |
|---|---|
| xuất phát | `sft_cont_merged` (hoà S1 → SFT-cont, kiểm greedy trùng kernel 1, 3/3) |
| câu nhắc | 1.000 câu TRAIN-v3, thứ tự tệp (`runs/sa_spice_v3/split/train_v3.jsonl`, md5 `e033ea809a18c0e5e3eb878305396f19`) |
| GRPO | G = 8 · bs 4 × accum 4 · 500 update · lr 1e-5 · β = 0,04 |
| TRL | `scale_rewards="group"` · `loss_type="dapo"` · `num_iterations=1` |
| sinh | max 96 token · gen-chunk 8 · `remove_invalid_values=True` từ bước 0 |
| model | vision đóng băng · LoRA 14.966.784 tham số |
| máy | T4 fp16 · seed 101 |
| điểm lưu | mỗi 25 bước, giữ bội 100 và 2 điểm mới nhất |

## 4. Đặc tả mã

Quy tắc chung:

- **Không sửa tệp có sẵn của repo. Chỉ thêm tệp mới.**
- Chạy với `python -B` hoặc đặt `sys.dont_write_bytecode = True`.

### 4.1 Script train `ar_grpo.py`

Dòng lệnh:

- Giống `harness/sa3_grpo.py --train`: `--data --merged --out --arm --seed --G --bs --accum --beta --lr --max-steps --resume --no-q4 --gen-chunk`, và cờ tắt chặn NaN.
- `--arm` ∈ {`MATCH`, `MATCH+B`, `AR`, `AR+B`}.
- `--seed` ∈ {101, 401, 503, 907}.
- Thêm `--selftest` và `--replay --repo <repo>` (mục 5).

Luồng train (chép theo `sa3_grpo.train`, chỉ khác những chỗ ghi rõ):

1. `rows = sa3_grpo.dung_hang_v3(data)`.
2. Tính w_k từ `action_type` của `rows`. Assert từng giá trị khớp bảng ở mục 2 (sai số 1e-3). In `[trọng số] BẬT|tắt · <loại> <w> …`.
3. Tạo hàm thưởng theo arm (xem bên dưới).
4. Vá y như `sa3_grpo.train`:
   - `grpo_spice.dung_hang` trả `(rows, {"nguon": "train_v3.jsonl"})`
   - `grpo_luoi.dung_bo_cham` không làm gì
   - `grpo_luoi.lam_thuong` trả hàm thưởng mới
   - `grpo_luoi.STAT` dùng bộ đếm riêng
   - gán args: `bundle=data`, `algo="grpo"`, `reward="spice"`, `probe=False`, `keys_ck500=""`, `n_prompt=1000`, `adapter=<data>/adapter_s1_seed101`
   - `grpo_spice.MODE.update(reward="spice", G=G, seed=seed)`
5. Chặn NaN: bọc `grpo_spice.sinh_theo_khuc` để `model.generate` luôn nhận `remove_invalid_values=True`. Chép đúng đoạn này trong `sa3_grpo.train`.
6. Arm `+B`: thay `grpo_luoi.lop_trainer` bằng hàm trả lớp con của lớp mà `lop_trainer` gốc trả về. Cùng cách `harness/grpo_ppo.py` đã làm. Lớp con ghi đè `_generate_and_score_completions(inputs)`:
   - gọi `super()`
   - nếu `self.model.training`: assert `out["advantages"].numel() == len(inputs)`
   - nhân từng phần tử với `w[loại(inputs[i]["action_type"])]`
   - ghi metric `self._metrics["train"]["ar/adv_share_<loại>"]` = tổng |advantage| của loại đó chia tổng |advantage| của batch
7. Ghi `<out>/ar_manifest.json`: `version="ar-spice-1"`, arm, seed, w_k, có cân bằng hay không, md5 của script.
8. Gọi `grpo_luoi.train(args)`.

Hàm thưởng. Chữ ký như `sa3_grpo.lam_thuong`: `thuong(completions, gold, action_type, **kw)`.

1. Lấy văn bản bằng `grpo_spice._text(c).strip()`.
2. SPICE cho mọi câu khác rỗng, gọi một lần `h4_spice_tuple_7_11.spice_chi_tiet(hyps, refs, nhan=…)`, lấy `["scores"]["All"]["f"]`. Giá trị None hoặc NaN ⇒ `SystemExit` STOP.
3. Arm AR: câu thuộc nhánh định tuyến tính chrF rồi áp công thức. Câu còn lại dùng SPICE-MATCH.
4. Arm MATCH: mọi câu dùng SPICE-MATCH.
5. Bắt buộc gán `grpo_luoi.LAST["r"] = list(out)` trước khi trả.
6. In mỗi lần gọi: `[arm] lần n · số câu · giây · thưởng TB · {SPICE: …, định tuyến: …, rỗng: …} · số từ TB`.

### 4.2 Builder kernel train

Chép `_bundles/sa3_grpo/make_k4.py` ra tệp mới. Giữ nguyên mọi thứ: pin `trl 0.29.1 · transformers 5.20.2 · peft 0.21.2`, Java 8, jar CoreNLP, hoà và kiểm hoà, xoá điểm lưu, `--resume auto`, một GPU mỗi arm, theo dõi 120 s. Chỉ đổi:

| chỗ | đổi thành |
|---|---|
| tệp chép vào dataset và kiểm md5 | thêm `ar_grpo.py` |
| selftest (máy dựng và cell kernel) | chạy cả `sa3_grpo.py --selftest` lẫn `ar_grpo.py --selftest` |
| lệnh train | `ar_grpo.py --train --arm <arm>` với cùng tham số như SA |
| thư mục output | `ar_<tag>_<seed>` theo bảng mục 3 |
| dataset | `<user>/ar-spice-v1`, kèm `<user>/grpo-luoi-script` như cũ |
| dòng theo dõi | in thêm trung bình `ar/adv_share_navigate_back` của 10 bước gần nhất, và dòng `[trọng số]` |

Biến môi trường: `ARMS` (2 arm), `SEED`, `CAT_H` (dùng 11), `DS_THEM` (dataset điểm lưu phiên trước).

### 4.3 Builder kernel chấm DEV

Chép `_bundles/sa3_dev/make_k.py` ra tệp mới, sửa 3 chỗ:

1. Thêm bảng adapter mới, gốc là biến môi trường `CK_AR`:

   | tên mô hình | thư mục adapter |
   |---|---|
   | `m0t4` | `ar_match_101` |
   | `matchpb` | `ar_matchpb_101` |
   | `ar` | `ar_ar_101` |
   | `arpb` | `ar_arpb_101` |

   Mô hình `<tên>_ck<N>` lấy `CK_AR/<thư mục>/checkpoint-N/`. Tên cũ (`sftcont`, `sa_ck400` …) giữ cách cũ.
2. Assert `adapter_model.safetensors` tồn tại trước khi chép.
3. Đổi tên dataset `sa3-dev-v3` thành `ar-dev-v3` ở cả 3 chỗ.

Output kernel giữ dạng cũ: `sa3_dev_out.zip`, gồm `dev_<mô hình>.jsonl` và `score/score_dev_<mô hình>_raw.jsonl`.

## 5. Phép thử chấp nhận (CPU, bắt buộc trước khi đẩy GPU)

### 5.1 `ar_grpo.py --selftest`

1. Gold tap "Click on the Settings icon" (click) và gold wait "Wait for the page to load". Với mỗi câu trong {"Click on the Settings icon", "Swipe up on the screen", "Go back", "Tap the search bar"} và s ∈ {0; 0,37; 1}: reward AR **bằng đúng** SPICE-MATCH.
2. Câu rỗng ⇒ 0.
3. Gold back "Go back to the previous page":
   - "Go back to the previous screen" (s = 0, c = 0,79) ⇒ 1,0
   - câu y hệt gold ⇒ 1,0
   - "Click on the back arrow at the top left" ⇒ 1,0
   - "Click on the close icon" ⇒ 0
4. Gold scroll "Scroll down to view more":
   - "Scroll up" (c = 0,3) > "Click on the menu" = 0
   - câu y hệt ⇒ 1,0
5. Trọng số tính từ 616 click + 6 long_press + 135 scroll + 85 open_app + 70 wait + 49 input_text + 39 navigate_back phải đúng bảng mục 2. Advantage [1; −1; 0,5] của [click, navigate_back, scroll] ⇒ [1; −3; 0,5 × 2,1465].
6. Dùng SPICE giả trả f = 0,5 cho mọi câu. Với 4 câu ["Click on the Settings icon", "", "Go back to the previous screen", "Click on the menu"] và gold [tap, tap, back, back]:
   - câu 2 = 0; câu 1 = SPICE-MATCH(0,5)
   - arm AR: câu 3 = 1,0, câu 4 = 0
   - arm MATCH: câu 3 = câu 4 = SPICE-MATCH(0,5)
   - `LAST["r"]` bằng output

### 5.2 `ar_grpo.py --replay --repo <repo>`, phải ra đúng số

Đầu vào:

- `runs/sa_spice_v3/split/train_v3.jsonl`
- `runs/sa_spice_v3/mau_k1/mau_{0,1}.jsonl`: trường `mau` = 8 câu
- `runs/sa_spice_v3/screen/out/sa3_screen_buoc.jsonl`: `R[0]` là greedy, `R[1..8]` là 8 mẫu; mỗi phần tử có `R["SPICE-MATCH"]`, `R["SA-SPICE-v3"]`, `R["chrF"]`
- `runs/sa_spice_v3/cham_k2/{k0123,k45678}/score/score_k{k}_raw.jsonl`: `executable` của câu thứ k

Cách làm:

1. Với mỗi mẫu, dựng lại:
   - s = (R_SPICE-MATCH − 0,1 + d)/0,8
   - c = R_chrF + d nếu R_chrF > 0, ngược lại c = 0
2. Tính lại MATCH, assert 0 câu lệch so với tệp.
3. Tính AR, assert AR == MATCH trên mọi câu nhắc tap.
4. Tính:
   - concordance tap bằng `sa3_reward_screen.group_stats` trên 622 câu nhắc tap có toạ độ
   - với nhóm gold trusted có cả câu đúng lẫn khác loại: số câu đúng loại có advantage âm, tổng advantage của câu đúng loại, và AUC đúng/khác loại. Advantage = (R − TB)/(độ lệch chuẩn quần thể + 1e-4)
   - tỉ phần |advantage| theo loại, tự nhiên và × w_k; số nhóm std=0

Phải ra:

```
SPICE-MATCH dựng lại khớp 100% · câu nhắc tap AR ≠ MATCH: 0
tap concordance: MATCH 0.6766 · SA-SPICE-v3 0.7708 · AR 0.6766
navigate_back  MATCH 22 nhóm 37/120 · 36.9 · 0.786 | SA 36/120 · 53.3 · 0.948 | AR 0/120 · 72.5 · 1.000
scroll         MATCH 66 nhóm 91/289 · 84.7 · 0.720 | SA 81/289 · 160.2 · 0.964 | AR 12/289 · 205.0 · 1.000
open_app       MATCH 23 nhóm 3/137 · 70.3 · 0.996  | SA 6/137 · 70.2 · 1.000   | AR 1/137 · 71.7 · 1.000
input_text     MATCH 16 nhóm 30/89 · 30.6 · 0.840  | SA 27/89 · 41.2 · 0.983   | AR 5/89 · 49.4 · 1.000
tỉ phần |adv| tự nhiên→×w (std0):
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139
```

Lệch bất kỳ số nào thì **không đẩy GPU**. Sửa mã trước.

## 6. Chạy giai đoạn 1

1. **Train.** Một kernel T4×2, `ARMS="AR+B,MATCH"`, `SEED=101`, `CAT_H=11`.
   - Tạo dataset `ar-spice-v1` rồi đẩy kernel bằng `--accelerator NvidiaTeslaT4`.
   - 500 update mất khoảng 22 h, nên cần khoảng 2 phiên.
   - Phiên sau: tải output, tạo dataset điểm lưu, dựng kernel mới với `DS_THEM` trỏ vào dataset đó (chạy tiếp từ điểm lưu mới nhất).
2. **Kiểm log mỗi phiên, cả hai arm:**
   - `[trọng số]`: BẬT ở `AR+B`, tắt ở `MATCH`
   - `[LoRA mới] … 14.966.784`
   - `[chặn NaN]`
   - khi chạy tiếp: `[tiếp từ] checkpoint-N` và `[nạp default] |lora_B| 0 → x > 0`
   - arm `AR+B` có "định tuyến" > 0 trong log reward; arm `MATCH` bằng 0
   - `ar/adv_share_navigate_back` khoảng 0,06–0,09

   Có NaN/Inf, adapter không gắn, hoặc thiếu điểm lưu thì chạy lại y nguyên arm đó.
3. **Chấm DEV-v3** bằng builder mục 4.3. Hai kernel, mỗi kernel 2 mô hình:
   - kernel a: `arpb_ck300`, `arpb_ck400`
   - kernel b: `arpb_ck500`, `m0t4_ck400`

   Lần thứ hai dùng `datasets version` thay vì `create`.

## 7. Lưu kết quả để phân tích

Đặt vào repo theo đúng cấu trúc dưới đây. **Không** commit trọng số adapter (`*.safetensors`, `optimizer.pt`); giữ các tệp đó ở Kaggle dataset hoặc ổ máy.

```
runs/ar_spice/g1/
├── train/
│   ├── ar_arpb_101/
│   │   ├── ar_manifest.json
│   │   ├── train.log                                  (gộp log mọi phiên, theo thứ tự)
│   │   └── checkpoint-{300,400,500}/trainer_state.json
│   └── ar_match_101/                                  (cùng cấu trúc)
└── dev/
    ├── dev_arpb_ck300.jsonl · dev_arpb_ck400.jsonl · dev_arpb_ck500.jsonl · dev_m0t4_ck400.jsonl
    ├── score/score_dev_<mô hình>_raw.jsonl   (4 tệp)
    └── <các .log của kernel chấm>
```

Ghi thêm `runs/ar_spice/g1/README.md`:

- tên kernel và tài khoản;
- ngày chạy;
- số phiên;
- mọi sự cố hoặc lượt chạy lại;
- mọi chỗ lệch so với file này.

Sau đó báo user commit. Agent không tự chạy git:

```
git add runs/ar_spice/g1 harness/ar_grpo.py <các builder mới> && git commit -m "AR-SPICE giai đoạn 1: train + DEV" && git push
```

## 8. Không được làm

- Sửa tệp có sẵn của repo. Đổi hằng số, công thức, seed, cấu hình.
- Chạy thêm arm ngoài `AR+B` và `MATCH`. Chấm CONFIRM-v3 hay tập kiểm.
- Chọn điểm lưu hay kết luận arm nào tốt.
- Chạy git.
- Đẩy GPU khi user chưa đồng ý.
