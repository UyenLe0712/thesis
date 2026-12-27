# -*- coding: utf-8 -*-
"""Ghép file bàn giao. Chạy lại khi có thêm kết quả."""
import datetime, difflib, hashlib, os, platform, sys
R, OUT = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); doc = lambda p: open(p, encoding="utf-8").read().rstrip("\n")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def diff(a, b):
    return "\n".join(difflib.unified_diff(doc(f"{R}/{a}").splitlines(), doc(f"{H}/builder/{b}").splitlines(), a, b, lineterm="", n=1))
import numpy
gio = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d/%m/%Y %H:%M")
L = f"""# OUTPUT · AR, MATCH+B 2×2 trên DEV: đã có số DEV của đủ bốn ô (một seed, ck400)

Cập nhật {gio} giờ VN, theo `ACTION_AR_MATCH_B_KIEM_CHAM_VA_BO_SUNG_2_NHANH_23_12_2026.md`. Mọi số DEV trong file này là **[DEV nội bộ, không trích vào bài]**.
Ký hiệu: SFT = SFT-cont · M = MATCH T4 · MB = MATCH+B · A = AR · AB = AR+B T4. Bốn ô GRPO dùng ck400, seed 101.

## 1. Trạng thái

| phần | trạng thái | ghi chú |
|---|---|---|
| A1. Bộ mã, manifest, SHA-256 đầu vào | ĐÃ CHẠY | bốn SHA-256 khớp; hai manifest G1 chỉ khác `arm` và `can_bang`; không thấy lượt AR hay MATCH+B nào trong REPO và trên ba tài khoản Kaggle |
| A2. Tái lập ba mốc | ĐÃ CHẠY | khớp mọi số trong ACTION, kể cả 105 / 104 / 43 / 48 và ba KTC của AB − M |
| A3. Phiếu kiểm mù | ĐÃ CHẠY phần tạo phiếu | 120 câu: 60 kiểm chung, 60 soi lỗi (đủ 10 mỗi nhóm, 5 khớp log và 5 lệch log) |
| A3. Người đọc gán nhãn | CHƯA CHẠY | **CHƯA KIỂM ĐỊNH BẰNG NGƯỜI**; AI không gán nhãn thay |
| A4. Mã train G1, selftest, replay | ĐÃ CHẠY | MD5 `d4aa9a32…` khớp manifest; 8/8 tệp mã giống bản trong `ar-spice-g1-t2-2/` |
| A4. Bản sao hai builder | ĐÃ CHẠY | notebook train chỉ có `AR,MATCH+B`; builder DEV thử bằng điểm lưu G1 thế chỗ, chưa có notebook thật |
| B. Train hai ô thiếu | ĐÃ CHẠY | người dùng duyệt chạy thử một seed ngày 23/12; hai phiên, 11,05 + 6,7 giờ GPU; cả hai nhánh dừng ở ck400 |
| C. Chấm DEV hai ô mới | ĐÃ CHẠY | xong ngày 24/12, 3,4 giờ; mỗi nhánh đủ 2.223 câu và 1.338 bước chạm có điểm; câu sinh thử trùng G1 3/3; UGround tải từ Hugging Face |

## 2. Kết quả bốn ô và mốc SFT

Đọc nhanh, tất cả là một seed trên DEV:

- **Phép so ưu tiên AB − MB trên F1 Back: −0,89 [−5,11; +4,17]**, KTC chứa 0. Khi có B, thêm AR làm tăng độ nhạy Back (+5,50) nhưng giảm độ chính xác Back (−5,89), và giảm Exec-Voronoi 1,79 điểm [−2,70; −0,92].
- A − M (AR khi không có B): F1 Back +1,61 [−2,37; +6,04]; Exec-Voronoi −1,20 [−1,99; −0,44].
- MB − M (B khi không có AR): F1 Back +3,01 [−0,54; +7,10]; Exec-Voronoi −0,37 [−1,04; +0,28].
- AB − A (B khi có AR): F1 Back +0,51 [−3,25; +5,22]; Exec-Voronoi −0,97 [−1,69; −0,31].
- Tương tác: F1 Back −2,50 [−8,00; +3,31]; mọi cột đều có KTC chứa 0.
- So với SFT, không ô GRPO nào có F1 Back cao hơn; M và A thấp hơn với KTC không chứa 0.
- Hai ô có AR đổi nhiều câu chạm thành cuộn hơn: 42 (A) và 47 (AB) bước click bị nhận là cuộn, so với 23 (M), 28 (MB) và 21 (SFT).

KTC chứa 0 không có nghĩa là hai nhánh ngang nhau. KTC chỉ tính dao động do chọn package, không tính dao động giữa các lượt train; hai lượt MATCH cùng công thức đã lệch nhau 8,04 điểm F1 Back và 1,05 điểm Exec-Voronoi (mục 4.4).

{doc(f"{H}/log/doc_2x2.md")}

Ví dụ bước M và A khác loại thao tác (câu nguyên văn, chọn tay để minh hoạ, không phải mẫu ngẫu nhiên):

| bước | mã log | câu chuẩn | M | MB | A | AB |
|---|---|---|---|---|---|---|
| (4420, 0) | navigate_back | Go back to the previous page. | Click on the camera icon at the top right corner of the screen. | Go back to the previous page | Go back to the previous screen | Go back to the previous page. |
| (3022, 0) | scroll | Swipe up on the screen | Click on the Black formal shirt to view the details of this shirt | Swipe up to view the Black formal shirt | Swipe up to view the Black formal shirt | Swipe up to view the Black formal shirt |
| (847, 0) | click | Click on the Customize option | Click on the Customize tab | Click on the Customize tab | Swipe down to view the add to cart option | Swipe down to view the add to cart option |
| (5327, 0) | click | Click on the share icon at the top right corner of the screen. | Click on the share icon at the top right corner of the screen | Click on the share icon at the top right corner of the screen | Go back to the previous page | Go back to the previous page |

M5 và M8 lấy F1 = 0 cho lớp không có câu dự đoán hoặc mã log nào, như `cham_dev.py`.

## 3. Kiểm mù bộ nhận diện

CHƯA KIỂM ĐỊNH BẰNG NGƯỜI. Phiếu chỉ có ID, câu đã che thông tin nhạy cảm, ô chọn thao tác và ba cờ. Bảng đối chiếu để ở thư mục khác. Khi có `nhan.csv`, `phieu_mu.py --doc` đối chiếu riêng bộ chấm với người đọc và log với người đọc; mẫu soi lỗi không dùng để ước lượng tỷ lệ lỗi.
Số cặp (bước, câu) đủ điều kiện mỗi nhóm: Back hệ thống/nút Back 203 · cuộn/chạm 413 · nhấn giữ 18 · mở app 245 · chạm/nhập 255 · Wait/lặp lịch sử 464.

## 4. Chuẩn bị chạy (viết trước khi train, giữ để đối chiếu)

### 4.1. Tài sản

| tài sản | tình trạng |
|---|---|
| Ảnh và OCR TRAIN, `train_v3.jsonl`, adapter S1, `sft_final`, mã | đủ; dataset riêng tư `ar-spice-v1` của lượt G1 vẫn còn trên tài khoản đã chạy G1, không phải tải lên lại. Notebook so MD5 từng tệp mã và dữ liệu |
| Ảnh và OCR DEV | đủ; dataset riêng tư `ar-dev-v3` còn trên hai tài khoản khác. Chấm DEV cùng tài khoản với train thì phải tải 1,4 GB lên |
| Java 8, SPICE, CoreNLP | như G1: Java cài bằng apt, jar CoreNLP từ dataset riêng tư có sẵn |
| Qwen2.5-VL-3B-Instruct | lấy từ Kaggle Models `qwen-lm/qwen2.5-vl/transformers/3b-instruct/2`, không qua Hugging Face. Hai trọng số và 7 tệp nhỏ trùng SHA-256 với bản Hugging Face cục bộ (revision `66285546…`); `generation_config.json` và `preprocessor_config.json` khác nên nhúng bản cục bộ. Lệch thì dừng |
| Cây trợ năng DEV | cắt từ tệp cục bộ, 1.338 mục, giống bản gốc từng byte, 4,9 MB; phải tải lên trong dataset riêng tư mới |
| UGround-V1-2B | **THIẾU**: máy này chỉ có tệp cấu hình, tìm trên Kaggle Models không thấy. G1 tải từ Hugging Face, revision `ea7109f9…` |

### 4.2. Dự toán

| đợt | G1 thực tế | hạn mức | chi phí |
|---|---|---|---|
| Train phiên 1 | 11,0 giờ T4×2, tới ck250 | 30 giờ GPU mỗi tài khoản, cả ba còn đủ 30 giờ, làm mới 07:00 ngày 26/12 giờ VN | 0 đồng |
| Train phiên 2 | 11,3 giờ, tới ck500 | như trên | 0 đồng |
| Chấm DEV hai nhánh | 3,7 giờ | như trên | 0 đồng |

Cộng khoảng 26 giờ, vừa một tài khoản trong một tuần hạn mức. Phiên 2 cần đưa điểm lưu của phiên 1 vào dataset riêng tư.

### 4.3. Khác G1

- Trọng số Qwen lấy từ Kaggle Models và bật chế độ offline; cùng SHA-256 nên không đổi mô hình. Bản offline mới kiểm phần nạp processor và cấu hình trên CPU, chưa kiểm nạp trọng số trên Kaggle.
- Notebook train vẫn cài gói qua pip và Java qua apt như G1. TRL, Transformers, PEFT bị khoá phiên bản; torch theo image của Kaggle (G1: 2.11.0+cu130), có thể đã đổi, notebook in ra để đối chiếu.
- Hai ô mới chạy sau hai ô G1 khoảng hai tuần, nên chênh AB − MB và A − M lẫn cả khác biệt giữa hai lượt chạy.

### 4.4. Điều nên biết trước khi duyệt

- M (T4) và MATCH L4 cùng công thức, cùng seed, cùng ck400 đã lệch nhau 1,05 điểm Exec-Voronoi (63,60 và 64,65), còn F1 Back lệch 8,04 điểm (71,43 và 63,39). Hai lượt này khác loại GPU, nên đây chỉ là cỡ tham khảo.
- KTC của AB − M trên F1 Back rộng khoảng ±6 điểm vì DEV chỉ có 109 bước Back. Với một seed, chênh F1 Back dưới mức đó có thể không phân định được. KTC theo package cũng không tính dao động giữa các lượt train.

### 4.5. Kiểm mã G1

```text
{doc(f"{H}/log/ar_grpo_kiem.txt")}
```

## 5. Chờ người dùng và chat phân tích quyết định

1. Đọc kết quả 2×2 ở mục 2 và quyết việc tiếp theo. File này không chọn nhánh thắng.
2. Có chạy thêm seed hay không. Một seed không tách được chênh F1 Back cỡ này khỏi dao động giữa các lượt train.
3. Thước chạm chính là Exec-Box hay Exec-Voronoi: chưa chốt trước khi có số mới. Hai thước cho cùng dấu và cùng kết luận KTC ở mọi phép so trong bảng.
4. Giới hạn Back báo thừa và mức giảm điểm chạm chấp nhận được: chưa đặt.
5. Kiểm mù bộ nhận diện: phiếu có sẵn, chưa ai gán nhãn.

## 6. Tái lập

Python {platform.python_version()}, NumPy {numpy.__version__}, chỉ CPU. `REPO` là clone, `W` là thư mục làm việc ngoài clone.

```bash
python -B REPO/_bundles/ar_b_23_12/cham_dev.py --repo REPO --khong-cu --nhanh SFT=REPO/runs/sa_spice_v3/dev/a/dev_sftcont.jsonl \\
  --nhanh M=REPO/runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl --nhanh AB=REPO/runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl --so AB-M --so AB-SFT --so M-SFT
# phụ lục A: thêm --nhanh A=NEW/dev_ar_ck400.jsonl --nhanh MB=NEW/dev_matchpb_ck400.jsonl --so AB-MB --so A-M --so AB-A --so MB-M --so A-SFT --so MB-SFT
python -B W/doc_2x2.py --repo REPO --moi NEW
python -B W/phieu_mu.py --repo REPO --tao             # và --doc nhan.csv
python -B W/builder/va.py REPO                        # dựng hai bản sao builder
REPO=REPO ARMS="AR,MATCH+B" SEED=101 CAT_H=11 python -B W/builder/make_k4_2x2.py <tài khoản> ar-spice-2x2-t2-1
REPO=REPO UGROUND=hf CK_AR=<thư mục điểm lưu mới> python -B W/builder/make_k_2x2.py <tài khoản> <tên kernel> ar_ck400 matchpb_ck400
```

| tệp | SHA-256 |
|---|---|
""" + "\n".join(f"| {t} | {sha(p)} |" for t, p in [(f"REPO/{f}", f"{R}/{f}") for f in ("runs/sa_spice_v3/split/train_v3.jsonl", "runs/sa_spice_v3/split/dev_v3.jsonl", "_bundles/ar_b_23_12/eval_action_v1.py",
      "_bundles/ar_b_23_12/cham_dev.py", "harness/ar_grpo.py", "runs/sa_spice_v3/dev/a/dev_sftcont.jsonl", "runs/ar_spice/g1/dev/dev_m0t4_ck400.jsonl", "runs/ar_spice/g1/dev/ar-dev-g1-a/dev_arpb_ck400.jsonl")]
      + [(f"W/{f}", f"{H}/{f}") for f in ("doc_2x2.py", "phieu_mu.py", "builder/va.py", "builder/make_k4_2x2.py", "builder/make_k_2x2.py")]) + f"""

Sự cố: bản sao builder DEV đầu tiên vẫn có thể tự tải cây trợ năng, vì tiến trình notebook nạp `huggingface_hub` trước khi bật offline; đã sửa bằng cách trỏ thẳng vào tệp cục bộ. Phiên train v1 dừng sau 2 phút vì `generation_config.json` của Kaggle Models khác bản G1 (có `top_k: 1`); phép so SHA-256 chặn trước khi train. Bản v2 bị đẩy nhầm với notebook cũ, chưa sửa. Bản v3 nhúng hai tệp cấu hình cục bộ và chạy hết trần 11 giờ (11,05 giờ GPU).

Kiểm log phiên 1: `ar_grpo.py` khớp MD5 G1, `prompt_keys.json` trùng G1, manifest chỉ khác `arm` và `can_bang`, kiểm hoà 3/3, mọi trọng số ở các điểm lưu hữu hạn. KL cuối / trung bình 20 bước / max: AR 0,0055 / 0,0186 / 0,0745; MATCH+B 0,0026 / 0,0049 / 0,0118.

Sự cố đã báo: `grad_norm` là nan ở bước 18 (AR), bước 4 và 8 (MATCH+B). Hệ số của GradScaler còn 32768 và 16384, bộ đếm 257 và 242, khớp với việc mỗi lần nan bộ này giảm hệ số một nửa và bỏ qua lần cập nhật đó. Lượt G1 cũng có: MATCH ở bước 57, AR+B ở bước 4, 8 và 131. ACTION yêu cầu gặp giá trị không hữu hạn thì dừng và báo, nên đã báo và hỏi; người dùng đồng ý chạy tiếp ngày 24/12.
 Dữ liệu tải lên thêm trong đợt này là điểm lưu của hai nhánh mới (hai dataset riêng tư); ảnh và câu dùng dataset riêng tư có sẵn.

Khác ACTION: phiên 2 dự kiến dừng khi cả hai nhánh có ck400 thay vì chạy tới 500 cập nhật, theo yêu cầu chạy tối thiểu của người dùng. Learning rate hằng số sau 10 bước đầu nên việc dừng sớm không đổi điểm lưu ck400. Phiên 2 đã chạy đúng như vậy: nối tiếp từ ck275 (AR) và ck250 (MATCH+B), dừng khi có ck400, hết 6,7 giờ GPU. Trọng số ck400 hữu hạn, manifest và prompt_keys khớp G1. KL trung bình 20 bước cuối của phiên là 0,0176 (AR) và 0,0098 (MATCH+B). AR có thêm một `grad_norm` nan ở bước 357; GradScaler bỏ qua bước này (scale giảm từ 32768 xuống 16384, bộ tối ưu dừng ở 398 trên 400 bước), cùng loại với các bước nan ở phiên 1. Phiên chấm DEV chạy trên tài khoản đã có sẵn ảnh DEV nên không tải lại 1,4 GB ảnh.

## Phụ lục A. Đầu ra đầy đủ của cham_dev.py cho năm nhánh

{doc(f"{H}/log/a2_cham_dev.md")}

## Phụ lục B. Mã tự viết và phần sửa builder
""" + "".join(f"\n### {f}\n\n````python\n{doc(f'{H}/{f}')}\n````\n" for f in ("doc_2x2.py", "phieu_mu.py", "builder/va.py")) \
  + "".join(f"\n### {b}, phần khác {a}\n\n````diff\n{diff(a, b)}\n````\n" for a, b in (("_bundles/ar_grpo/make_k4.py", "make_k4_2x2.py"), ("_bundles/ar_dev/make_k.py", "make_k_2x2.py")))
open(OUT, "w", encoding="utf-8").write(L); print(OUT, len(L))
