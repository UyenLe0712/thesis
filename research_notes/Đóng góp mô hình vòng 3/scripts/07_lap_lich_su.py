# Nếu câu greedy lặp lại câu trong lịch sử thì thay bằng câu của S1 khi lịch sử rỗng / nhánh khác: được bao nhiêu? (mô phỏng luật, 0 GPU)
import json,collections,re,math,glob
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
L=lambda p:{kh(r):r for r in rd(p)}
G=L('runs/score_ceiling_human_raw.jsonl');C=L('runs/grpo_spice/score_ck500_test_raw.jsonl');S=L('runs/score_s1_seed101_raw.jsonl')
R0=L('runs/h0/s1_rong_cn/score_s1_rong_test_raw.jsonl');B7=L('runs/qwen7b/test_25_10/score_qwen7b_test_raw.jsonl');B3=L('runs/score_base_raw.jsonl');K1=L('runs/h0/u_b/score_s1_k1_test_raw.jsonl')
K=sorted(G);n=len(K)
def rep(k,s,w): h=[nm(x) for x in T[k]['history'][-w:]];return nm(s)!='' and nm(s) in h
for w in (1,3,99):
  for ten,X in (('ck500',C),('S1',S)):
    ks=[k for k in K if rep(k,X[k].get('sent'),w)]
    b=sum(ex(X[k]) for k in ks)
    print(f'cua so {w} {ten}: lap {len(ks)} buoc, exec {b} ({100*b/len(ks):.1f}%); chuan {sum(ex(G[k]) for k in ks)}; thay bang: '+' '.join(f'{t} {sum(ex(Y[k]) for k in ks)-b:+d}' for t,Y in (('S1 lich su rong',R0),('7B',B7),('Base3B',B3))))
    sai=[k for k in ks if not rep(k,G[k]['sent'],w)]
    print(f'    lap sai (chuan khong lap) {len(sai)}: exec {sum(ex(X[k]) for k in sai)}, chuan trung {sum(ex(G[k]) for k in sai)}, S1 rong {sum(ex(R0[k]) for k in sai)}, 7B {sum(ex(B7[k]) for k in sai)}; lap dung {len(ks)-len(sai)}: exec {sum(ex(X[k]) for k in ks if k not in set(sai))}')
