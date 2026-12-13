# ACTION — EA-GRPO (Bộ chiếu lớp tương đương cho GRPO): viết mã, kiểm, chạy G1′ và DEV — 13/12/2026

> **Ghi chú bản chép (không thuộc file gốc).** Chép từ 16 ảnh chụp màn hình (Cursor, bản Preview `ACTION_EA_GRPO_13_12_2026.md`, 13/12/2026 21:17–21:19). Các ảnh nối liền nhau, không thấy đoạn thiếu.
> Đã kiểm: md5 `train_v3.jsonl` và ba phiên bản thư viện khớp repo; luật `referent` chép ở mục 2.5 cho đúng 25/25 ví dụ; chạy thử replay mục 5.2 bằng script tạm theo đúng luật đã chép, cả 13 dòng số (concordance, nhóm định tuyến, tỉ phần) khớp từng chữ số.
> Khi viết replay: câu rỗng trong `score_k{k}_raw.jsonl` không có trường `executable` (có `bo_qua`), phải tính là 0.

> User chốt ngày 13/12. File này thay `ACTION_AR_SPICE_GRPO_9_12_2026.md`. Nếu đã có `ar_grpo.py` theo file cũ thì được dùng lại làm nền, nhưng tên arm, thư mục, version và phép thử theo file này.
>
> **File tự chứa và không chứa mã:**
>
> - chat thi hành chỉ cần file này và repo `thesis-master`;
> - chỗ cần mã thì mô tả cách viết;
> - chỗ cần khớp số thì có luật bằng lời, ví dụ kiểm và số đích replay.
>
> Đường dẫn `harness/…`, `runs/…`, `_bundles/…` là tương đối trong repo.

---

## 0. Việc của chat thi hành và điểm dừng

| pha | việc | máy | ai duyệt | điểm dừng |
|---|---|---|---|---|
| 0 | Viết mã (mục 4), qua selftest và replay (mục 5) | CPU | — | báo kết quả, **chờ user duyệt GPU** |
| 1 | Train G1′: hai kernel song song (mục 6.2) | Kaggle T4×2 | user | — |
| 2a | Chấm DEV: `EA` ck300/400/500 và `m0t4` ck400 | T4 | user | **DỪNG.** Chat phân tích áp luật mục 7, trả về N |
| 2b | Chấm DEV: `AR+B`, `RB+B` ở N (và `m0t4` ở N nếu N ≠ 400) | T4 | user | **DỪNG**, báo user |
| 3–5 | G2′, CONFIRM-v3, phép thử lưới bước không chạm | — | — | **ngoài phạm vi**, sẽ có ACTION riêng |

Những việc không được làm: mục 9.

---

## 1. Bối cảnh tối thiểu

- Lượt GRPO + SA-SPICE-v3 đã chạy bằng `harness/sa3_grpo.py`. Lượt mới **dùng lại nguyên vòng train đó**: xuất phát từ `sft_cont_merged`, 1.000 câu nhắc TRAIN-v3, Kaggle T4×2, mỗi GPU một arm.
- Chỉ thay ba thứ: (1) reward nền theo arm; (2) **RB**, chiếu reward lên lớp tương đương ở câu nhắc chạm; (3) **B**, nhân advantage theo loại thao tác.
- Lý do thiết kế, tóm một câu: GRPO với reward văn bản tiêu phần lớn tín hiệu học vào khác biệt diễn đạt giữa các câu cùng ý. RB dồn tín hiệu vào lựa chọn phần tử; AR và B chữa tình trạng sụp thao tác hiếm. Chat thi hành không cần biết thêm để làm việc.

---

## 2. Công thức — version `ea-1`, đã khoá, không đổi

**Ký hiệu cho mỗi câu sinh y, câu chuẩn g:**

- s = SPICE F1(y, g);
- c = chrF câu (sacrebleu `sentence_chrf`) chia 100;
- d = `penalty(y, g)` của `harness/sa3_reward_screen.py`;
- `clip` = `sa3_reward_screen.clip`, kẹp vào [0, 1];
- câu rỗng sau strip ⇒ reward nền = 0;
- `CANON`, `trusted`, `classify`, `BACK_TGT`, `toks` lấy từ `harness/sa3_action_verify.py`.

**2.1 SPICE-MATCH:** R = clip(0,8·s + 0,1 − d).

**2.2 chrF:** R = clip(c − d). Phải bằng đúng output của `sa3_grpo.lam_thuong("chrF")`.

**2.3 `ar-spice-1` (AR trên nền SPICE).** Gọi canon = CANON[action_type vàng].

- Nếu canon thuộc {back, scroll, type, open_app} **và** `trusted(gold, action_type)`:
  - "Đúng loại" khi `classify(y)` == canon, hoặc (canon là back **và** `BACK_TGT` tìm thấy trong `toks(y)`).
  - t = 1 nếu đúng loại; t = 0,5 nếu `classify(y)` trả None; t = 0 nếu là loại khác.
  - back: R = clip(t − d).
  - scroll, type, open_app: R = clip(t·(0,5 + 0,5·c) − d).
- Còn lại (tap, wait, gold không đáng tin): R = SPICE-MATCH (2.1).

**2.4 `ar-chrf-1` (AR trên nền chrF):** nhánh định tuyến giống hệt 2.3. Nhánh "còn lại" dùng chrF (2.2).

**2.5 Bộ rút quy chiếu `referent(y)`.** Trả về một chuỗi định danh lớp. Làm đúng các bước sau, theo đúng thứ tự:

1. Câu rỗng sau strip ⇒ trả "∅".
2. Gọi `classify(y)`. Nếu kết quả khác None và khác "tap" ⇒ trả "ACT:" nối tên loại (ví dụ "ACT:back", "ACT:open_app").
3. Gán s = `toks(y)` của `sa3_action_verify`: chữ thường; token là chuỗi liên tiếp gồm a–z, 0–9 và dấu nháy đơn; nối bằng đúng một dấu cách. Ví dụ "Wi-Fi" thành "wi fi", "Don't" thành "don't".
4. Nếu s bắt đầu bằng "to " **và** s có từ "click" đứng riêng (có dấu cách hai bên, coi như có dấu cách ở đầu và cuối s): bỏ mọi ký tự đứng trước **vị trí xuất hiện đầu tiên của chuỗi con "click"** trong s.
5. **Bỏ cụm động từ ở đầu s.** Chỉ áp khi cụm đứng ngay đầu s, gồm theo thứ tự:
   - (a) tuỳ chọn "please ";
   - (b) một động từ trong danh sách, thử theo đúng thứ tự: long press, double tap, click, tap, press, select, choose, hit, touch, open, go to, navigate to, turn on, turn off, switch on, switch off, enable, disable, check, uncheck;
   - (c) tuỳ chọn một trong " on", " onto", " at";
   - (d) toàn bộ phần đã khớp phải kết thúc **đúng tại ranh giới từ** (ký tự sau nó không phải chữ, số hay gạch dưới);
   - (e) tuỳ chọn một dấu cách.

   Hệ quả:
   - "clicked" không bị bỏ, vì sau "click" là chữ.
   - "click onto" bỏ cả "click onto".
   - "click one" chỉ bỏ "click ".
   - Không khớp được thì giữ nguyên s.
6. **Cắt đuôi.** Tìm vị trí **sớm nhất** trong s mà tại đó một mục trong danh sách sau xuất hiện như cụm nguyên từ (có ranh giới từ ở hai đầu cụm): at, in, on, from, near, below, above, under, beside, next, located, which, that, "of the", "to view", "to see", "to open", "to check", "to search", "to go", "to get", "to access", "to find", "to select". Xoá từ vị trí đó tới hết chuỗi, rồi strip.
   - "to zoom" **không** có trong danh sách nên không bị cắt.
   - "inbox" không bị cắt, vì "in" không đứng riêng.
7. **Lọc từ rồi mới bỏ "s".** Tách s theo khoảng trắng.
   - Trước tiên bỏ những từ **đúng bằng** một trong {the, a, an, icon, button, option, options, tab, key, symbol}.
   - Sau đó, với mỗi từ còn lại dài **hơn 3** ký tự và tận cùng bằng "s", bỏ đúng một chữ "s" cuối.
   - Thứ tự này quan trọng: "tabs" không bị lọc (vì không đúng bằng "tab"), rồi thành "tab". "address" thành "addres". Đây là hành vi **cố ý giữ** để khớp số.
8. Nối các từ bằng một dấu cách. Rỗng ⇒ "∅".

Hàm phải cho đúng 25 ví dụ ở selftest 9. Replay ở mục 5.2 là phép kiểm cuối: chỉ ra đúng số khi hàm làm đúng từng bước trên.

**2.6 RB (Rao–Blackwell theo lớp).** Chỉ áp ở câu nhắc có action_type thuộc {click, long_press}:

- Trong G câu của cùng một câu nhắc, chia câu theo `referent(y)`.
- Thay reward nền của mỗi câu bằng trung bình cộng (tổng chia số câu) reward nền của các câu cùng lớp.
- Câu nhắc không chạm giữ nguyên reward nền.

**2.7 B (cân bằng advantage):**

- loại = "tap" nếu action_type thuộc {click, long_press}, ngược lại là chính action_type (lấy từ dòng TRAIN-v3, không qua verifier);
- p_k = số câu nhắc loại k chia 1.000;
- w_k = 1 với tap và wait; còn lại w_k = min(3, √(p_tap / p_k)).
- Kết quả: tap 1 · wait 1 · scroll 2,1465 · open_app 2,7051 · input_text 3 · navigate_back 3.
- Â_i ← w_k·Â_i, nhân **sau** chuẩn hoá nhóm của TRL, không chuẩn hoá lại.

---

## 3. Arm và cấu hình

| arm | reward nền | RB | B | thư mục output | tên chấm DEV | pha |
|---|---|---|---|---|---|---|
| `MATCH` | SPICE-MATCH (2.1) | — | — | `ea_match_101` | `m0t4_ckN` | G1′ kernel A |
| `EA` | `ar-spice-1` (2.3) | ✓ | ✓ | `ea_ea_101` | `ea_ckN` | G1′ kernel A |
| `AR+B` | `ar-spice-1` | — | ✓ | `ea_arpb_101` | `arpb_ckN` | G1′ kernel B |
| `RB+B` | SPICE-MATCH | ✓ | ✓ | `ea_rbpb_101` | `rbpb_ckN` | G1′ kernel B |
| `ARRB` | `ar-spice-1` | ✓ | — | `ea_arrb_101` | `arrb_ckN` | G2′ (lượt sau) |
| `CHRF` | chrF (2.2) | — | — | `ea_chrf_101` | `chrfr_ckN` | G2′ (lượt sau) |
| `EAC` | `ar-chrf-1` (2.4) | ✓ | ✓ | `ea_eac_101` | `eac_ckN` | G2′ (lượt sau) |

Mã phải hỗ trợ đủ 7 arm ngay từ pha 0. Pha 1 chỉ chạy 4 arm đầu.

**Cấu hình chung (giống hệt lượt SA):**

| hạng mục | giá trị |
|---|---|
| xuất phát | `sft_cont_merged`: hoà S1 → SFT-cont, kiểm greedy trùng kernel 1 (3/3) |
| câu nhắc | 1.000 câu TRAIN-v3, theo thứ tự tệp: `runs/sa_spice_v3/split/train_v3.jsonl`, md5 `e033ea809a18c0e5e3eb878305396f19` |
| GRPO | G = 8 · bs 4 × accum 4 · 500 update · lr 1e-5 · β = 0,04 |
| TRL | `scale_rewards="group"` · `loss_type="dapo"` · `num_iterations=1` |
| sinh | tối đa 96 token · gen-chunk 8 · `remove_invalid_values=True` từ bước 0 |
| mô hình | vision đóng băng · LoRA 14.966.784 tham số |
| máy | T4 fp16 · seed 101 |
| điểm lưu | mỗi 25 bước; giữ bội số của 100 và 2 điểm mới nhất |

---

## 4. Mô tả mã cần viết

**Quy tắc chung:**

- Chỉ thêm tệp mới; tệp khuôn trong repo chỉ đọc để chép cách làm.
- Chạy với `python -B`, hoặc đặt `sys.dont_write_bytecode = True`.
- Mọi tiến trình phải **in ra cấu hình nó thật sự dùng** (`[trọng số]`, `[RB]`, `[chặn NaN]`, `[LoRA mới]`, `[tiếp từ]`, `[nạp default]`), để kiểm bằng log.

### 4.1 Script train `harness/ea_grpo.py`

**Dòng lệnh:**

- Các cờ giống `harness/sa3_grpo.py --train`: `--data`, `--merged`, `--out`, `--arm`, `--seed`, `--G`, `--bs`, `--accum`, `--beta`, `--lr`, `--max-steps`, `--resume`, `--no-q4`, `--gen-chunk`, và cờ tắt chặn NaN.
- `--arm` nhận đúng 7 tên ở mục 3.
- `--seed` thuộc {101, 401, 503, 907}.
- Thêm hai chế độ: `--selftest` (mục 5.1) và `--replay --repo <repo>` (mục 5.2).

**Luồng train.** Chép theo hàm `train` của `sa3_grpo.py`, chỉ khác những chỗ ghi rõ:

1. Dựng hàng: `rows = sa3_grpo.dung_hang_v3(data)`. Mỗi hàng có `key`, `gold`, `action_type`.
2. Tính w_k từ `action_type` của `rows`. Assert từng giá trị khớp bảng mục 2.7, sai số 1e-3. In một dòng `[trọng số] BẬT|tắt · <loại> <w> …`.
3. Tạo hàm thưởng theo arm (xem dưới).
4. Vá giống hệt `sa3_grpo.train`:
   - `grpo_spice.dung_hang` trả `(rows, {"nguon": "train_v3.jsonl"})`;
   - `grpo_luoi.dung_bo_cham` không làm gì;
   - `grpo_luoi.lam_thuong` trả hàm thưởng mới;
   - `grpo_luoi.STAT` dùng bộ đếm riêng;
   - gán args: `bundle=data`, `algo="grpo"`, `reward="spice"`, `probe=False`, `keys_ck500=""`, `n_prompt=1000`, `adapter=<data>/adapter_s1_seed101`;
   - `grpo_spice.MODE.update(reward="spice", G=G, seed=seed)`.
5. **Chặn NaN:** bọc `grpo_spice.sinh_theo_khuc` để `model.generate` luôn nhận `remove_invalid_values=True`. Chép đúng đoạn tương ứng trong `sa3_grpo.train`.
6. **Arm có B** (`EA`, `AR+B`, `RB+B`, `EAC`): thay `grpo_luoi.lop_trainer` bằng một hàm trả về **lớp con** của lớp mà `lop_trainer` gốc trả về, theo đúng cách `harness/grpo_ppo.py` đã làm. Lớp con ghi đè `_generate_and_score_completions(inputs)`:
   - gọi bản gốc trước;
   - nếu `self.model.training`: assert số phần tử của `out["advantages"]` bằng `len(inputs)`;
   - nhân từng phần tử với w theo loại của `inputs[i]["action_type"]`;
   - ghi metric `self._metrics["train"]["ea/adv_share_<loại>"]` = tổng |advantage| của loại đó chia tổng |advantage| của lô.
7. Ghi `<out>/ea_manifest.json` gồm:
   - `version="ea-1"`, arm, seed;
   - w_k, cờ B bật/tắt, cờ RB bật/tắt;
   - md5 của `ea_grpo.py` và md5 của tệp chứa `referent`;
   - ngày chốt thiết kế "13/12/2026".
8. Gọi `grpo_luoi.train(args)`.

**Hàm thưởng.** Chữ ký giống `sa3_grpo.lam_thuong`: nhận danh sách completions, `gold`, `action_type`, và kwargs. Thứ tự xử lý trong mỗi lần gọi:

1. Lấy văn bản mỗi completion bằng `grpo_spice._text(c).strip()`.
2. **SPICE**, chỉ cho arm cần SPICE (`MATCH`, `EA`, `AR+B`, `RB+B`, `ARRB`):
   - gọi **một lần** `h4_spice_tuple_7_11.spice_chi_tiet(hyps, refs, nhan=…)` cho mọi câu khác rỗng;
   - lấy `["scores"]["All"]["f"]`;
   - None hoặc NaN ⇒ dừng bằng `SystemExit` có chữ STOP.
   - Arm `CHRF` và `EAC` **không** được gọi SPICE.
3. Tính reward nền mỗi câu theo arm (mục 2).
4. **RB** (arm `EA`, `RB+B`, `ARRB`, `EAC`):
   - Lấy `kw["key"]`. Thiếu ⇒ STOP.
   - Gom chỉ số câu theo `key`. Mỗi `key` phải xuất hiện **đúng G lần** trong lần gọi; sai ⇒ STOP.
   - Với key có action_type thuộc {click, long_press}: áp mục 2.6.
5. **Bắt buộc** gán `grpo_luoi.LAST["r"]` bằng danh sách reward cuối (sau RB) trước khi trả.
6. In mỗi lần gọi một dòng: arm, lần thứ mấy, số câu, số giây, thưởng trung bình, số câu dùng SPICE, số câu định tuyến, số câu rỗng, (với arm RB) số câu nhắc chạm · số cụm trung bình · số nhóm chỉ 1 cụm, số từ trung bình.

**Nếu bước kiểm "mỗi key đúng G lần" STOP khi chạy thật** (TRL tách một nhóm qua nhiều lần gọi): không nới assert. Chuyển RB vào lớp con trainer, áp lên tensor reward ngay trước khi TRL tính advantage, gom theo `key` của `inputs`. Báo user trước khi đổi.

### 4.2 Tệp chứa `referent`

- Đặt trong `ea_grpo.py` hoặc tệp riêng `harness/ea_referent.py`.
- Nên dùng biểu thức chính quy cho bước 5 và 6 của mục 2.5: neo đầu chuỗi ở bước 5; ranh giới từ hai đầu cụm ở bước 6; các phương án xếp đúng thứ tự liệt kê.
- md5 của tệp ghi vào manifest. **Không sửa sau khi pha 1 bắt đầu.**

### 4.3 Builder kernel train: tệp mới `_bundles/ea_grpo/make_k.py`

Chép từ `_bundles/sa3_grpo/make_k4.py`. **Giữ nguyên:**

- pin `trl 0.29.1 · transformers 5.20.2 · peft 0.21.2`;
- Java 8 và jar CoreNLP;
- hoà và kiểm hoà;
- quy tắc xoá điểm lưu;
- `--resume auto`;
- mỗi GPU một arm;
- theo dõi mỗi 120 giây.

**Chỉ đổi:**

| chỗ | đổi thành |
|---|---|
| tệp chép vào dataset và kiểm md5 | thêm `ea_grpo.py` (và `ea_referent.py` nếu tách) |
| selftest (máy dựng và ô kernel) | chạy cả `sa3_grpo.py --selftest` lẫn `ea_grpo.py --selftest` |
| lệnh train | `ea_grpo.py --train --arm <arm>`, cùng tham số như lượt SA |
| thư mục output | theo bảng mục 3 |
| dataset | `<user>/ea-grpo-v1`, kèm `<user>/grpo-luoi-script` như cũ |
| dòng theo dõi | in thêm trung bình `ea/adv_share_navigate_back` của 10 bước gần nhất, dòng `[trọng số]`, và dòng `[RB]` gần nhất |

Biến môi trường:

- `ARMS`: đúng 2 arm, ngăn bằng dấu phẩy;
- `SEED`;
- `CAT_H` (dùng 11);
- `DS_THEM`: dataset điểm lưu của phiên trước, để chạy tiếp.

### 4.4 Builder kernel chấm DEV: tệp mới `_bundles/ea_dev/make_k.py`

Chép từ `_bundles/sa3_dev/make_k.py`, sửa ba chỗ:

1. **Thêm bảng adapter mới**, gốc là biến môi trường `CK_EA`.
   - Ánh xạ tên mô hình → thư mục: `m0t4` → `ea_match_101` · `ea` → `ea_ea_101` · `arpb` → `ea_arpb_101` · `rbpb` → `ea_rbpb_101` · `arrb` → `ea_arrb_101` · `chrfr` → `ea_chrf_101` · `eac` → `ea_eac_101`.
   - Tên `<tên>_ck<N>` lấy adapter từ `CK_EA/<thư mục>/checkpoint-N/`.
   - **Tra bằng khoá chính xác:** phần trước "_ck" cuối cùng phải bằng đúng khoá. Không dùng "bắt đầu bằng", vì `ea`, `eac`, `arpb`, `arrb` có tiền tố chung.
   - Các tên cũ (`sftcont`, `sa_ckN`, `chrf_ckN`, `match_ckN`) giữ cách xử lý cũ.
2. Assert `adapter_model.safetensors` tồn tại trước khi chép.
3. Đổi tên dataset `sa3-dev-v3` thành `ea-dev-v3` ở cả ba chỗ.

Output giữ dạng cũ: `sa3_dev_out.zip`, gồm `dev_<mô hình>.jsonl` và `score/score_dev_<mô hình>_raw.jsonl`.

---

## 5. Phép thử chấp nhận (CPU, bắt buộc trước khi đẩy GPU)

### 5.1 `ea_grpo.py --selftest`

Dùng hàm SPICE giả khi cần. Không gọi Java.

1. **AR = MATCH ngoài nhánh định tuyến.** Gold tap "Click on the Settings icon" (click) và gold wait "Wait for the page to load". Với mỗi câu trong {"Click on the Settings icon", "Swipe up on the screen", "Go back", "Tap the search bar"} và s thuộc {0; 0,37; 1}: reward AR **bằng đúng** SPICE-MATCH.
2. Câu rỗng ⇒ 0, ở mọi arm.
3. **Back.** Gold "Go back to the previous page":
   - "Go back to the previous screen" (s = 0, c = 0,79) ⇒ 1,0;
   - câu y hệt gold ⇒ 1,0;
   - "Click on the back arrow at the top left" ⇒ 1,0;
   - "Click on the close icon" ⇒ 0.
4. **Scroll.** Gold "Scroll down to view more":
   - "Scroll up" (c = 0,3) có reward lớn hơn "Click on the menu", và câu sau = 0;
   - câu y hệt gold ⇒ 1,0.
5. **Trọng số B.** Từ 616 click + 6 long_press + 135 scroll + 85 open_app + 70 wait + 49 input_text + 39 navigate_back phải ra đúng bảng mục 2.7. Advantage [1; −1; 0,5] của [click, navigate_back, scroll] ⇒ [1; −3; 0,5 × 2,1465].
6. **Lô giả không RB.** SPICE giả trả f = 0,5 cho mọi câu. 4 câu ["Click on the Settings icon", "", "Go back to the previous screen", "Click on the menu"], gold lần lượt [tap, tap, back, back]:
   - câu 2 = 0; câu 1 = SPICE-MATCH(0,5);
   - arm `AR+B`: câu 3 = 1,0, câu 4 = 0;
   - arm `MATCH`: câu 3 = câu 4 = SPICE-MATCH(0,5);
   - `LAST["r"]` bằng output.
7. **CHRF.** Với 4 câu và gold của phép thử 6:
   - reward bằng đúng output của `sa3_grpo.lam_thuong("chrF")`;
   - câu rỗng = 0;
   - hàm SPICE giả ném lỗi nếu bị gọi.
8. **AR-chrF** (reward nền của `EAC`, trước RB và B): gold tap ⇒ bằng CHRF; lặp lại phép thử 3 và 4, phải ra cùng kết quả.
9. `referent()` cho đúng 25 ví dụ sau, so khớp tuyệt đối từng ký tự:

   | # | câu | kết quả |
   |---|---|---|
   | 1 | Click on the settings icon at the top right corner | `setting` |
   | 2 | Click on the Setting icon in the top right corner | `setting` |
   | 3 | Click on the tab "Explore". | `explore` |
   | 4 | Click on the Explore tab. | `explore` |
   | 5 | Click on the Community tab at the bottom of the screen | `community` |
   | 6 | Tap on Month option | `month` |
   | 7 | Select the month option | `month` |
   | 8 | Go back to the previous screen | `ACT:back` |
   | 9 | Swipe up to see more | `ACT:scroll` |
   | 10 | (chuỗi rỗng) | `∅` |
   | 11 | to view the results,click the search icon in the lower right corner of the keyboard screen | `search` |
   | 12 | Click onto the profile picture | `profile picture` |
   | 13 | Click on the first image of the google photos | `first image` |
   | 14 | Click on the Tabs option | `tab` |
   | 15 | Turn on the Wi-Fi toggle | `wi fi toggle` |
   | 16 | Long press on the message from John | `message` |
   | 17 | Open the Settings app | `ACT:open_app` |
   | 18 | Type hello in the search bar | `ACT:type` |
   | 19 | Click the button which says OK | `∅` |
   | 20 | Select Don't allow | `don't allow` |
   | 21 | Please tap on the next button | `∅` |
   | 22 | Click on Options | `∅` |
   | 23 | Clicked on the item | `clicked` |
   | 24 | Double tap the photo to zoom | `photo to zoom` |
   | 25 | Choose the 2nd address | `2nd addres` |

10. **RB trên nhóm giả.** Reward nền [0,9; 0,5; 0,7; 0,1; 0,3; 0,3; 0,6; 0,0], lớp [a, a, a, b, b, c, c, ∅] ⇒ sau RB [0,7; 0,7; 0,7; 0,2; 0,2; 0,45; 0,45; 0,0], sai số 1e-9.
11. **Tương đương giữa các arm.** Dựng một lô giả có 2 key, mỗi key đúng 8 câu: một câu nhắc chạm và một câu nhắc back. Dùng SPICE giả. Kiểm:
    - `EA`: key back bằng `AR+B`; key chạm bằng RB của SPICE-MATCH;
    - `RB+B`: key chạm bằng RB của SPICE-MATCH; key back bằng `MATCH`;
    - `ARRB`: reward bằng đúng `EA` (chỉ khác ở advantage);
    - `EAC`: key chạm bằng RB của chrF; key back bằng AR-chrF.
12. **Chốt chặn gom nhóm:**
    - một lần gọi có key xuất hiện khác 8 lần ⇒ STOP;
    - thiếu `key` trong kwargs ở arm có RB ⇒ STOP.

### 5.2 `ea_grpo.py --replay --repo <repo>`, phải ra đúng số

**Đầu vào:**

- `runs/sa_spice_v3/split/train_v3.jsonl`;
- `runs/sa_spice_v3/mau_k1/mau_{0,1}.jsonl`: trường `mau` là 8 câu;
- `runs/sa_spice_v3/screen/out/sa3_screen_buoc.jsonl`: `R[0]` là greedy, `R[1..8]` là 8 mẫu; mỗi phần tử có `R["SPICE-MATCH"]`, `R["SA-SPICE-v3"]`, `R["chrF"]`;
- `runs/sa_spice_v3/cham_k2/{k0123,k45678}/score/score_k{k}_raw.jsonl`: `executable` của mẫu thứ k, k = 1…8.

**Cách làm:**

1. Với mỗi mẫu, dựng lại:
   - s = (R_SPICE-MATCH − 0,1 + d) / 0,8;
   - c = R_chrF + d nếu R_chrF > 0, ngược lại c = 0.
2. Tính lại SPICE-MATCH, assert **0 câu lệch** so với tệp.
3. Tính reward mọi arm theo mục 2 (gồm RB và referent).
4. **Concordance bước chạm.**
   - Lấy 622 câu nhắc có action_type thuộc {click, long_press} **và** có toạ độ (`"x"` trong `action`).
   - Với mỗi câu nhắc, gọi `sa3_reward_screen.group_stats(R, E)`, trong đó R là 8 reward của arm và E là 8 giá trị exec của mẫu 1…8. Hàm trả số cặp (một câu exec = 1 với một câu exec = 0) và số thắng (hoà tính 0,5).
   - **Cộng dồn** số thắng và số cặp qua cả 622 câu nhắc, rồi chia.
5. **Bảng nhóm định tuyến.** Với mỗi loại back, scroll, open_app, input_text:
   - Lấy câu nhắc có gold đáng tin (`trusted`) và trong 8 mẫu có ít nhất một câu đúng loại lẫn một câu khác loại.
   - "Đúng loại" theo định nghĩa ở mục 2.3, câu phải khác rỗng. "Khác loại" là **mọi câu còn lại**, kể cả câu `classify` trả None và câu rỗng.
   - Advantage của câu = (R − trung bình nhóm) / (độ lệch chuẩn quần thể của nhóm + 1e-4).
   - Cộng dồn qua mọi nhóm của loại đó:
     - số nhóm;
     - số câu đúng loại có advantage âm / tổng câu đúng loại;
     - tổng advantage của câu đúng loại (một chữ số thập phân);
     - AUC = (số cặp đúng–khác mà R đúng > R khác, hoà tính 0,5) / tổng số cặp. Cặp gộp qua mọi nhóm, ba chữ số.
6. **Tỉ phần |advantage| theo loại**, trên cả 1.000 câu nhắc.
   - Với mỗi câu nhắc, tổng |advantage| của 8 mẫu (công thức như trên) cộng vào loại của câu nhắc. Loại gồm tap (click + long_press), scroll, open_app, wait, input_text, navigate_back.
   - Tỉ phần tự nhiên = tổng của loại / tổng mọi loại.
   - Tỉ phần ×w = (w_k × tổng của loại) / Σ(w × tổng).
   - std0 = số câu nhắc có tổng |advantage| < 1e-9.
   - In một chữ số thập phân.

**Phải ra.** Các dòng không chứa RB phải khớp tuyệt đối. Dòng có RB (`RB`, `EA`, `EAC`) dung sai concordance ±0,003, tỉ phần ±0,1.

```text
SPICE-MATCH dựng lại khớp 100% · câu nhắc tap AR ≠ MATCH: 0 · ARC ≠ chrF: 0 · EA ≠ RB (tap): 0 · EA ≠ AR (không tap): 0
tap concordance: MATCH 0.6766 · SA-SPICE-v3 0.7708 · AR 0.6766 · chrF 0.7941 · ARC 0.7941 · RB 0.7135 · EA 0.7135 · EAC 0.8179
navigate_back  MATCH 22 nhóm 37/120 · 36.9 · 0.786 | SA 36/120 · 53.3 · 0.948 | chrF 32/120 · 53.7 · 0.936 | AR 0/120 · 72.5 · 1.000
scroll         MATCH 66 nhóm 91/289 · 84.7 · 0.720 | SA 81/289 · 160.2 · 0.964 | chrF 94/289 · 128.6 · 0.871 | AR 12/289 · 205.0 · 1.000
open_app       MATCH 23 nhóm 3/137 · 70.3 · 0.996  | SA 6/137 · 70.2 · 1.000   | chrF 15/137 · 58.5 · 0.928 | AR 1/137 · 71.7 · 1.000
input_text     MATCH 16 nhóm 30/89 · 30.6 · 0.840  | SA 27/89 · 41.2 · 0.983   | chrF 29/89 · 31.2 · 0.857 | AR 5/89 · 49.4 · 1.000
tỉ phần |adv| tự nhiên→×w (std0):
  MATCH tap 71.2→50.7 · scroll 10.8→16.4 · open_app 4.7→9.0 · wait 3.3→2.3 · input_text 6.0→12.7 · back 4.1→8.8 · std0 173
  SA    tap 68.4→47.2 · scroll 11.0→16.3 · open_app 7.8→14.5 · wait 3.3→2.3 · input_text 5.6→11.6 · back 3.9→8.2 · std0 91
  chrF  tap 68.5→47.3 · scroll 11.0→16.3 · open_app 7.9→14.7 · wait 3.1→2.1 · input_text 5.5→11.3 · back 4.0→8.2 · std0 94
  AR    tap 69.1→48.2 · scroll 11.2→16.8 · open_app 7.8→14.7 · wait 3.2→2.2 · input_text 5.5→11.5 · back 3.1→6.6 · std0 139
  ARC   tap 69.6→48.8 · scroll 11.0→16.6 · open_app 7.9→15.0 · wait 3.2→2.2 · input_text 5.3→11.0 · back 3.0→6.3 · std0 105
  RB    tap 67.2→46.0 · scroll 12.3→18.0 · open_app 5.3→9.8 · wait 3.7→2.6 · input_text 6.8→14.0 · back 4.7→9.6 · std0 255
  EA    tap 65.0→43.5 · scroll 12.8→18.3 · open_app 8.8→16.0 · wait 3.6→2.4 · input_text 6.3→12.6 · back 3.6→7.2 · std0 221
  EAC   tap 65.1→43.7 · scroll 12.7→18.2 · open_app 9.1→16.5 · wait 3.6→2.4 · input_text 6.0→12.2 · back 3.5→7.0 · std0 196
```

Ánh xạ dòng ↔ arm:

- MATCH = arm `MATCH`;
- AR = reward của `AR+B`;
- RB = reward của `RB+B`;
- EA = reward của `EA` và `ARRB`;
- chrF = arm `CHRF`;
- EAC = arm `EAC`;
- SA và ARC chỉ là dòng đối chiếu.

**Lệch bất kỳ số nào thì không đẩy GPU.** Sửa mã trước. Nếu đã làm đúng từng bước mà vẫn lệch, dừng và báo user, kèm số mình ra và số đích.

---

## 6. Các bước chạy

### 6.1 Pha 0 (CPU)

1. Viết mã mục 4.
2. Chạy selftest và replay. Dán nguyên văn output vào báo cáo.
3. Tính md5 của `ea_grpo.py` và tệp `referent`, ghi vào báo cáo.
4. Báo user, chờ duyệt GPU.

### 6.2 Pha 1: train G1′

Hai kernel T4×2, chạy song song trên hai tài khoản nếu đủ hạn mức. Đẩy bằng `--accelerator NvidiaTeslaT4`.

| kernel | ARMS | SEED | CAT_H |
|---|---|---|---|
| A | `MATCH,EA` | 101 | 11 |
| B | `AR+B,RB+B` | 101 | 11 |

- Tạo dataset `ea-grpo-v1` trước. Lần sau cập nhật bằng `datasets version`, không `create` lại.
- 500 update mất khoảng 22 giờ, nên mỗi kernel cần khoảng 2 phiên. Phiên sau: tải output, tạo dataset điểm lưu, dựng kernel mới với `DS_THEM` trỏ vào dataset đó để chạy tiếp từ điểm lưu mới nhất.

**Kiểm log mỗi phiên, mọi arm:**

- `[trọng số]`: `BẬT` ở `EA`, `AR+B`, `RB+B`; `tắt` ở `MATCH`.
- `[RB]` xuất hiện ở `EA` và `RB+B`, không xuất hiện ở `MATCH` và `AR+B`.
- `[LoRA mới] … 14.966.784`.
- `[chặn NaN]`.
- Khi chạy tiếp: `[tiếp từ] checkpoint-N` và `[nạp default] |lora_B| 0 → x > 0`.
- Arm có AR (`EA`, `AR+B`) có số câu định tuyến > 0; `MATCH` và `RB+B` bằng 0.
- `ea/adv_share_navigate_back` ở arm có B nằm khoảng 0,06–0,10.

Gặp NaN/Inf, adapter không gắn, thiếu điểm lưu, hoặc STOP ở chốt chặn gom nhóm: chạy lại y nguyên arm đó sau khi sửa nguyên nhân, và ghi vào README.

### 6.3 Pha 2a: chấm DEV-v3, phần một

Dùng builder mục 4.4. Hai kernel, mỗi kernel 2 mô hình:

- kernel a: `ea_ck300`, `ea_ck400`;
- kernel b: `ea_ck500`, `m0t4_ck400`.

**DỪNG.** Lưu kết quả (mục 8), báo user. Chat phân tích áp luật mục 7 và trả về N.

### 6.4 Pha 2b: chấm DEV-v3, phần hai (sau khi có N)

Một kernel: `arpb_ckN`, `rbpb_ckN`. Thêm `m0t4_ckN` nếu N ≠ 400 (khi đó thành 2 kernel).

**DỪNG**, báo user.

---

## 7. Luật đọc DEV — cho chat phân tích (khoá 13/12, trước khi có số)

Mọi phép so trên DEV-v3, mốc SFT-cont (back 84/104). Áp cho `EA` ở ck300/400/500:

- **Khả thi:**
  - KL trượt ≤ 0,10;
  - bước không chạm toàn bộ tụt ≤ 3 điểm so SFT-cont;
  - scroll + back gộp tụt ≤ 5.
- **Đi tiếp:**
  - back ≥ 72/104;
  - bước không chạm toàn bộ tụt ≤ 2;
  - exec chạm ≥ exec `m0t4_ck400` − 0,5.
- **N** = điểm sớm nhất đạt cả hai nhóm điều kiện, có exec ≥ max − 1 SE (bootstrap cụm episode). Ghi md5 adapter ở N.
- **Báo thêm, không làm ngưỡng:** `EA` − `m0t4` exec chạm trên DEV; độ đo văn bản.

**Kết luận:**

| kết quả | việc tiếp |
|---|---|
| Có N | chấm pha 2b, rồi xin user duyệt G2′ |
| Không điểm nào đạt, back cao nhất ≤ 64/104 | dừng G2′, báo kết quả âm |
| Back 65–71, hoặc trượt exec hay bước không chạm | user quyết |

Luật cho CONFIRM-v3 (H1–H4) và phép thử lưới đã khoá ở file `DEEP_RESEARCH_HUONG_DONG_GOP_MO_HINH_13_12_2026.md`, mục 7. Sẽ chép vào ACTION của pha sau.

---

## 8. Lưu kết quả

Đặt vào repo theo cấu trúc dưới đây. **Không** đưa trọng số (`*.safetensors`, `optimizer.pt`) vào repo; giữ trên Kaggle dataset hoặc ổ máy.

- `runs/ea_grpo/g1/train/<thư mục arm>/`:
  - `ea_manifest.json`;
  - `train.log`, gộp log mọi phiên theo thứ tự;
  - `checkpoint-{300,400,500}/trainer_state.json`.
- `runs/ea_grpo/g1/dev/`:
  - mọi `dev_<mô hình>.jsonl`;
  - `score/score_dev_<mô hình>_raw.jsonl`;
  - log các kernel chấm.
- `runs/ea_grpo/g1/README.md`, ghi:
  - tên kernel và tài khoản;
  - ngày chạy, số phiên;
  - mọi sự cố hoặc lượt chạy lại;
  - md5 `ea_grpo.py` và tệp `referent`;
  - mọi chỗ lệch so với file này.

Sau đó báo user commit (agent không chạy git). Câu lệnh gợi ý cho user: `git add runs/ea_grpo harness/ea_grpo.py harness/ea_referent.py _bundles/ea_grpo _bundles/ea_dev && git commit -m "EA-GRPO G1′: mã, train, DEV" && git push`

---

## 9. Không được làm

- Sửa tệp có sẵn của repo (kể cả các tệp khuôn ở mục 4).
- Đổi hằng số, công thức, luật `referent`, seed hay cấu hình.
- Chạy arm ngoài pha được giao; chấm CONFIRM-v3 hay tập kiểm.
- Phân tích kết quả, chọn điểm lưu, chọn arm, hay kết luận arm nào tốt.
- Nới chốt chặn gom nhóm để "cho chạy được"; tự đổi số đích replay.
- Chạy git.
- Đẩy GPU khi user chưa đồng ý.
- Dùng curl với Hugging Face.
