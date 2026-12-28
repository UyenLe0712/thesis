# -*- coding: utf-8 -*-
import hashlib, json, sys
from pathlib import Path
W = Path(__file__).resolve().parent
log = lambda n: (W / "log" / n).read_text(encoding="utf-8").strip()
kt = "\n".join(l for l in log("selftest_v2.log").splitlines() if l.startswith(("PASS", "FAIL", "BLOCKED", "[selftest]")))
MA = ["reference_z1.py", "z1.py", "z1_data.py", "z1_model.py", "z1_qwen.py", "z1_score.py", "z1_sum.py", "z1_fake.py", "z1_test.py", "kiem_that.py", "kaggle_b/make_nb.py", "chan_doan_raster.py", "kiem_raster_that.py", "doc_lap_b.py"]
sha = lambda p: hashlib.sha256((W / p).read_bytes()).hexdigest()
B = W / "kaggle_b/out_v2"
K = json.loads((B / "z1_b/tong_ket.json").read_text(encoding="utf-8"))
TJ = json.loads((B / "z1_b/train.json").read_text(encoding="utf-8"))
vn = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
A4 = ("BASE", "XY", "VIS", "SHUFFLE")
COT = (("g", "ép G trúng G"), ("d", "ép D trúng D"), ("pair", "**PairHit**"), ("dao", "đảo ngược"), ("ngoai", "ngoài cả hai"), ("doi_cau", "câu G khác câu D"), ("doi_loai", "đổi loại thao tác"))
def bang(n):
    o = K[n]
    return (f"**{n}**, n = {o['n']}\n\n| nhánh | " + " | ".join(c for _, c in COT) + " |\n|" + "---|" * (len(COT) + 1) + "\n" +
            "\n".join(f"| {a} | " + " | ".join(f"{o['dem'][a][f]} ({vn(o['nhanh'][a][f])})" for f, _ in COT) + " |" for a in A4))
def ktc(n):
    o = K[n]
    f = lambda q: f"{vn(o[q][0])} [{vn(o[q][1])}; {vn(o[q][2])}]"
    return f"| {n} | {o['n']} | {o['VIS-XY'][3]} | {f('VIS-XY')} | {o['VIS-XY được/mất'][0]}/{o['VIS-XY được/mất'][1]} | {f('VIS-SHUFFLE')} | {o['VIS-SHUFFLE được/mất'][0]}/{o['VIS-SHUFFLE được/mất'][1]} |"
NH = [n for n in K if isinstance(K[n], dict) and "nhanh" in K[n]]
def hoc(w):
    v, e = TJ[w], {}
    for l in v["log"]:
        e.setdefault(l["ep"], []).append(l)
    ls = [sum(x["loss"] * x["n"] for x in e[i]) / sum(x["n"] for x in e[i]) for i in sorted(e)]
    c = v["ce_tf_giu_lai"]
    return (f"| {w} | {v['n_hoc']} | {v['buoc']} | " + " → ".join(vn(x, 4) for x in ls) + f" | {100 * sum(x['dh'] / x['h'] for x in e[2]) / len(e[2]):.3f}% | ".replace(".", ",") +
            f"{vn(c['nen'], 4)} / {vn(c['G'], 4)} / {vn(c['D'], 4)} / {vn(c['SHUFFLE_G'], 4) if 'SHUFFLE_G' in c else '-'} | `{v['sha'][:16]}` |")
o = f"""Z1-2712-v1 | pha B (gồm cả A) | XONG B, DỪNG: {" · ".join(K["doc_ket_qua"])} | GPU Kaggle T4×2, 58,5 phút | dữ liệu thật đã đọc: TRAIN-v3, câu và điểm k0–k8, descriptor bước chạm TRAIN, trace RW1 | có cập nhật trọng số: 10 đầu nhỏ (5 fold × VIS, XY), nền đóng băng | DEV/test/CONFIRM: không

# Kết quả Z1: đích ẩn dùng chung cả câu, thử bộ sinh một vùng

## 1. Kết quả chính

**`NO_VISUAL_EVIDENCE`, chưa vượt cả `XY` lẫn `SHUFFLE`.** Trên toàn bộ L (142 cặp, 97 package), PairHit bằng **0/142 ở cả bốn nhánh**. Hiệu VIS − XY = 0,00 [0,00; 0,00], VIS − SHUFFLE = 0,00 [0,00; 0,00].

{bang("L")}

Mỗi ô là số cặp (phần trăm). Điều quan sát được:

- **Ép sang D không kéo câu sang D.** Khi ép D, câu của `VIS` trỏ trúng D 2/142 cặp, bằng đúng câu nền, trong khi vẫn trúng G ở 125/142.
- **Đầu `VIS` có làm đổi chữ nhưng không đổi đích.** Khi ép D, 39/142 câu khác câu nền; trong 39 câu đó 36 câu vẫn trỏ vào G, 3 câu ra ngoài cả hai hộp, không câu nào vào D.
- **`SHUFFLE` cũng đổi câu** ở 15/142 cặp (VIS 29/142), nên phần đổi chữ này không chứng tỏ mô hình đọc đúng vùng.

KTC [0; 0] là do không có cặp nào khác nhau để lấy mẫu lại, **không** có nghĩa là đo chính xác tuyệt đối. Với 0/142, cận trên một phía 95% của PairHit thật khoảng 2,1% nếu coi các cặp độc lập; L có cụm theo package nên cận thật rộng hơn.

### Được phép kết luận tới đâu

- Với đúng cấu hình đã duyệt (hạng 16, lr 3e-4, 3 epoch, chỉ học với G), phần dư đặt trước LM head **không điều khiển được đích của câu**.
- **Chưa** kết luận được rằng kiến trúc này không thể làm được. Hai dấu hiệu dưới đây cho thấy lượt học yếu, nên không tách được "không học được" khỏi "học chưa đủ":
  - `XY` gần như chưa học: |delta_h|/|h| khoảng 0,01%, loss đứng yên, 3/142 câu ép G và 2/142 câu ép D khác câu nền. Vì vậy `XY` ở lượt này gần trùng `BASE`, là nhánh so sánh yếu. `VIS` vẫn không vượt được nó.
  - `VIS` có học trên tập học (loss giảm khoảng 6% sau 3 epoch) nhưng **không chuyển sang fold giữ lại**: CE của câu chuẩn trên L là 0,5280 khi không có đầu, 0,5330 khi ép G, 0,5308 khi ép D, 0,5294 với `SHUFFLE`. Ép đúng vùng G không làm câu chuẩn dễ sinh hơn ép vùng D.
- Điểm thứ hai nặng hơn: nếu đầu đọc đúng vùng thì CE giữ lại khi ép G phải thấp hơn khi ép D, và điều đó không xảy ra.
- Một lý do có thể, chưa kiểm [suy]: tập học luôn ép G và nền đã thường nói về G, nên loss không buộc đầu phải nghe theo vùng.

BASE có PairHit = 0 theo cấu trúc (một câu không thể trúng cả hai hộp rời nhau), nên không dùng BASE làm bằng chứng.

## 1b. Bảng đầy đủ của pha B

### PairHit theo nhóm

KTC95 lấy mẫu lại theo package, 10.000 lần, seed 2712. "Được/mất" là số cặp chỉ VIS trúng và số cặp chỉ nhánh kia trúng.

| nhóm | n | package | VIS − XY | được/mất | VIS − SHUFFLE | được/mất |
|---|---|---|---|---|---|---|
{chr(10).join(ktc(n) for n in NH)}

Nhóm "nền không đạt Exec cũ" (34 cặp) tách sau khi đo. Nhóm "hint G" là phần tôi thêm ngoài ACTION.

{(chr(10) * 2).join(bang(n) for n in NH if n != "L")}

### Học

Loss là CE trung bình của từng epoch trên tập học. CE giữ lại tính với tiền tố câu chuẩn cho sẵn, sau khi chốt trọng số, không dùng để chọn gì; thứ tự: không có đầu / ép G / ép D / SHUFFLE ép G.

| đầu | bước học | lần cập nhật | loss theo epoch | delta_h/h, epoch cuối | CE giữ lại | SHA-256 điểm lưu |
|---|---|---|---|---|---|---|
{chr(10).join(hoc(w) for w in TJ)}

### Kiểm tính hợp lệ của lượt chạy

- Đủ 852/852 câu, không khoá trùng, không câu rỗng, cả 852 câu kết thúc bằng EOS. Đủ 209/209 cặp (ảnh, câu) duy nhất có điểm: 161 điểm cũ, 48 điểm mới; hai tiến trình gọi lại 40 cặp cũ, lệch 0.
- Probe 9/9 khoá: ID sinh thường, ID khi đầu bằng 0 và ID của trace RW1 trùng nhau.
- PairHit bằng 0 ở mọi nhánh trông giống lỗi đường ống nên tôi kiểm thêm: `doc_lap_b.py` đếm lại từ tệp câu và tệp điểm, không dùng `z1_sum.py` hay `z1_model.py`, ra cùng số; `summarize` chạy lại trên máy cho `tong_ket.json` trùng từng byte với bản Kaggle; các nhánh thật sự sinh câu khác nhau; phép tráo của `SHUFFLE` đổi vector gộp ở mọi cặp. Trên dữ liệu giả, cùng đường ống này cho `VIS` 100% (mục 4), tức bộ đếm có khả năng báo dương.
- Rò nhãn: học và giữ lại không chung package (kiểm lại lúc học từng fold); bộ sinh chỉ nhận ảnh, mục tiêu, lịch sử và vùng ép; bộ trỏ chỉ nhận ảnh và câu.

```
{log("doc_lap_b.log").split("VIS, các bước")[0].strip()}
```

### Lượt đầu hỏng và phép kiểm đã thay

Lượt đẩy lần một (đẩy 27/12, đọc 28/12) dừng ở khoá đầu của probe với `INVALID_BASELINE`, trước khi học. Lỗi nằm ở **phép kiểm thứ tự ô do tôi tự thêm**: đổi pixel một ô rồi đòi vector ô đó đổi mạnh nhất. Điều đó sai trên mô hình thật vì attention lan thay đổi sang ô khác. Ở cùng khoá, ID vẫn trùng trace và LM head lệch 0.

Tôi chạy tháp ảnh gốc trên CPU với chính ảnh bị báo lỗi: hoán vị cả 1.272 ô đầu vào thì đầu ra hoán vị y hệt, lệch 0. Phép kiểm mới bỏ tạm 32 khối của tháp ảnh, đòi đúng cả 5/5 ô, hoán vị mọi ô lệch không quá 1%, và độ sáng ô tương quan với ảnh gốc từ 0,99; nó bắt được hai kiểu thứ tự sai dựng sẵn trong kiểm thử. Ở lượt hai: 5/5, lệch 0, tương quan 1,0000 trên cả 9 khoá. Selftest 26/26 trên Transformers 5.14.1 (máy nhà) và 5.20.2 (bản của kernel).

Chỉ hàm `raster` và chỗ gọi nó trong `z1_qwen.py` thay đổi, cùng ca kiểm thử tương ứng. Cấu hình học, dữ liệu, tiêu chí đọc kết quả giữ nguyên, và thay đổi này có trước khi có bất kỳ số nào của Z1.

### Thời gian và chi phí

Transformers 5.20.2, PEFT 0.21.2, Torch 2.11.0+cu130, Tesla T4, FP16. Đỉnh VRAM 8,75 GiB. Tổng 58,5 phút (theo mốc ghi mỗi phút: trích 25 phút, học khoảng 1 phút, sinh 18 phút, chấm 3 phút). Hạn mức GPU của tài khoản tăng từ 1,35 lên 2,33 giờ; 0 đồng.

### Chưa đo

- Kết quả với lr lớn hơn, nhiều epoch hơn, hoặc học có cả D: CHƯA ĐO, ngoài phạm vi duyệt.
- Độ dịch logit do đầu gây ra tại vị trí hai đích tách nhau: CHƯA ĐO.
- Hạt giống khác, DEV, test: CHƯA ĐO.

## 2. Đối chiếu §2

Lệnh: `python -B -I reference_z1.py REPO`

```
{log("reference.log")}
```

Lệnh: `python -B z1.py audit --repo REPO --out WORK/audit` (cài lại bằng số hữu tỉ, không quét từng ô)

```
{log("audit.log")}
```

Lý do một bước chạm không vào P: chạm giữ 6, không có descriptor 4, hộp G hỏng 1, NaN nền FP16 1 (khoá 638:0). `audit/audit.json` có hash đầu vào, danh sách khoá từng tập, danh sách học/giữ lại từng fold; không có văn bản của bản ghi.

Số "135 thuộc nhóm 136 bị chặn bởi biên RW1" trong ACTION: CHƯA ĐO lại, không dùng cho Z1.

## 3. Kiểm thử §4

Lệnh: `python -B z1.py selftest --device cpu --repo REPO`

```
{kt}
```

## 4. Đường B trên dữ liệu giả

Dữ liệu giả dùng lr 0,02 và 40 epoch, khác cấu hình thật, vì mục đích là xem đường ống có phân biệt được `VIS` với `XY` và `SHUFFLE` hay không. **Các số dưới đây không nói gì về Qwen.**

```
{log("summarize.log")}
```

## 5. Kiểm đường dữ liệu thật, không nạp mô hình

```
{log("kiem_that.log")}
```

Câu nền trùng câu chuẩn (không kể hoa thường, dấu chấm cuối): 141/610 trên P, 37/142 trên L. SFT-cont đã học trên chính 1.000 câu nhắc này, nên chỉ được gọi là ngoài fold của đầu mới.

## 6. Quyết định khi cài, cần người phân tích biết

1. **Khối Python §2 chép từ ảnh chụp**, vì tôi chỉ nhận được ảnh. Ảnh đủ khối, và cả 10 dấu kiểm khớp nên coi là đúng nguyên văn về mặt kết quả.
2. **CE học trên logits thô** `LM_head(h + delta_h)`, chưa qua repetition penalty. Khi sinh, repetition penalty 1,05 áp sau phần dư, một lần.
3. **Câu chuẩn được `strip()`** rồi nối `<|im_end|>`, giống dữ liệu SFT; ký tự xuống dòng sau đó không phải nhãn. 62/1.000 câu gốc có khoảng trắng thừa.
4. **Khi sinh:** logits nền FP16 giữ nguyên rồi cộng phần dư tính FP32, để đầu tắt trùng tuyệt đối với trace cũ. **Khi học:** cả hai phần tính FP32. Hai cách lệch nhau cỡ sai số FP16.
5. **`BASE` dùng lại câu của trace RW1** sau khi probe xác nhận trùng ID trên 9 khoá, không sinh lại đủ 142 câu.
6. **Điểm UGround cũ** chỉ dùng lại khi gọi lại 20 cặp và trùng cả 20; lệch một cặp thì chấm mới toàn bộ.
7. **Probe kiểm thứ tự ô** trên mô hình thật là phần tôi thêm. Bản đầu sai và đã thay, xem mục 1b.
8. **Đo thêm ngoài ACTION:** CE teacher forcing trên L giữ lại (nền, G, D, SHUFFLE), tính sau khi chốt trọng số, không dùng để chọn gì. Bảng tổng kết có thêm nhóm "hint G".
9. **Loại thao tác** của câu lấy từ `canon_action(strict_back=True)` trong `harness/metric_exec.py`.
10. Trước khi đọc tới lệnh cấm git, tôi đã chạy `git status` và `git ls-files` một lần, chỉ đọc. Sau đó không chạy `git` hay `gh`. Không sửa tệp nào trong REPO; hai tệp zip ảnh chụp ở gốc REPO xoá theo yêu cầu của người dùng.

Liên hệ các hướng đã dừng: PATA-C1, FGRB và TAGE cũng đưa vị trí vào câu và không cho kết quả. Z1 khác ở chỗ cộng phần dư ngay trước LM head, học CE toàn câu theo vùng, và đo bằng cặp can thiệp G/D có nhánh `XY` với `SHUFFLE` để so.

## 7. Lệnh đã chạy ở B

Một notebook Kaggle riêng tư, dựng bằng `kaggle_b/make_nb.py`, dùng dataset riêng tư 27 tệp (47 MiB) và dataset riêng tư đã có `sa3-mau-train-v3`. Hai mô hình tải từ Hugging Face trong kernel, khoá theo revision; sáu tệp của Qwen so hash với bản trên máy.

```
z1.py pilot --stage probe   --approved-probe ...           # B1
z1.py pilot --stage extract --approved-b ...               # trích trên P
z1.py pilot --stage train   --approved-b --resume ...      # B2: 5 fold × VIS, XY
z1.py pilot --stage gen     --approved-b --resume --shard i/2 ...   # B2: 852 câu
z1.py score --approved-score --shard i/2 ...               # B3: UGround
z1.py summarize --repo REPO --run WORK/z1_b
```

## 8. Cần người dùng quyết

1. **Dừng Z1 hay thử tiếp.** Theo quy tắc của ACTION, kết quả này không mở bước bộ chọn đích (§6).
2. Nếu muốn thử tiếp thì phải là một ACTION mới, có duyệt riêng. Hai điểm lượt này để lại: chỉ học với G không buộc câu nghe theo vùng, và `XY` ở lr 3e-4 gần như không học nên chưa phải nhánh so sánh tốt.
3. **Có ghi Z1 (và RW1) vào `report/HUONG_DA_THU.md` không.** ACTION cấm sửa repo nên tôi chưa ghi.

## Phụ lục A. SHA-256 của mã

```
{chr(10).join(sha(m) + "  " + m for m in MA)}
```

## Phụ lục B. Mã nguyên văn

""" + "\n".join(f"### {m}\n\n````python\n{(W / m).read_text(encoding='utf-8').rstrip()}\n````\n" for m in MA) + "\nEND-OUTPUT-Z1-2712-v1\n"
p = W.parent / "OUTPUT_DICH_AN_CA_CAU_THU_MOT_VUNG_27_12_2026.md"
p.write_text(o, encoding="utf-8")
print(p, len(o.splitlines()), "dòng", p.stat().st_size // 1024, "KB")
