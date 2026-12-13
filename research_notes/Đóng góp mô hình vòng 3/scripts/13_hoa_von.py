# Điểm hoà vốn và mức cần để hơn ck500 2,1 điểm (94 bước ròng) cho từng ứng viên, bằng số đếm trên test; bộ chọn trên 9 câu val C1.
import json,re,collections,random
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
G={kh(r):r for r in rd('runs/score_ceiling_human_raw.jsonl')};C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')}
K=sorted(G);n=len(K);CAN=94
dung=sum(ex(C[k]) for k in K);sua=sum(ex(G[k]) and not ex(C[k]) for k in K)
print('A. Can toan bo: sua duoc',sua,'buoc, dang dung',dung)
for s in (.1,.15,.2,.3,.4):
    print(f'  sua {s:.0%} loi ({s*sua:.0f} buoc): hoa von khi pha <= {s*sua/dung:.1%} buoc dung; hon 2,1 diem khi pha <= {max(0,(s*sua-CAN)/dung):.1%}')
rep=lambda k,s:nm(s)!='' and nm(s) in [nm(x) for x in T[k]['history'][-3:]]
LK=[k for k in K if rep(k,C[k].get('sent'))];LS=[k for k in LK if not rep(k,G[k]['sent'])];LD=[k for k in LK if rep(k,G[k]['sent'])]
print('B. Chong chep: lap sai',len(LS),'ck',sum(ex(C[k]) for k in LS),'chuan',sum(ex(G[k]) for k in LS),'| lap dung',len(LD),'ck',sum(ex(C[k]) for k in LD),'chuan',sum(ex(G[k]) for k in LD))
a,b=sum(ex(G[k]) for k in LS),sum(ex(C[k]) for k in LS);c=sum(ex(C[k]) for k in LD)
print('  tran hoan hao +',a-b,'buoc =',round(100*(a-b)/n,2),'diem')
for q in (79/233,92/233,.5,.606,a/233):
  for mat in (0,.1,.2): print(f'  exec tren buoc lap sai {q:.0%}, mat {mat:.0%} buoc lap dung: rong {q*233-b-mat*c:+.0f} buoc = {100*(q*233-b-mat*c)/n:+.2f}')
print('  can dat exec',round((b+CAN)/233,3),'tren buoc lap sai de du 94 buoc khi khong pha gi')
# bộ chọn val
S=[{kh(r):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)]
V=sorted(S[0]);g0=sum(ex(S[0][k]) for k in V);orc=sum(any(ex(S[j][k]) for j in range(9)) for k in V)
print('C. [val] greedy',g0,'oracle 9',orc,'/',len(V))
random.seed(0)
# bộ kiểm có AUC a: điểm = N(d*nhãn,1); chọn câu điểm cao nhất trong 9, greedy cộng biên m
import math
from statistics import NormalDist as ND
for auc in (.6,.65,.7,.75,.8,.85,.9,.95):
    d=ND().inv_cdf(auc)*math.sqrt(2);best=None
    for m in (0,.5,1,1.5,2,3):
        t=0;R=300
        for _ in range(R):
            for k in V:
                # cùng chuỗi thì cùng điểm
                sc={}
                for j in range(9):
                    s=nm(S[j][k]['sent'])
                    if s not in sc: sc[s]=(random.gauss(d*ex(S[j][k]),1),ex(S[j][k]))
                s0=nm(S[0][k]['sent']);u={s:(v+(m if s==s0 else 0),e) for s,(v,e) in sc.items()}
                t+=max(u.values())[1]
        r=100*(t/R-g0)/len(V);best=max(best or (-99,0),(r,m))
    print(f'   bo kiem AUC {auc}: tot nhat {best[0]:+.1f} diem val voi bien {best[1]}')
