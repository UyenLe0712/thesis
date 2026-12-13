# Hai người khác nhau làm CÙNG mục tiêu, gặp CÙNG màn (ảnh gần như y hệt): họ có chọn cùng thao tác / cùng chỗ chạm không?
import json,re,collections,itertools,os,random
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
R='harness/dg1_cache/'
E=collections.defaultdict(dict);n=0
for sp in('train_ac/train.jsonl','test_ac/test.jsonl'):
    for r in rd(R+sp):
        r['p']=R+sp.split('/')[0]+'/'+r['image'];E[(sp[:4],int(r['episode_id']))][int(r['step_id'])]=r
gg=collections.defaultdict(list)
for e,d in E.items(): gg[nm(next(iter(d.values()))['goal'])].append(e)
lap={g:v for g,v in gg.items() if 1<len(v)<=12}
can=[(e,t) for v in lap.values() for e in v for t in E[e]]
def im(x):
    try: return x,np.asarray(Image.open(E[x[0]][x[1]]['p']).convert('L').resize((64,128)),float)[6:]
    except Exception: return x,None
with ThreadPoolExecutor(12) as p: I=dict(p.map(im,can))
print('goal',len(lap),'anh',sum(v is not None for v in I.values()),'/',len(can))
def xy(r): a=r['action'];return (a['x'],a['y']) if 'x' in a else None
out=[]
for g,v in lap.items():
    for a,b in itertools.combinations(v,2):
        for t in E[a]:
            if I[(a,t)] is None: continue
            best=None
            for u in E[b]:
                if I[(b,u)] is None: continue
                d=float((np.abs(I[(a,t)]-I[(b,u)])>12).mean())
                if best is None or (d,abs(t-u))<best[:2]: best=(d,abs(t-u),u)
            if best: out.append((g,a,t,b,best[2],best[0]))
json.dump([[str(x) for x in o] for o in out],open('/tmp/claude-1000/s/904099754939/scratchpad/cap.json','w'))
W=lambda r:(r.get('w') or 1080,r.get('h') or 2400)
def dem(th,loc=None):
    c=collections.Counter();G=set()
    for g,a,t,b,u,d in out:
        if d>th: continue
        r,s=E[a][t],E[b][u]
        if r['action']['action_type'] not in('click','long_press') or not xy(r): continue
        if loc and not loc(r,s): continue
        c['cap']+=1;G.add(g)
        if s['action']['action_type'] not in('click','long_press') or not xy(s): c['khac loai']+=1;continue
        w,h=W(r);x,y=xy(r),xy(s)
        same=abs(x[0]-y[0])<=.14*w and abs(x[1]-y[1])<=.14*h;c['trong 14%']+=same
        c['rat gan 5%']+=abs(x[0]-y[0])<=.05*w and abs(x[1]-y[1])<=.05*h
        c['cau trung']+=nm(r['target_instruction' if 'target_instruction' in r else 'gold_instruction'])==nm(s['target_instruction' if 'target_instruction' in s else 'gold_instruction'])
    n=c['cap'];return n,len(G),{k:round(v/n,3) for k,v in c.items()} if n else None
for th in(.01,.03,.06,.1): print('nguong anh',th,dem(th))
print('cung so buoc (t=u), anh<=.03',(lambda o:o)(dem(.03,lambda r,s:int(r['step_id'])==int(s['step_id']))))
print('khong phai buoc dau, anh<=.03',dem(.03,lambda r,s:int(r['step_id'])>0))
print('mot anh khac het (moc ngau nhien)');rk=random.Random(0)
