import math,pathlib
here=pathlib.Path(__file__).parent.parent
r=12.6;C1=(32,32-r);C2=(32,32+r);WMAX,WMIN=8.6,0.7
def centre():
    pts=[]
    n=120
    for i in range(n+1):
        th=math.radians(0-270*i/n);pts.append((C1[0]+r*math.cos(th),C1[1]+r*math.sin(th)))
    for i in range(1,n+1):
        th=math.radians(-90+270*i/n);pts.append((C2[0]+r*math.cos(th),C2[1]+r*math.sin(th)))
    return pts
def poly(p=1.7):
    c=centre();N=len(c);L=[];R=[]
    for i,(x,y) in enumerate(c):
        a=c[max(i-1,0)];b=c[min(i+1,N-1)];dx,dy=b[0]-a[0],b[1]-a[1];ln=math.hypot(dx,dy);nx,ny=-dy/ln,dx/ln
        s=i/(N-1);w=(WMIN+(WMAX-WMIN)*(1-s)**p)/2
        L.append((x+nx*w,y+ny*w));R.append((x-nx*w,y-ny*w))
    d='M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in L+R[::-1])+'Z'
    return d,c[0],WMAX/2
D,start,rad=poly()
def mark(mode,u):
    fill=f'url(#g{u})' if mode=='ember' else 'currentColor'
    df=f'<linearGradient id="g{u}" x1="44" y1="19" x2="20" y2="45" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd08a"/><stop offset=".55" stop-color="#ff8a3d"/><stop offset="1" stop-color="#C94A0C"/></linearGradient>' if mode=='ember' else ''
    return f'<defs>{df}</defs><path d="{D}" fill="{fill}"/><circle cx="{start[0]:.2f}" cy="{start[1]:.2f}" r="{rad:.2f}" fill="{fill}"/>'
cnt=iter(range(1000))
def svg(size,mode='mono'):
    return f'<svg class="mk" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true">{mark(mode,"u"+str(next(cnt)))}</svg>'
for mode in ('mono','ember'):
    (here/'assets/logo'/f'concept-d-{mode}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" style="color:#0a0a0a">{mark(mode,"x")}</svg>')
sm=''.join(f'<span>{svg(s)}</span>' for s in (16,24,32,48))
em=''.join(f'<span>{svg(s,"ember")}</span>' for s in (16,24,32,48))
html=f'''<!doctype html><html lang="en" data-theme="accretion" data-mode="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Singularity: stretched S and dust ring</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="dist/tokens.css">
<style>
*{{box-sizing:border-box;margin:0}}
body{{background:var(--bg-page);color:var(--text-primary);font:400 14px/20px var(--font-sans);padding:var(--space-32) clamp(16px,4vw,56px) var(--space-72)}}
.top{{display:flex;flex-wrap:wrap;gap:var(--space-16);align-items:center;margin-bottom:var(--space-16)}}
.top h1{{font-size:var(--text-heading-2-size);font-weight:600;letter-spacing:-.03em;margin-right:auto}}
.grp{{display:flex;gap:var(--space-4)}}
.grp button{{font:500 13px var(--font-sans);height:var(--control-sm);padding:0 var(--space-16);border-radius:var(--radius-full);border:1px solid var(--border-strong);background:transparent;color:var(--text-primary);cursor:pointer}}
.grp button[aria-pressed=true]{{background:var(--control-selected-bg);color:var(--control-selected-text);border-color:transparent}}
.sub{{color:var(--text-muted);font-size:13px;max-width:78ch;margin-bottom:var(--space-24)}}
.panel{{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-20);padding:var(--space-24);margin-bottom:var(--space-16)}}
.panel h2{{font:500 11px/1 var(--font-mono);color:var(--text-muted);letter-spacing:.08em;text-transform:uppercase;margin-bottom:var(--space-16)}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:var(--space-16);align-items:start}}
.mk{{display:block;color:var(--text-primary)}}
.big{{display:flex;gap:var(--space-20);justify-content:center;padding:var(--space-32);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14);box-shadow:var(--shadow-1)}}
.lock{{display:flex;align-items:center;gap:var(--space-12);justify-content:center;margin-top:var(--space-16)}}.lock b{{font-size:32px;font-weight:600;letter-spacing:-.045em}}
.sizes{{display:flex;gap:var(--space-16);align-items:flex-end;justify-content:center;margin-top:var(--space-16)}}.sizes i{{width:16px}}
.why{{padding-left:var(--space-20);color:var(--text-muted);font-size:13px;line-height:1.8}}.why b{{color:var(--text-primary);font-weight:600}}
canvas{{width:100%;height:auto;border-radius:var(--radius-14);display:block;background:var(--bg-card);border:1px solid var(--border-subtle)}}
</style></head><body>
<div class="top"><h1>Singularity: stretched S and dust ring</h1><div class="grp" id="md"><button data-v="dark" aria-pressed="true">Dark</button><button data-v="light" aria-pressed="false">Light</button></div></div>
<p class="sub">Two ideas from your reference. The logo takes the spaghettification idea: an S that starts as a heavy bulb and stretches to a hairline. The grainy ring becomes the graphic language, because grain cannot be a logo but is a beautiful texture.</p>
<div class="cols">
<section class="panel"><h2>Logo: stretched S</h2><div class="big">{svg(150)}{svg(150,"ember")}</div><div class="lock">{svg(40,"ember")}<b>Singularity</b></div><div class="sizes">{sm}<i></i>{em}</div>
<ul class="why" style="margin-top:var(--space-16)"><li><b>Spaghettification.</b> Matter falling in is stretched into a thread. The stroke starts as a round bulb and thins to a hairline.</li><li><b>One continuous stroke.</b> It is the same gesture as the portfolio mark, a single line with a thought behind it.</li><li><b>Balanced.</b> Two equal bowls on one axis, point-symmetric; only the weight changes.</li></ul></section>
<section class="panel"><h2>Graphic language: dust ring</h2><canvas id="dust" width="840" height="1000"></canvas>
<ul class="why" style="margin-top:var(--space-16)"><li><b>Texture, not logo.</b> Grain suits empty states, section art and the hero. It cannot shrink to a favicon.</li><li><b>Generated.</b> Dots are sampled from a ring density, so it can be recoloured per theme and reproduced exactly.</li></ul></section>
</div>
<script>
const root=document.documentElement,cv=document.getElementById('dust'),cx=cv.getContext('2d');
function g(){{let u=0,v=0;while(!u)u=Math.random();while(!v)v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)}}
let seed=[];const N=42000;for(let i=0;i<N;i++){{const t=Math.random()*Math.PI*2,r=205+g()*58,top=.5-.5*Math.sin(t),keep=.22+.78*Math.pow(1-top*.0+ (1-top),1)*0.0+ (1-top)*.78;seed.push([t,r,Math.random()<keep])}}
function draw(){{const dark=root.dataset.mode==='dark',cs=getComputedStyle(root);cx.fillStyle=cs.getPropertyValue('--bg-card').trim();cx.fillRect(0,0,cv.width,cv.height);cx.fillStyle=dark?'#f2f0ed':'#181512';
 for(const [t,r,k] of seed){{if(!k)continue;const x=420+Math.cos(t)*r,y=470+Math.sin(t)*r*1.02;cx.globalAlpha=.55+Math.random()*.45;cx.fillRect(x,y,1.5,1.5)}}cx.globalAlpha=1}}
draw();
document.querySelectorAll('#md button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('#md button').forEach(x=>x.setAttribute('aria-pressed',x===b));root.dataset.mode=b.dataset.v;draw()}});
</script></body></html>'''
(here/'logo-stretch.html').write_text(html)
print('ok')
