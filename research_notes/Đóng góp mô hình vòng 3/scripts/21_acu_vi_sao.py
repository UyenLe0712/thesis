# Vì sao ck500 − S1 trên ACU (+4,58) lớn gấp ba tập kiểm chính (+1,55)? Phân rã loại/phần tử, bước đầu, lặp lịch sử.
import json,re,collections,glob
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0);ok=lambda r:bool(r.get('action_ok'))
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
F={p.split('/')[-1]:p for p in glob.glob('runs/acu/gen/**/*raw.jsonl',recursive=True)}
def L(x): 
    c=[p for n,p in F.items() if x in n]; return {kh(r):r for r in rd(c[0])}
tn=sorted(F);print(tn)
T={kh(r):r for r in rd('runs/acu/build/dl/z/acu_test/test.jsonl')}
TT={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
def go(ten,G,S,C,T):
    K=sorted(G);n=len(K);print('==',ten,n,'lich su rong',round(sum(not T[k]['history'] for k in K)/n,3),'so buoc/tac vu TB',round(n/len({k[0] for k in K}),2))
    cuu=[k for k in K if ex(C[k])>ex(S[k])];pha=[k for k in K if ex(C[k])<ex(S[k])]
    p=lambda f:(sum(f(k) for k in cuu),sum(f(k) for k in pha))
    print(' cuu/pha',len(cuu),len(pha),'| S1 sai loai -> sua',p(lambda k:ok(S[k])!=ok(C[k])),'| doi phan tu',p(lambda k:ok(S[k])==ok(C[k])),'| diem loai',round(100*(p(lambda k:ok(S[k])!=ok(C[k]))[0]-p(lambda k:ok(S[k])!=ok(C[k]))[1])/n,2),'diem phan tu',round(100*(p(lambda k:ok(S[k])==ok(C[k]))[0]-p(lambda k:ok(S[k])==ok(C[k]))[1])/n,2))
    for lab,f in(('lich su rong',lambda k:not T[k]['history']),('co lich su',lambda k:bool(T[k]['history']))):
        q=[k for k in K if f(k)]
        if q: print('  ',lab,len(q),'chuan',round(100*sum(ex(G[k]) for k in q)/len(q),1),'S1',round(100*sum(ex(S[k]) for k in q)/len(q),1),'ck',round(100*sum(ex(C[k]) for k in q)/len(q),1),'dung loai S1/ck',round(100*sum(ok(S[k]) for k in q)/len(q),1),round(100*sum(ok(C[k]) for k in q)/len(q),1))
    c=collections.Counter(nm((S[k].get('sent') or '')).split()[0] if nm((S[k].get('sent') or '')) else '' for k in K if not ok(S[k]));print('   S1 sai loai, tu dau:',c.most_common(6),' ck:',collections.Counter(nm((C[k].get('sent') or '')).split()[0] if nm((C[k].get('sent') or '')) else '' for k in K if not ok(C[k])).most_common(6))
R=lambda p:{kh(r):r for r in rd(p)}
go('kiem chinh',R('runs/score_ceiling_human_raw.jsonl'),R('runs/score_s1_seed101_raw.jsonl'),R('runs/grpo_spice/score_ck500_test_raw.jsonl'),TT)
import sys
if len(sys.argv)>1: go('ACU',L(sys.argv[1]),L(sys.argv[2]),L(sys.argv[3]),T)
if len(sys.argv)>1:
    G,S,C,C2=[L(x) for x in('score_gold_acu','score_s1_acu','score_ck500_acu','score_ck500_s202_acu')]
    # ghép số bước đầu: đặt cùng tỉ lệ bước đầu như tập kiểm chính
    K=sorted(G);a=[k for k in K if not T[k]['history']];b=[k for k in K if T[k]['history']]
    d=lambda X,q:100*(sum(ex(X[k]) for k in q)-sum(ex(S[k]) for k in q))/len(q)
    for n,X in(('ck500',C),('ck500/202',C2)): print(n,'- S1: buoc dau',round(d(X,a),2),'co lich su',round(d(X,b),2),'dat lai ti le 13,3% buoc dau',round(.133*d(X,a)+.867*d(X,b),2))
    op=lambda k,X:nm(X[k].get('sent') or '')
    print('S1 sai-ck dung, vi du loai thao tac S1:',collections.Counter(op(k,S).split()[0] if op(k,S) else '' for k in K if ex(C[k])>ex(S[k])).most_common(8))
    print('so buoc S1 noi mo app',sum(bool(re.match(r'(open|launch|go to|start) ',op(k,S))) for k in K),'ck',sum(bool(re.match(r'(open|launch|go to|start) ',op(k,C))) for k in K),'trong lich su rong',sum(bool(re.match(r'(open|launch|go to|start) ',op(k,S))) for k in a),sum(bool(re.match(r'(open|launch|go to|start) ',op(k,C))) for k in a))
