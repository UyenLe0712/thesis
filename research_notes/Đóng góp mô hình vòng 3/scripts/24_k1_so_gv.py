# GRPO ck500 và GV đã phạt câu "đúng nhưng sai thời điểm" tới đâu? (mẫu L1, 1.000 câu nhắc). Chỉ đọc dữ liệu L1 + công thức lợi thế như gv_a0.
import json,re,collections,statistics as st
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/19_du_lieu_k1.py').read().split("for loai in(")[0];exec(src)
D={d['key']:d for d in rd('runs/l1_loc/l1/diem.jsonl')};W=re.compile(r"[A-Za-z0-9'-]+");nw=lambda s:len(W.findall(s or ''))
def lt(r): m,s=sum(r)/len(r),st.stdev(r);return [(x-m)/(s+1e-4) for x in r]
R=collections.defaultdict(list);nh=collections.Counter()
for m in M:
    if m['action_type'] not in('click','long_press'): continue
    e,t=map(int,m['key'].split('_'));U={u['s']:u['spice'] for u in D[m['key']]['ung_vien']};g=nw(m['gold'])
    f=lambda s:U.get((s or '').strip(),0)-.02*max(0,nw(s)-g-3)
    L=[lop(e,t,s) for s in m['mau']];a=lt([f(s) for s in m['mau']]);b=lt([f(s) for s in m['mau'][:7]]+[1.])
    for l,x,s in zip(L,a,m['mau']): R['ck500 '+('sai thoi diem' if l in('truoc','sau') else l)].append(x);R['spice '+('sai thoi diem' if l in('truoc','sau') else l)].append(f(s))
    for l,x in zip(L[:7],b): R['GV '+('sai thoi diem' if l in('truoc','sau') else l)].append(x)
    n=sum(l in('truoc','sau') for l in L);nh['>=1']+=n>=1;nh['>=4/8']+=n>=4;nh['ca 8']+=n==8;nh['co loi the duong cho cau sai thoi diem (ck500)']+=any(x>0 and l in('truoc','sau') for l,x in zip(L,a));nh['(GV)']+=any(x>0 and l in('truoc','sau') for l,x in zip(L[:7],b))
for k,v in R.items(): print(k,len(v),'TB',round(sum(v)/len(v),3),'ti le >0',round(sum(x>0 for x in v)/len(v),3))
print(dict(nh))
