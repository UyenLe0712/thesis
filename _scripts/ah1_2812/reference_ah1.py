import json,hashlib,sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def load(rel):
    out={}; h=hashlib.sha256()
    with (root/rel).open('rb') as f:
        for ln in f:
            h.update(ln); r=json.loads(ln); k=r['episode_id'],r['step_id']
            assert k not in out; out[k]=r
    print(rel,len(out),h.hexdigest());return out
T=load('runs/sa_spice_v3/split/train_v3.jsonl')
G=load('runs/rw1/probe_v1/trace_greedy.jsonl')
assert len(T)==len({k[0] for k in T})==1000 and T.keys()==G.keys()
assert all(r['mode']=='greedy' for r in G.values())
err={k for k,r in G.items() if r.get('hong') is not None};assert err=={(638,0)}
pack=sorted({r['package'] for r in T.values()},key=lambda p:hashlib.sha256(('101:'+p).encode()).digest())
assert len(pack)==369
fold={k:pack.index(T[k]['package'])%5 for k in T}
K={k for k,r in T.items() if r['action']['action_type'] in ('click','long_press')}
for name,ks in [('T',set(T)),('B',set(T)-err),('touch',K-err),('other',set(T)-K)]:
    sig=hashlib.sha256(''.join(f'{i}:{j}\n' for i,j in sorted(ks)).encode('ascii')).hexdigest()
    print(name,len(ks),len({T[k]['package'] for k in ks}),[sum(fold[k]==j for k in ks) for j in range(5)],sig)
print('bad fold',fold[638,0],'blank',sum(not r['target_instruction'].strip() for r in T.values()),'types',Counter(r['action']['action_type'] for r in T.values()))
