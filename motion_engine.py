"""
Motion engine: turns the stage-by-stage reel templates (morning / post-market / quiz) into real animated video.

Every frame is drawn at an exact time by JavaScript (deterministic), screenshotted by Playwright and piped into
ffmpeg. Things that appear in a stage fly in (style changes every day), numbers count up, the bull slowly zooms,
a light sweep glides over the header, particles float in the background, the quiz gets a live countdown and a
confetti burst on the answer. All three reels share one safe-zone frame so nothing is hidden by Instagram's UI.
Daily variety: variant = day-of-year % 4 changes the entry animation, particles, glow colours and music key.
"""
import json
import os
import subprocess

from jinja2 import Template

import render_engine as R

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30

VARIANTS = [
    {"name": "classic", "style": 0, "particles": 0, "g1": "rgba(25,224,106,.22)", "g2": "rgba(255,194,26,.16)", "g3": "rgba(255,194,26,.10)", "key": 0},
    {"name": "ocean",   "style": 1, "particles": 1, "g1": "rgba(0,190,255,.22)",  "g2": "rgba(255,194,26,.16)", "g3": "rgba(0,120,255,.12)",  "key": 2},
    {"name": "sunrise", "style": 2, "particles": 2, "g1": "rgba(255,140,0,.22)",  "g2": "rgba(255,194,26,.20)", "g3": "rgba(150,90,255,.14)", "key": -3},
    {"name": "ember",   "style": 3, "particles": 3, "g1": "rgba(255,70,70,.20)",  "g2": "rgba(255,194,26,.16)", "g3": "rgba(255,140,0,.12)",  "key": 5},
]

CSS = """
html, body { width:1080px; height:1920px; overflow:hidden; }
.page { transform-origin: 0 0; transform: translate(76px, 76px) scale(.86); }
.footer { display:none !important; }
body::before { background:
   radial-gradient(760px 480px at 0% 100%, @@g1@@, transparent 65%),
   radial-gradient(760px 480px at 100% 100%, @@g2@@, transparent 65%),
   radial-gradient(900px 340px at 50% 0%, @@g3@@, transparent 70%), #04060a !important; }
#fxbg { position:absolute; left:0; top:0; z-index:0; pointer-events:none; }
#fxtop { position:absolute; left:0; top:0; z-index:60; pointer-events:none; }
#prog { position:absolute; left:0; top:0; height:7px; width:0; z-index:70; background:linear-gradient(90deg,#FFC21A,#19E06A); box-shadow:0 0 14px #FFC21A; }
.card { overflow:hidden; }
.shine { position:absolute; top:0; bottom:0; width:170px; z-index:2; pointer-events:none;
   background:linear-gradient(100deg, transparent, rgba(255,255,255,.075), transparent); }
.hero .sweep { position:absolute; top:0; bottom:0; width:240px; z-index:3; pointer-events:none;
   background:linear-gradient(100deg, transparent, rgba(255,235,170,.20), transparent); }
"""

JS = r"""
(function(){
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const easeOut=x=>1-Math.pow(1-clamp(x),3);
const outBack=x=>{x=clamp(x);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const rnd=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
function key(el){const p=[];while(el&&el!==document.body){const par=el.parentElement;p.push(el.tagName+Array.prototype.indexOf.call(par.children,el));el=par;}return p.join('/')}
window.snap=function(){const m={};document.querySelectorAll('.page *').forEach(e=>{m[key(e)]=e.classList.contains('hid')});return m};
let CFG,NEW=[],CH=[],SHINES=[],COUNT=[],bull,sweep,bg,top,ctxb,ctxt,waitH3,waitEl,rightEl;
window.setup=function(cfg){
  CFG=cfg; const prev=cfg.prev||{};
  bg=document.getElementById('fxbg'); ctxb=bg.getContext('2d'); top=document.getElementById('fxtop'); ctxt=top.getContext('2d');
  bull=document.querySelector('.hero .bull');
  const hero=document.querySelector('.hero'); if(hero){sweep=document.createElement('div');sweep.className='sweep';hero.appendChild(sweep);}
  waitEl=document.querySelector('.wait'); waitH3=waitEl?waitEl.querySelector('h3'):null;
  rightEl=document.querySelector('.opt.right');
  const sel='.card,.row,.opt,.qbox,.reveal,.wait,.cta,.take,.stat,.ribbon,.sticker,.tagline,.title-wrap,.qtitle,.banner,.fiidii,.cue,.hero .chart,.content>*,.wrap>*';
  const set=new Set();
  document.querySelectorAll('.page *').forEach(e=>{
    if(e.classList.contains('hid')||e.closest('.topbar')) return;
    if(!e.matches(sel)) return;
    const k=key(e); if(!(k in prev)||prev[k]===true) set.add(e);
  });
  (cfg.force||[]).concat(cfg.intro||[]).forEach(s=>document.querySelectorAll(s).forEach(e=>set.add(e)));
  NEW=[...set].filter(e=>{let p=e.parentElement;while(p){if(set.has(p))return false;p=p.parentElement}return true});
  NEW.forEach((e,i)=>{e._d=Math.min(i*0.14,1.0);});
  COUNT=[];
  NEW.forEach(root=>{
    [root,...root.querySelectorAll('*')].forEach(e=>{
      if(e.children.length) return; const tx=e.textContent.trim();
      const m=tx.match(/^(\D*?)(\d[\d,]*(?:\.\d+)?)(\D*)$/); if(!m||tx.length>22) return;
      const num=parseFloat(m[2].replace(/,/g,'')); if(!(num>0)) return;
      COUNT.push({e,pre:m[1],suf:m[3],num,dec:(m[2].split('.')[1]||'').length,comma:m[2].includes(','),d:root._d,orig:e.textContent});
    });
  });
  // ---- inner animation of every card: children pop in one by one, bars grow, lines draw, marker slides
  CH=[];
  NEW.forEach(root=>{
    let i=0;
    root.querySelectorAll('.tile,.chip,.srow,.news,.ht,.gb,.tl2,.mood,.tip,.pill,.rl,.bl,.gl,.cue,.stat,.li,.lv>div,.plan>div,.fiidii>div').forEach(e=>{
      CH.push({e,t:'pop',d:root._d+.3+i*.1}); i++;});
    let j=0;
    root.querySelectorAll('.bar i').forEach(e=>{e.style.transformOrigin='0 50%';CH.push({e,t:'grow',d:root._d+.5+j*.12});j++;});
    j=0;
    root.querySelectorAll('.spark polyline').forEach(e=>{e.setAttribute('pathLength','1');CH.push({e,t:'draw',d:root._d+.45+j*.15});j++;});
    root.querySelectorAll('.ba').forEach(e=>{CH.push({e,t:'width',w:parseFloat(e.style.width)||0,d:root._d+.5});});
    root.querySelectorAll('.rmark,.rlab').forEach(e=>{CH.push({e,t:'left',w:parseFloat(e.style.left)||0,d:root._d+.5});});
  });
  SHINES=[];
  document.querySelectorAll('.card').forEach((c,k)=>{ if(c.classList.contains('hid')) return;
    const d=document.createElement('div'); d.className='shine'; c.appendChild(d); SHINES.push({d,k}); });
};
function fmt(v,dec,comma){let s=v.toFixed(dec); if(comma){const [a,b]=s.split('.');s=a.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(b?'.'+b:'');} return s;}
function drawBg(g){
  ctxb.clearRect(0,0,1080,1920); const ty=CFG.v.particles;
  for(let i=0;i<46;i++){
    const sp=40+rnd(i)*90, x=(rnd(i+9)*1080+Math.sin(g*.6+i)*30+1080)%1080;
    const y=1920-((g*sp+rnd(i+3)*2400)%2100)+100, r=1.5+rnd(i+5)*4.5, a=.18+.32*rnd(i+7)*(.6+.4*Math.sin(g*2+i));
    if(ty===0){const gr=ctxb.createRadialGradient(x,y,0,x,y,r*4);gr.addColorStop(0,`rgba(255,200,60,${a})`);gr.addColorStop(1,'rgba(255,200,60,0)');ctxb.fillStyle=gr;ctxb.beginPath();ctxb.arc(x,y,r*4,0,7);ctxb.fill();}
    else if(ty===1){const up=rnd(i+2)>.45;ctxb.fillStyle=(up?'rgba(25,224,106,':'rgba(255,65,65,')+(a*.9)+')';const h=18+rnd(i+4)*50;ctxb.fillRect(x,y,7,h);ctxb.fillRect(x+3,y-8,1.5,h+16);}
    else if(ty===2){ctxb.strokeStyle=`rgba(255,200,80,${a*.8})`;ctxb.lineWidth=2+rnd(i)*2;ctxb.beginPath();ctxb.moveTo(x,y);ctxb.lineTo(x+60,y-120);ctxb.stroke();}
    else {const gr=ctxb.createRadialGradient(x,y,0,x,y,r*14);gr.addColorStop(0,`rgba(255,160,60,${a*.55})`);gr.addColorStop(1,'rgba(255,160,60,0)');ctxb.fillStyle=gr;ctxb.beginPath();ctxb.arc(x,y,r*14,0,7);ctxb.fill();}
  }
}
function drawConfetti(t){
  ctxt.clearRect(0,0,1080,1920); if(!CFG.confetti||t<.15||t>4.2) return;
  const cols=['#FFC21A','#19E06A','#ffffff','#FF9A00','#4dd2ff'];
  let ox=540,oy=900; if(rightEl){const b=rightEl.getBoundingClientRect();ox=b.left+b.width/2;oy=b.top+b.height/2;}
  const tt=t-.15;
  for(let i=0;i<110;i++){
    const ang=-Math.PI/2+(rnd(i)-.5)*2.6, v=500+rnd(i+1)*700, x=ox+Math.cos(ang)*v*tt+(rnd(i+3)-.5)*60, y=oy+Math.sin(ang)*v*tt+900*tt*tt;
    ctxt.save(); ctxt.translate(x,y); ctxt.rotate(tt*(4+rnd(i+5)*8)+i); ctxt.globalAlpha=Math.max(0,1-tt/4);
    ctxt.fillStyle=cols[i%5]; ctxt.fillRect(-8,-4,16,8); ctxt.restore();
  }
}
window.renderAt=function(t,g,G){
  document.getElementById('prog').style.width=(1080*clamp(g/G))+'px';
  drawBg(g); drawConfetti(t);
  if(bull){const k=g/G; bull.style.transformOrigin='30% 70%'; bull.style.transform=`scale(${1+.12*k}) translate(${-k*14}px,${-k*10}px)`;}
  if(sweep){sweep.style.left=(((g*230)%1700)-420)+'px';}
  document.querySelectorAll('.needle').forEach(nd=>{const rot=parseFloat(nd.dataset.rot||0),card=nd.closest('.card');
    let ang=rot; if(card&&NEW.includes(card)){const p=(t-card._d-.45)/1.3; ang=p<=0?-90:-90+(rot+90)*outBack(p)+ (p<1?0:Math.sin(t*2)*1.2);} else {ang=rot+Math.sin(g*2)*1.2;}
    nd.setAttribute('transform','rotate('+ang+' 150 150)');});
  document.querySelectorAll('.ribbon').forEach(r=>{r.style.filter=`brightness(${1.03+.12*Math.sin(g*3)})`;});
  const st=CFG.v.style;
  NEW.forEach(e=>{
    const p=clamp((t-e._d)/.65), o=outBack(p), eo=easeOut(p);
    if(p>=1){e.style.opacity='';e.style.translate='';e.style.scale='';e.style.rotate='';e.style.filter='';return;}
    e.style.opacity=clamp(p*2.6);
    e.style.filter=`brightness(${1+1.1*Math.pow(1-p,2)})`;
    if(st===0){e.style.translate=`0 ${(1-eo)*90}px`;e.style.scale=`${.95+.05*o}`;}
    else if(st===1){e.style.translate=`${(1-eo)*-160}px 0`;e.style.scale=`1`;}
    else if(st===2){e.style.translate='0 0';e.style.scale=`${.55+.45*o}`;}
    else {e.style.translate='0 0';e.style.rotate=`1 0 0 ${(1-eo)*75}deg`;e.style.scale='1';}
  });
  COUNT.forEach(c=>{const p=easeOut((t-c.d-.1)/1.1); c.e.textContent=p>=1?c.orig:c.pre+fmt(c.num*p,c.dec,c.comma)+c.suf;});
  CH.forEach(c=>{
    const dur=c.t==='pop'?.55:c.t==='draw'?1.3:c.t==='width'?1.0:c.t==='left'?1.5:.95;
    const p=clamp((t-c.d)/dur), e=c.e;
    if(c.t==='pop'){
      if(p>=1){e.style.opacity='';e.style.translate='';e.style.scale='';return;}
      const o=outBack(p); e.style.opacity=clamp(p*3); e.style.translate=`0 ${(1-easeOut(p))*28}px`; e.style.scale=`${.88+.12*o}`;
    } else if(c.t==='grow'){ e.style.scale=p>=1?'':`${easeOut(p)} 1`; }
    else if(c.t==='draw'){ e.style.strokeDasharray='1'; e.style.strokeDashoffset=p>=1?'0':String(1-easeOut(p)); }
    else if(c.t==='width'){ e.style.width=(p>=1?c.w:c.w*easeOut(p))+'%'; }
    else if(c.t==='left'){ e.style.left=(p>=1?c.w:c.w*easeOut(p))+'%'; }
  });
  SHINES.forEach(s=>{ s.d.style.left=((((g*300)+s.k*420)%2000)-300)+'px'; });
  document.querySelectorAll('.cta').forEach(e=>{ e.style.scale=String(1+.018*Math.sin(g*4)); e.style.filter=`brightness(${1.04+.12*Math.sin(g*5)})`; });
  document.querySelectorAll('.mood b,.pill').forEach(e=>{ e.style.filter=`brightness(${1.05+.18*Math.sin(g*4)})`; });
  if(CFG.countdown&&waitH3){
    if(t>2.4){const n=Math.max(1,Math.ceil(5-(t-2.4))); waitH3.textContent='⏳ ANSWER IN '+n+' ...'; waitEl.style.scale=`${1+.025*Math.sin(t*8)}`;}
  }
  if(rightEl&&CFG.confetti){rightEl.style.scale=`${1+.018*Math.sin(t*7)}`;}
};
})();
"""


def variant_for(day_ordinal):
    return VARIANTS[day_ordinal % len(VARIANTS)]


def render_animated(template_file, base_vars, stages, secs, out_video, thumb_png, thumb_stage, variant, special=None):
    """stages: [extra_vars per stage]; secs: seconds per stage; special: {stage_index: {force, intro, confetti, countdown}}"""
    from playwright.sync_api import sync_playwright
    import narrated_reel

    special = special or {}
    total = float(sum(secs))
    with open(os.path.join(HERE, template_file), encoding="utf-8") as f:
        tpl = Template(f.read())
    css = CSS
    for k in ('g1', 'g2', 'g3'):
        css = css.replace('@@' + k + '@@', variant[k])
    html = lambda extra: tpl.render(css=R._css(), hero_b64=R.get_hero_b64(), **base_vars, **extra)

    os.makedirs(os.path.dirname(os.path.abspath(out_video)), exist_ok=True)
    music = os.path.join(os.path.dirname(os.path.abspath(out_video)), "_music_soft.wav")
    narrated_reel.soft_music(music, total + 1, transpose=variant["key"])

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
           "-i", music, "-map", "0:v", "-map", "1:a",
           "-af", f"aecho=0.8:0.6:380|620:0.28|0.18,lowpass=f=5200,volume=1.0,afade=t=out:st={total-1.5}:d=1.5",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", out_video]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def load(page, h):
        page.set_content(h)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        page.add_style_tag(content=css)
        page.evaluate("""() => { for (const [id, z] of [['fxbg',0],['fxtop',60]]) { const c=document.createElement('canvas');
            c.id=id; c.width=1080; c.height=1920; document.body.appendChild(c); }
            const p=document.createElement('div'); p.id='prog'; document.body.appendChild(p); }""")
        page.add_script_tag(content=JS)

    g0 = 0.0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            # snapshot of "nothing revealed yet" (stage 0) so stage 1 knows what is new
            load(page, html({**stages[0], "stage": 0, "reveal": False}))
            prev = page.evaluate("() => window.snap()")
            for k, (extra, sec) in enumerate(zip(stages, secs)):
                load(page, html(extra))
                sp = special.get(k, {})
                cfg = {"prev": prev, "v": variant, "force": sp.get("force", []), "intro": sp.get("intro", []),
                       "confetti": sp.get("confetti", False), "countdown": sp.get("countdown", False)}
                prev = page.evaluate("() => window.snap()")
                page.evaluate("c => window.setup(c)", cfg)
                n = int(sec * FPS)
                for i in range(n):
                    t = i / FPS
                    page.evaluate("a => window.renderAt(a[0], a[1], a[2])", [t, g0 + t, total])
                    ff.stdin.write(page.screenshot(type="jpeg", quality=88))
                if k == thumb_stage:
                    page.evaluate("a => window.renderAt(a[0], a[1], a[2])", [sec + 5, g0 + sec, total])
                    page.screenshot(path=thumb_png)
                g0 += sec
        finally:
            browser.close()
    ff.stdin.close()
    err = ff.stderr.read().decode(errors="ignore")
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed: " + err[-800:])
    print("Animated reel compiled:", out_video)
    return out_video
