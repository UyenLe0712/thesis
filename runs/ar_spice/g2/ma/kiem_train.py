# -*- coding: utf-8 -*-
"""Kiểm log train và điểm lưu: python -B kiem_train.py REPO P1 [P2...]"""
import sys,re,ast,json,glob,hashlib,math,statistics as st,os
from safetensors import safe_open
import torch
R,*PS=sys.argv[1:]; G=f"{R}/runs/ar_spice/g1/ar-spice-g1-t2-1"
md=lambda p:hashlib.md5(open(p,"rb").read()).hexdigest()
for P in PS:
  assert md(f"{P}/ar_grpo.py")=="d4aa9a323169160a41f4dea3ed7e65a2"; print(P,"ar_grpo.py khớp md5 G1")
  for t in ("ar_ar_101","ar_matchpb_101"):
    o=f"{P}/{t}"; L=open(f"{o}/train.log",encoding="utf-8",errors="ignore").read().splitlines(); D=[]; hong=0
    for l in L:
        if l.startswith("{'loss'"):
            try: D.append({k:float(v) for k,v in ast.literal_eval(l).items()})
            except Exception: hong+=1
    inf=[(i+1,k) for i,d in enumerate(D) for k,v in d.items() if not math.isfinite(v)]
    kl=[d["kl"] for d in D if "kl" in d]; g=[d["grad_norm"] for d in D if "grad_norm" in d]; r=[d["reward"] for d in D if "reward" in d]
    print(f"\n== {t}: {len(D)} dòng log, không đọc được {hong}, giá trị không hữu hạn {len(inf)} {inf[:6]}")
    print(f"   KL cuối {kl[-1]:.4f} · TB20 {st.mean(kl[-20:]):.4f} · max {max(kl):.4f} (bước {kl.index(max(kl))+1}); grad TB {st.mean(g):.3f} max {max(g):.3f}; thưởng 50 đầu {st.mean(r[:50]):.3f} 50 cuối {st.mean(r[-50:]):.3f}")
    for k in ("[tiếp từ]","[nạp default]","[LoRA mới]","[câu nhắc]","[trọng số]","[chặn NaN]"):
        y=[l for l in L if l.startswith(k)]
        if y: print("  ",len(y),"×",y[-1][:200])
    print("   Traceback/OOM/STOP:",sum(any(w in l for w in("Traceback","OutOfMemory","STOP")) for l in L))
    m=json.load(open(f"{o}/ar_manifest.json")); m0=json.load(open(f"{G}/ar_match_101/ar_manifest.json"))
    print("   manifest khác MATCH G1:",{k:(m0.get(k),m.get(k)) for k in set(m)|set(m0) if m.get(k)!=m0.get(k)})
    print("   prompt_keys giống G1:",md(f"{o}/prompt_keys.json")==md(f"{G}/ar_match_101/prompt_keys.json"))
    for c in sorted(glob.glob(f"{o}/checkpoint-*"),key=lambda x:int(x.rsplit("-",1)[1])):
        bad=0;n=0;s=0
        for f in glob.glob(f"{c}/**/adapter_model.safetensors",recursive=True):
            with safe_open(f,"pt") as z:
                for k in z.keys():
                    x=z.get_tensor(k); n+=1; bad+=int(not torch.isfinite(x).all()); s+=float((x.float()**2).sum()) if "lora_B" in k and f.count("/ref/")==0 else 0
        ts=json.load(open(f"{c}/trainer_state.json")); a0=f"{G}/{'ar_match_101'}/{os.path.basename(c)}/training_args.bin"
        print(f"   {os.path.basename(c)}: global_step {ts['global_step']}, {n} tensor, hỏng {bad}, |B| {s**.5:.4f}, tệp {sorted(os.listdir(c)).__len__()}")
