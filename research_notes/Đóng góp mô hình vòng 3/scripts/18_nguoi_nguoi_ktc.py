# Như 17 nhưng: mỗi mục tiêu một phiếu + bootstrap cụm mục tiêu; tiêu chí ±14% + Voronoi; và điểm ck500/S1 trên chính các bước test đó.
import json,collections,ast,re,random,sys
import numpy as np
sys.path.insert(0,'harness');import metric_exec as M
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
E=collections.defaultdict(dict);R='harness/dg1_cache/'
for sp in('train_ac/train.jsonl','test_ac/test.jsonl'):
    for r in rd(R+sp): E[(sp[:4],int(r['episode_id']))][int(r['step_id'])]=r
raw=lambda p:{(int(r['episode_id']),int(r['step_id'])):r for r in rd(p)}
G=raw('runs/score_ceiling_human_raw.jsonl');C=raw('runs/grpo_spice/score_ck500_test_raw.jsonl');S=raw('runs/score_s1_seed101_raw.jsonl')
tgt=lambda r:r.get('target_instruction') or r.get('gold_instruction')
P=[]
for g,a,t,b,u,d in json.load(open('/tmp/claude-1000/s/904099754939/scratchpad/cap.json')):
    a,b=ast.literal_eval(a),ast.literal_eval(b);t,u,d=int(t),int(u),float(d)
    if d>.03: continue
    r,s=E[a][t],E[b][u];A,B=r['action'],s['action'];tap=('click','long_press')
    if A['action_type'] not in tap or 'x' not in A: continue
    w,h=r.get('w') or 1080,r.get('h') or 2400
    ok=int(B['action_type'] in tap and 'x' in B and abs(A['x']-B['x'])<=.14*w and abs(A['y']-B['y'])<=.14*h)
    h1=[nm(x) for x in r['history'][-1:]];h2=[nm(x) for x in s['history'][-1:]]
    P.append((g,a,t,b,u,ok,t==u,h1==h2,nm(tgt(r))==nm(tgt(s))))
def ktc(X,f):
    by=collections.defaultdict(list)
    for x in X: by[x[0]].append(f(x))
    gs=list(by);m=lambda L:sum(np.mean(by[g]) for g in L)/len(L);rg=random.Random(0)
    bs=sorted(m([rg.choice(gs) for _ in gs]) for _ in range(4000));return len(X),len(gs),round(m(gs),3),(round(bs[100],3),round(bs[3899],3))
print('moi cap (moi muc tieu 1 phieu):',ktc(P,lambda x:x[5]))
print('cung cau truoc:',ktc([x for x in P if x[7]],lambda x:x[5]),' khac cau truoc:',ktc([x for x in P if not x[7]],lambda x:x[5]))
print('khong cung nguyen van cau chuan:',ktc([x for x in P if not x[8]],lambda x:x[5]))
# phía test
T=[x for x in P if x[1][0]=='test'];print('cap co nguoi thu nhat o test',len(T))
