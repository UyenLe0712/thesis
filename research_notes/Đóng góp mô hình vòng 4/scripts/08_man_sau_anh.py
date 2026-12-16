# Tỉ lệ bước chạm có màn sau đổi >3%/10% điểm ảnh, mẫu 500 bước; 13/12/2026
import json,re,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')}
S={kh(r):r for r in rd('runs/score_s1_seed101_raw.jsonl')}
O={r['image']:' '.join(i['text'] for i in r['items']).lower() for r in rd('harness/dg1_cache/test_ac/ocr.jsonl')}
tk=lambda s:set(re.findall(r'[a-z0-9]{3,}',(s or '').lower()))
STOP=set('the click tap press select open screen button icon option from your top bottom left right corner middle center for with and app page view that this first second third item section tab bar search type side given below above'.split())
print('cham',len(C),flush=True)
sai=[k for k in C if not int(C[k].get('executable',0) or 0)]
loai=[k for k in sai if not int(C[k].get('action_ok',1) or 0)]
print('ck500 sai',len(sai),'sai loai',len(loai), 'khoa raw',list(C[sai[0]].keys()))
nx=lambda k:(k[0],k[1]+1)
print('co man sau: moi cham',sum(nx(k) in T for k in C),'| o buoc sai',sum(nx(k) in T for k in sai),flush=True)
import random
random.seed(0)
C={k:C[k] for k in random.sample(sorted(k for k in C if nx(k) in T),500)};sai=[k for k in sai if k in C]
def anh(k):
    try:return np.asarray(Image.open('harness/dg1_cache/test_ac/'+T[k]['image']).convert('L').resize((54,120)),float)
    except Exception:return None
need=sorted({x for k in C if nx(k) in T for x in(k,nx(k))})
with ThreadPoolExecutor(16) as p:I=dict(zip(need,p.map(anh,need)))
d={k:float(np.mean(np.abs(I[k]-I[nx(k)])>15)) for k in C if nx(k) in T and I[k] is not None and I[nx(k)] is not None}
for t,L in(('moi cham',list(C)),('ck500 sai',sai)):
    v=[d[k] for k in L if k in d];print(t,len(v),'doi>3%',round(100*np.mean([x>.03 for x in v]),1),'doi>10%',round(100*np.mean([x>.1 for x in v]),1))
