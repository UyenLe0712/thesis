# Dữ liệu cho tương phản bước: trên 1.000 câu nhắc ck500 (mẫu L1: greedy + 8 mẫu S1), bao nhiêu câu nhắc có mẫu là câu của bước khác? + đếm trên toàn train.
import json,re,collections
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
STOP=set('the a an on in of to at for and icon button option'.split())
def f1(a,b):
    A=[w for w in nm(a).split() if w not in STOP];B=[w for w in nm(b).split() if w not in STOP]
    if not A or not B: return 0
    c=sum((collections.Counter(A)&collections.Counter(B)).values());return 2*c/(len(A)+len(B))
E=collections.defaultdict(dict)
for r in rd('harness/dg1_cache/train_ac/train.jsonl'): E[int(r['episode_id'])][int(r['step_id'])]=r
M=rd('runs/l1_loc/l1/mau_s0.jsonl')+rd('runs/l1_loc/l1/mau_s1.jsonl')
def lop(e,t,s):
    d=E[e]
    if f1(s,d[t]['target_instruction'])>=.75: return 'dung buoc'
    a=max([f1(s,r['target_instruction']) for u,r in d.items() if u<t] or [0]);b=max([f1(s,r['target_instruction']) for u,r in d.items() if u>t] or [0])
    return 'truoc' if a>=.75 and a>=b else 'sau' if b>=.75 else 'khac'
for loai in('cham','khong cham'):
    X=[m for m in M if (m['action_type'] in('click','long_press'))==(loai=='cham')];c=collections.Counter();g=collections.Counter();el=0;n=0
    for m in X:
        e,t=map(int,m['key'].split('_'));L=[lop(e,t,s) for s in m['mau']];c.update(L);g[lop(e,t,m['greedy'])]+=1;el+=any(x in('truoc','sau') for x in L)
    s=sum(c.values());print(loai,len(X),'mau:',{k:round(v/s,3) for k,v in c.items()},'greedy:',{k:round(v/len(X),3) for k,v in g.items()},'cau nhac co >=1 mau sai thoi diem',el,round(el/len(X),3))
