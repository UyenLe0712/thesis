// Deck báo cáo tiến độ cho thầy, 30/12/2026: bốn nhóm độ đo cho mọi lượt RL, bước không chạm, hướng mô hình đã thử, việc đang chạy.
// Dựng: node build_bao_cao_thay_30_12.js → ../BAO_CAO_THAY_30_12.pptx + ../KICH_BAN_BAO_CAO_THAY_30_12.md
// Số bốn nhóm đọc từ runs/rl_4_nhom/diem.json; bước không chạm từ report/320 §37, §47; các số khác ghi nguồn ngay tại slide.
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');
const pptx = new pptxgen();
pptx.defineLayout({ name: 'A43', width: 10, height: 7.5 });
pptx.layout = 'A43';
pptx.author = 'Le Doan Phuong Uyen';
pptx.title = 'Bao cao tien do luan van 30/12/2026';
pptx.lang = 'vi-VN';
const TOTAL = 22, CHINH = 15;   // 7 slide cuối ẩn: chi tiết mở khi được hỏi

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

// ---------- Đọc số ----------
const KHO=path.join(__dirname,'..','..'), DL=JSON.parse(fs.readFileSync(path.join(KHO,'runs','rl_4_nhom','diem.json'),'utf8'));
const GOC='GRPO lượt gốc', CK='SFT tiếp', SA='SA-SPICE-v3 (từ SFT tiếp)', SP='SPICE (từ SFT tiếp)';
const diem=(t,k)=>{ const v=k==='f1'?DL.f1[t].macro5:(k in DL.diem[t]?DL.diem[t][k]:DL.chu[t][k]); if(typeof v!=='number') throw new Error('thiếu '+t+' '+k); return v; };
const dau=(v,d=2)=>(v>=0.5*10**-d?'+':'')+vn(v,d);
const cap=(t,k='vor',m=GOC)=>{ const z=DL.so[`${t} − ${m} | ${k}`]; if(!z) throw new Error('thiếu phép so '+t); return {d:z.d,lo:z.lo,hi:z.hi,t:dau(z.d),sig:z.lo>0||z.hi<0}; };
const COT=['ga','f1','BLEU-4','ROUGE-L','BERTScore','vor','box'], TENCOT=['GA','F1 thao tác','BLEU-4','ROUGE-L','BERTScore','Exec-Voronoi','Exec D.3'];
// Lượt cao nhất của mỗi thuật toán theo Exec-Voronoi, kèm tháng công bố (bản arXiv đầu tiên, đã kiểm 2/12/2026 trong build_rl_theo_do_moi.js)
const PUB={}; for(const m of fs.readFileSync(path.join(__dirname,'build_rl_theo_do_moi.js'),'utf8').matchAll(/\{ten:'([^']*)',full:'[^']*',d:'([^']*)',hn:'([^']*)',src:'([^']*)',link:'([^']*)'/g)) PUB[m[1]]={d:m[2],hn:m[3],src:m[4],link:m[5]};
const TT=[[GOC,'GRPO'],['SCST','SCST'],['CISPO','CISPO'],['PPO λ=1','PPO + GAE'],['DAPO','DAPO'],['Dr.GRPO','Dr.GRPO'],['REINFORCE','REINFORCE'],['REINFORCE++ lô 64','REINFORCE++'],['GSPO','GSPO'],['RLOO','RLOO'],['DPO trực tuyến','DPO trực tuyến'],['SAPO','SAPO']].map(([t,p])=>({t,p,ten:t===GOC?'GRPO':p==='PPO + GAE'?'PPO':p})).sort((a,b)=>diem(b.t,'vor')-diem(a.t,'vor'));
TT.forEach(q=>{ if(!PUB[q.p]) throw new Error('thiếu ngày công bố '+q.p); });
for(const [t,ds] of [[GOC,['GRPO lượt gốc, hạt 202','GRPO chạy lại (A/A)','GRPO μ=2','GRPO lô 128']],['PPO λ=1',['PPO λ=0,95']],['REINFORCE++ lô 64',['REINFORCE++ lô 128']]]) ds.forEach(u=>{ if(diem(u,'vor')>diem(t,'vor')) throw new Error('không phải lượt cao nhất: '+t); });
// bảng bốn nhóm: hs = [{ten,t,them:[...]}]; tô số cao nhất cột
function bon(y,cols,dauCot,hs,o={}){ const cs=o.cot||COT, mx=cs.map(k=>Math.max(...hs.filter(h=>!h.moc).map(h=>Math.round(diem(h.t,k)*100))));
  return bangVe(0.40,y,cols,[dauCot,...hs.map(h=>[{t:h.ten,b:!!h.b},...(h.them||[]),...cs.map((k,i)=>({t:vn(diem(h.t,k)),b:!h.moc&&Math.round(diem(h.t,k)*100)===mx[i],c:!h.moc&&Math.round(diem(h.t,k)*100)===mx[i]?FOOTC:INK})),...(h.sau||[])])],o); }

// ---------- Bảng và biểu đồ khoảng ----------
// cols: bề rộng; rows: mảng ô (chuỗi hoặc {t,b,c,f}); hàng đầu là tiêu đề
function bangVe(x,y,cols,rows,o={}){ const h=o.h||0.4, hh=o.hh||h, cao=rows.map((_,i)=>i?(Array.isArray(h)?h[i-1]:h):hh), bd={type:'solid',pt:0.75,color:'8C8C8C'};
  slide.addTable(rows.map((r,i)=>r.map((c,j)=>{ const q=typeof c==='string'?{t:c}:c; return {text:q.t,options:{bold:i===0||!!q.b,align:(o.al||[])[j]||'left',fontSize:i?(o.fs||13):(o.fsh||o.fs||13),fill:i?undefined:{color:'E4E4E4'}}}; })),
    {x,y,w:cols.reduce((a,b)=>a+b,0),colW:cols,rowH:cao,fontFace:TF,color:'000000',valign:'middle',margin:[0.02,0.07,0.02,0.07],border:bd});
  return y+cao.reduce((a,b)=>a+b,0); }
// biểu đồ cột ngang của PowerPoint: ds=[{ten,gt:[...]}], chuoi = tên từng dãy số. Dữ liệu lưu dạng điểm × 100 để hiện dấu phẩy thập phân trên mọi máy (6794 hiện là 67,94)
function cot(ds,chuoi,x,y,w,h,min,max,buoc,o={}){ slide.addChart(pptx.charts.BAR,chuoi.map((n,k)=>({name:n,labels:ds.map(d=>d.ten),values:ds.map(d=>Math.round(d.gt[k]*100))})),
  Object.assign({x,y,w,h,barDir:'bar',barGapWidthPct:chuoi.length>1?45:55,chartColors:chuoi.length>1?[FOOTB,'A6A6A6']:[FOOTC],catAxisOrientation:'maxMin',valAxisMinVal:min*100,valAxisMaxVal:max*100,valAxisMajorUnit:buoc*100,valAxisLabelFormatCode:'0","00',valGridLine:{color:'D9D9D9',size:0.5},catGridLine:{style:'none'},
    showValue:true,dataLabelFormatCode:'0","00',dataLabelPosition:'outEnd',dataLabelFontSize:o.fs||12,dataLabelFontFace:TF,dataLabelColor:'000000',catAxisLabelFontSize:13,catAxisLabelFontFace:TF,catAxisLabelColor:'000000',valAxisLabelFontSize:11,valAxisLabelFontFace:TF,valAxisLabelColor:'000000',
    showLegend:chuoi.length>1,legendPos:'t',legendFontFace:TF,legendFontSize:13,legendColor:'000000'},o.them||{})); }
// Các mô hình của một độ đo, xếp từ cao xuống thấp, S1 để cuối (SFT-cont tạm bỏ theo yêu cầu 30/12, còn ở slide ẩn)
const THEO=k=>[...TT].sort((x,y)=>diem(y.t,k)-diem(x.t,k)).map(q=>({ten:q.ten,t:q.t})).concat([{ten:'S1',t:'S1'}]);
const lech=k=>{ const v=TT.map(q=>Math.round(diem(q.t,k)*100)/100); return Math.max(...v)-Math.min(...v); };

// ---------- 1 · Bìa ----------
slide=pptx.addSlide(); slide.background={color:WHITE}; curTitle='Bìa';
R(0,0,W,0.66,FOOTA); T('ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  -  TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN',0,0,W,0.66,{fontSize:14,bold:true,color:WHITE,align:'center',valign:'mid'});
R(0.8,1.25,8.4,2.75,FOOTB);
T('Báo cáo tiến độ luận văn thạc sĩ',1.1,1.45,7.8,0.40,{fontSize:16,color:WHITE,valign:'mid'});
T('So sánh các thuật toán học tăng cường theo bốn nhóm độ đo',1.1,1.95,7.8,1.0,{fontSize:26,bold:true,color:WHITE,valign:'mid'});
T('Đề tài: Phát sinh tự động hướng dẫn sử dụng phần mềm dựa trên LLM từ các trường hợp sử dụng và giao diện người dùng',1.1,3.10,7.8,0.70,{fontSize:14,color:WHITE,valign:'mid'});
T('Học viên thực hiện:',1.1,4.65,2.6,0.36,{fontSize:16}); T('Lê Đoàn Phương Uyên',3.7,4.65,5.5,0.36,{fontSize:16,bold:true});
T('Giáo viên hướng dẫn:',1.1,5.10,2.6,0.36,{fontSize:16}); T('TS. Nguyễn Hồng Bửu Long',3.7,5.10,5.5,0.36,{fontSize:16,bold:true});
T('Ngày 30 tháng 12 năm 2026',1.1,5.75,6,0.36,{fontSize:14,color:GREY});
note(`- Từ đầu tháng 11 còn hai câu hỏi phải trả lời: vì sao chọn GRPO mà không chọn thuật toán học tăng cường khác, và vì sao lấy SPICE làm phần thưởng.
- Hôm nay đã có số cho cả hai câu. Có 12 thuật toán và 8 phần thưởng được đem ra so, tất cả chấm trên cùng một tập kiểm tra.
- Phần đầu nói cách chấm, phần giữa là kết quả, phần cuối là phương pháp mới SA-SPICE-v3 và mấy điểm cần xin ý kiến.`);
foot();

// ---------- 2 · Từ buổi trước ----------
newSlide('Công việc trong tuần');
bangVe(0.40,0.90,[3.10,6.10],[['Công việc','Kết quả'],
 [{t:'Chấm lại 30 lượt RL',b:true},'Trong 12 thuật toán, GRPO có GA và Exec cao nhất'],
 [{t:'Chấm nốt các bước không chạm',b:true},'F1 thao tác nay tính trên đủ 6.958 bước'],
 [{t:'Thử bốn hướng cải tiến mô hình',b:true},'Chưa hướng nào tốt hơn, nên tập trung vào SA-SPICE-v3'],
 [{t:'Chạy thêm thí nghiệm so sánh',b:true},'Hai lượt GRPO vừa huấn luyện xong, các lượt còn lại đang làm']],{h:0.66,hh:0.46,fs:15.5});
T('Tên các mô hình',0.40,4.28,9.2,0.36,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
bangVe(0.40,4.70,[1.50,7.70],[['Tên','Mô tả'],
 [{t:'S1',b:true},'Qwen2.5-VL-3B sau khi học theo câu mẫu (SFT)'],
 [{t:'GRPO',b:true},'S1 học tiếp bằng RL trên 1.000 màn hình, phần thưởng là SPICE']],{h:0.52,hh:0.42,fs:15});
note(`- Tuần này có bốn việc. Việc chính là chấm lại toàn bộ 30 lượt học tăng cường theo bốn nhóm độ đo.
- Bốn hướng cải tiến thử thêm chưa hướng nào hơn, nên dừng lại để dồn sức cho SA-SPICE-v3. Chi tiết có ở slide dự phòng.
- Hai tên ở bảng dưới sẽ gặp suốt buổi. S1 là mô hình đã học câu mẫu. GRPO là S1 học tiếp trên 1.000 màn hình bằng phần thưởng SPICE.`);
foot();

// ---------- 3 · Bốn nhóm ----------
newSlide('Các độ đo đánh giá');
bangVe(0.40,0.90,[2.55,4.55,2.10],[['Nhóm','Nội dung đánh giá','Tính trên'],
 [{t:'1. GA (Grounding Accuracy)',b:true},'Bộ trỏ chạm vào đúng nút','4.463 bước chạm'],
 [{t:'2. F1 thao tác',b:true},'Câu nói đúng loại thao tác: chạm, cuộn, nhập chữ, mở ứng dụng, quay lại','6.958 bước'],
 [{t:'3. Lời văn',b:true},'Độ giống với câu chuẩn: BLEU-4, ROUGE-L, BERTScore','4.463 bước chạm'],
 [{t:'4. Exec',b:true},'Câu nói đúng thao tác và dẫn tới đúng nút: Exec-Voronoi, Exec D.3','4.463 bước chạm']],{h:0.66,hh:0.46,fs:14.5,to:i=>i===3});
T('Ví dụ',0.40,4.22,9.2,0.34,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
bangVe(0.40,4.62,[3.00,1.80,2.00,1.10,1.30],[['Câu chuẩn','Câu của S1','Điểm bộ trỏ chạm','GA','Exec'],['“click on the second product”','“scroll up”','đúng nút',{t:'đạt',b:true,c:OK},{t:'không đạt',b:true,c:BAD}]],{h:0.56,hh:0.44,fs:14,al:['left','left','left','center','center']});
T(`Bộ trỏ: UGround-V1-2B, đọc câu, nhìn màn hình rồi chọn điểm chạm. Mốc của câu chuẩn: Exec-Voronoi ${vn(diem('Câu chuẩn','vor'))} và Exec D.3 ${vn(diem('Câu chuẩn','box'))}.`,0.40,5.90,9.2,0.90,{fontSize:13.5,valign:'mid'});
note(`- Muốn so cho công bằng thì phải thống nhất cách chấm trước. Bộ độ đo có bốn nhóm, mỗi nhóm nhìn một mặt của câu.
- Nhóm quan trọng nhất là Exec. Ý tưởng rất đơn giản: đưa câu cho một mô hình khác làm theo, xem có tới đúng chỗ người dùng đã chạm không.
- Ví dụ ở bảng dưới cho thấy vì sao phải có Exec. Câu đúng là chạm vào sản phẩm thứ hai, S1 lại viết là cuộn lên.
- Bộ trỏ lúc nào cũng phải chọn một điểm, và điểm đó tình cờ rơi đúng nút, nên GA tính là đạt. Người đọc câu này thì sẽ cuộn, nên Exec tính là không đạt.
- Exec-Voronoi đã được chọn từ trước khi chạy các thí nghiệm học tăng cường. GA và F1 thao tác thêm sau, dùng để tham khảo.`);
foot();

// ---------- 4 · Exec-Voronoi ----------
newSlide('GA và Exec');
{ const y=0.90,h=0.95; [['Mô hình viết\ncâu hướng dẫn',0.40,2.10],['Bộ trỏ đọc câu,\nnhìn màn hình',3.95,2.10],['Chọn một\nđiểm chạm',7.50,2.10]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:LIGHT,fs:15,bold:true}));
  L(2.60,y+h/2,1.25,0,FOOTC,1.75,{arrow:true}); L(6.15,y+h/2,1.25,0,FOOTC,1.75,{arrow:true});
  T('Ba điều kiện của Exec-Voronoi',0.40,2.10,9.2,0.36,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
  const dot=(x,yy,c,d=0.15)=>slide.addShape('ellipse',{x:x-d/2,y:yy-d/2,w:d,h:d,fill:{color:c},line:{color:WHITE,width:0.75}}), PX=[0.40,3.55,6.70], PW=2.90, PY=2.55;
  PX.forEach((x,i)=>{ R(x,PY,PW,3.30,WHITE,RULE); T(['1. Đúng loại thao tác','2. Chạm đủ gần','3. Gần nút đích nhất'][i],x+0.12,PY+0.06,PW-0.24,0.34,{fontSize:14,bold:true,color:FOOTC,valign:'mid'});
    T(['Người dùng chạm thì câu cũng phải bảo chạm, không nói ngược bật và tắt.','So với chỗ người dùng đã chạm, lệch không quá 14% mỗi chiều màn hình.','Không có nút nào khác nằm gần điểm chạm hơn nút đích.'][i],x+0.12,PY+2.45,PW-0.24,0.78,{fontSize:12.5,valign:'mid'}); });
  // 1: hai câu
  [['“Click on…”','đạt',OK],['“Swipe up…”','không đạt',BAD]].forEach((q,k)=>{ const yy=PY+0.72+k*0.80; B(PX[0]+0.15,yy,1.45,0.56,q[0],{fill:LIGHT,line:RULE,fs:12.5}); T(q[1],PX[0]+1.72,yy,1.10,0.56,{fontSize:13.5,bold:true,color:q[2],valign:'mid'}); });
  // 2: màn hình 9:20 và khung ±14%
  { const sh=1.90, sw=sh*1080/2400, sx=PX[1]+(PW-sw)/2, sy=PY+0.48, gx=sx+0.52*sw, gy=sy+0.45*sh; R(sx,sy,sw,sh,LIGHT,FOOTD); R(gx-0.14*sw,gy-0.14*sh,0.28*sw,0.28*sh,HL,FOOTC); dot(gx,gy,FOOTC); dot(gx+0.07*sw,gy+0.09*sh,OK,0.12); dot(gx-0.10*sw,gy+0.34*sh,BAD,0.12);
    T('đạt',sx+sw+0.08,gy+0.09*sh-0.13,0.6,0.26,{fontSize:12,bold:true,color:OK,valign:'mid'}); T('không đạt',sx+sw+0.08,gy+0.34*sh-0.13,0.95,0.26,{fontSize:12,bold:true,color:BAD,valign:'mid'}); T('điểm chuẩn',sx-0.98,gy-0.13,0.92,0.26,{fontSize:12,color:FOOTC,align:'right',valign:'mid'}); }
  // 3: hai nút, đường chia đôi
  { const x=PX[2]+0.35, w=1.35, y1=PY+0.60, y2=PY+1.62, bh=0.56, m=(y1+y2+bh)/2; B(x,y1,w,bh,'',{fill:HL,line:FOOTC}); B(x,y2,w,bh,'',{fill:LIGHT,line:FOOTD}); T('nút đích',x+0.08,y1,0.8,bh,{fontSize:12,valign:'mid'}); T('nút khác',x+0.08,y2,0.8,bh,{fontSize:12,valign:'mid'}); L(PX[2]+0.15,m,PW-0.30,0,GREY,1.25,{dash:true}); dot(x+1.10,y1+0.36,OK,0.14); dot(x+1.10,y2+0.20,BAD,0.14); T('đạt',x+w+0.10,y1,0.9,bh,{fontSize:12,bold:true,color:OK,valign:'mid'}); T('không đạt',x+w+0.10,y2,0.95,bh,{fontSize:12,bold:true,color:BAD,valign:'mid'}); }
  T([{text:'Exec-Voronoi',options:{bold:true,color:FOOTC}},{text:': đạt đủ ba điều kiện trên (độ đo chính).',options:{breakLine:true}},{text:'Exec D.3',options:{bold:true,color:FOOTC}},{text:': đúng loại thao tác và điểm chạm nằm trong khung nút đích.',options:{breakLine:true}},{text:'GA (Grounding Accuracy)',options:{bold:true,color:FOOTC}},{text:': điểm chạm nằm trong khung nút đích, không xét loại thao tác.'}],0.40,6.00,9.2,0.98,{fontSize:13.5,valign:'mid'}); }
note(`- Câu hướng dẫn viết ra là để người ta làm theo, nên phải đo việc làm theo. BLEU hay ROUGE chỉ biết câu giống câu chuẩn tới đâu.
- Bộ trỏ đọc câu, nhìn màn hình rồi chọn một điểm. Nó không biết đáp án.
- Một câu được tính đạt khi đủ ba điều kiện: đúng loại thao tác, chạm đủ gần, và nút gần điểm chạm nhất phải là nút đích.
- Điều kiện thứ ba là phần Voronoi. Cần có vì hai nút sát nhau có thể cùng lọt vào khung 14%.
- Đã thử bằng cách cố ý cho chạm vào nút bên cạnh. Chỉ dùng khung 14% thì 84,3% số lần chạm nhầm vẫn được tính đúng. Thêm Voronoi thì còn 2,8%, mà chạm đúng nút chỉ lệch nhẹ thì vẫn giữ được 99,7%.
- Thước này không dễ dãi. Câu vô nghĩa kiểu “Tap the button” chỉ được khoảng 12 điểm, đo trên mẫu 800 bước.
- Chính câu chuẩn do người viết cũng chỉ được 75,73. Vì vậy điểm của mô hình nên đọc cạnh mốc này, không đọc trên thang 100.
- Exec D.3 là số đã báo ở buổi trước, lấy từ bài AndroidControl ở NeurIPS 2024. Hôm nay báo cả hai.`);
foot();

// ---------- 5 · F1 và lời văn ----------
newSlide('F1 thao tác và độ đo lời văn');
bangVe(0.40,0.92,[1.75,5.05,2.40],[['Độ đo','Cách tính','Nguồn'],
 [{t:'F1 thao tác',b:true},'Dựa vào từ khoá để biết câu bảo làm gì: “click” là chạm, “swipe” là cuộn. Tính F1 riêng cho năm loại thao tác rồi lấy trung bình','Macro-F1, thường dùng cho bài toán phân loại'],
 [{t:'BLEU-4',b:true},'Đếm các cụm từ một tới bốn từ trùng với câu chuẩn','Papineni và cộng sự, ACL 2002'],
 [{t:'ROUGE-L',b:true},'Tìm dãy từ chung dài nhất, đúng thứ tự, giữa hai câu','Lin, 2004'],
 [{t:'BERTScore',b:true},'So nghĩa của từng từ trong hai câu bằng mô hình RoBERTa','Zhang và cộng sự, ICLR 2020']],{h:[1.20,0.80,0.80,0.80],hh:0.46,fs:14.5});
T('Độ đo lời văn chỉ so với câu chuẩn. Câu viết khác câu chuẩn mà vẫn dẫn tới đúng nút có thể bị điểm thấp.',0.40,5.40,9.2,0.80,{fontSize:14.5,valign:'mid'});
note(`- Hai nhóm còn lại không cần bộ trỏ nên nói nhanh.
- F1 thao tác xem câu có bảo đúng việc không: chạm, cuộn, nhập chữ, mở ứng dụng hay quay lại.
- Ba độ đo lời văn đều là độ đo quen thuộc, so câu sinh ra với câu mà người gán nhãn đã viết.`);
foot();

// ---------- 6 · Quy trình ----------
newSlide('Kết quả chung');
{ const y=0.92,h=0.80; [['Qwen gốc',0.40,2.20,LIGHT],['S1',3.90,2.20,LIGHT],['GRPO',7.40,2.20,LIGHT]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:b[3],fs:17,bold:true,line:b[3]===HL?FOOTC:FOOTD}));
  L(2.65,y+h/2,1.20,0,FOOTC,1.75,{arrow:true}); L(6.15,y+h/2,1.20,0,FOOTC,1.75,{arrow:true});
  T('học theo\ncâu mẫu',2.60,y+h+0.04,1.30,0.50,{fontSize:12,color:GREY,align:'center'}); T('phần thưởng\nSPICE',6.10,y+h+0.04,1.30,0.50,{fontSize:12,color:GREY,align:'center'});
  const g=['1','2','3','3','3','4','4'];
  bangVe(0.40,2.55,[0.80,2.40,1.45,1.45,1.45,1.65],[['Nhóm','Độ đo','Qwen gốc','S1','GRPO','GRPO so S1'],...COT.map((k,i)=>{ const a=diem('S1',k),b=diem(GOC,k),z=['ga','vor','box'].includes(k)?cap('S1',k):null, dd=b-a; return [g[i],{t:TENCOT[i],b:i===5},vn(diem('Qwen gốc (Base)',k)),vn(a),vn(b),{t:dau(dd)+(z&&z.sig?'*':''),b:true,c:dd<0?BAD:OK}]; })],{h:0.46,hh:0.46,fs:15,al:['center','left','center','center','center','center'],to:i=>i===5});
  T('Dấu * là khác biệt có ý nghĩa thống kê (khoảng tin cậy 95% không chứa 0). F1 thao tác giảm 0,31 điểm, chưa có ý nghĩa thống kê. Ba độ đo lời văn chưa kiểm định trong bảng này.',0.40,6.38,9.2,0.56,{fontSize:13,valign:'mid'}); }
note(`- Đây là kết quả chung, đọc từ trái sang phải.
- Qwen gốc được 47,59. Học câu mẫu đưa lên 59,11. Đây là phần tăng lớn nhất, hơn 11 điểm.
- Tới bước GRPO, với mỗi màn hình mô hình viết thử tám câu, mỗi câu được chấm bằng SPICE. Câu nào điểm cao hơn trung bình của nhóm thì mô hình được khuyến khích viết theo hướng đó, câu nào thấp hơn thì ngược lại.
- Cách học này đưa Exec-Voronoi lên 60,65, hơn S1 1,55 điểm. Khoảng tin cậy từ 0,80 đến 2,33, không chứa 0.
- GA và Exec D.3 cũng tăng có ý nghĩa thống kê. Ba độ đo lời văn cũng tăng. Chỉ F1 thao tác giảm nhẹ 0,31, chưa có ý nghĩa.
- Đã đổi sang hai bộ trỏ khác là UI-Venus và Phi-4 để kiểm, GRPO vẫn cao hơn S1. Như vậy kết quả này không chỉ có với một bộ trỏ.
- Số 60,65 là lượt cao nhất trong ba lượt cùng công thức. Hai lượt kia được 59,94 và 59,74.
- Tiếp theo là câu hỏi thứ nhất: GRPO so với 11 thuật toán khác thì sao.`);
foot();

// ---------- 7 · Nhóm 1 ----------
newSlide('Kết quả GA');
{ const hs=THEO('ga'), xam=hs.filter(q=>q.t!==GOC&&!cap(q.t,'ga').sig).map(q=>q.ten).join(); if(xam!=='SCST,PPO,CISPO') throw new Error('GA '+xam);
  T('GA của 12 thuật toán và S1 (%)',0.40,0.72,9.2,0.34,{fontSize:14.5,bold:true,align:'center',valign:'mid'});
  cot(hs.map(q=>({ten:q.ten+(q.t!==GOC&&cap(q.t,'ga').sig?' *':''),gt:[diem(q.t,'ga')]})),['GA'],0.40,1.05,9.2,5.45,64,69,1); }
T('* Thấp hơn GRPO, có ý nghĩa thống kê (khoảng tin cậy 95% không chứa 0). Trục ngang bắt đầu từ 64.',0.40,6.58,9.2,0.44,{fontSize:13,valign:'mid'});
note(`- Hình này xếp 12 thuật toán theo GA, hàng cuối là S1. Dấu sao là thấp hơn GRPO có ý nghĩa thống kê. Trục bắt đầu từ 64 nên nhìn cột thấy chênh nhiều hơn thực tế, cần đọc số.
- Theo GA, GRPO cao nhất, được 67,94. SCST, PPO và CISPO đi sát phía sau. Tám thuật toán còn lại thấp hơn có ý nghĩa thống kê.`);
foot();

// ---------- 8 · Nhóm 2 ----------
if(vn(lech('f1'))!=='1,01') throw new Error('F1 '+lech('f1'));
newSlide('Kết quả F1 thao tác');
{ const hs=THEO('f1'), ks=['click','scroll','input_text','open_app','navigate_back'], g=(t,k)=>k==='tb'?DL.f1[t].macro5:DL.f1[t].F1[k], all=[...ks,'tb'], mx=all.map(k=>Math.max(...hs.slice(0,12).map(q=>Math.round(g(q.t,k)*100))));
  bangVe(0.40,0.80,[2.30,1.05,1.05,1.15,1.45,1.05,1.15],[['Thuật toán','Chạm','Cuộn','Nhập chữ','Mở ứng dụng','Quay lại','Trung bình'],...hs.map((q,i)=>[{t:q.ten,b:q.t===GOC},...all.map((k,j)=>{ const m=i<12&&Math.round(g(q.t,k)*100)===mx[j]; return {t:vn(g(q.t,k)),b:m,c:m?FOOTC:INK}; })])],{h:0.365,hh:0.42,fs:13,fsh:12.5,al:['left',...Array(6).fill('center')],to:i=>hs[i].t===GOC}); }
T('Đơn vị %, tính trên 6.958 bước. Số in đậm là cao nhất cột trong 12 thuật toán. Không thuật toán nào hơn S1 quá 0,1 điểm trung bình.',0.40,6.42,9.2,0.56,{fontSize:13,valign:'mid'});
note(`- Nhóm này các thuật toán gần như bằng nhau, trung bình chỉ từ 80,57 đến 81,58, và ngang với S1.
- Đọc cùng slide trước thì thấy: GRPO giúp câu dẫn tới đúng nút hơn ở bước chạm, còn việc nói đúng loại thao tác tính trên mọi bước thì chưa tốt hơn S1.
- Riêng bước cuộn thì cả 12 thuật toán đều nói đúng ít hơn S1. Số chi tiết có ở slide dự phòng 17.`);
foot();

// ---------- 10 · Nhóm 3 ----------
{ const z=['BLEU-4','ROUGE-L','BERTScore'].map(k=>vn(lech(k))).join(' '); if(z!=='1,82 1,37 1,17') throw new Error('lời văn '+z); }
newSlide('Kết quả lời văn');
{ const hs=THEO('ROUGE-L'), ks=['BLEU-4','ROUGE-L','BERTScore'], mx=ks.map(k=>Math.max(...hs.slice(0,12).map(q=>Math.round(diem(q.t,k)*100))));
  bangVe(1.10,0.80,[3.00,1.60,1.60,1.60],[['Thuật toán',...ks],...hs.map((q,i)=>[{t:q.ten,b:q.t===GOC},...ks.map((k,j)=>({t:vn(diem(q.t,k)),b:i<12&&Math.round(diem(q.t,k)*100)===mx[j]}))])],{h:0.37,hh:0.42,fs:14,al:['left','center','center','center']}); }
T('Đơn vị %. Số in đậm là cao nhất trong 12 thuật toán. Chưa kiểm định thống kê cho mọi phép so ở nhóm này.',0.40,6.50,9.2,0.44,{fontSize:13,valign:'mid'});
note(`- Nhóm lời văn cũng rất sát nhau. SCST cao nhất ở ROUGE-L và BERTScore, REINFORCE cao nhất ở BLEU-4.
- GRPO cách số cao nhất chưa tới 0,4 điểm ở cả ba độ đo. Vậy GRPO chỉ nút tốt hơn mà lời văn vẫn giữ được.`);
foot();

// ---------- 11 · Khoảng tin cậy ----------
newSlide('Kết quả Exec');
{ const hs=THEO('vor'), ns=k=>hs.filter(q=>q.t!==GOC&&!cap(q.t,k).sig).map(q=>q.ten).join(); if(ns('vor')!=='SCST,CISPO'||ns('box')!=='SCST,CISPO,PPO') throw new Error('Exec '+ns('vor')+' | '+ns('box'));
  T('Exec-Voronoi của 12 thuật toán và S1 (%)',0.40,0.72,9.2,0.34,{fontSize:14.5,bold:true,align:'center',valign:'mid'});
  cot(hs.map(q=>({ten:q.ten+(q.t!==GOC&&cap(q.t).sig?' *':''),gt:[diem(q.t,'vor')]})),['Exec-Voronoi'],0.40,1.05,9.2,5.35,57,62,1); }
T('* Thấp hơn GRPO, có ý nghĩa thống kê, chưa hiệu chỉnh cho việc so nhiều lần. Trục ngang bắt đầu từ 57. Theo Exec D.3, GRPO cũng cao nhất (67,02) và kết quả so sánh giống như trên, trừ PPO.',0.40,6.45,9.2,0.62,{fontSize:12.5,valign:'mid'});
note(`- Đây là slide trả lời câu hỏi thứ nhất.
- GRPO cao nhất ở cả Exec-Voronoi lẫn Exec D.3. Hai độ đo có cách tính khác nhau mà cùng cho một hướng.
- Theo Exec-Voronoi, 9 trên 11 thuật toán kia thấp hơn GRPO có ý nghĩa thống kê. PPO nằm sát ranh giới.
- Chỉ SCST và CISPO là chưa tách được khỏi GRPO. SCST kém 0,11 điểm.
- Trong số thấp hơn có cả thuật toán ra sau GRPO như DAPO, Dr.GRPO, GSPO và SAPO. Mới hơn chưa chắc hợp với bài này.`);
foot();

// ---------- 12 · 12 thuật toán ----------
newSlide('Tổng hợp 12 thuật toán');
{ if(TT[0].t!==GOC) throw new Error('GRPO không còn đứng đầu');
  bon(0.78,[1.55,0.90,0.75,1.00,0.85,0.95,1.05,1.15,1.00],['Thuật toán','Công bố','GA','F1 thao tác','BLEU-4','ROUGE-L','BERTScore','Exec-Voronoi','Exec D.3'],TT.map(q=>({ten:q.ten,t:q.t,b:q.t===GOC,them:[PUB[q.p].d]})),{h:0.40,hh:0.44,fs:13,fsh:11.5,al:['left',...Array(8).fill('center')],to:i=>TT[i].t===GOC});
  T('Đơn vị %. Các lượt đều đi từ S1, phần thưởng SPICE. Mỗi thuật toán lấy lượt có Exec-Voronoi cao nhất. GRPO chạy ba lượt (60,65, 59,94 và 59,74), phần lớn thuật toán khác chỉ chạy một lượt. Số in đậm là cao nhất cột.',0.40,6.12,9.2,0.80,{fontSize:13,valign:'mid'}); }
note(`- Bảng này gộp cả bốn nhóm lại, xếp theo Exec-Voronoi.
- GRPO đứng đầu ở ba cột: GA, Exec-Voronoi và Exec D.3. SCST đứng đầu ở F1 thao tác, ROUGE-L và BERTScore.
- GRPO chạy ba lượt, phần lớn thuật toán khác chạy một lượt, nên lấy lượt cao nhất thì GRPO có lợi hơn.
- Vì vậy câu kết luận cho luận văn là: GRPO thuộc nhóm dẫn đầu, cùng với SCST và CISPO. Viết ở mức này thì khớp với số liệu.`);
foot();

// ---------- 13 · Phần thưởng ----------
newSlide('So sánh các phần thưởng');
{ const q=(ten,t,x={})=>({ten,t,...x,sau:[t===GOC?'mốc so':(z=>({t:z.t+(z.sig?'*':''),c:z.sig?BAD:INK}))(cap(t))]});
  const hs=[q('SPICE',GOC,{b:true}),q('chrF','GRPO + chrF'),q('ROUGE-L','GRPO + ROUGE-L'),q('BLEU-4','GRPO + BLEU-4'),q('BERTScore','GRPO + BERTScore'),q('METEOR','GRPO + METEOR'),q('CIDEr-D','GRPO + CIDEr-D'),q('SPIDEr','GRPO + SPIDEr')].sort((a,b)=>diem(b.t,'vor')-diem(a.t,'vor'));
  const ng=q('SPICE ghép ngẫu nhiên','GRPO + SPICE ghép ngẫu nhiên'); hs.push(ng);
  bon(0.78,[2.05,0.75,0.95,0.80,0.90,1.00,1.15,0.90,0.70],['Phần thưởng','GA','F1 thao tác','BLEU-4','ROUGE-L','BERTScore','Exec-Voronoi','Exec D.3','So SPICE'],hs,{h:0.42,hh:0.46,fs:13,fsh:11,al:['left',...Array(8).fill('center')],to:i=>hs[i].t===GOC});
  T('Các lượt đều dùng GRPO và đi từ S1, chỉ khác phần thưởng. Cột cuối là chênh Exec-Voronoi so với SPICE, dấu * là có ý nghĩa thống kê.',0.40,5.08,9.2,0.50,{fontSize:12.5,valign:'mid'});
  T([{text:'SPICE ghép ngẫu nhiên: ',options:{bold:true}},{text:'điểm SPICE của câu này gán cho câu khác. Exec-Voronoi còn 59,11, bằng S1.'}],0.40,5.66,9.2,0.70,{fontSize:14.5,valign:'mid'}); }
note(`- Câu hỏi thứ hai: vì sao lấy SPICE. Phần này giữ nguyên GRPO, chỉ đổi phần thưởng.
- Ba phần thưởng chrF, SPICE và ROUGE-L cùng đứng đầu: 60,68, 60,65 và 60,63, coi như bằng nhau.
- Nhìn thêm lời văn thì chrF kém hơn hẳn, BLEU-4 xuống 49,82, thấp nhất bảng. SPICE giữ được cả hai mặt.
- Quan trọng nhất là hàng cuối. Vẫn chạy GRPO y như cũ, nhưng điểm SPICE của câu này đem gán cho câu khác. Kết quả còn 59,11, đúng bằng S1.
- Hai lượt giống hệt nhau về cách học, chỉ khác điểm thưởng có gán đúng câu hay không, mà kết quả chênh 1,55 điểm. Vậy nội dung điểm thưởng có tác dụng.
- Kết luận cũng viết vừa phải: SPICE thuộc nhóm phần thưởng dẫn đầu.`);
foot();

// ---------- 15 · SA-SPICE-v3 (report/320 §29, §36) ----------
newSlide('SA-SPICE-v3');
T('SA-SPICE-v3 cộng điểm SPICE, chrF và điểm đúng loại thao tác, rồi trừ điểm câu quá dài. Điểm xuất phát là S1 đã học thêm câu mẫu trên 1.000 màn hình.',0.40,0.68,9.2,0.52,{fontSize:14.5,valign:'mid'});
bon(1.25,[2.55,0.75,1.00,0.85,0.95,1.05,1.10,0.95],['Mô hình','GA','F1 thao tác','BLEU-4','ROUGE-L','BERTScore','Exec-Voronoi','Exec D.3'],[{ten:'GRPO + SA-SPICE-v3',t:SA,b:true},{ten:'GRPO + SPICE, cùng xuất phát',t:SP},{ten:'GRPO, từ S1',t:GOC}],{h:0.48,hh:0.46,fs:13.5,fsh:11.5,al:['left',...Array(7).fill('center')],to:i=>i===0});
bangVe(0.40,3.55,[4.90,1.50,2.80],[['Exec-Voronoi của SA-SPICE-v3','Chênh','Khoảng tin cậy 95%'],['So với điểm xuất phát',{t:'+1,05',b:true,c:OK},'+0,46 đến +1,65'],['So với GRPO từ S1',{t:'+0,56',b:true,c:GREY},'−0,05 đến +1,17'],['So với GRPO + SPICE cùng điểm xuất phát',{t:'+0,34',b:true,c:GREY},'−0,09 đến +0,76']],{h:0.44,hh:0.44,fs:14,al:['left','center','center']});
T('Kết quả của một hạt giống. Ở bước quay lại, tỉ lệ nói đúng là 58,5%, thấp hơn 71,1% ở điểm xuất phát.',0.40,5.50,9.2,0.50,{fontSize:13.5,valign:'mid'});
note(`- Song song với phần so sánh, đề tài có một phương pháp riêng, tên là SA-SPICE-v3.
- Lý do làm: SPICE gần như không để ý tới loại thao tác. Thử trên tập phát triển, đổi “Click” thành “Swipe up” mà điểm vẫn 0,919 trên 1. Vì vậy phần thưởng mới cộng thêm chrF và điểm đúng loại thao tác.
- Kết quả được 61,21 Exec-Voronoi và cao nhất ở GA, Exec-Voronoi, Exec D.3 trong tất cả các lượt đã chạy.
- So với điểm xuất phát thì hơn 1,05 điểm, khoảng tin cậy từ 0,46 đến 1,65. Phần tăng này đến từ việc chỉ đúng nút hơn. F1 thao tác thì gần như không đổi, 81,62 so với 81,72 ở điểm xuất phát.
- So với GRPO từ S1 thì hơn 0,56 điểm, khoảng tin cậy còn chạm qua 0, nên chưa kết luận.
- Đây là số của một hạt giống, và bước quay lại còn kém điểm xuất phát. Hai điểm này là việc phải làm tiếp.`);
foot();

// ---------- 17 · Đang chạy (report/337 §24–28, ACTION_SFT_V3) ----------
newSlide('Các thí nghiệm đang chạy');
bangVe(0.40,0.92,[3.00,3.95,2.25],[['Thí nghiệm','Mục đích','Tình trạng'],
 [{t:'SFT-v3: học câu mẫu trên cùng dữ liệu với SA-SPICE-v3',b:true},'Tách phần tăng do RL với phần tăng do dữ liệu mới','Đang chạy lại do lỗi kỹ thuật'],
 [{t:'SA-SPICE-v3 đi từ S1',b:true},'So SA-SPICE-v3 với SPICE khi cùng điểm xuất phát và cùng dữ liệu','Huấn luyện xong, đã gửi chấm'],
 [{t:'GRPO + SPICE đi từ Qwen gốc',b:true},'Kiểm tra vai trò của bước học theo câu mẫu','Huấn luyện xong, đã gửi chấm'],
 [{t:'Aguvis-7B và GUI-Owl-7B',b:true},'So mô hình 3B của đề tài với mô hình 7B đã công bố','Đã chạy thử, sẽ chấm sau ngày 2/1'],
 [{t:'Chuẩn bị dữ liệu AitZ',b:true},'Kiểm tra phương pháp trên bộ dữ liệu khác','Đang dựng dữ liệu']],{h:0.92,hh:0.46,fs:14});
T('Chọn SA-SPICE-v3 làm phương pháp chính nếu hơn SFT-v3 có ý nghĩa thống kê.',0.40,6.12,9.2,0.60,{fontSize:15,bold:true,color:FOOTB,valign:'mid'});
note(`- Các thí nghiệm này được chọn để trả lời đúng những chỗ còn thiếu.
- Hiện chưa tách được phần tăng nào do học tăng cường, phần nào do học thêm dữ liệu. Quan trọng nhất vì vậy là SFT-v3. Lượt này học cùng dữ liệu với SA-SPICE-v3 nhưng không dùng học tăng cường. Nếu SA-SPICE-v3 vẫn hơn thì mới nói được phần tăng là nhờ học tăng cường. Lượt đầu bị lỗi lúc lưu mô hình nên đang chạy lại.
- Hai lượt GRPO ở hàng hai và hàng ba vừa huấn luyện xong hôm nay, đang chấm trên tập kiểm tra.
- Aguvis và GUI-Owl là hai mô hình 7B đã công bố, dùng để xem mô hình 3B của đề tài đứng ở đâu.
- Cách chọn đã đặt trước khi có số: SA-SPICE-v3 hơn SFT-v3 có ý nghĩa thống kê thì mới lấy làm phương pháp chính.`);
foot();

// ---------- 18 · Xin ý kiến ----------
newSlide('Nội dung xin ý kiến');
bangVe(0.40,0.92,[4.10,5.10],[['Nội dung','Đề xuất'],
 ['Phương pháp chính của luận văn','Chờ kết quả SFT-v3. Nếu tốt thì chọn GRPO + SA-SPICE-v3, còn GRPO + SPICE để so sánh'],
 ['Kết luận về GRPO','Viết GRPO “thuộc nhóm dẫn đầu”, vì chưa chứng minh được hơn SCST và CISPO'],
 ['Độ đo chính','Exec-Voronoi, vì phân biệt được nút đích với nút bên cạnh. Exec D.3 báo kèm'],
 ['Chạy thêm hạt giống','Ưu tiên SA-SPICE-v3, thêm hai hạt giống'],
 ['Mô hình bên ngoài để so sánh','Aguvis-7B, GUI-Owl-7B và Qwen2.5-VL-7B']],{h:0.98,hh:0.46,fs:15});
note(`- Tóm lại buổi hôm nay có ba ý. Một là GRPO thuộc nhóm dẫn đầu trong 12 thuật toán. Hai là SPICE thuộc nhóm dẫn đầu trong 8 phần thưởng, và nội dung điểm thưởng có tác dụng. Ba là SA-SPICE-v3 đang cho số cao nhất.
- Cần ý kiến nhất là mục đầu, phương pháp chính, vì chương phương pháp viết theo mục này.
- Mục thứ hai là câu kết luận về GRPO, viết mức “thuộc nhóm dẫn đầu” đã ổn chưa.
- Mục thứ tư tốn máy nhất. Đề xuất thêm hai hạt giống cho SA-SPICE-v3. Mỗi hạt giống của SA-SPICE-v3 mất khoảng 20 giờ máy.
- Hai mục còn lại là độ đo chính và mô hình bên ngoài, đề xuất ghi sẵn trên bảng.`);
foot();

// ---------- 14 · GRPO và học tiếp câu mẫu (report/320 §46) ----------
newSlide('GRPO và SFT-cont'); slide.hidden=true;
{ T('Exec-Voronoi của từng lượt',0.40,0.80,9.2,0.34,{fontSize:15,bold:true,valign:'mid'});
  { const g=ds=>{ const v=ds.map(t=>diem(t,'vor')); return [0,1,2].map(i=>i<v.length?vn(v[i]):'-').concat([vn(v.reduce((a,b)=>a+b,0)/v.length)]); };
    bangVe(0.40,1.22,[3.20,1.50,1.50,1.50,1.50],[['Mô hình','Lượt 1','Lượt 2','Lượt 3','Trung bình'],['S1',...g(['S1','S1 hạt 202'])],['SFT-cont (không RL)',...g([CK])],['GRPO',...g([GOC,'GRPO lượt gốc, hạt 202','GRPO chạy lại (A/A)'])]],{h:0.46,hh:0.44,fs:14.5,al:['left','center','center','center','center']}); }
  const tb=[GOC,'GRPO lượt gốc, hạt 202','GRPO chạy lại (A/A)'].reduce((s,t)=>s+diem(t,'vor'),0)/3; if(vn(tb)!=='60,11') throw new Error('trung bình ba lượt '+tb);
  bangVe(0.40,3.45,[5.10,1.40,2.70],[['Phép so','Chênh','Khoảng tin cậy 95%'],['Trung bình ba lượt GRPO (60,11) so với S1 lượt đầu',{t:'+1,00',b:true,c:OK},'+0,28 đến +1,72'],['Trung bình ba lượt GRPO so với trung bình hai lượt S1',{t:'+0,74',b:true,c:OK},'+0,09 đến +1,37'],['Lượt GRPO cao nhất so với SFT-cont',{t:'+0,49',b:true,c:GREY},'−0,09 đến +1,06'],['Trung bình ba lượt GRPO so với SFT-cont',{t:'−0,05',b:true,c:GREY},'−0,57 đến +0,46']],{h:0.46,hh:0.44,fs:14.5,al:['left','center','center']});
  T('GRPO hơn S1. Chưa có bằng chứng GRPO hơn SFT-cont.',0.40,5.95,9.2,0.50,{fontSize:15,valign:'mid'}); }
note(`- Mở khi được hỏi học tăng cường có hơn học tiếp câu mẫu không. SFT-cont là S1 học tiếp câu mẫu trên cùng 1.000 màn hình, không dùng học tăng cường.
- Trả lời thẳng: chưa chứng minh được. Ba lượt GRPO ra 60,65, 59,94 và 59,74, trung bình 60,11, gần bằng SFT-cont.
- GRPO hơn S1 thì chắc, kể cả khi lấy trung bình ba lượt: hơn 1,00 điểm, khoảng tin cậy từ 0,28 đến 1,72.
- SFT-cont mới có một lượt nên phép so này chưa cân. Đề xuất chạy thêm hai hạt giống.
- Hạt giống 202 của GRPO học trên một bộ 1.000 màn hình khác.
- Vì bài học này nên SA-SPICE-v3 có ngay một lượt đối chiếu không dùng học tăng cường là SFT-v3.`);
foot();

// ---------- 9 · Bước cuộn (report/320 §37, §47) ----------
newSlide('Kết quả ở bước cuộn'); slide.hidden=true;
{ // [tên, toàn bộ, cuộn, thấp, cao]
  const D=[['SPICE ghép ngẫu nhiên','+0,08',0.53,null,null],['GSPO','−0,40',-2.12,-3.36,-0.98],['RLOO','0,00',-4.11,-5.70,-2.63],['DPO trực tuyến','−0,52',-4.50,-6.17,-2.99],['GRPO','−1,68*',-6.23,-8.30,-4.31],['REINFORCE++','−1,52*',-6.62,-8.65,-4.79],['Dr.GRPO','−1,48*',-6.75,-8.78,-4.88],['REINFORCE','−1,36*',-6.89,-9.00,-4.96],['SFT-cont, không RL','−1,48*',-7.42,-9.59,-5.43],['SCST','−1,72*',-7.81,-10.06,-5.76],['CISPO','−1,68*',-7.81,-10.04,-5.75],['DAPO','−2,12*',-8.08,-10.35,-5.96],['SAPO','−1,80*',-8.08,-10.29,-6.00],['PPO','−3,13*',-13.25,-16.02,-10.64]];
  const nt=JSON.parse(fs.readFileSync(path.join(KHO,'runs','rl_4_nhom','nontap','doc_nontap.json'),'utf8'));
  for(const [k,t] of [['rloo','RLOO'],['reinforce','REINFORCE'],['scst','SCST'],['ppo_l1','PPO']]){ const z=nt[k+' − S1 · scroll'], r=D.find(x=>x[0]===t); if(z.some((v,i)=>Math.abs(v-r[2+i])>0.006)) throw new Error('lệch nguồn '+t); }
  const kx=Object.keys(nt).find(k=>/− S1 · scroll/.test(k)&&Math.abs(nt[k][0]-0.53)<0.006); D[0][3]=nt[kx][1]; D[0][4]=nt[kx][2];
  T('Tỉ lệ câu nói đúng loại thao tác, chênh so với S1',0.40,0.70,9.2,0.34,{fontSize:14.5,bold:true,valign:'mid'});
  bangVe(0.40,1.08,[2.90,1.70,2.60,2.00],[['Thuật toán','Bước cuộn','Khoảng tin cậy 95%','Mọi bước không chạm'],...D.map(r=>[{t:r[0],b:r[0]==='GRPO'},dau(r[2]),`${dau(r[3])} đến ${dau(r[4])}`,r[1]])],{h:0.355,hh:0.42,fs:13,al:['left','center','center','center']});
  T('S1 nói đúng 83,97% số bước cuộn, GRPO còn 77,75%. SFT-cont không dùng RL cũng giảm. F1 cuộn của GRPO ở slide 8 không giảm theo, vì GRPO cũng ít nói cuộn nhầm hơn.',0.40,6.55,9.2,0.56,{fontSize:12.5,valign:'mid'}); }
note(`- Mở khi được hỏi về bước cuộn hoặc vì sao F1 thao tác không tăng.
- F1 thao tác không tăng, và phần kém đi rõ nhất nằm ở bước cuộn. Gặp bước cần cuộn, mô hình sau khi học thêm hay viết thành câu khác.
- SFT-cont không dùng RL mà cũng giảm, còn lượt bị gán nhầm điểm thưởng thì không giảm. Vậy phần giảm này đi cùng việc học câu mẫu của 1.000 màn hình, không riêng gì RL.
- Có thể vì 630 trên 1.000 màn hình đó là bước chạm nên mô hình nghiêng về viết câu chạm. Đây mới là phỏng đoán, chưa kiểm.
- GSPO, RLOO và DPO giảm ít nhất, nhưng Exec-Voronoi của ba thuật toán này cũng thấp.
- GRPO với μ bằng 2 giảm 1,06 điểm, khoảng tin cậy chứa 0, nhưng Exec-Voronoi chỉ được 59,71.
- Hình này đo tỉ lệ nói đúng ở bước cuộn. F1 của bước cuộn ở slide 8 còn tính cả lần nói cuộn nhầm. GRPO nói cuộn ít hơn nên nói nhầm cũng ít hơn, vì vậy F1 không giảm theo.
- Cột cuối tính trên 2.495 bước không chạm. Khi sinh lại câu để đo, 16 trên 20 câu trùng bản cũ.`);
foot();

// ---------- 16 · Hướng đã thử (report/OUTPUT_*, HUONG_DA_THU §2c, §2g) ----------
newSlide('Các hướng cải tiến đã thử'); slide.hidden=true;
bangVe(0.40,0.92,[3.25,2.35,3.60],[['Hướng','Mục đích','Kết quả'],
 [{t:'Thưởng thêm khi đúng loại thao tác, tăng trọng số cho loại hiếm',b:true},'Bớt sai ở bước quay lại','Bước quay lại không tốt hơn SFT-cont. Thưởng theo loại thao tác còn làm Exec-Voronoi giảm'],
 [{t:'Chọn vùng cần nói tới, rồi sửa từ trong lúc sinh câu',b:true},'Gọi đúng tên nút','Sửa được nhiều nhất 66 trên 622 bước sai, trong khi 104 bước đang đúng có thể thành sai'],
 [{t:'Cho mô hình biết vùng cần nói tới ở mọi từ của câu',b:true},'Câu nói về đúng vùng được chỉ','Chỉ sang vùng khác, câu vẫn nói về nút cũ. Không cặp nào trong 142 cặp đổi theo'],
 [{t:'Nối các đầu chú ý giữa hai tầng của mô hình',b:true},'Dùng lại vùng ảnh đã nhìn lúc đọc yêu cầu','Xác suất viết ra câu chuẩn không tăng, còn giảm nhẹ']],{h:1.02,hh:0.46,fs:14});
T('Hướng đầu đã huấn luyện đủ. Ba hướng sau dừng ở bước kiểm tra trên dữ liệu học, chưa huấn luyện đầy đủ.',0.40,5.66,9.2,0.70,{fontSize:14.5,valign:'mid'});
note(`- Mở khi được hỏi bốn hướng cải tiến ở slide 2.
- Tuần qua còn thử bốn cách khác, đều đi từ SFT-cont.
- Hướng đầu huấn luyện đủ bốn nhánh, chấm trên tập phát triển, mỗi nhánh một hạt giống, chưa chấm tập kiểm tra.
- Hướng thứ hai có 66 bước sửa được trên lý thuyết, nhưng chỉ 13 bước là có câu mẫu đạt đi qua đúng chỗ sửa. Phần cứu được thật còn ít hơn nữa.
- Hướng thứ ba chỉ học với vùng đúng, nên chưa loại được khả năng là do học chưa đủ.
- Nhìn chung, có vẻ mô hình đã quyết định nói về nút nào từ sớm, đưa thêm thông tin vào sau thì câu không đổi. Đây là suy đoán từ mấy phép thử này, chưa phải kết luận.`);
foot();

// ---------- Dự phòng 1 · ba độ đo ----------
newSlide('Chênh lệch so với GRPO'); slide.hidden=true;
{ const o=(t,k)=>{ if(t===GOC) return 'mốc so'; const z=cap(t,k); return {t:`${z.t}${z.sig?'*':''} (${dau(z.lo)} đến ${dau(z.hi)})`,c:z.sig?(z.d<0?BAD:OK):INK}; };
  const ds=[...TT.map(q=>[q.ten,q.t]),['SFT-cont',CK],['S1','S1'],['SPICE, từ SFT-cont',SP],['SA-SPICE-v3',SA]];
  bangVe(0.40,0.78,[2.00,2.40,2.40,2.40],[['Mô hình','Exec-Voronoi','Exec D.3','GA'],...ds.map(([n,t])=>[{t:n,b:t===GOC},o(t,'vor'),o(t,'box'),o(t,'ga')])],{h:0.345,hh:0.40,fs:12.5,al:['left','center','center','center'],to:i=>ds[i][1]===GOC});
  T('Trong ngoặc là khoảng tin cậy 95%. Dấu * là khoảng tin cậy không chứa 0.',0.40,6.80,9.2,0.34,{fontSize:12,valign:'mid'}); }
note(`- Mở khi được hỏi kết quả có đổi theo độ đo không.
- SCST, CISPO và SFT-cont không khác GRPO ở cả ba độ đo.
- SA-SPICE-v3 cao hơn GRPO ở cả ba độ đo nhưng mọi khoảng tin cậy đều chứa 0.`);
foot();

// ---------- Dự phòng 2 · F1 từng loại ----------
newSlide('F1 theo từng loại thao tác'); slide.hidden=true;
{ const ds=[['Câu chuẩn','Câu chuẩn'],['Qwen gốc','Qwen gốc (Base)'],['S1','S1'],['SFT-cont',CK],['GRPO',GOC],['SCST','SCST'],['PPO','PPO λ=1'],['GRPO + BERTScore','GRPO + BERTScore'],['SA-SPICE-v3',SA]], ks=['click','scroll','input_text','open_app','navigate_back'];
  bangVe(0.40,0.95,[2.30,1.05,1.05,1.15,1.45,1.05,1.15],[['Mô hình','Chạm','Cuộn','Nhập chữ','Mở ứng dụng','Quay lại','Trung bình'],...ds.map(([n,t])=>[{t:n,b:t===GOC},...ks.map(k=>vn(DL.f1[t].F1[k])),{t:vn(DL.f1[t].macro5),b:true}])],{h:0.48,hh:0.46,fs:14,fsh:13,al:['left',...Array(6).fill('center')],to:i=>ds[i][1]===GOC});
  T('Số bước mỗi loại: chạm 4.463, cuộn 755, nhập chữ 494, mở ứng dụng 469, quay lại 270. Còn 505 bước chờ và 2 bước về màn hình chính không có cột riêng, nhưng câu viết nhầm ở các bước đó vẫn làm giảm độ chính xác của năm loại trên.',0.40,5.95,9.2,0.80,{fontSize:13,valign:'mid'}); }
note(`- Câu chuẩn chỉ được 94,87, vì bộ đọc loại thao tác dựa trên từ khoá.
- Ở GRPO, F1 bước cuộn vẫn nhỉnh hơn S1 dù tỉ lệ đúng giảm, vì mô hình nói cuộn ít hơn nên ít nói nhầm hơn.`);
foot();

// ---------- Dự phòng 3 · ACU ----------
newSlide('Kết quả trên tác vụ S1 chưa gặp'); slide.hidden=true;
{ T('Exec-Voronoi trên 1.484 bước chạm của các tác vụ không có trong dữ liệu học của S1',0.40,0.80,9.2,0.34,{fontSize:14.5,bold:true,color:FOOTB,valign:'mid'});
  cot([['Câu chuẩn',71.70],['GRPO',56.74],['GRPO chạy lại',56.27],['SFT-cont, không RL',55.66],['S1',52.16],['SPICE ghép ngẫu nhiên',51.48]].map(q=>({ten:q[0],gt:[q[1]]})),['Exec-Voronoi'],0.40,1.15,9.2,3.55,0,80,20,{fs:13});
  bangVe(0.40,4.80,[4.6,1.6,3.0],[['Phép so','Chênh','Khoảng tin cậy 95%'],['GRPO so với S1',{t:'+4,58',b:true,c:OK},'+3,17 đến +6,05'],['SFT-cont so với S1',{t:'+3,50',b:true,c:OK},'+2,37 đến +4,68'],['GRPO so với SFT-cont',{t:'+1,08',b:true,c:GREY},'0,00 đến +2,13']],{h:0.44,fs:14,al:['left','center','center']}); }
note(`- Phần dữ liệu này không có khung phần tử nên chưa tính được Exec D.3.
- Mức tăng 4,58 điểm trước đây dễ đọc thành công của RL. Khi thêm mốc SFT-cont thì thấy 3,50 điểm có được chỉ nhờ học tiếp câu mẫu.
- GRPO hơn SFT-cont 1,08 điểm, khoảng tin cậy chạm 0, p bằng 0,068, nên chưa kết luận.
- GRPO hơn lượt ghép ngẫu nhiên 5,26 điểm, khoảng tin cậy từ 3,81 đến 6,79. Điều này khớp với kết quả tráo điểm thưởng trên tập kiểm tra chính.
- Luận văn đang dùng con số 4,58 và cần sửa lại cách diễn giải.`);
foot();


// ---------- Dự phòng 4 · Bài gốc ----------
newSlide('Bài gốc của 12 thuật toán'); slide.hidden=true;
{ const kh=q=>{ const [m,y]=q.d.split('/').map(Number); return y*12+m; }, ds=TT.map(q=>q.p).sort((a,b)=>kh(PUB[b])-kh(PUB[a])||PUB[b].link.localeCompare(PUB[a].link));
  bangVe(0.40,0.80,[1.75,1.05,2.05,4.35],[['Thuật toán','Công bố','Nơi đăng','Bài gốc'],...ds.map(t=>[{t:t==='PPO + GAE'?'PPO':t,b:true},PUB[t].d,PUB[t].hn.replace('Tạp chí ',''),PUB[t].src.replace(/, "/,', “').replace(/"/,'”')])],{h:0.445,hh:0.40,fs:12,fsh:13,al:['left','center','left','left'],to:i=>ds[i]==='GRPO'});
  T('Tháng và năm là lúc có bản công khai đầu tiên. Ghi arXiv là chưa tìm thấy bản đăng ở hội nghị.',0.40,6.68,9.2,0.36,{fontSize:12,valign:'mid'}); }
note(`- Sáu thuật toán ra từ năm 2025, sau GRPO: REINFORCE++, DAPO, Dr.GRPO, CISPO, GSPO, SAPO.`);
foot();

const MO_DAU=t=>`## Cách dùng trong 20 phút

- Đọc hết 15 slide chính khoảng ${t} (ước lượng ở tốc độ 145 tiếng mỗi phút, chưa bấm giờ thật). Phần còn lại để hỏi đáp.
- Mạch nói: hai câu hỏi còn lại từ đầu tháng 11, cách chấm, câu trả lời về GRPO, câu trả lời về SPICE, phương pháp mới, xin ý kiến.
- Nói chậm ở slide 6, 10, 12 và 13. Đây là bốn slide mang kết quả chính.
- Nếu trễ giờ thì lướt slide 5, 7, 8 và 9, mỗi slide một câu.
- Bảy slide cuối đang ẩn. Khi trình chiếu, gõ số slide rồi nhấn Enter là mở được: 16 là GRPO và SFT-cont, 17 là bước cuộn, 18 là các hướng đã thử.`;
const HOI_KHO=`## Hỏi đáp: những câu dễ bị hỏi

**Vậy học tăng cường có hơn học tiếp câu mẫu không?** (mở slide 16)
- Chưa chứng minh được. Lượt GRPO cao nhất hơn SFT-cont 0,49 điểm, khoảng tin cậy chứa 0. Lấy trung bình ba lượt GRPO thì hai bên gần bằng nhau.
- Điều đã chắc là GRPO hơn S1, và nội dung điểm thưởng có tác dụng.
- SFT-v3 đang chạy để trả lời câu này cho SA-SPICE-v3. Với GRPO thì cần thêm hạt giống cho SFT-cont.

**SCST gần bằng GRPO, sao vẫn chọn GRPO?**
- Hai thuật toán chưa tách được nhau. GRPO cao hơn một chút ở GA và cả hai Exec, SCST cao hơn một chút ở F1 thao tác, ROUGE-L và BERTScore.
- Chọn GRPO vì độ đo chính là Exec, và GRPO đã chạy lại ba lượt nên biết được mức dao động. Không nói GRPO tốt nhất.

**Lấy lượt cao nhất có phải chọn số đẹp không?**
- Bảng ghi rõ cả ba lượt: 60,65, 59,94 và 59,74. Lấy trung bình ba lượt thì vẫn hơn S1 1,00 điểm, khoảng tin cậy từ 0,28 đến 1,72.

**Tăng có 1,55 điểm thì ít quá?**
- Câu chuẩn cũng chỉ được 75,73, nên khoảng còn lại từ S1 tới câu chuẩn là hơn 16 điểm, không phải 41 điểm.
- Vẫn phải nhận là mức tăng nhỏ. Phần tăng lớn nhất đến từ bước học câu mẫu.

**Sao ở bước cuộn lại kém đi?** (mở slide 17)
- S1 nói đúng 83,97% số bước cuộn, GRPO còn 77,75%. SFT-cont không dùng học tăng cường cũng giảm, nên không riêng gì GRPO.
- Có thể do 630 trên 1.000 màn hình học tiếp là bước chạm. Đây là phỏng đoán, chưa kiểm.`;

if(PAGE!==TOTAL) throw new Error(`PAGE ${PAGE} khác TOTAL ${TOTAL}`);
pptx.writeFile({fileName:process.env.OUT_PPTX||path.join(__dirname,'..','BAO_CAO_THAY_30_12.pptx')}).then(()=>{
  const md=['# Kịch bản: báo cáo tiến độ cho thầy (30/12/2026)','','Đi kèm `slides/BAO_CAO_THAY_30_12.pptx`. Sinh tự động từ `slides/build/build_bao_cao_thay_30_12.js`; sửa lời ở script, không sửa tay file này.',''];
  // Ước lượng giờ nói: 145 tiếng/phút, số thập phân đọc khoảng 5 tiếng, thuật ngữ tiếng Anh 3 tiếng, thêm 10 giây mỗi slide để chuyển và chỉ hình
  const giay=t=>{ let n=0; for(const w of t.replace(/^- /gm,'').split(/\s+/)) n+=/\d[.,]\d/.test(w)?5:/\d/.test(w)?2:/[A-Z]{2}|Exec|Qwen|Android|Aguvis/.test(w)?3:/\p{L}/u.test(w)?1:0; return Math.round((n/145*60+10)/5)*5; }, mm=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
  let tong=0; const dong=NOTES.map(n=>{ if(n.page>CHINH) return `## Slide ${n.page} (ẩn): ${n.title}`; const g=giay(n.t); tong+=g; return `## Slide ${n.page}: ${n.title} (${mm(g)}, xong lúc ${mm(tong)})`; });
  md.push(MO_DAU(mm(tong)),'');
  NOTES.forEach((n,i)=>md.push(dong[i],n.t,'')); console.log('giờ nói',mm(tong));
  md.push(HOI_KHO,'');
  md.push(`## Hỏi đáp: vì sao dùng Exec

**Trả lời ngắn**

Câu hướng dẫn viết ra là để người ta làm theo, nên cần đo xem làm theo câu đó có tới đúng nút không. Các độ đo lời văn chỉ so câu với câu chuẩn nên không trả lời được. Exec đưa câu cho một mô hình khác làm theo, rồi xem có đúng thao tác và đúng nút không.

**Sao không dùng BLEU, ROUGE là đủ?**
- Cùng một nút có nhiều cách gọi. Câu gọi khác câu chuẩn vẫn có thể dẫn tới đúng nút mà bị điểm thấp.
- Ngược lại, câu chỉ sai một chữ quan trọng vẫn được điểm cao. Lấy câu chuẩn, đổi “Click” thành “Swipe up”, SPICE vẫn cho 0,919 trên thang 1. Exec tính câu này là sai. Phép thử này làm trên tập phát triển.
- Slide 12 cũng cho thấy hai loại độ đo xếp hạng khác nhau. Thưởng bằng chrF có BLEU-4 thấp nhất nhưng Exec-Voronoi cao nhất. Các mức chênh Exec ở đây nhỏ, chỉ nên dùng để minh hoạ.
- Zhao và cộng sự, EACL 2021, đã chỉ ra BLEU, ROUGE, METEOR và CIDEr đánh giá kém các câu chỉ đường. Bài đó có người thật đi theo câu, còn ở đây là mô hình làm theo.
- Lời văn vẫn được báo cáo đủ ở nhóm 3.

**Sao không dùng GA?**
- GA không xét câu nói gì. Ở ví dụ slide 3, câu bảo cuộn lên mà GA vẫn tính đúng, vì bộ trỏ lúc nào cũng phải chọn một điểm.

**Vì sao chọn Voronoi?**
- Lỗi cần bắt nhất là câu gọi nhầm sang nút bên cạnh, vì màn hình điện thoại có nhiều nút sát nhau. Khung 14% bỏ lọt lỗi này.
- Ví dụ thật trong tập kiểm tra: câu chuẩn là “Click on the product nature option”, S1 viết “Select the Gender option”. Hai mục nằm sát nhau, điểm chạm lệch 131 điểm ảnh, vẫn lọt khung 14%. Voronoi tính là sai, vì điểm chạm gần một mục khác hơn.
- Ba cách chấm đã được thử trên 250 bước, mỗi bước bốn lần, trước khi huấn luyện mô hình nào:

| Cách chấm | Chạm đúng nút, lệch 3%: vẫn tính đúng | Chạm nhầm nút bên cạnh: vẫn tính đúng |
|---|---|---|
| Khung 14% | 100,0% | 84,3% |
| Khung 14% và Voronoi | 99,7% | 2,8% |
| Khung nút gần nhất | 78,6% | 4,8% |

- Khung 14% quá dễ, khung nút gần nhất thì đánh sai oan nhiều. Voronoi là cách duy nhất làm được cả hai việc.
- Điểm yếu: hai nút có tâm cách nhau dưới khoảng 63 điểm ảnh được gộp làm một, nên nhầm giữa hai nút rất sát thì không bắt được.

**So với Exec D.3 thì sao?**
- Exec D.3 dựa vào khung của nút. Khung nào quá rộng thì chạm lệch xa vẫn được tính đúng.
- Cần khai rõ: phần Voronoi là do đề tài đặt ra, còn D.3 lấy từ bài AndroidControl, NeurIPS 2024. Vì vậy luôn báo cả hai. Hai độ đo cho cùng hướng ở các phép so chính.

**Exec có dễ dãi không?**
- Không. Câu vô nghĩa “Tap the button.” chỉ được 12,0. Lấy câu đúng của một màn hình khác chỉ được 6,1. Hai số này đo trên mẫu 800 bước.
- Nếu chỉ dùng khung 14% thì câu vô nghĩa được tới 20,5. Đây là lý do thêm điều kiện nút gần nhất.

**Sao điểm chỉ khoảng 60?**
- Câu chuẩn do người viết cũng chỉ được 75,73, vì bộ trỏ có lúc chạm sai dù câu đúng. Vì vậy nên đọc 60,65 cạnh mốc 75,73, không đọc trên thang 100.

**Bộ trỏ có đáng tin không?**
- Có hai điểm yếu phải nói thật: UGround từng học AndroidControl và cùng họ Qwen với mô hình viết câu.
- Đã đổi sang bộ trỏ khác để kiểm. GRPO vẫn hơn S1: 1,55 điểm với UGround, 1,55 với UI-Venus, 0,69 với Phi-4. Phi-4 không thuộc họ Qwen.
- Chưa có người thật làm theo câu để đối chiếu. Đây là giới hạn còn lại.

**Exec tốt vậy sao không dùng làm phần thưởng luôn?**
- Dùng cùng một bộ trỏ để thưởng rồi để chấm thì mô hình có thể học cách chiều bộ trỏ, điểm tăng mà câu không tốt hơn. Vì vậy phần thưởng là SPICE, còn bộ trỏ chỉ dùng lúc chấm.
`);
  fs.writeFileSync(path.join(__dirname,'..','KICH_BAN_BAO_CAO_THAY_30_12.md'),md.join('\n'));
  console.log('PAGE',PAGE);
});
