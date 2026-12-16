# Dư địa của "biết khi nào không chắc": tín hiệu đồng thuận giữa các nhánh có tách được câu đúng / sai của ck500 trên 4.463 bước chạm không.
# Đồng thuận giữa các NHÁNH chỉ là cận thay cho đồng thuận giữa các mẫu của một mô hình (chưa có mẫu trên test).
import json,re,sys,collections
import numpy as np
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/22_toan_bo_buoc.py',encoding='utf8').read().split("V={}")[0];exec(src)
TS=sorted(set(T)-set(N));c='ck500 (GRPO + SPICE)'
tk=lambda s:re.findall(r'[a-z0-9]+',(s or '').lower())
def f1(a,b):
    A,B=collections.Counter(tk(a)),collections.Counter(tk(b));x=sum((A&B).values());return 2*x/max(1,sum(A.values())+sum(B.values()))
D={n:{kh(r):r for r in rd('runs/'+TEST[n])} for n in NT if n not in('Base 3B','MIN-DESC')}
y=np.array([ex(D[c][k]) for k in TS]);gold={kh(r):ex(r) for r in rd('runs/score_ceiling_human_raw.jsonl')}
def auc(s,y=y):
    o=np.argsort(s,kind='mergesort');r=np.empty(len(s));ss=np.asarray(s)[o];i=0
    while i<len(ss):
        j=i
        while j<len(ss) and ss[j]==ss[i]: j+=1
        r[o[i:j]]=(i+j-1)/2+1;i=j
    p=y.sum();return (r[y==1].sum()-p*(p+1)/2)/(p*(len(y)-p))
ot=[n for n in D if n!=c]
def xy(n,k): return D[n][k].get('pred_xy')
def gan(k):
    a=xy(c,k);w,h=D[c][k].get('wh',(1080,2400));return np.mean([bool(a and xy(n,k)) and abs(a[0]-xy(n,k)[0])<=.14*w and abs(a[1]-xy(n,k)[1])<=.14*h for n in ot])
S={'đồng thuận câu (F1 từ TB với 21 nhánh)':[np.mean([f1(D[c][k].get('sent'),D[n][k].get('sent')) for n in ot]) for k in TS],
   'đồng thuận điểm trỏ (tỉ lệ nhánh trỏ cùng chỗ)':[gan(k) for k in TS],
   'câu ngắn hơn':[-len(tk(D[c][k].get('sent'))) for k in TS],'bước sớm hơn':[-k[1] for k in TS]}
print('exec ck500',round(100*y.mean(),2),'n',len(y))
for n,s in S.items():
    s=np.array(s,float);o=np.argsort(-s,kind='mergesort');q=np.cumsum(y[o])/np.arange(1,len(y)+1)
    g=np.array([gold[k] for k in TS]);print(f"{n:48s} AUC {auc(s):.3f} | trong bước câu chuẩn trúng AUC {auc(s[g==1],y[g==1]):.3f} | exec khi giữ 90/80/70/50% bước: "+' / '.join(f"{100*q[int(p*len(y))-1]:.1f}" for p in(.9,.8,.7,.5)),'| AURC',round(100*(1-q).mean(),2))
o=np.argsort(-y,kind='mergesort');q=np.cumsum(y[o])/np.arange(1,len(y)+1);print('hoàn hảo AURC',round(100*(1-q).mean(),2),'ngẫu nhiên',round(100*(1-y.mean()),2))
