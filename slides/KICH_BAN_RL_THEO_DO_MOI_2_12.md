# Kịch bản: các thuật toán RL đã tìm hiểu, xếp theo độ mới (2/12/2026)

Đi kèm `slides/THUAT_TOAN_RL_THEO_DO_MOI_2_12.pptx`. Sinh tự động từ `slides/build/build_rl_theo_do_moi.js`; sửa lời ở script, không sửa tay file này.

## Slide 1: 12 thuật toán RL, mới nhất xếp trước
- Cả 12 thuật toán đều đã train và có số trên tập kiểm.
- Hàng GRPO tô màu vì là thuật toán đề tài chọn.
- Tháng năm là lúc công bố bản đầu tiên, nên có thể sớm hơn năm hội nghị. Ghi arXiv là chưa thấy bản đăng hội nghị.

## Slide 2: Vòng học chung và các ký hiệu dùng ở những slide sau
- Vì đi từ mới tới cũ, các slide đầu nhắc tới GRPO trước khi tới slide GRPO. Chỉ cần nhớ: GRPO lấy điểm câu trừ trung bình nhóm, rồi chia độ lệch chuẩn nhóm.
- Hai màn hình A và B là số ví dụ, dùng lại ở mọi hình cột để so các thuật toán với nhau.
- Các thuật toán chỉ đổi phép cắt (SAPO, GSPO, CISPO) cần μ từ 2 trở lên mới khác GRPO.

## Slide 3: 1. SAPO (Soft Adaptive Policy Optimization)
- σ là hàm sigmoid. Trọng số 4p(1 − p) đạt 1 khi ρ = 1 rồi giảm dần hai phía.
- Trục đứng của hình là hệ số cổng w. Gradient của token là w·ρ·A·∇log π, với GRPO thì w chỉ là 1 hoặc 0.
- Nhánh so sánh đúng là GRPO μ = 2. Trong thư viện TRL, SAPO gộp mất mát theo câu, giống lượt GRPO μ = 2.
- Trong đề tài (đã chạy, có số test): μ = 2, 1.000 lần cập nhật, τ = 1,0 (A > 0) và 1,05 (A < 0).

## Slide 4: 2. GSPO (Group Sequence Policy Optimization)
- Hai lý do gốc của GSPO là MoE và câu dài. Mô hình ở đây là 3B dày đặc, câu khoảng 10 token, nên cả hai gần như không có.
- Nhánh so sánh đúng là GRPO μ = 2.
- Trong đề tài (đã chạy, có số test): μ = 2, 1.000 lần cập nhật, khoảng cắt đúng bài gốc.

## Slide 5: 3. CISPO (Clipped IS-weight Policy Optimization)
- "IS" là importance sampling: ρ dùng để sửa lệch giữa mô hình sinh câu và mô hình đang học.
- Bài gốc không đặt cận dưới. Trần 5 lấy theo một bài sau đó (ScaleRL, arXiv 2510.13786).
- Cận không chạm tới, nên lượt này thực chất là gradient chính sách có sửa lệch, không có phép cắt.
- Trong đề tài (đã chạy, có số test): μ = 2, 1.000 lần cập nhật, trần 5. Trong lúc train chưa token nào chạm trần, nên phép chặn không kích hoạt.

## Slide 6: 4. Dr.GRPO (GRPO Done Right)
- Nhìn hình: màn hình B chỉ bị đẩy 0,10 trong khi màn hình A tới 0,40, đúng tỉ lệ chênh lệch thật.
- Giữ KL để mọi lượt trong lưới cùng điều kiện.
- Trong đề tài (đã chạy, có số test): 500 lần cập nhật, vẫn giữ phạt KL 0,04 (bài gốc không dùng).

## Slide 7: 5. DAPO (Decoupled Clip and Dynamic Sampling)
- Bài gốc thêm dần từng kỹ thuật trên AIME 2024, lấy mẫu động cho mức tăng lớn nhất (42 lên 50).
- Giá phải trả là sinh thêm câu để bù nhóm bị bỏ.
- Trong đề tài (đã chạy, có số test): 500 lần cập nhật, giữ phạt KL 0,04 (bài gốc bỏ). 27,3% số nhóm bị loại vì hoà điểm.

## Slide 8: 6. REINFORCE++
- Lô thường của lưới chỉ 16 câu, khi đó "cả lô" gần trùng "từng nhóm", nên phải tăng lên 64.
- Lô 128 từng hết RAM, mã đã sửa nhưng chưa chạy lại.
- So với các lượt khác, lượt này vừa đổi thuật toán vừa đổi cỡ lô.
- Trong đề tài (đã chạy, có số test): lô 64 câu (8 màn hình × 8 câu), 125 lần cập nhật. Đây là bản xấp xỉ vì lô nhỏ hơn bài gốc nhiều.

## Slide 9: 7. RLOO (REINFORCE Leave-One-Out)
- Bài gốc lập luận rằng với LLM đã qua SFT, REINFORCE kèm mốc này là đủ, không cần PPO.
- Trong đề tài (đã chạy, có số test): 8 câu mỗi màn hình, 500 lần cập nhật, giống GRPO trừ cách tính lợi thế.

## Slide 10: 8. DPO trực tuyến (Online DPO)
- Bài gốc của Guo dùng một LLM chấm cặp câu trong lúc train. Ở đây điểm SPICE thay vai trò đó.
- Hình chỉ cho biết câu nào vào cặp, không phải độ lớn gradient.
- Trong đề tài (đã chạy, có số test): β = 0,1, 500 lần cập nhật. Nhóm 8 câu cùng điểm thì bỏ vì không có cặp.

## Slide 11: 9. GRPO (Group Relative Policy Optimization)
- Nhìn hình: màn hình B chỉ chênh 0,2 điểm giữa câu tốt nhất và kém nhất, nhưng sau khi chia độ lệch chuẩn thì bị đẩy gần ngang màn hình A. Nhiều thuật toán 2025 nhắm vào chỗ này.
- Trong đề tài (đã chạy, có số test): xuất phát từ S1, thưởng SPICE, 1.000 màn hình × 8 câu, 500 lần cập nhật, β = 0,04.

## Slide 12: 10. PPO + GAE (Proximal Policy Optimization)
- PPO là thuật toán của InstructGPT.
- Critic ở đây là MLP hai tầng trên trạng thái ẩn, không phải một mô hình riêng đủ cỡ, phải khai.
- Mỗi lô câu được cập nhật hai lần, nên cần 1.000 lần cập nhật để đi hết 1.000 màn hình.
- Trong đề tài (đã chạy, có số test): hai lượt λ = 1 và λ = 0,95, μ = 2, 1.000 lần cập nhật. Critic là một đầu nhỏ gắn trên mô hình.

## Slide 13: 11. SCST (Self-Critical Sequence Training)
- Khi viết phải ghi "mốc câu tham lam kiểu SCST trong khung GRPO", vì bài gốc không có phạt KL và không lấy 8 mẫu.
- Bài gốc tối ưu CIDEr trên COCO.
- Trong đề tài (đã chạy, có số test): 8 câu lấy mẫu cộng 1 câu tham lam, giữ phạt KL, 500 lần cập nhật.

## Slide 14: 12. REINFORCE
- Nhìn hình: khi mốc chung thấp hơn điểm của màn hình B, gần như mọi câu của B đều được khen.
- Bản không mốc (A = r) đã có mã, chưa train.
- Trong đề tài (đã chạy, có số test): 8 câu mỗi màn hình, mốc trung bình trượt, giữ phạt KL, 500 lần cập nhật.
