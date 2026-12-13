# [val C1] Tín hiệu miễn phí xếp hạng 9 câu đạt AUC trong-bước bao nhiêu? Logistic 10 lượt chéo theo tác vụ. So với AUC cần ở script 13.
import json,re,collections,itertools
import numpy as np
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
tr={kh(r):r for r in rd('harness/dg1_cache/train_ac/train.jsonl')}
S=[{kh(r):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)];V=sorted(S[0])
feat=collections.OrderedDict()
def F(k,j):
    s=nm(S[j][k]['sent']);al=[nm(S[i][k]['sent']) for i in range(9)];h=[nm(x) for x in tr[k]['history']];g=set(nm(tr[k]['goal']).split());w=s.split()
    toks=[set(x.split()) for x in al];me=set(w)
    tb=np.mean([len(me&t)/max(1,len(me|t)) for i,t in enumerate(toks) if i!=j])
    return [al.count(s)/9,tb,float(s==al[0]),float(s in h[-3:]),len(me&g)/max(1,len(me)),len(w)/10]
ten=['tan suat cau','do giong trung binh','la greedy','lap lich su','trung tu muc tieu','do dai']
X=np.array([[F(k,j) for j in range(9)] for k in V]);Y=np.array([[ex(S[j][k]) for j in range(9)] for k in V])
def auc(Z):
    a=b=0
    for z,y in zip(Z,Y):
        for p in z[y==1]:
            for q in z[y==0]: a+=(p>q)+.5*(p==q);b+=1
    return a/b
for i,t in enumerate(ten): print(t,round(auc(X[:,:,i]),3),'chon cao nhat -> exec',sum(Y[r][np.argmax(X[r,:,i]+1e-6*(np.arange(9)==0))] for r in range(len(V))))
ep=np.array([k[0]%10 for k in V]);Z=np.zeros(Y.shape);mu=X.reshape(-1,6).mean(0);sd=X.reshape(-1,6).std(0);Xn=(X-mu)/sd
for f in range(10):
    w=np.zeros(6);tr_=ep!=f
    for _ in range(400):
        g=np.zeros(6);n=0
        for x,y in zip(Xn[tr_],Y[tr_]):
            if 0<y.sum()<9:
                p=np.exp(x@w);p/=p.sum();g+=(y/y.sum()-p)@x;n+=1
        w+=.1*(g/n-.01*w)
    Z[ep==f]=Xn[ep==f]@w
print('logistic cheo: AUC',round(auc(Z),3),'exec',sum(Y[r][np.argmax(Z[r])] for r in range(len(V))),'greedy',Y[:,0].sum(),'oracle',(Y.max(1)).sum())
