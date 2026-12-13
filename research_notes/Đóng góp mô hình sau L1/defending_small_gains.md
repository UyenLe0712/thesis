# Bảo vệ một mức tăng nhỏ (~1–2 điểm, gần MDE) trước hội đồng: phương pháp luận, checklist, mẫu lập luận

Ghi chú nghiên cứu, 12/12/2026. Phạm vi: các bài phương pháp luận đã bình duyệt về ý nghĩa thống kê, độ mạnh (power), nhiễu hạt giống, kiểm định tương đương, cùng tiền lệ các bài "so sánh có kiểm soát / kết quả âm" được đón nhận tốt. Áp vào dự án: ck500 (GRPO + SPICE từ S1) và một phương pháp mới có thể cho thêm ~+1 điểm.

Quy ước nhãn: **[đo]** = số/sự kiện chép từ tệp trong kho (ghi tệp nguồn); **[suy]** = suy luận hoặc phép tính của người viết ghi chú từ các số [đo], chưa chạy mã, cần tính lại từ tệp thô trước khi đưa vào bài. Venue đã kiểm trong phiên này ghi rõ; preprint ghi rõ là preprint. Không có số val nào trong ghi chú này.

---

## 1. Ý nghĩa thống kê và độ mạnh: các bài phương pháp luận nói gì về kết quả một hạt, nhiễu hạt so với nhiễu mẫu kiểm, số hạt cần, cách báo cáo

### Takeaway
Các bài phương pháp luận thống nhất ở ba điểm: (1) KTC tính trên một lượt train chỉ đo nhiễu của tập kiểm, không đo nhiễu huấn luyện; hai lượt cùng công thức có thể khác nhau "có ý nghĩa"; (2) thí nghiệm thiếu power mà vẫn ra kết quả có ý nghĩa thì thường **phóng đại** độ lớn hiệu ứng (Type M); (3) không có con số hạt "chuẩn": các bài khuyên chạy nhiều lượt, báo khoảng tin cậy, và dùng phân tích power để chọn số lượt. Trong dự án, nhiễu giữa các lượt chiếm phần lớn phương sai của một phép so một hạt [suy], nên +1,55 không được trình như độ lớn hiệu ứng của công thức.

### Cited Findings
- Card et al. định nghĩa power là xác suất bác bỏ H0 khi hiệu ứng có thật; thí nghiệm thiếu power "increase the chances of exaggerated findings"; với tập kiểm nhỏ thì minimum detectable effect (MDE) lớn và "only large improvements will yield sufficiently powered comparisons (i.e., 80% power)". Ví dụ: tập kiểm MT 2.000 câu có khoảng 75% power để phát hiện chênh 1 BLEU. EMNLP 2020, tr. 9263–9274 — [Card et al. 2020](https://aclanthology.org/2020.emnlp-main.745/)
- Card et al., mục khuyến nghị: "Power analyses should be done prior to evaluation when comparing against a baseline"; "Underpowered experiments do not provide convincing evidence of progress"; khuyên công bố điểm lưu cuối để người sau tính power và kiểm ý nghĩa. Họ cũng viết kết quả có ý nghĩa từ thí nghiệm thiếu power dễ phóng đại (Type M) hoặc đảo dấu (Type S), dẫn Gelman & Carlin 2014. McNemar được nêu là phép kiểm chuẩn cho hai bộ phân loại ghép cặp — [Card et al. 2020](https://aclanthology.org/2020.emnlp-main.745/)
- Gelman & Carlin đề xuất "design analysis": ngoài power, tính xác suất sai dấu (Type S) và hệ số phóng đại (Type M, exaggeration ratio) của các ước lượng đạt ý nghĩa; kèm hàm `retrodesign()`. Perspectives on Psychological Science 9(6):641–651, 2014 — [Gelman & Carlin 2014](https://sites.stat.columbia.edu/gelman/research/published/PPS551642_REV2.pdf)
- Dror et al. khảo sát ACL 2017: trong 180 bài dài thực nghiệm chỉ 63 bài có kiểm ý nghĩa; 21 trong số đó không nêu tên phép kiểm; 6/42 dùng sai phép kiểm. TACL 2017: 15/33 bài không kiểm. Trong 110 bài ACL dùng nhiều tập dữ liệu, chỉ 3 bài hiệu chỉnh đa so sánh. Bài đưa cây quyết định chọn phép kiểm; McNemar dành cho quan sát nhị phân ghép cặp. ACL 2018, tr. 1383–1392 — [Dror et al. 2018](https://aclanthology.org/P18-1128/)
- Bouthillier et al. (MLSys 2021, Proceedings of Machine Learning and Systems 3) đưa ba khuyến nghị: (1) "As many sources of variation as possible should be randomized" (khởi tạo, lấy mẫu dữ liệu, tăng cường dữ liệu, cả quá trình chọn siêu tham số); (2) kết luận A hơn B "should not build solely on comparing average performance but account for variance", đề xuất tiêu chí xác suất vượt P(A>B); (3) ưu tiên lấy mẫu lại (out-of-bootstrap) thay vì một tập kiểm cố định — [Bouthillier et al. 2021](https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html); văn bản đầy đủ [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- Bouthillier et al., mô phỏng: so một điểm (single point comparison) có ≈10% dương tính giả và ≈75% âm tính giả; so trung bình với k=50 lượt có <5% dương tính giả nhưng ≈90% âm tính giả; tiêu chí P(A>B) với ngưỡng γ = 0,75 cho ≈5% dương tính giả và ≈30% âm tính giả. Trên các bài toán học có giám sát họ xét, nhiễu do bootstrap dữ liệu kiểm là nguồn lớn nhất, nhiễu khởi tạo "generally is less than 50% of the variance of bootstrap". Họ khuyên "always highlight not only the best-performing procedure, but also all those within the significance bounds", và ghép cặp hạt giữa A và B "is highly recommended" — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- Henderson et al.: 10 lượt TRPO trên HalfCheetah cùng siêu tham số, chỉ đổi hạt, chia thành hai nhóm 5 lượt thì ra hai phân phối khác nhau có ý nghĩa (t = −9,0916, p = 0,0016, Hình 5); chọn top-N lượt hoặc trung bình dưới 5 lượt là "potentially misleading"; "there can be no specific number of trials specified as a recommendation", gợi ý dùng phân tích power và bootstrap CI. AAAI 2018 — [Henderson et al. 2018](https://arxiv.org/abs/1709.06560)
- Reimers & Gurevych: chỉ đổi hạt giống đã cho chênh có ý nghĩa (p < 10⁻⁴) ở hệ gán nhãn chuỗi; hai hệ NER chênh 1 điểm F1 tuỳ hạt; khuyên báo phân phối điểm thay cho một điểm. EMNLP 2017, tr. 338–348 — [Reimers & Gurevych 2017](https://aclanthology.org/D17-1035/). Bài nối tiếp (preprint, arXiv 1803.09578) báo 22% phép so giữa hai mạng giống hệt có p < 0,05 trên CoNLL 2003 NER — [preprint](https://ar5iv.arxiv.org/html/1803.09578)
- Agarwal et al. (Outstanding Paper, NeurIPS 2021): "3-10 runs are prevalent in deep RL"; trong chế độ ít lượt, "point estimates are unlikely to provide definitive answers"; khuyên KTC bootstrap phân tầng (lấy lại các lượt có hoàn lại, độc lập trong từng task), IQM, performance profile, xác suất cải thiện P(X>Y) (lưu ý chỉ số này không tính độ lớn cải thiện); KTC percentile tốt từ khoảng N = 10 lượt — [Agarwal et al. 2021](https://arxiv.org/abs/2108.13264)
- Dodge et al.: điểm test đơn lẻ không đủ để biết mô hình nào tốt hơn; đề xuất báo expected validation performance theo ngân sách tính toán, và chỉ ra nhiều phép so đã công bố sẽ đổi kết luận nếu ngân sách khác. EMNLP-IJCNLP 2019, tr. 2185–2194 — [Dodge et al. 2019](https://aclanthology.org/D19-1224/)
- Bouthillier, Laurent & Vincent phân biệt tái lập phương pháp/kết quả số với tái lập **phát hiện và kết luận**; tái lập số tất định không thay được việc kiểm kết luận có đứng qua nhiễu hay không. ICML 2019, PMLR 97:725–734 — [Bouthillier et al. 2019](https://proceedings.mlr.press/v97/bouthillier19a.html)
- Colas, Sigaud & Oudeyer (**preprint** arXiv 2018): dùng t-test và bootstrap CI để chọn số hạt; ghi rằng mọi bài deep RL do Henderson et al. khảo sát dùng ≤ 5 hạt — [Colas et al. 2018, preprint](https://arxiv.org/abs/1806.08295)

### Inferences
- [đo] Dự án đã đo hai nguồn nhiễu: nhiễu thước trên một cặp điểm lưu SE ≈ 0,38 điểm; nhiễu giữa hạt huấn luyện σ ≈ 0,46 điểm (từ S1/101 so S1/202); MDE 2,11 cho thiết kế một hạt tính cả hai (report/106 mục x12c).
- [suy] Dựng lại: SE của hiệu hai nhánh một hạt ≈ √(0,38² + 2·0,46²) ≈ 0,75, nhân 2,8 (α = 0,05 hai phía, power 80%) ra ≈ 2,1, khớp MDE 2,11. Vậy khoảng 75% phương sai của một phép so một hạt là nhiễu giữa lượt (0,42/0,57). Điều này ngược với kết quả học có giám sát của Bouthillier (khởi tạo < 50% nhiễu dữ liệu kiểm) và giống bức tranh RL của Henderson. Khi viết bài: KTC [+0,80; +2,33] chỉ là KTC của nhiễu thước.
- [đo] A/A − ck500 = −0,92 [−1,36; −0,48], p = 5,5e−05 (report/334 Bảng 1.3). Hai lượt cùng công thức (khác phiên bản thư viện) "khác nhau có ý nghĩa" theo KTC một lượt. Đây là bản sao trong dự án của Hình 5 trong Henderson et al. Hội đồng có thể dùng chính số này để bác mọi câu "X thua/hơn ck500 có ý nghĩa" ở cấp thuật toán.
- [suy] Design analysis kiểu Gelman & Carlin: nếu hiệu ứng thật của công thức khoảng +0,85 (ước lượng gộp ở mục 2) và SE một lượt ≈ 0,75, power ≈ 20% và trung bình các ước lượng đạt ý nghĩa ≈ +1,9 (phóng đại ≈ 2,2 lần). Với SE 0,63 (dùng τ ước từ ba lượt), power ≈ 27%, trung bình ước lượng có ý nghĩa ≈ +1,6. Do đó +1,55 nằm đúng vùng giá trị "lượt may mắn đạt ý nghĩa"; nên báo +1,55 như kết quả của một lượt, còn độ lớn hiệu ứng của công thức là số gộp.
- [suy] Tiêu chí P(A>B) ≥ 0,75 của Bouthillier cần nhiều lượt mỗi nhánh; với 2–3 lượt thì chưa áp được, nhưng có thể nêu trong phần hạn chế như chuẩn mà dự án chưa đạt.

### Gaps
- Không tìm được nguồn bình duyệt nào cho con số hạt "chuẩn" cho RL fine-tuning LLM. Henderson nói rõ là không có con số chung; Agarwal chỉ mô tả thực tế 3–10 lượt.
- Chưa đọc toàn văn Agarwal Bảng 1 (bản HTML chỉ đọc được ~100k ký tự đầu); các khuyến nghị nêu trên lấy từ phần đã đọc.

---

## 2. Hai hạt bất đồng về ý nghĩa: cách phát biểu, phép gộp qua hạt, số hạt thường bị đòi cho RL fine-tuning

### Takeaway
Khi một hạt có ý nghĩa và một hạt không, cách phát biểu an toàn là: báo **từng hạt**, báo **một ước lượng gộp** có tính nhiễu giữa lượt, và chỉ kết luận theo số gộp. Có tiền lệ bình duyệt cho mô hình hỗn hợp với hạt là hiệu ứng ngẫu nhiên (Hagmann et al., ICLR 2023), cho so phân phối điểm qua nhiều hạt (Dror et al., ACL 2019, kiểm ASO), và cho bootstrap phân tầng theo lượt (Agarwal et al., NeurIPS 2021). Với ba lượt GRPO + SPICE, ước lượng gộp khoảng +0,8 đến +0,9 điểm; KTC loại 0 nếu chỉ tính nhiễu thước, nhưng chứa 0 khi tính đúng nhiễu giữa lượt với cỡ mẫu nhỏ [suy].

### Cited Findings
- Dror, Shlomov & Reichart: mô hình sâu không lồi nên kết quả phụ thuộc khởi tạo và tính ngẫu nhiên khi train; so sánh công bằng phải dùng phân phối điểm thực nghiệm chứ không dùng một điểm; đề xuất phép kiểm Almost Stochastic Dominance làm chuẩn. ACL 2019, tr. 2773–2785 — [Dror et al. 2019](https://aclanthology.org/P19-1266/)
- Hagmann, Meier & Riezler: dùng linear mixed effects models (LMEM) và generalized likelihood ratio test để đưa các nguồn nhiễu (hạt, biến thể siêu tham số) vào phép kiểm ý nghĩa; variance component analysis cho hệ số tin cậy (tỉ lệ phương sai thực chất trên tổng phương sai). ICLR 2023 — [Hagmann et al. 2023](https://arxiv.org/abs/2302.04054)
- Dror et al. (TACL 5:471–486, 2017) đề xuất khung Replicability Analysis cho phép so trên nhiều tập dữ liệu, cho rằng cách làm phổ biến trong NLP là "statistically unjustified" — [Dror et al. 2017](https://aclanthology.org/Q17-1033/)
- Agarwal et al.: KTC bootstrap phân tầng lấy lại **các lượt** có hoàn lại trong từng task — [Agarwal et al. 2021](https://arxiv.org/abs/2108.13264)
- Henderson et al.: trung bình trên ít hạt (N < 5) và chọn top-N lượt có thể gây hiểu nhầm — [Henderson et al. 2018](https://arxiv.org/abs/1709.06560)
- Hochlehnert et al. (COLM 2025): kết quả suy luận toán rất nhạy với hạt, tham số giải mã, định dạng câu nhắc, phần cứng/phần mềm; phần lớn phương pháp RL chỉ cho "only modest improvements--far below prior claims--and are prone to overfitting", còn SFT cho "consistently stronger generalization" trong bối cảnh họ xét — [Hochlehnert et al. 2025](https://arxiv.org/abs/2504.07086)
- Lakens: kết quả không có ý nghĩa không cho phép kết luận "không có hiệu ứng"; muốn nói vậy phải kiểm tương đương — [Lakens 2017](https://doi.org/10.1177/1948550617697177)

### Inferences
- [đo] Ba lượt của công thức GRPO + SPICE so với S1 tương ứng: ck500/101 − S1/101 = +1,55 [+0,80; +2,33]; A/A − S1/101 = +0,63 [−0,11; +1,38] p = 0,085 (report/334 Bảng 1.3); ck500/202 − S1/202 = +0,31, p = 0,50. Lưu ý: A/A khác phiên bản thư viện và khác thưởng bước 1 (0,473 so 0,223; HUONG_DA_THU mục 1), nên là lượt lặp lại "rộng" chứ không phải bản sao thuần hạt. Phụ lục Bouthillier cũng ghi phiên bản PyTorch khác nhau cho kết quả khác nhau.
- [suy] Phép gộp (SE của hạt 202 suy từ p = 0,50 ⇒ ≈ 0,46; hai lượt kia lấy từ độ rộng KTC ≈ 0,38–0,39):
  - trung bình thô ba lượt: +0,83, SD 0,64; KTC t với n = 3: [−0,77; +2,43];
  - gộp nghịch đảo phương sai (chỉ nhiễu thước): +0,88 [+0,42; +1,34];
  - hiệu ứng ngẫu nhiên DerSimonian–Laird: +0,85, τ ≈ 0,49, KTC chuẩn [+0,13; +1,58]; hiệu chỉnh Hartung–Knapp với t(2): khoảng [−0,74; +2,44];
  - thổi SE từng lượt bằng nhiễu hạt đã đo (SE ≈ 0,75): hạt 101 cho 1,55 ± 1,47 ⇒ [+0,08; +3,02]; hạt 202 cho 0,31 ± 1,5 ⇒ chứa 0;
  - dấu: 3/3 lượt dương.
  ⇒ Kết luận an toàn: "hướng dương ở cả ba lượt; ước lượng gộp +0,8 đến +0,9; khoảng tin cậy loại 0 khi chỉ tính nhiễu thước, chứa 0 khi tính nhiễu giữa lượt với ba lượt". τ ≈ 0,49 khớp σ hạt 0,46 đã đo độc lập, cho thấy các con số nhất quán với nhau.
- [suy] Phân tích chính nên đưa vào luận văn: mô hình logistic hỗn hợp `exec ~ nhánh + (1|bước) + (1|app) + (1|lượt)` theo tiền lệ Hagmann et al., hoặc bootstrap hai tầng (lấy lại lượt trong mỗi nhánh rồi lấy lại cụm app). Với 2–3 lượt mỗi nhánh, phương sai thành phần "lượt" ước rất kém (một cặp S1 cho σ có bậc tự do 1), nên phải báo kèm phân tích độ nhạy với σ hạt từ 0,3 đến 0,6.
- [suy] Tính số lượt cần, SD hiệu mỗi lượt ≈ 0,65 (√2·0,46): để phát hiện +0,85 với power 80% cần n ≈ (2,8·0,65/0,85)² ≈ 4,6, tức khoảng 5 cặp lượt (6 nếu hiệu chỉnh t). Để phát hiện ck500 − SFT tiếp ≈ +0,5 cần ≈ 13 cặp. Vậy câu hỏi "RL có hơn SFT tiếp không" **không thể trả lời trong ngân sách hiện tại**; nên viết thẳng điều này trong phần hạn chế thay vì để hội đồng tự phát hiện.
- [suy] Mẫu phát biểu khi hai hạt bất đồng (tiếng Anh, chuyển sang tiếng Việt khi viết):
  "With seed 101 the gain over S1 is +1.55 [0.80, 2.33] (test-set uncertainty only); with seed 202 it is +0.31 (n.s.); an independent re-run of the same recipe gives +0.63. All three runs point in the same direction. Pooling them gives an estimated recipe effect of about +0.85 points; once run-to-run variance is included, the interval is wide and includes zero. We therefore report the gain as consistent in direction but not established in size."

### Gaps
- Không kiểm được trong phiên này chi tiết partial conjunction / đếm số tập dữ liệu có hiệu ứng trong Dror et al. TACL 2017 (trang tóm tắt không nêu); cần đọc toàn văn trước khi trích theo nghĩa đó.
- Không tìm được nguồn bình duyệt nói số hạt tối thiểu mà reviewer RL fine-tuning LLM thường đòi. Kết quả tìm kiếm có nói Hochlehnert et al. khuyên "ít nhất 10 hạt" cho benchmark nhỏ, nhưng trang tóm tắt arXiv không xác nhận, và có thể đó là hạt **giải mã/đánh giá** chứ không phải hạt train ⇒ chưa được trích.
- Tham chiếu bootstrap phân cấp trong khoa học thần kinh (hay được dẫn cho bootstrap hai tầng) chưa kiểm venue, nên không đưa vào.

---

## 3. Phân rã cơ chế và độ bền qua nhiều bộ chấm: hỗ trợ được gì, không hỗ trợ được gì

### Takeaway
Ba bộ chấm cùng hướng và phép phân rã cơ chế làm tăng **độ tin rằng hiệu ứng không phải do dụng cụ đo**, nhưng không thay được lượt lặp lại: chúng chấm **cùng một tập câu của cùng một lượt**, nên không đụng tới nhiễu giữa lượt, là nguồn nhiễu lớn nhất. Cơ chế chỉ thành bằng chứng mạnh khi được dự đoán trước và xuất hiện ở **nhiều lượt độc lập**. Trong dự án, phần lặp lại được qua các lượt (sửa loại thao tác) không riêng của RL; phần có thể riêng của RL (đổi đúng phần tử) chưa lặp lại [đo/suy].

### Cited Findings
- Marie, Fujita & Rubino (ACL-IJCNLP 2021, tr. 7297–7306, Outstanding Paper) phân tích 769 bài MT 2010–2020: ngày càng nhiều bài chỉ dựa vào chênh BLEU, không kiểm ý nghĩa, không đánh giá người; sự tích tụ các lỗi này dẫn tới đánh giá đáng ngờ; kiểm ý nghĩa là công cụ rẻ và hiệu quả để biết một chênh lệch có đáng tin không — [Marie et al. 2021](https://aclanthology.org/2021.acl-long.566)
- Engstrom et al. (ICLR 2020): lợi thế của PPO so với TRPO chủ yếu đến từ các tối ưu ở mức mã (chuẩn hoá thưởng, khởi tạo trực giao, cắt gradient), không phải từ thay đổi thuật toán cốt lõi. Đây là tiền lệ cho thấy quy công cho "thuật toán" phải kiểm bằng ablation — [Engstrom et al. 2020](https://arxiv.org/abs/2005.12729)
- Dror et al. TACL 2017: phép so trên nhiều tập (ở đây tương tự nhiều bộ chấm) cần xử lý đa so sánh đúng cách — [Dror et al. 2017](https://aclanthology.org/Q17-1033/)
- Bouthillier et al. ICML 2019: phải tách tái lập con số khỏi tái lập kết luận — [Bouthillier et al. 2019](https://proceedings.mlr.press/v97/bouthillier19a.html)

### Inferences
- [đo] ck500 − S1 dưới ba bộ chấm: UGround +1,55; UI-Venus +1,55 [+0,82; +2,30]; Phi-4 +0,69. UI-Venus cùng họ Qwen; UGround có AndroidControl 47K trong recipe (CLAUDE.md).
- [suy] Cách viết đúng: "the direction of the gain does not depend on the choice of grounder (3/3 graders, including one outside the Qwen family)". Không viết "replicated under three graders": ba bộ chấm đo lại cùng một lượt, và hai trong ba có liên hệ với dữ liệu hoặc họ mô hình. Bằng chứng này đóng đòn "do dụng cụ đo", không đóng đòn "do hạt may mắn".
- [đo] Phân rã: sửa loại thao tác so S1 ≈ +30 bước **ở mọi nhánh**, kể cả SFT tiếp; đổi đúng phần tử so S1: SFT tiếp +14 · Dr.GRPO +18 · ck500 +41 · SPICE-MATCH +48 · SA +65; "+41" không lặp lại ở lượt A/A (HUONG_DA_THU 2d, 2f; report/320 §36). SA − SFT tiếp = loại −0,02 + phần tử +1,08 [+0,52; +1,65], một hạt.
- [suy] Phần lặp lại được (sửa loại thao tác) là hiệu ứng của **việc train thêm trên 1.000 câu nhắc**, không riêng RL. Ứng viên duy nhất cho cơ chế riêng của RL là "đổi đúng phần tử", và hiện chỉ có ở 1–2 lượt. Phép kiểm 0 GPU có giá trị nhất: tính thành phần "đổi phần tử" cho **cả 22 nhánh lưới + A/A + ck500/202** so với SFT tiếp, có KTC bootstrap cụm. Nếu đa số nhánh RL dương có ý nghĩa thì có một cơ chế lặp lại qua nhiều lượt độc lập (đáng tin hơn hẳn một lượt). Nếu không thì bỏ câu "RL giúp chọn đúng phần tử".
- [đo] ACU (phần AndroidControl S1 chưa thấy, 1.484 bước chạm): ck500 − S1/101 = +4,58 [+3,17; +6,05], p = 2,1e−10, vượt MDE; ck500/202 trên ACU 56,20 (report/334 §10). Bảng §10 chưa có S1/202, SFT tiếp, A/A trên ACU.
- [suy] ACU có thể là nơi cho con số **cao nhất mà vẫn bảo vệ được**, nếu hiệu ứng lặp lại ở hạt 202 và hơn SFT tiếp. Hiện ck500/202 − S1/101 trên ACU ≈ +4,0, nhưng đây là phép so lệch hạt, không dùng được.

### Gaps
- Không tìm được tiền lệ bình duyệt trong mảng GUI grounding hoặc tạo biểu thức quy chiếu dùng lập luận "cùng hướng qua nhiều bộ chấm" làm bằng chứng chính; chỉ có tiền lệ chung về việc không dựa vào một độ đo (Marie et al.).
- Chưa rõ bootstrap "cụm app" xử lý thế nào phần bước không gán được app. Hai nguồn trong kho ghi khác nhau: CLAUDE.md ghi 55%, report/108 ghi 59,3%. Cần kiểm trước khi trình phân tích theo app.

---

## 4. Kiểm định tương đương (TOST/ROPE) và biến lưới ~22 biến thể "hoà" thành đóng góp

### Takeaway
Muốn nói "không biến thể nào hơn ck500" thì phải chuyển từ "không có ý nghĩa" sang **kiểm tương đương với một biên Δ khai rõ** (TOST, Schuirmann 1987; Lakens 2017) hoặc ROPE kiểu Bayes (Benavoli et al., JMLR 2017). Lưới 22 biến thể có hình dạng đúng của một bài so sánh có kiểm soát, giống các bài được đón nhận tốt như Lucic et al. (NeurIPS 2018), Melis et al. (ICLR 2018), Engstrom et al. (ICLR 2020), Andrychowicz et al. (ICLR 2021), Ahmadian et al. (ACL 2024), Xu et al. (ICML 2024), Hochlehnert et al. (COLM 2025). Ở cấp từng nhánh một lượt, tính cả nhiễu giữa lượt thì không chứng minh được tương đương trong ±1 điểm; tương đương chỉ chứng minh được ở **cấp cả lưới** [suy].

### Cited Findings
- Schuirmann, D. J. (1987). "A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability." Journal of Pharmacokinetics and Biopharmaceutics, 15, 657–680 (dẫn theo danh mục tham khảo của Lakens 2017) — [Lakens 2017](https://doi.org/10.1177/1948550617697177)
- Lakens (Social Psychological and Personality Science 8(4):355–362, 2017): trong TOST, "an upper and lower equivalence bound is specified based on the smallest effect size of interest"; TOST "can be used to statistically reject the presence of effects large enough to be considered worthwhile"; có thể quyết định bằng KTC 90%. Kết hợp NHST và kiểm tương đương cho bốn kết cục: tương đương và không khác 0; khác 0 nhưng không tương đương; khác 0 **và** tương đương; không xác định — [Lakens 2017](https://doi.org/10.1177/1948550617697177) (bản PMC: PMC5502906)
- Benavoli, Corani, Demšar & Zaffalon (JMLR 18(77):1–36, 2017): khuyên bỏ NHST khi so bộ phân loại, thay bằng phân tích Bayes; định nghĩa vùng tương đương thực tế (rope), ví dụ hai bộ phân loại chênh độ chính xác < 1% là "practically equivalent", rope = [−0,01; 0,01]; từ hậu nghiệm tính xác suất "thực tế kém hơn / tương đương / hơn" — [Benavoli et al. 2017](https://jmlr.org/papers/v18/16-305.html)
- Bouthillier et al.: nêu mọi quy trình nằm trong biên ý nghĩa, không chỉ quy trình đứng đầu — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- Lucic et al. (NeurIPS 2018): nghiên cứu lớn trên nhiều biến thể GAN; "did not find evidence that any of the tested algorithms consistently outperforms the non-saturating GAN"; khác biệt chủ yếu do ngân sách tính toán và tinh chỉnh — [Lucic et al. 2018](https://papers.nips.cc/paper/2018/hash/e46de7e1bcaaced9a54f1e9d0d2f800d-Abstract.html)
- Melis, Dyer & Blunsom (ICLR 2018): khi tinh chỉnh đúng, LSTM chuẩn hơn các kiến trúc mới hơn; kết quả cũ không đáng tin vì khác mã nguồn và ngân sách — [Melis et al. 2018](https://arxiv.org/abs/1707.05589)
- Engstrom et al. (ICLR 2020): chi tiết cài đặt quan trọng hơn việc chọn TRPO hay PPO — [Engstrom et al. 2020](https://arxiv.org/abs/2005.12729)
- Andrychowicz et al. (ICLR 2021, tên bản hội nghị "What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study"): hơn 50 lựa chọn thiết kế, hơn 250.000 agent, năm môi trường — [Andrychowicz et al. 2021](https://arxiv.org/abs/2006.05990)
- Ahmadian et al. (ACL 2024, tr. 12248–12267): REINFORCE và RLOO đơn giản hơn PPO mà hơn PPO, DPO, RAFT trong RLHF; đặt lại câu hỏi về giả định thiết kế của PPO — [Ahmadian et al. 2024](https://aclanthology.org/2024.acl-long.662)
- Xu et al. (ICML 2024, PMLR 235:54983–54998): nghiên cứu so sánh DPO với PPO, chỉ ra các yếu tố (chuẩn hoá advantage, lô lớn, cập nhật EMA mô hình tham chiếu) quyết định kết quả PPO — [Xu et al. 2024](https://proceedings.mlr.press/v235/xu24h.html)
- Ramamurthy et al. (ICLR 2023): RL4LMs và benchmark GRUE, 6 tác vụ sinh văn bản giám sát bằng hàm thưởng; so PPO, NLPO và phương pháp có giám sát — [Ramamurthy et al. 2023](https://arxiv.org/abs/2210.01241)
- Hochlehnert et al. (COLM 2025): cải thiện của nhiều phương pháp RL gần đây nằm trong biên nhiễu; RL chỉ cho cải thiện khiêm tốn, SFT tổng quát hoá ổn định hơn — [Hochlehnert et al. 2025](https://arxiv.org/abs/2504.07086)

### Inferences
- [suy] Thống kê lưới, tính từ 22 nhánh test trong HUONG_DA_THU §2d (REINFORCE, RLOO, SCST, PPO ×2, Dr.GRPO, DPO, DAPO, μ=2, GSPO, REINFORCE++ lô 64/128, CISPO, SAPO, GRPO lô 128, thưởng ROUGE-L/chrF/BLEU-4/BERTScore/SPIDEr/METEOR/CIDEr-D; không gồm ck500, A/A, SFT tiếp):
  - trung bình 59,97, SD 0,45;
  - 21/22 nhánh trên S1/101 (59,11), chỉ SAPO dưới;
  - 8/22 nhánh trên SFT tiếp (60,16);
  - ck500 (60,65) đứng đầu. Kỳ vọng giá trị lớn nhất của 23 lần rút từ N(59,97; 0,45) ≈ trung bình + 1,9 SD ≈ 60,8, nên vị trí đầu của ck500 hoàn toàn khớp với giả thuyết "mọi nhánh như nhau";
  - trung bình hai lượt cùng công thức trên hạt 101 (ck500, A/A) = 60,20, gần trung bình lưới.
- [suy] SD giữa các nhánh (0,45) **không lớn hơn** σ giữa hạt của một công thức (0,46). Theo tinh thần variance component analysis của Hagmann et al.: không có bằng chứng rằng việc chọn thuật toán hay thưởng giải thích thêm phương sai exec ngoài nhiễu giữa lượt. Đây là câu kết luận chính đứng được của lưới, và là câu trả lời trực tiếp cho yêu cầu của thầy ("so GRPO với họ RL khác, SPICE với độ đo khác, giải thích vì sao").
- [suy] Hệ quả cho các câu kiểu "DPO thua ck500 −1,21*": KTC một lượt chỉ có nhiễu thước, mà A/A cũng "thua ck500 −0,92*". Các câu này phải viết lại thành so với **công thức tham chiếu** (trung bình ck500 và A/A, hoặc mô hình hỗn hợp có hiệu ứng lượt), hoặc chỉ giữ như mô tả từng điểm lưu.
- [suy] Cách làm TOST cho lưới:
  1. Khai Δ kèm lý do. Ứng viên: Δ = 1,0 điểm (≈ chênh giữa hai lượt cùng công thức 0,7–0,9 [đo]; dưới mức đó dụng cụ không phân biệt được) hoặc Δ = nửa mức S1 → công thức. Phải nói thật rằng Δ chọn **sau** khi đã thấy số lưới (luật minh bạch của dự án, không dùng khung "đăng ký trước").
  2. Cấp từng nhánh, chỉ nhiễu thước: KTC 90% bootstrap cụm của hiệu ghép cặp nằm trọn trong (−Δ; +Δ) thì "tương đương ở mức điểm lưu". Câu này nói về hai điểm lưu, không nói về hai thuật toán.
  3. Cấp từng nhánh, có nhiễu lượt: SE ≈ 0,75 ⇒ nửa độ rộng KTC 90% ≈ 1,23 > 1 ⇒ **không nhánh một lượt nào chứng minh được tương đương trong ±1**. Đây là giới hạn phải khai.
  4. Cấp cả lưới: mô hình hiệu ứng ngẫu nhiên cho 22 hiệu (nhánh − công thức tham chiếu), báo trung bình, τ giữa nhánh, KTC 90%. Câu đứng được: "the class mean is within ±Δ of the reference and between-variant heterogeneity is indistinguishable from run-to-run noise".
  5. Song song, ROPE Bayes theo Benavoli với rope = [−Δ; +Δ], báo P(tương đương thực tế) cho từng nhánh.
  6. Gắn mỗi phép so một trong bốn kết cục của Lakens; nhãn "khác 0 và tương đương" (ví dụ chênh −0,65 có ý nghĩa nhưng nằm trong ±1) giúp hoá giải lời đọc "thua có ý nghĩa".
- [suy] Khung đóng góp: "a controlled comparison of 22 RL algorithms and reward metrics from the same SFT checkpoint, same 1,000 prompts, same evaluation". Bốn phát hiện: (1) mọi biến thể nằm trong một dải hẹp; (2) không biến thể nào hơn công thức tham chiếu khi tính nhiễu lượt; (3) SFT tiếp trên cùng câu nhắc đạt cùng mức exec; (4) khác biệt giữa các biến thể hiện ra ở độ đo văn bản và bước không chạm (scroll), không ở exec. Câu (3) và (4) giống đúng cấu trúc phát hiện của Hochlehnert et al. và Lucic et al. Nên trình đây là đóng góp thực nghiệm, cạnh đóng góp mô hình chứ không thay nó.

### Gaps
- Không tìm được tiền lệ bình duyệt trong image captioning dùng TOST/ROPE cho phép so phần thưởng RL; RL4LMs là tiền lệ gần nhất cho việc so nhiều hàm thưởng, nhưng chưa đọc toàn văn phần hàm thưởng.
- Không có chuẩn ngành cho Δ trong exec; mọi lựa chọn Δ phải tự biện hộ.
- Bài "metric learning reality check" (Musgrave et al.) hay được dẫn cùng nhóm nhưng chưa kiểm venue trong phiên này, nên không đưa vào.

---

## 5. Bằng chứng thêm rẻ nhất tính theo giờ GPU

### Takeaway
Nguồn nhiễu lớn nhất là nhiễu giữa lượt (~75% phương sai một phép so một hạt) [suy], nên bằng chứng có giá trị nhất là thứ **thêm lượt độc lập** hoặc **thêm một tập kiểm thứ hai cho các lượt đã có**. Thêm bộ chấm hay mở rộng tập kiểm chính gần như không đụng nguồn nhiễu này. Xếp theo giá trị trên giờ GPU: (1) phân tích lại 0 GPU; (2) chỉ suy luận, chạy các lượt đã có trên ACU; (3) thêm một lượt train.

### Cited Findings
- Bouthillier et al.: ngẫu nhiên hoá nhiều nguồn nhiễu giúp ước lượng gần ước lượng lý tưởng với chi phí tính toán thấp hơn 51 lần; thay đổi nhỏ hơn nhiễu của tập kiểm sẽ không tổng quát hoá — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- Card et al.: tập kiểm quyết định MDE; với tác vụ không còn đủ power, nên mở rộng tập kiểm; khuyên phân tích power trước khi đánh giá — [Card et al. 2020](https://aclanthology.org/2020.emnlp-main.745/)
- Henderson et al.; Colas et al. (preprint): dùng phân tích power hoặc bootstrap để chọn số lượt — [Henderson et al. 2018](https://arxiv.org/abs/1709.06560); [Colas et al. 2018, preprint](https://arxiv.org/abs/1806.08295)
- Dodge et al.: báo kết quả theo ngân sách (số cấu hình đã thử) — [Dodge et al. 2019](https://aclanthology.org/D19-1224/)

### Inferences
Chi phí dưới đây là [suy] dựng từ tốc độ [đo]: GRPO trên Kaggle T4 ≈ 146–160 s/bước (report/254), 500 bước ≈ 20–22 giờ T4; sinh câu tập kiểm 4.463 bước ≈ 2,78 s/bước ≈ 3,4 giờ, cả chấm vừa trong trần 4,4 giờ (report/337); ACU 1.484 bước ≈ 1,2 giờ sinh câu + chấm; Kaggle cho 30 giờ GPU/tuần/tài khoản (CLAUDE.md).

| # | việc | giờ GPU (T4) | đánh vào đòn nào | giá trị / giờ |
|---|---|---|---|---|
| 1 | Gộp ba lượt GRPO + SPICE (mục 2), thổi SE bằng σ hạt, design analysis Type M | 0 (CPU) | "+1,55 là một hạt may mắn" | rất cao |
| 2 | TOST/ROPE + phân tích thành phần phương sai cho lưới 22 nhánh (mục 4); Holm/BH cho cả họ | 0 | "sao biết không thuật toán nào hơn"; yêu cầu của thầy | rất cao |
| 3 | Thành phần "đổi phần tử" cho mọi nhánh + A/A + ck500/202 so SFT tiếp (mục 3) | 0 | "RL khác SFT ở chỗ nào" | cao |
| 4 | Forest plot theo app và theo loại thao tác; kiểm dấu qua app (ghi rõ cách xử bước không gán app) | 0 | "hiệu ứng dồn vào vài app" | trung bình |
| 5 | Báo ngân sách: số hướng, số biến thể đã thử, thứ tự thời gian (ck500 có số test 2/10, lưới chạy tháng 11) | 0 | "chọn kết quả đẹp" | trung bình |
| 6 | Chạy **S1/202, SFT tiếp, A/A** trên ACU (dùng điểm lưu sẵn) | ≈ 3 × 1,5 ≈ 4–5 | lặp lại +4,58 ở hạt thứ hai; so RL với SFT trên phần chưa thấy | **cao nhất trong nhóm có tốn GPU** |
| 7 | Chấm lại câu của ck500/202 và S1/202 bằng UI-Venus và Phi-4 (câu đã có, chỉ chạy bộ chấm) | ≈ 2–4 | độ bền dụng cụ cho hạt 2 | trung bình |
| 8 | Lịch sử tự sinh cho cặp hạt 202 | ≈ 7 | độ bền điều kiện suy luận ở hạt 2 | thấp–trung bình |
| 9 | Thêm một lượt GRPO + SPICE từ S1/101 (đổi hạt RL) + test | ≈ 25 | nhiễu giữa lượt, nguồn nhiễu lớn nhất | cao nhưng đắt; user đang cấm thêm hạt |
| 10 | Mở rộng tập kiểm chính | không còn dữ liệu AC ngoài ACU | nhiễu thước (~25% phương sai) | thấp |
| 11 | Thêm bộ chấm thứ tư | ≈ 3–5 | dụng cụ (đã có 3/3) | thấp |

- [suy] Việc 6 mạnh vì ACU là tập kiểm thứ hai mà mô hình S1 chưa thấy, hiệu ứng ở đó lớn hơn MDE nhiều. Nếu ck500/202 − S1/202 trên ACU cũng dương có ý nghĩa thì có hai lượt độc lập × hai tập kiểm, đủ để viết "replicated across seeds on the held-out portion". Nếu SFT tiếp trên ACU thấp hơn ck500 có ý nghĩa thì đó là bằng chứng đầu tiên cho lợi thế riêng của RL ở phần chưa thấy. Nếu không thì biết sớm, trước khi viết.
- [suy] Nếu user mở lại ngân sách hạt, thứ tự đáng làm: một lượt SFT tiếp thứ hai (để biết σ của nhánh so sánh mạnh nhất), rồi lượt GRPO + SPICE thứ tư. Với 5 lượt mỗi nhánh thì áp được tiêu chí P(A>B) ≥ 0,75 của Bouthillier.

### Gaps
- Chi phí suy luận UI-Venus-7B và Phi-4 trên T4 chưa tra trong kho ở phiên này; con số 2–4 giờ là ước lượng.
- Chưa kiểm trong `runs/acu/` xem đã có câu sinh của S1/202, SFT tiếp, A/A hay chưa; nếu có thì việc 6 về 0 GPU.

---

## 6. Quy tắc câu chữ và mẫu câu tiếng Anh

### Takeaway
Các bài phương pháp luận đều cảnh báo ba lỗi câu chữ: đọc "không có ý nghĩa" thành "không có hiệu ứng" (Lakens), coi một lượt là bằng chứng cho thuật toán (Henderson, Reimers & Gurevych, Bouthillier), và chỉ nêu nhánh đứng đầu (Bouthillier). Câu đúng nêu rõ estimand (điểm lưu hay công thức), nguồn nhiễu mà khoảng tin cậy bao, và số lượt.

### Cited Findings
- "Lack of significance" không đồng nghĩa với không có hiệu ứng; phải kiểm tương đương — [Lakens 2017](https://doi.org/10.1177/1948550617697177)
- Nêu mọi quy trình trong biên ý nghĩa, không chỉ quy trình tốt nhất — [Bouthillier et al. 2021](https://arxiv.org/abs/2103.03098)
- Báo phân phối điểm chứ không báo một điểm — [Reimers & Gurevych 2017](https://aclanthology.org/D17-1035/); [Dror et al. 2019](https://aclanthology.org/P19-1266/)
- Báo KTC của tổng hợp, không chỉ ước lượng điểm — [Agarwal et al. 2021](https://arxiv.org/abs/2108.13264)
- Thí nghiệm thiếu power không là bằng chứng thuyết phục cho tiến bộ — [Card et al. 2020](https://aclanthology.org/2020.emnlp-main.745/)

### Inferences
[suy] Danh sách tránh (cùng chiều với luật sẵn có trong CLAUDE.md: cấm "SPICE tốt nhất", cấm "đầu tiên/novel"):
- "best / outperforms all / state-of-the-art" cho ck500 hoặc SPICE;
- "significantly better" mà không nêu KTC chỉ bao nhiễu thước;
- "consistently" khi chỉ 1/2 hạt có ý nghĩa;
- "no difference" khi chỉ có p > 0,05;
- "X loses significantly to ck500" như kết luận về thuật toán;
- "RL is necessary / RL is better than SFT" (ck500 − SFT tiếp +0,49, p = 0,11 [đo]);
- "replicated under three graders";
- báo +1,55 như độ lớn hiệu ứng của phương pháp.

Mẫu câu (tiếng Anh; viết lại sang tiếng Việt theo luật văn phong của dự án):
- Estimand: "We distinguish two quantities: the difference between two specific checkpoints, whose uncertainty comes only from test-set sampling, and the effect of a training recipe, which also varies across training runs."
- Kết quả chính: "Relative to S1, the GRPO+SPICE recipe improves exec in all three runs (+1.55, +0.63, +0.31). The pooled estimate is about +0.85 points. Only the first run is significant on its own, and the pooled interval includes zero once run-to-run variance is included. The single-seed MDE of this design is 2.1 points."
- Giải thích +1.55: "Because single-run comparisons in this design have low power, significant single-run estimates are expected to overstate the true effect (Gelman & Carlin, 2014); we therefore treat +1.55 as an upper-end draw rather than as the effect size."
- Lưới: "Across 22 algorithm and reward variants trained from the same SFT checkpoint on the same prompts, exec spans 58.8–60.7 (SD 0.45), no wider than the run-to-run spread of a single recipe (≈0.46). None improves on the reference recipe once run variance is considered. We report the leading group rather than a single winner (Bouthillier et al., 2021)."
- Tương đương: "Within an equivalence margin of ±Δ = 1.0 exec points, chosen because two runs of the same recipe differ by 0.7–0.9 points, the mean of the variants is equivalent to the reference (TOST, 90% CI [·, ·])."
- Cơ chế: "The part of the gain that recurs across runs is the correction of action type, which continued SFT on the same prompts also produces. The element-selection gain (+41 steps) appears in one run only and is reported as exploratory."
- Dụng cụ: "The sign of the gain does not depend on the grounder used for scoring (UGround, UI-Venus, Phi-4); since all graders score the same generated sentences, this addresses measurement validity, not training variance."
- Hạn chế: "Detecting a 0.5-point difference between RL and continued SFT would require roughly 13 runs per arm; this was outside our budget, so we do not claim that RL is superior to continued SFT."

### Gaps
- Không có nguồn bình duyệt nào đưa ra "danh sách từ cấm" chính thức; danh sách trên là tổng hợp [suy] từ các khuyến nghị đã trích.

---

## 7. Checklist và mẫu lập luận: (a) ck500 hiện tại, (b) phương pháp mới có thể cho thêm ~+1

### Takeaway
Một mức tăng 1–2 điểm gần MDE chỉ đứng được trước hội đồng khó tính khi đủ năm lớp: (1) estimand rõ, (2) số từng lượt cộng số gộp có tính nhiễu lượt, (3) so với nhánh so sánh mạnh nhất không dùng RL (SFT tiếp), (4) tương đương/không thua có biên khai rõ cho các phép so hoà, (5) cơ chế và độ bền dụng cụ trình như bằng chứng hỗ trợ chứ không phải bằng chứng lặp lại. Với phương pháp mới, đặt quy tắc quyết định trước khi chạy test và bắt buộc ít nhất hai lượt.

### Cited Findings
- Phân tích power trước khi đánh giá; thí nghiệm thiếu power không thuyết phục — [Card et al. 2020](https://aclanthology.org/2020.emnlp-main.745/)
- Ngẫu nhiên hoá nhiều nguồn nhiễu, tiêu chí P(A>B) ≥ 0,75, nêu mọi nhánh trong biên ý nghĩa — [Bouthillier et al. 2021](https://arxiv.org/abs/2103.03098)
- Nhiều lượt, kiểm ý nghĩa, phân tích power; không chọn top-N lượt — [Henderson et al. 2018](https://arxiv.org/abs/1709.06560)
- KTC bootstrap phân tầng theo lượt, IQM, xác suất cải thiện — [Agarwal et al. 2021](https://arxiv.org/abs/2108.13264)
- LMEM với hạt là hiệu ứng ngẫu nhiên, phân tích thành phần phương sai — [Hagmann et al. 2023](https://arxiv.org/abs/2302.04054)
- TOST, bốn kết cục — [Lakens 2017](https://doi.org/10.1177/1948550617697177); ROPE — [Benavoli et al. 2017](https://jmlr.org/papers/v18/16-305.html)
- Báo ngân sách thử nghiệm — [Dodge et al. 2019](https://aclanthology.org/D19-1224/)
- McNemar cho dữ liệu nhị phân ghép cặp; hiệu chỉnh đa so sánh — [Dror et al. 2018](https://aclanthology.org/P18-1128/)

### Inferences

**Checklist (a): trình ck500 hiện tại** [suy, áp các nguồn trên vào số [đo]]
1. Nêu estimand ở câu đầu phần kết quả: "hiệu ứng của công thức GRPO + SPICE so với S1, lấy trung bình qua lượt train".
2. Bảng từng lượt: ck500/101 +1,55 [+0,80; +2,33]; A/A +0,63 [−0,11; +1,38]; ck500/202 +0,31 (ns). Ghi rằng KTC này chỉ bao nhiễu thước.
3. Số gộp: trung bình nghịch đảo phương sai ≈ +0,88 và hiệu ứng ngẫu nhiên ≈ +0,85, τ ≈ 0,49; KTC có và không có nhiễu lượt; dấu 3/3 dương. Tính lại từ tệp thô trước khi đưa vào bài.
4. Một câu về MDE 2,11 (đã gồm σ hạt 0,46) và một câu Type M giải thích vì sao không dùng +1,55 làm độ lớn hiệu ứng.
5. Nhánh so sánh mạnh nhất: SFT tiếp (ck500 − SFT tiếp +0,49, p = 0,11 [đo]). Viết thẳng là chưa phân biệt được RL với SFT tiếp về exec, kèm phép tính số lượt cần (~13).
6. Lưới 22 nhánh: bảng "nhóm dẫn đầu", TOST/ROPE với Δ khai rõ và lý do, phân tích thành phần phương sai; sửa mọi câu "thua ck500 có ý nghĩa" thành so với công thức tham chiếu hoặc ghi rõ là so điểm lưu. Dẫn A/A −0,92* làm bằng chứng vì sao.
7. Cơ chế: tách phần lặp lại qua lượt (sửa loại thao tác, có cả ở SFT tiếp) khỏi phần một lượt ("+41 phần tử"); chạy phân rã cho mọi nhánh (việc 3, mục 5).
8. Dụng cụ: 3/3 bộ chấm cùng hướng, nói rõ đó là độ bền đo lường, không phải lặp lại; ghi UI-Venus cùng họ Qwen.
9. Tác dụng phụ: bước không chạm, scroll 83,97 → 77,75 [đo], và việc mọi nhánh train thêm đều kém S1 ở bước không chạm, kể cả SFT tiếp (HUONG_DA_THU §2h). Khai cạnh số chính, không đẩy xuống phụ lục.
10. ACU: +4,58 [+3,17; +6,05] [đo], nhưng chỉ một hạt so S1/101. Chạy việc 6 trước khi dùng ACU làm luận điểm chính.
11. Ngân sách: số hướng, số biến thể đã thử, ngày có số test của ck500 (trước lưới) theo kiểu Dodge et al.
12. Đa so sánh: Holm hoặc BH cho từng họ phép so (đã có cho họ so với A/A trong report/334); không trích p chưa hiệu chỉnh như kết luận.

**Mẫu lập luận (a)** [suy]
1. Câu hỏi: train thêm từ S1 bằng RL với thưởng SPICE có làm câu hướng dẫn dễ thực thi hơn không?
2. Bằng chứng trực tiếp: ba lượt cùng dương; ước lượng gộp ~+0,85; một lượt có ý nghĩa riêng; KTC gộp có nhiễu lượt chứa 0.
3. Đối chứng: SFT tiếp trên cùng câu nhắc cho mức tương tự ⇒ phần chắc chắn là "train thêm có trọng tâm trên 1.000 câu nhắc giúp ~+1"; phần riêng của RL chưa xác lập.
4. Phạm vi: 22 biến thể thuật toán/thưởng nằm trong dải không rộng hơn nhiễu lượt ⇒ SPICE thuộc nhóm dẫn đầu, không là duy nhất.
5. Cơ chế: phần lặp lại là sửa loại thao tác; đổi đúng phần tử là giả thuyết thăm dò.
6. Độ bền: hướng giữ qua ba bộ chấm; tác dụng phụ ở bước cuộn được khai.
7. Kết luận hẹp: "consistent in direction, about +0.85 in pooled size, not established as superior to continued SFT or to other RL variants".

**Checklist (b): phương pháp mới có thể cho thêm ~+1** [suy]
1. Trước khi chạy test, ghi ra (nội bộ, không cần đưa khung "đăng ký trước" vào luận văn): estimand; nhánh so sánh chính (công thức ck500, tính bằng trung bình ck500/101 và A/A, cùng SFT tiếp); độ đo tiêu đề exec; Δ; quy tắc quyết định.
2. Power trước khi tiêu GPU: với σ lượt ≈ 0,46 và +1 điểm, một lượt có power ≈ 25–30% [suy]; muốn ~80% cần ≈ 4 cặp lượt. Nếu chỉ đủ tiền 1–2 lượt thì xác định trước rằng kết quả sẽ được báo là "suggestive".
3. Tối thiểu hai lượt độc lập (đổi hạt RL, giữ S1/101) trước khi viết bất kỳ câu so sánh nào. Một lượt chỉ để chọn có chạy lượt hai hay không, và tuyệt đối không dùng số val để trích.
4. Quy tắc "được viết là cải thiện": (i) KTC gộp có nhiễu lượt loại 0, **và** (ii) dấu dương ở mọi lượt, **và** (iii) dương dưới ít nhất hai bộ chấm, trong đó một bộ ngoài họ Qwen, **và** (iv) không làm bước không chạm tệ hơn có ý nghĩa so với công thức tham chiếu. Thiếu (i) mà đủ (ii)–(iv) thì viết "consistent but not established". Thiếu (ii) thì viết "not replicated".
5. So với **công thức** tham chiếu (≈ 60,20 trên hạt 101) chứ không so với riêng ck500/101 = 60,65, vì lượt đó nằm ở đầu trên của phân phối. Đồng thời so với S1 và SFT tiếp.
6. Chấm trên cả tập kiểm chính và ACU; báo cả hai, không chọn tập đẹp hơn.
7. Cơ chế dự đoán trước: ghi trước phần nào sẽ tăng (loại thao tác, phần tử, scroll) rồi kiểm; cơ chế đúng dự đoán là bằng chứng hỗ trợ mạnh hơn cơ chế tìm ra sau.
8. Kiểm tương đương cho bước không chạm và độ đo văn bản (Δ khai rõ), để viết được "không làm tệ hơn" chứ không chỉ "không thấy khác".
9. Ghi vào HUONG_DA_THU, report/320, report/334 cùng lúc theo luật dự án.

### Gaps
- Mọi số gộp, τ, power và Type M ở trên là [suy] từ số tóm tắt; cần tính lại từ `*_raw.jsonl` (bootstrap hai tầng hoặc LMEM) trước khi đưa vào bài.
- σ hạt 0,46 ước từ đúng một cặp S1 (bậc tự do 1), nên mọi phép tính power và SE có nhiễu lượt đều rất nhạy với con số này. Phải báo phân tích độ nhạy.
- Chưa rõ điểm lưu bước 500 được chọn theo kế hoạch hay theo val. Nếu theo val thì phải khai thêm một tầng chọn lựa (Dodge et al.).
