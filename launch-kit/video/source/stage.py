"""Builds stage_<cut>.html: every scene as HTML, animated by render(t) so each frame is exact. python stage.py film|short"""
import json, os, sys

V = os.path.dirname(os.path.abspath(__file__))
CUT = sys.argv[1]
W, H = (1920, 1080) if CUT == "film" else (1080, 1920)
tl = json.load(open(f"{V}/timeline_{CUT}.json"))
boxes = json.load(open(f"{V}/shots/boxes.json"))
TIERS = "M0 188V84A84 84 0 0 1 168 84V188H154V84A70 70 0 0 0 14 84V188ZM24 94H144V120A16 16 0 0 1 128 136H40A16 16 0 0 1 24 120ZM24 146H144V172A16 16 0 0 1 128 188H40A16 16 0 0 1 24 172ZM0 198H168V208A44 44 0 0 1 124 252H44A44 44 0 0 1 0 208Z"
LID = "M24 84A60 60 0 0 1 144 84Z"
WORD = "M0 -150H40A75.0 75.0 0 0 1 40 0H0ZM21 -129V-21H40A54.0 54.0 0 0 0 40 -129ZM124 -50A51 51 0 1 0 226 -50A51 51 0 1 0 124 -50ZM145 -50A30 30 0 1 0 205 -50A30 30 0 1 0 145 -50ZM323.900 -84.126A51 51 0 1 0 323.900 -15.874L308.294 -29.926A30 30 0 1 1 308.294 -70.074ZM340.9 -150H380.9A75.0 75.0 0 0 1 380.9 0H340.9ZM361.9 -129V-21H380.9A54.0 54.0 0 0 0 380.9 -129ZM566.9 0V-100H545.9V-91.243A51 51 0 1 0 545.9 -8.757V0ZM485.9 -50A30 30 0 1 0 545.9 -50A30 30 0 1 0 485.9 -50ZM587.9 -150H608.9V-91.243A51 51 0 1 1 608.9 -8.757V0H587.9ZM608.9 -50A30 30 0 1 0 668.9 -50A30 30 0 1 0 608.9 -50ZM704.9 -150H725.9V-91.243A51 51 0 1 1 725.9 -8.757V0H704.9ZM725.9 -50A30 30 0 1 0 785.9 -50A30 30 0 1 0 725.9 -50ZM917.9 0V-100H896.9V-91.243A51 51 0 1 0 896.9 -8.757V0ZM836.9 -50A30 30 0 1 0 896.9 -50A30 30 0 1 0 836.9 -50Z"

page = r"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}html,body{width:__W__px;height:__H__px;overflow:hidden;background:#faf6ee;font-family:'Plus Jakarta Sans',sans-serif;-webkit-font-smoothing:antialiased}
.scene{position:absolute;inset:0;overflow:hidden;opacity:0;will-change:opacity,transform}
.cream{background:radial-gradient(120% 90% at 30% 20%,#fffdf7 0%,#faf6ee 55%,#efe9dc 100%)}
.green{background:radial-gradient(120% 90% at 30% 20%,#13605a 0%,#0e4b45 60%,#0a3a35 100%);color:#faf6ee}
.terra{background:radial-gradient(120% 90% at 30% 20%,#c75a33 0%,#b84a27 60%,#9c3d1f 100%);color:#fff}
.grain{position:absolute;inset:0;opacity:.06;pointer-events:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)'/%3E%3C/svg%3E")}
.word{display:inline-block;opacity:0;will-change:transform,opacity}
.t-title{font-weight:800;letter-spacing:-.025em;line-height:1.05}
.chip{position:absolute;display:flex;align-items:center;gap:18px;font-weight:700;opacity:0}
.chip .n{display:grid;place-items:center;background:#b84a27;color:#fff;font-weight:800}
.laptop{position:absolute;background:#1b1b1b;border-radius:26px;box-shadow:0 40px 90px rgba(30,20,10,.28),0 8px 20px rgba(0,0,0,.18)}
.base{position:absolute;background:linear-gradient(#d9d4cb,#bdb6aa);border-radius:0 0 22px 22px;box-shadow:0 18px 40px rgba(0,0,0,.18)}
.phone{position:absolute;background:#141414;box-shadow:0 40px 90px rgba(30,20,10,.3),0 8px 20px rgba(0,0,0,.2)}
.screen{position:absolute;overflow:hidden;background:#fff}
.zoom{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.zoom img{display:block}
.ring{position:absolute;border:5px solid #b84a27;border-radius:14px;opacity:0;box-shadow:0 0 0 9999px rgba(20,14,8,0),0 0 30px rgba(184,74,39,.55)}
.tap{position:absolute;border-radius:50%;border:4px solid #b84a27;opacity:0}
#subs{position:absolute;left:0;right:0;display:flex;justify-content:center;pointer-events:none;z-index:50}
#subs span{background:rgba(12,10,8,.78);color:#fff;font-weight:600;border-radius:14px;text-align:center;max-width:86%;opacity:0}
.stat{position:absolute;text-align:center;opacity:0}
.stat b{display:block;font-weight:800;letter-spacing:-.03em;color:#f2ae1c}
</style></head><body>
<div id="root"></div><div id="subs"><span id="sub"></span></div>
<script>
const W=__W__,H=__H__,TL=__TL__,BOX=__BOX__,CUT="__CUT__";
const SVG_MARK=(h,ink)=>`<svg viewBox="0 0 168 252" style="height:${h}px;display:block;overflow:visible"><path fill="${ink}" d="__TIERS__"/><path class="lid" fill="#F2AE1C" d="__LID__"/></svg>`;
const SVG_WORD=(h,ink)=>`<svg viewBox="222 0 973 252" style="height:${h}px;display:block"><path fill="${ink}" fill-rule="evenodd" transform="translate(222 198) scale(1.06)" d="__WORD__"/></svg>`;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const out3=x=>1-Math.pow(1-clamp(x),3);
const back=x=>{x=clamp(x);const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const io=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const lerp=(a,b,p)=>a+(b-a)*p;
const big=W>H; const S=W>H?1:1.0;
const root=document.getElementById('root');
const scenes=[];

function el(html){const d=document.createElement('div');d.innerHTML=html.trim();return d.firstChild}
function words(text,cls,style){return `<div class="${cls}" style="${style}">`+text.split(' ').map(w=>`<span class="word">${w}</span>`).join(' ')+`</div>`}

for(const s of TL.scenes){
  const bg = s.kind==='stats'?'green':s.kind==='end'?'cream':(s.dark?'green':'cream');
  const node=el(`<div class="scene ${bg}"><div class="grain"></div></div>`);
  root.appendChild(node);
  const sc={s,node,parts:{}};
  const ink = bg==='green'?'#faf6ee':'#1a1a1a';
  if(s.kind==='title'){
    const fs= big?96:104;
    node.insertAdjacentHTML('beforeend',`<div style="position:absolute;right:${big?-120:-180}px;bottom:${big?-160:-120}px;opacity:.07" class="bgmark">${SVG_MARK(big?820:900, bg==='green'?'#faf6ee':'#0E4B45')}</div>`);
    node.insertAdjacentHTML('beforeend',`<div style="position:absolute;left:${big?150:90}px;right:${big?150:90}px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center">
      ${words(s.title,'t-title',`font-size:${fs}px;color:${bg==='green'?'#faf6ee':'#1a1a1a'}`)}
      <div class="tsub" style="margin-top:36px;font-size:${big?44:50}px;font-weight:500;opacity:0;color:${bg==='green'?'rgba(250,246,238,.8)':'#5c574e'}">${s.sub||''}</div></div>`);
  } else if(s.kind==='logo' || s.kind==='end'){
    const mh= big?300:340;
    node.insertAdjacentHTML('beforeend',`<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 ${big?160:80}px">
      <div style="display:flex;align-items:center;gap:${big?36:28}px;${big?'':'flex-direction:column'}"><div class="mark">${SVG_MARK(mh,'#0E4B45')}</div>
      <div class="wm" style="clip-path:inset(0 100% 0 0)">${SVG_WORD(big?150:130,'#0E4B45')}</div></div>
      ${words(s.title,'t-title',`margin-top:${big?60:80}px;font-size:${big?66:72}px;color:#1a1a1a`)}
      ${s.sub?`<div class="tsub" style="margin-top:28px;font-size:${big?40:46}px;font-weight:600;color:#b84a27;opacity:0">${s.sub}</div>`:''}
      ${s.kind==='end'?`<div class="handle" style="margin-top:${big?34:48}px;font-size:${big?30:38}px;color:#5c574e;opacity:0">@docdabba</div>`:''}</div>`);
  } else if(s.kind==='stats'){
    const n=s.stats.length;
    s.stats.forEach((st,i)=>{
      const x = big? (W/(n))*(i+.5) : W/2; const y= big? H/2-40 : 520+i*420;
      node.insertAdjacentHTML('beforeend',`<div class="stat" data-i="${i}" style="left:${x-300}px;width:600px;top:${y-150}px"><b style="font-size:${big?200:220}px" data-n="${st[0]}">0</b><span style="font-size:${big?40:46}px;font-weight:600">${st[1]}</span></div>`);
    });
  } else if(s.kind==='screen'){
    const shot=BOX[s.shot]; const phone=shot.w<600;
    let sw,sh,sx,sy,frame='';
    if(big && !phone){ sw=1300; sh=sw*shot.h/shot.w; sx=(W-sw)/2; sy=118;
      frame=`<div class="laptop" style="left:${sx-22}px;top:${sy-22}px;width:${sw+44}px;height:${sh+44}px"></div><div class="base" style="left:${sx-120}px;top:${sy+sh+22}px;width:${sw+240}px;height:26px"></div>`;
    } else if(big){ sh=900; sw=sh*shot.w/shot.h; sx=W-sw-260; sy=(H-sh)/2+10;
      frame=`<div class="phone" style="left:${sx-16}px;top:${sy-16}px;width:${sw+32}px;height:${sh+32}px;border-radius:64px"></div>`;
    } else { sw=W-180; sh=sw*shot.h/shot.w; if(!phone){ } ; if(sh>1480){sh=1480;sw=sh*shot.w/shot.h} sx=(W-sw)/2; sy=300;
      frame=`<div class="phone" style="left:${sx-18}px;top:${sy-18}px;width:${sw+36}px;height:${sh+36}px;border-radius:74px"></div>`;
    }
    const rad = (phone)? (big?50:58):0;
    node.insertAdjacentHTML('beforeend',`<div class="dev" style="position:absolute;inset:0">${frame}<div class="screen" style="left:${sx}px;top:${sy}px;width:${sw}px;height:${sh}px;border-radius:${rad}px"><div class="zoom"><img src="shots/${s.shot}.png" style="width:${sw}px;height:${sh}px"><div class="ring"></div><div class="tap"></div></div></div></div>`);
    const k = s.caption.match(/^(\d)\s+(.*)$/);
    const num = k?k[1]:'', text=k?k[2]:s.caption;
    if(big && phone){
      node.insertAdjacentHTML('beforeend',`<div class="side" style="position:absolute;left:170px;width:${sx-320}px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;opacity:0">
        ${num?`<div style="width:96px;height:96px;display:grid;place-items:center;background:#b84a27;color:#fff;font-weight:800;font-size:52px;margin-bottom:34px">${num}</div>`:''}
        <div class="t-title" style="font-size:84px">${text}</div></div>`);
    } else {
      node.insertAdjacentHTML('beforeend',`<div class="chip" style="${big?`left:${sx}px;top:34px;font-size:40px`:`left:90px;right:90px;top:120px;font-size:62px;line-height:1.15`}">${num?`<span class="n" style="${big?'width:58px;height:58px;font-size:32px':'width:92px;height:92px;font-size:52px;flex-shrink:0'}">${num}</span>`:''}<span>${text}</span></div>`);
    }
    sc.geo={sw,sh,sx,sy,scale:sw/shot.w,phone};
  }
  scenes.push(sc);
}

// subtitles: the spoken line, a few words at a time
const subs=[];
for(const s of TL.scenes){
  const parts=s.line.replace(/A\.I\./g,'AI').split(/(?<=[,.:?])\s+/).flatMap(p=>{const w=p.split(' ');const out=[];const n=big?9:6;for(let i=0;i<w.length;i+=n)out.push(w.slice(i,i+n).join(' '));return out});
  const total=parts.reduce((a,p)=>a+p.length,0); let t=s.voice_start;
  for(const p of parts){const d=s.voice_dur*p.length/total; subs.push({a:t,b:t+d,text:p}); t+=d;}
}
const subBox=document.getElementById('subs'), sub=document.getElementById('sub');
subBox.style.top = big? (H-118)+'px' : (H-300)+'px';
sub.style.fontSize = big? '40px':'52px'; sub.style.padding = big? '12px 28px':'18px 34px';

function render(t){
  for(const sc of scenes){
    const {s,node}=sc; const a=s.start, b=s.start+s.dur, l=t-a, p=l/s.dur;
    const vis = t>a-0.4 && t<b+0.4;
    node.style.display = vis?'block':'none'; if(!vis) continue;
    const fin=clamp((t-(a-0.25))/0.5), fout=clamp(((b+0.25)-t)/0.5);
    node.style.opacity = Math.min(fin,fout);
    node.style.transform = `scale(${1+0.02*(1-fin)})`;
    if(s.kind==='title'){
      node.querySelectorAll('.word').forEach((w,i)=>{const q=out3((l-0.15-i*0.07)/0.6);w.style.opacity=q;w.style.transform=`translateY(${(1-q)*46}px)`});
      const n=node.querySelectorAll('.word').length; const q=out3((l-0.3-n*0.07)/0.7);
      const ts=node.querySelector('.tsub'); ts.style.opacity=q; ts.style.transform=`translateY(${(1-q)*24}px)`;
      const bm=node.querySelector('.bgmark'); bm.style.transform=`rotate(${-8+l*1.2}deg) scale(${1+l*0.012})`;
    } else if(s.kind==='logo'||s.kind==='end'){
      const m=node.querySelector('.mark'); const q=back(l/0.9); m.style.transform=`scale(${0.4+0.6*q})`; m.style.opacity=clamp(l/0.3);
      const lid=node.querySelector('.lid'); const ql=out3((l-0.35)/0.6); lid.style.transform=`translateY(${(1-ql)*-60}px)`; lid.style.opacity=ql;
      const wm=node.querySelector('.wm'); const qw=io((l-0.6)/0.8); wm.style.clipPath=`inset(0 ${100-qw*100}% 0 0)`;
      node.querySelectorAll('.word').forEach((w,i)=>{const q=out3((l-1.3-i*0.06)/0.6);w.style.opacity=q;w.style.transform=`translateY(${(1-q)*36}px)`});
      const ts=node.querySelector('.tsub'); if(ts){const q=out3((l-2.1)/0.7); ts.style.opacity=q; ts.style.transform=`translateY(${(1-q)*20}px)`}
      const hd=node.querySelector('.handle'); if(hd){hd.style.opacity=out3((l-2.6)/0.7)}
    } else if(s.kind==='stats'){
      node.querySelectorAll('.stat').forEach((st,i)=>{const q=out3((l-0.2-i*0.35)/0.7); st.style.opacity=q; st.style.transform=`translateY(${(1-q)*40}px)`;
        const bEl=st.querySelector('b'); const N=+bEl.dataset.n; bEl.textContent=Math.round(N*io((l-0.2-i*0.35)/1.1))});
    } else if(s.kind==='screen'){
      const g=sc.geo; const dev=node.querySelector('.dev');
      const qe=out3(l/0.8); dev.style.transform=`translateY(${(1-qe)*60}px) scale(${0.96+0.04*qe})`; dev.style.opacity=qe;
      const chip=node.querySelector('.chip')||node.querySelector('.side'); const qc=out3((l-0.25)/0.6); chip.style.opacity=qc; chip.style.transform=`translateY(${(1-qc)*-20}px)`;
      const box=(BOX[s.shot].boxes||{})[s.focus];
      const zoomTo = s.zoom || (box? (g.phone?1.18:1.32) : 1.03);
      let fx=g.sw/2, fy=g.sh/2, bw=0, bh=0;
      if(box){fx=(box[0]+box[2]/2)*g.scale; fy=(box[1]+box[3]/2)*g.scale; bw=box[2]*g.scale; bh=box[3]*g.scale;}
      const pz=io((p-0.12)/0.62); const z=1+(zoomTo-1)*pz;
      let tx=lerp(fx,g.sw/2,pz*0.9)-z*fx, ty=lerp(fy,g.sh/2,pz*0.9)-z*fy;
      tx=clamp(tx,g.sw-z*g.sw,0); ty=clamp(ty,g.sh-z*g.sh,0);
      const zEl=node.querySelector('.zoom'); zEl.style.transform=`translate(${tx}px,${ty}px) scale(${z})`;
      const ring=node.querySelector('.ring');
      if(box){ const qr=out3((p-0.42)/0.18); ring.style.opacity=qr;
        const pad=10/z; ring.style.left=(fx-bw/2-pad)+'px'; ring.style.top=(fy-bh/2-pad)+'px'; ring.style.width=(bw+2*pad)+'px'; ring.style.height=(bh+2*pad)+'px';
        ring.style.borderWidth=(5/z)+'px'; ring.style.boxShadow=`0 0 0 9999px rgba(20,14,8,${0.32*qr}),0 0 ${30/z}px rgba(184,74,39,.55)`;
        const tap=node.querySelector('.tap'); const qt=clamp((p-0.4)/0.2); const r=(20+70*qt)/z; tap.style.opacity= qt>0&&qt<1 ? (1-qt)*.9 : 0;
        tap.style.left=(fx-r)+'px'; tap.style.top=(fy-r)+'px'; tap.style.width=2*r+'px'; tap.style.height=2*r+'px'; tap.style.borderWidth=(4/z)+'px';
      } else ring.style.opacity=0;
    }
  }
  const cur=subs.find(x=>t>=x.a&&t<x.b+0.05);
  if(cur){ if(sub.textContent!==cur.text) sub.textContent=cur.text; sub.style.opacity=1 } else sub.style.opacity=0;
}
window.render=render; window.TOTAL=TL.total;
</script></body></html>"""
for k, v in {"__W__": W, "__H__": H, "__TL__": json.dumps(tl), "__BOX__": json.dumps(boxes), "__CUT__": CUT, "__TIERS__": TIERS, "__LID__": LID, "__WORD__": WORD}.items():
    page = page.replace(k, str(v))
open(f"{V}/stage_{CUT}.html", "w", encoding="utf-8").write(page)
print("stage written", W, H, tl["total"])
