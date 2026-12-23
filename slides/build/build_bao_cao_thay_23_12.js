// Deck báo cáo tiến độ cho thầy, 23/12/2026: so GRPO với các thuật toán RL và so phần thưởng.
// Dựng: node build_bao_cao_thay_23_12.js → ../BAO_CAO_THAY_23_12.pptx + ../KICH_BAN_BAO_CAO_THAY_23_12.md
// Số của lưới RL và lưới phần thưởng đọc thẳng từ report/RL_4_METRIC.md và report/334; các số khác ghi nguồn ngay tại slide.
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');
const pptx = new pptxgen();
pptx.defineLayout({ name: 'A43', width: 10, height: 7.5 });
pptx.layout = 'A43';
pptx.author = 'Le Doan Phuong Uyen';
pptx.title = 'Bao cao tien do luan van 23/12/2026';
pptx.lang = 'vi-VN';
const TOTAL = 19, CHINH = 16;   // 3 slide cuối ẩn

const W = 10, H = 7.5, TF = 'Cambria', MONO = 'Consolas';
const FOOTA='191132', FOOTB='25194B', FOOTC='4F417A', FOOTD='7A7099';
const WHITE='FFFFFF', INK='1A1A1A', GREY='5A5A66', LIGHT='F3F2F5', RULE='D9D6DF', HL='EDE7F6', OK='2E7D4F', BAD='B23A3A', AMBER='9A6A00';
let slide, PAGE = 0; const NOTES = [];

const vn = (v, d=2) => { const s = v.toFixed(d).replace('.', ','); return (Math.abs(v) < 0.5*10**-d ? (0).toFixed(d).replace('.', ',') : s).replace('-', '−'); };
function T(t,x,y,w,h,o={}){ slide.addText(t,Object.assign({x,y,w,h,fontFace:TF,fontSize:13,color:INK,margin:0,valign:'top',lineSpacingMultiple:1.12},o)); }
function R(x,y,w,h,fill,ln,lw){ slide.addShape('rect',{x,y,w,h,fill:{color:fill},line:ln?{color:ln,width:lw||1}:{color:fill,transparency:100}}); }
function L(x,y,w,h,c=RULE,lw=1,o={}){ const fh=w<0, fv=h<0||!!o.flipV; if(w<0){x+=w;w=-w;} if(h<0){y+=h;h=-h;} // kích thước âm làm PowerPoint không mở được tệp
  slide.addShape('line',{x,y,w,h,flipH:fh,flipV:fv,line:{color:c,width:lw,dashType:o.dash?'dash':'solid',endArrowType:o.arrow?'triangle':'none'}}); }
function B(x,y,w,h,t,o={}){ R(x,y,w,h,o.fill||WHITE,o.line||FOOTD); T(t,x+0.04,y,w-0.08,h,{align:'center',valign:'mid',fontSize:o.fs||11.5,bold:o.bold,color:o.color||INK,lineSpacingMultiple:1.0}); }
function note(t){ t=t.trim(); slide.addNotes(t); NOTES.push({ page: PAGE+1, title: curTitle, t }); }
let curTitle='';
function newSlide(title){ slide=pptx.addSlide(); slide.background={color:WHITE}; curTitle=title; R(0,0,W,0.58,FOOTB); T(title,0.30,0,9.4,0.58,{fontSize:18,bold:true,color:WHITE,valign:'mid'}); }
function foot(){ PAGE++; const y=H-0.26,h=0.26,o={fontSize:8,color:WHITE,align:'center',valign:'mid'};
  R(0,y,3,h,FOOTA);R(3,y,3.7,h,FOOTB);R(6.7,y,1.9,h,FOOTC);R(8.6,y,1.4,h,FOOTD);
  T('Luận văn thạc sĩ',0,y,3,h,{...o,fontFace:MONO,bold:true}); T('Phát sinh tự động hướng dẫn sử dụng phần mềm dựa trên LLM',3,y,3.7,h,o);
  T('Lê Đoàn Phương Uyên',6.7,y,1.9,h,o); T(PAGE>CHINH?`Dự phòng ${PAGE-CHINH}`:`${PAGE}/${CHINH}`,8.6,y,1.4,h,o); }

// ---------- Đọc số từ report ----------
const KHO=path.join(__dirname,'..','..'), doc=f=>fs.readFileSync(path.join(KHO,'report',f),'utf8');
const RL=doc('RL_4_METRIC.md'), R334=doc('334_BANG_KET_QUA_TONG_HOP.md');
function bang(src,a,b){ const i=src.indexOf('\n'+a), j=src.indexOf('\n'+b,i+3); if(i<0||j<0) throw new Error('không thấy mục '+a); const o={};
  src.slice(i,j).split('\n').filter(l=>l.startsWith('|')).forEach(l=>{ const c=l.replace(/^\||\|$/g,'').split('|').map(x=>x.replace(/\*\*|<\/?u>|<sup>.*?<\/sup>/g,'').trim()); if(!(c[0] in o)) o[c[0]]=c; }); return o; }
const b1=bang(RL,'### b1','### b2'), b2=bang(RL,'### b2','### b3'), b3=bang(RL,'### b3','### b4'), b4=bang(RL,'### b4','### b5'), b5=bang(RL,'### b5','### b6'), b6=bang(RL,'### b6','### b7');
const t21=bang(R334,'**Bảng 2.1','**Bảng 2.2'), t23=bang(R334,'**Bảng 2.3','b: xuất phát');
const so=s=>parseFloat(s.replace('−','-').replace(',','.'));
const ct95=s=>{ const m=s.match(/^([+−]?[\d,]+)(\*?) \[([+−]?[\d,]+); ([+−]?[\d,]+)\].*p=(\S+)$/); if(!m) throw new Error('ô lạ: '+s); return {t:m[1],d:so(m[1]),sig:!!m[2],lo:so(m[3]),hi:so(m[4]),kt:`${m[3]} đến ${m[4]}`,p:m[5]}; };
const GOC='GRPO lượt gốc', NHAN={'S1':'S1 (mốc)','SFT-cont':'SFT-cont (mốc)','GRPO A/A':'GRPO chạy lại','GRPO mu=2':'GRPO μ = 2','PPO lambda=1':'PPO λ = 1','PPO lambda=0.95':'PPO λ = 0,95','REINFORCE-EMA':'REINFORCE'};
const nh=t=>NHAN[t]||t;
const D3=JSON.parse(fs.readFileSync(path.join(__dirname,'d3_23_12.json'),'utf8'));   // tinh_d3_23_12.py
const CFG=Object.keys(b1).filter(k=>k!=='Cấu hình'&&k!=='---').sort((a,b)=>so(b1[b][2])-so(b1[a][2]))   // xếp theo Exec D.3;
if(CFG.length!==17) throw new Error('cần 17 cấu hình');

// Ngày công bố: lấy từ deck thuật toán (bản arXiv đầu tiên, đã kiểm tại arxiv.org 2/12/2026)
const PUB={}; for(const m of fs.readFileSync(path.join(__dirname,'build_rl_theo_do_moi.js'),'utf8').matchAll(/\{ten:'([^']*)',full:'[^']*',d:'([^']*)',hn:'([^']*)',src:'([^']*)',link:'([^']*)'/g)) PUB[m[1]]={d:m[2],hn:m[3],src:m[4],link:m[5]};
const GOCPUB=t=>/^GRPO/.test(t)?'GRPO':/^PPO/.test(t)?'PPO + GAE':t==='REINFORCE-EMA'?'REINFORCE':t;
const pub=t=>{ if(t==='S1'||t==='SFT-cont') return null; const q=PUB[GOCPUB(t)]; if(!q) throw new Error('thiếu ngày công bố: '+t); return q; };

// ---------- Bảng và biểu đồ khoảng ----------
// cols: bề rộng; rows: mảng ô (chuỗi hoặc {t,b,c,f}); hàng đầu là tiêu đề
function bangVe(x,y,cols,rows,o={}){ const h=o.h||0.4, hh=o.hh||h; let yy=y; const tw=cols.reduce((a,b)=>a+b,0);
  rows.forEach((r,i)=>{ const cao=i?(Array.isArray(h)?h[i-1]:h):hh; if(i===0) R(x,yy,tw,cao,FOOTB); else if(o.to&&o.to(i-1)) R(x,yy,tw,cao,HL);
    let xx=x; r.forEach((c,j)=>{ const q=typeof c==='string'?{t:c}:c; if(q.f) R(xx,yy,cols[j],cao,q.f);
      T(q.t,xx+0.08,yy,cols[j]-0.16,cao,{fontSize:i?(o.fs||13):(o.fsh||o.fs||13),bold:i===0||!!q.b,color:i===0?WHITE:(q.c||INK),align:(o.al||[])[j]||'left',valign:'mid',lineSpacingMultiple:1.02}); xx+=cols[j]; });
    if(i) L(x,yy+cao,tw,0,RULE,0.75); yy+=cao; }); return yy; }
// rows: {ten, d, lo, hi, kt, to}; trục từ a đến b
function rung(rows,o){ const {x0,x1,a,b,y,h}=o, X=v=>x0+(v-a)/(b-a)*(x1-x0), yb=y+rows.length*h;
  o.tick.forEach(v=>{ L(X(v),y-0.04,0,yb-y+0.08,v===0?FOOTB:RULE,v===0?1.5:0.75); T(v===0?'0':(v>0?'+':'')+vn(v,Number.isInteger(v)?0:1),X(v)-0.4,yb+0.06,0.8,0.24,{fontSize:11,align:'center',color:GREY}); });
  rows.forEach((r,i)=>{ const yy=y+i*h, m=yy+h/2; if(r.to) R(0.40,yy,9.2,h,HL); });
  L(X(0),y-0.04,0,yb-y+0.08,FOOTB,1.5);
  rows.forEach((r,i)=>{ const yy=y+i*h, m=yy+h/2, c=r.d===null?FOOTB:(r.lo>0?OK:(r.hi<0?BAD:GREY)); T(r.ten,0.48,yy,x0-0.55,h,{fontSize:o.fs||12.5,valign:'mid',bold:!!r.b}); 
    if(r.d===null){ slide.addShape('ellipse',{x:X(0)-0.07,y:m-0.07,w:0.14,h:0.14,fill:{color:FOOTB},line:{color:FOOTB}}); }
    else { L(X(r.lo),m,X(r.hi)-X(r.lo),0,c,2); slide.addShape('ellipse',{x:X(r.d)-0.06,y:m-0.06,w:0.12,h:0.12,fill:{color:c},line:{color:c}}); }
    T(r.exec,x1+0.12,yy,0.60,h,{fontSize:o.fs||12.5,valign:'mid',align:'right',bold:!!r.b}); T(r.d===null?'mốc so':r.t,x1+0.80,yy,0.95,h,{fontSize:o.fs||12.5,valign:'mid',align:'right',color:c,bold:r.d!==null&&c!==GREY}); }); }

// ---------- 1 · Bìa ----------
slide=pptx.addSlide(); slide.background={color:WHITE}; curTitle='Bìa';
R(0,0,W,0.66,FOOTA); T('ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  -  TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN',0,0,W,0.66,{fontSize:14,bold:true,color:WHITE,align:'center',valign:'mid'});
R(0.8,1.25,8.4,2.75,FOOTB);
T('Báo cáo tiến độ luận văn thạc sĩ',1.1,1.45,7.8,0.40,{fontSize:16,color:WHITE,valign:'mid'});
T('So sánh GRPO với các thuật toán học tăng cường và so sánh phần thưởng',1.1,1.95,7.8,1.0,{fontSize:26,bold:true,color:WHITE,valign:'mid'});
T('Đề tài: Phát sinh tự động hướng dẫn sử dụng phần mềm dựa trên LLM từ các trường hợp sử dụng và giao diện người dùng',1.1,3.10,7.8,0.70,{fontSize:14,color:WHITE,valign:'mid'});
T('Học viên thực hiện:',1.1,4.65,2.6,0.36,{fontSize:16}); T('Lê Đoàn Phương Uyên',3.7,4.65,5.5,0.36,{fontSize:16,bold:true});
T('Giáo viên hướng dẫn:',1.1,5.10,2.6,0.36,{fontSize:16}); T('TS. Nguyễn Hồng Bửu Long',3.7,5.10,5.5,0.36,{fontSize:16,bold:true});
T('Ngày 23 tháng 12 năm 2026',1.1,5.75,6,0.36,{fontSize:14,color:GREY});
note(`- Buổi này báo cáo hai việc thầy giao: so GRPO với các thuật toán RL khác, và so SPICE với các phần thưởng khác.
- Phần cuối là các câu cần thầy cho ý kiến.`);
foot();

// ---------- 2 · Việc thầy giao ----------
newSlide('Hai lưới so sánh đã có đủ số trên tập kiểm tra');
bangVe(0.40,0.95,[2.55,3.05,3.60],[['Việc được giao','Đã làm','Kết quả'],
 [{t:'So GRPO với các họ học tăng cường khác',b:true},'12 thuật toán, 15 lượt học, thêm 2 mốc không RL','GRPO lượt gốc có điểm cao nhất. SCST, PPO λ = 1 và CISPO thấp hơn nhưng chưa khác có ý nghĩa.'],
 [{t:'So SPICE với các độ đo khác làm phần thưởng',b:true},'7 phần thưởng khác, cùng thuật toán GRPO','Không phần thưởng nào hơn SPICE lượt gốc có ý nghĩa. chrF và ROUGE-L ngang SPICE.'],
 [{t:'Giải thích vì sao',b:true},'Lượt có điểm thưởng ngẫu nhiên, tách loại lỗi','Khi tráo điểm thưởng giữa các câu, GRPO không hơn S1.'],
 [{t:'Tìm thêm cách cải tiến',b:true},'Các hướng thử trong tháng 12','Chưa hướng nào vượt GRPO lượt gốc.']],{h:[1.15,1.15,1.15,0.95],hh:0.48,fs:14.5});
T('GRPO lượt gốc là lượt đang dùng trong luận văn, phần thưởng SPICE, Exec D.3 67,02. S1 là mô hình trước khi học tăng cường.',0.40,6.15,9.2,0.40,{fontSize:13.5,color:GREY,valign:'mid'});
note(`- Bảng này trả lời trước ba câu thầy hỏi hôm đầu tháng 11. Các slide sau đi vào từng hàng.
- Điểm yếu cần nói sớm: mỗi thuật toán mới học một lần, nên khoảng cách nhỏ chưa kết luận được.
- 12 thuật toán là GRPO, SCST, CISPO, PPO, DAPO, REINFORCE, Dr.GRPO, REINFORCE++, GSPO, RLOO, DPO trực tuyến và SAPO.`);
foot();

// ---------- 3 · Thiết kế ----------
newSlide('Các lượt học dùng chung mô hình, dữ liệu và phần thưởng');
{ const y=1.10,h=1.10; [['S1: đã học\ntheo câu mẫu',0.40,1.95,LIGHT],['Viết 8 câu cho\nmỗi màn hình',2.80,1.95,LIGHT],['Chấm SPICE\ntừng câu',5.20,1.75,LIGHT],['Thuật toán RL\ncập nhật mô hình',7.40,2.20,HL]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:b[3],fs:15,bold:true,line:b[3]===HL?FOOTC:FOOTD}));
  [[2.38,0.38],[4.78,0.38],[6.98,0.38]].forEach(a=>L(a[0],y+h/2,a[1],0,FOOTC,1.75,{arrow:true}));
  T('Phần thay đổi giữa các lượt',7.40,2.25,2.20,0.30,{fontSize:12,color:FOOTC,bold:true,align:'center'});
  bangVe(0.40,2.95,[3.0,6.2],[['Giữ giống nhau','Giá trị'],['Điểm xuất phát','S1, Qwen2.5-VL-3B đã học theo câu mẫu'],['Dữ liệu học','cùng 1.000 màn hình'],['Phần thưởng','SPICE, trừ điểm câu quá dài'],['Hạt giống','101, mỗi thuật toán một lượt'],['Tập kiểm tra','4.463 bước chạm của AndroidControl']],{h:0.48,fs:14.5});
  T('Riêng GRPO lượt gốc chạy bằng bộ mã trước đó. Lượt GRPO chạy lại dùng chung bộ mã với các thuật toán còn lại.',0.40,6.10,9.2,0.60,{fontSize:13.5,color:INK,valign:'mid'}); }
note(`- Mọi lượt đi từ cùng mô hình S1, cùng 1.000 màn hình, cùng phần thưởng.
- Số lần cập nhật khác nhau tuỳ thuật toán. Phần lớn là 500 lần. GSPO, CISPO, SAPO và GRPO μ bằng 2 cần 1.000 lần vì mỗi lô câu được dùng hai lần. PPO cũng 1.000 lần vì mỗi lần chỉ lấy một màn hình. REINFORCE++ dùng lô 64 câu nên 125 lần. Tổng số màn hình vẫn như nhau.
- Lượt gốc khác bộ mã, phiên bản thư viện và máy so với lưới. Vì vậy có thêm một lượt GRPO chạy lại bằng đúng bộ mã của lưới để kiểm tra.
- DAPO học nốt phần cuối trên Colab. DAPO và DPO trực tuyến chấm trên Colab, ở đó phép kiểm bộ chấm trùng 9 trên 10 bước, còn trên Kaggle trùng 10 trên 10.`);
foot();

// ---------- Thời điểm công bố ----------
newSlide('12 thuật toán đã so được công bố từ năm 1992 đến tháng 11/2025');
{ const ds=[...new Set(CFG.filter(t=>pub(t)).map(GOCPUB))]; if(ds.length!==12) throw new Error('cần 12 thuật toán');
  const kh=q=>{ const [m,y]=q.d.split('/').map(Number); return y*12+m; }; ds.sort((a,b)=>kh(PUB[b])-kh(PUB[a])||PUB[b].link.localeCompare(PUB[a].link));
  bangVe(0.40,0.80,[1.75,1.05,2.05,4.35],[['Thuật toán','Công bố','Nơi đăng','Bài gốc'],...ds.map(t=>[{t:t==='PPO + GAE'?'PPO':t,b:true},PUB[t].d,PUB[t].hn.replace('Tạp chí ',''),PUB[t].src.replace(/, "/,', “').replace(/"/,'”')])],{h:0.445,hh:0.40,fs:12,fsh:13,al:['left','center','left','left'],to:i=>ds[i]==='GRPO'});
  T('Tháng và năm là lúc có bản công khai đầu tiên. Ghi arXiv là chưa tìm thấy bản đăng ở hội nghị.',0.40,6.68,9.2,0.36,{fontSize:12,valign:'mid'}); }
note(`- Các thuật toán trải từ REINFORCE năm 1992 tới SAPO tháng 11 năm 2025.
- GRPO công bố tháng 2 năm 2024. Sáu thuật toán ra sau GRPO từ năm 2025 đều đã có trong lưới: REINFORCE++, DAPO, Dr.GRPO, CISPO, GSPO, SAPO.
- Ngày lấy theo bản arXiv đầu tiên nên có thể sớm hơn năm hội nghị.`);
foot();


// ---------- Exec D.3 tính thế nào ----------
newSlide('Exec D.3 đo tỉ lệ câu mà làm theo thì bấm đúng nút');
{ const y=0.90,h=0.95; [['Mô hình viết\ncâu hướng dẫn',0.40,2.10],['Bộ trỏ đọc câu,\nnhìn màn hình',3.95,2.10],['Chọn một\nđiểm chạm',7.50,2.10]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:LIGHT,fs:15,bold:true}));
  L(2.60,y+h/2,1.25,0,FOOTC,1.75,{arrow:true}); L(6.15,y+h/2,1.25,0,FOOTC,1.75,{arrow:true});
  T('Một bước được tính đúng khi đạt cả hai điều kiện',0.40,2.10,9.2,0.36,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
  const dot=(x,yy,c,d=0.16)=>slide.addShape('ellipse',{x:x-d/2,y:yy-d/2,w:d,h:d,fill:{color:c},line:{color:WHITE,width:0.75}}), PX=[0.40,5.10], PW=4.50, PY=2.55;
  PX.forEach((x,i)=>{ R(x,PY,PW,3.10,WHITE,RULE); T(['1. Đúng loại thao tác','2. Điểm chạm nằm trong khung của nút đích'][i],x+0.15,PY+0.08,PW-0.30,0.36,{fontSize:15,bold:true,color:FOOTC,valign:'mid'});
    T(['Bước cần chạm thì câu phải bảo chạm, và không ngược trạng thái bật tắt.','Khung lấy từ dữ liệu giao diện của AndroidControl.'][i],x+0.15,PY+2.32,PW-0.30,0.66,{fontSize:13.5,valign:'mid'}); });
  [['“Click on…”','đạt',OK],['“Swipe up…”','không đạt',BAD]].forEach((q,k)=>{ const yy=PY+0.66+k*0.80; B(PX[0]+0.35,yy,2.00,0.58,q[0],{fill:LIGHT,line:RULE,fs:14}); T(q[1],PX[0]+2.55,yy,1.5,0.58,{fontSize:14.5,bold:true,color:q[2],valign:'mid'}); });
  [['nút đích','đạt',OK,HL,FOOTC],['nút khác','không đạt',BAD,LIGHT,FOOTD]].forEach((q,k)=>{ const yy=PY+0.66+k*0.80; B(PX[1]+0.35,yy,2.00,0.58,'',{fill:q[3],line:q[4]}); T(q[0],PX[1]+0.47,yy,1.0,0.58,{fontSize:14,valign:'mid'}); dot(PX[1]+1.85,yy+0.30,q[2]); T(q[1],PX[1]+2.55,yy,1.5,0.58,{fontSize:14.5,bold:true,color:q[2],valign:'mid'}); });
  R(0.40,5.88,9.2,0.88,LIGHT); T('Exec D.3 là tỉ lệ bước đạt. GRPO lượt gốc: 2.991 trên 4.463 bước chạm, 67,02%.',0.60,5.88,8.8,0.88,{fontSize:15,bold:true,color:FOOTB,valign:'mid'}); }
note(`- Bộ trỏ là UGround-V1-2B, một mô hình có sẵn, đóng vai người làm theo câu. Bộ trỏ chỉ thấy câu và màn hình, không biết đáp án.
- Tiêu chí khung lấy từ Phụ lục D.3 của bài AndroidControl, NeurIPS 2024, nên gọi là D.3. Điều kiện đúng loại thao tác là phần đề tài thêm vào.
- 15 bước không có khung nên luôn tính là không đạt. Mẫu số vẫn là 4.463.
- Đề tài còn một độ đo chặt hơn là Exec-Voronoi, để trình bày ở buổi sau. Exec-Voronoi mới là độ đo chính đã chọn từ trước khi chạy. Nếu được hỏi thì mở các slide dự phòng.
- UGround có học trên AndroidControl và cùng họ Qwen với mô hình viết câu.`);
foot();

// ---------- 4 · Ví dụ ----------
newSlide('Một từ sai trong câu hướng dẫn làm người dùng bấm nhầm nút');
{ const ix=0.40,iy=1.00,iw=4.60,ih=4.60*620/1080,sc=iw/1080; slide.addImage({path:path.join(__dirname,'vd_redfin_ep19589_s10.png'),x:ix,y:iy,w:iw,h:ih}); slide.addShape('rect',{x:ix,y:iy,w:iw,h:ih,fill:{color:WHITE,transparency:100},line:{color:RULE,width:1}});
  const P=(px,py,c)=>slide.addShape('ellipse',{x:ix+px*sc-0.24,y:iy+(py-720)*sc-0.24,w:0.48,h:0.48,fill:{color:WHITE,transparency:100},line:{color:c,width:3}}); P(941,933,OK); P(941,1197,BAD);
  T('Tác vụ: tìm nhà 3 phòng ngủ trên Redfin',0.40,3.78,4.6,0.34,{fontSize:13.5,color:GREY,valign:'mid'});
  R(5.25,1.00,4.35,1.22,LIGHT); T([{text:'GRPO lượt gốc: ',options:{bold:true,color:OK}},{text:'“Add 3 beds”',options:{breakLine:true}},{text:'Bộ trỏ chạm dấu cộng của Beds, đúng nút.'}],5.42,1.00,4.05,1.22,{fontSize:15,valign:'mid'});
  R(5.25,2.36,4.35,1.22,LIGHT); T([{text:'S1: ',options:{bold:true,color:BAD}},{text:'“Add 3 baths”',options:{breakLine:true}},{text:'Bộ trỏ chạm dấu cộng của Baths, sai nút.'}],5.42,2.36,4.05,1.22,{fontSize:15,valign:'mid'});
  bangVe(0.40,4.35,[4.4,2.4,2.4],[['Cách chấm bước này','S1','GRPO lượt gốc'],['Đúng loại thao tác (chạm)','đạt','đạt'],['Điểm chạm nằm trong khung của nút đích',{t:'không đạt',c:BAD,b:true},'đạt'],[{t:'Exec D.3',b:true},{t:'không đạt',c:BAD,b:true},{t:'đạt',c:OK,b:true}]],{h:0.46,fs:14,al:['left','center','center']}); }
note(`- Đây là một bước thật trong tập kiểm tra. Câu chuẩn cũng là "Add 3 beds".
- Bộ trỏ là một mô hình độc lập, đọc câu hướng dẫn rồi chọn điểm chạm trên màn hình. Câu tốt thì bộ trỏ chạm đúng nút.
- Hai nút cách nhau 264 điểm ảnh, bằng 11% chiều cao màn hình. Câu của S1 chỉ sai một từ nhưng điểm chạm đã ra ngoài khung của nút đích.
- Ví dụ này chọn để minh hoạ, lượt SFT-cont cũng viết đúng bước này.`);
foot();

// ---------- 5 · Bốn nhóm độ đo ----------
newSlide('Bốn nhóm độ đo dùng để chấm lại toàn bộ các lượt');
bangVe(0.40,0.90,[2.00,5.10,2.10],[['Độ đo','Câu hỏi được trả lời','Vai trò'],
 [{t:'Exec D.3',b:true},'Câu đúng loại thao tác và điểm chạm nằm trong khung của nút đích?',{t:'Số chính buổi này',b:true,c:FOOTC}],
 [{t:'GA',b:true},'Điểm chạm có nằm trong khung của nút đích không? Bỏ qua câu bảo làm gì.','Thăm dò'],
 [{t:'F1 thao tác',b:true},'Câu bảo chạm, cuộn, gõ hay quay lại có đúng với nhãn?','Thăm dò'],
 [{t:'Lời văn',b:true},'Câu giống câu chuẩn tới đâu? BLEU-4, ROUGE-L, BERTScore','Độ đo phụ']],{h:0.66,hh:0.46,fs:14.5,to:i=>i===0});
T('GA khác Exec D.3 ở chỗ nào: một bước thật trong tập kiểm tra',0.40,4.22,9.2,0.34,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
bangVe(0.40,4.62,[3.00,2.20,2.00,1.00,1.00],[['Câu chuẩn','Câu của S1','Điểm bộ trỏ chạm','GA','Exec D.3'],['“click on the second product”','“scroll up”','trong khung',{t:'đạt',b:true,c:OK},{t:'không',b:true,c:BAD}]],{h:0.56,hh:0.44,fs:14,al:['left','left','left','center','center']});
T('Câu chuẩn chấm bằng cùng cách này được 83,82 Exec D.3, nên thang đo không chạm tới 100.',0.40,5.95,9.2,0.40,{fontSize:13.5,valign:'mid'});
note(`- GA chỉ hỏi bộ trỏ có chạm đúng chỗ không. Exec D.3 hỏi thêm câu có bảo đúng việc không, nên Exec D.3 luôn bằng hoặc thấp hơn GA.
- Ở ví dụ, bộ trỏ luôn phải chọn một điểm nên vẫn chạm trúng khung dù câu bảo cuộn. Người đọc câu đó sẽ cuộn chứ không chạm.
- GA và F1 thao tác thêm sau khi đã xem kết quả, nên chỉ là phân tích thăm dò. Bộ phân loại thao tác của F1 chưa được kiểm định bằng tay.
- F1 trên bước chạm gần như giống nhau ở mọi lượt, vì 4.446 trên 4.463 bước đều là chạm.
- Exec-Voronoi, độ đo chính đã chọn từ trước, để trình bày ở buổi sau.`);
foot();

// ---------- 6 · Bảng chính ----------
newSlide('GRPO lượt gốc có Exec D.3 và GA cao nhất');
{ const V=t=>[(pub(t)||{d:'-'}).d,b1[t][2],t===GOC?'mốc so':(z=>z.t+(z.sig?'*':''))(ct95(b4[t][3])),b1[t][1],b5[t][3],b6[t][1],b6[t][2],b6[t][3]];
  const mx=[1,3,4,5,6,7].reduce((m,k)=>(m[k]=Math.max(...CFG.map(t=>so(V(t)[k]))),m),{});
  const rows=[['Cấu hình','Công bố','Exec D.3','Chênh','GA','F1 chạm','BLEU-4','ROUGE-L','BERTScore'],...CFG.map(t=>[{t:nh(t),b:t===GOC},...V(t).map((x,k)=>k>0&&k!==2&&so(x)===mx[k]?{t:x,b:true,c:FOOTC}:x)])];
  bangVe(0.40,0.74,[1.75,0.95,1.05,0.95,0.80,0.90,0.85,0.95,1.00],rows,{h:0.325,hh:0.38,fs:12,fsh:11.5,al:['left',...Array(8).fill('center')],to:i=>CFG[i]===GOC});
  T('Đơn vị %. Chữ tím đậm là số cao nhất cột. Cột chênh so Exec D.3 với GRPO lượt gốc; dấu * là khoảng tin cậy 95% không chứa 0. SFT-cont là S1 học tiếp câu mẫu, không RL.',0.40,6.68,9.2,0.48,{fontSize:11.5,valign:'mid'}); }
note(`- GRPO lượt gốc cao nhất ở Exec D.3 và GA.
- Ở lời văn thì không lượt nào đứng đầu mọi cột. SCST cao nhất ở ROUGE-L và BERTScore, GRPO chạy lại cao nhất ở BLEU-4.
- SFT-cont là mốc quan trọng. Lượt này chỉ học tiếp câu mẫu trên cùng 1.000 màn hình và đạt 66,64, thấp hơn GRPO lượt gốc 0,38 điểm, chưa có ý nghĩa thống kê.
- Số cao nhất ở đây là trong 17 cấu hình của đề tài, không phải so với công trình khác.`);
foot();

// ---------- 7 · Rừng RL ----------
newSlide('SCST, PPO λ = 1 và CISPO chưa khác GRPO lượt gốc có ý nghĩa');
T('Chênh lệch Exec D.3 so với GRPO lượt gốc, kèm khoảng tin cậy 95%',0.48,0.70,6.9,0.32,{fontSize:13,bold:true,color:FOOTB,valign:'mid'}); T('Điểm',7.42,0.70,0.60,0.32,{fontSize:12,bold:true,align:'right',valign:'mid'}); T('Chênh',8.10,0.70,0.95,0.32,{fontSize:12,bold:true,align:'right',valign:'mid'});
rung(CFG.map(t=>t===GOC?{ten:nh(t),d:null,exec:b1[t][2],b:true,to:true}:Object.assign({ten:nh(t),exec:b1[t][2]},ct95(b4[t][3]))),{x0:2.45,x1:7.30,a:-2.7,b:0.6,y:1.08,h:0.318,tick:[-2,-1,0]});
T('Màu xám: khoảng tin cậy chứa 0. Màu đỏ: thấp hơn có ý nghĩa. p từng phép so chưa hiệu chỉnh cho nhiều lần so.',0.40,6.84,9.2,0.30,{fontSize:11.5,valign:'mid'});
note(`- Bốn hàng xám là SCST, PPO với λ bằng 1, CISPO và SFT-cont: chưa tách được khỏi GRPO lượt gốc.
- Theo Exec-Voronoi thì PPO với λ bằng 1 thấp hơn ở sát ranh giới, p bằng 0,058.
- Hàng GRPO chạy lại cũng màu đỏ. Cùng công thức mà vẫn thấp hơn, slide sau nói kỹ.
- Khoảng tin cậy lấy bằng bootstrap theo cụm ứng dụng, 10.000 lần.`);
foot();

// ---------- 8 · Hai lượt GRPO ----------
newSlide('Hai lượt GRPO cùng công thức đã lệch nhau 0,60 điểm');
{ const a=65.2,b=67.2,x0=0.80,x1=9.20,yy=2.75,X=v=>x0+(v-a)/(b-a)*(x1-x0), g=so(b1[GOC][2]), l=so(b1['GRPO A/A'][2]);
  T('Exec D.3 của 15 lượt RL, mỗi chấm là một lượt',0.40,0.90,9.2,0.36,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
  R(X(l),yy-0.62,X(g)-X(l),1.24,HL); L(x0,yy,x1-x0,0,GREY,1.25);
  [65.5,66,66.5,67].forEach(v=>{ L(X(v),yy+0.62,0,0.10,GREY,1); T(vn(v,1),X(v)-0.4,yy+0.74,0.8,0.26,{fontSize:12,align:'center',color:GREY}); });
  const dem={}; CFG.filter(t=>t!=='S1'&&t!=='SFT-cont').forEach(t=>{ const v=so(b1[t][2]), k=v.toFixed(2), n=(dem[k]=(dem[k]||0)+1)-1, G2=t===GOC||t==='GRPO A/A', r=G2?0.11:0.08; slide.addShape('ellipse',{x:X(v)-r,y:yy-r-n*0.20,w:2*r,h:2*r,fill:{color:G2?FOOTC:'B9B3C8'},line:{color:WHITE,width:0.75}}); });
  T('GRPO chạy lại\n'+b1['GRPO A/A'][2],X(l)-0.9,yy-1.22,1.8,0.54,{fontSize:13,bold:true,color:FOOTC,align:'center'}); T('GRPO lượt gốc\n'+b1[GOC][2],X(g)-0.9,yy-1.22,1.8,0.54,{fontSize:13,bold:true,color:FOOTC,align:'center'});
  T('SAPO\n'+b1['SAPO'][2],X(so(b1['SAPO'][2]))-0.6,yy-0.68,1.2,0.50,{fontSize:12,align:'center',color:GREY});
  const P=(y,t,s)=>{ R(0.40,y,9.2,0.72,LIGHT); T(t,0.60,y,3.0,0.72,{fontSize:15,bold:true,color:FOOTB,valign:'mid'}); T(s,3.65,y,5.80,0.72,{fontSize:14.5,valign:'mid'}); };
  P(4.20,'So với lượt gốc','11 trong 14 lượt RL còn lại thấp hơn có ý nghĩa, gồm cả lượt GRPO chạy lại.'); 
  P(5.02,'So với lượt chạy lại','Không lượt nào khác có ý nghĩa sau hiệu chỉnh Holm.');
  P(5.84,'Cách viết đề xuất','GRPO với SPICE thuộc nhóm dẫn đầu.'); }
note(`- Vùng tím là khoảng giữa hai lượt GRPO cùng công thức. Nhiều thuật toán rơi vào đúng khoảng này.
- Hai lượt khác bộ mã, phiên bản thư viện và máy, nên 0,60 điểm gồm cả ngẫu nhiên lẫn khác môi trường. Chưa tách được hai phần này.
- Hệ quả: khoảng cách cỡ nửa điểm giữa hai thuật toán, mỗi bên một lượt, chưa đủ để nói thuật toán nào hơn.
- Vì vậy luận văn nên viết GRPO thuộc nhóm dẫn đầu, không viết GRPO tốt nhất.`);
foot();

// ---------- Phần thưởng (d3_23_12.json) ----------
newSlide('Không phần thưởng nào hơn SPICE lượt gốc có ý nghĩa');
{ const g='ck500 (GRPO + SPICE)', H=(k,t)=>{ if(!k) return {ten:t,d:null,exec:b1[GOC][2],b:true,to:true}; const z=D3.so[k+' − '+g]; return {ten:t,exec:vn(z.diem),d:z.d,lo:z.lo,hi:z.hi,t:(z.d>=0?'+':'')+vn(z.d)}; };
  const K=[[null,'SPICE (lượt gốc)'],...[['GRPO + chrF','chrF'],['GRPO + ROUGE-L','ROUGE-L'],['GRPO + BLEU-4','BLEU-4'],['GRPO + BERTScore','BERTScore'],['GRPO + METEOR','METEOR'],['GRPO + CIDEr-D','CIDEr-D'],['GRPO + SPICE chạy lại (A/A)','SPICE (chạy lại)'],['GRPO + SPIDEr','SPIDEr (CIDEr-D và SPICE)'],['xao101 (SPICE ghép ngẫu nhiên)','SPICE ghép ngẫu nhiên']]];
  T('Chênh lệch Exec D.3 so với SPICE lượt gốc, cùng thuật toán GRPO, cùng đi từ S1',0.48,0.72,7.0,0.32,{fontSize:13,bold:true,color:FOOTB,valign:'mid'}); T('Điểm',7.62,0.72,0.60,0.32,{fontSize:12,bold:true,align:'right',valign:'mid'}); T('Chênh',8.30,0.72,0.95,0.32,{fontSize:12,bold:true,align:'right',valign:'mid'});
  rung(K.map(k=>H(...k)),{x0:3.05,x1:7.50,a:-2.5,b:1.4,y:1.12,h:0.40,fs:13,tick:[-2,-1,0,1]});
  T('Đi từ SFT-cont thay vì S1',0.48,5.56,6,0.30,{fontSize:13,bold:true,color:FOOTB,valign:'mid'});
  rung([H('SPICE-MATCH ck400','SPICE'),H('SA-SPICE-v3 ck400','SPICE, chrF và thao tác')],{x0:3.05,x1:7.50,a:-2.5,b:1.4,y:5.88,h:0.40,fs:13,tick:[-2,-1,0,1]}); }
note(`- chrF và ROUGE-L cùng 67,04, BLEU-4 67,02, gần như trùng SPICE lượt gốc.
- CIDEr-D, SPIDEr và lượt SPICE chạy lại thấp hơn có ý nghĩa.
- So với lượt SPICE chạy lại, cùng bộ mã, thì ROUGE-L cao hơn 0,63 điểm, khoảng tin cậy từ 0,07 đến 1,17, chưa hiệu chỉnh cho nhiều lần so. Nên không viết SPICE là phần thưởng tốt nhất.
- Phần thưởng ghép gồm SPICE, chrF và loại thao tác được 67,56, hơn lượt gốc 0,54 điểm nhưng khoảng tin cậy còn chứa 0. Hai lượt dưới đi từ SFT-cont và học trên 1.000 màn hình khác, nên không so ngang với các hàng trên. Ở bước quay lại, tỉ lệ đúng của lượt ghép giảm từ 71,1 của SFT-cont xuống 58,5.`);
foot();

// ---------- 10 · Tách lỗi (report/320 §14.5, §36) ----------
newSlide('Điểm thưởng ngẫu nhiên không giúp mô hình tốt hơn S1');
{ T('Số bước đạt Exec D.3 tăng thêm so với S1, trên 4.463 bước chạm',0.40,0.80,9.2,0.34,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
  const q=(t,k)=>[t,...D3.ra[k].d3], rows=[q('GRPO, thưởng ROUGE-L','GRPO + ROUGE-L'),q('GRPO lượt gốc','ck500 (GRPO + SPICE)'),q('SCST','SCST + SPICE'),q('SFT-cont, không RL','SFT tiếp (= SFT-cont)'),q('GRPO chạy lại','GRPO + SPICE chạy lại (A/A)'),q('SPICE ghép ngẫu nhiên','xao101 (SPICE ghép ngẫu nhiên)')], x0=3.20, sc=5.2/75;
  R(x0,1.26,0.22,0.22,FOOTC); T('sửa đúng loại thao tác',x0+0.30,1.20,2.2,0.34,{fontSize:13,valign:'mid'}); R(x0+2.65,1.26,0.22,0.22,'B9A9DA'); T('chọn đúng phần tử',x0+2.95,1.20,2.2,0.34,{fontSize:13,valign:'mid'});
  rows.forEach((r,i)=>{ const y=1.72+i*0.54; T(r[0],0.40,y,2.7,0.42,{fontSize:14.5,valign:'mid',bold:r[0]==='GRPO lượt gốc'}); if(r[1]>0){ R(x0,y,r[1]*sc,0.42,FOOTC); T('+'+r[1],x0,y,r[1]*sc,0.42,{fontSize:13,color:WHITE,align:'center',valign:'mid'}); R(x0+r[1]*sc,y,r[2]*sc,0.42,'B9A9DA'); T('+'+r[2],x0+r[1]*sc,y,r[2]*sc,0.42,{fontSize:13,align:'center',valign:'mid'}); T('+'+(r[1]+r[2]),x0+(r[1]+r[2])*sc+0.10,y,0.7,0.42,{fontSize:14.5,bold:true,valign:'mid'}); } else T('+'+(r[1]+r[2])+' (loại thao tác '+String(r[1]).replace('-','−')+', phần tử +'+r[2]+')',x0+0.10,y,4.5,0.42,{fontSize:14.5,bold:true,valign:'mid',color:BAD}); });
  L(x0,1.66,0,3.24,GREY,1);
  R(0.40,5.18,4.50,1.50,LIGHT); T([{text:'Lượt ghép ngẫu nhiên',options:{bold:true,color:FOOTC,breakLine:true}},{text:'Giữ nguyên GRPO nhưng tráo điểm SPICE giữa các mẫu. Được 65,58, không khác S1 (65,49) có ý nghĩa.'}],0.58,5.18,4.15,1.50,{fontSize:14.5,valign:'mid'});
  R(5.10,5.18,4.50,1.50,LIGHT); T([{text:'Phần chọn đúng phần tử',options:{bold:true,color:FOOTC,breakLine:true}},{text:'Lượt gốc thêm 30 bước, lượt chạy lại chỉ thêm 11. Lợi thế này chưa lặp lại được.'}],5.28,5.18,4.15,1.50,{fontSize:14.5,valign:'mid'}); }
note(`- Đây là phần trả lời câu hỏi vì sao.
- Lượt ghép ngẫu nhiên chạy đúng vòng lặp RL nhưng điểm không ứng với câu. Mô hình không tốt lên, nên mức tăng không tự có từ vòng lặp.
- Phần sửa loại thao tác lặp lại ở cả ba lượt GRPO với SPICE, từ 30 đến 40 bước. SFT-cont không dùng RL cũng sửa được 41 bước, nên phần này không riêng của RL.
- Phần chọn đúng phần tử thì lượt gốc thêm 30 bước, lượt chạy lại 11, hạt giống thứ hai 7. Vì vậy lợi thế này chỉ xem là manh mối.`);
foot();


// ---------- 12 · Bước không chạm (report/320 §37) ----------
newSlide('Cả ba lượt học thêm dưới đây đều kém S1 ở bước cuộn');
{ T('Tỉ lệ câu đúng loại thao tác (%), trên 2.495 bước không chạm',0.40,0.76,9.2,0.34,{fontSize:14.5,bold:true,color:FOOTB,valign:'mid'});
  const lab=['Toàn bộ','Cuộn','Quay lại'], S=[['S1',[85.97,83.97,72.96],'B9B3C8'],['SFT-cont',[84.49,76.56,70.74],FOOTD],['GRPO lượt gốc',[84.29,77.75,67.04],FOOTB],['DPO trực tuyến',[85.45,79.47,76.30],'B9A9DA']];
  S.forEach((q,k)=>{ const x=1.55+k*1.85; R(x,1.26,0.20,0.20,q[2]); T(q[0],x+0.27,1.18,1.55,0.36,{fontSize:13,valign:'mid'}); });
  L(0.40,4.05,9.2,0,GREY,1);
  lab.forEach((t,g)=>{ const gx=0.65+g*3.05; S.forEach((q,k)=>{ const v=q[1][g], h=v/100*2.55, x=gx+k*0.66; R(x,4.05-h,0.60,h,q[2]); T(vn(v,1),x-0.05,4.05-h-0.26,0.70,0.24,{fontSize:12,align:'center',valign:'mid'}); }); T(t,gx,4.10,2.58,0.32,{fontSize:14,align:'center',valign:'mid'}); });
  bangVe(0.40,4.65,[3.2,3.0,3.0],[['Chênh so với S1','Toàn bộ','Cuộn'],['SFT-cont, không RL','−1,48 (−2,45 đến −0,55)','−7,42 (−9,59 đến −5,43)'],['GRPO lượt gốc','−1,68 (−2,76 đến −0,62)','−6,23 (−8,30 đến −4,31)'],['DPO trực tuyến','−0,52 (−1,39 đến +0,37)','−4,50 (−6,17 đến −2,99)']],{h:0.42,fs:13.5,al:['left','center','center']});
  T('Còn thiếu số cho GRPO chạy lại, REINFORCE, SCST, RLOO và hai lượt PPO vì chưa sinh câu ở các bước này.',0.40,6.52,9.2,0.50,{fontSize:13,valign:'mid'}); }
note(`- SFT-cont không dùng RL mà vẫn giảm ở bước cuộn, nên phần giảm này nhiều khả năng đến từ việc học thêm trên 1.000 màn hình, trong đó phần lớn là bước chạm. Đây là suy luận, chưa kiểm riêng.
- Trong các lượt RL đã đo, DPO trực tuyến, GSPO và lô 128 không khác S1 có ý nghĩa ở số toàn bộ, nhưng bước cuộn vẫn giảm. GRPO μ bằng 2 là lượt duy nhất không giảm rõ ở bước cuộn.
- Đây là hạn chế phải ghi trong luận văn. Muốn bổ sung sáu cấu hình còn thiếu thì cần máy GPU.
- Số SFT-cont ở đây là lần đo lại ngày 9/12, lệch nhẹ với bảng tổng hợp vì sinh câu lại không trùng hoàn toàn.`);
foot();

// ---------- 13 · Hướng đã thử (report/320 §38, §39, §40, §42) ----------
newSlide('Các hướng thử trong tháng 12 chưa vượt GRPO lượt gốc');
bangVe(0.40,0.90,[3.55,1.35,1.50,2.80],[['Hướng thử','Exec D.3','So lượt gốc','Nhận xét'],
 ['Thêm câu chuẩn vào mỗi nhóm 8 câu của GRPO',{t:'66,21',b:true},'−0,81*','Gần bằng lượt GRPO chạy lại'],
 ['Tăng lô học lên 128 câu',{t:'66,23',b:true},'−0,78*','Mô hình thay đổi rất ít so với S1'],
 ['Lọc câu bằng một mô hình người nghe rồi học tiếp',{t:'65,83',b:true},'−1,19*','Thấp hơn cách lọc bằng SPICE (66,57)'],
 ['Viết lại lịch sử thao tác từ hai màn hình liền nhau','không chấm','','Chưa đạt mức đặt ra trên tập phát triển']],{h:0.76,hh:0.48,fs:14,al:['left','center','center','left']});
R(0.40,4.75,9.2,1.70,LIGHT);
T([{text:'Lịch sử các bước trước ảnh hưởng lớn tới S1',options:{bold:true,color:FOOTC,breakLine:true}},{text:'Exec D.3 khi lịch sử là câu chuẩn: 65,49. Lịch sử do mô hình tự viết: 61,08. Không có lịch sử: 44,81.',options:{breakLine:true}},{text:'Khi dùng lịch sử tự viết, GRPO lượt gốc vẫn hơn S1 1,30 điểm trên bước chạm.'}],0.60,4.75,8.8,1.70,{fontSize:14.5,valign:'mid'});
note(`- Dấu sao nghĩa là khoảng tin cậy không chứa 0.
- Ba hướng đầu đã chấm trên tập kiểm tra và đều thấp hơn lượt gốc có ý nghĩa. Hướng thứ tư dừng ở tập phát triển.
- Thí nghiệm lịch sử cho thấy mô hình dựa nhiều vào các bước trước. Số 1,30 có khoảng tin cậy từ 0,32 đến 2,31.
- Tính trên mọi bước, gồm cả không chạm, thì với lịch sử tự viết GRPO lượt gốc chưa hơn S1.`);
foot();

// ---------- 14 · Vì sao ----------
newSlide('Vì sao giữ GRPO với phần thưởng SPICE');
bangVe(0.40,0.95,[2.60,6.60],[['Câu hỏi','Trả lời từ số đo'],
 [{t:'Vì sao GRPO?',b:true},'Điểm cao nhất trong 15 lượt RL. SCST, PPO λ = 1 và CISPO chưa khác GRPO có ý nghĩa. Các thuật toán mới hơn như GSPO và SAPO không cho điểm cao hơn.'],
 [{t:'Vì sao SPICE?',b:true},'Ngang chrF, ROUGE-L và BLEU-4 khi làm phần thưởng. Đã có tiền lệ dùng SPICE làm phần thưởng ở bài SPIDEr, ICCV 2017.'],
 [{t:'Nội dung điểm thưởng có tác dụng không?',b:true},'Có. GRPO lượt gốc hơn S1 1,52 điểm. Khi tráo điểm thưởng thì không còn hơn S1.'],
 [{t:'Điều chưa nói được',b:true,c:BAD},'Chưa nói được GRPO hay SPICE là tốt nhất, và chưa nói được RL hơn việc học tiếp câu mẫu.']],{h:1.08,hh:0.48,fs:14.5});
note(`- Hai hàng đầu là câu trả lời cho câu hỏi của thầy hồi đầu tháng 11.
- Phần thưởng SPICE không dùng bộ trỏ, nên cách chấm vẫn độc lập với cách học.
- Hai lý do khiến GSPO và SAPO không có lợi ở đây là suy luận: mô hình nhỏ và câu chỉ khoảng mười từ, trong khi hai bài đó nhắm tới mô hình lớn và câu dài.
- Hàng cuối nói thẳng giới hạn, tránh bị hỏi ngược khi bảo vệ.
- Hạt giống thứ hai của GRPO với SPICE được 66,55, hơn S1 cùng hạt giống 0,45 điểm, chưa có ý nghĩa.`);
foot();

// ---------- 15 · Xin ý kiến ----------
newSlide('Những điểm cần xin ý kiến');
bangVe(0.40,0.95,[4.40,4.80],[['Câu hỏi','Đề xuất'],
 ['Kết luận về GRPO nên viết ở mức nào?','“GRPO với SPICE thuộc nhóm dẫn đầu”, kèm số của lượt chạy lại'],
 ['Có nên dùng Exec D.3 làm số chính trong luận văn không?','Có tiền lệ từ bài AndroidControl. Độ đo chặt hơn là Exec-Voronoi báo kèm, trình bày ở buổi sau'],
 ['Có cần chạy thêm hạt giống không?','Nếu cần thì ưu tiên GRPO, SCST và SFT-cont, là ba lượt cần tách nhất'],
 ['Có cần đo nốt bước không chạm cho sáu cấu hình còn thiếu?','Nên đo, vì bước cuộn là chỗ mô hình giảm rõ nhất'],
 ['Hai lưới so sánh đã đủ để đưa vào luận văn chưa?','Đưa vào chương kết quả, kèm số của lượt GRPO chạy lại']],{h:0.92,hh:0.48,fs:14.5});
note(`- Câu quan trọng nhất là câu thứ ba, vì chạy thêm hạt giống tốn máy và thời gian nhất.
- Nếu thầy thấy hai lưới đã đủ thì việc tiếp theo là viết vào luận văn.
- Đổi số chính từ Exec-Voronoi sang Exec D.3 là đổi sau khi đã có kết quả, nên phải nói rõ trong luận văn. Hai độ đo cho cùng hướng kết luận.
- Trên tác vụ S1 chưa gặp, SFT-cont đã tăng 3,50 trong mức 4,58 điểm, nên phải sửa cách diễn giải con số đó. Phần này chỉ có số Exec-Voronoi, nằm ở slide dự phòng 3.
- Lịch bảo vệ hiện dự kiến tháng 3 năm 2027.`);
foot();

// ---------- Exec tính thế nào ----------
newSlide('Dự phòng: cách tính Exec-Voronoi'); slide.hidden=true;
{ const y=0.90,h=0.95; [['Mô hình viết\ncâu hướng dẫn',0.40,2.10],['Bộ trỏ đọc câu,\nnhìn màn hình',3.95,2.10],['Chọn một\nđiểm chạm',7.50,2.10]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:LIGHT,fs:15,bold:true}));
  L(2.60,y+h/2,1.25,0,FOOTC,1.75,{arrow:true}); L(6.15,y+h/2,1.25,0,FOOTC,1.75,{arrow:true});
  T('Một bước được tính đúng khi đạt cả ba điều kiện',0.40,2.10,9.2,0.36,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
  const dot=(x,yy,c,d=0.15)=>slide.addShape('ellipse',{x:x-d/2,y:yy-d/2,w:d,h:d,fill:{color:c},line:{color:WHITE,width:0.75}}), PX=[0.40,3.55,6.70], PW=2.90, PY=2.55;
  PX.forEach((x,i)=>{ R(x,PY,PW,3.30,WHITE,RULE); T(['1. Đúng loại thao tác','2. Chạm đủ gần','3. Gần nút đích nhất'][i],x+0.12,PY+0.06,PW-0.24,0.34,{fontSize:14,bold:true,color:FOOTC,valign:'mid'});
    T(['Câu bảo chạm, và không ngược trạng thái bật tắt.','Lệch điểm chuẩn tối đa 14% chiều rộng và 14% chiều cao màn hình.','Không nút nào khác gần điểm chạm hơn nút đích.'][i],x+0.12,PY+2.45,PW-0.24,0.78,{fontSize:12.5,valign:'mid'}); });
  // 1: hai câu
  [['“Click on…”','đạt',OK],['“Swipe up…”','không đạt',BAD]].forEach((q,k)=>{ const yy=PY+0.72+k*0.80; B(PX[0]+0.15,yy,1.45,0.56,q[0],{fill:LIGHT,line:RULE,fs:12.5}); T(q[1],PX[0]+1.72,yy,1.10,0.56,{fontSize:13.5,bold:true,color:q[2],valign:'mid'}); });
  // 2: màn hình 9:20 và khung ±14%
  { const sh=1.90, sw=sh*1080/2400, sx=PX[1]+(PW-sw)/2, sy=PY+0.48, gx=sx+0.52*sw, gy=sy+0.45*sh; R(sx,sy,sw,sh,LIGHT,FOOTD); R(gx-0.14*sw,gy-0.14*sh,0.28*sw,0.28*sh,HL,FOOTC); dot(gx,gy,FOOTC); dot(gx+0.07*sw,gy+0.09*sh,OK,0.12); dot(gx-0.10*sw,gy+0.34*sh,BAD,0.12);
    T('đạt',sx+sw+0.08,gy+0.09*sh-0.13,0.6,0.26,{fontSize:12,bold:true,color:OK,valign:'mid'}); T('không đạt',sx+sw+0.08,gy+0.34*sh-0.13,0.95,0.26,{fontSize:12,bold:true,color:BAD,valign:'mid'}); T('điểm chuẩn',sx-0.98,gy-0.13,0.92,0.26,{fontSize:12,color:FOOTC,align:'right',valign:'mid'}); }
  // 3: hai nút, đường chia đôi
  { const x=PX[2]+0.35, w=1.35, y1=PY+0.60, y2=PY+1.62, bh=0.56, m=(y1+y2+bh)/2; B(x,y1,w,bh,'',{fill:HL,line:FOOTC}); B(x,y2,w,bh,'',{fill:LIGHT,line:FOOTD}); T('nút đích',x+0.08,y1,0.8,bh,{fontSize:12,valign:'mid'}); T('nút khác',x+0.08,y2,0.8,bh,{fontSize:12,valign:'mid'}); L(PX[2]+0.15,m,PW-0.30,0,GREY,1.25,{dash:true}); dot(x+1.10,y1+0.36,OK,0.14); dot(x+1.10,y2+0.20,BAD,0.14); T('đạt',x+w+0.10,y1,0.9,bh,{fontSize:12,bold:true,color:OK,valign:'mid'}); T('không đạt',x+w+0.10,y2,0.95,bh,{fontSize:12,bold:true,color:BAD,valign:'mid'}); }
  R(0.40,6.05,9.2,0.88,LIGHT); T('Exec-Voronoi là tỉ lệ bước đạt. GRPO lượt gốc: 2.707 trên 4.463 bước chạm, 60,65%.',0.60,6.05,8.8,0.88,{fontSize:15,bold:true,color:FOOTB,valign:'mid'}); }
note(`- Bộ trỏ là UGround-V1-2B, một mô hình có sẵn, đóng vai người làm theo câu. Bộ trỏ chỉ thấy câu và màn hình, không biết đáp án.
- Điểm chuẩn là chỗ người dùng thật đã chạm trong AndroidControl.
- Điều kiện hai một mình thì quá rộng, vì hai nút cạnh nhau có thể cùng nằm trong khung 14%. Điều kiện ba chặn trường hợp đó.
- Điều kiện ba chia màn hình theo ô Voronoi, nên độ đo có tên Exec-Voronoi. Vị trí của nút đích lấy bằng chính điểm người dùng đã chạm.
- UGround có học trên AndroidControl và cùng họ Qwen với mô hình viết câu. Đổi sang UI-Venus và Phi-4 thì GRPO lượt gốc vẫn hơn S1.`);
foot();

// ---------- 16 · Dự phòng ----------
newSlide('Dự phòng: chênh so với GRPO lượt gốc ở ba độ đo vị trí'); slide.hidden=true;
{ const o=(b,t)=>{ if(t===GOC) return 'mốc so'; const z=ct95(b[t][3]); return {t:`${z.t}${z.sig?'*':''} (${z.kt})`,c:z.sig?BAD:INK}; };
  bangVe(0.40,0.74,[2.00,2.40,2.40,2.40],[['Cấu hình','Exec D.3','Exec-Voronoi','GA'],...CFG.map(t=>[{t:nh(t),b:t===GOC},o(b4,t),o(b2,t),o(b3,t)])],{h:0.325,hh:0.38,fs:12,al:['left','center','center','center'],to:i=>CFG[i]===GOC});
  T('Trong ngoặc là khoảng tin cậy 95%. Dấu * là khoảng tin cậy không chứa 0.',0.40,6.72,9.2,0.36,{fontSize:11.5,valign:'mid'}); }
note(`- Mở khi thầy hỏi kết quả có đổi theo độ đo không.
- SCST, CISPO và SFT-cont không khác lượt gốc ở cả ba độ đo. PPO với λ bằng 1 không khác ở GA và Exec D.3.`);
foot();

// ---------- 11 · ACU (report/320 §41, report/334 §10) ----------
newSlide('Dự phòng: tác vụ S1 chưa gặp, chấm bằng Exec-Voronoi'); slide.hidden=true;
{ T('Exec-Voronoi trên 1.484 bước chạm của các tác vụ không có trong dữ liệu học của S1',0.40,0.80,9.2,0.34,{fontSize:14.5,bold:true,color:FOOTB,valign:'mid'});
  const rows=[['Câu chuẩn',71.70,'D9D6DF'],['GRPO lượt gốc',56.74,FOOTC],['GRPO chạy lại',56.27,FOOTC],['SFT-cont, không RL',55.66,FOOTD],['S1',52.16,FOOTD],['SPICE ghép ngẫu nhiên',51.48,FOOTD]], x0=2.95, sc=5.6/75;
  rows.forEach((r,i)=>{ const y=1.35+i*0.54; T(r[0],0.40,y,2.45,0.40,{fontSize:14.5,valign:'mid',bold:i===1}); R(x0,y,r[1]*sc,0.40,r[2]); T(vn(r[1]),x0+r[1]*sc+0.10,y,0.8,0.40,{fontSize:14.5,bold:true,valign:'mid'}); });
  bangVe(0.40,4.80,[4.6,1.6,3.0],[['Phép so','Chênh','Khoảng tin cậy 95%'],['GRPO lượt gốc so với S1',{t:'+4,58',b:true,c:OK},'+3,17 đến +6,05'],['SFT-cont so với S1',{t:'+3,50',b:true,c:OK},'+2,37 đến +4,68'],['GRPO lượt gốc so với SFT-cont',{t:'+1,08',b:true,c:GREY},'0,00 đến +2,13']],{h:0.44,fs:14,al:['left','center','center']}); }
note(`- Phần dữ liệu này không có khung phần tử nên chưa tính được Exec D.3.
- Mức tăng 4,58 điểm trước đây dễ đọc thành công của RL. Khi thêm mốc SFT-cont thì thấy 3,50 điểm có được chỉ nhờ học tiếp câu mẫu.
- GRPO hơn SFT-cont 1,08 điểm, khoảng tin cậy chạm 0, p bằng 0,068, nên chưa kết luận.
- GRPO hơn lượt ghép ngẫu nhiên 5,26 điểm, khoảng tin cậy từ 3,81 đến 6,79. Điều này khớp với kết quả tráo điểm thưởng trên tập kiểm tra chính.
- Luận văn đang dùng con số 4,58 và cần sửa lại cách diễn giải.`);
foot();

if(PAGE!==TOTAL) throw new Error(`PAGE ${PAGE} khác TOTAL ${TOTAL}`);

pptx.writeFile({fileName:process.env.OUT_PPTX||path.join(__dirname,'..','BAO_CAO_THAY_23_12.pptx')}).then(()=>{
  const md=['# Kịch bản: báo cáo tiến độ cho thầy (23/12/2026)','','Đi kèm `slides/BAO_CAO_THAY_23_12.pptx`. Sinh tự động từ `slides/build/build_bao_cao_thay_23_12.js`; sửa lời ở script, không sửa tay file này.',''];
  NOTES.forEach(n=>md.push(`## Slide ${n.page}: ${n.title}`,n.t,''));
  fs.writeFileSync(path.join(__dirname,'..','KICH_BAN_BAO_CAO_THAY_23_12.md'),md.join('\n'));
  console.log('PAGE',PAGE);
});