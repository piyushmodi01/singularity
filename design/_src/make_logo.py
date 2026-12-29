import math,pathlib
here=pathlib.Path(__file__).parent.parent
ANG=-24
def lens(w=1.9):
    return f'M1 32C20 {32-w*1.35:.2f} 44 {32-w*1.35:.2f} 63 32C44 {32+w*1.35:.2f} 20 {32+w*1.35:.2f} 1 32Z'
def defs_for(u,ember):
    d=''
    if ember: d=f'<linearGradient id="sg{u}" x1="1" y1="32" x2="63" y2="32" gradientUnits="userSpaceOnUse" gradientTransform="rotate({ANG} 32 32)"><stop offset="0" stop-color="#8F2A08"/><stop offset=".5" stop-color="#ff8a3d"/><stop offset="1" stop-color="#ffd08a"/></linearGradient>'
    return d
def mask(u,cut):
    return f'<mask id="mk{u}" maskUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><rect x="-8" y="-8" width="80" height="80" fill="#fff"/><g transform="rotate({ANG} 32 32)"><path d="{lens()}" fill="#000" stroke="#000" stroke-width="{cut}" stroke-linejoin="round"/></g></mask>'
def shape(kind,mode,u):
    ember=mode=='ember'
    sf=f'url(#sg{u})' if ember else 'currentColor'
    slash=f'<g transform="rotate({ANG} 32 32)"><path class="sl" d="{lens()}" fill="{sf}"/></g>'
    if kind=='A':
        body=f'<g mask="url(#mk{u})"><circle cx="32" cy="32" r="22" fill="none" stroke="currentColor" stroke-width="6.4"/><circle cx="32" cy="32" r="12.6" fill="none" stroke="currentColor" stroke-width="1.3"/></g>'+slash
        cut=4.6
    if kind=='B':
        r=12.6
        body=(f'<g mask="url(#mk{u})"><path d="M{32+r:.2f} {32-r:.2f}A{r} {r} 0 1 0 32 32" fill="none" stroke="currentColor" stroke-width="6.4"/>'
              f'<path d="M32 32A{r} {r} 0 1 1 {32-r:.2f} {32+r:.2f}" fill="none" stroke="currentColor" stroke-width="6.4"/></g>')+slash
        cut=4.6
    if kind=='C':
        body=(f'<g mask="url(#mk{u})"><circle cx="32" cy="32" r="15.5" fill="currentColor"/>'
              f'<path fill="currentColor" fill-rule="evenodd" d="M32 7.5a24.5 24.5 0 1 0 .001 0ZM27 12a22 22 0 1 0 .001 0Z"/></g>')+slash
        cut=4.2
    return mask(u,cut)+body
cnt=iter(range(1000))
def svg(kind,size,mode='mono'):
    u=f'u{next(cnt)}'
    return f'<svg class="mk" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true"><defs>{defs_for(u,mode=="ember")}</defs>{shape(kind,mode,u)}</svg>'
for kind in 'ABC':
    for mode in ('mono','ember'):
        u='x'
        (here/'assets/logo'/f'concept-{kind.lower()}-{mode}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" style="color:#0a0a0a"><defs>{defs_for(u,mode=="ember")}</defs>{shape(kind,mode,u)}</svg>')
for old in ('singularity-mark.svg','singularity-mark-ember.svg','singularity-mark-mono.svg'):
    p=here/'assets/logo'/old
    if p.exists(): p.unlink()
names={'A':('Ring and disk','A thick ring, a thin inner ring, and the disk crossing both with a clean gap. Concentric and symmetric; the most literal lensed black hole.'),
 'B':('Stacked S','Two equal half-bowls on one axis, point-symmetric, with the disk through the junction. The S is exact geometry; the disk is what makes it a black hole.'),
 'C':('Eclipse','A solid core and a crescent of light, the disk cutting across. The simplest: a shape you could draw from memory.')}
cards=''
for k,(n,d) in names.items():
    sm=''.join(f'<span>{svg(k,s)}</span>' for s in (16,24,32,48))
    em=''.join(f'<span>{svg(k,s,"ember")}</span>' for s in (16,24,32,48))
    cards+=f'''<section class="c"><div class="k">Concept {k}</div><h2>{n}</h2><p class="d">{d}</p>
<div class="big">{svg(k,150)}{svg(k,150,"ember")}</div>
<div class="lock">{svg(k,40,"ember")}<b>Singularity</b></div>
<div class="sizes">{sm}<i></i>{em}</div></section>'''
html=f'''<!doctype html><html lang="en" data-theme="accretion" data-mode="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Singularity: logo, geometric concepts</title>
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
.sub{{color:var(--text-muted);font-size:13px;max-width:74ch;margin-bottom:var(--space-24)}}
.grid{{display:grid;gap:var(--space-16);grid-template-columns:repeat(auto-fit,minmax(340px,1fr))}}
.c{{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-20);padding:var(--space-24);display:flex;flex-direction:column;gap:var(--space-16)}}
.k{{font:500 11px/1 var(--font-mono);color:var(--text-muted);letter-spacing:.08em;text-transform:uppercase}}
.c h2{{font-size:var(--text-heading-2-size);letter-spacing:-.03em;margin-top:calc(var(--space-8)*-1)}}
.d{{color:var(--text-muted);font-size:13px;line-height:1.5;min-height:58px}}
.mk{{display:block;color:var(--text-primary)}}
.big{{display:flex;gap:var(--space-20);justify-content:center;padding:var(--space-24);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14);box-shadow:var(--shadow-1)}}
.lock{{display:flex;align-items:center;gap:var(--space-12);justify-content:center}}.lock b{{font-size:30px;font-weight:600;letter-spacing:-.045em}}
.sizes{{display:flex;gap:var(--space-16);align-items:flex-end;justify-content:center}}.sizes i{{width:16px}}
</style></head><body>
<div class="top"><h1>Singularity: geometric logo concepts</h1><div class="grp" id="md"><button data-v="dark" aria-pressed="true">Dark</button><button data-v="light" aria-pressed="false">Light</button></div></div>
<p class="sub">Balanced, flat, built from circles and one tapered line. Each shows mono and with the ember disk. Generated from design/_src/make_logo.py.</p>
<div class="grid">{cards}</div>
<script>document.querySelectorAll('#md button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('#md button').forEach(x=>x.setAttribute('aria-pressed',x===b));document.documentElement.dataset.mode=b.dataset.v}});</script>
</body></html>'''
(here/'logo.html').write_text(html)
print('ok')
