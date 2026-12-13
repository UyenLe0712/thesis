# Trong 656 bước: câu ck500 trùng (nội dung) với câu chuẩn của bước SAU (nhảy bước), bước TRƯỚC (lặp), hay không bước nào. + tần suất lặp ở train.
import json,collections,re,sys
sys.argv=['x'];src=open('research_notes/Đóng góp mô hình vòng 3/scripts/04_tang_val_test.py').read().split("nh={(o")[0];exec(src)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')};ep=collections.defaultdict(dict)
for k,r in T.items(): ep[k[0]][k[1]]=r['gold_instruction']
G={kh(r):r for r in rd('runs/score_ceiling_human_raw.jsonl')};C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')}
A=[k for k in G if ex(G[k]) and not ex(C[k]) and C[k].get('action_ok')]
def lop(k,s):
    cur=f1(s,ep[k[0]][k[1]]);
    tr=max([f1(s,x) for x in T[k]['history']] or [0]);sau=max([f1(s,v) for t,v in ep[k[0]].items() if t>k[1]] or [0])
    if cur>=.75: return 'gan trung cau chuan buoc nay'
    if sau>=.75 and sau>=tr: return 'trung cau chuan buoc SAU'
    if tr>=.75: return 'trung buoc TRUOC'
    return 'khong trung buoc nao'
print(collections.Counter(lop(k,C[k]['sent']) for k in A))
H=[k for k in G if ex(C[k])];print('moc buoc trung',collections.Counter(lop(k,C[k]['sent']) for k in H))
tr=rd('harness/dg1_cache/train_ac/train_tru_val.jsonl');c=collections.Counter()
for r in tr:
    t=r['action']['action_type'];h=r['history'];c[(t,'n')]+=1;c[(t,'lap1')]+=bool(h) and nm(h[-1])==nm(r['target_instruction'])
for t in sorted({a for a,_ in c}): print('train',t,c[(t,'n')],'lap cau truoc',round(100*c[(t,'lap1')]/c[(t,'n')],1))
