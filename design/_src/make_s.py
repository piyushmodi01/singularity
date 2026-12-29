import math,pathlib
here=pathlib.Path(__file__).parent.parent
EMB='#ff8a3d'
def lens(L,R,w,ang_y=32):
    return f'M{L} {ang_y}C{L+(R-L)*.3:.2f} {ang_y-w*1.35:.2f} {R-(R-L)*.3:.2f} {ang_y-w*1.35:.2f} {R} {ang_y}C{R-(R-L)*.3:.2f} {ang_y+w*1.35:.2f} {L+(R-L)*.3:.2f} {ang_y+w*1.35:.2f} {L} {ang_y}Z'
def grad(u): return f'<linearGradient id="g{u}" x1="0" y1="0" x2="64" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8F2A08"/><stop offset=".5" stop-color="{EMB}"/><stop offset="1" stop-color="#ffd08a"/></linearGradient>'
def mark(kind,mode,u):
    em=mode=='ember';f=f'url(#g{u})' if em else 'currentColor'
    gd=grad(u) if em else ''
    if kind=='4':
        ANG=-26;sl=lens(3,61,1.7)
        d=(f'<defs>{gd}<mask id="m{u}" maskUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><rect x="-8" y="-8" width="80" height="80" fill="#fff"/>'
           f'<circle cx="37" cy="23" r="20" fill="#000"/><circle cx="27" cy="41" r="20" fill="#000"/>'
           f'<g transform="rotate({ANG} 32 32)"><path d="{sl}" fill="#000" stroke="#000" stroke-width="4.4" stroke-linejoin="round"/></g></mask></defs>')
        return d+f'<circle cx="32" cy="32" r="28" fill="currentColor" mask="url(#m{u})"/><g transform="rotate({ANG} 32 32)"><path d="{sl}" fill="{f}"/></g>'
    if kind=='1':
        r=9;w=5.8;sl=lens(0,64,1.5)
        d=(f'<defs>{gd}<mask id="m{u}" maskUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><rect x="-8" y="-8" width="80" height="80" fill="#fff"/>'
           f'<g transform="rotate(-8 32 32)"><path d="{sl}" fill="#000" stroke="#000" stroke-width="4.2" stroke-linejoin="round"/></g></mask></defs>')
        body=(f'<g mask="url(#m{u})"><circle cx="32" cy="32" r="27" fill="none" stroke="currentColor" stroke-width="2.6"/>'
              f'<path d="M{32+r} {32-r}A{r} {r} 0 1 0 32 32" fill="none" stroke="currentColor" stroke-width="{w}"/>'
              f'<path d="M32 32A{r} {r} 0 1 1 {32-r} {32+r}" fill="none" stroke="currentColor" stroke-width="{w}"/></g>')
        return d+body+f'<g transform="rotate(-8 32 32)"><path d="{sl}" fill="{f}"/></g>'
cnt=iter(range(10000))
def svg(kind,size,mode='mono'):
    u=f'u{next(cnt)}';return f'<svg class="mk" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true">{mark(kind,mode,u)}</svg>'
for k in '41':
    for m in ('mono','ember'):
        (here/'assets/logo'/f's-{k}-{m}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" style="color:#0a0a0a">{mark(k,m,"x")}</svg>')
N={'4':('Crescent S','Two opposed crescents cut from one disc, joined by the disk line. Compact and bold: the favicon and avatar mark.'),
   '1':('S in the horizon','A thin horizon ring around an S built from two exact half-bowls, the disk crossing the lot. Richer: the emblem for the hero and docs.')}
cards=''
for k,(n,dsc) in N.items():
    cards+=f'''<section class="c"><div class="k">Concept {k}</div><h2>{n}</h2><p class="d">{dsc}</p>
<div class="big">{svg(k,150)}{svg(k,150,"ember")}</div>
<div class="tiles"><div class="tile">{svg(k,54,"ember")}</div><div class="tile light">{svg(k,54,"mono")}</div><div class="tab"><span>{svg(k,16,"mono")}</span><small>16px tab</small><span>{svg(k,32,"mono")}</span><small>32px</small></div></div>
<div class="stackl">{svg(k,72,"ember")}<span>SINGULARITY</span></div>
<div class="lock">{svg(k,36,"ember")}<b>Singularity</b></div></section>'''
tpl=(here/'logo-geometric.html').read_text()
head=tpl[:tpl.index('<div class="grid">')]
head=head.replace('Singularity: geometric 1:1 marks','Singularity: crescent S and S in the horizon').replace('No snakes, no spirals. Each mark sits in a square, built from circles and one cut, and is shown as a big monogram, an app tile (dark and light), a favicon, and with the name. Generated from design/_src/make_geo.py.','Flat redraws of references 4 and 1, with one ember disk. Shown as monogram, app tiles, favicon, stacked lockup with wide-tracked capitals (borrowed from your references) and a horizontal lockup. Generated from design/_src/make_s.py.')
head=head.replace('</style>','.stackl{display:flex;flex-direction:column;align-items:center;gap:var(--space-12);padding:var(--space-20);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14)}.stackl span{font:500 12px var(--font-sans);letter-spacing:.42em;padding-left:.42em}\n</style>')
foot=tpl[tpl.index('<script>'):]
(here/'logo-s.html').write_text(head+f'<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(420px,1fr))">{cards}</div>\n'+foot)
print('ok')
