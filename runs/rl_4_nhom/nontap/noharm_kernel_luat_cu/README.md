# KHÔNG dùng số trong thư mục này

`noharm_*.json` do kernel `trangphuongngoc/nt-4nhom-t2-a`, `-b` (30/12/2026) in ra bằng bản `score_run.py`/`metric_exec.py` cũ trên dataset
của trang2, chưa bật `strict_back`: câu "go back" bị tính là chạm ở cả câu chuẩn lẫn câu mô hình. Dưới luật cũ S1 ra 88,46 thay vì 85,97, ck500 ra 87,21
thay vì 84,29. Câu sinh ra (`../pred_*_test_nontap.jsonl`) không bị ảnh hưởng. Số đúng: `harness/rl_4_nhom.py` tính lại với `strict_back=True`.
