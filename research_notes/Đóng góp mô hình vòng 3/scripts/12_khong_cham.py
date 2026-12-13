# Bước không chạm: lặp sai / thiếu lặp / nhảy bước theo nhánh. Đúng = đúng loại thao tác (strict_back) như noharm.
import json,re,sys,collections
sys.path.insert(0,'harness');import metric_exec as M
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']))
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
N=[k for k,r in T.items() if not(r['action']['action_type'] in('click','long_press') and 'x' in r['action'])];assert len(N)==2495
P={'S1':'runs/preds_s1_seed101.jsonl','SFT tiep':'runs/luoi/9_12/luoi-nt-sfttiep-t/pred_sft_tiep_test_nontap.jsonl','ck500':'runs/grpo_spice/pred_ck500_test_nontap.jsonl','SA':'runs/sa_spice_v3/test/pred_sa_ck400_test_nontap.jsonl','MATCH':'runs/sa_spice_v3/test/match/pred_match_ck400_test_nontap.jsonl','MIN-DESC':'runs/preds_min_desc_seed101.jsonl','DPO':'runs/luoi/9_12/luoi-nt-b5-t-a/pred_dpo_test_nontap.jsonl'}
P={n:{kh(r):(r.get('pred') or '') for r in rd(p)} for n,p in P.items()}
ca=lambda s:M.canon_action(s,strict_back=True)
def rep(k,s): return nm(s)!='' and nm(s) in [nm(x) for x in T[k]['history'][-3:]]
g={k:T[k]['gold_instruction'] for k in N};gr={k:rep(k,g[k]) for k in N}
print('buoc khong cham: chuan lap',sum(gr.values()),'/',len(N),collections.Counter(T[k]['action']['action_type'] for k in N if gr[k]))
for n,D in P.items():
    ok={k:bool(D[k].strip()) and ca(D[k])==ca(g[k]) for k in N};r={k:rep(k,D[k]) for k in N}
    f=lambda c:(sum(c(k) for k in N),sum(c(k) and ok[k] for k in N))
    print(f"{n:9s} dung loai {100*sum(ok.values())/2495:.2f} | lap sai (n,dung loai) {f(lambda k:r[k] and not gr[k])} | thieu lap {f(lambda k:gr[k] and not r[k])} | lap dung {f(lambda k:gr[k] and r[k])} | khac {f(lambda k:not gr[k] and not r[k])}")
    sc=[k for k in N if T[k]['action']['action_type']=='scroll'];print('      scroll: chuan lap',sum(gr[k] for k in sc),'nhanh lap dung',sum(gr[k] and r[k] for k in sc),'sai loai khi chuan lap',sum(gr[k] and not ok[k] for k in sc),'sai loai khi chuan khong lap',sum(not gr[k] and not ok[k] for k in sc))
