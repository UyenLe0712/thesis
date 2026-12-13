# Vẽ ảnh 81 bước val C1 (greedy S1 đúng loại thao tác, exec = 0): vàng = xanh lá, bộ trỏ theo câu greedy = đỏ, Qwen/UGround theo câu chuẩn = xanh dương (nếu có).
import json,sys,os,textwrap
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
rd=lambda p:[json.loads(l) for l in open(p,encoding='utf8')]
ex=lambda r:int(r.get('executable',0) or 0)
tr={(r['episode_id'],r['step_id']):r for r in rd('harness/dg1_cache/train_ac/train.jsonl')}
C={(r['episode_id'],r['step_id']):r for r in rd('runs/c1/c1_mau.jsonl')}
S=[{(r['episode_id'],r['step_id']):r for r in rd(f'runs/c1/exec8/c1score/score_k{i}_raw.jsonl')} for i in range(9)]
loi=[k for k,r in S[0].items() if not ex(r) and r.get('action_ok')]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()
W=520
def the(i,k):
    r=S[0][k];t=tr[k];im=Image.open('harness/dg1_cache/train_ac/'+t['image']).convert('RGB')
    w0,h0=r['wh'];s=W/w0;im=im.resize((W,int(h0*s)));d=ImageDraw.Draw(im)
    def m(p,c,kind):
        x,y=p[0]*s,p[1]*s
        if kind=='o': d.ellipse([x-17,y-17,x+17,y+17],outline=c,width=5)
        else: d.line([x-15,y-15,x+15,y+15],fill=c,width=5);d.line([x-15,y+15,x+15,y-15],fill=c,width=5)
    m(r['gold_xy'],(0,200,0),'o')
    if r.get('pred_xy'): m(r['pred_xy'],(255,0,0),'x')
    trung=[j for j in range(1,9) if k in S[j] and ex(S[j][k])]
    L=[f"#{i} ep{k[0]} s{k[1]}  mau trung {len(trung)}/8"]
    for a,b in (('GOAL',t['goal']),('HIST',' | '.join(h.strip() for h in t['history'][-5:])),('GOLD',r['gold_instruction']),('GREEDY',r['sent'])):
        L+=textwrap.wrap(f'{a}: {b}',56)
    if trung: L+=textwrap.wrap('TRUNG: '+S[trung[0]][k]['sent'],56)
    cv=Image.new('RGB',(W,im.height+330),'white');dd=ImageDraw.Draw(cv)
    for n,x in enumerate(L[:16]): dd.text((5,3+n*20),x,fill='black',font=F)
    cv.paste(im,(0,330)); return cv
for s in range(0,len(loi),3):
    ims=[the(s+j,k) for j,k in enumerate(loi[s:s+3])]
    H=max(i.height for i in ims);cv=Image.new('RGB',(W*len(ims)+10*(len(ims)-1),H),'gray');x=0
    for i in ims: cv.paste(i,(x,0));x+=W+10
    cv.save(f'{out}/sheet_{s//3:02d}.jpg',quality=82)
json.dump([list(k) for k in loi],open(f'{out}/loi.json','w')); print(len(loi))
