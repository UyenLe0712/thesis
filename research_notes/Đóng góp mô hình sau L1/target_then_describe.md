# Kiến trúc tách đôi "chọn đích trước, tả đích sau" (planner + describer) cho câu hướng dẫn bước kế tiếp

Ghi chú nghiên cứu ngày 12/12/2026. Nhãn: **[đo]** là số đo có nguồn, **[suy]** là suy luận của ghi chú này, **[val]** là số trên tập kiểm định của dự án (cấm trích ra báo). Không chạy GPU, không sửa tệp dự án.

Kết luận nhanh, chi tiết ở các mục dưới. Pipeline tách đôi khó vượt ck500 có ý nghĩa thống kê. Hướng gần nhất đã đo là TAGE ở biến thể "pred" không cổng (bộ định vị 2.554 bước, bộ biên tập đọc vùng cắt). Biến thể này đạt 158/249 = 63,45 trên val, kém ck500 66,27 là −2,81 [−8,03; +2,41] [val]. Theo công thức ghép lỗi, pipeline chỉ hoà ck500 khi bộ chọn đích trúng đúng phần tử ở khoảng **≥ 0,79** số bước chạm trên test, với giả định bộ tả viết câu dễ trỏ ngang câu chuẩn. Muốn hơn ck500 một MDE thì cần **≥ 0,82**. Con số này cao hơn độ chính xác grounding trên AC-High mà các tác tử 4–7B tinh chỉnh trên toàn bộ AC train đạt được (72,7–78,5, đo theo một tiêu chí khác). Vùng exec kỳ vọng là **54 đến 65, trung tâm khoảng 57–61** [suy]. Giá trị chắc chắn hơn của hướng này là một **phép phân rã oracle**: cho bộ tả đọc dấu đánh đích vàng để tách phần hụt do chọn đích với phần hụt do cách gọi tên. Phép này dùng cho phần "giải thích vì sao" mà thầy yêu cầu, không phải để nâng exec tiêu đề.

## 1. Mô hình nhỏ tinh chỉnh trên AC train đạt bao nhiêu ở AC-High (loại thao tác, grounding, bước đúng)? Bộ chọn đích xuất toạ độ có chọn đúng hơn bộ sinh câu không? Có bài nào so "hành động thẳng" với "tả rồi mới hành động"?

### Takeaway
Với tác tử 4–7B tinh chỉnh trên toàn bộ AC train, AC-High đạt loại thao tác khoảng 84–85, grounding 72,7–78,5 (bán kính 14% bề ngang màn) và bước đúng 66,7–71,2. Tỉ số high-level / low-level ổn định quanh 0,83–0,85, tức chọn "làm gì" mất khoảng 15% so với khi đã có câu hướng dẫn bước. ck500 ngầm chọn đúng phần tử khoảng 0,80–0,82 (suy từ tỉ số với trần câu chuẩn). Vì vậy một bộ chọn đích tường minh chỉ có khoảng trống cỡ vài phần trăm tương đối, và chỉ khi nó đạt mức của tác tử dùng đủ dữ liệu. Bộ định vị của dự án (2.554 bước) đang thấp hơn mức đó khoảng 10 điểm.

### Cited Findings
**Bài gốc AndroidControl** (Li và cs.; dự án ghi venue NeurIPS 2024 D&B và đã tra từ trước; trang arXiv không ghi venue):
- Cách chấm bước đúng: tap, long press, type tính đúng khi toạ độ dự đoán nằm trong hộp phần tử vàng. Đây là tiêu chí hộp, không phải ngưỡng khoảng cách (Phụ lục D.3) — [AndroidControl, arXiv 2406.03679](https://arxiv.org/html/2406.03679)
- PaLM 2S tinh chỉnh LoRA (Bảng 5, IDD, HL / LL):
  - LT-1k: 53,2 / 68,0
  - LT-10k: 63,9 / 78,7
  - LT-all: 65,5 / 80,7
  - LT-all-r64: **70,8 / 83,2**

  Ở App-unseen, LT-all-r64 đạt 58,5 / 78,5. Trên Random-500 (Bảng 4), LT-all-r64 đạt 71,5 / 86,6. Không rõ cỡ của PaLM 2S — [AndroidControl](https://arxiv.org/html/2406.03679)
- Ngoại suy của tác giả:
  - in-domain cần khoảng 1M episode để HL đạt 95% bước đúng;
  - out-of-domain cần khoảng 60M episode cho HL.

  Mốc zero-shot tốt nhất là M3A (GPT-4-Turbo) 42,1 / 55,0 — [AndroidControl](https://arxiv.org/html/2406.03679)

**OS-Atlas** ([ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/0faa4bc5f522076947a030273629d4fe-Abstract-Conference.html)), Bảng 5, thiết lập SFT. Số ghi theo thứ tự Type / Grounding / SR:

| mô hình | AC-High | AC-Low |
|---|---|---|
| InternVL2-4B | 84,09 / 72,73 / 66,72 | 90,94 / 84,05 / 80,10 |
| Qwen2-VL-7B | 83,83 / 77,68 / 69,72 | 91,94 / 86,50 / 82,56 |
| OS-Atlas-4B | 84,69 / 73,79 / 67,54 | 91,92 / 83,76 / 80,64 |
| OS-Atlas-7B | 85,22 / 78,48 / 71,17 | 93,61 / 87,97 / 85,22 |

Grounding tính đúng khi điểm nằm trong khoảng cách 14% bề ngang màn tính từ điểm vàng. Trang không nói rõ lượt SFT có dùng split train của AC hay không. Phụ lục D ghi ảnh màn hình của AC train đã nằm trong dữ liệu tiền huấn luyện — [OS-Atlas, arXiv 2410.23218](https://arxiv.org/html/2410.23218)

**InfiGUI-R1** (preprint, "Under review"):
- InfiGUI-R1-3B: AC-High 82,7 / 74,4 / 71,1; AC-Low 96,0 / 93,2 / 92,1. Huấn luyện có "AndroidControl (10k trajectories + 2k reflection-focused trajectories)".
- Cùng bảng chép UI-TARS-2B: AC-High 81,2 / 78,4 / 68,9.
- Trang không định nghĩa Type hay Grounding cho AC.

Nguồn: [InfiGUI-R1, arXiv 2504.14239](https://arxiv.org/html/2504.14239)

**GUI-R1** (preprint, trang không ghi venue):

| mô hình (AC-High) | Type / GR / SR |
|---|---|
| Qwen2.5-VL-3B gốc | 47,81 / 46,51 / 38,90 |
| Qwen2.5-VL-3B SFT trên GUI-R1-3K (không phải AC train) | 52,05 / 49,53 / 41,22 |
| GUI-R1-3B | 58,04 / 56,24 / 46,55 |

Bảng này gán nhãn "SFT" cho hàng OS-Atlas-4B với 49,01 / 49,51 / 22,77, trùng hàng **zero-shot** trong chính bài OS-Atlas. Hai nguồn mâu thuẫn, nên lấy số của bài gốc OS-Atlas — [GUI-R1, arXiv 2504.10458](https://arxiv.org/html/2504.10458); [OS-Atlas](https://arxiv.org/html/2410.23218)

**So "tả rồi hành động" với "hành động thẳng":**
- Aguvis ([ICML 2025, PMLR v267](https://proceedings.mlr.press/v267/xu25ae.html)), Bảng 6:
  - bỏ inner monologue (câu chỉ dẫn mức thấp mà mô hình tự viết trước hành động): AC-High 61,5 → **60,3**, AC-Low 80,5 → 69,1;
  - bỏ giai đoạn 2 (lập kế hoạch): 58,0 / 75,6;
  - dữ liệu dạy có AndroidControl (13.594).

  Nguồn: [Aguvis, arXiv 2412.04454](https://arxiv.org/html/2412.04454)
- UGround ([ICLR 2025 oral](https://arxiv.org/abs/2410.05243v2)), 500 bước AC:
  - GPT-4o lập kế hoạch và viết mô tả phần tử, UGround trỏ: HL **48,4** / LL 62,4;
  - GPT-4 chọn trên cây trợ năng: 42,1 / 55,0.

  Phân tích tay 60 ca lỗi mỗi split kết luận "planning errors are the dominant cause of failures" — [UGround, arXiv 2410.05243](https://arxiv.org/html/2410.05243). Cùng tập 500 bước, Aguvis-7B hành động thẳng (đã tinh chỉnh) đạt 61,5 HL — [Aguvis](https://arxiv.org/html/2412.04454)

**Số đo trong dự án** [đo]:
- **Bộ định vị `loc_g` của TAGE.**
  - Thiết lập: LoRA trên S1 đã hoà; đầu vào là ảnh + nhiệm vụ; đích là chuỗi `(x, y)` thang 0–1000; dạy trên 2.554 bước click, 1 epoch.
  - Kết quả trong ±14%: val 193/249 = **77,5%** [val]; test 3.103/4.463 = **69,5%**.
  - Trên 84 bước val mà ck500 sai, `loc_g` trúng 40 bước [val].

  Nguồn: `report/267_TRINH_BAY_TAGE_3_10.md` §3.1, §3.3; `report/269_KET_QUA_TAGE_TEST_4_10.md` §3; `runs/tage_test/tage_test_doc.json` (`loc_hit` 3103)
- **Localizer của PATA** (đầu chú ý trên patch): trúng trong hộp **52,0%** trên val400, so với 5,3% của prior — `report/194_TIEN_DO_PATA_C1_VA_QUYET_DINH_MOC_800_24_9.md` §4–5 [val]
- **`gui_sel`** (chọn trong ≤ 40 ứng viên): exec 71,4 khi chịu chọn, nhưng bỏ cuộc 27%; exec tổng 56,13 — `report/HUONG_DA_THU.md` §2b
- **Đường câu → UGround trên test**, xếp theo exec / D.3 / ±14% từng trục:
  - ck500: 60,65 / 67,02 / 68,90;
  - câu chuẩn: 75,73 / 83,82 / 84,23.

  Nguồn: `report/334_BANG_KET_QUA_TONG_HOP.md` §3

### Inferences
- Tỉ lệ ck500 ngầm chọn đúng phần tử ≈ 60,65/75,73 = **0,80** (exec), 67,02/83,82 = 0,80 (D.3), 68,90/84,23 = 0,82 (±14%) [suy]. Phép tính giả định lỗi trỏ của UGround độc lập với việc chọn đích. Nếu các bước ck500 chọn đúng lại dễ trỏ hơn thì tỉ lệ thật thấp hơn.
- Tỉ số HL/LL của tác tử tinh chỉnh đủ dữ liệu, tính từ các số trích ở trên:

  | mô hình | HL / LL |
  |---|---|
  | InternVL2-4B | 66,72/80,10 = 0,83 |
  | OS-Atlas-4B | 67,54/80,64 = 0,84 |
  | Qwen2-VL-7B | 69,72/82,56 = 0,84 |
  | OS-Atlas-7B | 71,17/85,22 = 0,835 |
  | PaLM 2S LT-all-r64 | 70,8/83,2 = 0,85 |

  Coi tỉ số này là "độ chính xác chọn việc" thì tác tử tốt nhất hơn mức ngầm của ck500 khoảng 3–5% tương đối [suy]. Đây là trần khoảng trống cho bộ chọn đích tường minh. LL còn cho cả loại thao tác, nên tỉ số có phần lạc quan cho bên HL [suy].
- So `loc_g` 69,5 với ck500 68,90 trên ±14% là so khập khiễng. Số của `loc_g` không chịu lỗi của bộ trỏ, còn số của ck500 thì có. Quy về cùng thang, `loc_g` chọn đích kém mức ngầm của ck500 khoảng 12 điểm (0,695 so với ≈ 0,82) [suy].
- Theo bài AC, đi từ LT-1k lên LT-10k thì HL tăng +10,7 điểm, từ LT-10k lên LT-all chỉ thêm +1,6 [đo]. Từ đó dạy bộ định vị trên 41.191 bước chạm (gấp 16 lần 2.554) có thể thêm khoảng +5 đến +10 trên ±14% test, tức 75–80 [suy]. Mức này ngang dải grounding AC-High của OS-Atlas SFT (72,7–78,5) [suy; khác tiêu chí].
- Ablation của Aguvis cho thấy viết câu chỉ dẫn trước rồi mới hành động chỉ thêm khoảng +1,2 ở AC-High. Chọn "làm gì" vì vậy gần như không đổi dù thể hiện bằng chữ hay bằng toạ độ. Cũng không có lý do để tin rằng xuất toạ độ tường minh sẽ chọn đúng hơn sinh câu khi cùng dữ liệu và cùng backbone [suy].

### Gaps
- Chưa tìm được bài **bình duyệt** báo Qwen2.5-VL-3B SFT **chỉ** trên AC train, tách đủ Type / GR / SR. GUI-R1 dạy SFT trên 3K mẫu không phải AC. InfiGUI-R1 là preprint.
- Định nghĩa grounding mỗi bài một kiểu: AC dùng hộp; OS-Atlas dùng bán kính 14% bề ngang; InfiGUI không định nghĩa; dự án dùng hình chữ nhật ±14% từng trục cộng Voronoi. Không rõ GR của OS-Atlas có tính trên mọi bước chạm hay chỉ trên các bước đúng loại.
- Không tìm thấy bài nào so trực tiếp "bộ chọn đích xuất toạ độ" với "bộ sinh câu" về độ đúng phần tử khi dùng cùng dữ liệu.
- Mọi mô hình công khai kể trên đều đã thấy AC train. Với dự án (90% tác vụ test thuộc split train chính thức), các mô hình này chỉ dùng làm số tham chiếu, không dùng làm bộ chọn đích được.

## 2. Sinh biểu thức quy chiếu cho vùng đã đánh dấu: mô tả sinh ra giúp người hay bộ trỏ tìm lại phần tử tốt đến đâu so với câu người viết?

### Takeaway
Tả một phần tử cho trước là bài toán đã có từ lâu, cả ở ảnh tự nhiên (REG) lẫn ở GUI (widget captioning, Ferret-UI). Ở ảnh tự nhiên, người tìm lại đúng vật từ câu sinh ra khoảng 69–78% (RefCOCO), và chỉ 48–59% khi câu không được dùng từ chỉ vị trí. Trong dự án, bộ tả đọc vùng cắt quanh điểm vàng đạt exec 73,90 trên val, và **bám rất chặt vào dấu đánh**: đặt vùng cắt sang phần tử lân cận thì exec rơi xuống 24,1 [val]. Như vậy bộ tả điều khiển được, nhưng không tự sửa được đích sai.

### Cited Findings
- **Yu và cs. (CVPR 2017), Bảng 4.** Người trên MTurk bấm vào vật được tả bởi câu sinh có điều kiện trên hộp đích.

  | bộ dữ liệu | speaker+MMI | đủ mô-đun | đủ mô-đun + rerank |
  |---|---|---|---|
  | RefCOCO TestA | 68,82% | 74,08% | 76,95% |
  | RefCOCO TestB | 75,50% | 76,44% | 78,10% |
  | RefCOCO+ TestA | 53,57% | 56,92% | 58,85% |
  | RefCOCO+ TestB | 47,88% | 53,23% | 58,20% |

  Nguồn: [Yu và cs., arXiv 1612.09542](https://arxiv.org/abs/1612.09542). Venue CVPR 2017 lấy theo ghi chú trước của dự án. Đã đọc văn bản PDF, nhưng phần venue chưa mở trang CVF.
- **Widget Captioning** ([EMNLP 2020](https://aclanthology.org/2020.emnlp-main.443)): 162.859 cụm mô tả do người viết cho 61.285 phần tử trên 21.750 màn. Đây là tiền lệ cho việc tả một phần tử GUI cho trước.
- **Ferret-UI** ([ECCV 2024](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/8095_ECCV_2024_paper.php)) gồm hai nhóm tác vụ trên màn di động:
  - tác vụ quy chiếu (phân loại widget, nhận dạng icon, OCR);
  - tác vụ grounding (find widget/icon/text, widget listing).

  Bộ đánh giá có widget captions lấy từ Spotlight.
- **ViP-LLaVA** ([CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Cai_ViP-LLaVA_Making_Large_Multimodal_Models_Understand_Arbitrary_Visual_Prompts_CVPR_2024_paper.html)) vẽ dấu thị giác (hộp, mũi tên, nét vẽ) thẳng lên ảnh thay cho bộ mã hoá vùng riêng. Phần phụ lục có region captioning trên RefCOCOg (CIDEr, METEOR), nhưng chưa lấy được bảng số.
- **Set-of-Mark** không tìm thấy venue bình duyệt; chỉ có preprint arXiv 2310.11441 — [SoM](https://arxiv.org/abs/2310.11441)
- **BiGrounder** (preprint) cho chính sách viết chỉ dẫn "conditioned on the ground-truth target coordinate".
  - Khoảng cách Any@4 − All@4 trên OSWorld-G-R-Variants (2.256 truy vấn) giảm từ khoảng 0,156 xuống 0,085 qua RL.
  - Không có AndroidControl, không so câu sinh với câu người, và phần thân bài không nói đích được đưa vào dưới dạng chữ hay dấu vẽ.
  - Câu vàng chỉ dùng làm dự phòng khi BERTScore < 0,85.

  Nguồn: [BiGrounder, arXiv 2611.07765](https://arxiv.org/html/2611.07765)
- **Marky-mT5** ([CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/html/Wang_Less_Is_More_Generating_Grounded_Navigation_Instructions_From_Landmarks_CVPR_2022_paper.html)) làm hai tầng: một bộ phát hiện mốc, rồi một bộ sinh.
  - Người tìm đường theo câu của mô hình đạt SR 71% trên R2R, so với 75% khi theo câu người viết.
  - Trên RxR, hai con số là 62% và 78%.
  - Tác giả nêu giới hạn: bộ sinh "blind to environment context", nên mắc lỗi ngữ dụng kiểu viết "Leave the room" khi phòng có nhiều lối ra.

  Nguồn: [arXiv 2111.12872](https://arxiv.org/abs/2111.12872)
- **AndroidControl LL:** khi có câu hướng dẫn bước do người viết, PaLM 2S LT-all-r64 đạt 83,2 (IDD, tiêu chí hộp) — [AndroidControl](https://arxiv.org/html/2406.03679). Trong dự án, câu chuẩn đưa qua UGround đạt D.3 **83,82** và exec 75,73 trên 4.463 bước chạm — `report/334` §3 [đo].
- **Bộ tả có điều kiện trong dự án (TAGE `ed_gold`).**
  - Thiết lập: LoRA trên S1 đã hoà. Đầu vào là ảnh gốc, vùng cắt 40% bề ngang quanh một điểm, và câu nháp ck500. Dạy trên 2.554 bước.
  - Exec val [val]:

    | vùng cắt đặt ở | exec val |
    |---|---|
    | điểm vàng | 73,90 (S1 63,45 · ck500 66,27) |
    | phần tử lân cận cùng vai trò | 60/249 = **24,1** (−42,17 so ck500) |

  - Tách theo vùng cắt của `loc_g` [val]:
    - 196 bước vùng cắt chứa phần tử vàng: pred 156 (79,6%), ck500 153;
    - 53 bước còn lại: pred 2 (3,8%), ck500 12.

  Nguồn: `report/267` §3.4–3.5
- **Bản có cổng của TAGE trên test**, 219 bước cổng nhận [đo]:
  - bộ định vị trúng (80 bước): ck500 16 → TAGE 55;
  - bộ định vị sai (139 bước): 60 → 2.

  Câu sửa tả phần tử nằm trong vùng cắt sai, ví dụ "Click on the Richard contact." bị đổi thành "Click on the + icon at the bottom right of the screen." — `report/269` §3

### Inferences
- Lấy mốc trên exec, xác suất "trỏ lại đúng khi đích đã đúng" (D_c) của câu người viết là 0,757. Bộ tả ở val khi vùng cắt đúng đạt khoảng 0,80 [val]. Vì val lạc quan, D_c thực trên test có lẽ chỉ ngang hoặc dưới mức câu chuẩn [suy].
- Bộ tả học từ câu chuẩn thì khó viết câu dễ trỏ hơn câu chuẩn. Muốn vượt mức đó phải có thưởng từ người nghe, mà hướng này vừa dừng ở L1 (nghe − spice −0,58*) và vướng nguyên tắc không đưa bộ trỏ chấm vào thưởng [suy].
- Dấu đánh trên ảnh điều khiển câu rất mạnh: vùng cắt sai làm exec rơi 42 điểm. Đây là điều ngược hẳn với `<point>` (hệ số truyền 0,028), nên lỗi "khai báo không tới câu" được giải. Đổi lại, mọi lỗi của bộ chọn đích đi thẳng ra câu [suy].
- Giới hạn của Marky ứng đúng với GUI: bộ tả chỉ nhìn dấu đánh mà không xét phần tử gây nhiễu thì dễ viết câu mơ hồ (nhiều nút "OK", nhiều ô cùng tên). Vì vậy bộ tả phải thấy toàn màn, không chỉ vùng cắt. TAGE đã cho thấy chỉ vùng cắt thì thiếu ngữ cảnh kiểu "at the top of the screen" [suy].

### Gaps
- Không tìm thấy bài bình duyệt nào về GUI báo **độ trỏ lại của bộ trỏ** trên câu sinh cho một phần tử cho trước, so với câu người viết. BiGrounder gần nhất nhưng là preprint và không có phép so đó.
- Chưa lấy được số của Mao và cs. (CVPR 2016) về câu MMI, và bảng region captioning của ViP-LLaVA.
- Chưa có trần câu chuẩn trên val C1 (249 bước), nên không quy được 73,90 [val] về tỉ lệ so với trần val.
- Venue của Screen2Words (UIST 2021) chưa kiểm trong đợt này.

## 3. Lỗi ghép tầng: exec của pipeline ước được bao nhiêu, hệ số nào dự án phải tự đo?

### Takeaway
Công thức dùng ở đây là exec ≈ P_t · D_c + (1 − P_t) · L:
- P_t: tỉ lệ bộ chọn đích trúng đúng phần tử;
- D_c: xác suất câu của bộ tả trỏ lại đúng khi đích đúng;
- L: phần ăn may khi đích sai.

Lấy D_c = 0,757 (mức câu chuẩn) và L ≈ 0,04 thì pipeline hoà ck500 ở P_t ≈ **0,79** và hơn ck500 một MDE ở P_t ≈ **0,82**. Bộ định vị hiện có đạt 0,695 (±14%, vốn lỏng hơn tiêu chí đúng phần tử), nên exec ước chỉ khoảng 54. Dạy đủ dữ liệu có thể đưa P_t lên khoảng 0,75–0,80, khi đó exec ≈ 58–61 [suy].

### Cited Findings
- **P_t.**
  - `loc_g` (2.554 bước): ±14% test 69,5%, val 77,5% [đo] — `report/269` §3, `report/267` §3.3.
  - Tác tử 4–7B dạy SFT trên AC: grounding AC-High 72,73–78,48 — [OS-Atlas](https://arxiv.org/html/2410.23218).
- **D_c.**
  - Câu chuẩn: exec 75,73, D.3 83,82 [đo] — `report/334` §3.
  - Bộ tả TAGE khi vùng cắt chứa đích vàng: 156/196 = 79,6% [val] — `report/267` §3.5.
- **L.** TAGE khi vùng cắt không chứa đích vàng: 2/53 = 3,8% [val]. Khi vùng cắt đặt quanh phần tử lân cận cùng vai trò: 24,1% [val], vì vùng cắt 40% có khi trùm cả phần tử vàng — `report/267` §3.4–3.5.
- **Loại thao tác.** ck500 đúng loại thao tác 95,85–95,97% trên bước chạm [đo] — `report/334` §3; `runs/tage_test/tage_test_doc.json`.
- **Mốc so.** ck500 exec 60,65; MDE ghép cặp khoảng 2,1 — `CLAUDE.md`, `report/334`.
- **Pipeline thật gần nhất đã đo.** TAGE pred không cổng: 158/249 = 63,45 [val], so ck500 −2,81 [−8,03; +2,41] — `report/267` §3.4.

### Inferences
Các kịch bản dưới cho exec test, tính theo công thức trên với L = 0,038 [suy]:

| kịch bản | P_t | D_c | exec ước |
|---|---|---|---|
| bộ định vị hiện có (2.554 bước) | 0,695 | 0,757 | **53,8** |
| dạy trên 41k bước, mức thấp | 0,75 | 0,757 | 57,7 |
| dạy trên 41k bước, ngang OS-Atlas-7B SFT | 0,78 | 0,757 | 59,9 |
| bộ tả hơn câu chuẩn một chút | 0,80 | 0,80 | 64,8 |
| lạc quan: P_t bằng tỉ số HL/LL của tác tử tốt nhất | 0,85 | 0,757 | 64,9 |

- **Hoà ck500 (60,65)** cần P_t = (0,6065 − 0,038)/(D_c − 0,038), tức 0,79 khi D_c = 0,757 và 0,75 khi D_c = 0,80.
- **Hơn ck500 một MDE (62,75)** cần P_t = 0,82 khi D_c = 0,757 và 0,77 khi D_c = 0,80 [suy].
- P_t trong công thức là xác suất **đúng phần tử**, chặt hơn "trong ±14%". Ở mức ±14%, các số 0,695 và 72,7–78,5 đều là **cận trên** của P_t [suy].
- Pipeline chỉ ăn được khi bộ chọn đích **bổ sung** cho ck500, tức trúng ở những bước ck500 trượt. Trên val, `loc_g` trúng 40/84 bước ck500 sai [val]. Nhưng pipeline thay hẳn ck500, nên nó cũng mất ở những bước ck500 đúng mà bộ chọn đích sai. Cộng hai chiều lại, TAGE pred ra −2,81 [val].
- Tổng hợp: xác suất pipeline hơn ck500 một MDE trên test là thấp. Kỳ vọng trung tâm nằm khoảng −4 đến +0,5 so với ck500 [suy].

**Dự án phải tự đo** (theo thứ tự giá rẻ dần):
1. P_t ở mức **đúng phần tử**, gồm cả Voronoi lẫn hộp vàng, cho `loc_g` trên val (tệp `runs/tage_val/that/loc_val_g.jsonl` đã có, 0 GPU), rồi cho bộ chọn đích dạy đủ dữ liệu.
2. D_c với **dấu đánh vàng trên toàn màn**, không vùng cắt, không câu nháp, trên val. Có thể chạy thêm trên test như một phép phân tích oracle.
3. L và mức bám dấu, bằng cách dời dấu sang phần tử lân cận cùng vai trò (`descriptors_trueD` đã có).
4. Độ bổ sung P(bộ chọn đích đúng | ck500 sai) và P(bộ chọn đích sai | ck500 đúng).
5. Độ đúng loại thao tác của bộ chọn đích, phải ≥ khoảng 96% trên bước chạm.

### Gaps
- Không có nguồn ngoài nào cho tích P_t × D_c trên GUI khi dùng chung một bộ trỏ đóng băng. Các phép tính trên dựa vào giả định độc lập giữa lỗi chọn đích và lỗi trỏ.
- Tỉ lệ rơi từ val xuống test của bộ chọn đích chỉ có một điểm đo (`loc_g`: 77,5 → 69,5).

## 4. Lệch giữa lúc dạy và lúc chạy của bộ tả (dạy trên dấu đánh vàng, chạy trên dấu đánh dự đoán) và cách chữa

### Takeaway
Bộ tả dạy trên dấu vàng sẽ tả trung thành mọi dấu sai. Dự án đã thấy đúng hiện tượng này ở TAGE trên test (139 bước vùng cắt sai: 60 → 2), và ở dạng khác trong S2 (khai báo vàng lúc dạy, tự khai lúc chạy: −1,93). Có hai hướng chữa, và chúng kéo về hai phía ngược nhau. Dạy bộ tả bỏ qua dấu sai thì bộ tả phải tự chọn đích lại, tức quay về S1 có thêm gợi ý. Dạy bộ tả bám dấu thì mọi lỗi của bộ chọn đích đi thẳng ra câu. Chưa tìm thấy bằng chứng rằng có điểm cân bằng nào vượt được ck500 [suy].

### Cited Findings
- **TAGE test, 219 bước cổng nhận** [đo] — `report/269` §3:
  - bộ định vị sai (139 bước): exec ck500 60 → TAGE 2;
  - bộ định vị trúng (80 bước): 16 → 55.
- **Hai cách chữa TAGE tự nêu nhưng chưa chạy:**
  - dạy bộ biên tập chịu được vùng cắt sai (thêm mẫu vùng cắt lệch, đích vẫn là câu chuẩn);
  - dạy bộ định vị trên khoảng 41 nghìn bước click.

  Nguồn: `report/267` (bảng hướng tiếp), `report/269` §4
- **S2:** đích `<desc>[vai trò | tên | <point> | dấu hiệu]</desc>` rồi mới tới câu cho exec 57,2, − S1 −1,93 [−3,08; −0,78]. **GRPO `<point>`:** khai báo +2,56 nhưng exec +0,02, hệ số truyền 0,028 — `report/HUONG_DA_THU.md` §2b
- **Scheduled sampling** ([Bengio và cs., NIPS 2015](https://proceedings.neurips.cc/paper/2015/hash/e995f98d56967d946471af29d7bf99f1-Abstract.html)) và **DAgger** ([Ross, Gordon, Bagnell, AISTATS 2011](https://proceedings.mlr.press/v15/ross11a.html)) là hai cách kinh điển để trộn đầu vào tự dự đoán vào lúc dạy. Ở thí nghiệm tiếng nói của Bengio và cs., lỗi đoán bước kế tăng 15,0 → 34,3 trong khi lỗi giải mã giảm 46,0 → 34,5. Số này lấy từ ghi chú trước `reports/Hướng đóng góp mô hình mạnh nhất.md`, đợt này chưa mở lại bài gốc.
- **Marky-mT5:** bộ sinh mù với ngữ cảnh nên mắc lỗi ngữ dụng — [arXiv 2111.12872](https://arxiv.org/abs/2111.12872)

### Inferences
- **Chữa 1 (dấu đánh nhiễu có kiểm soát).** Khi dạy, dời dấu sang phần tử lân cận cùng vai trò với xác suất bằng tỉ lệ sai của bộ chọn đích (khoảng 25–30%), còn đích vẫn là câu chuẩn. Bộ tả học được "tin dấu khi dấu khớp nhiệm vụ". Đây chính là cách chữa 1 của TAGE ở trên, chưa có số [suy]. Rủi ro: bộ tả học bỏ qua dấu, sinh câu như S1, và pipeline trở thành S1 + gợi ý yếu. Kết quả đó sẽ rơi vào vùng "gợi ý không tới câu" như `<point>` và FGRB [suy].
- **Chữa 2 (dấu dự đoán thật, chia chéo).** Dạy k bộ chọn đích trên k phần của tập dạy, mỗi bộ đánh dấu cho phần còn lại, để dấu lúc dạy có phân bố lỗi giống lúc chạy (kiểu DAgger). Cách này đắt gấp k lần bộ chọn đích [suy].
- **Chữa 3 (dấu mềm).** Đưa top-k điểm hoặc bản đồ nhiệt của bộ chọn đích, để bộ tả tự chọn trong đó. Cách này gần `gui_sel` (khối ứng viên + đầu chọn), vốn bỏ cuộc 27%. Ở đây bộ tả buộc phải viết câu nên không có bỏ cuộc, nhưng nguy cơ tái hiện PATA vẫn còn: thông tin vị trí có, mà câu không dùng [suy].
- Muốn đo mức bám dấu thì so exec val giữa dấu vàng, dấu dời sang lân cận, và không dấu. TAGE đã đo bộ ba này cho dạng vùng cắt: 73,90 / 24,1 / 65,9 [val] (không vùng cắt là nhánh none, 164/249).

### Gaps
- Không tìm thấy bài bình duyệt về GUI hay REG đo riêng hiệu ứng "dạy trên đích vàng, chạy trên đích dự đoán" cho bộ tả có điều kiện.
- Chưa có số nào cho cách chữa 1 hay 2 trong dự án.

## 5. Khác gì S2, `<point>`, `gui_sel`, PATA, TFVF, TAGE? Phản biện mạnh nhất của hội đồng và cách trả lời có tiền lệ

### Takeaway
Hướng này **trùng phần lớn với TAGE** (3–4/10): một bộ định vị, rồi một bộ tả đọc vùng quanh điểm đoán. Theo luật của `HUONG_DA_THU.md`, khi đề xuất phải nói rõ đã thử ngày 3–4/10: TAGE pred không cổng ra −2,81 so ck500 [val]; bản có cổng ra test 60,23, − ck500 −0,43; dừng vì vùng cắt sai bị tả trung thành và cổng chọn ngược. Điểm khác có thật là bốn thứ, và chúng đánh đúng hai lý do dừng của TAGE:
- bộ chọn đích dạy trên toàn bộ 41k bước chạm (TAGE chỉ 2.554);
- dấu đánh vẽ trên toàn màn thay cho vùng cắt;
- không câu nháp, không cổng;
- dạy bộ tả với dấu nhiễu.

Phản biện mạnh nhất sẽ là: "đây là tác tử GUI ghép với bộ chú thích widget, phần sinh câu không còn là đóng góp". Câu trả lời có tiền lệ là cách tách "nói gì / nói thế nào" trong sinh ngôn ngữ (Castro Ferreira EMNLP 2019; Marky-mT5 CVPR 2022). Câu trả lời này chỉ đứng được nếu exec tăng, hoặc nếu hướng được trình như phép phân tích oracle.

### Cited Findings
Bảng so với các hướng đã dừng (nguồn: `report/HUONG_DA_THU.md` §2b–2c, `report/267`, `report/269`):

| hướng đã dừng | cái giống | điểm khác của pipeline tách đôi | lý do dừng cũ còn đứng? |
|---|---|---|---|
| S2 (`<desc>` rồi câu, một mô hình, exec −1,93) | khai báo đích trước câu | hai mô hình riêng; đích là dấu vẽ trên ảnh, không phải chuỗi tự khai | lệch giữa khai báo vàng lúc dạy và tự khai lúc chạy **vẫn còn** |
| GRPO `<point>` (khai báo +2,56, exec +0,02) | đích dạng toạ độ | dấu thị giác buộc câu theo đích: TAGE neg rơi −42 [val] | "khai báo không tới câu" **được giải**, nhưng đổi lại thành lỗi lan truyền |
| `gui_sel` (56,13; bỏ cuộc 27%) | chọn đích tường minh | bộ chọn đích xuất toạ độ, không bỏ cuộc | đích sai vẫn ra câu sai |
| PATA (localizer học được 52% [val], cầu nối không truyền) | đầu dự đoán vị trí | đích đưa qua ảnh vào đầu vào của bộ tả, không qua trạng thái ẩn | giải được nếu bộ tả bám dấu (TAGE cho thấy có bám) |
| TFVF (làm nét vùng đích, không dạy lại) | đánh dấu trên ảnh | bộ tả **được dạy** trên dấu đánh | S1 không phản ứng với vị trí; bộ tả được dạy thì có (TAGE) |
| TAGE (định vị → vùng cắt → biên tập → cổng; test −0,43) | gần như cùng kiến trúc | 41k bước so với 2.554; toàn màn so với vùng cắt; không nháp, không cổng; dấu nhiễu | lỗi vùng cắt sai **vẫn là rủi ro chính** |
| đa nhiệm hộp / toạ độ (bác bằng lập luận) | dạy dự đoán vị trí | tách hai mô hình, không chung trọng số | khác về thiết kế; lập luận cũ chưa có số |

Tiền lệ cho cách tách "nói gì / nói thế nào":
- **Castro Ferreira và cs.** ([EMNLP-IJCNLP 2019](https://aclanthology.org/D19-1052/)), trên WebNLG: pipeline có giám sát ở từng tầng cho kết quả tốt hơn hệ đầu-cuối, và tổng quát sang miền chưa thấy "somewhat better". Đợt này chưa lấy số chi tiết.
- **Marky-mT5** ([CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/html/Wang_Less_Is_More_Generating_Grounded_Navigation_Instructions_From_Landmarks_CVPR_2022_paper.html)): chọn mốc rồi sinh, người tìm đường đạt 71% so với 75% khi theo câu người viết (R2R).
- **AndroidControl** dùng chính cặp HL/LL để tách phần "làm gì" khỏi phần "làm thế nào" — [AndroidControl](https://arxiv.org/html/2406.03679)
- **UGround** dựng tác tử theo đúng mẫu tách đôi: bộ lập kế hoạch viết mô tả phần tử, bộ trỏ trỏ. Lỗi chính nằm ở lập kế hoạch — [UGround](https://arxiv.org/html/2410.05243)

### Inferences
- **Phản biện 1:** "Bộ chọn đích là tác tử GUI có sẵn, bộ tả là widget captioning. Đóng góp sinh câu ở đâu?" Trả lời: bài toán của đề tài là sinh hướng dẫn, và tách "chọn nội dung" khỏi "diễn đạt" là cách làm lâu đời của sinh ngôn ngữ, có bằng chứng bình duyệt rằng pipeline không thua đầu-cuối (Castro Ferreira 2019) và gần mức người trong sinh chỉ dẫn (Marky 2022). Bộ tả có điều kiện còn cho một ứng dụng thật: người soạn hướng dẫn chỉ vào phần tử, hệ thống viết câu [suy]. Câu trả lời yếu đi nhiều nếu exec không tăng, vì khi đó phần mới chỉ còn là ghép hai thành phần đã có.
- **Phản biện 2:** "Mức tăng, nếu có, đến từ bộ chọn đích. Vậy đây là bài toán dự đoán hành động, sao không báo độ chính xác tác tử?" Trả lời: báo cả hai. Exec của pipeline đo câu, còn P_t đo bộ chọn đích. Phân rã ghép cặp (sửa loại thao tác / đổi phần tử như `report/320` §36) cho biết phần nào đến từ đâu [suy].
- **Phản biện 3:** "Sao không dùng OS-Atlas hay UI-TARS làm bộ chọn đích?" Trả lời: các mô hình đó đã thấy AC train (OS-Atlas Phụ lục D; Aguvis có 13.594 mẫu AC; InfiGUI có 10k quỹ đạo AC), trong khi 90% tác vụ test của dự án thuộc split train chính thức (`report/209`). Bộ chọn đích phải tự dạy trên split của dự án [đo về dữ liệu; suy về hệ quả].
- **Câu phát biểu an toàn:** "Chúng tôi tách quyết định chọn phần tử khỏi việc diễn đạt, theo cách làm của sinh ngôn ngữ dạng pipeline, và đo riêng từng phần trên cùng dụng cụ chấm." Cấm "đầu tiên", "novel", "cơ chế mới". UGround và Aguvis đều đã viết mô tả hoặc chỉ dẫn mức thấp trước khi hành động.

### Gaps
- Chưa lấy số chi tiết của Castro Ferreira 2019 cho phần chưa thấy.
- Chưa tra OpenReview ICLR 2027 xem có bài ẩn danh nào làm đúng kiểu "chọn đích rồi tả" cho sinh chỉ dẫn GUI bước kế tiếp hay không.

## 6. Chi phí trên Kaggle T4 và cổng kiểm rẻ nên chạy trước

### Takeaway
Chạy đủ cần hai lượt SFT cỡ S1: bộ chọn đích và bộ tả, mỗi bộ dạy trên khoảng 41k bước chạm. Mốc đo của dự án là 23,3 giờ A100 hoặc 69,5 giờ L4 cho một lượt SFT trên toàn tập dạy. Tốc độ của `loc_g` là 2,8 s/mẫu trên L4, tức khoảng 32 giờ L4 cho mỗi epoch trên 41k bước [suy]. Chưa đo tốc độ T4 cho cấu hình này. Nên chạy trước hai cổng gần như không tốn GPU (G0, G2a), rồi một cổng bộ chọn đích trên 10k bước (G1).

### Cited Findings
- **SFT cỡ S1/S2 trên toàn tập dạy:** 10,38 s/bước và 23,3 giờ trên A100; 31,26 s/bước và 69,5 giờ trên L4. L4 kịch trần bộ nhớ — `report/112_HIEU_TOAN_BO_KY_THUAT.md` §4.3. Bảng chọn máy này có thể đo cho S2, nên phải mở lại trước khi trích.
- **TAGE trên L4:**
  - dạy `loc_g`: 2,8 s/mẫu, 11,3 GiB, khoảng 123 phút cho 2.554 mẫu;
  - dạy `ed_gold`: 6,7 s/mẫu, 13,8 GiB;
  - định vị val: 1,8 s/bước.

  Nguồn: `report/267` §3.2
- **TAGE trên T4 (suy luận test):** định vị 2,9–3,0 s/bước; sửa câu 7,4–7,8 s/bước; chấm 0,26 bước/s — `report/269` §3
- **Hạn mức Kaggle:** 30 giờ GPU mỗi tuần mỗi tài khoản, tối đa 2 phiên cùng lúc — `CLAUDE.md` (Vận hành)

### Inferences
**Chi phí** [suy]:
- Bộ chọn đích trên 41.191 bước: khoảng 32 giờ L4 mỗi epoch.
- Bộ tả trên 41.191 bước: khoảng 34–77 giờ L4, tuỳ có đưa vùng cắt hay ảnh phụ hay không.
- Trên T4 chậm hơn L4 một hệ số chưa đo. Cả hai lượt có thể ngốn 2–4 tuần hạn mức Kaggle trải trên nhiều tài khoản.
- Suy luận test: định vị khoảng 3 s/bước cộng tả khoảng 3–7 s/bước, trên 4.463 bước là khoảng 7–12 giờ T4.

**Cổng kiểm** (thứ tự đề xuất; mọi ngưỡng là [suy]; số [val] chỉ để quyết đi tiếp hay dừng):

| cổng | việc | máy | đi tiếp khi | dừng khi |
|---|---|---|---|---|
| **G0** | Từ `runs/tage_val/that/loc_val_g.jsonl` và tệp thô val của S1, ck500: tính P_t của `loc_g` ở mức **đúng phần tử** (Voronoi, hộp vàng), độ bổ sung với ck500, và cận trên của pipeline = P_t × D_c(TAGE) | 0 GPU (đẩy Kaggle CPU theo luật dự án) | luôn chạy; chỉ để định cỡ | — |
| **G2a** | Phân tích oracle: bộ tả đọc **dấu vàng** trên toàn màn. Rẻ nhất là thử S1 đọc ảnh có vẽ hộp, không dạy, trên val. Nếu S1 không phản ứng với hộp (như TFVF) thì dạy bộ tả ngắn trên 5–10k bước | vài giờ T4 | D_c(val) ≥ mức gold-crop của TAGE (73,90 [val]) | D_c < ck500 val (66,27) ⇒ tả có điều kiện không giúp, dừng cả hướng |
| **G1** | Dạy bộ chọn đích trên 10k bước chạm (trừ val), đo trên val ở cả ±14% lẫn đúng phần tử; ghép với điểm 2.554 bước để vẽ đường theo cỡ dữ liệu | khoảng 8 giờ L4 (2,8 s/mẫu × 10k); T4 chưa đo | val đúng phần tử ≥ khoảng 0,88 (val lạc quan khoảng 8 điểm như `loc_g`: 77,5 → 69,5, nên test khoảng 0,80) | đường dữ liệu phẳng, hoặc val < 0,85 |
| **G3** | Bộ tả dạy với dấu nhiễu (dời sang phần tử lân cận khoảng 25–30%), chạy pipeline đủ trên DEV-v3 [val] so với ck500 và SFT tiếp | 1–2 lượt dài | hơn ck500 trên DEV-v3, bước không chạm không kém SFT tiếp | ≤ ck500 |

- **Giá trị giữ được dù cổng đóng:** G2a chạy thêm trên test như phép phân tích oracle. Phép này cho con số "nếu chọn đúng phần tử thì câu của mô hình đạt bao nhiêu so với câu chuẩn 75,73", từ đó tách khoảng hụt ck500 → trần (15,1 điểm) thành phần chọn đích và phần diễn đạt. Đây là số cho mục "giải thích vì sao" mà thầy đòi, tương tự cặp HL/LL của AndroidControl [suy]. Phải khai đây là oracle, không phải hệ chạy thật.
- **Theo luật dự án:** cần user duyệt trước mọi lượt GPU. Bước không chạm (cuộn, quay lại, gõ chữ) phải giữ hành vi của S1 hoặc ck500, nghĩa là pipeline chỉ thay phần bước chạm. Như vậy bộ chọn đích phải đoán đúng loại thao tác ở mức ck500 (khoảng 96% trên bước chạm).

### Gaps
- Chưa đo tốc độ dạy trên Kaggle T4 cho bộ chọn đích hoặc bộ tả cỡ 41k bước.
- Không rõ bảng chi phí ở `report/112` §4.3 đo cho S1 hay S2.
- Không rõ `runs/tage_test/` có lưu điểm của `loc_g` cho từng bước test hay không (tệp `score_tage_gop_raw.jsonl` chỉ có câu của TAGE và điểm UGround).
