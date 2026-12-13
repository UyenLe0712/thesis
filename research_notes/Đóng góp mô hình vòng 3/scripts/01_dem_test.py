# Đếm lại số mốc trên test từ tệp thô (chỉ đếm, không đọc ca lỗi).
import json,collections
def rd(p):
    d={}
    for l in open(p,encoding='utf8'):
        r=json.loads(l); d[(r['episode_id'],r['step_id'])]=r
    return d
G=rd('runs/score_ceiling_human_raw.jsonl');S=rd('runs/score_s1_seed101_raw.jsonl');C=rd('runs/grpo_spice/score_ck500_test_raw.jsonl')
ex=lambda r:int(r.get('executable',0) or 0)
K=sorted(G); n=len(K)
print(n,len(S),len(C),set(G)==set(S)==set(C))
for nm,D in (('gold',G),('s1',S),('ck500',C)): print(nm,sum(ex(D[k]) for k in K),round(100*sum(ex(D[k]) for k in K)/n,2),'bo_qua',sum('bo_qua' in D[k] for k in K))
t=collections.Counter((ex(G[k]),ex(C[k])) for k in K); print('(gold,ck500)',t)
a=[k for k in K if ex(G[k]) and not ex(C[k])]
ok=[k for k in a if C[k].get('action_ok')]; print('gold trung ck truot',len(a),'dung loai',len(ok),'sai loai',len(a)-len(ok),'toggle sai',sum(not C[k].get('toggle_ok',1) for k in ok))
# trong số đúng loại: disk trúng nhưng voronoi trượt?
print('dung loai: disk trung/voronoi truot',sum(bool(C[k].get('hit_disk')) for k in ok),' xa >14%',sum(not C[k].get('hit_disk') for k in ok))
print('trung nguyen van cau chuan',sum(C[k]['sent'].strip().lower().rstrip('.')==G[k]['sent'].strip().lower().rstrip('.') for k in ok))
