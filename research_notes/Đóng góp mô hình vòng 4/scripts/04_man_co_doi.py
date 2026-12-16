# Ở bước mất điểm vì câu lịch sử cuối sai: màn t-1 và t có khác nhau thấy được không; và trần nếu câu cuối / cả ba câu được ghi lại đúng.
import sys,io,contextlib,json
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
src=open('research_notes/Đóng góp mô hình vòng 4/scripts/01_phan_ra_lich_su.py',encoding='utf8').read()
dau,than=src.split("for nh in CU:",1)
exec(dau)
def anh(k):
    try: return np.asarray(Image.open('harness/dg1_cache/test_ac/'+T[k]['image']).convert('L').resize((54,120)),float)
    except Exception: return None
K=sorted(T)
with ThreadPoolExecutor(8) as p: I=dict(zip(K,p.map(anh,K)))
def khac(k):
    a,b=I.get((k[0],k[1]-1)),I.get(k)
    return None if a is None or b is None else float(np.mean(np.abs(a-b)>15))
ep=sorted({k[0] for k in T});ix={e:i for i,e in enumerate(ep)};w=np.array([ix[k[0]] for k in K]);B=np.random.default_rng(0).multinomial(len(ep),np.ones(len(ep))/len(ep),size=4000);m=np.bincount(w,minlength=len(ep))
def ktc(d): d=np.array(d,float);q=100*(B@np.bincount(w,weights=d,minlength=len(ep)))/(B@m);return f"{100*d.mean():+.2f} [{np.percentile(q,2.5):+.2f}; {np.percentile(q,97.5):+.2f}]"
body=than.split("    print(f'== {nh}")[0]
for nh in CU:
    ns=dict(globals());ns['nh']=nh
    exec("if 1:"+body,ns);g,s,dung,P=ns['g'],ns['s'],ns['dung'],ns['P']
    sai=[k for k in K if k[1]>0 and dung((k[0],k[1]-1)) is False];mat=[k for k in sai if g[k]>s[k]]
    for t,L in(('mọi cặp màn liền nhau',[k for k in K if khac(k) is not None]),('câu cuối sai',sai),('câu cuối sai và mất điểm',mat)):
        v=[khac(k) for k in L];v=[x for x in v if x is not None];print(nh,t,'n',len(v),'| khác > 3% điểm ảnh',round(100*np.mean([x>.03 for x in v]),1),'| > 10%',round(100*np.mean([x>.10 for x in v]),1),'| trung vị',round(float(np.median(v)),3))
    hs=set(sai);sb={k for k in K if any(dung((k[0],k[1]-i)) is False for i in(1,2,3) if k[1]-i>=0)}
    print(nh,'tự sinh, toàn bộ bước',round(100*np.mean([s[k] for k in K]),2),'| nếu câu cuối luôn đúng',ktc([(g[k]-s[k]) if k in hs else 0 for k in K]),'| nếu mọi câu sai trong ba câu cuối được ghi lại đúng',ktc([(g[k]-s[k]) if k in sb else 0 for k in K]))
    for a in(.5,.6,.7): print('   ghi lại đúng',a,'số câu đang sai, không làm hỏng câu đúng: kỳ vọng',round(a*100*np.mean([(g[k]-s[k]) if k in sb else 0 for k in K]),2))
