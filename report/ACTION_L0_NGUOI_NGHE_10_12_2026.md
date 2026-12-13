# ACTION L0: người nghe đóng băng có chọn được câu tốt hơn SPICE không (10/12/2026)

Cổng đầu tiên của hướng "người nghe làm tín hiệu huấn luyện" (`report/338` §4). Chỉ suy luận, không train.
Mọi số ở đây là **[val]** trên C1 (249 bước chạm của `val_cham400`, đã thấy khi train S1): chỉ dùng để quyết đi tiếp
hay dừng, **cấm trích ra báo**.

## 1. Câu hỏi

Trên 9 câu S1 sinh cho mỗi bước C1 (k0 greedy, k1..k8 lấy mẫu nhiệt độ 1,0), nếu một người nghe **không thuộc nhóm
bộ chấm** đọc từng câu rồi trỏ, việc chọn câu mà người nghe trỏ trúng có cho exec (chấm bằng UGround) cao hơn việc chọn
câu có SPICE cao nhất hay không. Nếu không cao hơn ngay ở mức chọn câu oracle này, thì dùng người nghe đó làm bộ lọc
(L1) hay làm thưởng (L2) khó mà hơn ck500.

Mốc đã có (report/252, tự kiểm lại 10/12): greedy 63,45 · oracle SPICE 68,67 · oracle CIDEr-D 73,09 · 39 bước greedy
trượt mà có ít nhất một mẫu trúng.

## 2. Người nghe

| người nghe | vai | cách đọc |
|---|---|---|
| Qwen2.5-VL-3B-Instruct gốc, đóng băng | ứng viên dùng trong huấn luyện | câu nhắc grounding của Qwen, trả `point_2d` hoặc `bbox_2d` theo pixel trên ảnh đã đổi cỡ; quy về ảnh gốc qua `image_grid_thw` × 14 |
| Phi-4-multimodal (Set-of-Mark, 16 mảnh) | người nghe ngoài họ Qwen, kiểm Goodhart | đúng giao thức chấm test 14/9 (`som_listener.py`, `som_build.py`) |

Qwen-3B gốc khác UGround (bộ chấm) ở dữ liệu huấn luyện và trọng số; vẫn cùng họ Qwen với policy, nên mới cần Phi-4.
"Người nghe chấm đạt" dùng **đúng** tiêu chí exec (`metric_exec.score_step`: đúng loại thao tác ∧ không đảo nghĩa bật/tắt ∧
Voronoi ±14%), chỉ thay điểm của UGround bằng điểm của người nghe. Với Phi-4: ô được chọn chứa điểm vàng ∧ đúng loại
thao tác ∧ không đảo nghĩa.

## 3. Luật ghi trước khi có số

1. Biến thể Qwen (câu nhắc `diem`/`hop` × độ phân giải `pol` = như policy / `goc` = mặc định mô hình) chọn **duy nhất**
   theo trần trên câu chuẩn; hoà thì theo thứ tự diem_pol, hop_pol, diem_goc, hop_goc. Ba biến thể còn lại chỉ có trần.
2. Luật chọn câu "nghe": giữ greedy nếu người nghe chấm greedy đạt; không thì trong 8 mẫu lấy câu người nghe chấm đạt có
   SPICE cao nhất (hoà lấy k nhỏ); không câu nào đạt thì giữ greedy.
3. **ĐẠT** (đi tiếp L1) khi đủ ba điều: (a) cứu ≥ 20/39 bước; (b) exec UGround của "nghe" > 68,67; (c) dưới Phi-4, "nghe"
   > oracle SPICE. **MẠNH** khi thêm exec UGround ≥ 73,09. Thiếu một điều ⇒ **DỪNG**: thử một người nghe thứ hai một lần
   rồi chuyển sang hướng lịch sử tự sinh (report/338 §4).

Báo kèm: κ người nghe với UGround và với Phi-4 trên 2.241 câu; tỉ lệ cặp trúng/trượt (theo UGround) mà người nghe xếp đúng,
so với SPICE (51,6% đúng · 33,8% hoà); số bước greedy đúng bị phá; McNemar và KTC95 bootstrap theo episode (164 cụm).

## 4. Chạy

- Gói: `harness/l0_dung.py` (máy nhà, chỉ đọc tệp thô) → `_bundles/l0_nghe/ds/` (249 ảnh, 1.900 câu duy nhất, dữ liệu C1,
  md5). Tự kiểm khi dựng: ba mốc trên khớp; chấm lại `executable` của UGround từ `pred_xy` với tâm nút dựng lại khớp
  2.241/2.241.
- Notebook: `_bundles/l0_nghe/make_k.py` → kernel `trangphngngc/l0-nghe` (2 × T4, dataset `trangphngngc/l0-nghe-c1`),
  đẩy **21:57 10/12**. Ô 1 tự kiểm đường ống bằng người nghe giả trước khi gọi GPU. Pha A1 → chọn biến thể → A2 → B
  (Phi-4) → phân tích (bootstrap 10.000) → `l0_nghe_out.zip`.
- Ước lượng [suy]: 2 đến 2,5 h GPU (A1 ~25 phút, A2 ~30 đến 80 phút tuỳ biến thể, B ~55 phút). Trần 9 h.
- Lấy kết quả: `kg trang kernels output trangphngngc/l0-nghe -p runs/l0_nghe/`; phân tích chạy lại được bằng
  `harness/l0_phan_tich.py --nghe runs/l0_nghe/nghe`.

## 5. Kết quả (11/12, kernel chạy 2,85 h GPU) — **ĐẠT**, chưa tới MẠNH

Toàn bộ là **[val]**, cấm trích. Tệp: `runs/l0_nghe/nghe/` (`phan_tich.json`, `phan_tich.log`, tệp thô `nghe_*.jsonl`).

Tự kiểm khớp report/252: greedy 63,45 · oracle SPICE 68,67 · oracle CIDEr-D 73,09 · 39 bước cứu được · 1.882 cặp
trúng/trượt, SPICE xếp đúng/hoà/ngược 51,6 / 33,8 / 14,6%.

Trần trên câu chuẩn: Qwen-3B diem_pol 68,27 · hop_pol 67,47 · diem_goc 68,27 · hop_goc 63,86 ⇒ chọn **diem_pol** (luật 1,
hoà với diem_goc, lấy theo thứ tự). Phi-4 56,22. Qwen không đọc được toạ độ ở 13/1.900 câu (trả "There are none."),
Phi-4 không chọn ô ở 6/1.900; 0 OOM.

| luật chọn câu | exec UGround | dưới Phi-4 |
|---|---|---|
| greedy | 63,45 | 49,00 |
| oracle SPICE | 68,67 | 50,20 |
| oracle CIDEr-D | 73,09 | 53,41 |
| **nghe** (Qwen-3B gốc) | **72,69** | **54,22** |
| kỳ vọng chọn ngẫu nhiên | 56,58 | 43,33 |

- nghe − oracle SPICE: **+4,02 [+0,85; +7,26]**, hơn/kém 13/3, p=0,021 (UGround); dưới Phi-4 cũng +4,02 [+0,84; +7,32],
  13/3, nhưng là tập bước khác (chỉ 6 bước hơn chung) ⇒ trùng số là ngẫu nhiên, đã kiểm.
- nghe − greedy: +9,24 [+5,51; +13,33] (24/1); dưới Phi-4 +5,22 [+2,16; +8,73].
- nghe − oracle CIDEr-D: −0,40 [−3,91; +2,88] (7/8) ⇒ **ngang** CIDEr-D, chưa tới mức MẠNH (≥ 73,09).
- Cứu 24/39 (oracle SPICE 20/39), phá 1 bước greedy đúng, đổi câu ở 34/249 bước.
- Độ khớp với UGround trên 2.241 câu: κ 0,681 · precision 0,911 · recall 0,795. Trên 1.882 cặp trúng/trượt, người nghe
  xếp đúng 66,3%, hoà 33,2%, **ngược chỉ 0,6%** (SPICE ngược 14,6%).

Kết luận cổng: a (cứu ≥ 20) ✓ · b (> 68,67) ✓ · c (Phi-4 > oracle SPICE) ✓ ⇒ **ĐẠT, đi tiếp L1**.

Phải nhớ khi đọc:
1. Đây là chọn câu có oracle (dùng điểm vàng), chưa phải huấn luyện. report/320 §15–17 (H2) đã đo: độ khớp exec trên mẫu
   tĩnh **không** dự đoán được thứ hạng sau train (CIDEr-D: oracle 73,09 cao nhất, nhưng GRPO + CIDEr-D không hơn ck500: lưới 60,27 ngang, đợt đầu A2 59,96 thua −0,69*). L1
   mới trả lời câu hỏi thật.
2. Người nghe ngang oracle CIDEr-D, nên lợi thế so với độ đo văn bản tốt nhất chưa rõ; lợi thế rõ là so với SPICE và ở
   chỗ gần như không bao giờ xếp ngược.
3. Qwen-3B gốc cùng họ Qwen với UGround; mức tăng giữ dưới Phi-4 (ngoài họ Qwen) nên đòn Goodhart cùng họ đóng một phần.
