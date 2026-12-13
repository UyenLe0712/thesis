# Nhánh khác cứu được bao nhiêu ở nhóm "câu đúng sai thời điểm", so với mức cứu nền ở nhóm lỗi còn lại? (phần vượt nền mới là tín hiệu riêng)
import json,collections,re
src=open('research_notes/Đóng góp mô hình vòng 3/scripts/15_man_giong_nhau.py').read().split("Z=collections")[0];exec(src)
Z=collections.defaultdict(list)
for k in G:
    if ex(G[k]) and not ex(C[k]): Z[lop(k,C[k].get('sent') or '')].append(k)
for n,x in X.items():
    if not x: continue
    r={l:sum(ex(x[k]) for k in ks)/len(ks) for l,ks in Z.items()}
    v=(r['truoc']-r['khac'])*len(Z['truoc'])+(r['sau']-r['khac'])*len(Z['sau'])
    print(n,{l:round(a,3) for l,a in r.items()},'vuot nen (buoc)',round(v,1),'=',round(100*v/4463,2),'diem')
