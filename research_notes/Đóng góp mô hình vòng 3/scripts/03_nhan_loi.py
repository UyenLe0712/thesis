# Nhãn nguyên nhân do trợ lý xem ảnh 81/81 bước val C1 (S1 greedy đúng loại thao tác, exec = 0). Một người gán, không có người thứ hai.
import json,collections,math,sys
L=dict(
A=[1,6,8,14,19,22,23,35,37,50,61,64,66,73,78,79],          # hiểu sai bước kế tiếp
B=[34,49,51],                                              # đúng phần tử, gọi tên mơ hồ
C=[5,10,11,26,27,29,30,32,33,43,45,53,60,62,63,71,75],     # nhiều phần tử đều hợp lý
D=[2,3,4,9,12,13,15,17,18,20,21,24,25,28,31,36,38,39,40,41,44,46,47,48,52,54,55,56,57,58,59,65,67,72,74,76,80], # câu đúng, bộ trỏ/tiêu chí không nhận
E=[0,7,16,42,68,69,70,77])                                 # nhãn lệch: điểm vàng không khớp câu chuẩn, hoặc một câu chuẩn cho nhiều lần chạm
lap=[1,27,37,42,61,73,79]; moapp=[19,22,61,79]             # phụ: lặp lại câu trong lịch sử; "open app" khi app đã mở
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
ex=lambda r:int(r.get('executable',0) or 0)
S=[{(r['episode_id'],r['step_id']):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)]
loi=[k for k,r in S[0].items() if not ex(r) and r.get('action_ok')]
nh={i:c for c,v in L.items() for i in v}; assert len(nh)==81==len(loi)
def wil(x,n,z=1.96):
    p=x/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d;return 100*(c-h),100*(c+h)
norm=lambda s:' '.join(s.lower().replace('.',' ').split())
# người nghe Qwen-3B gốc trên câu chuẩn (có sẵn từ cổng L0)
out=[]
print('nhom n % KTC95 | diem exec val | mau trung>=1 | cau trung cau chuan | D.disk trung')
for c in 'ABCDE':
    ks=[loi[i] for i in L[c]];n=len(ks)
    tr=sum(any(ex(S[j][k]) for j in range(1,9) if k in S[j]) for k in ks)
    tg=sum(norm(S[0][k]['sent'])==norm(S[0][k]['gold_instruction']) for k in ks)
    dk=sum(bool(S[0][k]['hit_disk']) for k in ks)
    print(c,n,round(100*n/81,1),[round(x,1) for x in wil(n,81)],round(100*n/249,1),tr,tg,dk)
for i,k in enumerate(loi): out.append(dict(i=i,episode_id=k[0],step_id=k[1],nhan=nh[i],lap_lich_su=i in lap,mo_app=i in moapp))
json.dump(out,open("research_notes/Đóng góp mô hình vòng 3/nhan_loi_val.json",'w'),ensure_ascii=False,indent=0)
