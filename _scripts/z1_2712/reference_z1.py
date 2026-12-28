from pathlib import Path
from collections import Counter
import sys, hashlib
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(root/'_scripts/rw1_2712'))
import rw1_data as d
x=d.load_all(root); T,K,E=x['T'],x['K'],x['E']
tr,ht=d.read(root/'runs/rw1/probe_v1/trace_greedy.jsonl')
assert set(tr)==set(T) and len(T)==1000 and len(K)==622
assert all(r['mode']=='greedy' and r['text']==x['M'][k]['greedy'] for k,r in tr.items())
assert {k for k,r in tr.items() if r.get('hong') is not None}=={(638,0)}
print('trace sha256',ht)
def cells(k,b):
    t,h,m=tr[k]['grid']; assert t==1 and h%2==m%2==0
    h//=2; m//=2; W,H=T[k]['w'],T[k]['h']
    if not d.box_ok(b,W,H):return set()
    a,c,e,f=b
    return {(i,j) for i in range(m) for j in range(h) if i*W<e*m and (i+1)*W>a*m and j*H<f*h and (j+1)*H>c*h}
A={k:cells(k,e['box']) for k,e in E.items() if cells(k,e['box'])}
P={k for k in A if T[k]['action']['action_type']=='click' and tr[k]['hong'] is None}
C={k for k,g in A.items() if (b:=cells(k,E[k].get('box_neg'))) and g.isdisjoint(b) and E[k]['role']==E[k]['role_neg']}
J={k for k in C if T[k]['action']['action_type']=='click' and E[k]['area_share']<.5 and E[k]['area_share_neg']<.5 and (d.words(T[k]['target_instruction'])+[''])[0] in d.OPEN}
name=lambda s:' '.join(d.words(s)); bad={'','no name'}
D={k for k in J if name(E[k]['name']) not in bad and name(E[k]['name_neg']) not in bad and name(E[k]['name'])!=name(E[k]['name_neg'])}
terms=d.make_terms(3,'the and for from with that this are you your button icon screen top bottom right left center corner menu tap click select press option page located'.split(),'')
L={k for k in D if (u:=d.only(E[k],terms)) and set(u[0])&set(terms(T[k]['target_instruction'])) and not set(u[1])&set(terms(T[k]['target_instruction']))}
assert L<=P
area=lambda b:(b[2]-b[0])*(b[3]-b[1])
S={k for k in L if .5<=area(E[k]['box'])/area(E[k]['box_neg'])<=2}
def hint(k):
    t=set(terms(T[k]['goal']));a,b=[len(set(terms(E[k][f]))&t) for f in ('name','name_neg')]
    return (a>b)-(a<b)
H={k for k in L if hint(k)<=0};fo=d.folds(T)
def sig(s):return hashlib.sha256(''.join(f'{i}:{j}\n' for i,j in sorted(s)).encode('ascii')).hexdigest()
for n,s in [('T',T),('A',A),('P',P),('C',C),('J',J),('D',D),('L',L),('S',S),('H',H)]:
    print(n,len(s),len({T[k]['package'] for k in s}),[sum(fo[T[k]['package']]==i for k in s) for i in range(5)],sig(s))
print(Counter(map(hint,L)))
