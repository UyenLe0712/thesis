const pptxgen = require('pptxgenjs');
const path = require('path');

const pptx = new pptxgen();
pptx.defineLayout({ name: 'A43', width: 10, height: 7.5 });
pptx.layout = 'A43';
pptx.author = 'Le Doan Phuong Uyen';
pptx.subject = 'Cac thuat toan RL so voi GRPO';
pptx.title = 'Phat sinh tu dong huong dan su dung phan mem dua tren LLM';
pptx.lang = 'vi-VN';

const W = 10, H = 7.5, M = 0.55;
const TF = 'Cambria', MONO = 'Consolas';
const FOOTA='191132', FOOTB='25194B', FOOTC='4F417A', FOOTD='7A7099';
const BAR=FOOTB, ACCENT=FOOTC, ACCENT2=FOOTD;
const WHITE='FFFFFF', INK='1A1A1A', GREY='5A5A66', LIGHT='F3F2F5', RULE='D9D6DF';
const TITLE_FS=20, SECTION_FS=17, BODY_FS=16, TABLE_FS=13.2, SMALL_FS=12.5;
let slide, PAGE=0, BPAGE=0; const TOTAL=19;

function addText(t,o={}){ slide.addText(t,Object.assign({fontFace:TF,fontSize:BODY_FS,color:INK,margin:0,lineSpacingMultiple:1.25},o)); }
function rect(x,y,w,h,fill,o={}){ slide.addShape(o.radius?pptx.ShapeType.roundRect:pptx.ShapeType.rect,{x,y,w,h,fill:{color:fill},line:o.line?{color:o.line,width:o.lw||1}:{color:fill,transparency:100},radius:o.radius||0}); }
function line(x,y,w,h,c=RULE,lw=1,end=false){ slide.addShape(pptx.ShapeType.line,{x,y,w,h,line:{color:c,width:lw,endArrowType:end?'triangle':'none'}}); }
function bar(section){
  rect(0,0,W,0.58,BAR);
  addText(section,{x:0.30,y:0,w:9.40,h:0.58,fontSize:18.2,bold:true,color:WHITE,valign:'mid',fit:'shrink'});
}
function footRow(label){ const y=H-0.26,h=0.26; rect(0,y,3,h,FOOTA);rect(3,y,3.7,h,FOOTB);rect(6.7,y,1.9,h,FOOTC);rect(8.6,y,1.4,h,FOOTD); addText('Luận văn thạc sĩ',{x:0,y,w:3,h,fontFace:MONO,fontSize:8,bold:true,color:WHITE,align:'center',valign:'mid'}); addText('Phát sinh tự động hướng dẫn sử dụng phần mềm dựa trên LLM',{x:3,y,w:3.7,h,fontSize:8,color:WHITE,align:'center',valign:'mid'}); addText('Lê Đoàn Phương Uyên',{x:6.7,y,w:1.9,h,fontSize:8,color:WHITE,align:'center',valign:'mid'}); addText(label,{x:8.6,y,w:1.4,h,fontSize:8,color:WHITE,align:'center',valign:'mid'}); }
function foot(){ PAGE++; footRow(`${PAGE}/${TOTAL}`); }
function footB(){ BPAGE++; footRow(''); }
const SECTION_META_OLD = {
  'Thiết kế': { n: 1, label: 'Thiết kế phép so' },
  'Các thuật toán': { n: 2, label: 'Các thuật toán đã chạy' },
  'Thuật toán': { n: 3, label: 'Lưới 1: đổi thuật toán, giữ thưởng SPICE' },
  'Phần thưởng': { n: 4, label: 'Lưới 2: đổi phần thưởng, giữ GRPO' },
  'Kết luận': { n: 5, label: 'Kết luận và việc còn lại' }
};
const sectionSlideCount = {};
function newSlide(section,topic=''){
  slide=pptx.addSlide();
  slide.background={color:WHITE};
  if(!section) return;
  const meta=null;
  if(!meta){ bar(topic?section+': '+topic:section); return; }
  const count=(sectionSlideCount[section]||0)+1;
  sectionSlideCount[section]=count;
  const heading=count===1
    ? `${meta.n}. ${meta.label}`
    : `${meta.n}.${count-1}. ${topic}`;
  bar(heading);
}
function bullets(items,x,y,w,o={}){ const gap=o.gap||0.88; items.forEach((it,i)=>{ const yy=y+i*gap; slide.addShape(pptx.ShapeType.ellipse,{x:x+0.02,y:yy+0.15,w:0.07,h:0.07,fill:{color:o.dot||ACCENT},line:{color:o.dot||ACCENT,transparency:100}}); addText(it,{x:x+0.23,y:yy,w:w-0.23,h:o.h||0.72,fontSize:o.fs||BODY_FS,color:o.color||INK,fit:'shrink',valign:'top',lineSpacingMultiple:1.25}); }); }
function box(x,y,w,h,t,o={}){ rect(x,y,w,h,o.fill||WHITE,{radius:o.radius||0,line:o.line||ACCENT2,lw:o.lw||1}); addText(t,{x,y,w,h,fontSize:o.fs||BODY_FS,bold:o.bold,color:o.color||INK,align:'center',valign:'mid',fit:'shrink'}); }
function source(t){ addText(t,{x:M,y:6.92,w:W-2*M,h:0.15,fontSize:8,italic:true,color:GREY,align:'right'}); }
function metricBadge(x,y,w,value,label,color=ACCENT){ addText(value,{x,y,w,h:0.55,fontSize:24,bold:true,color,align:'center',valign:'mid'}); addText(label,{x,y:y+0.58,w,h:0.52,fontSize:SMALL_FS,color:INK,align:'center',valign:'mid',fit:'shrink'}); }
function hbarChart(x,y,w,items,o={}){
  const labelW=o.labelW||2.15, valueW=o.valueW||0.92, gap=o.gap||0.16;
  const rowH=o.rowH||0.68, max=o.max||Math.max(...items.map(d=>d.value));
  const barX=x+labelW, barW=w-labelW-valueW-gap;
  items.forEach((d,i)=>{
    const yy=y+i*rowH;
    addText(d.label,{x,y:yy-0.01,w:labelW-0.12,h:0.40,fontSize:o.fs||13.6,bold:d.bold||false,color:d.labelColor||INK,valign:'mid',fit:'shrink'});
    rect(barX,yy+0.07,barW,0.28,o.track||'ECEAF0',{radius:0.04});
    rect(barX,yy+0.07,Math.max(0.06,barW*d.value/max),0.28,d.color||ACCENT,{radius:0.04});
    addText(d.text||String(d.value),{x:barX+barW+gap,y:yy-0.02,w:valueW,h:0.42,fontSize:o.fs||13.6,bold:d.bold||false,color:d.color||ACCENT,align:'right',valign:'mid',fit:'shrink'});
  });
}
function table(x,y,colW,rows,o={}){ let yy=y; rows.forEach(r=>{ const h=r.h||0.48; if(r.fill) rect(x,yy,colW.reduce((a,b)=>a+b,0),h,r.fill); let xx=x; r.cells.forEach((c,i)=>{ const cell=typeof c==='string'?{t:c}:c; if(cell.fill) rect(xx,yy,colW[i],h,cell.fill); addText(cell.t,{x:xx,y:yy,w:colW[i],h,fontSize:cell.fs||r.fs||o.fs||TABLE_FS,bold:cell.bold!=null?cell.bold:r.bold,color:cell.color||r.color||INK,align:cell.align||(o.align&&o.align[i])||'left',valign:'mid',fit:'shrink',italic:cell.italic}); xx += colW[i]; }); if(r.rule) line(x,yy+h,colW.reduce((a,b)=>a+b,0),0,r.rule===true?RULE:r.rule,1); yy += h; }); }

// ===== Bổ sung cho deck trình thầy 15/11 =====
const fs = require('fs');
const FIG = path.join(__dirname, '..', '..', 'thesis', 'figures');
const HL = 'EDE7F6', OK = '2E7D4F', BAD = 'B23A3A';
const NOTES = [];
function note(t){ t=t.trim(); slide.addNotes(t); NOTES.push({page:PAGE+1, hidden:!!slide.hidden, t}); }
function img(file,x,y,w,h){ slide.addImage({path:file,x,y,w,h}); }
function imgFit(file,pw,ph,x,y,w,h){ const r=Math.min(w/pw,h/ph),ww=pw*r,hh=ph*r; img(file,x+(w-ww)/2,y+(h-hh)/2,ww,hh); }
function vn(v,sign=true){ const s=(Math.abs(v)<0.005?0:v).toFixed(2).replace('.',','); return (sign&&v>0.004?'+':'')+s.replace('-','−'); }
// Biểu đồ rừng: chấm = mức chênh, vạch ngang = KTC 95%
function forest(x,y,w,rows,o={}){
  const labelW=o.labelW||2.75, valW=o.valW||2.05, rowH=o.rowH||0.50;
  const px=x+labelW+0.10, pw=w-labelW-valW-0.20, min=o.min, max=o.max;
  const X=v=>px+pw*(v-min)/(max-min);
  const top=y, bottom=y+rows.length*rowH;
  for(let t=Math.ceil(min*2)/2;t<=max+1e-9;t+=0.5){
    line(X(t),top,0,bottom-top,t===0?FOOTB:'E4E1EA',t===0?1.5:0.75);
    addText(vn(t,true),{x:X(t)-0.3,y:bottom+0.04,w:0.6,h:0.24,fontSize:10.5,color:GREY,align:'center'});
  }
  addText(o.axis||'Δ exec so với S1 (điểm)',{x:px,y:bottom+0.28,w:pw,h:0.26,fontSize:11,color:GREY,align:'center'});
  addText('Δ [KTC 95%]',{x:x+w-valW,y:top-0.34,w:valW,h:0.28,fontSize:11,color:GREY,align:'right'});
  rows.forEach((r,i)=>{
    const yy=top+i*rowH, cy=yy+rowH/2, c=r.color||FOOTC;
    if(r.fill) rect(x,yy+0.03,w,rowH-0.06,r.fill);
    addText(r.label,{x:x+0.08,y:yy,w:labelW-0.08,h:rowH,fontSize:o.fs||13,bold:!!r.bold,italic:!!r.italic,color:r.italic?GREY:INK,valign:'mid',fit:'shrink'});
    line(X(r.lo),cy,X(r.hi)-X(r.lo),0,c,2.25);
    slide.addShape(pptx.ShapeType.ellipse,{x:X(r.d)-0.085,y:cy-0.085,w:0.17,h:0.17,fill:{color:c},line:{color:WHITE,width:1}});
    addText(`${vn(r.d)} [${vn(r.lo)}; ${vn(r.hi)}]`,{x:x+w-valW,y:yy,w:valW,h:rowH,fontSize:(o.fs||13)-1,bold:!!r.bold,color:r.italic?GREY:c,align:'right',valign:'mid'});
  });
}

// Thẻ mô tả một thuật toán
function card(x,y,w,h,c){
  rect(x,y,w,h,WHITE,{line:RULE,lw:1});
  rect(x,y,w,0.08,c.color||FOOTC);
  addText(c.name,{x:x+0.15,y:y+0.18,w:w-0.3,h:0.40,fontSize:17,bold:true,color:FOOTB,fit:'shrink'});
  addText(c.src,{x:x+0.15,y:y+0.58,w:w-0.3,h:c.src.includes('\n')?0.66:0.42,fontSize:10.8,color:GREY,valign:'top',fit:'shrink'});
  const bh=c.badge?0.95:0; const top=c.src.includes('\n')?1.30:1.05; const inner=h-top-0.05-bh-0.12; const h1=inner*(c.split||0.48);
  addText([{text:'Là gì: ',options:{bold:true,color:FOOTC}},{text:c.what}],{x:x+0.15,y:y+top,w:w-0.3,h:h1,fontSize:12.4,valign:'top',fit:'shrink'});
  addText([{text:'Khác GRPO: ',options:{bold:true,color:FOOTC}},{text:c.diff}],{x:x+0.15,y:y+top+0.05+h1,w:w-0.3,h:inner-h1,fontSize:12.4,valign:'top',fit:'shrink'});
  if(c.badge){ const by=y+h-bh-0.10; rect(x+0.15,by,w-0.3,bh,c.badgeFill||LIGHT);
    addText(c.badge,{x:x+0.15,y:by+0.05,w:w-0.3,h:0.50,fontSize:c.badgeFs||22,bold:true,color:c.badgeColor||FOOTB,align:'center',valign:'mid',fit:'shrink'});
    addText(c.badgeSub||'',{x:x+0.15,y:by+0.55,w:w-0.3,h:0.34,fontSize:10.8,color:GREY,align:'center',valign:'mid',fit:'shrink'}); }
}
function groupHead(t){ addText(t,{x:M,y:0.74,w:8.9,h:0.46,fontSize:14.4,color:FOOTB,align:'center',valign:'mid',fit:'shrink'}); }


// Khung chữ có vạch màu bên trái
function panel(x,y,w,h,title,body,o={}){
  rect(x,y,w,h,o.fill||LIGHT);
  rect(x,y,0.07,h,o.bar||FOOTC);
  addText(title,{x:x+0.22,y:y+0.10,w:w-0.35,h:0.36,fontSize:o.tfs||14,bold:true,color:o.tcolor||FOOTB,fit:'shrink'});
  addText(body,{x:x+0.22,y:y+0.50,w:w-0.35,h:h-0.58,fontSize:o.fs||13,valign:'top',fit:'shrink',lineSpacingMultiple:1.2});
}
const ST_COLOR={'Đã chạy':OK,'Đang chạy dở':'B8860B','Mới chạy thử':'B8860B','Dự định':ACCENT2};
function chip(t){ const c=ST_COLOR[t]||ACCENT2; rect(7.55,0.74,2.05,0.40,c); addText(t,{x:7.55,y:0.74,w:2.05,h:0.40,fontSize:13,bold:true,color:WHITE,align:'center',valign:'mid'}); }
// Một slide cho một thuật toán: hiểu nôm na · cách tính · khác GRPO · cấu hình trong lưới
function algo(o){
  newSlide(o.sec,o.title);
  addText(o.src,{x:M,y:0.74,w:6.9,h:0.40,fontSize:12.4,color:GREY,valign:'mid',fit:'shrink'});
  chip(o.status);
  const top=1.28, hTop=o.hTop||3.35;
  panel(0.40,top,5.25,hTop,'Hiểu nôm na',o.idea,{fs:o.ideaFs||13.2});
  panel(5.80,top,3.80,hTop,'Cách tính',o.how,{fill:HL,bar:FOOTB,fs:o.howFs||12.6});
  const y2=top+hTop+0.15, h2=o.cfg?1.30:2.20;
  panel(0.40,y2,9.20,h2,'Khác GRPO ở đâu',o.diff,{fs:13});
  if(o.cfg){ const y3=y2+h2+0.12; rect(0.40,y3,9.20,6.88-y3,WHITE,{line:RULE});
    addText([{text:'Trong lưới của mình: ',options:{bold:true,color:FOOTC}},{text:o.cfg}],{x:0.55,y:y3,w:8.95,h:6.88-y3,fontSize:12.2,valign:'mid',fit:'shrink'}); }
  note(o.notes);
  foot();
}

// 1 · Bìa
newSlide();
rect(0,0,W,0.66,FOOTA);
addText('ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  -  TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN',{x:0,y:0,w:W,h:0.66,fontSize:14,bold:true,color:WHITE,align:'center',valign:'mid'});
rect(0.8,1.18,W-1.6,2.5,FOOTB,{radius:0.08});
addText('BÁO CÁO TIẾN ĐỘ LUẬN VĂN THẠC SĨ',{x:0.8,y:1.45,w:W-1.6,h:0.35,fontSize:14,bold:true,color:WHITE,align:'center'});
addText('CÁC THUẬT TOÁN RL\nĐÃ CHẠY VÀ DỰ ĐỊNH CHẠY',{x:0.95,y:1.96,w:W-1.9,h:1.45,fontSize:26,bold:true,color:WHITE,align:'center',valign:'mid',fit:'shrink'});
addText('Học viên thực hiện: Lê Đoàn Phương Uyên',{x:0.8,y:4.55,w:W-1.6,h:0.4,fontSize:16,bold:true,align:'center'});
addText('Giáo viên hướng dẫn: TS. Nguyễn Hồng Bửu Long',{x:0.8,y:5.0,w:W-1.6,h:0.4,fontSize:16,bold:true,align:'center'});
addText('TP. Hồ Chí Minh - 11/2026',{x:0.8,y:5.88,w:W-1.6,h:0.35,fontSize:13,align:'center'});
note(`- Việc giao ngày 1/11: so GRPO với các thuật toán RL khác.
- Deck này chỉ giới thiệu từng thuật toán: là gì, của bài nào, năm nào, khác GRPO chỗ nào. Không trình kết quả.`);
foot();

// 2 · RL dạy mô hình viết câu thế nào + bản đồ
newSlide('Tổng quan','RL dạy mô hình viết câu hướng dẫn thế nào');
const sy=0.95;
box(0.45,sy,1.75,1.00,'Màn hình\n+ tác vụ',{fill:LIGHT,line:RULE,fs:13.4,bold:true,radius:0.06});
line(2.22,sy+0.50,0.40,0,ACCENT,1.5,true);
box(2.66,sy,1.95,1.00,'Mô hình viết\nvài câu thử',{fill:LIGHT,line:RULE,fs:13.4,bold:true,radius:0.06});
line(4.63,sy+0.50,0.40,0,ACCENT,1.5,true);
box(5.07,sy,1.75,1.00,'Chấm điểm\ntừng câu (SPICE)',{fill:LIGHT,line:RULE,fs:13.4,bold:true,radius:0.06});
line(6.84,sy+0.50,0.40,0,ACCENT,1.5,true);
box(7.28,sy,2.27,1.00,'Câu tốt: viết nhiều hơn\nCâu dở: viết ít đi',{fill:HL,line:ACCENT2,fs:12.8,bold:true,radius:0.06,color:FOOTB});
addText('Mọi thuật toán đều theo vòng này. Chúng chỉ khác nhau ở câu hỏi: "tốt" là tốt hơn so với cái gì, và đẩy mạnh bao nhiêu.',{x:M,y:2.12,w:8.9,h:0.55,fontSize:13.6,bold:true,color:FOOTB,align:'center',valign:'mid',fit:'shrink'});
table(0.45,2.80,[1.95,4.25,1.55,1.40],[
  {cells:['Nhóm','Thuật toán','Năm','Đã chạy'],fill:FOOTB,color:WHITE,bold:true,h:0.40,fs:12.4},
  {cells:[{t:'Mốc',bold:true},'GRPO','2024','✓'],h:0.40,rule:true,fs:12.4},
  {cells:[{t:'Họ REINFORCE',bold:true},'REINFORCE · SCST · RLOO','1992 · 2017 · 2024','✓'],h:0.40,rule:true,fs:12.4},
  {cells:[{t:'Có mạng đoán điểm',bold:true},'A2C · PPO + GAE','2016 · 2017','thử · ✓'],h:0.40,rule:true,fs:12.4},
  {cells:[{t:'Bản sửa GRPO 2025',bold:true},'Dr.GRPO · DAPO · GSPO · REINFORCE++','2025','✓ · ✓ · dở · dở'],h:0.40,rule:true,fs:12.4},
  {cells:[{t:'Học theo cặp câu',bold:true},'DPO trực tuyến','2023 · 2024','✓'],h:0.40,rule:true,fs:12.4},
  {cells:[{t:'Dự định',bold:true,color:FOOTC},'MIXER · MRT · bảy thuật toán đã có mã · TRPO, DQN, Quark, SeqGAN, ES','1999 đến 2022','chưa'],h:0.62,fs:12.4}
],{align:['left','left','center','center'],fs:12.4});
note(`- Vòng chung: đưa màn hình và tác vụ, mô hình viết vài câu, chấm SPICE từng câu, rồi tăng xác suất viết những câu điểm cao.
- Mỗi thuật toán trả lời khác nhau hai câu: so với mốc nào, và đẩy mạnh bao nhiêu.
- Thứ tự trình bày: GRPO làm mốc, rồi bốn nhóm đã chạy, cuối cùng là các thuật toán dự định chạy.
- "Dở" là đang chạy giữa chừng, chờ hạn mức máy 28/11. "Thử" là mới chạy thử 50 câu nhắc.`);
foot();

// 3 · GRPO
algo({sec:'Mốc',title:'GRPO',src:'Shao và cs., DeepSeekMath, arXiv 2024 · thuật toán DeepSeek-R1 dùng',status:'Đã chạy',
 idea:'Cùng một màn hình, mô hình viết 8 câu. Chấm điểm cả 8 câu, rồi so từng câu với điểm trung bình của chính nhóm đó.\n\nGiống chấm bài theo mặt bằng lớp: được 7 điểm là giỏi nếu cả lớp trung bình 5, là kém nếu cả lớp trung bình 9. Nhờ vậy đề dễ hay đề khó đều được chấm công bằng.\n\nKhông cần mạng phụ nào để đoán điểm, nên nhẹ máy.',
 how:'Lợi thế của câu i:\nAᵢ = (rᵢ − TB nhóm) / độ lệch chuẩn nhóm\n\nAᵢ > 0: tăng xác suất câu i\nAᵢ < 0: giảm\n\nPhép cắt: mỗi lần cập nhật, xác suất một token không đổi quá ±20%\nPhạt KL 0,04: không đi quá xa S1',
 diff:'Đây là mốc. Mọi thuật toán sau được trình bày theo chỗ chúng khác GRPO: mốc so sánh (trừ cho cái gì) và thang (chia cho cái gì).',
 cfg:'xuất phát từ S1, thưởng SPICE, 1.000 câu nhắc, 8 câu mỗi câu nhắc, 500 lần cập nhật. Mọi thuật toán khác giữ y nguyên những thứ này, chỉ đổi cách học.',
 notes:`- GRPO: Group Relative Policy Optimization, ra đời trong bài DeepSeekMath (2/2024), nổi tiếng sau DeepSeek-R1.
- Ý chính: so mỗi câu với trung bình nhóm câu của cùng màn hình, rồi chia cho độ lệch chuẩn nhóm.
- Không có mạng giá trị (critic) như PPO nên tiết kiệm bộ nhớ.
- Các lượt khác trong lưới giữ cùng điểm xuất phát, cùng câu nhắc, cùng thưởng; chỉ đổi thuật toán.`});

// 4 · REINFORCE
algo({sec:'Họ REINFORCE',title:'REINFORCE',src:'Williams, Machine Learning, 1992 · thuật toán gốc của cả họ',status:'Đã chạy',
 idea:'Viết một câu, chấm điểm. Điểm cao hơn mức điểm quen thuộc thì khuyến khích, thấp hơn thì bớt.\n\n"Mức quen thuộc" là trung bình điểm các lần gần đây, của mọi màn hình trộn lẫn.\n\nGiống so điểm bài hôm nay với điểm trung bình cả học kỳ của mình: không biết đề hôm nay dễ hay khó. Đề dễ thì câu nào cũng được khen, đề khó thì câu nào cũng bị chê.',
 how:'A = r − b\n\nb = trung bình trượt của điểm:\nb ← 0,9·b + 0,1·(điểm mới)\n\nKhông chia gì thêm.',
 diff:'GRPO so với 7 câu khác của cùng màn hình; REINFORCE so với trung bình chung của mọi màn hình. Tín hiệu bị lẫn độ khó của từng màn hình.',
 cfg:'mỗi màn hình vẫn sinh 8 câu như GRPO, chỉ đổi mốc thành trung bình trượt.',
 notes:`- REINFORCE là thuật toán gradient chính sách đầu tiên: điểm cao thì tăng xác suất, điểm thấp thì giảm.
- Mốc b chỉ để giảm nhiễu. Ở đây b là trung bình trượt với hệ số 0,9.
- Điểm yếu: không biết độ khó từng màn hình. Đây chính là chỗ GRPO cải thiện.`});

// 5 · SCST
algo({sec:'Họ REINFORCE',title:'SCST (Self-Critical Sequence Training)',src:'Rennie và cs., CVPR 2017 · chuẩn khi tối ưu CIDEr, SPICE trong chú thích ảnh',status:'Đã chạy',
 idea:'Trước khi thử, mô hình viết một câu "cẩn thận nhất": ở mỗi bước luôn chọn từ chắc chắn nhất (giải mã tham lam). Câu này làm bài mẫu của chính mô hình.\n\nSau đó viết các câu thử ngẫu nhiên. Câu thử nào điểm cao hơn bài mẫu thì khuyến khích.\n\nGiống tự so bài nháp với bài làm nghiêm túc nhất của mình trên cùng đề: chỉ thưởng khi nháp hay hơn bản mình vẫn hay viết.',
 how:'Aᵢ = r(câu thử i) − r(câu tham lam)\n\nCâu tham lam: luôn chọn token xác suất cao nhất\n\nKhông chia độ lệch chuẩn.',
 diff:'Mốc là điểm của một câu tham lam trên cùng màn hình, thay vì trung bình 8 câu. Không chia thang. Đây là tiền lệ trực tiếp của bài mình: tối ưu thẳng độ đo văn bản cho bài toán sinh câu từ ảnh.',
 cfg:'8 câu thử mỗi màn hình như GRPO, cộng một câu tham lam để làm mốc (tốn thêm một lượt sinh).',
 notes:`- SCST sinh ra cho chú thích ảnh: tối ưu thẳng CIDEr trên COCO.
- "Self-critical": mô hình tự phê bình bằng chính câu tham lam của nó.
- Gần với bài mình nhất về bài toán: sinh một câu ngắn từ ảnh, thưởng là độ đo văn bản.`});

// 6 · RLOO
algo({sec:'Họ REINFORCE',title:'RLOO (REINFORCE Leave-One-Out)',src:'Ahmadian và cs., ACL 2024 · "Back to Basics" (nhóm Cohere)',status:'Đã chạy',
 idea:'Viết 8 câu. Mỗi câu được so với trung bình của 7 câu còn lại, không tính chính nó.\n\nGiống chấm một bạn bằng cách so với trung bình các bạn khác trong lớp, bỏ điểm của bạn ấy ra cho công bằng: điểm của mình không được kéo mốc về phía mình.\n\nKhông chia cho độ lệch chuẩn, nên câu hơn nhiều điểm thì được đẩy mạnh hơn câu chỉ hơn chút ít.',
 how:'Aᵢ = rᵢ − (tổng r của 7 câu kia) / 7\n\nKhông chia gì thêm.',
 diff:'Mốc không chứa chính câu đang xét, và không chia độ lệch chuẩn. Về toán, gần như trùng Dr.GRPO, chỉ khác một hệ số nhân.',
 cfg:'8 câu mỗi màn hình, giống hệt GRPO trừ cách tính lợi thế.',
 notes:`- Bài gốc lập luận rằng với LLM đã qua SFT, không cần PPO phức tạp; REINFORCE với mốc leave-one-out là đủ.
- So với GRPO: bỏ chia độ lệch chuẩn, và mốc loại trừ chính câu đang xét.
- RLOO = (8/7) × Dr.GRPO, nên hai thuật toán chỉ khác bước học hiệu dụng.`});

// 7 · A2C
algo({sec:'Có mạng đoán điểm',title:'A2C (Advantage Actor-Critic)',src:'Mnih và cs., ICML 2016 (bài A3C; A2C là bản đồng bộ)',status:'Mới chạy thử',
 idea:'Thêm một "giám khảo dự đoán" (critic): nhìn màn hình và đoạn câu đang viết dở, đoán câu sẽ được mấy điểm.\n\nKhi câu viết xong, điểm thật cao hơn điểm đoán thì khuyến khích, thấp hơn thì bớt. Giám khảo cũng học dần để đoán sát hơn.\n\nGiống giáo viên nắm sức học từng em: chỉ khen khi em làm tốt hơn mức mình chờ đợi.',
 how:'Aₜ = r − V(trạng thái ở token t)\n\nV: mạng phụ (đầu giá trị gắn trên LoRA), học bằng sai số bình phương (V − r)²\n\nLợi thế tính cho từng token, không phải cả câu.',
 diff:'Mốc do một mạng học được đoán, không lấy từ nhóm câu. Tốn thêm bộ nhớ và chậm hơn. GRPO ra đời chính là để bỏ mạng này.',
 cfg:'đã viết mã và chạy thử 50 câu nhắc (chậm hơn GRPO khoảng 17%); chưa chạy đủ.',
 notes:`- Actor: mô hình viết câu. Critic: mạng đoán điểm.
- Lợi thế = điểm thật − điểm đoán. Đoán tốt thì nhiễu giảm mạnh.
- Khó với LLM: critic phải học đoán điểm từ câu viết dở, dễ đoán sai lúc đầu.
- Mới chạy thử, chưa chạy đủ 500 lần cập nhật.`});

// 8 · PPO
algo({sec:'Có mạng đoán điểm',title:'PPO + GAE',src:'PPO: Schulman và cs., arXiv 2017 · GAE: Schulman và cs., ICLR 2016 · thuật toán của InstructGPT',status:'Đã chạy',
 idea:'PPO là A2C cộng thêm một "cái phanh": mỗi lần cập nhật, xác suất viết một token không được đổi quá 20% so với trước. Học chậm mà chắc, không sợ một lô dữ liệu lạ làm hỏng mô hình.\n\nGAE là cách tính lợi thế cho từng token bằng cách trộn điểm đoán của critic ở các bước sau. Tham số λ chỉnh mức trộn: λ = 1 tin điểm thật cuối câu, λ nhỏ hơn tin critic nhiều hơn.',
 how:'Tỉ số ρ = π_mới / π_cũ\nMất mát = min(ρ·A, cắt(ρ, 0,8; 1,2)·A)\n\nGAE:\nδₜ = rₜ + V(t+1) − V(t)\nAₜ = Σₖ (γλ)ᵏ δₜ₊ₖ',
 diff:'Có critic như A2C, lợi thế tính theo token. Phép cắt thì GRPO cũng mượn lại từ PPO.',
 cfg:'chạy hai lượt λ = 1 và λ = 0,95. Mỗi lần cập nhật chỉ dùng một câu nhắc, nên chạy 1.000 lần cập nhật cho đủ 1.000 câu nhắc.',
 notes:`- PPO là thuật toán RL phổ biến nhất khi tinh chỉnh LLM trước GRPO (InstructGPT, ChatGPT).
- Phép cắt giữ mỗi bước cập nhật nhỏ, ổn định hơn A2C.
- GAE: trộn nhiều bước để cân bằng giữa nhiễu (tin điểm thật) và thiên lệch (tin critic).
- GRPO giữ phép cắt của PPO nhưng bỏ critic.`});

// 9 · Dr.GRPO
algo({sec:'Bản sửa GRPO 2025',title:'Dr.GRPO ("GRPO Done Right")',src:'Liu và cs., "Understanding R1-Zero-Like Training", arXiv 2025',status:'Đã chạy',
 idea:'Bài này chỉ ra GRPO có hai phép chia gây lệch và bỏ cả hai.\n\n1. Chia cho độ lệch chuẩn: đề quá dễ hay quá khó, 8 câu gần cùng điểm, độ lệch chuẩn nhỏ, nên chênh lệch nhỏ (thường là nhiễu) bị phóng to thành tín hiệu mạnh.\n\n2. Chia cho độ dài câu: câu sai mà dài thì mỗi token bị phạt nhẹ đi, nên mô hình dần viết câu sai dài dòng.',
 how:'Aᵢ = rᵢ − TB nhóm\n(không chia độ lệch chuẩn)\n\nGộp mất mát mọi token rồi chia cho một hằng số\n(không chia theo độ dài từng câu)',
 diff:'Bỏ hai phép chia, giữ mọi thứ khác. Ở bài mình câu chỉ khoảng 10 token, độ dài gần đều nhau, nên phép sửa thứ hai gần như không tác dụng; phép sửa thứ nhất thì nhắm đúng vì SPICE hay cho các câu cùng điểm.',
 cfg:'giữ phạt KL 0,04 như mọi lượt (bài gốc không dùng KL).',
 notes:`- "Dr." là Done Right: GRPO làm cho đúng.
- Thiên lệch độ khó: nhóm gần hoà được trọng số lớn bất thường.
- Thiên lệch độ dài: chủ yếu gây hại khi câu dài hàng nghìn token, như bài toán suy luận toán.
- Khác bài gốc: bài mình giữ phạt KL để công bằng với các lượt khác.`});

// 10 · DAPO
algo({sec:'Bản sửa GRPO 2025',title:'DAPO',src:'Yu và cs. (ByteDance Seed), arXiv 2025 · thử trên Qwen2.5-32B giải toán',status:'Đã chạy',
 idea:'Bốn mẹo cộng thêm vào GRPO. Mẹo quan trọng nhất là lấy mẫu động: nếu cả 8 câu cùng điểm thì không câu nào hơn câu nào, mô hình không học được gì từ nhóm đó. DAPO bỏ nhóm ấy và lấy câu nhắc khác bù vào cho đủ lô.\n\nGiống giáo viên bỏ những đề cả lớp đều được 10 hoặc đều được 0, vì đề đó không cho biết em nào giỏi hơn.',
 how:'1. Lấy mẫu động: bỏ nhóm hoà, sinh thêm bù\n2. Clip-Higher: nới cận trên phép cắt 0,2 → 0,28\n3. Mất mát theo token cả lô\n4. Không phạt câu bị cắt vì quá dài',
 diff:'Ở bài mình, ba mẹo sau gần như không có tác dụng: câu ngắn không bị cắt, mất mát theo token lưới đã dùng sẵn, và mỗi lô chỉ cập nhật một lần nên tỉ số luôn bằng 1, phép cắt không chạm tới. Chỉ lấy mẫu động là khác thật.',
 cfg:'giữ phạt KL 0,04 (bài gốc bỏ KL).',
 notes:`- DAPO: Decoupled Clip and Dynamic sAmpling Policy Optimization.
- Bài gốc cộng dồn từng mẹo và đo trên AIME; lấy mẫu động cho mức tăng lớn nhất.
- Lấy mẫu động tốn thêm lượt sinh câu vì phải bù nhóm bị bỏ.
- Ở bài mình chỉ lấy mẫu động là thay đổi thật so với GRPO.`});

// 11 · GSPO
algo({sec:'Bản sửa GRPO 2025',title:'GSPO (Group Sequence Policy Optimization)',src:'Zheng và cs. (nhóm Qwen), arXiv 2025 · dùng để train Qwen3',status:'Đang chạy dở',
 idea:'GRPO đặt "cái phanh" cho từng token: token nào đổi xác suất quá nhiều thì bị cắt. Với câu dài hàng nghìn token và mô hình MoE, từng token dao động rất mạnh, phanh từng token làm train dễ sập.\n\nGSPO đặt một cái phanh cho cả câu: lấy trung bình mức thay đổi của mọi token, cả câu cùng đi hoặc cùng dừng.',
 how:'Tỉ số cả câu:\ns = (π_mới(câu) / π_cũ(câu))^(1/độ dài)\n\nCắt s trong khoảng rất hẹp:\n1 − 3·10⁻⁴ đến 1 + 4·10⁻⁴\n\nLợi thế như GRPO.',
 diff:'Tỉ số chỉ khác 1 khi mỗi lô câu sinh ra được dùng để cập nhật từ hai lần trở lên (μ ≥ 2). Với μ = 1 như mọi lượt khác, GSPO trùng GRPO. Vì vậy chạy GSPO với μ = 2, kèm một lượt GRPO μ = 2 để so cho công bằng.',
 cfg:'GSPO và GRPO μ = 2 đã chạy 750/1.000 lần cập nhật, chờ hạn mức máy 28/11.',
 notes:`- GSPO sinh ra từ vấn đề của nhóm Qwen khi train mô hình MoE: tỉ số theo token quá nhiễu.
- Ở bài mình mô hình 3B dày đặc, câu ngắn, nên lý do gốc gần như vắng mặt.
- μ là số lần dùng lại một lô câu đã sinh. Lưới mặc định μ = 1.
- Cần GRPO μ = 2 làm nhánh so sánh, nếu không thì không biết khác biệt do GSPO hay do μ = 2.`});

// 12 · REINFORCE++
algo({sec:'Bản sửa GRPO 2025',title:'REINFORCE++',src:'Hu và cs. (OpenRLHF), arXiv 2025',status:'Đang chạy dở',
 idea:'GRPO chuẩn hoá trong từng nhóm 8 câu. REINFORCE++ vẫn trừ trung bình nhóm, nhưng chia cho độ lệch chuẩn của cả lô gồm nhiều màn hình.\n\nGiống chấm theo thang chung của cả kỳ thi thay vì thang riêng của từng đề: đề nào cả lớp làm gần như nhau thì chênh lệch nhỏ vẫn chỉ là chênh lệch nhỏ, không bị phóng to.',
 how:'Aᵢ = (rᵢ − TB nhóm) / độ lệch chuẩn cả lô\n\nBài gốc dùng lô từ 1.024 câu trở lên, nên mẫu số gần như hằng số.',
 diff:'Chỉ đổi mẫu số. Lô thường của lưới chỉ 16 câu (2 câu nhắc × 8) nên "cả lô" gần trùng "từng nhóm". Lô 128 câu hết RAM khi xử lý ảnh; đang chạy lô 64 câu (8 câu nhắc × 8), là bản xấp xỉ bài gốc.',
 cfg:'lô 64 đã chạy 70/125 lần cập nhật, chờ hạn mức máy. Cần thêm một lượt GRPO cùng lô 64 để so công bằng.',
 notes:`- REINFORCE++ lập luận chuẩn hoá cục bộ theo từng câu nhắc bị thiên lệch, dùng thống kê cả lô thì ổn định hơn.
- Ý tưởng chỉ phát huy khi lô đủ lớn. Lô của mình nhỏ vì mỗi câu nhắc kèm một ảnh màn hình.
- Lô 64 nghĩa là ít lần cập nhật hơn (125 so với 500) trên cùng 1.000 câu nhắc.`});

// 13 · DPO trực tuyến
algo({sec:'Học theo cặp câu',title:'DPO trực tuyến',src:'DPO: Rafailov và cs., NeurIPS 2023 · bản trực tuyến: Guo và cs., arXiv 2024',status:'Đã chạy',
 idea:'Không chấm theo thang điểm. Chỉ dạy mô hình một điều: "câu A hay hơn câu B".\n\nTrong 8 câu vừa sinh, lấy câu điểm cao nhất làm câu được thích và câu điểm thấp nhất làm câu không thích. Mô hình được chỉnh để tăng xác suất câu được thích so với câu không thích.\n\n"Trực tuyến" nghĩa là cặp câu được tạo ngay trong lúc train từ chính mô hình, không lấy từ bộ dữ liệu có sẵn.',
 how:'Mất mát = −log σ(β·[Δ⁺ − Δ⁻])\n\nΔ = log π(câu) − log π_S1(câu)\n+ : câu được thích\n− : câu không thích\n\nβ = 0,1',
 diff:'Bỏ 6 câu ở giữa, và bỏ độ lớn chênh lệch điểm: hơn 0,01 hay hơn 0,5 đều chỉ là "A hơn B". GRPO dùng cả 8 câu và dùng đúng độ lớn của điểm.',
 cfg:'nhóm 8 câu cùng điểm thì bỏ vì không tạo được cặp.',
 notes:`- DPO là cách học theo ưu tiên phổ biến nhất sau PPO, không cần mô hình thưởng hay critic.
- Bản gốc là ngoại tuyến (cặp có sẵn). Ở đây dùng bản trực tuyến cho công bằng với GRPO.
- Cái giá: chỉ dùng 2 trên 8 câu và chỉ dùng thứ tự, không dùng độ lớn điểm.`});

// 14 · Ví dụ số
newSlide('So sánh','Cùng điểm thưởng, mỗi thuật toán đẩy bao nhiêu');
addText('Màn hình A: 4 câu được 0 · 1 · 0 · 1 (khác biệt rõ). Màn hình B: 0,1 · 0,3 · 0,1 · 0,3 (gần như hoà). Ô là lợi thế của câu tốt / câu dở.',{x:M,y:0.80,w:8.9,h:0.60,fontSize:13.6,color:FOOTB,align:'center',valign:'mid',fit:'shrink'});
table(0.60,1.60,[1.90,2.20,2.05,1.35,1.30],[
  {cells:['Thuật toán','Mốc','Chia cho','Màn hình A','Màn hình B'],fill:FOOTB,color:WHITE,bold:true,h:0.48,fs:12.8},
  {cells:[{t:'GRPO',bold:true},'TB nhóm','độ lệch chuẩn nhóm','±0,87',{t:'±0,87',bold:true,color:BAD}],h:0.52,rule:true,fs:13},
  {cells:[{t:'Dr.GRPO',bold:true},'TB nhóm','không chia','±0,50','±0,10'],h:0.52,rule:true,fs:13},
  {cells:[{t:'RLOO',bold:true},'TB các câu còn lại','không chia','±0,67','±0,13'],h:0.52,rule:true,fs:13},
  {cells:[{t:'REINFORCE++',bold:true},'TB nhóm','độ lệch chuẩn cả lô','±1,30','±0,26'],h:0.52,rule:true,fs:13},
  {cells:[{t:'DPO trực tuyến',bold:true},'không có','không có','một cặp','một cặp, mạnh như A'],h:0.52,fs:13}
],{align:['left','left','left','center','center'],fs:13});
rect(0.70,4.95,8.60,1.70,HL,{radius:0.08});
addText('GRPO đẩy màn hình B mạnh ngang màn hình A, dù chênh lệch chỉ 0,2 điểm so với 1 điểm. Dr.GRPO, RLOO, REINFORCE++ giữ đúng tỉ lệ 5 : 1 giữa hai màn hình, chỉ khác thang. DPO chỉ biết câu nào hơn, không biết hơn bao nhiêu.',{x:0.90,y:4.95,w:8.20,h:1.70,fontSize:13.6,color:FOOTB,align:'center',valign:'mid',fit:'shrink'});
note(`- Ví dụ rút gọn còn 4 câu mỗi màn hình cho dễ nhìn.
- GRPO chia cho độ lệch chuẩn nên hai màn hình bị đẩy như nhau.
- Ba thuật toán chỉ trừ mốc giữ tỉ lệ thật giữa hai màn hình.
- Độ lệch chuẩn tính kiểu mẫu (chia n − 1), giống thư viện TRL. Cột REINFORCE++ giả định lô gồm đúng hai màn hình này.`);
foot();

// 15 · MIXER
algo({sec:'Dự định',title:'MIXER',src:'Ranzato và cs., ICLR 2016 · dùng BLEU làm thưởng cho sinh câu',status:'Dự định',
 idea:'Học tự viết từ từ. Lúc đầu, phần lớn câu vẫn học chép theo câu chuẩn (học có giám sát như SFT); chỉ vài từ cuối câu là mô hình tự viết và được chấm điểm.\n\nTheo lịch train, phần tự viết dài dần ra cho tới cả câu.\n\nGiống tập viết văn: đầu tiên chép mẫu gần hết rồi tự viết câu kết, sau đó tự viết nhiều hơn.',
 how:'Câu dài T token:\n• k token đầu: mất mát SFT (chép câu chuẩn)\n• T − k token sau: REINFORCE với thưởng\n\nk giảm dần theo lịch, tới 0 thì thành RL hoàn toàn.',
 diff:'Trộn SFT và RL trong cùng một câu, còn GRPO chỉ có RL (đã SFT xong từ trước ở S1). Dùng mốc kiểu REINFORCE, không so trong nhóm.',
 cfg:'chưa viết mã. Dự định làm bản rút gọn: vì S1 đã qua SFT, có thể rút ngắn lịch chuyển từ chép sang tự viết.',
 notes:`- MIXER: Mixed Incremental Cross-Entropy Reinforce. Một trong những bài đầu tiên dùng RL tối ưu thẳng độ đo văn bản (BLEU, ROUGE).
- Lý do muốn chạy: là tiền lệ kinh điển của việc tối ưu độ đo văn bản bằng RL.
- Chưa có mã; bản rút gọn sẽ bắt đầu từ S1 thay vì từ đầu.`});

// 16 · MRT
algo({sec:'Dự định',title:'MRT (Minimum Risk Training)',src:'Shen và cs., ACL 2016 · dịch máy',status:'Dự định',
 idea:'Lấy một tập vài câu mô hình viết cho cùng màn hình. Coi tập này như "toàn bộ khả năng" và tính điểm kỳ vọng: câu nào mô hình hay viết thì đóng góp nhiều.\n\nSau đó chỉnh xác suất sao cho điểm kỳ vọng cao nhất, tức là dồn xác suất về những câu điểm cao trong tập.\n\nKhông cần mốc: câu điểm thấp tự bị giảm vì xác suất trong tập phải cộng lại bằng 1.',
 how:'Trên tập mẫu S:\nQ(y) = π(y)^α / Σ π(y′)^α\n\nRủi ro = Σ Q(y)·(1 − r(y))\n\nGiảm rủi ro; α làm mượt phân phối.',
 diff:'Chuẩn hoá xác suất trong tập câu đã sinh thay vì trừ mốc. Câu tốt vẫn được đẩy lên, nhưng mức đẩy phụ thuộc cả xác suất hiện tại của câu.',
 cfg:'chưa viết mã. Có thể dùng lại 8 câu mỗi màn hình của GRPO làm tập S.',
 notes:`- MRT sinh ra cho dịch máy, tối ưu thẳng BLEU.
- "Rủi ro" là điểm mất đi kỳ vọng: 1 − thưởng, lấy trung bình theo phân phối Q trên tập mẫu.
- Gần GRPO ở chỗ đều dùng nhiều mẫu cho cùng một đầu vào; khác ở chỗ không có mốc, dùng chuẩn hoá xác suất.`});

// 17 · Đã có mã, chưa train
newSlide('Dự định','Bảy thuật toán đã có mã, chưa train');
addText('Cả bảy giữ nguyên vòng của GRPO (8 câu mỗi màn hình), chỉ đổi cách gán trọng số cho từng câu. Đã qua chạy thử trên CPU.',{x:M,y:0.74,w:8.9,h:0.55,fontSize:13.2,color:FOOTB,align:'center',valign:'mid',fit:'shrink'});
table(0.40,1.40,[2.35,2.75,4.10],[
  {cells:['Thuật toán','Nguồn','Hiểu nôm na'],fill:FOOTB,color:WHITE,bold:true,h:0.42,fs:12.2},
  {cells:[{t:'REINFORCE không mốc',bold:true},'Williams, 1992','Khen thẳng theo điểm, không so với ai'],h:0.62,rule:true,fs:12},
  {cells:[{t:'RFT trực tuyến',bold:true},'như mô tả trong DeepSeekMath, 2024','Chỉ học lại câu điểm cao nhất nhóm, bỏ các câu còn lại'],h:0.62,rule:true,fs:12},
  {cells:[{t:'CEM',bold:true},'Cross-Entropy Method','Học lại 25% câu điểm cao nhất (2 trên 8)'],h:0.62,rule:true,fs:12},
  {cells:[{t:'Kiểu AWR',bold:true},'Peng và cs., 2019','Câu hơn trung bình càng nhiều thì trọng số tăng theo hàm mũ'],h:0.62,rule:true,fs:12},
  {cells:[{t:'Kiểu RAML',bold:true},'Norouzi và cs., NeurIPS 2016','Chia một lượng trọng số cố định cho 8 câu theo điểm (softmax)'],h:0.62,rule:true,fs:12},
  {cells:[{t:'Xếp hạng kiểu ES',bold:true},'Salimans và cs., 2017','Chỉ dùng thứ hạng trong nhóm, không dùng điểm'],h:0.62,rule:true,fs:12},
  {cells:[{t:'MAD',bold:true},'DGPO, MathForge','Như GRPO nhưng chia cho độ lệch tuyệt đối trung bình, ít nhạy với câu ngoại lai'],h:0.70,fs:12}
],{align:['left','left','left'],fs:12});
addText('Kiểu AWR, kiểu RAML: mượn ý của bài gốc trong khung GRPO, không phải cài đặt đầy đủ.',{x:M,y:6.30,w:8.9,h:0.45,fontSize:12,color:GREY,align:'center',valign:'mid',fit:'shrink'});
note(`- Bảy thuật toán này đều chỉ thay hàm tính trọng số của từng câu, nên mã ngắn, đã qua kiểm trên CPU.
- RFT và CEM: chỉ học từ câu tốt, giống SFT trên chính câu của mô hình.
- AWR, RAML: trọng số mềm theo điểm. Xếp hạng: bỏ độ lớn điểm, giữ thứ tự.
- Chưa train lượt nào. Nguồn của các dòng này lấy từ ghi chú dự án, chưa đối chiếu lại venue.`);
foot();

// 18 · Phải viết mã
newSlide('Dự định','Các thuật toán còn phải viết mã');
table(0.40,0.85,[1.75,2.60,4.85],[
  {cells:['Thuật toán','Nguồn','Hiểu nôm na'],fill:FOOTB,color:WHITE,bold:true,h:0.42,fs:12.2},
  {cells:[{t:'TRPO',bold:true},'Schulman và cs., ICML 2015','Tổ tiên của PPO. Thay "cái phanh" cắt ±20% bằng một giới hạn KL chính xác cho mỗi bước; tốn tính toán hơn nhiều'],h:0.86,rule:true,fs:12},
  {cells:[{t:'DQN / soft-Q',bold:true},'Mnih và cs., Nature 2015','Không học trực tiếp cách viết; học bảng "giá trị" cho từng từ ở từng vị trí, rồi chọn từ có giá trị cao. Phổ biến nhất trong RL nói chung'],h:0.86,rule:true,fs:12},
  {cells:[{t:'Quark',bold:true},'Lu và cs., NeurIPS 2022','Chia câu theo mức điểm, gắn nhãn mức ("tốt", "khá"…) vào đầu vào rồi học có giám sát; khi dùng thì yêu cầu mức "tốt"'],h:0.86,rule:true,fs:12},
  {cells:[{t:'SeqGAN',bold:true},'Yu và cs., AAAI 2017','Thưởng không từ SPICE mà từ một mạng phân biệt câu thật (câu chuẩn) và câu mô hình viết; hai mạng học đối kháng'],h:0.86,rule:true,fs:12},
  {cells:[{t:'ES',bold:true},'Salimans và cs., 2017','Không cần đạo hàm: thử thêm nhiễu ngẫu nhiên vào trọng số LoRA, giữ hướng nào làm điểm tăng'],h:0.86,rule:true,fs:12},
  {cells:[{t:'Trộn RL + SFT',bold:true},'nhiều bài chú thích ảnh','Cộng mất mát RL với mất mát học chép câu chuẩn, để câu không trôi khỏi văn phong gốc'],h:0.86,fs:12}
],{align:['left','left','left'],fs:12});
note(`- Các thuật toán này cần viết mã mới, không chỉ đổi trọng số câu.
- DQN phổ biến nhất trong khảo sát tài liệu của dự án (41 bài), nhưng xa nhất với cách train LLM hiện nay.
- TRPO và PPO cùng ý tưởng giới hạn bước cập nhật; PPO đã chạy.
- Nguồn trong bảng lấy theo ghi chú dự án, chưa đối chiếu lại kỷ yếu.`);
foot();

// 19 · Tóm tắt
newSlide('Tóm tắt','Mỗi thuật toán trong một dòng');
table(0.40,0.85,[2.05,3.40,3.75],[
  {cells:['Thuật toán','So câu với cái gì','Điểm riêng'],fill:FOOTB,color:WHITE,bold:true,h:0.42,fs:12.2},
  {cells:[{t:'GRPO',bold:true},'TB 8 câu cùng màn hình','chia độ lệch chuẩn nhóm'],h:0.42,rule:true,fs:12},
  {cells:[{t:'REINFORCE',bold:true},'TB trượt của mọi màn hình','không biết độ khó màn hình'],h:0.42,rule:true,fs:12},
  {cells:[{t:'SCST',bold:true},'câu tham lam của chính mô hình','tiền lệ chú thích ảnh'],h:0.42,rule:true,fs:12},
  {cells:[{t:'RLOO',bold:true},'TB 7 câu còn lại','không chia thang'],h:0.42,rule:true,fs:12},
  {cells:[{t:'A2C',bold:true},'điểm do critic đoán','thêm mạng phụ, tính theo token'],h:0.42,rule:true,fs:12},
  {cells:[{t:'PPO + GAE',bold:true},'điểm do critic đoán','thêm phép cắt, trộn nhiều bước'],h:0.42,rule:true,fs:12},
  {cells:[{t:'Dr.GRPO',bold:true},'TB nhóm','bỏ chia độ lệch chuẩn và độ dài'],h:0.42,rule:true,fs:12},
  {cells:[{t:'DAPO',bold:true},'như GRPO','bỏ nhóm 8 câu cùng điểm'],h:0.42,rule:true,fs:12},
  {cells:[{t:'GSPO',bold:true},'như GRPO','phép cắt theo cả câu, cần μ = 2'],h:0.42,rule:true,fs:12},
  {cells:[{t:'REINFORCE++',bold:true},'TB nhóm','chia độ lệch chuẩn cả lô'],h:0.42,rule:true,fs:12},
  {cells:[{t:'DPO trực tuyến',bold:true},'câu kém nhất nhóm','chỉ dùng thứ tự, 2 trên 8 câu'],h:0.42,rule:true,fs:12},
  {cells:[{t:'MIXER (dự định)',bold:true},'TB trượt','trộn chép câu chuẩn và tự viết'],h:0.42,rule:true,fs:12},
  {cells:[{t:'MRT (dự định)',bold:true},'không có mốc','chuẩn hoá xác suất trong tập mẫu'],h:0.42,fs:12}
],{align:['left','left','left'],fs:12});
note(`- Bảng gom lại: mỗi thuật toán khác GRPO ở mốc so sánh hoặc ở thang chia.
- Nhóm có critic (A2C, PPO) thay mốc bằng một mạng học được.
- DPO và MRT không có mốc theo nghĩa thông thường.`);
foot();

pptx.writeFile({ fileName:process.env.OUT_PPTX||path.join(__dirname, '..', 'THUAT_TOAN_RL_SO_VOI_GRPO_25_11.pptx') }).then(()=>{
  const md=['# Kịch bản: các thuật toán RL đã chạy và dự định chạy (25/11/2026)','','Đi kèm `slides/THUAT_TOAN_RL_SO_VOI_GRPO_25_11.pptx`. Sinh tự động từ `slides/build/build_thuat_toan_rl.js`; sửa lời ở script, không sửa tay file này.',''];
  NOTES.forEach(n=>{ md.push(`## Slide ${n.page}`); md.push(n.t); md.push(''); });
  fs.writeFileSync(path.join(__dirname,'..','KICH_BAN_THUAT_TOAN_RL_25_11.md'),md.join('\n'));
  console.log('PAGE',PAGE,'notes',NOTES.length);
});
