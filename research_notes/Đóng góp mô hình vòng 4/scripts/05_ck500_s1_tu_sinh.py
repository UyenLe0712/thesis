# ck500 − S1 trên toàn bộ 6.958 bước khi lịch sử là câu tự sinh; KTC95 bootstrap cụm tác vụ.
src=open('research_notes/Đóng góp mô hình vòng 4/scripts/04_man_co_doi.py',encoding='utf8').read()
L=src.split('\n');exec('\n'.join(l for l in L[:L.index(next(x for x in L if x.startswith('def anh')))]));K=sorted(T)
exec('\n'.join(l for l in L if l.startswith(('ep=sorted','def ktc','body='))));R={}
for nh in CU:
    ns=dict(globals());ns['nh']=nh;exec("if 1:"+body,ns);R[nh]=(ns['g'],ns['s'])
print('ck500 − S1, lịch sử chuẩn ',ktc([R['ck500'][0][k]-R['s1'][0][k] for k in K]));print('ck500 − S1, lịch sử tự sinh',ktc([R['ck500'][1][k]-R['s1'][1][k] for k in K]))
for n in('s1','ck500'): print(n,'tự sinh − chuẩn',ktc([R[n][1][k]-R[n][0][k] for k in K]))
