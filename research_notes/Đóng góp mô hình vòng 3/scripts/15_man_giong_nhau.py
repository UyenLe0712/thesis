# Câu đúng sai thời điểm: ck500 nói câu bước trước/sau. Nhóm này có trùng nhóm lỗi các nhánh khác không, và 7B (không thấy AC) gỡ bao nhiêu?
import json,collections,re
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/04_tang_val_test.py').read().split("nh={(o")[0];exec(src)
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')};ep=collections.defaultdict(dict)
for k,r in T.items(): ep[k[0]][k[1]]=r['gold_instruction']
L=lambda p:{kh(r):r for r in rd(p)}
G=L('runs/score_ceiling_human_raw.jsonl');C=L('runs/grpo_spice/score_ck500_test_raw.jsonl')
X={'S1':L('runs/score_s1_seed101_raw.jsonl'),'SFT tiep':None,'MIN':L('runs/score_min_desc_seed101_raw.jsonl'),'7B':L('runs/qwen7b/test_25_10/score_qwen7b_test_raw.jsonl'),'rong':L('runs/h0/s1_rong_cn/score_s1_rong_test_raw.jsonl'),'k1':L('runs/h0/u_b/score_s1_k1_test_raw.jsonl')}
def lop(k,s):
    if f1(s,ep[k[0]][k[1]])>=.75: return 'nay'
    tr=max([f1(s,x) for x in T[k]['history']] or [0]);ms=max([f1(s,v) for t,v in ep[k[0]].items() if t>k[1]] or [0])
    return 'sau' if ms>=.75 and ms>=tr else 'truoc' if tr>=.75 else 'khac'
Z=collections.defaultdict(list)
for k in G: Z[lop(k,C[k].get('sent') or '')].append(k)
for l,ks in Z.items():
    sai=[k for k in ks if ex(G[k]) and not ex(C[k])]
    print(l,'n',len(ks),'ck',sum(ex(C[k]) for k in ks),'chuan',sum(ex(G[k]) for k in ks),'chuan trung-ck truot',len(sai),'| cuu boi',{n:sum(ex(x[k]) for k in sai) for n,x in X.items() if x},'| dung loai',sum(bool(C[k].get('action_ok')) for k in sai))
