# Màn bước trước có phân biệt được lặp ĐÚNG với lặp SAI không? Sai khác ảnh t-1 và t (thu nhỏ xám 64x128), AUC. Bước chạm test.
import json,re,os
from PIL import Image
import numpy as np
from concurrent.futures import ThreadPoolExecutor
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
G={kh(r):r for r in rd('runs/score_ceiling_human_raw.jsonl')};C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')};B7={kh(r):r for r in rd('runs/qwen7b/test_25_10/score_qwen7b_test_raw.jsonl')}
rep=lambda k,s:nm(s)!='' and nm(s) in [nm(x) for x in T[k]['history'][-3:]]
ks=[k for k in sorted(G) if rep(k,C[k].get('sent')) and (k[0],k[1]-1) in T]
def im(k): return np.asarray(Image.open('harness/dg1_cache/test_ac/'+T[k]['image']).convert('L').resize((64,128)),float)[6:]
def d(k):
    a,b=im(k),im((k[0],k[1]-1)); return float((np.abs(a-b)>12).mean())
with ThreadPoolExecutor(8) as p: X=dict(zip(ks,p.map(d,ks)))
y={k:rep(k,G[k]['sent']) for k in ks}
pos=[X[k] for k in ks if not y[k]];neg=[X[k] for k in ks if y[k]]
auc=np.mean([(a>b)+.5*(a==b) for a in pos for b in neg]);print('lap sai',len(pos),'lap dung',len(neg),'AUC(man doi => lap sai)',round(auc,3))
print('trung vi',np.median(pos),np.median(neg))
for th in (.02,.05,.1,.2,.3,.5):
    f=[k for k in ks if X[k]>th];b=sum(ex(C[k]) for k in f)
    print(th,'co gan',len(f),'lap sai trong do',sum(not y[k] for k in f),'ck500 exec',b,'chuan',sum(ex(G[k]) for k in f),'7B',sum(ex(B7[k]) for k in f))
