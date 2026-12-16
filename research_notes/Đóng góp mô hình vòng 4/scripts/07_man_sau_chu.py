# Màn sau có bằng chứng chữ nghiêng về câu chuẩn không (bước ck500 sai); 13/12/2026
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
# bang chung chu: tu rieng cua cau chuan / cua cau ck500 co trong man sau
def bc(L):
    n=g=p=0
    for k in L:
        if nx(k) not in T: continue
        G=tk(T[k]['gold_instruction'])-STOP;P=tk(C[k].get('sent'))-STOP
        o=tk(O.get(T[nx(k)]['image'],''));a,b=G-P,P-G
        if not a and not b: continue
        n+=1;x=len(a&o)/max(1,len(a));y=len(b&o)/max(1,len(b))
        g+=x>y;p+=y>x
    return n,g,p
print('ck500 sai, hai cau khac tu noi dung: n, man sau nghieng ve cau chuan, nghieng ve ck500',bc(sai))
dung=[k for k in C if k not in set(sai)]
print('doi chieu o buoc ck500 DUNG',bc(dung))

import random
random.seed(0)
# doi chung: thay man sau bang man SAU cua mot buoc khac cung app khong co => dung man hien tai
def bc2(L,f):
    n=g=p=0
    for k in L:
        if nx(k) not in T: continue
        G=tk(T[k]['gold_instruction'])-STOP;P=tk(C[k].get('sent'))-STOP
        o=tk(O.get(T[f(k)]['image'],''));a,b=G-P,P-G
        if not a and not b: continue
        n+=1;x=len(a&o)/max(1,len(a));y=len(b&o)/max(1,len(b));g+=x>y;p+=y>x
    return n,g,p
print('cung phep do nhung tren man HIEN TAI (buoc sai)',bc2(sai,lambda k:k))
# cau ck500 sai la cau chuan cua buoc KE TIEP / TRUOC
def f1(a,b):
    import collections
    w=lambda s:collections.Counter(re.findall(r'[a-z0-9]+',(s or '').lower()));A,B=w(a),w(b);return 2*sum((A&B).values())/max(1,sum(A.values())+sum(B.values()))
for t,d in(('truoc',-1),('sau',1)):
    print('ck500 sai, viet cau chuan buoc',t,sum((k[0],k[1]+d) in T and f1(C[k].get('sent'),T[(k[0],k[1]+d)]['gold_instruction'])>=.75 and f1(C[k].get('sent'),T[k]['gold_instruction'])<.75 for k in sai))
