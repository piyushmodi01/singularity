import json,pathlib,re,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from docs_lib import *
T=json.load(open(ROOT.parent/'tokens'/'tokens.json'))
def sec(i,h,inner,note=''):return f'<section class="sec" id="{i}"><div class="wrap">{f"<h2>{h}</h2>" if h else ""}{f"<p class=note>{note}</p>" if note else ""}{inner}</div></section>'
GRAYS=[k for k in T['primitives'] if k.startswith('gray.')];ALPHA=['white','black','ink','umber']
HUES=[k for k in T['primitives'] if k not in GRAYS and k not in ALPHA]
def vn(fam,k):return '--'+fam.replace('.','-')+'-'+k
def chip(fam,k,v,alpha=False):
    cls=' tk-a' if alpha else ''
    return f'<button type="button" class="tk-c{cls}" data-hex="{v}" data-name="{fam}.{k}" title="{fam}.{k}  {v}" aria-label="Copy {fam}.{k}, {v}"><i style="background-color:var({vn(fam,k)})"></i><small>{k}</small></button>'
def ramp(fam,alpha=False):
    return f'<div class="tk-ramp"><span class="tk-name">{fam}</span><div class="tk-sw{" tk-sw--g" if fam in GRAYS else ""}{" tk-sw--a" if alpha else ""}" style="--n:{len(T["primitives"][fam])}">'+''.join(chip(fam,k,v,alpha) for k,v in T['primitives'][fam].items())+'</div></div>'
rules=T['primitive.rules']
def _used():
    u={}
    refs=[s for th in T['themes'].values() for s in th['fill']['stops']+list(th['focus'].values())+[th['glow']]]
    for g in ('status','tag'):
        for md in T[g].values(): refs+=[r for r in md.values() if '.' in r]
    for r in refs:
        f,_,s=r.rpartition('.');u.setdefault(f,set()).add(s)
    return u
_u=_used()
sys.path.insert(0,str(ROOT.parent/'tokens'));from gen_primitives import PINS as _PINS
WHY={'ember':'the brand colour, so its bright steps stay bright on dark','rose':'the danger status','green':'the success status','cyan':'the cyan tag','fuchsia':'the fuchsia tag'}
PINNED='<h3 class="tk-h3">Pinned steps</h3><p class="tk-note">A pinned step keeps its hex because a brand, status or tag token points to it. Steps in between are spaced evenly. Blue and violet have none: every step sits on the even ladder.</p><ul class="tk-rules">'+''.join(f'<li><strong>{f}</strong> {", ".join(str(x) for x in sorted(_PINS[f]))}: {WHY[f]}.</li>' for f in rules['pinned_families'])+'</ul>'
HOW='<h3 class="tk-h3">How a step is made</h3><ul class="tk-rules"><li>Every hue has 11 steps, 50 (lightest) to 950 (darkest). Grays have 13: 0 is white, 1000 is black. A step number means the same lightness in every scale.</li><li>Most hues fall in even lightness steps (OKLCH, 0.97 at step 50 to 0.22 at 950). Chroma follows one curve that peaks in the middle. Orange, amber, lime and yellow have their own ladders.</li><li>The three grays share one lightness ladder and differ only in tint: warm, cool and plum.</li><li>Nothing outside the primitives holds a raw colour. Semantic tokens name a primitive as family.step.</li></ul>'
ramps=('<h3 class="tk-h3">Hues</h3><div class="tk-ramps">'+''.join(ramp(f) for f in HUES)+'</div>'
 +'<h3 class="tk-h3">Grays</h3><div class="tk-ramps">'+''.join(ramp(f) for f in GRAYS)+'</div>'
 +'<h3 class="tk-h3">Overlays</h3><div class="tk-ramps">'+''.join(ramp(f,True) for f in ALPHA)+'</div>'
 +HOW+PINNED)
css=(ROOT/'dist'/'tokens.css').read_text()
blk=re.search(r'\[data-theme="accretion"\]\[data-mode="dark"\]\{(.*?)\n\}',css,re.S).group(1)
names=re.findall(r'(--[a-z0-9-]+)\s*:',blk)
seen=[];[seen.append(n) for n in names if n not in seen]
sem='<div id="tk-sem" class="tk-sem" aria-live="polite"></div>'
mo=''.join(f'<button class="tk-mo" style="--d:{v}ms" type="button">{k} {v}ms</button>' for k,v in T['shape']['motion']['duration'].items())
hts=''.join(f'<div class="tk-h" style="height:var(--control-{k})">{k} {v}</div>' for k,v in T['shape']['control.height'].items())
prim=sec('primitives','Primitives',f'<div class="tk-ramps">{ramps}</div>',f'Every colour starts here: {len(HUES)} hues, three grays and four overlay families. Click a step to copy its hex. Components never use these directly.')
semh=sec('semantic','Semantic tokens',sem,'Each token names one primitive, shown for light and dark. Neutral steps follow the theme: switch theme at the top right to see which gray family they use.')
ctrl=sec('controls',None,f'<h3 class="tk-h3">Control heights</h3><div class="tk-hts">{hts}</div><h3 class="tk-h3">Motion</h3><div class="tk-mos">{mo}</div>','Four heights shared by buttons, fields, tabs and tags. Four durations and one easing curve. Hover or focus a button to feel them.')
css_='''.tk-ramps{display:flex;flex-direction:column;gap:var(--space-8)}
.tk-ramp{display:grid;grid-template-columns:6rem 1fr;gap:var(--space-12);align-items:center}
.tk-name{font:500 var(--text-caption-size) var(--font-mono);color:var(--text-muted)}
.tk-sw{display:grid;grid-template-columns:repeat(var(--n,11),minmax(0,1fr));gap:var(--space-4)}
.tk-sw--a{display:flex;flex-wrap:wrap;gap:var(--space-4)}
.tk-c{all:unset;box-sizing:border-box;cursor:pointer;min-width:0;text-align:center}
.tk-a{width:var(--space-56)}
.tk-c i{display:block;height:var(--space-40);border-radius:var(--radius-6);border:1px solid var(--border-subtle)}
.tk-a i{background-image:linear-gradient(45deg,var(--border-subtle) 25%,transparent 25%,transparent 75%,var(--border-subtle) 75%),linear-gradient(45deg,var(--border-subtle) 25%,transparent 25%,transparent 75%,var(--border-subtle) 75%);background-size:8px 8px;background-position:0 0,4px 4px}
.tk-a i{position:relative}
.tk-c small{display:block;margin-top:var(--space-2);font:var(--text-caption-size) var(--font-mono);color:var(--text-muted)}
.tk-c:hover i{outline:2px solid var(--text-primary);outline-offset:1px}
.tk-c:focus-visible i{outline:2px solid var(--focus-ring);outline-offset:2px}
.tk-c[data-copied] small{color:var(--text-primary)}
.tk-note{max-width:48rem;margin:0 0 var(--space-24);color:var(--text-muted)}
.tk-note strong{color:var(--text-primary)}
.tk-rules{margin:0;padding-left:var(--space-20);display:flex;flex-direction:column;gap:var(--space-8);max-width:48rem;color:var(--text-muted)}
.tk-sem{display:flex;flex-direction:column;gap:var(--space-24)}
.tk-sg h3{margin:0 0 var(--space-8);font-size:var(--text-body-lg-size);font-weight:600}
.tk-row{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) minmax(0,1fr);gap:var(--space-12);align-items:center;padding:var(--space-8) 0;border-top:1px solid var(--border-subtle)}
.tk-row--h{font:500 var(--text-caption-size) var(--font-mono);color:var(--text-muted);border-top:0}
.tk-row b{font:500 var(--text-body-sm-size) var(--font-mono);overflow-wrap:anywhere}
.tk-ref{display:flex;align-items:center;gap:var(--space-8);min-width:0;font:var(--text-caption-size) var(--font-mono);color:var(--text-muted)}
.tk-ref i{flex:none;width:var(--space-24);height:var(--space-24);border-radius:var(--radius-6);border:1px solid var(--border-subtle)}
.tk-ref span{min-width:0;overflow-wrap:anywhere}
@media (max-width:40rem){
.tk-ramp{grid-template-columns:1fr;gap:var(--space-4)}
.tk-sw{grid-template-columns:repeat(6,minmax(0,1fr))}
.tk-sw--g{grid-template-columns:repeat(7,minmax(0,1fr))}
.tk-row{grid-template-columns:1fr 1fr}
.tk-row>b,.tk-row--h>span:first-child{grid-column:1 / -1}
.tk-row--h>span:first-child{display:none}}
.tk-grid{display:grid}
.tk-h3{margin:var(--space-24) 0 var(--space-12);font-size:var(--text-body-lg-size);font-weight:600}
.tk-hts{display:flex;gap:var(--space-16);align-items:flex-end;flex-wrap:wrap}
.tk-h{width:8rem;display:flex;align-items:center;justify-content:center;background:var(--bg-card);border:1px solid var(--border-control);border-radius:var(--radius-full);font:var(--text-caption-size) var(--font-mono);color:var(--text-muted)}
.tk-mos{display:flex;gap:var(--space-16);flex-wrap:wrap}
.tk-mo{font:500 var(--text-body-sm-size) var(--font-sans);height:var(--control-md);padding:0 var(--space-20);border-radius:var(--radius-full);border:0;background:var(--fill-primary);color:var(--text-on-primary);cursor:pointer;transition:transform var(--d) var(--easing)}
.tk-mo:hover,.tk-mo:focus-visible{transform:translateY(calc(var(--space-4) * -1))}
.tk-mo:focus-visible{outline:2px solid var(--focus-ring);outline-offset:2px}
@media (prefers-reduced-motion:reduce){.tk-mo{transition:none}}'''
js_='''(function(){var T=window.TOKENS,root=document.documentElement,box=document.getElementById('tk-sem');
function vn(r){return '--'+r.replace(/\\./g,'-')}
function ref(r,nb){return r.indexOf('.')>-1?r:nb+'.'+r}
function cell(r,nb){var f=ref(r,nb);return '<span class="tk-ref"><i style="background-color:var('+vn(f)+')"></i><span>'+f+'</span></span>'}
function grad(stops){return stops.length==1?'var('+vn(stops[0])+')':'linear-gradient(135deg,'+stops.map(function(s){return 'var('+vn(s)+')'}).join(',')+')'}
function row(name,l,d,nb){return '<div class="tk-row"><b>'+name+'</b>'+cell(l,nb)+cell(d,nb)+'</div>'}
function group(t,rows){return '<div class="tk-sg"><h3>'+t+'</h3><div class="tk-row tk-row--h"><span>Token</span><span>Light</span><span>Dark</span></div>'+rows+'</div>'}
function render(){var th=T.themes[root.dataset.theme]||T.themes.accretion,nb=th.neutral,out='';
var keys=Object.keys(T.mode.light),r='';keys.forEach(function(k){r+=row(k.replace(/\\./g,'-'),T.mode.light[k],T.mode.dark[k],nb)});out+=group('Background, border, text and control ('+nb+')',r);
r='';Object.keys(T.status.light).forEach(function(k){r+=row('status-'+k,T.status.light[k],T.status.dark[k])});out+=group('Status',r);
r='';Object.keys(T.state.light).forEach(function(k){r+=row('state-'+k,T.state.light[k],T.state.dark[k])});out+=group('State overlays',r);
r='';Object.keys(T.tag.light).forEach(function(k){r+=row('tag-'+k,T.tag.light[k],T.tag.dark[k],nb)});out+=group('Tag colours',r);
r=row('focus-ring',th.focus.light,th.focus.dark)+'<div class="tk-row"><b>fill-primary</b><span class="tk-ref"><i style="background:'+grad(th.fill.stops)+'"></i><span>'+th.fill.stops.join(' > ')+'</span></span><span class="tk-ref"><i style="background:'+grad(th.fill.stops)+'"></i><span>same in dark</span></span></div>'+(th.glow?row('fill-primary-glow',th.glow,th.glow):'')+row('text-on-primary','white.100','white.100');out+=group('Fill and focus ('+root.dataset.theme+')',r);
box.innerHTML=out}
function copy(c){var h=c.dataset.hex;try{navigator.clipboard.writeText(h)}catch(e){}c.setAttribute('data-copied','');var s=c.querySelector('small'),o=s.textContent;s.textContent='copied';setTimeout(function(){s.textContent=o;c.removeAttribute('data-copied')},900)}
if(!window.__tkBound){window.__tkBound=1;document.addEventListener('click',function(e){var c=e.target.closest&&e.target.closest('.tk-c');if(c)copy(c)})}
if(box)render();
if(window.__tkObs)window.__tkObs.disconnect();
window.__tkObs=new MutationObserver(function(){if(document.getElementById('tk-sem')){box=document.getElementById('tk-sem');render()}});window.__tkObs.observe(root,{attributes:true,attributeFilter:['data-theme']})})();'''
json.dump({'primitives':prim,'semantic':semh,'controls':ctrl,'css':css_,'js':js_},open(PAGES/'frag'/'_tokens.json','w'))
print('tokens sections written',len(seen),'semantic vars')
