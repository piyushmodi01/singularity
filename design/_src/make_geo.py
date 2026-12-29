import math,pathlib
here=pathlib.Path(__file__).parent.parent
ANG=-24
def lens(L=1,R=63,w=1.9):
    return f'M{L} 32C{L+19} {32-w*1.35:.2f} {R-19} {32-w*1.35:.2f} {R} 32C{R-19} {32+w*1.35:.2f} {L+19} {32+w*1.35:.2f} {L} 32Z'
def grad(u): return f'<linearGradient id="g{u}" x1="0" y1="0" x2="64" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8F2A08"/><stop offset=".5" stop-color="#ff8a3d"/><stop offset="1" stop-color="#ffd08a"/></linearGradient>'
def mark(kind,mode,u):
    em=mode=='ember';f=f'url(#g{u})' if em else 'currentColor'
    d=f'<defs>{grad(u) if em else ""}'
    if kind=='1':
        S='M32 4A14 14 0 0 1 32 32A14 14 0 0 0 32 60'
        d+=f'<mask id="m{u}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64"><rect width="64" height="64" fill="#fff"/><path d="{S}" fill="none" stroke="#000" stroke-width="{5.2 if em else 3.6}"/></mask></defs>'
        b=f'<circle cx="32" cy="32" r="28" fill="currentColor" mask="url(#m{u})"/>'
        if em: b+=f'<path d="{S}" fill="none" stroke="{f}" stroke-width="1.9"/>'
        return d+b
    if kind=='2':
        d+=f'<mask id="m{u}" maskUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><rect x="-8" y="-8" width="80" height="80" fill="#fff"/><g transform="rotate({ANG} 32 32)"><path d="{lens()}" fill="#000" stroke="#000" stroke-width="4.6" stroke-linejoin="round"/></g></mask></defs>'
        b=f'<g mask="url(#m{u})"><circle cx="32" cy="32" r="25" fill="none" stroke="currentColor" stroke-width="6.4"/><circle cx="32" cy="32" r="14" fill="none" stroke="currentColor" stroke-width="1.3"/></g><g transform="rotate({ANG} 32 32)"><path d="{lens()}" fill="{f}"/></g>'
        return d+b
    if kind=='3':
        d+='</defs>'
        b=(f'<path d="M6 32A26 26 0 0 1 58 32Z" fill="currentColor" transform="translate(-3.2 -1.9)"/>'
           f'<path d="M6 32A26 26 0 0 0 58 32Z" fill="currentColor" transform="translate(3.2 1.9)"/>'
           f'<path d="{lens(0,64,1.3)}" fill="{f}"/>')
        return d+b
cnt=iter(range(10000))
def svg(kind,size,mode='mono',cls='mk'):
    u=f'u{next(cnt)}';return f'<svg class="{cls}" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true">{mark(kind,mode,u)}</svg>'
for k in '123':
    for m in ('mono','ember'):
        (here/'assets/logo'/f'geo-{k}-{m}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" style="color:#0a0a0a">{mark(k,m,"x")}</svg>')
N={'1':('Cut disc','A solid disc with an S-shaped cut through it: two half-circles of half the radius. The S is the negative space, the disc is the horizon. 1:1, point-symmetric, bold at 16px.'),
   '2':('Ring and disk','Heavy ring, thin inner ring, the tapered disk crossing both with a clean gap. The most literal lensed black hole, in a circle that fills the square.'),
   '3':('Sliced disc','A disc cut along its diameter and the halves slid apart in opposite directions, the disk running through the gap. Reads as a split horizon; the slide implies an S.')}
cards=''
for k,(n,dsc) in N.items():
    cards+=f'''<section class="c"><div class="k">Concept {k}</div><h2>{n}</h2><p class="d">{dsc}</p>
<div class="big">{svg(k,132)}{svg(k,132,"ember")}</div>
<div class="tiles"><div class="tile">{svg(k,64,"ember")}</div><div class="tile light">{svg(k,64,"mono")}</div><div class="tab"><span>{svg(k,16,"mono")}</span><small>16px tab</small><span>{svg(k,32,"mono")}</span><small>32px</small></div></div>
<div class="lock">{svg(k,36,"ember")}<b>Singularity</b></div></section>'''
html=f'''<!doctype html><html lang="en" data-theme="accretion" data-mode="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Singularity: geometric 1:1 marks</title>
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
.grid{{display:grid;gap:var(--space-16);grid-template-columns:repeat(auto-fit,minmax(340px,1fr))}}
.c{{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-20);padding:var(--space-24);display:flex;flex-direction:column;gap:var(--space-16)}}
.k{{font:500 11px/1 var(--font-mono);color:var(--text-muted);letter-spacing:.08em;text-transform:uppercase}}
.c h2{{font-size:var(--text-heading-2-size);letter-spacing:-.03em;margin-top:calc(var(--space-8)*-1)}}
.d{{color:var(--text-muted);font-size:13px;line-height:1.5;min-height:78px}}
.mk{{display:block;color:var(--text-primary)}}
.big{{display:flex;gap:var(--space-24);justify-content:center;padding:var(--space-24);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14);box-shadow:var(--shadow-1)}}
.tiles{{display:flex;gap:var(--space-12);align-items:center;flex-wrap:wrap}}
.tile{{width:84px;height:84px;border-radius:var(--radius-20);display:grid;place-items:center;background:#0b0b0c;border:1px solid var(--border-subtle)}}
.tile .mk{{color:#f2f0ed}}.tile.light{{background:#f4f1ec}}.tile.light .mk{{color:#0a0a0a}}
.tab{{display:flex;gap:var(--space-8);align-items:center;background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-10);padding:var(--space-8) var(--space-12)}}.tab small{{font:11px var(--font-mono);color:var(--text-muted)}}
.lock{{display:flex;align-items:center;gap:var(--space-12);justify-content:center}}.lock b{{font-size:30px;font-weight:600;letter-spacing:-.05em}}
</style></head><body>
<div class="top"><h1>Singularity: geometric 1:1 marks</h1><div class="grp" id="md"><button data-v="dark" aria-pressed="true">Dark</button><button data-v="light" aria-pressed="false">Light</button></div></div>
<p class="sub">No snakes, no spirals. Each mark sits in a square, built from circles and one cut, and is shown as a big monogram, an app tile (dark and light), a favicon, and with the name. Generated from design/_src/make_geo.py.</p>
<div class="grid">{cards}</div>
<script>document.querySelectorAll('#md button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('#md button').forEach(x=>x.setAttribute('aria-pressed',x===b));document.documentElement.dataset.mode=b.dataset.v}});</script>
</body></html>'''
(here/'logo-geometric.html').write_text(html)
print('ok')
