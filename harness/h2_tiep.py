# -*- coding: utf-8 -*-
"""Bọc h2_ghi_lai.py: mẫu cho loss không hữu hạn (tràn fp16) đóng góp gradient 0 thay vì làm dừng cả lượt huấn luyện.

Lượt h2a-mot (14/12) dừng ở bước 333 vì một mẫu như vậy. Cách xử lý ở đây giống va_loss_vo_han trong h2a_man.py để hai nhánh cùng
công thức: in "[bỏ mẫu]", mọi mẫu khác giữ nguyên, quá 20 mẫu trên một GPU thì dừng. Không sửa h2_ghi_lai.py.
H2_THU_VO_HAN=1 coi mọi mẫu của bước đầu trên GPU 1 là vô hạn, để thử đúng nhánh mã này.

  python h2_tiep.py train ... --resume <điểm lưu>        (tham số như h2_ghi_lai.py)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_ghi_lai as H  # noqa: E402

CU = '''            if not torch.isfinite(l):
                raise SystemExit(f"⛔ loss không hữu hạn ở bước {step}")
'''
MOI = '''            if not torch.isfinite(l) or (os.environ.get("H2_THU_VO_HAN") == "1" and rank == 1 and step == b0):
                bo = globals().setdefault("BO_MAU", [])
                r_ = rows[order[(step * moi + rank * a.moi_gpu + j) % len(rows)]]
                bo.append((step, r_["episode_id"], r_["step_id"]))
                print(f"⚠️ [bỏ mẫu] bước {step} · rank {rank} · ep{r_['episode_id']} s{r_['step_id']} · loss {l.item()} · đã bỏ {len(bo)}", flush=True)
                if len(bo) > 20:
                    raise SystemExit("⛔ quá 20 mẫu có loss không hữu hạn")
                for p in params:
                    if p.grad is None:
                        p.grad = torch.zeros_like(p)
                del l
                continue
'''
if __name__ == "__main__":
    ma = open(H.__file__, encoding="utf-8").read()
    assert ma.count(CU) == 1, "⛔ h2_ghi_lai.py đã đổi, không vá được"
    exec(compile(ma.replace(CU, MOI), H.__file__, "exec"), H.__dict__)
    print("[vá] mẫu có loss không hữu hạn thì bỏ qua, không dừng lượt", flush=True)
    H.main()
