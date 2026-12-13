# Lặp lịch sử theo từng nhánh trên bước chạm: tổng lặp, lặp sai, exec; và trần nếu bỏ hết lặp sai.
import json,re,sys
src=open('harness/bang_tong_hop.py',encoding='utf8').read()
TEST=re.findall(r'^\s+\("([^"]+)",\s*"([^"]+_raw\.jsonl)",\s*"(chính|lưới RL|hướng đã thử|mốc)"\)',src,re.M)
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
R={n:{kh(r):r for r in rd('runs/'+p)} for n,p,_ in TEST}
G=R['Câu chuẩn (trần dụng cụ)'];K=sorted(G)
def rep(k,s): return nm(s)!='' and nm(s) in [nm(x) for x in T[k]['history'][-3:]]
gr={k:rep(k,G[k]['sent']) for k in K}
print('nhanh | lap | lap sai | exec khi lap sai | exec toan bo | exec bo buoc lap sai')
for n in R:
    a=[k for k in K if rep(k,R[n][k].get('sent'))];s=[k for k in a if not gr[k]];t=set(s)
    r=[k for k in K if k not in t]
    print(f"{n[:34]:34s} {len(a):4d} {len(s):4d} {sum(ex(R[n][k]) for k in s):4d} {100*sum(ex(R[n][k]) for k in K)/len(K):6.2f} {100*sum(ex(R[n][k]) for k in r)/len(r):6.2f}  thieu lap {sum(gr[k] and k not in set(a) for k in K)}")
