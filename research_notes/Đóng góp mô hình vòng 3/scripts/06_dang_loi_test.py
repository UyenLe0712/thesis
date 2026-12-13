# Đếm tự động vài dạng lỗi trên test (không đọc ca): lặp lịch sử, "open app" ở bước chạm, bước đầu, câu chuẩn lặp nhiều chạm, màn quảng cáo...
import json,collections,re
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
kh=lambda r:(int(r['episode_id']),int(r['step_id']));ex=lambda r:int(r.get('executable',0) or 0)
nm=lambda s:' '.join(re.findall(r'[a-z0-9]+',(s or '').lower()))
T={kh(r):r for r in rd('harness/dg1_cache/test_ac/test.jsonl')}
G={kh(r):r for r in rd('runs/score_ceiling_human_raw.jsonl')};C={kh(r):r for r in rd('runs/grpo_spice/score_ck500_test_raw.jsonl')};S={kh(r):r for r in rd('runs/score_s1_seed101_raw.jsonl')}
K=sorted(G);A=[k for k in K if ex(G[k]) and not ex(C[k])];A6=[k for k in A if C[k].get('action_ok')]
def rep(k,s,w=3): h=[nm(x) for x in T[k]['history'][-w:]];return nm(s) in h and nm(s)!=''
print('cau ck500 lap lich su (3 cau cuoi): tat ca',sum(rep(k,C[k].get('sent')) for k in K),'trong do exec trung',sum(rep(k,C[k].get('sent')) and ex(C[k]) for k in K),'| trong 783',sum(rep(k,C[k].get('sent')) for k in A),'| trong 656',sum(rep(k,C[k].get('sent')) for k in A6))
print('cau CHUAN lap lich su',sum(rep(k,G[k]['sent']) for k in K),' chuan lap & chuan trung',sum(rep(k,G[k]['sent']) and ex(G[k]) for k in K))
print(' ck lap & chuan khong lap',sum(rep(k,C[k].get('sent')) and not rep(k,G[k]['sent']) for k in K),' chuan lap & ck khong lap',sum(rep(k,G[k]['sent']) and not rep(k,C[k].get('sent')) for k in K))
op=lambda s:bool(re.match(r'(open|launch|go to|start) (the )?.*\bapp(lication)?\b',nm(s)))
print('ck500 noi open app o buoc cham',sum(op(C[k].get('sent')) for k in K),'trung',sum(op(C[k].get('sent')) and ex(C[k]) for k in K),'trong 656',sum(op(C[k].get('sent')) for k in A6))
for lab,f in (('step0',lambda k:k[1]==0),('co lich su',lambda k:k[1]>0)):
    ks=[k for k in K if f(k)];print(lab,len(ks),'chuan',round(100*sum(ex(G[k]) for k in ks)/len(ks),1),'ck500',round(100*sum(ex(C[k]) for k in ks)/len(ks),1),'656:',sum(f(k) for k in A6))
# app đã thấy
for v in (True,False,None):
    ks=[k for k in K if G[k]['app_seen_in_train'] is v]; print('seen',v,len(ks),round(100*sum(ex(G[k]) for k in ks)/len(ks),1),round(100*sum(ex(C[k]) for k in ks)/len(ks),1)) if ks else None
g=[r['goal'] for r in T.values()];print('goal ket thuc',collections.Counter(x[-1:] for x in g).most_common(6))
print('goal ket thuc bang " ap"/" a"',sum(x.endswith(' ap') or x.endswith(' a') for x in g),len(g))
# phần tử vàng có trong tên do ck500 nêu? bước không chạm
