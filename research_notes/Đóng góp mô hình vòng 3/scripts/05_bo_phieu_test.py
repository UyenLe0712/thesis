# Bỏ phiếu / oracle qua các nhánh đã chấm test (0 GPU). Chỉ ước trần của gộp mô hình, không dùng để chọn phương pháp theo ca.
import json,collections,math,re,sys
sys.path.insert(0,'harness'); import metric_exec as M
src=open('harness/bang_tong_hop.py',encoding='utf8').read()
TEST=re.findall(r'^\s+\("([^"]+)",\s*"([^"]+_raw\.jsonl)",\s*"(chính|lưới RL|hướng đã thử|mốc)"\)',src,re.M)
rd=lambda p:[json.loads(l) for l in open('runs/'+p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
R={n:{kh(r):r for r in rd(p)} for n,p,_ in TEST}
K=sorted(R['S1/101']);n=len(K)
G=R['Câu chuẩn (trần dụng cụ)'];C=R['ck500 (GRPO + SPICE)'];S=R['S1/101']
pc=lambda D:100*sum(ex(D[k]) for k in K)/n
luoi=[a for a,_,g in TEST if g=='lưới RL' and 'xao' not in a]+['ck500 (GRPO + SPICE)','ck500 hạt 202']
print('so nhanh luoi',len(luoi))
def mc(a,b):
    x=sum(a[k]>b[k] for k in K);y=sum(a[k]<b[k] for k in K);m=x+y
    return x,y,min(1,2*sum(math.comb(m,i) for i in range(min(x,y)+1))/2**m) if m else 1
Cex={k:ex(C[k]) for k in K}
def bo_phieu(names,th=0.05,hoa='ck500 (GRPO + SPICE)'):
    out={}
    for k in K:
        P=[(nm,R[nm][k]) for nm in names if R[nm][k].get('pred_xy')]
        if not P: out[k]=0;continue
        w,h=P[0][1]['wh'];cl=[]
        order=sorted(P,key=lambda t:t[0]!=hoa)
        for nm,r in order:
            a=M.canon_action(r['sent']);x,y=r['pred_xy']
            for c in cl:
                if c['a']==a and abs(c['x']-x)<=th*w and abs(c['y']-y)<=th*h: c['m'].append(r);break
            else: cl.append(dict(a=a,x=x,y=y,m=[r]))
        best=max(cl,key=lambda c:len(c['m'])); out[k]=ex(best['m'][0])
    return out
def ph_cau(names,hoa):
    out={}
    for k in K:
        c=collections.Counter(' '.join((R[nm][k].get('sent') or '').lower().split()).rstrip('.') for nm in names);top=c.most_common(1)[0][1]
        best=[s for s,v in c.items() if v==top]
        for nm in [hoa]+names:
            s=' '.join((R[nm][k].get('sent') or '').lower().split()).rstrip('.')
            if s in best: out[k]=ex(R[nm][k]);break
    return out
hat2=['S1/101','S1/202']
for ten,nm,hoa in (('luoi RL',luoi,luoi[-2]),('luoi+S1x2+L1',luoi+hat2+['L1 lọc bằng SPICE + SFT tiếp'],luoi[-2]),('S1/101,S1/202,ck500',hat2+[luoi[-2]],luoi[-2])):
    for lab,v in (('diem',bo_phieu(nm,hoa=hoa)),('cau',ph_cau(nm,hoa))):
        print(ten,len(nm),'bo phieu',lab,round(100*sum(v.values())/n,2),'vs ck500',mc(v,Cex))
    print('   oracle bat ky',round(100*sum(any(ex(R[a][k]) for a in nm) for k in K)/n,2))
A=[k for k in K if ex(G[k]) and not ex(C[k]) and C[k].get('action_ok')]
h=collections.Counter()
for k in A:
    v=sum(ex(R[a][k]) for a in luoi)/len(luoi); h['0' if v==0 else '<25%' if v<.25 else '<50%' if v<.5 else '>=50%']+=1
print('656 theo ti le nhanh luoi trung',h)
for a in ('S1/101','S1/202','Qwen2.5-VL-7B prompting','Base 3B','S2','gui_sel','GRPO-point (chặng ba)','TAGE','CW-RA','ra_k4'): print(a,'tong',round(pc(R[a]),2),'| trung trong 656:',sum(ex(R[a][k]) for k in A),'| ck500 dung ma no sai',sum(Cex[k] and not ex(R[a][k]) for k in K))
alln=[a for a in R if a!='Câu chuẩn (trần dụng cụ)']
print('oracle moi nhanh',len(alln),round(100*sum(any(ex(R[a][k]) for a in alln) for k in K)/n,2),' 656 cuu duoc boi bat ky',sum(any(ex(R[a][k]) for a in alln) for k in A))
# gần 'lỗi bền': số bước mà mọi nhánh từ S1 trượt còn câu chuẩn trúng
fam=luoi+hat2; print('cau chuan trung, moi nhanh S1 truot',sum(ex(G[k]) and not any(ex(R[a][k]) for a in fam) for k in K))
