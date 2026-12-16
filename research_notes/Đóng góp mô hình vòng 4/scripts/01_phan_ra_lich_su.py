# Phần hụt khi lịch sử là câu tự sinh nằm ở đâu: tách theo việc câu lịch sử gần nhất / ba câu gần nhất có đúng hay không.
# Câu lịch sử "đúng": bước chạm = executable 1; bước không chạm = đúng loại thao tác (strict_back) và (nhập chữ / mở app) trùng từ >= 0,5 F1 với câu chuẩn.
import json,re,sys,collections
import numpy as np
sys.path.insert(0,'harness');import metric_exec as M
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
tk=lambda s:re.findall(r'[a-z0-9]+',(s or '').lower())
def f1(a,b):
    A,B=collections.Counter(tk(a)),collections.Counter(tk(b));c=sum((A&B).values());return 2*c/max(1,sum(A.values())+sum(B.values()))
ca=lambda s:M.canon_action(s,strict_back=True)
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
tap=[k for k,r in T.items() if r['action']['action_type'] in('click','long_press') and 'x' in r['action']];TS=set(tap);assert len(tap)==4463
CU={'s1':'runs/score_s1_seed101_raw.jsonl','ck500':'runs/grpo_spice/score_ck500_test_raw.jsonl'}
NT={'s1':'runs/preds_s1_seed101.jsonl','ck500':'runs/grpo_spice/pred_ck500_test_nontap.jsonl'}
out={}
for nh in CU:
    cu={kh(r):r for r in rd(CU[nh])};nt={kh(r):(r.get('pred') or '') for r in rd(NT[nh])}
    P={kh(r):r for r in rd(f'runs/tuantu/out/pred_{nh}_tuantu.jsonl')};moi={kh(r):r for r in rd(f'runs/tuantu/cham/out/score_moi_{nh}_raw.jsonl')}
    g,s={},{}
    for k in T:
        p=P[k]['pred'] or ''
        if k in TS: g[k]=ex(cu[k]);s[k]=g[k] if p==cu[k].get('sent') else ex(moi[k])
        else:
            G=ca(T[k]['gold_instruction']);g[k]=int(bool(nt[k].strip()) and ca(nt[k])==G);s[k]=int(bool(p.strip()) and ca(p)==G)
    def dung(k):   # câu tự sinh ở bước k mang đúng thông tin?
        if k not in T: return None
        p=P[k]['pred'] or '';t=T[k]['action']['action_type']
        if k in TS: return bool(s[k]) or f1(p,T[k]['gold_instruction'])>=.75
        return bool(s[k]) and (t not in('input_text','open_app') or f1(p,T[k]['gold_instruction'])>=.5)
    print(f'== {nh}: toàn bộ {len(T)} bước  chuẩn {100*np.mean([g[k] for k in T]):.2f}  tự sinh {100*np.mean([s[k] for k in T]):.2f}')
    for ten,K in (('chạm',tap),('không chạm',[k for k in T if k not in TS]),('tất cả',list(T))):
        print(f'  [{ten}] n={len(K)} chuẩn {100*np.mean([g[k] for k in K]):.2f} tự sinh {100*np.mean([s[k] for k in K]):.2f} hụt {100*np.mean([g[k]-s[k] for k in K]):.2f}')
        nhom=collections.defaultdict(list)
        for k in K:
            h=[dung((k[0],k[1]-i)) for i in (1,2,3) if k[1]-i>=0]
            if not h: nhom['0 không có lịch sử'].append(k);continue
            if None in h: nhom['x thiếu ảnh bước trước (câu chuẩn)'].append(k);continue
            if all(h): nhom['1 cả ba câu đúng'].append(k)
            elif h[0]: nhom['2 câu cuối đúng, câu cũ hơn sai'].append(k)
            elif all(h[1:]): nhom['3 chỉ câu cuối sai'].append(k)
            else: nhom['4 câu cuối sai và còn câu khác sai'].append(k)
        for n in sorted(nhom):
            L=nhom[n];print(f'     {n:38s} n={len(L):5d}  chuẩn {100*np.mean([g[k] for k in L]):5.1f}  tự sinh {100*np.mean([s[k] for k in L]):5.1f}  đóng góp vào hụt {100*sum(g[k]-s[k] for k in L)/len(K):+.2f}')
    # ở bước có câu cuối sai: câu tự sinh bước này có lặp / là câu của bước khác không
    L=[k for k in T if k[1]>0 and dung((k[0],k[1]-1)) is False]
    q=[dung(k) for k in T]
    print('  tỉ lệ câu lịch sử đúng:',round(100*np.mean([x for x in q if x is not None]),1))
    mat=[k for k in L if g[k]>s[k]]
    cau=lambda k:P[k]['pred'] or ''
    lap=sum(f1(cau(k),T[(k[0],k[1]-1)]['gold_instruction'])>=.75 for k in mat if (k[0],k[1]-1) in T)
    lapm=sum(f1(cau(k),cau((k[0],k[1]-1)))>=.75 for k in mat if (k[0],k[1]-1) in T)
    sau=sum(f1(cau(k),T[(k[0],k[1]+1)]['gold_instruction'])>=.75 for k in mat if (k[0],k[1]+1) in T)
    print(f'  câu cuối sai và bước này mất điểm: {len(mat)}; trong đó viết câu chuẩn của bước TRƯỚC {lap}, lặp câu mình vừa viết {lapm}, viết câu chuẩn bước SAU {sau}')
