# Nếu cấm chép câu cũ thì họ S1 viết được gì? Ước bằng (a) 8 mẫu val C1, (b) câu không lặp phổ biến nhất của các nhánh họ S1 trên test. Kèm tương quan lặp sai ~ exec.
import json,re,collections,math
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
src=open('harness/bang_tong_hop.py',encoding='utf8').read()
TEST=re.findall(r'^\s+\("([^"]+)",\s*"([^"]+_raw\.jsonl)",\s*"(chính|lưới RL|hướng đã thử|mốc)"\)',src,re.M)
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
# (a) val
tr={kh(r):r for r in rd('harness/dg1_cache/train_ac/train.jsonl')}
S=[{kh(r):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)]
def repv(k,s): return nm(s)!='' and nm(s) in [nm(x) for x in tr[k]['history'][-3:]]
ks=[k for k in S[0] if repv(k,S[0][k]['sent'])];sai=[k for k in ks if not repv(k,S[0][k]['gold_instruction'])]
def thay(k):
    c=collections.Counter(nm(S[j][k]['sent']) for j in range(1,9) if k in S[j] and not repv(k,S[j][k]['sent']))
    if not c: return S[0][k]
    b=c.most_common(1)[0][0]; return next(S[j][k] for j in range(1,9) if nm(S[j][k]['sent'])==b)
print('VAL lap',len(ks),'lap sai',len(sai),'exec greedy khi lap',sum(ex(S[0][k]) for k in ks),'khi lap sai',sum(ex(S[0][k]) for k in sai),'| thay bang mau khong lap: tat ca lap',sum(ex(thay(k)) for k in ks),'chi lap sai',sum(ex(thay(k)) for k in sai),'| co mau trung',sum(any(ex(S[j][k]) for j in range(9)) for k in sai))
# (b) test
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')};R={n:{kh(r):r for r in rd('runs/'+p)} for n,p,_ in TEST}
G=R['Câu chuẩn (trần dụng cụ)'];C=R['ck500 (GRPO + SPICE)'];K=sorted(G)
rep=lambda k,s:nm(s)!='' and nm(s) in [nm(x) for x in T[k]['history'][-3:]]
luoi=[a for a,_,g in TEST if g=='lưới RL' and 'xao' not in a]+['ck500 (GRPO + SPICE)','ck500 hạt 202','S1/101','S1/202','L1 lọc bằng SPICE + SFT tiếp','L1 lọc bằng người nghe + SFT tiếp']
desc=['GRPO-point (chặng ba)','MIN-DESC','CE2-S2']
def alt(k,names):
    L=[R[n][k] for n in names if R[n][k].get('pred_xy') and not rep(k,R[n][k]['sent'])]
    if not L: return None
    b=collections.Counter(nm(r['sent']) for r in L).most_common(1)[0][0];return next(r for r in L if nm(r['sent'])==b)
LK=[k for k in K if rep(k,C[k].get('sent'))];LS=[k for k in LK if not rep(k,G[k]['sent'])]
for ten,ds in (('lap sai',LS),('moi buoc lap',LK)):
    a={k:alt(k,luoi) for k in ds};co=[k for k in ds if a[k]]
    print(ten,len(ds),'ck500',sum(ex(C[k]) for k in ds),'chuan',sum(ex(G[k]) for k in ds),'| co cau khong lap',len(co),'-> thay',sum(ex(a[k]) if a[k] else ex(C[k]) for k in ds),'| nhanh desc',[sum(ex(R[n][k]) for k in ds) for n in desc],'| 7B',sum(ex(R['Qwen2.5-VL-7B prompting'][k]) for k in ds))
im=lambda k:np.asarray(Image.open('harness/dg1_cache/test_ac/'+T[k]['image']).convert('L').resize((64,128)),float)[6:]
def d(k): return float((np.abs(im(k)-im((k[0],k[1]-1)))>12).mean()) if (k[0],k[1]-1) in T else 0
with ThreadPoolExecutor(8) as p: X=dict(zip(LK,p.map(d,LK)))
for th in (.05,.2):
    f=[k for k in LK if X[k]>th];b=sum(ex(C[k]) for k in f);v=sum(ex(alt(k,luoi)) if alt(k,luoi) else ex(C[k]) for k in f)
    print('luat: lap va man doi >',th,':',len(f),'buoc, ck500',b,'-> cau khong lap',v,'rong',v-b,'=',round(100*(v-b)/len(K),2),'diem')
xs=[];ys=[];ns=[]
for n in luoi:
    if n.startswith('S1') or n.startswith('L1'): continue
    xs.append(sum(rep(k,R[n][k].get('sent')) and not rep(k,G[k]['sent']) for k in K));ys.append(100*sum(ex(R[n][k]) for k in K)/len(K));ns.append(n)
print('tuong quan lap sai ~ exec qua',len(xs),'nhanh RL+SFT tiep: r =',round(float(np.corrcoef(xs,ys)[0,1]),3))
