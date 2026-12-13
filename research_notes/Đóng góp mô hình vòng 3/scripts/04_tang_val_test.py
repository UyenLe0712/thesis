# Phân tầng tự động ca trượt (val có nhãn tay -> ước thành phần của 656 bước test). Test chỉ đếm, không in ca.
import json,collections,re,random,math,os
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']))
ex=lambda r:int(r.get('executable',0) or 0)
STOP=set('click tap on the a an to of in at for and option button icon tab bar select open press choose go your this that by with from screen page top bottom left right corner middle center side upper lower section app view see you can now it is list first please then under above below'.split())
tok=lambda s:[w for w in re.findall(r'[a-z0-9]+',(s or '').lower())]
def f1(a,b,stop=True):
    A=[w.rstrip('s') for w in tok(a) if not(stop and w in STOP)];B=[w.rstrip('s') for w in tok(b) if not(stop and w in STOP)]
    if not A and not B: return f1(a,b,False) if stop else 1.0
    if not A or not B: return 0.0
    c=sum((collections.Counter(A)&collections.Counter(B)).values());return 2*c/(len(A)+len(B))
def tang(r,box):
    p=r.get('pred_xy');g=r['gold_xy'];w,h=r['wh']
    if p and box and box[0]<=p[0]<=box[2] and box[1]<=p[1]<=box[3]: return '1 trong hop vang'
    s=f1(r['sent'],r['gold_instruction'])
    row=p and abs(p[1]-g[1])<=0.02*h
    if s>=0.75: return '2 cau gan trung cau chuan'
    if row: return '3 cung hang, cau khac'
    return '4 khac phan tu'
nh={(o['episode_id'],o['step_id']):o for o in rd('/dev/stdin')} if False else {(o['episode_id'],o['step_id']):o for o in json.load(open('research_notes/Đóng góp mô hình vòng 3/nhan_loi_val.json'))}
BT={kh(d):d.get('box') for d in rd('harness/dg1_cache/train_ac/descriptors_trueD.jsonl')}
BK={kh(d):d.get('box') for d in rd('harness/dg1_cache/test_ac/descriptors.jsonl')}
V={kh(r):r for r in rd('runs/c1/exec8/c1score/score_k0_raw.jsonl')}
tb=collections.defaultdict(collections.Counter)
for k,o in nh.items(): tb[tang(V[k],BT.get(k))][o['nhan']]+=1
print('VAL'); 
for t in sorted(tb): print(t,dict(tb[t]),sum(tb[t].values()))
G={kh(r):r for r in rd('runs/score_ceiling_human_raw.jsonl')};C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')};S={kh(r):r for r in rd('runs/score_s1_seed101_raw.jsonl')}
def dem(ks,R): return collections.Counter(tang(R[k],BK.get(k)) for k in ks)
A=[k for k in G if ex(G[k]) and not ex(C[k]) and C[k].get('action_ok')]
B=[k for k in G if not ex(G[k]) and not ex(C[k]) and C[k].get('action_ok')]
As=[k for k in G if ex(G[k]) and not ex(S[k]) and S[k].get('action_ok')]
print('TEST cau chuan trung, ck500 truot dung loai',len(A),sorted(dem(A,C).items()))
print('TEST ca hai truot, dung loai',len(B),sorted(dem(B,C).items()))
print('TEST S1: cau chuan trung',len(As),sorted(dem(As,S).items()))
# ước D trong 656 bằng hậu phân tầng + bootstrap
def uoc(cnt,tbv):
    n=sum(cnt.values());o=collections.Counter()
    for t,c in cnt.items():
        s=sum(tbv[t].values())
        for lab in 'ABCDE': o[lab]+=c*(tbv[t][lab]/s if s else 0)
    return {l:o[l] for l in 'ABCDE'}
cnt=dem(A,C)
print('uoc 656 theo nguyen nhan',{k:round(v) for k,v in uoc(cnt,tb).items()})
items=list(nh.items());rng=random.Random(0);acc=collections.defaultdict(list)
for _ in range(4000):
    t2=collections.defaultdict(collections.Counter)
    for k,o in (items[rng.randrange(81)] for _ in range(81)): t2[tang(V[k],BT.get(k))][o['nhan']]+=1
    if any(sum(t2[t].values())==0 for t in cnt): continue
    u=uoc(cnt,t2)
    for l in 'ABCDE': acc[l].append(u[l])
    acc['A+B'].append(u['A']+u['B']);acc['A+B+C'].append(u['A']+u['B']+u['C'])
for l,v in acc.items(): v.sort(); print(l,'KTC95',round(v[int(.025*len(v))]),round(v[int(.975*len(v))]),'diem',round(100*v[int(.025*len(v))]/4463,1),round(100*v[int(.975*len(v))]/4463,1))
# dụng cụ khác trên đúng 656 bước
P={kh(r):r for r in rd('runs/som/chon_phi4_ck500.jsonl')};PG={kh(r):r for r in rd('runs/som/chon_phi4_chuan.jsonl')}
def ve(files,sent):
    V={}
    for p in files:
        for r in rd(p):
            if 'sent' in r: V[(kh(r),r['sent'].strip())]=ex(r)
    return V
VV=ve(['runs/venus/score_venus_s1_2532_raw.jsonl']+[f'runs/venus/ck500_r3_22_10/score_{n}_raw.jsonl' for n in('s1','ck500','r3')]+['runs/venus/bu_22_10/score_m1_raw.jsonl'],None)
v=[VV.get((k,C[k]['sent'].strip())) for k in A]
print('656: Venus cham ck500 trung',sum(x==1 for x in v),'thieu',sum(x is None for x in v))
print('656: Phi4 ck500 dung',sum(P[k]['dung'] for k in A),' Phi4 chuan dung',sum(PG[k]['dung'] for k in A),' ca hai',sum(P[k]['dung'] and PG[k]['dung'] for k in A))
for t in sorted(cnt):
    ks=[k for k in A if tang(C[k],BK.get(k))==t]
    print(t,len(ks),'Venus trung',sum(VV.get((k,C[k]['sent'].strip()))==1 for k in ks),'Phi4 trung',sum(P[k]['dung'] for k in ks),'| Phi4 chuan',sum(PG[k]['dung'] for k in ks))
H=[k for k in G if ex(C[k])];print('moc: buoc ck500 trung UGround: Venus',sum(VV.get((k,C[k]['sent'].strip()))==1 for k in H)/len(H),'Phi4',sum(P[k]['dung'] for k in H)/len(H))
