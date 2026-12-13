# Trần của tương phản bước trong cùng chuỗi: bước ck500 nói câu của bước trước / bước sau. Và lượng dữ liệu train dùng được.
import json,collections,re,sys
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/04_tang_val_test.py').read().split("nh={(o")[0];exec(src)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')};ep=collections.defaultdict(dict)
for k,r in T.items(): ep[k[0]][k[1]]=r['gold_instruction']
L=lambda p:{kh(r):r for r in rd(p)}
G=L('runs/score_ceiling_human_raw.jsonl');N={'S1':L('runs/score_s1_seed101_raw.jsonl'),'ck500':L('runs/grpo_spice/score_ck500_test_raw.jsonl'),'7B':L('runs/qwen7b/test_25_10/score_qwen7b_test_raw.jsonl'),'MIN':L('runs/score_min_desc_seed101_raw.jsonl') if __import__('os').path.exists('runs/score_min_desc_seed101_raw.jsonl') else None}
def lop(k,s):
    if f1(s,ep[k[0]][k[1]])>=.75: return 'nay'
    tr=max([f1(s,x) for x in T[k]['history']] or [0]);sau={t:f1(s,v) for t,v in ep[k[0]].items() if t>k[1]}
    ms=max(sau.values() or [0]) if sau else 0
    if ms>=.75 and ms>=tr: return 'sau+1' if sau.get(k[1]+1,0)>=.75 else 'sau>1'
    return 'truoc' if tr>=.75 else 'khac'
for n,X in N.items():
    if not X: continue
    c=collections.defaultdict(lambda:[0,0,0])
    for k in G:
        l=lop(k,X[k].get('sent') or '');c[l][0]+=1;c[l][1]+=ex(X[k]);c[l][2]+=ex(G[k])
    print(n,{l:tuple(v) for l,v in c.items()})
# câu mơ hồ (C) có nằm ở 'sau+1'?  train: số bước có câu hàng xóm khác câu đích, cùng loại thao tác
tr=rd('harness/dg1_cache/train_ac/train_tru_val.jsonl');E=collections.defaultdict(dict)
for r in tr: E[int(r['episode_id'])][int(r['step_id'])]=r
import statistics
c=collections.Counter()
for e,d in E.items():
    for t,r in d.items():
        if r['action']['action_type'] not in('click','long_press'): continue
        c['cham']+=1;p=d.get(t-1);q=d.get(t+1)
        if p and f1(p['target_instruction'],r['target_instruction'])<.75: c['co cau truoc khac']+=1; c['  truoc cung la cham']+=p['action']['action_type']=='click'
        if q and f1(q['target_instruction'],r['target_instruction'])<.75: c['co cau sau khac']+=1; c['  sau cung la cham']+=q['action']['action_type']=='click'
print(c)
