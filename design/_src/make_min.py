import math,pathlib
here=pathlib.Path(__file__).parent.parent
EMB='#ff8a3d'
def mark(kind,mode,u):
    em=mode=='ember'
    if kind=='E':
        d=('M7.4 11 L18.6 14.4 C25 18 29.8 26 32 34 C34.2 26 39 18 45.4 14.4 L56.6 11 Q59.6 10.4 58.6 13.2 L33.7 56.2 Q32 59.2 30.3 56.2 L5.4 13.2 Q4.4 10.4 7.4 11Z')
        b=f'<path d="{d}" fill="currentColor"/>'
        if em: b+=f'<circle cx="32" cy="33.2" r="2.1" fill="{EMB}"/>'
        return b
    if kind=='F':
        n=9;rings=''
        for i in range(n):
            cx=32-13+i*3.2;col=EMB if (em and i==n-1) else 'currentColor'
            rings+=f'<circle cx="{cx:.2f}" cy="32" r="25" fill="none" stroke="{col}" stroke-width="{1.9 if i<n-1 else 2.4}"/>'
        return f'<defs><clipPath id="c{u}"><circle cx="32" cy="32" r="25"/></clipPath></defs><g clip-path="url(#c{u})">{rings}</g>'
    if kind=='G':
        gap='M32 3C36 18 36 46 32 61C28 46 28 18 32 3Z'
        d=f'<defs><mask id="m{u}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64"><rect width="64" height="64" fill="#fff"/><path d="{gap}" fill="#000" stroke="#000" stroke-width="1"/></mask></defs>'
        b=f'<circle cx="32" cy="32" r="28" fill="currentColor" mask="url(#m{u})"/>'
        if em: b+=f'<path d="M32 6C34.3 19 34.3 45 32 58C29.7 45 29.7 19 32 6Z" fill="{EMB}"/>'
        return d+b
cnt=iter(range(10000))
def svg(kind,size,mode='mono'):
    u=f'u{next(cnt)}';return f'<svg class="mk" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true">{mark(kind,mode,u)}</svg>'
for k in 'EFG':
    for m in ('mono','ember'):
        (here/'assets/logo'/f'min-{k.lower()}-{m}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" style="color:#0a0a0a">{mark(k,m,"x")}</svg>')
N={'E':('Funnel','Your reverse of the triangle: two wings drawn into one point, with a single ember dot at the cusp. Many things converge to one source, which is what the system does. Minimal and a little unexpected.'),
   'F':('Compression','Nested circles pulled toward one side, like orbits bunching near a mass. The lines carry the idea; the last ring takes the ember. Needs a heavier cut for the favicon.'),
   'G':('Split horizon','A disc opened by one tapered slit, the way a horizon splits at the moment of collapse. The slit takes the ember. The simplest of the three.')}
cards=''
for k,(n,dsc) in N.items():
    cards+=f'''<section class="c"><div class="k">Concept {k}</div><h2>{n}</h2><p class="d">{dsc}</p>
<div class="big">{svg(k,132)}{svg(k,132,"ember")}</div>
<div class="tiles"><div class="tile">{svg(k,52,"ember")}</div><div class="tile light">{svg(k,52,"mono")}</div><div class="tab"><span>{svg(k,16,"mono")}</span><small>16px tab</small><span>{svg(k,32,"mono")}</span><small>32px</small></div></div>
<div class="lock">{svg(k,36,"ember")}<b>Singularity</b></div></section>'''
tpl=(here/'logo-geometric.html').read_text()
head=tpl[:tpl.index('<div class="grid">')]
head=head.replace('Singularity: geometric 1:1 marks','Singularity: minimal concepts').replace('No snakes, no spirals. Each mark sits in a square, built from circles and one cut, and is shown as a big monogram, an app tile (dark and light), a favicon, and with the name. Generated from design/_src/make_geo.py.','From your references: a funnel that converges to a point, compressed rings, a split disc. One idea each, one ember accent, shown as monogram, app tiles, favicon and with the name. Generated from design/_src/make_min.py.')
foot=tpl[tpl.index('<script>'):]
(here/'logo-minimal.html').write_text(head+f'<div class="grid">{cards}</div>\n'+foot)
print('ok')
