// Deck: các thuật toán RL đã tìm hiểu, xếp từ mới nhất tới cũ nhất (ngày bản arXiv đầu tiên, kiểm tại arxiv.org 2/12/2026).
// Dựng: node build_rl_theo_do_moi.js  → ../THUAT_TOAN_RL_THEO_DO_MOI_2_12.pptx + ../KICH_BAN_RL_THEO_DO_MOI_2_12.md
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');
const pptx = new pptxgen();
pptx.defineLayout({ name: 'A43', width: 10, height: 7.5 });
pptx.layout = 'A43';
pptx.author = 'Le Doan Phuong Uyen';
pptx.title = 'Cac thuat toan RL da tim hieu, xep theo do moi';
pptx.lang = 'vi-VN';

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
  T('Lê Đoàn Phương Uyên',6.7,y,1.9,h,o); T(`${PAGE}/${TOTAL}`,8.6,y,1.4,h,o); }

// ---------- Ví dụ dùng chung cho mọi hình cột: 8 câu của hai màn hình ----------
const RA=[0.9,0.7,0.7,0.5,0.4,0.4,0.3,0.1];   // màn hình A: 8 câu khác nhau rõ
const RB=[0.6,0.6,0.5,0.5,0.5,0.5,0.4,0.4];   // màn hình B: 8 câu gần hoà
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const dev=a=>{const m=mean(a);return a.map(v=>v-m);};
const std=a=>Math.sqrt(dev(a).reduce((s,v)=>s+v*v,0)/(a.length-1));
const mad=a=>mean(dev(a).map(Math.abs));
const softmax=(a,t)=>{const e=a.map(v=>Math.exp(v/t)),s=e.reduce((p,q)=>p+q,0);return e.map(v=>v/s);};
const top=(a,k)=>a.map((_,i)=>i<k?1:0);
let FY=3.50; const FX=5.10, FW=4.50, FH=3.55;      // khung hình
function frame(t,dy=0.22){ R(FX,FY,FW,FH,WHITE,RULE); T(t,FX+0.12,FY+0.06,FW-0.24,0.28,{fontSize:11.5,bold:true,color:FOOTB,valign:'mid'}); FY+=dy; } // dy: đẩy sơ đồ xuống giữa khung, trả lại sau mỗi slide
// Hai hàng cột: trọng số từng câu ở màn hình A và B, cùng một thang
function cot(f,o={}){ return ()=>{
  frame(o.t||'Trọng số từng câu (số dưới cột: thưởng SPICE)',0);
  const a=f(RA,'A'), b=f(RB,'B'), d=o.d==null?2:o.d;
  const mx=Math.max(0,...a,...b), mn=Math.min(0,...a,...b);
  [[a,RA,'Màn hình A: khác nhau rõ'],[b,RB,'Màn hình B: gần hoà']].forEach(([v,r,lab],k)=>{
    const y0=FY+0.38+k*1.57; T(lab,FX+0.12,y0,FW-0.24,0.22,{fontSize:10.5,color:GREY,valign:'mid'});
    const ph=0.76, zy=y0+0.40+ph*mx/(mx-mn), cw=(FW-0.30)/8;
    L(FX+0.12,zy,FW-0.24,0,GREY,0.75);
    v.forEach((q,i)=>{ const h=ph*Math.abs(q)/(mx-mn), x=FX+0.15+i*cw;
      if(h>0.004) R(x+0.09,q>0?zy-h:zy,cw-0.18,h,q>0?FOOTC:BAD);
      T(vn(q,d),x-0.05,q>=0?zy-h-0.19:zy+h+0.01,cw+0.10,0.18,{fontSize:9.5,align:'center',valign:'mid',color:q<0?BAD:INK});
      T(vn(r[i],1),x,y0+1.35,cw,0.18,{fontSize:9.5,align:'center',valign:'mid',color:GREY}); });
  }); }; }
// Đường: trọng số gradient theo tỉ số xác suất
// Công thức: _mới, _cũ… thành chỉ số dưới; ^{…} thành chỉ số trên
function ct(t){ const ds=t.split('\n'); return ds.flatMap((d,k)=>{ // mỗi dòng xử lý riêng: '\n' nằm trong một đoạn chữ làm pptxgenjs ngắt dòng sai chỗ
  const r=d.split(/(_(?:mới|cũ|chụp|S1|RL|ML|đích)|\^\{[^}]*\})/).filter(x=>x).map(x=>x[0]==='_'?{text:x.slice(1),options:{subscript:true}}:x.startsWith('^{')?{text:x.slice(2,-1),options:{superscript:true}}:{text:x,options:{}});
  if(k<ds.length-1) r[r.length-1].options.breakLine=true; return r; }); }
const dinh=t=>t.replace(/(\S) (=|≥|<|>) (?=\S)/g,'$1\u00a0$2\u00a0');   // không ngắt dòng giữa ký hiệu và số
function duong(t,xs,series,o={}){ return ()=>{
  frame(t,0);
  slide.addChart(pptx.charts.LINE,series.map(s=>({name:s.name,labels:xs.map(x=>vn(x,o.xd==null?1:o.xd)),values:xs.map(s.f)})),
    {x:FX+0.05,y:FY+0.34,w:FW-0.1,h:FH-0.38,chartColors:series.map(s=>s.c),lineSize:2.25,lineDataSymbol:'none',catAxisMajorTickMark:'none',catAxisMinorTickMark:'none',showLegend:true,legendPos:'b',legendFontSize:10.5,legendFontFace:TF,
     catAxisLabelFontSize:9.5,valAxisLabelFontSize:9.5,catAxisLabelFontFace:TF,valAxisLabelFontFace:TF,catAxisLabelFrequency:o.freq||5,valGridLine:{color:'E8E6EC',size:0.5},
     showCatAxisTitle:true,catAxisTitle:o.xt||'tỉ số xác suất mới / cũ',catAxisTitleFontSize:10.5,catAxisTitleFontFace:TF,valAxisMinVal:0,valAxisMaxVal:o.ymax,valAxisLabelFormatCode:o.fmt||'0.0'}); }; }
const rng=(a,b,n)=>Array.from({length:n+1},(_,i)=>+(a+(b-a)*i/n).toFixed(6));
const sig=z=>1/(1+Math.exp(-z));
// Sơ đồ hộp: mảng [x,y,w,h,chữ,{}] theo toạ độ trong khung, và mũi tên [x,y,w,h,{}]
function soDo(t,boxes,arrows=[],extra){ return ()=>{ frame(t); arrows.forEach(a=>L(FX+a[0],FY+a[1],a[2],a[3],(a[4]&&a[4].c)||FOOTC,1.5,Object.assign({arrow:true},a[4]||{})));
  boxes.forEach(b=>B(FX+b[0],FY+b[1],b[2],b[3],b[4],b[5]||{})); if(extra) extra(); }; }

// ---------- Nội dung: MỚI NHẤT xếp trước ----------
const G='Đã chạy, có số test', C='Có mã, chưa train';
const TAT_CA=[
{ten:'DGPO',full:'DGPO (Difficulty-Aware Group Policy Optimization)',d:'1/2026',hn:'ICLR 2026',src:'Dai và cs., "Harder Is Better: Boosting Mathematical Reasoning via Difficulty-Aware GRPO…"',link:'https://arxiv.org/abs/2601.20614',st:C,
 idea:'GRPO chia lợi thế cho độ lệch chuẩn của nhóm. Bài này chỉ ra cách chia đó làm câu hỏi khó được cập nhật nhẹ hơn câu hỏi vừa sức.\n\nDGPO chia cho độ lệch tuyệt đối trung bình (MAD), nên tổng lực đẩy của mọi câu hỏi bằng nhau. Sau đó nhân thêm trọng số lớn hơn cho câu hỏi khó.',
 how:'Aᵢ = (rᵢ − r̄) / MAD\nMAD = (1/G) · Σ |rᵢ − r̄|\nTrọng số câu hỏi: λ ∝ exp(−r̄ / T)',
 fig:cot(a=>dev(a).map(v=>v/mad(a))),
 diff:'Đổi mẫu số: MAD thay độ lệch chuẩn. Thêm trọng số theo độ khó của từng câu hỏi.',
 cfg:'mới cài phần chia MAD, chưa cài trọng số theo độ khó.',
 n:`- Tổng |A| của mỗi nhóm luôn bằng G, dù câu hỏi dễ hay khó. Nhìn hình: hai màn hình cùng cao nhất là 2,00.\n- Màn hình B gần hoà vẫn bị đẩy mạnh như màn hình A, nên với thưởng SPICE nhiều nhóm gần hoà, cách chia này chưa chắc có lợi.`},
{ten:'SAPO',full:'SAPO (Soft Adaptive Policy Optimization)',d:'11/2025',hn:'arXiv',src:'Gao và cs. (nhóm Qwen), "Soft Adaptive Policy Optimization"',link:'https://arxiv.org/abs/2511.20347',st:G,
 idea:'Khi dùng lại một lô câu để cập nhật nhiều lần, có token đổi xác suất quá xa. GRPO cắt đứt: vượt ±20% thì token đó không còn học được gì.\n\nSAPO thay nhát cắt bằng một cổng mềm. Token đổi càng xa thì trọng số càng giảm dần, không tắt đột ngột.',
 how:'f(ρ) = (4/τ) · σ(τ·(ρ − 1)),  mục tiêu f(ρ)·A\nρ = π_mới / π_cũ của từng token\nτ lớn hơn khi A < 0: giảm nhanh hơn',
 fig:duong('Phần tín hiệu còn giữ lại của một token, A > 0',rng(0,3,60),[{name:'GRPO (cắt ở 1,2)',c:FOOTD,f:r=>r<=1.2+1e-9?1:0},{name:'SAPO (τ = 1)',c:BAD,f:r=>{const p=sig(r-1);return 4*p*(1-p);}}],{xd:1,freq:10,ymax:1.2}),
 diff:'Chỉ đổi phép cắt, lợi thế giữ nguyên như GRPO. Khi ρ = 1 hai bên trùng nhau, nên phải cập nhật từ hai lần trên mỗi lô (μ ≥ 2) mới khác.',
 cfg:'μ = 2, 1.000 lần cập nhật, τ = 1,0 (A > 0) và 1,05 (A < 0).',
 n:`- σ là hàm sigmoid. Trọng số 4p(1 − p) đạt 1 khi ρ = 1 rồi giảm dần hai phía.\n- Trục đứng của hình là hệ số cổng w. Gradient của token là w·ρ·A·∇log π, với GRPO thì w chỉ là 1 hoặc 0.\n- Nhánh so sánh đúng là GRPO μ = 2. Trong thư viện TRL, SAPO gộp mất mát theo câu, giống lượt GRPO μ = 2.`},
{ten:'GSPO',full:'GSPO (Group Sequence Policy Optimization)',d:'7/2025',hn:'arXiv',src:'Zheng và cs. (nhóm Qwen), "Group Sequence Policy Optimization"',link:'https://arxiv.org/abs/2507.18071',st:G,
 idea:'GRPO kiểm từng token xem xác suất đổi bao nhiêu. Với câu dài và mô hình trộn chuyên gia (MoE), con số của từng token dao động mạnh, train dễ sập.\n\nGSPO lấy trung bình mức thay đổi của cả câu rồi cắt một lần: cả câu cùng học hoặc cùng dừng.',
 how:'s = [ π_mới(câu) / π_cũ(câu) ]^{1/độ dài}\nmin( s·A ,  cắt(s)·A )\nKhoảng cắt: 1 − 3·10⁻⁴ đến 1 + 4·10⁻⁴',
 fig:duong('Trọng số gradient của cả câu khi A > 0',rng(0.999,1.001,40),[{name:'GSPO: cắt ở 1,0004',c:BAD,f:r=>r<=1.0004+1e-9?r:0},{name:'không cắt',c:FOOTD,f:r=>r}],{xd:4,freq:10,xt:'tỉ số s của cả câu',ymax:1.2}),
 diff:'Tỉ số tính theo câu thay vì theo token, khoảng cắt hẹp hơn nhiều. Lợi thế giữ nguyên như GRPO. Với μ = 1 thì s = 1, chỉ còn khác cách gộp mất mát.',
 cfg:'μ = 2, 1.000 lần cập nhật, khoảng cắt đúng bài gốc.',
 n:`- Hai lý do gốc của GSPO là MoE và câu dài. Mô hình ở đây là 3B dày đặc, câu khoảng 10 token, nên cả hai gần như không có.\n- Nhánh so sánh đúng là GRPO μ = 2.`},
{ten:'DPO bán trực tuyến',full:'DPO bán trực tuyến (Semi-Online DPO)',d:'6/2025',hn:'arXiv',src:'Lanchantin và cs. (Meta), "Bridging Offline and Online RL for LLMs"',link:'https://arxiv.org/abs/2506.21495',st:C,
 idea:'DPO ngoại tuyến học trên cặp câu dựng sẵn, mẫu cũ dần. DPO trực tuyến sinh cặp mới ở mỗi bước, tốn máy.\n\nBản bán trực tuyến đứng giữa: một bản chụp của mô hình sinh câu, cứ K bước mới chụp lại một lần.',
 how:'Câu sinh từ π_chụp, mất mát là DPO\nĐồng bộ: π_chụp ← π sau mỗi K bước\nK = 1: trực tuyến;  K = ∞: ngoại tuyến',
 fig:soDo('Vòng đồng bộ',[[0.20,0.55,1.75,0.75,'Bản chụp\nsinh 8 câu',{fill:LIGHT}],[2.55,0.55,1.75,0.75,'Chọn cặp: điểm cao\nnhất, thấp nhất',{fill:LIGHT}],[2.55,2.00,1.75,0.75,'Mô hình đang học\ncập nhật bằng DPO',{fill:HL,bold:true}],[0.20,2.00,1.75,0.75,'Đủ K bước:\nchụp lại',{fill:WHITE}]],[[1.97,0.92,0.54,0],[3.42,1.33,0,0.63],[2.53,2.38,-0.54,0],[1.07,1.33,0,0.63,{flipV:true}]]),
 diff:'Học theo cặp, không theo lợi thế. Câu được sinh từ một mô hình cũ hơn mô hình đang học tối đa K bước.',
 cfg:'K = 10, β = 0,1, mô hình tham chiếu là S1.',
 n:`- K = 10 là giá trị tự chọn, chưa đối chiếu lại bảng của bài gốc.\n- Xem thêm slide DPO trực tuyến để có công thức mất mát.`},
{ten:'CISPO',full:'CISPO (Clipped IS-weight Policy Optimization)',d:'6/2025',hn:'arXiv',src:'MiniMax, "MiniMax-M1: Scaling Test-Time Compute Efficiently…"',link:'https://arxiv.org/abs/2506.13585',st:G,
 idea:'Nhóm MiniMax thấy phép cắt của GRPO hay loại đúng những token hiếm mà quan trọng, ví dụ "However", "Wait" trong bài suy luận. Các token này đổi xác suất mạnh nên bị cắt trước.\n\nCISPO chỉ chặn độ lớn của trọng số. Token vượt ngưỡng vẫn được học, với trọng số ở mức trần.',
 how:'ρ̂ = cắt(ρ, trần 1 + ε) và không lan truyền qua ρ̂\nMục tiêu: ρ̂ · A · log π(token)',
 fig:duong('Trọng số của ∇log π khi A > 0',rng(0,7,70),[{name:'GRPO (cắt ở 1,2)',c:FOOTD,f:r=>r<=1.2+1e-9?r:0},{name:'CISPO (trần 5)',c:BAD,f:r=>Math.min(r,5)}],{xd:1,freq:10}),
 diff:'GRPO cho token vượt ngưỡng trọng số 0, CISPO cho trọng số bằng trần. Lợi thế như GRPO. Cần μ ≥ 2 mới khác.',
 cfg:'μ = 2, 1.000 lần cập nhật, trần 5. Trong lúc train chưa token nào chạm trần, nên phép chặn không kích hoạt.',
 n:`- "IS" là importance sampling: ρ dùng để sửa lệch giữa mô hình sinh câu và mô hình đang học.\n- Bài gốc không đặt cận dưới. Trần 5 lấy theo một bài sau đó (ScaleRL, arXiv 2510.13786).\n- Cận không chạm tới, nên lượt này thực chất là gradient chính sách có sửa lệch, không có phép cắt.`},
{ten:'GPG',full:'GPG (Group Policy Gradient)',d:'4/2025',hn:'ICLR 2026',src:'Chu và cs., "GPG: A Simple and Strong RL Baseline for Model Reasoning"',link:'https://arxiv.org/abs/2504.02546',st:C,
 idea:'Bài này đi ngược lại: bỏ bớt thay vì thêm vào. Không critic, không phép cắt, không phạt KL, không chia độ lệch chuẩn. Chỉ còn trừ trung bình nhóm.\n\nNhóm hoà điểm không góp gradient, nên phần còn lại được nhân một hệ số bù để độ lớn gradient ổn định giữa các lô.',
 how:'Aᵢ = α · (rᵢ − r̄)\nα = B / (B − M)\nB: số câu trong lô;  M: số câu thuộc nhóm hoà',
 fig:cot(a=>dev(a),{t:'Trọng số từng câu (lô không có nhóm hoà, α = 1)'}),
 diff:'Bỏ ba thành phần của GRPO: chia độ lệch chuẩn, phép cắt và phạt KL.',
 cfg:'lô sinh có 2 màn hình × 8 câu nên α chỉ nhận giá trị 1 hoặc 2.',
 n:`- Về lợi thế, GPG gần trùng Dr.GRPO khi lô không có nhóm hoà. Khác thật là bỏ phạt KL và có hệ số bù α.`},
{ten:'Dr.GRPO',full:'Dr.GRPO (GRPO Done Right)',d:'3/2025',hn:'COLM 2025',src:'Liu và cs., "Understanding R1-Zero-Like Training: A Critical Perspective"',link:'https://arxiv.org/abs/2503.20783',st:G,
 idea:'GRPO có hai phép chia gây lệch, bài này bỏ cả hai.\n\nChia cho độ lệch chuẩn: nhóm gần hoà có độ lệch nhỏ, nên chênh lệch vụn vặt bị phóng to.\n\nChia cho độ dài câu: câu sai mà dài thì mỗi token bị phạt nhẹ đi, mô hình dần viết câu sai dài dòng.',
 how:'Aᵢ = rᵢ − r̄\nMất mát = (1 / hằng số) · Σ mọi token',
 fig:cot(a=>dev(a)),
 diff:'Bỏ hai phép chia. Câu ở đây chỉ khoảng 10 token nên phép sửa độ dài ít tác dụng. Phép sửa độ lệch chuẩn nhắm đúng vì SPICE hay cho các câu gần cùng điểm.',
 cfg:'500 lần cập nhật, vẫn giữ phạt KL 0,04 (bài gốc không dùng).',
 n:`- Nhìn hình: màn hình B chỉ bị đẩy 0,10 trong khi màn hình A tới 0,40, đúng tỉ lệ chênh lệch thật.\n- Giữ KL để mọi lượt trong lưới cùng điều kiện.`},
{ten:'DAPO',full:'DAPO (Decoupled Clip and Dynamic Sampling)',d:'3/2025',hn:'NeurIPS 2025',src:'Yu và cs., "DAPO: An Open-Source LLM RL System at Scale"',link:'https://arxiv.org/abs/2503.14476',st:G,
 idea:'DAPO gom bốn kỹ thuật thêm vào GRPO. Quan trọng nhất là lấy mẫu động: nếu cả 8 câu cùng điểm thì không câu nào hơn câu nào, nhóm đó không dạy được gì. DAPO bỏ nhóm ấy và sinh nhóm khác bù vào.',
 how:'1. Lấy mẫu động: bỏ nhóm hoà, sinh bù\n2. Nới cận trên phép cắt: 0,2 lên 0,28\n3. Gộp mất mát theo token cả lô\n4. Phạt mềm câu quá dài',
 fig:soDo('Lấy mẫu động',[[0.20,0.55,2.30,0.62,'Nhóm 1\n0,9 · 0,7 · 0,7 · … · 0,1',{fill:LIGHT}],[0.20,1.35,2.30,0.62,'Nhóm 2\n0,5 · 0,5 · 0,5 · … · 0,5',{fill:LIGHT}],[0.20,2.25,2.30,0.62,'Nhóm 3 (sinh bù)\n0,8 · 0,6 · 0,5 · … · 0,2',{fill:HL}],[3.15,0.55,1.15,0.62,'giữ',{color:OK,bold:true,fs:13}],[3.15,1.35,1.15,0.62,'bỏ',{color:BAD,bold:true,fs:13}],[3.15,2.25,1.15,0.62,'giữ',{color:OK,bold:true,fs:13}]],[[2.53,0.86,0.58,0],[2.53,1.66,0.58,0],[2.53,2.56,0.58,0]]),
 diff:'Ở bài toán này chỉ lấy mẫu động tạo khác biệt. Câu ngắn không bị phạt độ dài, mất mát theo token lưới đã dùng sẵn, và với μ = 1 thì phép cắt không chạm tới.',
 cfg:'500 lần cập nhật, giữ phạt KL 0,04 (bài gốc bỏ). 27,3% số nhóm bị loại vì hoà điểm.',
 n:`- Bài gốc thêm dần từng kỹ thuật trên AIME 2024, lấy mẫu động cho mức tăng lớn nhất (42 lên 50).\n- Giá phải trả là sinh thêm câu để bù nhóm bị bỏ.`},
{ten:'REINFORCE++',full:'REINFORCE++',d:'1/2025',hn:'arXiv',src:'Hu và cs., "REINFORCE++: Stabilizing Critic-Free Policy Optimization…"',link:'https://arxiv.org/abs/2501.03262',st:G,
 idea:'GRPO chuẩn hoá trong từng nhóm 8 câu. REINFORCE++ (bản có mốc) vẫn trừ trung bình nhóm, nhưng chia cho độ lệch chuẩn của cả lô nhiều màn hình.\n\nGiống chấm theo thang chung của cả kỳ thi, thay vì mỗi đề một thang riêng.',
 how:'Aᵢ = (rᵢ − r̄ nhóm) / std(cả lô)\nBài gốc dùng lô lớn, ví dụ từ 1.024 câu',
 fig:cot(a=>{const all=dev(RA).concat(dev(RB)),s=std(all);return dev(a).map(v=>v/s);},{t:'Trọng số từng câu (lô gồm đúng hai màn hình A, B)'}),
 diff:'Chỉ đổi mẫu số. Nhóm gần hoà không bị phóng to, còn thang lợi thế vẫn cỡ GRPO.',
 cfg:'lô 64 câu (8 màn hình × 8 câu), 125 lần cập nhật. Đây là bản xấp xỉ vì lô nhỏ hơn bài gốc nhiều.',
 n:`- Lô thường của lưới chỉ 16 câu, khi đó "cả lô" gần trùng "từng nhóm", nên phải tăng lên 64.\n- Lô 128 từng hết RAM, mã đã sửa nhưng chưa chạy lại.\n- So với các lượt khác, lượt này vừa đổi thuật toán vừa đổi cỡ lô.`},
{ten:'ORPO',full:'ORPO (Odds Ratio Preference Optimization)',d:'3/2024',hn:'EMNLP 2024',src:'Hong, Lee và Thorne, "ORPO: Monolithic Preference Optimization…"',link:'https://arxiv.org/abs/2403.07691',st:C,
 idea:'Gộp hai việc vào một mất mát: học viết câu tốt như SFT, đồng thời kéo xa câu tốt khỏi câu kém.\n\nKhoảng cách giữa hai câu đo bằng tỉ lệ cược (odds), nên không cần giữ thêm mô hình tham chiếu như DPO.',
 how:'Mất mát = SFT(câu tốt) − λ · log σ(z)\nz = log [ odds(câu tốt) / odds(câu kém) ]\nodds(p) = p / (1 − p)',
 fig:cot((a,k)=>a.map((v,i)=>i===0?1:i===7?-1:0),{t:'Câu nào được dùng: +1 câu tốt, −1 câu kém',d:0}),
 diff:'Học theo cặp, không theo lợi thế. Không mô hình tham chiếu, không phạt KL.',
 cfg:'bản trực tuyến: cặp lấy từ 8 câu vừa sinh, λ = 0,1. Bài gốc dùng tập cặp cố định.',
 n:`- Hình chỉ cho biết câu nào vào cặp và chiều đẩy, không phải độ lớn gradient.\n- Đề tài từng dùng ORPO ở giai đoạn trước, cho phần khai báo phần tử. Bản ở slide này tối ưu cả câu theo SPICE và chưa train.`},
{ten:'RLOO',full:'RLOO (REINFORCE Leave-One-Out)',d:'2/2024',hn:'ACL 2024',src:'Ahmadian và cs., "Back to Basics: Revisiting REINFORCE-Style Optimization…"',link:'https://arxiv.org/abs/2402.14740',st:G,
 idea:'Viết 8 câu. Mỗi câu được so với trung bình của 7 câu còn lại, không tính chính nó, nên điểm của một câu không tự kéo mốc về phía mình.\n\nKhông chia độ lệch chuẩn, nên câu hơn nhiều được đẩy mạnh hơn câu hơn ít.',
 how:'Aᵢ = rᵢ − (tổng thưởng 7 câu kia) / 7\n   = (8/7) · (rᵢ − r̄)',
 fig:cot(a=>dev(a).map(v=>v*8/7)),
 diff:'Mốc không chứa chính câu đang xét, và không chia độ lệch chuẩn. Về lợi thế chỉ khác Dr.GRPO một hệ số 8/7.',
 cfg:'8 câu mỗi màn hình, 500 lần cập nhật, giống GRPO trừ cách tính lợi thế.',
 n:`- Bài gốc lập luận rằng với LLM đã qua SFT, REINFORCE kèm mốc này là đủ, không cần PPO.`},
{ten:'DPO trực tuyến',full:'DPO trực tuyến (Online DPO)',d:'2/2024',hn:'arXiv',src:'Guo và cs., "Direct Language Model Alignment from Online AI Feedback"',link:'https://arxiv.org/abs/2402.04792',link2:['DPO gốc (NeurIPS 2023)', 'https://arxiv.org/abs/2305.18290'],st:G,
 idea:'Dạy mô hình đúng một điều: câu này hay hơn câu kia.\n\nTrong 8 câu vừa sinh, lấy câu điểm cao nhất và câu điểm thấp nhất làm một cặp. Mô hình được chỉnh để khoảng cách xác suất giữa hai câu rộng ra. Cặp được tạo ngay trong lúc train.',
 how:'Mất mát = −log σ(β·[Δ(câu tốt) − Δ(câu kém)])\nΔ(y) = log π(y) − log π_S1(y)',
 fig:cot((a,k)=>a.map((v,i)=>i===0?1:i===7?-1:0),{t:'Câu nào được dùng: +1 câu tốt, −1 câu kém',d:0}),
 diff:'Bỏ 6 câu ở giữa và bỏ độ lớn chênh lệch: hơn 0,2 hay hơn 0,8 đều chỉ là "hay hơn".',
 cfg:'β = 0,1, 500 lần cập nhật. Nhóm 8 câu cùng điểm thì bỏ vì không có cặp.',
 n:`- Bài gốc của Guo dùng một LLM chấm cặp câu trong lúc train. Ở đây điểm SPICE thay vai trò đó.\n- Hình chỉ cho biết câu nào vào cặp, không phải độ lớn gradient.`},
{ten:'GRPO',full:'GRPO (Group Relative Policy Optimization)',d:'2/2024',hn:'arXiv',src:'Shao và cs., "DeepSeekMath: Pushing the Limits of Mathematical Reasoning…"',link:'https://arxiv.org/abs/2402.03300',st:G,
 idea:'Cùng một màn hình, mô hình viết 8 câu. Chấm cả 8 câu rồi so từng câu với trung bình của nhóm.\n\nGiống chấm theo mặt bằng lớp: 7 điểm là giỏi nếu lớp trung bình 5, là kém nếu lớp trung bình 9. Không cần mạng phụ đoán điểm nên nhẹ máy.',
 how:'Aᵢ = (rᵢ − r̄) / std(nhóm)\nmin( ρ·A , cắt(ρ; 0,8; 1,2)·A )\n− β · KL(π ‖ π_S1)',
 fig:cot(a=>dev(a).map(v=>v/std(a))),
 diff:'Đây là thuật toán đề tài chọn và là mốc để mô tả mọi thuật toán khác.',dTitle:'Vai trò trong đề tài',
 cfg:'xuất phát từ S1, thưởng SPICE, 1.000 màn hình × 8 câu, 500 lần cập nhật, β = 0,04.',
 n:`- Nhìn hình: màn hình B chỉ chênh 0,2 điểm giữa câu tốt nhất và kém nhất, nhưng sau khi chia độ lệch chuẩn thì bị đẩy gần ngang màn hình A. Nhiều thuật toán 2025 nhắm vào chỗ này.`},
{ten:'RFT',full:'RFT (Rejection Sampling Fine-Tuning)',d:'8/2023',hn:'arXiv',src:'Yuan và cs., "Scaling Relationship on Learning Mathematical Reasoning…"',link:'https://arxiv.org/abs/2308.01825',st:C,
 idea:'Sinh nhiều câu, giữ câu tốt, bỏ câu kém, rồi học lại câu tốt như dữ liệu SFT.\n\nCó hai bản: sinh một lần từ S1 rồi học, hoặc vừa học vừa sinh bằng chính mô hình mới nhất.',
 how:'A = 1 cho câu điểm cao nhất nhóm\nA = 0 cho các câu còn lại',
 fig:cot(a=>top(a,1),{d:0}),
 diff:'Chỉ có khen, không có phạt: câu kém không bị giảm xác suất trực tiếp.',
 cfg:'đã cài cả hai bản, giữ phạt KL 0,04. Nhóm hoà thì bỏ.',
 n:`- Bài gốc lọc theo đáp án toán đúng hay sai. Ở đây thay bằng điểm SPICE cao nhất nhóm.\n- Màn hình B có hai câu cùng cao nhất, mã lấy câu đứng trước.`},
{ten:'Quark',full:'Quark (Quantized Reward Konditioning)',d:'5/2022',hn:'NeurIPS 2022',src:'Lu và cs., "Quark: Controllable Text Generation with Reinforced Unlearning"',link:'https://arxiv.org/abs/2205.13636',st:C,
 idea:'Chia câu theo mức điểm rồi gắn nhãn mức vào câu nhắc. Mô hình học: với nhãn "mức 5" thì viết như thế này, với nhãn "mức 1" thì viết như thế kia.\n\nLúc dùng chỉ cần yêu cầu mức cao nhất.',
 how:'Với câu y ở mức k:\nCE(y | câu nhắc + nhãn k) + β · KL',
 fig:soDo('Từ điểm thưởng thành nhãn',[[0.20,0.60,1.15,2.15,'Câu đã sinh\nvà điểm SPICE',{fill:LIGHT}],[1.80,0.60,1.15,0.50,'mức 5',{fill:HL,bold:true}],[1.80,1.42,1.15,0.50,'mức 3',{fill:LIGHT}],[1.80,2.25,1.15,0.50,'mức 1',{fill:LIGHT}],[3.35,0.60,0.97,2.15,'Học có\ngiám sát,\nkèm nhãn\nmức',{fill:WHITE}]],[[1.37,0.85,0.40,0],[1.37,1.67,0.40,0],[1.37,2.50,0.40,0],[2.97,0.85,0.35,0],[2.97,1.67,0.35,0],[2.97,2.50,0.35,0]]),
 diff:'Không có lợi thế, không trừ mốc. Câu kém vẫn được học, nhưng học dưới nhãn kém.',
 cfg:'bản rút gọn, 5 mức. Mức cao nhất dùng câu nhắc gốc nên lúc kiểm không đổi câu nhắc.',
 n:`- Bài gốc thêm token nhãn mới và có kho phát lại. Bản rút gọn dùng thẻ chữ và chỉ học lô vừa sinh, phải khai khi viết.\n- Gần ý tưởng của Decision Transformer: điều kiện hoá theo mức thưởng.`},
{ten:'AWR',full:'AWR (Advantage-Weighted Regression)',d:'10/2019',hn:'arXiv',src:'Peng và cs., "Advantage-Weighted Regression"',link:'https://arxiv.org/abs/1910.00177',st:C,
 idea:'Học có giám sát trên câu đã sinh, nhưng mỗi câu có một trọng số. Câu hơn trung bình thì trọng số tăng theo hàm mũ, câu kém thì trọng số nhỏ dần về 0.\n\nKhông câu nào có trọng số âm.',
 how:'wᵢ = exp( (rᵢ − mốc) / τ ),  chặn trên\nτ nhỏ: dồn vào câu tốt nhất',
 fig:cot(a=>dev(a).map(v=>Math.min(20,Math.exp(v/0.2))),{t:'Trọng số từng câu (τ = 0,2)'}),
 diff:'Trọng số luôn dương và cong theo hàm mũ, trong khi GRPO có cả dương lẫn âm và thẳng theo điểm.',
 cfg:'bản rút gọn: mốc là trung bình nhóm thay cho mạng giá trị, τ = 0,2, chặn ở 20.',
 n:`- Bài gốc học ngoại tuyến, có mạng giá trị và kho dữ liệu cũ. Bản rút gọn phải khai là "kiểu AWR".`},
{ten:'SPG',full:'SPG (Softmax Policy Gradient)',d:'9/2017',hn:'NeurIPS 2017',src:'Ding và Soricut, "Cold-Start RL with Softmax Policy Gradient"',link:'https://arxiv.org/abs/1709.09346',st:C,
 idea:'RL cho sinh câu thường phải khởi động bằng SFT vì lúc đầu mô hình viết toàn câu điểm thấp. Bài này đưa thẳng phần thưởng vào phân phối dùng để lấy mẫu, nên học được cả khi chưa khởi động.\n\nTrong nhóm, câu điểm cao nhận phần trọng số lớn hơn.',
 how:'q(y) ∝ π(y) · exp( r(y) / τ )\nCài đặt: Aᵢ = softmax(r/τ)ᵢ − 1/G',
 fig:cot(a=>softmax(a,0.2).map(v=>v-1/8),{t:'Trọng số từng câu (τ = 0,2)'}),
 diff:'Thay "trừ trung bình rồi chia độ lệch chuẩn" bằng softmax trong nhóm, trừ đi phần chia đều 1/8.',
 cfg:'τ = 0,2, thêm mốc 1/G. Mẫu lấy từ mô hình hiện tại.',
 n:`- Bài gốc lấy mẫu từ phân phối đã trộn thưởng. Bản ở đây lấy mẫu từ mô hình rồi sửa bằng trọng số.\n- Bài gốc thử trên tóm tắt văn bản và chú thích ảnh.`},
{ten:'PPO + GAE',full:'PPO + GAE (Proximal Policy Optimization)',d:'7/2017',hn:'arXiv',src:'Schulman và cs., "Proximal Policy Optimization Algorithms"',link:'https://arxiv.org/abs/1707.06347',link2:['GAE (ICLR 2016)', 'https://arxiv.org/abs/1506.02438'],st:G,
 idea:'Một mạng phụ (critic) đoán điểm cho câu đang viết dở. Điểm thật cao hơn điểm đoán thì khuyến khích.\n\nMỗi lần cập nhật, phần đổi xác suất vượt ±20% không được thưởng thêm, nên mô hình học từng bước nhỏ. GAE điều chỉnh việc tin điểm thật hay tin critic, qua tham số λ.',
 how:'min( ρ·A , cắt(ρ; 0,8; 1,2)·A )\nδₜ = rₜ + V(t+1) − V(t);  Aₜ = Σₖ λᵏ δₜ₊ₖ  (γ = 1)',
 fig:duong('Mục tiêu của PPO khi A = 1',rng(0,2,40),[{name:'có cắt ở 1,2',c:BAD,f:r=>Math.min(r,1.2)},{name:'không cắt',c:FOOTD,f:r=>r}],{xd:2,freq:10}),
 diff:'Mốc do critic đoán, lợi thế tính theo từng token. GRPO giữ phép cắt của PPO và bỏ critic.',
 cfg:'hai lượt λ = 1 và λ = 0,95, μ = 2, 1.000 lần cập nhật. Critic là một đầu nhỏ gắn trên mô hình.',
 n:`- PPO là thuật toán của InstructGPT.\n- Critic ở đây là MLP hai tầng trên trạng thái ẩn, không phải một mô hình riêng đủ cỡ, phải khai.\n- Mỗi lô câu được cập nhật hai lần, nên cần 1.000 lần cập nhật để đi hết 1.000 màn hình.`},
{ten:'Trộn RL và SFT',full:'Trộn RL và SFT (mixed objective)',d:'5/2017',hn:'ICLR 2018',src:'Paulus, Xiong và Socher, "A Deep Reinforced Model for Abstractive Summarization"',link:'https://arxiv.org/abs/1705.04304',st:C,
 idea:'Chỉ chạy theo điểm thưởng thì câu có thể được điểm cao mà đọc không trôi chảy. Cách chữa là cộng thêm mất mát chép câu chuẩn.\n\nRL kéo về phía điểm cao, SFT giữ câu ở gần văn phong gốc.',
 how:'Mất mát = L_RL + λ · CE(câu chuẩn)\nBài gốc: γ · L_RL + (1 − γ) · L_ML',
 fig:soDo('Hai nguồn gradient cho cùng một mô hình',[[0.20,0.55,1.90,0.80,'8 câu tự viết,\nchấm SPICE',{fill:LIGHT}],[2.40,0.55,1.90,0.80,'Câu chuẩn\ncủa người',{fill:LIGHT}],[0.20,1.65,1.90,0.45,'mất mát RL',{}],[2.40,1.65,1.90,0.45,'λ × mất mát SFT',{}],[1.15,2.45,2.20,0.50,'Cập nhật mô hình',{fill:HL,bold:true}]],[[1.15,1.37,0,0.26],[3.35,1.37,0,0.26],[1.60,2.12,0,0.30],[2.90,2.12,0,0.30]]),
 diff:'GRPO chỉ học từ câu tự viết. Bản này mỗi bước còn nhìn câu chuẩn thêm một lần.',
 cfg:'lợi thế kiểu GRPO, λ = 0,1 (giá trị tự chọn).',
 n:`- Bài gốc dùng phần RL kiểu SCST với ROUGE. Ở đây phần RL là GRPO với SPICE.`},
{ten:'ES',full:'ES (Evolution Strategies)',d:'3/2017',hn:'arXiv',src:'Salimans và cs., "Evolution Strategies as a Scalable Alternative to RL"',link:'https://arxiv.org/abs/1703.03864',st:C,
 idea:'Không tính đạo hàm. Thêm nhiễu ngẫu nhiên vào trọng số để tạo nhiều bản sao, cho mỗi bản viết câu và chấm điểm.\n\nTrọng số được dịch về phía những hướng nhiễu cho điểm cao.',
 how:'θ ← θ + η · (1/n) · Σ zᵢ · εᵢ\nεᵢ: nhiễu;  zᵢ: điểm đã chuẩn hoá của bản sao i',
 fig:soDo('Một bước ES',[[0.15,1.35,0.85,0.70,'θ',{fill:HL,bold:true,fs:15}],[1.40,0.55,1.25,0.55,'θ + ε₁: 0,52',{fill:LIGHT}],[1.40,1.42,1.25,0.55,'θ − ε₁: 0,41',{fill:LIGHT}],[1.40,2.30,1.25,0.55,'θ + ε₂: 0,47',{fill:LIGHT}],[3.10,1.30,1.25,0.80,'dịch về phía\nđiểm cao',{bold:true}]],[[1.02,1.70,0.35,-0.87],[1.02,1.70,0.35,0],[1.02,1.70,0.35,0.87],[2.67,0.82,0.40,0.70],[2.67,1.70,0.40,0],[2.67,2.57,0.40,-0.70]]),
 diff:'Thăm dò ở trọng số thay vì ở từ ngữ. Không lan truyền ngược, không phạt KL.',
 cfg:'trên trọng số LoRA, 16 bản sao mỗi bước, 2 màn hình mỗi bước. Chưa thử trên GPU.',
 n:`- Điểm trong hình là ví dụ.\n- Công thức không chia σ, theo một bài 2025 về ES cho LLM, vì chia σ làm bước dịch quá lớn trên LoRA.`},
{ten:'SCST',full:'SCST (Self-Critical Sequence Training)',d:'12/2016',hn:'CVPR 2017',src:'Rennie và cs., "Self-Critical Sequence Training for Image Captioning"',link:'https://arxiv.org/abs/1612.00563',st:G,
 idea:'Mô hình viết một câu tham lam: ở mỗi bước luôn chọn từ có xác suất cao nhất. Câu này là mốc.\n\nCác câu lấy mẫu ngẫu nhiên được so với mốc đó. Câu nào điểm cao hơn thì khuyến khích, thấp hơn thì giảm.',
 how:'Aᵢ = r(câu lấy mẫu i) − r(câu tham lam)',
 fig:cot((a,k)=>a.map(v=>v-(k==='A'?0.6:0.5)),{t:'Trọng số từng câu (ví dụ câu tham lam: A 0,6; B 0,5)'}),
 diff:'Mốc là một câu tham lam thay cho trung bình 8 câu. Không chia độ lệch chuẩn. Gần bài toán này nhất: sinh câu ngắn từ ảnh, thưởng là độ đo văn bản.',
 cfg:'8 câu lấy mẫu cộng 1 câu tham lam, giữ phạt KL, 500 lần cập nhật.',
 n:`- Khi viết phải ghi "mốc câu tham lam kiểu SCST trong khung GRPO", vì bài gốc không có phạt KL và không lấy 8 mẫu.\n- Bài gốc tối ưu CIDEr trên COCO.`},
{ten:'SeqGAN',full:'SeqGAN (Sequence GAN with Policy Gradient)',d:'9/2016',hn:'AAAI 2017',src:'Yu và cs., "SeqGAN: Sequence Generative Adversarial Nets with Policy Gradient"',link:'https://arxiv.org/abs/1609.05473',st:C,
 idea:'Phần thưởng không đến từ SPICE mà từ một mạng phân biệt: đoán xem câu là của người hay của máy.\n\nMô hình viết câu học cách làm mạng kia đoán nhầm, mạng kia học cách đoán đúng hơn. Hai bên cùng tiến.',
 how:'thưởng(y) = D(y) = xác suất y là câu người viết\nD học trên: câu chuẩn (1), câu mô hình (0)',
 fig:soDo('Hai mạng học đối kháng',[[0.20,0.60,1.70,0.75,'Mô hình viết câu',{fill:HL,bold:true}],[2.60,0.60,1.70,0.75,'Câu của máy',{fill:LIGHT}],[2.60,2.00,1.70,0.75,'Mạng phân biệt D',{fill:HL,bold:true}],[0.20,2.00,1.70,0.75,'Câu chuẩn\ncủa người',{fill:LIGHT}]],[[1.92,0.97,0.64,0],[3.45,1.37,0,0.60],[1.92,2.37,0.64,0],[2.58,2.00,-0.95,-0.62]],()=>T('thưởng',FX+1.20,FY+1.60,0.75,0.24,{fontSize:11,color:FOOTC,align:'center',bold:true})),
 diff:'Đổi luôn phần thưởng, nên không cùng nhóm so sánh với các lượt giữ SPICE.',
 cfg:'bản rút gọn: D là mạng nhỏ trên trạng thái ẩn, chấm cả câu, lợi thế kiểu GRPO.',
 n:`- Bài gốc có rollout Monte Carlo để chấm từng token. Bản rút gọn bỏ phần này, phải khai.`},
{ten:'RAML',full:'RAML (Reward Augmented Maximum Likelihood)',d:'9/2016',hn:'NeurIPS 2016',src:'Norouzi và cs., "Reward Augmented Maximum Likelihood…"',link:'https://arxiv.org/abs/1609.00150',st:C,
 idea:'SFT chỉ dạy một câu chuẩn. RAML dạy cả những câu gần câu chuẩn, câu nào điểm càng cao thì được học càng nhiều.\n\nTổng trọng số cố định, câu điểm cao lấy phần của câu điểm thấp.',
 how:'q(y) ∝ exp( r(y) / τ )\nCài đặt: wᵢ = G · softmax(r/τ)ᵢ',
 fig:cot(a=>softmax(a,0.2).map(v=>8*v),{t:'Trọng số từng câu (τ = 0,2; trung bình luôn bằng 1)'}),
 diff:'Trọng số luôn dương, không có câu bị phạt. Không trừ mốc.',
 cfg:'bản rút gọn: câu lấy từ chính mô hình, không lấy từ phân phối quanh câu chuẩn như bài gốc.',
 n:`- Phải khai là "kiểu RAML" vì nguồn mẫu khác bài gốc.\n- SPG dùng cùng softmax nhưng trừ thêm phần chia đều.`},
{ten:'A2C',full:'A2C (Advantage Actor-Critic)',d:'2/2016',hn:'ICML 2016',src:'Mnih và cs., "Asynchronous Methods for Deep RL" (bài A3C; A2C là bản đồng bộ)',link:'https://arxiv.org/abs/1602.01783',st:'Mới chạy thử',
 idea:'Hai vai: actor viết câu, critic nhìn phần câu đang viết dở và đoán câu sẽ được mấy điểm.\n\nCâu viết xong, điểm thật cao hơn điểm đoán thì khuyến khích. Critic cũng học để đoán sát hơn.',
 how:'Aₜ = r − V(trạng thái ở token t)\nCritic học bằng sai số bình phương (V − r)²',
 fig:()=>{ frame('Ví dụ: câu được r = 0,8, critic đoán dần theo từng token');
   const tk=['Tap','the','Save','button'],V=[0.5,0.5,0.6,0.7],x0=FX+0.45,bw=0.62,yb=FY+2.45,sc=2.1,g=0.95;
   L(FX+0.25,yb,FW-0.5,0,GREY,0.75); L(FX+0.25,yb-0.8*sc,FW-0.5,0,OK,1.25,{dash:true}); T('r = 0,8',FX+FW-0.95,yb-0.8*sc-0.23,0.75,0.2,{fontSize:10.5,color:OK,align:'right'});
   tk.forEach((t,i)=>{ const x=x0+i*g; R(x,yb-V[i]*sc,bw,V[i]*sc,FOOTD); T('V = '+vn(V[i],1),x-0.1,yb-V[i]*sc+0.05,bw+0.2,0.2,{fontSize:10,align:'center',color:WHITE}); T(t,x-0.1,yb+0.05,bw+0.2,0.22,{fontSize:11,align:'center'}); T('A = '+vn(0.8-V[i],1),x-0.15,yb+0.29,bw+0.3,0.22,{fontSize:11,align:'center',color:FOOTC,bold:true}); }); },
 diff:'Mốc do một mạng học được đoán, tính cho từng token. Tốn bộ nhớ hơn và phải chờ critic học đủ tốt.',
 cfg:'chạy thử 50 màn hình, mỗi bước chậm hơn GRPO khoảng 17%. Chưa chạy đủ 500 lần cập nhật.',
 n:`- Điểm V và r trong hình là ví dụ.\n- PPO là A2C cộng thêm phép cắt và cập nhật nhiều lần mỗi lô.`},
{ten:'MRT',full:'MRT (Minimum Risk Training)',d:'12/2015',hn:'ACL 2016',src:'Shen và cs., "Minimum Risk Training for Neural Machine Translation"',link:'https://arxiv.org/abs/1512.02433',st:C,
 idea:'Lấy vài câu mô hình viết cho cùng màn hình, coi đó là toàn bộ lựa chọn. Tính điểm mất kỳ vọng trên tập này, câu mô hình hay viết thì đóng góp nhiều.\n\nGiảm điểm mất tức là dồn xác suất về những câu điểm cao.',
 how:'Q(y) = π(y)^{α} / Σ π(y′)^{α}  trên tập mẫu\nRủi ro = −Σ Q(y) · r(y)',
 fig:cot(a=>dev(a).map(v=>v/8),{t:'Q·(r − trung bình theo Q), giả sử 8 câu cùng xác suất',d:3}),
 diff:'Mức đẩy phụ thuộc cả xác suất hiện tại của câu. Mốc là trung bình theo Q, tự sinh ra từ phép chuẩn hoá.',
 cfg:'dùng lại 8 câu mỗi màn hình, α = 0,005 như bài gốc.',
 n:`- Trọng số thật còn nhân thêm α và hệ số theo số token.\n- Bài gốc có bỏ mẫu trùng, bản ở đây không bỏ.`},
{ten:'MIXER',full:'MIXER (Mixed Incremental Cross-Entropy Reinforce)',d:'11/2015',hn:'ICLR 2016',src:'Ranzato và cs., "Sequence Level Training with Recurrent Neural Networks"',link:'https://arxiv.org/abs/1511.06732',st:C,
 idea:'Chuyển dần từ chép sang tự viết. Lúc đầu phần đầu câu chép theo câu chuẩn, chỉ phần cuối là mô hình tự viết và được chấm điểm.\n\nTheo thời gian, phần tự viết dài ra cho tới khi phủ cả câu.',
 how:'k token đầu: mất mát SFT\nT − k token sau: REINFORCE với thưởng\nk giảm dần về 0',
 fig:()=>{ frame('Phần chép và phần tự viết theo thời gian train');
   const tk=['Tap','the','Save','button'],cw=0.80,x0=FX+1.05; [['Đầu',3],['Giữa',2],['Sau',1],['Cuối',0]].forEach(([lab,k],r)=>{ const y=FY+0.48+r*0.52; T(lab,FX+0.15,y,0.85,0.40,{fontSize:11.5,valign:'mid',color:GREY}); tk.forEach((t,i)=>B(x0+i*cw,y,cw-0.06,0.40,i<k?t:'tự viết',{fill:i<k?LIGHT:HL,color:i<k?GREY:FOOTB,bold:i>=k,fs:11})); });
   T('Ô xám: chép câu chuẩn. Ô tím: tự viết, học bằng thưởng.',FX+0.15,FY+2.66,FW-0.3,0.3,{fontSize:10.5,color:GREY,valign:'mid'}); },
 diff:'Trộn SFT và RL ngay trong một câu. GRPO ở đây chỉ làm RL, vì SFT đã xong ở S1.',
 cfg:'bản rút gọn từ S1: phần chép giảm từ 50% về 0 trong nửa đầu số bước, sau đó là GRPO.',
 n:`- Một trong những bài đầu tiên dùng RL tối ưu thẳng BLEU và ROUGE.\n- Bài gốc dùng lịch theo epoch và mốc hồi quy, bản rút gọn dùng tỉ lệ câu và mốc trung bình nhóm.`},
{ten:'TRPO',full:'TRPO (Trust Region Policy Optimization)',d:'2/2015',hn:'ICML 2015',src:'Schulman và cs., "Trust Region Policy Optimization"',link:'https://arxiv.org/abs/1502.05477',st:'Chưa viết mã',
 idea:'Tiền thân của PPO. Mỗi bước chỉ được đi trong một vùng tin cậy quanh mô hình hiện tại, đo bằng KL.\n\nCách này có cơ sở lý thuyết chặt hơn phép cắt của PPO, nhưng mỗi bước phải giải một bài toán tối ưu có ràng buộc.',
 how:'Tối đa E[ ρ · A ]\nvới ràng buộc KL(π_cũ ‖ π_mới) ≤ δ',
 fig:()=>{ frame('Vùng tin cậy'); slide.addShape('ellipse',{x:FX+0.55,y:FY+0.65,w:2.6,h:2.1,fill:{color:HL},line:{color:FOOTC,width:1.5,dashType:'dash'}});
   const cx=FX+1.85,cy=FY+1.70; slide.addShape('ellipse',{x:cx-0.06,y:cy-0.06,w:0.12,h:0.12,fill:{color:FOOTB},line:{color:FOOTB}}); T('mô hình hiện tại',cx-0.75,cy+0.09,1.5,0.24,{fontSize:11,align:'center'});
   L(cx+0.07,cy-0.60,0.80,0.54,OK,2.25,{arrow:true,flipV:true}); L(cx+0.95,cy-1.02,0.62,0.40,BAD,1.5,{arrow:true,flipV:true,dash:true});
   T('bước được phép',cx-0.70,cy-0.62,1.15,0.24,{fontSize:11,color:OK,align:'center'}); T('bước quá xa,\nkhông cho đi',FX+3.20,FY+1.05,1.2,0.42,{fontSize:11,color:BAD,align:'center'}); T('KL ≤ δ',FX+3.15,FY+2.25,0.9,0.26,{fontSize:12,color:FOOTC,bold:true}); },
 diff:'Ràng buộc KL cứng cho từng bước so với mô hình ngay trước đó. GRPO dùng phép cắt, và phạt KL mềm so với S1.',
 cfg:'chưa cài. Cần đạo hàm bậc hai và nhiều lần lặp mỗi bước, có thể không vừa bộ nhớ T4.',
 n:`- PPO đã chạy và là bản thay thế rẻ hơn của TRPO.\n- Nhận định về bộ nhớ là suy từ cấu trúc thuật toán, chưa đo.`},
{ten:'DQN',full:'DQN (Deep Q-Network)',d:'12/2013',hn:'Nature 2015',src:'Mnih và cs., "Playing Atari with Deep RL" (2013) và bản Nature 2015',link:'https://arxiv.org/abs/1312.5602',link2:['Nature', 'https://doi.org/10.1038/nature14236'],st:'Chưa viết mã',
 idea:'Không học trực tiếp cách viết. Mạng học giá trị Q: ở vị trí này, nếu chọn từ này thì cuối câu được khoảng bao nhiêu điểm. Khi viết thì chọn từ có Q cao nhất.\n\nĐây là thuật toán mở đầu thời kỳ RL học sâu, nổi tiếng với các trò chơi Atari.',
 how:'Q(s, a) ← r + γ · maxₐ′ Q_đích(s′, a′)\nChọn từ: argmax Q(s, a)',
 fig:()=>{ frame('Ví dụ: giá trị Q của từ kế tiếp sau "Tap the"'); [['Save',0.82],['Cancel',0.35],['Back',0.28],['Menu',0.20]].forEach(([t,v],i)=>{ const y=FY+0.55+i*0.55; T(t,FX+0.20,y,0.85,0.36,{fontSize:12.5,valign:'mid',bold:i===0}); R(FX+1.10,y+0.05,2.5*v/0.82,0.26,i?FOOTD:OK); T(vn(v),FX+1.18+2.5*v/0.82,y,0.6,0.36,{fontSize:12,valign:'mid'}); });
   T('Bài toán thật có khoảng 152 nghìn token ở mỗi vị trí.',FX+0.15,FY+2.74,FW-0.3,0.28,{fontSize:10.5,color:GREY,valign:'mid'}); },
 diff:'Học giá trị thay vì học xác suất. Thưởng chỉ có ở cuối câu, nên giá trị phải truyền ngược qua từng từ.',
 cfg:'chưa cài. Logits của S1 không phải giá trị Q nên khởi đầu lệch thang, rủi ro không học được.',
 n:`- DQN được nhắc nhiều nhất trong mẫu tài liệu RL chung đã đếm.\n- Giá trị Q trong hình là ví dụ.`},
{ten:'CEM',full:'CEM (Cross-Entropy Method)',d:'9/1999',hn:'Tạp chí MCAP',src:'Rubinstein, "The Cross-Entropy Method for Combinatorial and Continuous Optimization"',link:'https://doi.org/10.1023/A:1010091220143',st:C,
 idea:'Sinh một loạt phương án, giữ lại nhóm tốt nhất, chỉnh phân phối về phía nhóm đó rồi lặp lại.\n\nỞ đây phương án là câu: học lại 25% câu điểm cao nhất của mỗi nhóm.',
 how:'A = 1 cho 2 trên 8 câu điểm cao nhất\nA = 0 cho các câu còn lại',
 fig:cot(a=>top(a,2),{d:0}),
 diff:'Chỉ có khen, không có phạt. Các câu được giữ có trọng số bằng nhau, không phân biệt hơn nhiều hay hơn ít.',
 cfg:'giữ phạt KL 0,04. Nhóm 8 câu cùng điểm thì bỏ.',
 n:`- RFT giữ một câu, CEM giữ hai câu.\n- CEM gốc là phương pháp tối ưu tổng quát, không dành riêng cho LLM.`},
{ten:'REINFORCE',full:'REINFORCE',d:'5/1992',hn:'Tạp chí Machine Learning',src:'Williams, "Simple Statistical Gradient-Following Algorithms…"',link:'https://doi.org/10.1007/BF00992696',st:G,
 idea:'Thuật toán gốc của họ gradient chính sách. Viết một câu, chấm điểm, điểm cao hơn mốc thì khuyến khích, thấp hơn thì giảm.\n\nMốc là trung bình trượt của điểm trên mọi màn hình, nên không biết màn hình hiện tại dễ hay khó.',
 how:'A = r − b\nb ← 0,9 · b + 0,1 · (điểm mới)',
 fig:cot(a=>a.map(v=>v-0.4),{t:'Trọng số từng câu (ví dụ mốc chung b = 0,4)'}),
 diff:'GRPO so với 7 câu khác của cùng màn hình. REINFORCE so với mặt bằng chung của mọi màn hình.',
 cfg:'8 câu mỗi màn hình, mốc trung bình trượt, giữ phạt KL, 500 lần cập nhật.',
 n:`- Nhìn hình: khi mốc chung thấp hơn điểm của màn hình B, gần như mọi câu của B đều được khen.\n- Bản không mốc (A = r) đã có mã, chưa train.`},
];
// Chỉ trình 12 thuật toán đã có số test. Muốn thêm/bớt thì sửa danh sách này.
const CHON=['SAPO','GSPO','CISPO','Dr.GRPO','DAPO','REINFORCE++','RLOO','DPO trực tuyến','GRPO','PPO + GAE','SCST','REINFORCE'];
const ALG=TAT_CA.filter(a=>CHON.includes(a.ten));
if(ALG.length!==CHON.length) throw new Error('CHON có tên không khớp');
const TOTAL = ALG.length + 2;

// ---------- 1 · Bảng tổng ----------
newSlide(`${ALG.length} thuật toán RL, mới nhất xếp trước`);
{ const c=[0.50,2.00,1.10,2.70,2.90], rh=0.46; let y=0.85;
  const row=(cells,f)=>{ let x=0.40; cells.forEach((t,i)=>{ T(t,x+0.08,y,c[i]-0.10,rh,Object.assign({fontSize:13.5,valign:'mid'},f(i))); x+=c[i]; }); };
  R(0.40,y,9.2,rh,FOOTB); row(['','Thuật toán','Công bố','Hội nghị, tạp chí','Link bài'],()=>({bold:true,color:WHITE,fontSize:13})); y+=rh;
  ALG.forEach((a,i)=>{ if(a.ten==='GRPO') R(0.40,y,9.2,rh,HL);
    row([String(i+1),a.ten,a.d,a.hn.replace('Tạp chí ',''),[{text:a.link.replace('https://',''),options:{hyperlink:{url:a.link}}}]],j=>j===0?{color:GREY}:j===1?{bold:true}:j===3?{color:a.hn==='arXiv'?GREY:FOOTC,bold:a.hn!=='arXiv'}:j===4?{fontSize:12}:{});
    L(0.40,y+rh,9.2,0,RULE,0.75); y+=rh; }); }
note(`- Cả 12 thuật toán đều đã train và có số trên tập kiểm.
- Hàng GRPO tô màu vì là thuật toán đề tài chọn.
- Tháng năm là lúc công bố bản đầu tiên, nên có thể sớm hơn năm hội nghị. Ghi arXiv là chưa thấy bản đăng hội nghị.`);
foot();

// ---------- 2 · Nền chung ----------
newSlide('Vòng học chung và các ký hiệu dùng ở những slide sau');
{ const y=0.90,h=0.95; [['Màn hình\nvà tác vụ',0.40,1.75,LIGHT],['Mô hình viết\n8 câu',2.60,1.85,LIGHT],['Chấm SPICE\ntừng câu',4.90,1.75,LIGHT],['Đổi điểm thành\ntrọng số học',7.10,2.50,HL]].forEach(b=>B(b[1],y,b[2],h,b[0],{fill:b[3],fs:14,bold:true}));
  [[2.18,0.38],[4.48,0.38],[6.68,0.38]].forEach(a=>L(a[0],y+h/2,a[1],0,FOOTC,1.75,{arrow:true}));
  T('Các thuật toán khác nhau chủ yếu ở ô cuối.',0.40,1.98,9.2,0.34,{fontSize:14,color:FOOTB,bold:true,valign:'mid'});
  const rows=[['r, r̄','Điểm thưởng của một câu, và điểm trung bình của 8 câu cùng màn hình'],['A','Lợi thế: câu này tốt hơn mốc bao nhiêu. A > 0 thì tăng xác suất câu, A < 0 thì giảm'],['std','Độ lệch chuẩn. Nhóm 8 câu gần cùng điểm thì std nhỏ'],['π, log π','Xác suất mô hình viết ra câu hoặc token đó'],['ρ','Tỉ số xác suất mới / cũ. Bằng 1 ở lần cập nhật đầu của mỗi lô'],['μ','Số lần cập nhật trên mỗi lô câu đã sinh. Lưới mặc định μ = 1'],['KL','Độ lệch giữa hai mô hình. Phạt KL giữ mô hình không đi quá xa S1'],['S1','Mô hình sau SFT, điểm xuất phát của mọi lượt trong lưới']];
  rows.forEach((r,i)=>{ const yy=2.45+i*0.50; if(i%2===0) R(0.40,yy,9.2,0.50,LIGHT); T(r[0],0.55,yy,1.15,0.50,{fontSize:14,bold:true,color:FOOTC,valign:'mid'}); T(r[1],1.75,yy,7.75,0.50,{fontSize:13,valign:'mid'}); });
  T([{text:'Ví dụ dùng chung cho các hình cột. ',options:{bold:true,color:FOOTC}},{text:'Màn hình A có 8 câu khác nhau rõ: 0,9 · 0,7 · 0,7 · 0,5 · 0,4 · 0,4 · 0,3 · 0,1. Màn hình B gần hoà: 0,6 · 0,6 · 0,5 · 0,5 · 0,5 · 0,5 · 0,4 · 0,4. Cả hai có trung bình 0,5.'}],0.40,6.52,9.2,0.62,{fontSize:12.5,valign:'mid'}); }
note(`- Vì đi từ mới tới cũ, các slide đầu nhắc tới GRPO trước khi tới slide GRPO. Chỉ cần nhớ: GRPO lấy điểm câu trừ trung bình nhóm, rồi chia độ lệch chuẩn nhóm.
- Hai màn hình A và B là số ví dụ, dùng lại ở mọi hình cột để so các thuật toán với nhau.
- Các thuật toán chỉ đổi phép cắt (SAPO, GSPO, CISPO) cần μ từ 2 trở lên mới khác GRPO.`);
foot();

// ---------- 3.. · Mỗi thuật toán một slide ----------
ALG.forEach((a,i)=>{
  newSlide(`${i+1}. ${a.full}`);
  const hw=a.hn.length>16?2.45:1.55;
  R(0.40,0.74,0.95,0.46,HL); T(a.d,0.40,0.74,0.95,0.46,{fontSize:14,bold:true,color:FOOTB,align:'center',valign:'mid'});
  R(1.43,0.74,hw,0.46,FOOTC); T(a.hn,1.43,0.74,hw,0.46,{fontSize:13,bold:true,color:WHITE,align:'center',valign:'mid'});
  const tx=1.43+hw+0.15, lk=(u)=>({text:u.replace('https://',''),options:{hyperlink:{url:u}}});
  T(a.src,tx,0.70,9.6-tx,0.28,{fontSize:11.5,color:INK,valign:'mid'});
  T([lk(a.link),...(a.link2?[{text:'    '+a.link2[0]+': '},lk(a.link2[1])]:[])],tx,0.98,9.6-tx,0.26,{fontSize:11.5,color:GREY,valign:'mid'});
  const P=(x,y,w,h,t,body,o={})=>{ R(x,y,w,h,o.fill||LIGHT); T(t,x+0.15,y+0.08,w-0.3,0.30,{fontSize:13,bold:true,color:FOOTC,valign:'mid'}); T(body,x+0.15,y+0.42,w-0.3,h-0.48,{fontSize:o.fs||15}); };
  P(0.40,1.35,4.55,3.40,'Ý tưởng',dinh(a.idea));
  P(0.40,4.87,4.55,2.18,a.dTitle||'Khác GRPO',dinh(a.diff));
  P(FX,1.35,FW,2.03,'Cách tính',ct(a.how),{fill:HL});
  const fy=FY; a.fig(); FY=fy;
  note(a.n+`\n- Trong đề tài (${a.st.toLowerCase()}): ${a.cfg}`); foot();
});

pptx.writeFile({fileName:process.env.OUT_PPTX||path.join(__dirname,'..','THUAT_TOAN_RL_THEO_DO_MOI_2_12.pptx')}).then(()=>{
  const md=['# Kịch bản: các thuật toán RL đã tìm hiểu, xếp theo độ mới (2/12/2026)','','Đi kèm `slides/THUAT_TOAN_RL_THEO_DO_MOI_2_12.pptx`. Sinh tự động từ `slides/build/build_rl_theo_do_moi.js`; sửa lời ở script, không sửa tay file này.',''];
  NOTES.forEach(n=>md.push(`## Slide ${n.page}: ${n.title}`,n.t,''));
  fs.writeFileSync(path.join(__dirname,'..','KICH_BAN_RL_THEO_DO_MOI_2_12.md'),md.join('\n'));
  console.log('PAGE',PAGE,'TOTAL',TOTAL,'ALG',ALG.length);
});
