# Hai người cùng mục tiêu, cùng màn: có cùng LOẠI thao tác không, theo loại của người thứ nhất. Một phiếu/mục tiêu, bootstrap cụm mục tiêu.
import json,collections,ast,random
import numpy as np
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
E=collections.defaultdict(dict);R='harness/dg1_cache/'
for sp in('train_ac/train.jsonl','test_ac/test.jsonl'):
    for r in rd(R+sp): E[(sp[:4],int(r['episode_id']))][int(r['step_id'])]=r
by=collections.defaultdict(lambda:collections.defaultdict(list));cf=collections.Counter()
for g,a,t,b,u,d in json.load(open('/tmp/claude-1000/s/904099754939/scratchpad/cap.json')):
    if float(d)>.03: continue
    x=E[ast.literal_eval(a)][int(t)]['action']['action_type'];y=E[ast.literal_eval(b)][int(u)]['action']['action_type']
    by[x][g].append(x==y);by['TAT CA'][g].append(x==y);cf[(x,y)]+=x!=y
rg=random.Random(0)
for t,G in by.items():
    gs=list(G);m=lambda L:sum(np.mean(G[g]) for g in L)/len(L);bs=sorted(m([rg.choice(gs) for _ in gs]) for _ in range(3000))
    print(t,'cap',sum(map(len,G.values())),'muc tieu',len(gs),round(m(gs),3),(round(bs[75],3),round(bs[2924],3)))
print(cf.most_common(8))
