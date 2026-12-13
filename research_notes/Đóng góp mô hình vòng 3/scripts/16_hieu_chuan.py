# (1) Hiệu chuẩn [val C1]: tỉ lệ 8 mẫu S1 rơi vào cụm trỏ đông nhất so với tỉ lệ cụm đó trúng.
# (2) Hai người cùng mục tiêu: các tác vụ trùng goal, cùng số bước đầu giống nhau => người thứ hai chạm cùng chỗ không?
import json,re,collections
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
S=[{kh(r):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)]
Z={kh(r):r for r in rd('runs/l0_nghe/nghe/x.jsonl')} if False else None
V=sorted(S[0]);B=collections.defaultdict(list)
def cum(k):
    P=[(j,S[j][k]['pred_xy'],S[j][k]['wh']) for j in range(1,9) if S[j].get(k) and S[j][k].get('pred_xy')]
    C=[]
    for j,p,(w,h) in P:
        for c in C:
            if abs(c[0][0]-p[0])<=.05*w and abs(c[0][1]-p[1])<=.05*h: c[1].append(j);break
        else: C.append((p,[j]))
    return sorted((c[1] for c in C),key=len,reverse=True)
tot=0;kv=0
for k in V:
    c=cum(k)
    if not c: B['0'].append((0,0,0));continue
    top=c[0];sh=len(top)/8;hit=max(collections.Counter(ex(S[j][k]) for j in top).items(),key=lambda x:x[1])[0]
    b='1,0' if sh==1 else '0,75-0,9' if sh>=.75 else '0,5-0,65' if sh>=.5 else '<0,5'
    B[b].append((sh,hit,sum(ex(S[j][k]) for j in range(1,9))/8));kv+=sh
print('buoc',len(V))
for b,v in sorted(B.items()): print(b,'n',len(v),'ti le cum',round(sum(x[0] for x in v)/len(v),3),'cum trung',round(sum(x[1] for x in v)/len(v),3),'mau trung tb',round(sum(x[2] for x in v)/len(v),3))
# (2)
A=rd('harness/dg1_cache/train_ac/train.jsonl')+rd('harness/dg1_cache/test_ac/test.jsonl')
E=collections.defaultdict(dict)
for r in A: E[int(r['episode_id'])][int(r['step_id'])]=r
gg=collections.defaultdict(list)
for e,d in E.items(): gg[nm(next(iter(d.values()))['goal'])].append(e)
lap={g:v for g,v in gg.items() if len(v)>1};print('goal lap',len(lap),'tac vu',sum(map(len,lap.values())))
print(list(A[0])); print({k:A[0][k] for k in A[0] if k in('action','app','image_size','wh','image')})
json.dump(lap,open('/tmp/claude-1000/s/904099754939/scratchpad/lap.json','w'))
