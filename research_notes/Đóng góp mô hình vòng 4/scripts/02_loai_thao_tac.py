# Dư địa ở LOẠI thao tác trên cả 6.958 bước: ma trận nhầm, bỏ phiếu loại qua các nhánh, và luật định tuyến S1/ck500.
import json,re,sys,collections
import numpy as np
sys.path.insert(0,'harness');import metric_exec as M
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/22_toan_bo_buoc.py',encoding='utf8').read().split("V={}")[0];exec(src)
ca=lambda s:M.canon_action(s,strict_back=True) if (s or '').strip() else 'RONG'
TS=set(T)-set(N);G={k:ca(T[k]['gold_instruction']) for k in T};V={};C={}
for n,p in NT.items():
    tp={kh(r):r for r in rd('runs/'+TEST[n])};pr={kh(r):(r.get('pred') or '').strip() for r in rd(p)}
    C[n]={k:(tp[k].get('sent') or '') if k in TS else pr[k] for k in T};V[n]={k:ex(tp[k]) if k in TS else int(ca(pr[k])==G[k]) for k in T}
A=list(C);loai={n:{k:ca(C[n][k]) for k in T} for n in A}
tot=lambda f,K=None:100*np.mean([f(k) for k in (K or T)])
print('loại vàng theo từ khoá ở bước chạm:',collections.Counter(G[k] for k in TS).most_common(6));print('ở bước không chạm:',collections.Counter(G[k] for k in N).most_common(8))
for n in('S1/101','SFT tiếp (= SFT-cont)','ck500 (GRPO + SPICE)','SA-SPICE-v3 ck400'):
    print(f"{n:26s} đúng loại: tất cả {tot(lambda k:loai[n][k]==G[k]):.2f} chạm {tot(lambda k:loai[n][k]==G[k],TS):.2f} không chạm {tot(lambda k:loai[n][k]==G[k],N):.2f}",collections.Counter((G[k],loai[n][k]) for k in T if loai[n][k]!=G[k]).most_common(8))
H=[n for n in A if n not in('Base 3B','MIN-DESC')]
bp={k:collections.Counter(loai[n][k] for n in H).most_common(1)[0][0] for k in T}
print(f'bỏ phiếu loại qua {len(H)} nhánh: tất cả {tot(lambda k:bp[k]==G[k]):.2f} chạm {tot(lambda k:bp[k]==G[k],TS):.2f} không chạm {tot(lambda k:bp[k]==G[k],N):.2f}; có ít nhất một nhánh đúng loại {tot(lambda k:any(loai[n][k]==G[k] for n in H)):.2f}')
s,c='S1/101','ck500 (GRPO + SPICE)'
def ktc(v,b):
    ep=sorted({k[0] for k in T});ix={e:i for i,e in enumerate(ep)};K=sorted(T);w=np.array([ix[k[0]] for k in K]);d=np.array([v[k]-V[b][k] for k in K]);rg=np.random.default_rng(0);B=rg.multinomial(len(ep),np.ones(len(ep))/len(ep),size=4000);m=np.bincount(w,minlength=len(ep));q=100*(B@np.bincount(w,weights=d,minlength=len(ep)))/(B@m);return f"{100*d.mean():+.2f} [{np.percentile(q,2.5):+.2f}; {np.percentile(q,97.5):+.2f}]"
R={'S1 nói cuộn thì lấy S1, còn lại ck500':{k:V[s][k] if loai[s][k]=='scroll' else V[c][k] for k in T},
   'S1 nói không phải chạm thì lấy S1':{k:V[s][k] if loai[s][k]!='tap' else V[c][k] for k in T},
   'hoàn hảo: bước không chạm lấy S1, chạm lấy ck500':{k:V[c][k] if k in TS else V[s][k] for k in T}}
for n,v in R.items(): print(f"{n:52s} tất cả {tot(lambda k:v[k]):.2f} chạm {tot(lambda k:v[k],TS):.2f} không chạm {tot(lambda k:v[k],N):.2f} −S1 {ktc(v,s)} −ck500 {ktc(v,c)}")
