const fs=require('fs');const {chromium}=require('playwright');
// usage: node render.js questions/q001.json outdir
const [,,qf,out]=process.argv;
const D=JSON.parse(fs.readFileSync(qf,'utf8'));const S=D;
D.typeName={order:'글의 순서',insert:'문장 삽입',irrel:'무관한 문장'}[D.type];
fs.mkdirSync(out,{recursive:true});
const esc=s=>s;
const CIRC=["①","②","③","④","⑤"];
function mark(text,hls,cls){ (hls||[]).forEach(h=>{const re=new RegExp('('+h.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','i');text=text.replace(re,`<mark class="${cls||''}">$1</mark>`)});return text;}
function strip(t){return (t||'').replace(/<[^>]+>/g,'');}
function marks(t){return strip(t).replace(/\[\[(.+?)\]\]/g,'<mark>$1</mark>').replace(/\{\{(.+?)\}\}/g,'<mark class="b">$1</mark>').replace(/##(.+?)##/g,'<span class="rb">$1</span>');}
function ansText(){return D.type==='order'?`정답 ${CIRC[D.ans-1]}  ${D.order}`:`정답 ${CIRC[D.ans-1]}`;}
const CSS=`
*{margin:0;padding:0;box-sizing:border-box}
body{width:1280px;height:720px;font-family:'Pretendard',sans-serif;background:#F6F8EC;color:#1a1f2e;overflow:hidden;word-break:keep-all}
.frame{position:absolute;inset:0;padding:38px 56px;display:flex;flex-direction:column}
.top{display:flex;align-items:center;gap:12px;margin-bottom:22px}
.logo{width:46px;height:46px;background:#C8F03C;border:2px solid #1a1f2e;font-weight:900;font-size:20px;display:flex;align-items:center;justify-content:center}
.ttl{font-weight:800;font-size:20px}.ttl small{display:block;font:600 12px monospace;letter-spacing:.2em;color:#666}
.sp{flex:1}.chip{background:#1a1f2e;color:#C8F03C;font-weight:800;padding:6px 14px;border-radius:20px;font-size:17px}
.chip.w{background:#fff;color:#1a1f2e;border:1.5px solid #1a1f2e}
.box{background:#fff;border:2px solid #1a1f2e;border-radius:10px;padding:20px 26px;font-family:'Times New Roman',serif;font-size:25px;line-height:1.55}
.lab{display:inline-block;background:#2B4BE0;color:#fff;font:800 16px Pretendard;padding:3px 10px;border-radius:5px;margin-bottom:8px}
mark{background:#FFE45C;padding:0 3px;border-radius:3px}mark.b{background:#C8F03C}mark.o{background:#FFB547}
.big{font-size:64px;font-weight:900;line-height:1.15}
.ans{font-size:40px;font-weight:900;color:#2B4BE0;margin-top:18px}
.flow{display:flex;gap:18px;align-items:center;margin-top:26px}
.node{width:96px;height:96px;border-radius:50%;border:3px solid #1a1f2e;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:900;background:#fff}
.node.on{background:#C8F03C}.node.g{background:#1a1f2e;color:#C8F03C;font-size:22px;width:120px;border-radius:48px}
.arr{font-size:36px;font-weight:900}
.why{margin-top:20px;background:#1a1f2e;color:#fff;border-radius:10px;padding:18px 24px;font-size:26px;font-weight:700;line-height:1.5}
.why em{font-style:normal;color:#C8F03C}
.notes{display:flex;flex-direction:column;gap:16px}
.np{background:#fff;border:2px solid #1a1f2e;border-left:14px solid #C8F03C;border-radius:10px;padding:16px 22px}
.np b{font-size:28px;display:block;margin-bottom:6px}.np span{font-size:22px;color:#333;line-height:1.45}
.pen{background:#FF5A4E;color:#fff;font-weight:800;padding:8px 16px;border-radius:8px;font-size:20px;align-self:flex-start;margin-bottom:16px}
.foot{position:absolute;bottom:18px;left:56px;font-size:14px;color:#777}
.small .box{font-size:21px}
.rb{border:3px solid #FF3B30;border-radius:6px;padding:0 4px;font-weight:700}
.why2{margin-top:16px;background:#1a1f2e;color:#fff;border-radius:10px;padding:16px 22px;font-size:24px;font-weight:700;line-height:1.5}
`;
function top(){return `<div class="top"><div class="logo">Sq</div><div class="ttl">순서는 과학이다<small>SEQUENCE LAB · BASIC 140</small></div><span class="sp"></span><span class="chip w">${D.src}</span><span class="chip">문항 ${String(D.no).padStart(3,'0')}</span></div>`;}
function flow(k){const o=D.order.split(/\s*-\s*/);let h='<div class="flow"><div class="node g">주어진 글</div>';o.forEach((p,i)=>{h+=`<span class="arr">→</span><div class="node ${i<k?'on':''}">${i<k?p:'?'}</div>`});return h+'</div>';}
function slideHTML(s){
 let b='';
 if(s.kind==='title'){b=`<div style="margin-top:70px"><div class="big">${D.typeName}<br>${String(D.no).padStart(3,'0')}번, 단서로 푼다</div><div class="ans">${ansText()}</div>${D.type==='order'?flow(0):''}</div>`;}
 else if(s.kind==='panel'){b=`<div class="box"><span class="lab">${s.label}</span><br>${marks(s.text)}</div>${s.why?`<div class="why2">${marks(s.why)}</div>`:''}`;}
 else if(s.kind==='given'){b=`<div class="box"><span class="lab">주어진 글</span><br>${mark(strip(D.given),[].concat(s.hl||[]),'')}</div><div class="why">💡 ${s.tip||'주어진 글의 핵심 단서를 기억해요'}</div>`;}
 else if(s.kind==='step'){const c=D.chain[s.i];b=`${flow(s.i+1)}<div class="box" style="margin-top:20px"><span class="lab">(${s.para})</span><br>${mark(strip(D[s.para]),s.hl,'b')}</div><div class="why">${c[1].replace(/<em>/g,'<em>')}</div>`;}
 else if(s.kind==='notes'){b=`<div class="pen">✏️ 일시정지하고 노트에 적어요 · 고등 필수 개념</div><div class="notes">${s.points.map((p,i)=>`<div class="np"><b>${i+1}. ${p.t}</b><span>${p.d}</span></div>`).join('')}</div>`;}
 else if(s.kind==='wrap'){const lines=D.type==='order'?D.chain.map(c=>`(${c[0]}) ${strip(c[1]).replace(/^\([ABC]\)\s*/,'')}`):(D.chain||[]).map(strip);
  b=`<div style="margin-top:30px"><div class="big" style="font-size:52px">정리</div>${D.type==='order'?flow(3):''}<div class="ans">${ansText()}</div><div class="why">${lines.join('<br>')}</div></div>`;}
 return `<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"><style>${CSS}</style></head><body><div class="frame ${strip(JSON.stringify(s)).length>0?'':''}">${top()}${b}</div><div class="foot">영핏 영어 연구소 · EngFit English Lab</div></body></html>`;
}
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1280,height:720}});
 for(let i=0;i<S.slides.length;i++){await pg.setContent(slideHTML(S.slides[i]),{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
  // auto-shrink if overflow
  await pg.evaluate(()=>{const f=document.querySelector('.frame');let fs=1;while(f.scrollHeight>720&&fs>0.6){fs-=0.05;document.querySelectorAll('.box,.why,.why2,.np').forEach(e=>e.style.zoom=fs);}});
  await pg.screenshot({path:`${out}/s${i}.png`});}
 await br.close();})();
