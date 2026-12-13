# Điểm trên TOÀN BỘ 6.958 bước: bước chạm tính exec, bước không chạm tính đúng loại thao tác (strict_back). So S1 và ck500, KTC bootstrap cụm tác vụ.
import json,re,sys,collections,glob,math
import numpy as np
sys.path.insert(0,'harness');import metric_exec as M
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
src=open('harness/bang_tong_hop.py',encoding='utf8').read()
TEST={n:p for n,p,_ in re.findall(r'^\s+\("([^"]+)",\s*"([^"]+_raw\.jsonl)",\s*"(chính|lưới RL|hướng đã thử|mốc)"\)',src,re.M)}
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
a9='runs/luoi/9_12/luoi-nt-b5-t-a/pred_%s_test_nontap.jsonl';b9='runs/luoi/9_12/luoi-nt-b5-t-b/pred_%s_test_nontap.jsonl';l1='runs/luoi/10_12/luoi-nt-b5l-t/pred_%s_spice_101_test_nontap.jsonl'
NT={'S1/101':'runs/preds_s1_seed101.jsonl','S1/202':'runs/preds_s1_seed202.jsonl','Base 3B':'runs/preds_base.jsonl','MIN-DESC':'runs/preds_min_desc_seed101.jsonl','ck500 (GRPO + SPICE)':'runs/grpo_spice/pred_ck500_test_nontap.jsonl',
'SFT tiếp (= SFT-cont)':'runs/luoi/9_12/luoi-nt-sfttiep-t/pred_sft_tiep_test_nontap.jsonl','SA-SPICE-v3 ck400':'runs/sa_spice_v3/test/pred_sa_ck400_test_nontap.jsonl','SPICE-MATCH ck400':'runs/sa_spice_v3/test/match/pred_match_ck400_test_nontap.jsonl',
'Dr.GRPO đầy đủ + SPICE':a9%'drgrpo','DPO trực tuyến + SPICE':a9%'dpo','DAPO + SPICE':a9%'dapo','GRPO + chrF':a9%'chrf','GRPO + BLEU-4':a9%'bleu4','GRPO + SPIDEr':a9%'spider','GRPO + BERTScore':a9%'bertscore',
'GRPO μ=2 (1000 bước)':b9%'mu2','GSPO + SPICE (1000 bước)':b9%'gspo','REINFORCE++ lô 64 + SPICE':b9%'rpp64','CISPO + SPICE (1000 bước)':b9%'cispo','SAPO + SPICE (1000 bước)':b9%'sapo','GRPO lô 128 + SPICE':l1%'grpo_lon','REINFORCE++ lô 128 + SPICE':l1%'rpp',
'L1 lọc bằng người nghe + SFT tiếp':'runs/l1_loc/nontap/pred_l1_nghe_test_nontap.jsonl','L1 lọc bằng SPICE + SFT tiếp':'runs/l1_loc/nontap/pred_l1_spice_test_nontap.jsonl'}
ca=lambda s:M.canon_action(s,strict_back=True)
N=[k for k,r in T.items() if not(r['action']['action_type'] in('click','long_press') and 'x' in r['action'])]
V={}
for n,p in NT.items():
    tap={kh(r):ex(r) for r in rd('runs/'+TEST[n])};pr={kh(r):(r.get('pred') or '').strip() for r in rd(p)}
    v=dict(tap);v.update({k:int(bool(pr[k]) and ca(pr[k])==ca(T[k]['gold_instruction'])) for k in N});assert len(v)==6958,(n,len(v));V[n]=v
K=sorted(V['S1/101']);ep=sorted({k[0] for k in K});ix={e:i for i,e in enumerate(ep)};w=np.array([ix[k[0]] for k in K]);rg=np.random.default_rng(0);B=rg.multinomial(len(ep),np.ones(len(ep))/len(ep),size=4000)
m=np.bincount(w,minlength=len(ep))
def so(a,b):
    d=np.array([V[a][k]-V[b][k] for k in K]);s=np.bincount(w,weights=d,minlength=len(ep));bs=100*(B@s)/(B@m);return f"{100*d.mean():+.2f} [{np.percentile(bs,2.5):+.2f}; {np.percentile(bs,97.5):+.2f}]"
for n in sorted(V,key=lambda n:-sum(V[n].values())): print(f"{n[:36]:36s} {100*sum(V[n].values())/6958:.2f}  -S1 {so(n,'S1/101')}  -ck500 {so(n,'ck500 (GRPO + SPICE)')}  -SFT tiep {so(n,'SFT tiếp (= SFT-cont)')}")
