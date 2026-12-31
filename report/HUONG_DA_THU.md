# CÁC HƯỚNG ĐÃ THỬ — đọc trước khi đề xuất, viết runbook/mã, hay đẩy GPU (cập nhật 21/11/2026)

File này được `CLAUDE.md` nạp tự động (`@report/HUONG_DA_THU.md`) nên mọi phiên đều thấy.

## Luật bắt buộc cho trợ lý

1. **Trước khi đề xuất một hướng mới**, hoặc trước khi viết mã/runbook/notebook cho một hướng, **tra file này**.
   Trùng, kể cả đổi tên hay đổi chút cấu hình (đổi lr, đổi số mẫu, đổi checkpoint xuất phát), thì phải nói với user:
   *"Hướng này đã thử ngày …, kết quả …, dừng vì …"*. Chỉ đề xuất lại khi nêu được **một điểm khác cụ thể** đánh
   vào đúng lý do đã dừng (cột "muốn thử lại phải"). Không có điểm khác thì **không đề xuất**.
2. Mục 0 là các câu hỏi đã có đáp án bằng số. Đừng đề xuất lại các "ý tưởng hiển nhiên" ở đó.
3. Số ở đây chép từ report gốc. Trích vào bài thì mở report gốc kiểm lại. Số **[val]** là số trên tập kiểm định, cấm trích.
4. Có kết quả mới (một hướng xong hoặc dừng) thì **thêm vào đây** cùng lúc với `report/320` và `report/334`.
5. Dọn 15/11 theo luật user: **chỉ xoá đồ của hướng KHÔNG ra số test / chỉ ở mức phụ lục**, gồm 288 người nghe [val],
   C1 gate, FGRB, TFVF, TRIAD, RA-GRPO G0, VIS-SFT loss val, RA-SFT cont và `_scripts/{288,289,312}`. Mọi thứ có số
   trong luận văn, trong `report/334`, hoặc hay dùng thì **giữ**. Lấy lại đồ đã xoá:
   - phần trong git: `git checkout 24959e6^ -- <đường dẫn>`;
   - phần ngoài git: Release `stopped-fgrb-tage-v1`, `stopped-misc-v1` (`gh release download <tag>`).

**Mốc số test** (4.463 bước chạm, exec chấm bằng UGround):
- câu chuẩn 75,73 · S1/101 59,11 · S1/202 59,6 · Base 47,59;
- sàn câu rỗng nghĩa 12,0 [lát 800];
- MDE ghép cặp ~2,1;
- hai lượt GRPO cùng công thức lệch 0,72–0,92 ⇒ **chênh dưới 1 điểm ở một hạt là không phân biệt được**.

Mọi số test chỉ một hạt, trừ S1 và ck500 (hai hạt).

---

## 0. Câu hỏi hay bị hỏi lại — đã có đáp án

| câu hỏi / đề xuất | đáp án đã đo | nguồn |
|---|---|---|
| Đổi sang prompting, không train? | Thầy bác 19/7, bắt buộc train mô hình. Khung DG1/DG2 (ReOrder-Tutor, ScreenSpot, GPT-4o E2E) đã chết. | memory advisor-pivot, CLAUDE.md |
| Đổi backbone lớn hơn (Qwen3-VL-4B, Qwen2.5-VL-7B train)? | Không (user 30/8). Trần bị chặn bởi độ phủ khối ứng viên, đổi backbone mua tối đa ~2 điểm, 4B chưa từng chạy, kịch bản xấu 112–148 h. Qwen2.5-VL-7B **prompting** làm mốc ngoài: exec 51,5. | CLAUDE.md 30/8, report/320 G12 |
| Đổi bộ trỏ mạnh hơn để điểm cao hơn? | UI-Venus-7B (ScreenSpot cao hơn) cho điểm **thấp hơn** ở cả ba nhánh. 72% ca thước mù là bộ trỏ lệch quá 14%. Hợp nhất hai bộ trỏ nâng đều mọi nhánh, tỉ lệ không đổi. | CLAUDE.md 30/8, report/138 |
| Đổi luật chấm cho số cao (±14%, AitW mọi khung)? | Tiêu đề vẫn exec. D.3 và AitW đầy đủ (77,3) báo kèm, AitW mọi khung (85,0) chỉ là cận trên. d14: 86% mức tăng là thứ câu rỗng nghĩa cũng lấy được. AitW mọi khung có sàn câu rỗng 41,6. | report/140, 151 §6, CLAUDE.md 14/9 |
| Dùng người nghe khác (Pixtral, Phi-4) làm thước chính? | Phi-4: trần chỉ 54,9 nên không làm tiêu đề, chỉ để đóng đòn "cùng họ Qwen". Pixtral: 8,0 do lỗi định dạng. | report/155 |
| Đưa OCR / cây trợ năng vào đầu vào? Vá tên bằng OCR? | Bác. 68,6% tên mô hình sinh **đã là chuỗi thật** trên màn, chỉ là chuỗi của **sai** phần tử. | report/151 §2.2 |
| Chấm tay 100 câu? | User quyết không làm (6/9). | CLAUDE.md |
| Train SFT thêm epoch / SFT tiếp là đủ? | SFT tiếp cùng câu nhắc: 60,16, − S1 +1,05. ck500 − SFT tiếp chỉ +0,49 p=0,11. Nhánh so sánh này đã có, không cần chạy lại. | report/320 §18 |
| Thưởng GRPO bằng bộ trỏ (UGround) hay người nghe? | Người nghe Phi-4 (288) không qua sàng +0,5 [val]. Thưởng bằng bộ trỏ dùng để chấm là Goodhart; dự án cố ý **không** có bộ trỏ trong thưởng. | report/289 |
| Gộp nhiều mô hình ở đầu ra / chọn câu tốt nhất lúc suy luận (MBR, reranker, τ)? | Oracle 8 nhánh 72,8 nhưng mọi bộ chọn không-oracle ≤ 60,45. MBR thua S1. τ: null thắng. Selector màn sau thua greedy. | report/151, 208, 142, 233 |
| Chạy hạt giống 202 cho hướng X? | Chỉ khi hạt 101 vượt mốc so có ý nghĩa. S2/202 không chạy (user 23/8, vĩnh viễn). | report/106 x1, x20c |
| L4 hay A100? | So theo đơn vị mỗi lượt. Giờ L4 ≤ 1,5× giờ A100 thì chọn L4/T4. Pha CPU/IO không chạy trên A100. | CLAUDE.md thủ tục chọn máy |

---

## 1. Đang dùng / phương pháp hiện hành (KHÔNG phải hướng đã bỏ)

| hướng | trạng thái | số chính (test) | nguồn |
|---|---|---|---|
| **S1** (SFT trơn Qwen2.5-VL-3B QLoRA, hai hạt) | nền của mọi nhánh | 59,11 / 59,6; − Base +11,5 | report/119 |
| **GRPO + SPICE từ S1 (ck500)**: G=8, KL 0,04, lr 1e-5, 500 update, thưởng SPICE − 0,02·phạt dài, 1.000 câu nhắc | phương pháp đề xuất trong luận văn | exec 60,65; − S1/101 +1,55 [+0,80; +2,33]; hạt 202 +0,83; trung bình hai hạt +1,19. Bước không chạm: scroll 83,97 → 77,75 (phải khai). Lượt A/A train lại 59,74, **không tái lập** (khác bước 1: thưởng 0,473 vs 0,223; khác phiên bản thư viện). Phần tái lập được là sửa loại thao tác (+20…+32 bước); "đổi đúng phần tử +41" chỉ có ở một lượt. | report/259, 261, 320 §14 §21, 328 |
| **ACE / R3** (ck500 + luật ghép câu `ra_k4` khi trùng ví dụ ∧ cùng loại thao tác) | mở rộng trong luận văn | 7/7 độ đo văn bản hơn ck500; exec 60,68 ≈ ck500 | report/304 §4–5 |
| **SFT-cont** = SFT tiếp (`sft_final`, md5 `113e2a3e…`; S1 train tiếp trên 1.000 câu nhắc ck500) | điểm xuất phát nhánh SA, SPICE-MATCH | test exec 60,16; DEV-v3 62,93 [val] | report/333 §1, report/320 §18 |
| **GRPO + SA-SPICE-v3 từ SFT-cont, ck400**. Thưởng clip(0,8·[α·SPICE+(1−α)·chrF/100] + 0,2·A − d) | kết quả mới nhất, một hạt | exec **61,21**; − SFT tiếp +1,05 p=7e−4; − ck500 +0,56 p=0,069 (không ý nghĩa); − S1 +2,11. **Back không chạm 71,1 → 58,5** (phải khai). Văn bản: cao nhất METEOR 38,90 / ROUGE-L 69,31 / chrF 64,40; SPICE không tăng. Debate sau test: **không đổi reward**, chữa back ngoài reward. | report/320 §29, 333, `research_notes/Debate SA SPICE v3 sau test/03_phan_quyet.md` |
| **SPICE-MATCH** (SPICE thuần từ SFT-cont, ablation của SA) | train 16/11 (Colab L4 fp16), DEV trượt khả thi (không chạm −3,75), test ck400 vẫn chấm (user) | test exec **60,88**; − SA ck400 −0,34 ns; − SFT tiếp +0,72*. Văn bản: hơn SA ở BLEU-4/CIDEr-D/SPICE/BERTScore (*), SA chỉ hơn chrF. Không chạm 83,57 (SA 84,05), back −14,8 vs −12,6 ⇒ **composite không mua được gì rõ ràng so SPICE thuần** | report/333 §15–16 |
| Thước: exec (tiêu đề) · D.3 67,0 · AitW đầy đủ 77,3 (cận trên 85,0) · độ đo văn bản COCO + chrF + BERTScore · Phi-4 SoM · UI-Venus | chốt, đừng mở lại | | CLAUDE.md 13/9, 14/9 |

**Đang chạy (đợt B5, 20–21/11, `report/337`)** — xem §2e; đừng đề xuất lại như ý mới, đợi số test:
DAPO, GSPO, GRPO μ=2, REINFORCE++ lô 64, GRPO + chrF / BLEU-4 / SPIDEr /
BERTScore, CISPO, SAPO, GRPO/REINFORCE++ lô 128 đã có số test.

Việc **chưa thử, đang chờ user** ở `report/336`:
- SA hạt 401/503;
- SA + câu nhắc phân tầng cho back;
- Sparse-SPICE;
- A2C (mới probe, chưa có số) / DQN / TRPO / MIXER / MRT;
- các họ RL mới chỉ qua selftest CPU, chưa train: Quark, ES trên LoRA, MIXER, BCMR, MRT, SPG, RLCE, SeqGAN,
  RAML, CEM (`_bundles/moi_b1`, `moi_b2`; `runs/luoi/smoke_6_11`);
- thưởng đã viết nhưng chưa train (xem §2d): `spice_cong`, `ten_loai`, `loai`, T6 `spice_kp`.
- từ deep research 10/12 (`report/338` §4, chưa chạy): thưởng người nghe tự thân từ S1 (Qwen2.5-VL-3B gốc đóng băng; khác 288 ở chỗ đi từ S1 và khác người nghe), cổng kiểm trên C1 trước — **cổng L0 ĐẠT 11/12** [val]: chọn câu theo người nghe Qwen-3B gốc 72,69 vs oracle SPICE 68,67 (+4,02 [+0,85; +7,26]), giữ dưới Phi-4 (+4,02), ngang oracle CIDEr-D 73,09; cứu 24/39 (`report/ACTION_L0_NGUOI_NGHE_10_12_2026.md` §5) ⇒ **L1 KHÔNG ĐẠT (test 12/12)**: lọc 9 câu S1 tự sinh bằng người nghe rồi SFT tiếp, exec nghe 59,42 vs spice 60,00, nghe − spice **−0,58 [−1,04; −0,14]** p=0,013; phần đổi phần tử +0 bước, toàn bộ −26 bước do loại thao tác (nhánh nghe bỏ 174/624 câu nhắc chạm không câu nào trúng ⇒ dữ liệu nghiêng về không chạm: không chạm nghe − spice +1,40*); trên bước còn lại đích nghe chỉ khác đích spice 47 bước. Spice − SFT tiếp −0,16 ns, − S1 +0,90*. Cider không chạy test (không đổi được kết luận). **Dừng hướng người nghe làm tín hiệu huấn luyện**, muốn thử lại phải có bộ lọc đổi được đích ở nhiều bước hơn hẳn và không làm lệch tỉ lệ loại thao tác (`report/ACTION_L1_LOC_NGUOI_NGHE_11_12_2026.md` §6.2, `report/320` §39; khác RAFT 314 ở bộ lọc người nghe, xuất phát S1, có hai nhánh so sánh);
  huấn luyện với lịch sử tự sinh (trộn lịch sử, DAgger) ⇒ **cổng H0 KHÔNG ĐẠT (test 13/12)**: S1 lịch sử rỗng 39,95 so với tự sinh 54,96 (rỗng − tự sinh **−15,01 [−16,88; −13,08]**, luật cần ≥ +1); chỉ câu chuẩn cuối 57,47 (− chuẩn −1,64*, − tự sinh +2,51*); ck500 rỗng 41,03, − S1 rỗng +1,08*. Lịch sử tự sinh sai vẫn hơn hẳn không có lịch sử ⇒ dạy mô hình bỏ qua lịch sử không gỡ được phần hụt 4,15 (chưa tách được mất thông tin với dẫn lệch) ⇒ không chạy H1; muốn thử lại phải có cách làm câu lịch sử tự sinh đúng hơn (không phải dạy mô hình bỏ qua lịch sử) (`report/ACTION_H0_LICH_SU_12_12_2026.md` §5, `report/320` §40); tác vụ phụ sinh câu từ cặp màn t, t+1.
- **EA-GRPO** (`report/ACTION_EA_GRPO_13_12_2026.md`, user chốt 13/12): RB = thay reward câu chạm bằng trung bình reward các câu cùng lớp `referent` + AR + B, từ SFT-cont. **Pha 0 xong 16/12** (selftest 12/12, replay khớp mọi số; `runs/ea_grpo/g1/README.md`), chưa train. Arm `MATCH` và `AR+B` trùng công thức + cấu hình lượt AR-SPICE 9–11/12 (`runs/ar_spice/g1`, đã có DEV) ⇒ không train lại.
  Đợt tra khuyên **không** đề xuất: GRPO suy nghĩ rồi mới sinh câu, mục tiêu phụ đoán màn kế tiếp, critic học được cỡ 7B.

- **SFT-v3** (30/12, **XONG 31/12**): SFT từ SFT-cont trên đúng 1.000 câu nhắc TRAIN-v3 của SA-SPICE-v3, chấm ck400. Test exec 59,91; **SA-SPICE-v3 − SFT-v3 +1,30 [+0,74; +1,88]** ⇒ phần tăng ở bước chạm đến từ RL (một hạt); SFT-v3 − SFT tiếp −0,25 ns. Bước không chạm SA-SPICE-v3 kém SFT-v3 −1,84*, quay lại −12,22*. Đừng đẩy lại (`report/320` §49).
- **Baseline ngoài Aguvis-7B và GUI-Owl-7B** (30/12): thử 60 bước train xong (`bl-thu-t2-1`: chọn Aguvis `self`, GUI-Owl `exec`), chấm test chờ hạn mức 2/1, cùng tệp trên. Train quy trình ba bước trên AitZ: user duyệt GPU 30/12, đang chạy, đừng đẩy lại (`report/ACTION_AITZ_TRAIN_30_12_2026.md`).
- **GUIOdyssey, chấm thẳng** (30/12, user đồng ý đưa vào việc cần làm): tập test dựng xong 30/12 (1.502 bước chạm; xem 30 bước thấy 3 câu chuẩn sai hẳn; hộp SAM2 không dùng được cho D.3), user duyệt phần GPU 30/12, đang chấm `ody-cham-t-1` (bộ này từng bị loại 26/10, report/320 §6.6); tám bước ở `report/ACTION_GUIODYSSEY_30_12_2026.md`. MoTIF, LearnGUI, CMGUI, AMEX đã xem và không chọn (§6 của tệp đó).

Những việc này **không** nằm trong danh sách đã thử.

---

## 2. Đã thử và DỪNG

Cách đọc: *ý tưởng → cách làm → số → vì sao dừng → muốn thử lại phải…*

### 2a. Giai đoạn đầu (tháng 7–8): khung đề tài, đích sinh

| hướng | đã làm và kết quả | vì sao dừng | muốn thử lại phải |
|---|---|---|---|
| Prompting zero/few-shot (DG1/DG2: ReOrder-Tutor, Copeland, MobileViews, ScreenSpot, GPT-4o E2E) | khung luận văn tới 19/7 | thầy bác: phải train mô hình | — (không thử lại) |
| Faithfulness trên MobileViews (đóng góp phụ, report/103) | chỉ là kế hoạch, chưa từng có số | 106+ thay thế | — |
| Giám sát chú ý (attention supervision) | tra tài liệu 1/8 | KLAL đã lên WACV 2026 ⇒ mất tính mới | — |
| DPO cặp hàng xóm + người nghe trong vòng (29/7) | bị loại khi chốt trụ | không giữ được đóng góp mô hình | — |
| RFT tự lọc | hạ xuống tuỳ chọn 29/7, không chạy | | |
| Đảo nguồn tên sang OCR-trước | bác 5/8 | ưu thế của OCR là **lọc rác** (11/12 ca), không phải thứ tự ⇒ áp cổng `clean_a11y` | — |
| TD-ROI | chết trong debate 23/8 | gold action không vào prompt | — |

### 2b. Descriptor, ORPO, khối ứng viên (tháng 8–9)

| hướng | đã làm và kết quả (test) | vì sao dừng | muốn thử lại phải |
|---|---|---|---|
| **S2**: đích `<desc>[vai trò \| tên \| <point> \| dấu hiệu]</desc>` rồi mới tới câu | exec 57,2; − S1 −1,93 [−3,08; −0,78], âm dưới cả UGround lẫn UI-Venus | gây hại một hạt; nhóm 325 bước đoán sai loại thao tác chiếm 34% chênh lệch; Base đúng loại nhiều hơn mọi bản SFT | đổi cách gắn khai báo cho bước không chạm; nhưng S2/202 cấm chạy |
| S2r (tiền tố sai cùng độ dài), S2-nopoint | không train | ô toạ độ là ô gánh (+1,12), ô tên chỉ +0,54; s2r thiết kế để thua; S2-nopoint đắt gấp đôi MIN | — |
| **MIN-DESC** (ORPO tầng khai báo từ S2, câu y hệt chỉ đổi `<desc>`) | 60,05; − CE2-S2 +0,63 p=0,011; − S1 +0,94 p=0,11 | dưới MDE; 78–88% mức tăng thuộc nhánh so sánh SFT thuần (CE2) | — |
| MIN-ONPOLICY (cặp âm từ khai báo sai của chính S2) | eligibility 3,3% < 25% ⇒ không train | lỗi khai báo **lưỡng cực** (trung vị lệch 351 px, 76,5% ngoài dải 80–350), không phải lẫn hai nút cạnh nhau | không có đường cứu: cổng là tỉ lệ, không phải số lượng |
| `gui_orpo_hard`, ORPO tầng câu, `gui_sft_match` | không chạy | ORPO đã đo được +0,63; trần ORPO câu 4,80 là hiệu ứng chọn mẫu (đổi lát còn −0,65); phản thực `gui_sft_match` 59,44 < 60,07 | — |
| **`gui_sel`** (khối ≤40 ứng viên + đầu chọn `<sel>`) | exec 56,13; cổng G6 57,5 < 63,6 | bỏ cuộc quá mức 27% (khi chọn thì 71,4); khối càng đông càng bỏ cuộc | — |
| Ngưỡng τ cho `gui_sel` (sequence score) | null thắng (tốt nhất +8/1.400) | bước bỏ cuộc mù với likelihood (AUC 0,69–0,72) | — |
| **GRPO `<point>`** (thưởng toạ độ tự khai ±14% từ MIN) | khai báo +2,56 p=1e−8 nhưng exec **+0,02** (60,07) | 66,7% thay đổi khai báo không tới được câu; hệ số truyền 0,028 | — |
| Nội suy trọng số MIN↔GRPO (V2), soup ba adapter (V3) | V2 đơn điệu, argmax = GRPO ⇒ không chấm test; V3 bỏ | hai adapter gần nhau (lora_B lệch 6,87%) | — |
| **VIS-SFT** (mở tháp thị giác, một biến so S1) | K1: step3200 −7,50 so MIN [val] ⇒ chạm ngưỡng dừng, không chạy tới cuối | không có số test | mốc K1 thiên vị chống VIS-SFT; thử lại cần lý do mới + ngân sách A100 |
| Chưng cất qua bộ trỏ thứ hai, đa nhiệm hộp/toạ độ, Spatial CoT, RL trực tuyến cho `<point>` | bác bằng số / tiền lệ | | report/151 §2.2 |
| DCRP (cặp target-vs-distractor chấm bằng a11y+OCR) | G0 FAIL: trần +0,97 (ngưỡng 3,0) | quét ngưỡng không chạm 3,0 | — |

### 2c. Kênh vị trí, bộ chọn, sửa câu (cuối 9 – 10)

| hướng | đã làm và kết quả | vì sao dừng | nguồn |
|---|---|---|---|
| PATA-C1 (TARGET token + localizer KL + bridge block 17) | localizer học được (hit 52% vs 5%), bật/tắt bridge chỉ +0,17 exec [val] | bridge không đưa vị trí vào câu; không chạy C0-Loc | report/194 |
| PATA-C2 (dual-view) | P1: speaker không phân biệt G với phần tử lân cận (ΔGD 0,004 ≪ 0,02) | dừng ở P1 | report/205 |
| ECGR (hai lượt + Element-Consistency Gate) | G0 147/958 < 250 | dừng ở G0 | report/206 |
| FGRB (tiêm role/zone vào S1) | P1 đạt (zone 3/5 hạt), P2 BLEU-4 −0,03, cổng tự đóng về 0 | kênh gắn thêm bị decoder bỏ qua | report/207 |
| TFVF (làm nét vùng đích) | G0: G>F chỉ 1/3 thước, G không hơn ảnh gốc | S1 phản ứng với biến đổi ảnh, không với vị trí | report/238 |
| Selector màn sau (distill) | thua greedy cả ba thước [val] | câu âm lúc dạy không giống lỗi mẫu S1 | report/233 |
| C1 8 mẫu (cổng cho RL) | **đạt**: oracle SPICE +5,22 [val] ⇒ mở đường GRPO | không phải hướng dừng; là căn cứ RL | report/252 |
| TRIAD-T / POB | C2 net 0; 16/21 bước cứu được bị bộ định vị chỉ-ảnh chặn | đóng (user) | report/274–275 |
| **TAGE** (ck500 nháp → vùng cắt 40% quanh điểm bộ định vị → bộ biên tập LoRA → cổng log-prob τ) | val +4,02 nhưng **test 60,23, − ck500 −0,43** (D.3 −0,58 có ý nghĩa) | τ chọn từ 11 câu val không chuyển sang test; 139/219 câu cổng nhận có vùng cắt sai | report/267, 269 |
| **CTG-GRPO** (thưởng phạt dịch loại thao tác) | test A3 − S1 −1,72; back A3 − A2 −2,96; A3 − ck500 −0,04 | không gỡ được tác hại không chạm của ck500 | report/279 |
| 288: train tiếp ck500 với thưởng người nghe Phi-4 (SPICE-cont, +LR, +GLR) | tspicea −0,20 · tnghev −0,50 · tnghe +0,30 [val], không nhánh nào qua sàng +0,5; tnghe SPICE −1,53 | λ=2 chưa chạy | report/289 |
| RA-SFT (khối 4 ví dụ truy hồi) train tiếp ck500 | val 1/5 thước hơn ck500 ở cả lr 2e-5 và 1e-5; `ra_k4` một mình exec −1,25 | chỉ giữ luật ghép R3 (ACE) | report/304 |
| CW-RA (thẻ COPY/WRITE) | test exec −2,13 [−2,94; −1,31], thua 7/7 thước | nhánh viết đổi 43% câu; đầu chép chỉ ~3% bước | report/310 |
| RA-GRPO | G0: S1 nhìn khối ví dụ thì kém hẳn (SPICE 47,3 → 32,6 [val]) | RL không có mẫu tốt để thưởng | report/312 |
| RAFT từ ck500 (best-of-8, SFT tiếp) | test exec −0,43 p=0,046, 0/7 thước hơn | | report/314 |
| GA-DPO (ngoại tuyến, cùng action) | lr 5e-6 margin ≈0; lr 5e-5 acc 0,544 < 0,6 ⇒ không có số test | mẫu "trội greedy" không có tín hiệu chung (cặp cải thiện acc 0,46) | report/314 GADPO |
| **xao101** (SPICE ghép ngẫu nhiên giữa các mẫu, kiểm soát) | = S1 (59,11); ck500 − xao101 +1,55 | là nhánh kiểm soát, giữ | report/320 |
| **RW1** (27/12, `region_word_v1`; hai đầu nhỏ trên SFT-cont đóng băng: chọn vùng đích rồi hiệu chỉnh từ lúc sinh) | [TRAIN-v3], chỉ đo trần, chưa train đầu nào: 66/622 bước chạm sai có thể đổi, chỉ 13 bước có mẫu đạt đi qua chỗ đổi; 104 bước đang đúng có thể bị hỏng; cặp G/D dùng được 20 (4 cặp đạt biên), 0 cặp thuộc 66 bước sai | rủi ro hỏng lớn hơn phần cứu được; không đủ cặp để học. Muốn thử lại phải có cách chọn vùng đúng hơn hẳn và đủ cặp G/D ở bước sai | report/OUTPUT_HAI_DAU_CHON_DICH_VA_SINH_TU_27_12_2026.md, `runs/rw1/` |
| **Z1** (28/12; đích ẩn một vùng dùng chung cả câu: phần dư hạng 16 trước LM head của SFT-cont, vùng cho sẵn, học CE câu chuẩn, 5 fold) | [TRAIN-v3], 142 cặp G/D: PairHit **0/142** ở cả BASE, XY, VIS, SHUFFLE; ép D thì câu vẫn trỏ G 125/142, trúng D 2/142 = câu nền; CE giữ lại ép G 0,533 so với ép D 0,531, không có đầu 0,528 | câu không đi theo vùng dù vùng cho sẵn. Chưa loại được "học chưa đủ" (chỉ học với G; XY gần như không học). Muốn thử lại phải học với cả vùng khác G kèm câu đúng cho vùng đó, không chỉ đổi lr/epoch; và vẫn còn vướng bộ chọn vùng | report/OUTPUT_DICH_AN_CA_CAU_THU_MOT_VUNG_27_12_2026.md, `runs/z1/` |
| **AH1** (28/12; ghép đầu attention: mỗi đầu viết câu ở tầng 24 nhận thêm bản đồ chú ý ảnh lúc đọc yêu cầu của một đầu tầng 12/18, so OWN với bản đồ chung cùng tổng; SFT-cont đóng băng, W one-hot chọn ngoài fold, chỉ đo đạo hàm) | [TRAIN-v3], 999 khoá: d ngoài fold **−3,54e-4 [−6,82e-4; −1,64e-5]** nat/token trên một đơn vị λ, hơn 1/100 hoán vị; trong tập chọn dương 6–8e-4 nhưng 0/16 đầu chọn cùng nguồn ở 5 fold; dự đoán tại λ 0,05 là −1,8e-5, dưới nhiễu FP16 | không có bảng ghép dùng chung cho mọi câu. Chưa đo: λ hữu hạn (B3), token nội dung, sinh câu, định vị. Muốn thử lại phải có cách ghép phụ thuộc từng câu, không chỉ đổi tầng hay λ | report/OUTPUT_GHEP_DAU_ATTENTION_28_12_2026.md, `runs/ah1/` |

### 2d. Lưới RL và trục thưởng (tháng 11; từ S1, hạt 101, 500 bước, cùng câu nhắc ck500)

| lượt | exec test | so ck500 | ghi chú |
|---|---|---|---|
| SFT tiếp (cùng câu nhắc) | 60,16 | −0,49 p=0,11 | − S1 +1,05 |
| REINFORCE + SPICE | 60,00 | −0,65 p=0,009 | |
| RLOO + SPICE | 59,44 | −1,21 p=4e−6 | |
| SCST + SPICE | 60,54 | ngang | |
| PPO, GAE λ=1 / 0,95 (1000 bước, value head trên LoRA) | 60,07 / 59,98 | ngang; thấp hơn ở BLEU-4 và CIDEr-D | §26–28; từng hết đĩa, phải `save_total_limit` |
| Dr.GRPO (lượt cũ) | treo ở bước 475, chưa chấm | | đã chạy lại đầy đủ ở đợt B5 (§2e) |
| **Dr.GRPO đầy đủ** (B5, 22/11; bỏ chia std + bỏ chuẩn hoá độ dài) | 60,00 | **−0,65 p=0,009** (thua); − SCST −0,54 p=0,015; ngang A/A, SFT tiếp | đổi phần tử chỉ +18 (ck500 +41); report/320 §30 |
| **DPO trực tuyến** (B5, 23/11; cặp SPICE tốt nhất − kém nhất trong nhóm 8, β 0,1) | 59,44 | **−1,21 p=4e−6** (thua); − SFT tiếp −0,72*; − SCST −1,10* | − S1 +0,34 ns, ngang A/A ⇒ không hơn SFT; chấm trên Colab T4 (kiểm bộ chấm 9/10); report/320 §31 |
| **DAPO** (B5, 24/11; lấy mẫu động, ε 0,2/0,28, giữ β 0,04) | 60,03 | **−0,63 p=0,02** (thua); ngang A/A, Dr.GRPO, SFT tiếp | − S1 +0,92 [+0,09; +1,75]; nhóm hoà bị loại 27,3%; độ đo văn bản ngang ck500 cả 6 cột; chấm Colab T4 (kiểm bộ chấm 9/10); report/320 §32 |
| **GRPO μ=2** (B5, test 29/11; 2 lượt tối ưu mỗi lô sinh, 1.000 bước) | 59,71 | **−0,94 p=0,001** (thua) | = A/A; − S1 +0,60 ns; đúng loại thao tác 93,97 < S1; report/320 §34 |
| **GSPO** (B5, test 29/11; tỉ số mức chuỗi, 1.000 bước) | 59,49 | **−1,17 p=6e−6** (thua) | ngang A/A; − S1 +0,38 ns; thua SFT tiếp −0,67* và Dr.GRPO −0,52*; thưởng train giảm; report/320 §34 |
| **REINFORCE++ lô 64** (B5, test 29/11; 125 update) | 59,89 | **−0,76 p=0,003** (thua) | ngang A/A, Dr.GRPO, DAPO; − S1 +0,78*; report/320 §34 |
| **CISPO** (B5, test 1/12; μ=2, 1.000 bước) | 60,21 | −0,45 p=0,15 (ngang) | − S1 +1,10*; ngang A/A, μ=2; `cispo_clip_ratio` = 0 ⇒ phép kẹp không kích hoạt; văn bản ngang ck500 4/6 cột (thua CIDEr-D, chrF); report/320 §35 |
| **SAPO** (B5, test 1/12; μ=2, 1.000 bước) | 58,79 | **−1,86 p=1e−7** (thua) | − S1 −0,31 ns; thua A/A −0,94* và CISPO −1,41*; văn bản thua ck500 cả 6 cột; report/320 §35 |
| **GRPO lô 128** (B5, test 10/12; 16 câu nhắc × 8 mẫu, 62 update) | 59,83 | **−0,83 p=0,007** (thua) | ngang A/A (+0,09), SFT tiếp; − S1 +0,72*; KL max 0,0029, 3.772 câu trùng S1 ⇒ rời S1 rất ít; văn bản thua ck500 5/6 cột; report/320 §38, §38a |
| **REINFORCE++ lô 128** (B5, test 10/12; 62 update) | 59,69 | **−0,96 p=0,002** (thua) | ngang A/A, lô 64; − S1 +0,58*; thua SFT tiếp −0,47*; report/320 §38 |
| **GV: GRPO + SPICE có câu chuẩn trong nhóm 8** (test 16/12; câu thứ 8 thay bằng câu chuẩn, thưởng 1,0; deep research sau L1 hạng 2) | 59,74 | **−0,92 [−1,46; −0,40]** (thua) | **KHÔNG ĐẠT luật A4**: − SFT tiếp **−0,43 [−0,78; −0,09]**, phần đổi phần tử − ck500 −31 bước; = A/A (+0,00, 72/72); − S1 +0,63*. Bước không chạm 85,69 ≈ S1, hơn ck500 +1,40*, scroll − S1 −2,91*. Văn bản thua ck500 ở BLEU-4 và CIDEr-D, bốn cột ngang. Dừng, không chạy hạt thứ hai; muốn thử lại phải có tín hiệu riêng cho phần tử. `report/ACTION_GV_GRPO_CAU_VANG_13_12_2026.md` §4.3, report/320 §42 |
| GRPO + ROUGE-L | 60,63 | ngang | đứng đầu CIDEr-D |
| **GRPO + chrF** (B5, test 28/11) | 60,68 | ngang (+0,02) | − A/A **+0,94*** · − S1 +1,57*; KL max train 0,923 ⇒ chưa kiểm bước không chạm; văn bản: chrF +1,06* nhưng BLEU-4 −2,54*, CIDEr-D −11,90*, SPICE −1,84* so ck500; report/320 §33 |
| **GRPO + BLEU-4** (B5, test 28/11) | 60,41 | ngang (−0,25) | − A/A +0,67* · − S1 +1,30* |
| **GRPO + BERTScore** (B5, test 28/11) | 60,27 | ngang (−0,38) | − A/A +0,54 ns · − S1 +1,17* |
| **GRPO + SPIDEr** (B5, test 28/11) | 59,74 | **−0,92 [−1,44; −0,40]** (thua) | = A/A; − S1 +0,63 ns |
| **GRPO + SA-SPICE-v3 từ S1** (test 30/12; cùng 1.000 câu nhắc ck500) | 60,36 | ngang (−0,29 [−0,81; +0,23]) | − S1 +1,25*; − A/A +0,63* (mất sau Holm); − SFT tiếp +0,20 ns; kém lượt SA 61,21 (từ SFT-cont) −0,85*. Không chạm 83,21, cuộn − S1 −10,60* ⇒ trên lưới từ S1 SA không hơn SPICE thuần; report/320 §49 |
| **GRPO + SPICE từ Base, không qua SFT** (test 30/12) | 48,71 | **−11,94*** (thua) | − Base +1,12 [+0,02; +2,27]; − S1 −10,40*; không chạm − Base +13,23* ⇒ cùng ngân sách 1.000 câu nhắc, GRPO không thay được SFT; report/320 §49 |
| GRPO + METEOR | 60,27 | ngang | |
| GRPO + CIDEr-D | 60,27 | ngang; CIDEr-D thấp hơn ck500 −5,53 | §22: **không** do df hay tách từ (đã kiểm 5 biến thể), tối ưu kém ngay trên mục tiêu của chính nó |
| GRPO + SPICE A/A (`grpo_luoi.py`) | 59,74 | −0,91 | không tái lập ck500, xem mục 1 |
| RGTC-SPICE (thưởng có Gate B trên cây trợ năng) | Gate B phủ 10,3% (bỏ danh sách 34,8%); điểm T trên 8 mẫu: FULL < chrF [val] ⇒ dừng | | §24–25 |
| Biến thể thưởng SPICE R0–R4 (sàng tĩnh, độ đồng thuận với exec) | R0 0,753 … R4 0,818 < chrF 0,836 [val] | chưa train | §23, report/332 |
| Sàng SA-SPICE-v3 mức 1 (9 câu/bước, 622 bước) | SA 0,771 hơn mọi bản SPICE con nhưng **thua chrF** 0,794 (−0,023, KTC loại 0) | user vẫn chọn chạy SA mức 2 | report/333 §10 |
| GRPO + chrF từ SFT-cont, ck400 | trượt tiêu chí không chạm trên DEV-v3 ⇒ không chấm test | KL > 0,10 ở ck500 | report/333 |
| **A2: GRPO thưởng CIDEr-D từ S1** (đợt đầu, 1.000 câu nhắc, T4 fp16; khác lượt lưới) | A2_500 59,96 · A2_1000 59,98 | A2_500 − ck500 **−0,69 [−1,34; −0,02] p=0,04** (cứu 91 / phá 122) | đúng loại thao tác hơn (+10 bước) nhưng đổi phần tử kém (−41); report/299 |
| ck500 hạt 202 (GRPO + SPICE, hạt thứ hai) | 59,94 [58,13; 61,71] | − ck500/101 −0,72 [−1,27; −0,16] p=0,011; − S1/202 +0,31 p=0,50 | hai hạt cùng dương so S1; report/320 §2 |
| Thưởng `spice_cong` (SPICE × 0,1 khi sai loại) · `ten_loai` · `loai` | chưa train | H2 trên 8 mẫu C1 [val]: conc 0,704 · 0,736 · 0,620 (METEOR 0,871, CIDEr-D 0,868) | `spice_cong` nghĩ ra **sau khi** thấy số test ck500 (phải khai); câu chuẩn F1 tên chỉ 0,57 ⇒ `ten_loai` nhiễu; report/320 §16, `harness/thuong_moi.py` |
| T6 `spice_kp` (tách SPICE khỏi phạt độ dài) | chưa chạy | — | mã sẵn `harness/thuong_t6.py`; report/328 §T6 |
| **SPICE-chrF-A** (α=0,5 cố định, giữ A) + sàng trọng số w | không train | concordance giảm đơn điệu theo w: 0,794 (w=0) · 0,776 · 0,749 · 0,676 (w=1) [sàng] | phán quyết debate sau test: **không đổi reward**; `research_notes/Debate SA SPICE v3 sau test/03_phan_quyet.md` |

**Kết luận đã chốt của trục này:**
- Không lượt nào hơn ck500 có ý nghĩa. Cả nhóm hơn S1 +1,2…+1,5 ⇒ chỉ viết "nhóm dẫn đầu", **cấm "SPICE tốt nhất"**.
- SPICE dự báo exec **kém hơn** CIDEr-D, METEOR, chrF trên mẫu tĩnh (AUC 0,671; xếp đúng cặp 72,2% so với 85,2%).
- SPICE gần như mù loại thao tác ("Click"→"Swipe up" vẫn 0,919).
- Tiền lệ SPICE làm thưởng nghiêng bất lợi (Liu 2017, Pasunuru 2017, RL4LMs).

Giải thích H1–H5 đã đo (report/320 §15–17):
- H1: câu AC theo khuôn ("click on" 56%). AitZ còn theo khuôn hơn AC.
- H2: độ khớp exec trên mẫu tĩnh **không** dự đoán được thứ hạng sau train.
- H5: SPICE vẫn tách rõ đúng/sai loại ở bước không chạm ⇒ "ít tín hiệu ở bước cuộn" **không đứng**.

### 2e. Lưới RL đợt B5 (20–21/11; từ S1, hạt 101, cùng 1.000 câu nhắc ck500) — ĐANG CHẠY, chưa có số test

Nguồn: `report/337` (tình trạng kernel), `slides/ACTION_4_THUAT_TOAN_RL_2025_SO_VOI_GRPO_20_11_2026.md`.
Số dưới đây là **log train**, không phải số test. Có số test thì chép vào đây và vào `report/320`, `report/334`.

| lượt | tới đâu (21/11) | thưởng train · KL | ghi chú |
|---|---|---|---|
| Dr.GRPO đầy đủ | **xong, có số test** | 0,467 → 0,520 · KL TB/max 0,014/0,095 | **exec 60,00; − ck500 −0,65 [−1,11; −0,18] p=0,009; − A/A +0,27 (ns); − S1 +0,90**; độ đo văn bản ngang ck500 cả 6 cột (report/320 §30) |
| DAPO (lấy mẫu động, eps 0,28) | **xong, có số test** (ck400 Kaggle → ck500 Colab T4, test Colab T4 24/11) | 0,46 (bước 1–50) → 0,55 (451–500) · KL TB/max 0,030/0,419 | **exec 60,03; − ck500 −0,63 [−1,14; −0,12] p=0,02 (thua); − S1 +0,92 [+0,09; +1,75]; − A/A +0,29 (ns); − Dr.GRPO +0,02**; độ đo văn bản ngang ck500 cả 6 cột, hơn S1 cả 6; kiểm bộ chấm Colab 9/10; nhóm hoà bị loại 27,3%; report/320 §32; `runs/luoi/20_11/luoi-b5-dapo-c/` |
| GRPO μ=2 (2 lượt tối ưu mỗi lô sinh) | **xong, có số test** (29/11, `luoi-test-t2-2`) | phẳng 0,500 → 0,496 · **KL max 0,592** | **exec 59,71; − ck500 −0,94 [−1,51; −0,39] (thua); = A/A; − S1 +0,60 ns**; văn bản thua ck500 6/6 cột (CIDEr-D −13,14), chỉ chrF hơn S1 (+0,61); report/320 §34 |
| GSPO (tỉ số mức chuỗi) | **xong, có số test** (29/11, `luoi-test-t2-2`) | **giảm** 0,496 → 0,485 (đáy 0,455 ở ck600) · clip_ratio 0,19 → 0,36 | **exec 59,49; − ck500 −1,17 [−1,65; −0,67] (thua); − A/A −0,25 ns; − S1 +0,38 ns**; văn bản thua ck500 5/6 cột (SPICE ns), hơn S1 ở chrF/SPICE; report/320 §34 |
| REINFORCE++ lô 64 | **xong, có số test** (29/11, `luoi-test-u-7`) | 0,470 → 0,472 | **exec 59,89; − ck500 −0,76 [−1,24; −0,27] (thua); − A/A +0,16 ns; − S1 +0,78 [+0,16; +1,41]**; văn bản thua ck500 chỉ BLEU-4 và SPICE (sig), ngang ở 4 cột còn lại; hơn S1 5/6; report/320 §34 |
| DPO trực tuyến (best-vs-worst trong nhóm 8, β 0,1) | **xong, có số test** (Colab T4 23/11) | 0,486 → 0,510 · margin 0,006 → 0,116 | **exec 59,44; − ck500 −1,21 [−1,73; −0,71] p=4e−6 (thua); − S1 +0,34 (ns); − A/A −0,29 (ns); − Dr.GRPO −0,56 p=0,02**; kiểm bộ chấm Colab 9/10 (phải khai); độ đo văn bản thua ck500 4/6 cột, thua A/A 5/6, hơn S1 3/6; report/320 §31 |
| GRPO + chrF / BLEU-4 / SPIDEr / BERTScore từ S1 | **xong, có số test 28/11**: exec 60,68 · 60,41 · 59,74 · 60,27 (report/320 §33) | chrF 0,591 → 0,708 (**KL max 0,923**) · BLEU-4 0,474 → 0,578 (KL max 0,311) · SPIDEr 0,464 → 0,547 (0,353) · BERTScore 0,646 → 0,716 (**0,496**) | độ đo văn bản xong 29/11 (report/320 §33) |
| CISPO · SAPO (μ=2, 1.000 bước; thêm 28/11 theo yêu cầu thầy so thuật toán mới) | **xong, có số test** (1/12, `luoi-test-u-8`, kiểm bộ chấm 10/10) | CISPO 0,494 → 0,532 · KL max 0,465 · `cispo_clip_ratio` = 0 mọi bước; SAPO 0,497 → 0,526 · KL max 0,609 | **CISPO exec 60,21; − ck500 −0,45 [−1,03; +0,13] ns (ngang); − S1 +1,10*; ngang A/A, μ=2. SAPO 58,79; − ck500 −1,86 [−2,54; −1,19] (thua); − S1 −0,31 ns; thua A/A −0,94*, CISPO −1,41*. Độ đo văn bản (1/12): CISPO ngang ck500 4/6 cột, thua CIDEr-D −5,08* và chrF −0,85*, hơn S1 cả 6; SAPO thua ck500 cả 6 cột (CIDEr-D −14,44*), ngang S1 5/6; report/320 §35, §35a |
| GRPO / REINFORCE++ lô 128 (`grpo_lon`, `rpp`) | **xong, có số test** (10/12, `luoi-test-u-9`, kiểm bộ chấm 10/10) | GRPO 0,467 → 0,572 · KL max 0,0029; REINFORCE++ 0,467 → 0,585 · KL max 0,0048 | **GRPO lô 128 exec 59,83; − ck500 −0,83 [−1,45; −0,21] (thua); − S1 +0,72*. REINFORCE++ lô 128 59,69; − ck500 −0,96 [−1,58; −0,35] (thua); − S1 +0,58*; thua SFT tiếp −0,47*.** Cả hai ngang A/A; độ đo văn bản (10/12): GRPO lô 128 thua ck500 5/6 cột, REINFORCE++ lô 128 thua cả 6, cả hai thua A/A 5/6, hơn S1 4/6 và 5/6 (report/320 §38a). Bước không chạm (11/12): ngang S1 ở toàn bộ (−0,36 / −0,32), hơn ck500 +1,32* / +1,36*, scroll vẫn −2,12* / −2,52* so S1 (report/320 §38b); report/320 §38. Lần chết RAM 8/12 do transformers nạp trước lô × RepeatSampler (sửa `DsAnhNho`); ~1.100 s/bước, VRAM 12,99 GiB; report/320 §37 |

### 2f. Câu ghép / chọn câu lúc suy luận và phép đo phụ (có số test, không thay phương pháp chính)

| hướng | cách làm | kết quả (test) | trạng thái · nguồn |
|---|---|---|---|
| **RAF** (6–7/10) | chọn giữa câu S1 và ck500 bằng đồng thuận CIDEr-D với 4 câu truy hồi kiểu Mao; chỉ mở khi hai câu khác nhau mà cùng loại thao tác (724/4.463 bước lùi về S1) | − ck500: BLEU-4 +0,72 · ROUGE-L +0,68 · CIDEr-D +5,61 [+1,46; +9,61] · SPICE +0,53 · BERTScore +0,55 · METEOR +0,17 (phủ 0) ⇒ 7/13 cột; 5 cột hành vi −0,13…−0,38 (phủ 0). Xếp hạng n-best kiểu Mao **hỏng**: −25…−84 CIDEr-D [val] | ACE (R3) thay thế; report/298, report/327 |
| AitZ zero-shot (26/10) | chấm 2.736 bước chạm AitZ, không train lại | câu chuẩn 66,26 · S1 37,79 · ck500 37,28 · ACE 37,28 · Base 34,50; ck500 − S1 −0,51 (phủ 0); ACE gần như không kích hoạt | SPICE học văn phong AC, không mang sang AitZ; report/320 §6, 334 §9 |
| **R1: phân rã SA ck400** (9/12) | phân rã ghép cặp sửa loại / đổi phần tử như §14.5, §19 | SA − SFT tiếp +1,05 = loại −0,02 + **phần tử +1,08 [+0,52; +1,65]**; sửa loại so S1 ~+30 bước ở mọi nhánh; phần tử so S1: SFT tiếp +14 · ck500 +41 · MATCH +48 · SA +65 | xong; phần spaCy xong 11/12 (report/320 §36a): SA câu dài hơn +0,56 từ*, ít câu ≤ 2 từ (−0,45*), ít câu gốc không phải động từ (−1,05*), lặp 2 từ không tăng ⇒ không thấy câu hỏng kiểu Liu 2017; MATCH tăng lặp 2 từ +0,47*; hình thức câu đi theo thưởng hơn theo thuật toán. SFT-cont = SFT tiếp (cùng md5) ⇒ phần đổi phần tử +1,08 là do giai đoạn RL; report/320 §36 |
| ACU: AndroidControl phần S1 chưa thấy (27/10) | 1.484 bước chạm dựng từ TFRecord gốc | câu chuẩn 71,70 · S1 52,16 · **ck500 56,74** · ACE 57,01 · Base 49,80; ck500 − S1 **+4,58 [+3,17; +6,05]** p=2e−10 (vượt MDE). **Chấm thêm 14/12: SFT tiếp 55,66 (− S1 +3,50*), A/A 56,27, xao101 51,48; ck500 − SFT tiếp +1,08 [0,00; +2,13] p=0,068 ⇒ không loại 0, cấm dùng +4,58 làm bằng chứng cho RL; ck500 − xao101 +5,26* ⇒ mức tăng đến từ nội dung phần thưởng** | xong; report/320 §8 §41, 334 §10, `report/ACTION_ACU_BA_NHANH_13_12_2026.md` §4 |
| Lịch sử tự sinh (26/10) | câu bước trước do mô hình viết thay câu chuẩn | S1 59,11 → 54,96 (−4,15) · ck500 60,65 → 56,44 (−4,21); ck500 − S1 vẫn **+1,48 [+0,54; +2,43]** | xong; report/320 §7, 334 §8 |
| Qwen2.5-VL-7B prompting (26/10) | câu nhắc như Base | 51,51 [49,82; 53,15]; ck500 − 7B +9,14; 7B − Base +3,92 | mốc ngoài; report/320 |
| **AR-SPICE + cân bằng advantage theo loại (AR+B)** (9–11/12, giai đoạn 1, từ SFT-cont, T4) | thưởng nhận loại thao tác ở bước không chạm + nhân advantage ×2,1–3 cho loại hiếm; so arm MATCH chạy lại | **[val] DEV-v3**: exec AR+B ck400 61,43 (− SFT-cont −1,49*, − MATCH T4 −2,17*); không chạm +3,45* (verifier), back 86/104 (SA 60, MATCH 56–72). Mất exec vì 29 bước chạm bị nói thành "Swipe up…" (lúc đó quy cho trọng số B; 2×2 ngày 24/12 cho thấy phần lớn đi theo thưởng AR, xem cuối §2g). MATCH chạy lại T4 63,60 thấp hơn bản L4 −1,05* | chưa chấm test, chờ user; `runs/ar_spice/g1/README.md` |
| **Chọn câu theo đồng thuận thực thi** (10/12, offline, 0 GPU) | 9 câu C1 × 249 bước, gom theo điểm UGround trỏ, chọn cụm đông nhất (kiểu MBR-EXEC); người nghe là chính UGround (thuận lợi nhất) | **[val]** 60,64–64,26 vs greedy 63,45, cứu ≈ phá, p ≥ 0,23. Chỉ 4/39 bước cứu được có đa số mẫu trúng ⇒ lỗi dồn vào cùng phần tử sai | dừng; muốn thử lại phải có cách tạo mẫu đa dạng hơn hẳn. report/338 §1, `research_notes/Hướng đóng góp mô hình mạnh nhất/verifier_critic_consensus.md` |
| **Bỏ phiếu qua 30 nhánh RL/SFT** (13/12, 0 GPU; deep research vòng 3) | gom theo điểm trỏ hoặc theo câu, chọn cụm đông nhất | **60,52 / 60,48** (− ck500 ns); 33 nhánh 60,54; oracle 30 nhánh 67,69; 430/656 bước sai phần tử cả 30 nhánh đều trượt ⇒ gộp mô hình / chưng cất từ tập nhánh không có trần | dừng; `reports/Đóng góp mô hình vòng 3.md` |
| **Chẩn đoán + trần vòng 3** (13/12, 0 GPU) | 81 ca val xem ảnh; hai người cùng mục tiêu cùng màn; toàn bộ 6.958 bước | hai người chạm cùng chỗ 85,6% [80,3; 90,5]; ck500 viết câu chuẩn của bước khác ở 455/4.463 bước (5,9 điểm); **toàn bộ bước: ck500 − S1 +0,39 [−0,19; +1,00] ns**; ACU +4,58 = sửa loại +3,84 + phần tử +0,74, SFT tiếp trên ACU đã chấm 14/12 (§2f dòng ACU). Hướng K1 (DPO với câu của bước trước/sau) kỳ vọng +0,4–0,7, tiền lệ GPL 2612.04357 + Wang ACL Findings 2023 ⇒ không khuyến nghị; K2 (giáo viên thấy màn sau), K3 (bộ xếp hạng kiểu DAR) cũng ≤ +1 | chưa chạy GPU, chờ user quyết; như trên |
| **Vòng 4: đo ba chỗ khác** (13/12, 0 GPU) | loại thao tác · biết khi nào không chắc · phần hụt khi lịch sử là câu tự sinh, trên 6.958 bước | Loại thao tác: bỏ phiếu 22 nhánh 90,82 ≈ ck500 90,79 ⇒ **hết dư địa**. Độ tin cậy: đồng thuận 22 nhánh AUC 0,62 ⇒ **loại**. Lịch sử tự sinh: ck500 69,13 → 63,75 (−5,38*), 4,70 điểm nằm ở bước có câu lịch sử sai, 70% số bước mất điểm vì câu cuối sai là mô hình lặp lại câu sai của nó; ck500 − S1 khi lịch sử tự sinh, toàn bộ bước **−0,66 [−1,56; +0,24]** (phải khai) | Đề xuất H2: viết lại thao tác vừa diễn ra từ hai màn liền nhau rồi dùng làm lịch sử (đúng điều kiện thử lại mà cổng H0 ghi); kỳ vọng +1,5 đến +2,5 ở chế độ tự sinh [suy], **không** tăng 60,65. User duyệt 13/12. **Cổng G1 KHÔNG ĐẠT (16/12, [val] DEV-v3, `uyenle0712/h2-train-2`)**: chuẩn 71,61 · tự sinh 69,01 · ghi lại 69,37; h2 − tự sinh **+0,36 [−0,81; +1,62]** (luật cần ≥ +1,0), bước chạm −0,22 (cần ≥ 0); câu lịch sử ghi lại sửa 160 / hỏng 144 bước ⇒ không dựng G2; muốn thử lại phải có bộ ghi lại đúng hơn hẳn (hiện sửa ≈ hỏng). Đọc bằng `harness/doc_h2.py --nen runs/h2/dev_nen --h2 runs/h2/train2`. Luật ở `report/ACTION_H2_GHI_LAI_LICH_SU_13_12_2026.md`. `reports/Đóng góp mô hình vòng 4.md` |

### 2g. Thước đo / dụng cụ đã thử rồi bỏ

| hướng | kết quả | nguồn |
|---|---|---|
| UI-Venus-7B làm thước chính | thấp hơn UGround cả ba nhánh; giữ làm kiểm độ bền | CLAUDE.md 30/8 |
| Luật ±14% (d14) làm tiêu đề | 86% mức tăng là thứ câu rỗng nghĩa cũng lấy được | report/151 §6 |
| AitW với mọi khung bấm được | sàn câu rỗng 41,6 ⇒ chỉ là cận trên | CLAUDE.md 14/9 |
| `sel_acc` làm thước | bỏ abstain kéo 57,5 → 69,5 mà độ đúng thật giảm 63,3 → 50,0 | CLAUDE.md 3/9 |
| "79,3% năng lực của người" | sai công thức, đã gỡ; in hai số cạnh nhau | report/140 |
| CLIPScore làm thưởng / thước | P(đổi động từ > sai tên) 0,690, quá yếu | report/330 |
| Pixtral-12B người nghe | 8,0 do lỗi định dạng | report/155 |
| Phi-Ground-4B | đã chạy ở dụng cụ khác (`runs/phiground`) | report/320 §4 |

**Chấm lại lưới thuật toán RL theo 4 nhóm metric (23/12, xong, 0 GPU):** 17 cấu hình, thêm GA (điểm trong hộp, không xét câu chữ) và F1 thao tác. So A/A sau Holm: Exec-Voronoi chỉ GRPO lượt gốc +0,92 và SCST +0,81; GA chỉ SAPO −1,05; Exec-Box không có. Đổi metric không tách được các thuật toán. Đừng chạy lại; `report/RL_4_METRIC.md`, report/320 §43. **29/12 mở rộng lên 30 lượt RL và F1 thao tác trên đủ 6.958 bước:** `report/RL_4_NHOM_DAY_DU.md` (`harness/rl_4_nhom.py`), report/320 §47. **Đủ 35 hàng 30/12:** Macro-F1 thao tác của các lượt RL chỉ từ 80,57 đến 81,87 (S1 81,49), không lượt nào tách ra rõ. Đừng chạy lại.

**AR+B 2×2, pha 0 (23/12, xong, 0 GPU):** bốn nhánh từ SFT-cont `MATCH` · `MATCH+B` · `AR` · `AR+B` (AR = thưởng theo loại thao tác, B = trọng số lớp nhân vào advantage). Mới có bộ chấm `eval_action_v1`, mã `ar_b_grpo.py`, selftest và replay, mọi số khớp đích; **chưa train nhánh nào**. `MATCH` và `AR+B` trùng công thức với lượt AR-SPICE 9–11/12 (§2f); chỉ `MATCH+B` và `AR` là chưa từng train. [val] Back trên DEV-v3 theo bộ chấm mới, F1: SFT-cont 75,98 · MATCH ck400 63,39 · SA ck400 64,92. Lớp `wait` không nhận ra được từ câu (câu chuẩn 0/172). Chờ user quyết; `report/ACTION_AR_B_2X2_PHA_0_23_12_2026.md`, `report/OUTPUT_AR_B_PHA_0.md`.

**AR+B 2×2, đủ bốn ô (24/12, xong; từ SFT-cont, seed 101, ck400, [val] DEV-v3):** F1 Back / Exec-Voronoi: SFT-cont 75,98 / 62,93 · `MATCH` T4 71,43 / 63,60 · `MATCH+B` 74,44 / 63,23 · `AR` 73,04 / 62,41 · `AR+B` 73,55 / 61,43. Phép so ưu tiên `AR+B` − `MATCH+B`: F1 Back −0,89 [−5,11; +4,17], exec **−1,79 [−2,70; −0,92]**. `AR` − `MATCH`: F1 Back +1,61 ns, exec −1,20*. `MATCH+B` − `MATCH`: F1 Back +3,01 ns, exec −0,37 ns. Tương tác ns ở mọi cột. Hai nhánh có AR nói nhiều bước chạm thành cuộn hơn (42 và 47 bước, MATCH 23); không nhánh GRPO nào có F1 Back hơn SFT-cont. Một seed; hai lượt MATCH cùng công thức đã lệch 8,04 điểm F1 Back. Chưa chấm test, chờ user quyết; đừng train lại bốn nhánh này. AR một mình đã đẩy số bước chạm bị viết thành cuộn từ 23 lên 42, B một mình chỉ lên 28 ⇒ sửa lời giải thích "trọng số B tràn" ở dòng AR+B §2f. `report/OUTPUT_AR_MATCH_B_2X2_DEV.md`, report/320 §44, `runs/ar_spice/g2/README.md`.

### 2h. Bước không chạm của lưới RL đợt B5 (9–10/12/2026; 2.495 bước, đúng loại thao tác)

Mọi nhánh sau S1 kém S1 (S1 85,97); kể cả SFT tiếp 84,49 (− S1 −1,48 [−2,45; −0,55], scroll −7,42) ⇒ hại scroll chủ yếu do train thêm, không riêng RL. So ck500 (84,29): chrF −1,28*, BLEU-4 −1,24*, BERTScore −0,88* kém hơn; DPO +1,16* và GSPO +1,28* hơn; còn lại ngang. Không nhánh nào bằng S1 ở scroll trừ GRPO μ=2 (−1,06, phủ 0). Lô 128 (11/12, report/320 §38b): ngang S1 ở toàn bộ như DPO/GSPO, hơn ck500 +1,32*/+1,36*, scroll −2,12*/−2,52* ⇒ ít rời S1 thì ít hại, không phải lợi thế của lô lớn. Chi tiết report/320 §37; kiểm hoà sinh lại 16/20 (phải khai). Đừng chạy lại. **11 lượt còn lại (30/12, report/320 §47):** RLOO 85,97 (= S1) và SPICE ghép ngẫu nhiên 86,05 không kém S1; chín lượt kia kém S1 có ý nghĩa, nặng nhất GRPO + ROUGE-L 82,61 và PPO λ=1 82,85 (scroll −13,25*). SPICE ghép ngẫu nhiên không hại scroll ⇒ hại scroll đi kèm việc học theo nội dung câu chuẩn, không phải cứ train thêm.
