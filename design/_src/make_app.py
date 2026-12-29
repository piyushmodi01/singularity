import os
import json,pathlib,re,sys,html
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from docs_lib import *
from docs_lib import _specs
S=_specs()
# ---- gather fragments
frags={}
for f in sorted((PAGES/'frag').glob('*.json')):
    if f.name.startswith('_'):continue
    d=json.load(open(f));frags[d['route']]=d
ORDER=['introduction']+['foundations/'+k for k,_ in FOUND]+['components']+['components/'+k for k in S]+['standards/'+k for k,_ in STD]+['build-with-ai','what-changed']
routes=[r for r in ORDER if r in frags]
missing=[r for r in ORDER if r not in frags]
IDS=lambda b:set(re.findall(r'\bid="([^"]+)"',b))
def rw(body,route):
    ids=IDS(body)
    def sub(m):
        h=m.group(1)
        if h.startswith('#/'):return m.group(0)
        if h.startswith('#'):
            i=h[1:]
            return f'href="#/{route}/{i}"' if i in ids else m.group(0)
        if h.startswith(('components/','standards/')):return f'href="#/{h}"'
        h2=h.replace('../','').replace('ds/','')
        m2=re.match(r'standards-([a-z]+)\.html(?:#([\w-]+))?$',h2)
        if m2:return f'href="#/standards/{m2.group(1)}"'
        m2=re.match(r'([a-z]+)\.html(?:#([\w-]+))?$',h2)
        if m2:
            n,sec=m2.group(1),m2.group(2)
            if n=='foundations':return 'href="#/foundations/type"'
            if n=='agents':return 'href="#/build-with-ai"'
            if n=='components':return 'href="#/components"'
            if n=='standards':return 'href="#/standards/forms"'
            if n=='tokens':return 'href="#/foundations/colour"'
            if n=='logo':return 'href="#/foundations/logo"'
            if n=='index':return 'href="#/"'
            if n in S:return f'href="#/components/{n}"'
        return m.group(0)
    return re.sub(r'<a\b[^>]*>',lambda t:re.sub(r'href="([^"]*)"',sub,t.group(0)),body)
templates='';scripts='';styles=[]
for r in routes:
    d=frags[r];body=rw(d['body'],r)
    sid=r.replace('/','__')
    templates+=f'<template id="p-{sid}" data-title="{html.escape(d["title"])}">{body}</template>\n'
    for m in re.findall(r'<script>(.*?)</script>',d['scripts'],re.S):scripts+=f'<script type="text/x-page" data-route="{r}">{m}</script>\n'
    for m in re.findall(r'<style>(.*?)</style>',d['head'],re.S):
        if m not in styles:styles.append(m)
# ---- pieces
SUN='<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5v1.6M8 12.9v1.6M1.5 8h1.6M12.9 8h1.6M3.4 3.4l1.1 1.1M11.5 11.5l1.1 1.1M3.4 12.6l1.1-1.1M11.5 4.5l1.1-1.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
MOON='<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M13.5 9.6A5.8 5.8 0 0 1 6.4 2.5a5.8 5.8 0 1 0 7.1 7.1z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>'
def item(v,lbl,inner,chk):return f'<button type="button" class="sg-segmented__item" role="radio" aria-checked="{chk}" data-value="{v}" aria-label="{lbl}">{inner}</button>'
THEMES=[('accretion','Accretion'),('blue','Blue'),('aurora','Aurora')]
CHEV='<svg class="sg-icon menu__chev" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 6.5l4 4 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
opts=''.join(f'<li role="option" class="menu__opt" id="th-{v}" data-value="{v}" aria-selected="{"true" if v=="accretion" else "false"}"><i class="sw sw--{v}"></i>{n}</li>' for v,n in THEMES)
tools=(f'<div class="app-tools"><div class="menu" id="thMenu"><button type="button" class="menu__btn" aria-haspopup="listbox" aria-expanded="false" aria-controls="thList" aria-label="Theme"><span class="menu__k">Theme</span><i class="sw sw--accretion" data-cur></i><span class="menu__v">Accretion</span>{CHEV}</button><ul class="menu__list" id="thList" role="listbox" aria-label="Theme" tabindex="-1" hidden>{opts}</ul></div>'
 '<div class="sg-segmented sg-segmented--sm" id="mdSw" aria-label="Mode">'+item('dark','Dark mode',MOON,'true')+item('light','Light mode',SUN,'false')+'</div></div>')
PLAY='<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path class="i-pause" d="M5.5 3.5v9M10.5 3.5v9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><path class="i-play" d="M5 3.5l7 4.5-7 4.5z" fill="currentColor"/></svg>'
boot='<div id="boot" role="status" aria-label="Loading Singularity"><svg viewBox="0 0 64 64" aria-hidden="true"><line class="b-line" x1="2" y1="32" x2="62" y2="32"/><circle class="b-ring" cx="32" cy="32" r="16" pathLength="101"/></svg><span class="b-word">SINGULARITY</span><button type="button" class="b-skip" data-skip>Skip</button></div>'
_here=os.path.dirname(os.path.abspath(__file__))
_rd=lambda n:open(os.path.join(_here,n)).read().strip()
CRAFT=('<svg class="hero__craft" viewBox="0 0 1920 1080" aria-hidden="true" focusable="false"><path id="craftPath" fill="none" d="'+_rd('endurance_orbit.txt')+'"/>'
 '<g id="craft" visibility="hidden"><path fill-rule="evenodd" d="'+_rd('endurance_path.txt')+'"/></g></svg>')
home=f'''<section class="hero" id="hero" data-theme="accretion" data-mode="dark" aria-labelledby="h1">
<a class="hero__brand" href="#/">{MARK}<span>Singularity</span></a>
<div class="hero__media" aria-hidden="true"><img class="hero__still" src="assets/hero/hero-nasa.jpg" alt=""><video muted loop playsinline autoplay preload="auto" src="assets/hero/hero-nasa.mp4"></video>{CRAFT}</div>
<div class="hero__scrim" aria-hidden="true"></div>
<div class="hero__copy"><h1 id="h1">Singularity design system</h1><p>Tokens, {len(S)} components and the rules for using them, checked by script.</p>
<div class="hero__cta"><a class="sg-btn sg-btn--primary sg-btn--lg" href="#/introduction">Explore Design System</a></div></div>
<div class="hero__tools"><span class="hero__hint">Press and hold the background to speed it up</span><button type="button" class="sg-btn sg-btn--ghost sg-btn--icon" id="motion" aria-pressed="false" aria-label="Pause the animation">{PLAY}</button></div>
</section>'''
head=f'''<!doctype html>
<html lang="en" data-theme="accretion" data-mode="dark">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Singularity Design System</title><meta name="description" content="A draft design system: tokens, components and standards.">
<link rel="icon" href="./assets/logo/singularity-mark-favicon.svg">
<link rel="stylesheet" href="dist/tokens.css{V}"><link rel="stylesheet" href="dist/singularity.css{V}"><link rel="stylesheet" href="dist/site.css{V}"><link rel="stylesheet" href="dist/show.css{V}"><link rel="stylesheet" href="dist/viewer.css{V}"><link rel="stylesheet" href="dist/home.css{V}">
<style>{"".join(styles)}</style>
<script>(function(){{var d=document.documentElement;try{{var t=localStorage.getItem('sg-theme'),m=localStorage.getItem('sg-mode');if(t)d.dataset.theme=t;if(m)d.dataset.mode=m;if(sessionStorage.getItem('sg-booted')||matchMedia('(prefers-reduced-motion:reduce)').matches)d.dataset.boot='skip'}}catch(e){{}}}})()</script></head>
<body class="app-body" data-view="home">
<a class="sg-skip" href="#view" data-skip-main>Skip to content</a>
{boot}
{home}
<div id="app" class="sg-sidenav-layout" hidden>
{sidenav_app()}
<div class="app-main">{tools}<main id="view" class="app-view" tabindex="-1"></main>{slim_footer()}</div>
</div>
{templates}{scripts}'''
tail=f'''<script src="dist/tokens.js{V}"></script><script src="dist/components.js{V}"></script><script src="dist/singularity.js{V}"></script><script src="dist/show.js{V}"></script><script src="dist/viewer.js{V}"></script><script src="dist/loader.js{V}"></script><script src="dist/home.js{V}"></script><script src="dist/app.js{V}"></script>
</body></html>'''
(ROOT/'index.html').write_text(head+tail)
print('app written:',len(routes),'routes; missing:',missing)
left=re.findall(r'href="([^"#][^"]*\.html[^"]*)"',head)
print('leftover .html hrefs:',sorted(set(left))[:8])
