import json,colorsys,pathlib,sys,re,math
here=pathlib.Path(__file__).parent
T=json.load(open(here/'tokens.json'));P=T['primitives'];R=T['rules']
fails=[];rows=[]
def rgb(h):
    h=h.lstrip('#');return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def lum(c):
    f=lambda v:v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4
    r,g,b=map(f,c);return .2126*r+.7152*g+.0722*b
def cr(a,b):
    la,lb=lum(rgb(a)),lum(rgb(b));hi,lo=max(la,lb),min(la,lb);return (hi+.05)/(lo+.05)
def over(rgba,base):
    if rgba.startswith('#'):return rgba
    m=re.match(r'rgba?\(([^)]*)\)',rgba);v=[x.strip() for x in re.split(r'[,/ ]+',m.group(1).strip()) if x.strip()]
    a=float(v[3].rstrip('%'))/(100 if v[3].endswith('%') else 1) if len(v)>3 else 1.0
    f=[float(x) for x in v[:3]];b=[x*255 for x in rgb(base)]
    return '#'+''.join(f'{round(f[i]*a+b[i]*(1-a)):02x}' for i in range(3))
def hue(h):
    r,g,b=rgb(h);hh,l,s=colorsys.rgb_to_hls(r,g,b);return hh*360,s,l
def hx(ref):
    fam,step=ref.rsplit('.',1)
    if fam not in P or step not in P[fam]: fails.append(f'trace: {ref} is not a primitive');return '#000000'
    return P[fam][step]
def _lch(h):
    r,g,b=[_lin(int(h[i:i+2],16)/255) for i in (1,3,5)]
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3);m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3);s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L=.2104542553*l+.7936177850*m-.0040720468*s;a=1.9779984951*l-2.4285922050*m+.4505937099*s;bb=.0259040371*l+.7827717662*m-.8086757660*s
    return L,math.hypot(a,bb),math.degrees(math.atan2(bb,a))%360
def hdist(a,b):
    d=abs(a-b)%360;return min(d,360-d)
def rule(name,ok,detail):
    rows.append((name,ok,detail))
    if not ok: fails.append(f'{name}: {detail}')
n_tokens=0
for tn,th in T['themes'].items():
    for md in ('dark','light'):
        m=T['mode'][md];nb=th['neutral']
        col=lambda k:hx(m[k] if '.' in m[k] else f'{nb}.{m[k]}')
        bg,sf=col('bg.page'),col('bg.card')
        tag=f'{tn}/{md}'
        n_tokens+=len(m)+len(T['status'][md])+3
        st={k:hx(v) for k,v in T['state'][md].items()}
        bases=[(bg,'page'),(sf,'card')]
        grounds=bases+[(over(st[k],b0),f'{n} {k}') for k in ('hover','pressed') for b0,n in bases]
        need=lambda onn:R['contrast']['pressed'] if 'pressed' in onn else R['contrast']['text']
        for k in ('text.primary','text.muted'):
            for on,onn in grounds:
                c=cr(col(k),on);rule(f'{tag} {k} on {onn}',c>=need(onn),f'{c:.2f}:1')
        for on,onn in bases:
            c=cr(col('border.control'),on);rule(f'{tag} border.control on {onn}',c>=R['contrast']['control'],f'{c:.2f}:1')
        cc=cr(bg,sf);rule(f'{tag} card fill distinct from page',cc>=R['min_card_page_step_contrast'],f'{cc:.3f}:1')
        link=hx(T['status'][md]['info'])
        for on,onn in bases:
            c=cr(link,on);rule(f'{tag} link on {onn}',c>=4.5,f'{c:.2f}:1')
        cd=cr(col('text.disabled'),bg);cm=cr(col('text.muted'),bg)
        rule(f'{tag} text.disabled on page meets the disabled floor',cd>=R['contrast']['disabled'],f'{cd:.2f}:1, floor {R["contrast"]["disabled"]}')
        rule(f'{tag} text.disabled is visibly weaker than text.muted',cm-cd>=1.0,f'muted {cm:.2f}:1, disabled {cd:.2f}:1')
        rule(f'{tag} text.muted contrast is at least 1.8 times text.disabled',cm/cd>=1.8,f'{cm/cd:.2f} times')
        rule(f'{tag} theme defines a glow',bool(th.get('glow')),th.get('glow','missing'))
        if th.get('glow'):
            gs=R['glow_strength']/100
            for s in th['fill']['stops']:
                base=over(st['fill-hover'],hx(s))
                g=hx(th['glow']);mixed='#'+''.join(f'{round(int(base[i:i+2],16)*(1-gs)+int(g[i:i+2],16)*gs):02x}' for i in (1,3,5))
                cg=cr('#ffffff',mixed);rule(f'{tag} white on {s} hovered, lit by glow {th["glow"]} at {R["glow_strength"]} percent',cg>=4.5,f'{cg:.2f}:1')
        for k,ref in T['tag'][md].items():
            for on,onn in bases:
                c=cr(hx(ref if '.' in ref else f'{nb}.{ref}'),on);rule(f'{tag} tag.{k} glyph on {onn}',c>=R['contrast']['glyph'],f'{c:.2f}:1')
        for s in th['fill']['stops']:
            c=cr('#ffffff',hx(s));rule(f'{tag} white on {s}',c>=4.5,f'{c:.2f}:1')
        c=cr(hx(th['focus'][md]),bg);rule(f'{tag} focus ring on page',c>=R['contrast']['focus'],f'{c:.2f}:1')
        for k,ref in T['status'][md].items():
            for on,onn in grounds:
                c=cr(hx(ref),on);rule(f'{tag} status.{k} on {onn}',c>=need(onn),f'{c:.2f}:1')
        c=cr(col('control.selected.text'),col('control.selected.bg'));rule(f'{tag} selected tab text',c>=4.5,f'{c:.2f}:1')
for tn,th in T['themes'].items():
    for s in th['fill']['stops']:
        h,sat,l=hue(hx(s))
        reserved='red' if (h<12 or h>348) and sat>.3 else 'green' if 80<=h<=170 and sat>.2 else 'neutral' if sat<.15 else None
        rule(f'{tn} primary stop {s} not reserved colour',reserved is None,f'hue {h:.0f} sat {sat:.2f}'+(f' reads as {reserved}' if reserved else ''))
        for md in ('dark','light'):
            if 'danger' not in T['status'][md]: rule(f'{tn} {md} defines status.danger',False,'missing');continue
            dh,_,_=hue(hx(T['status'][md]['danger']))
            d=hdist(h,dh);rule(f'{tn} {s} vs danger ({md}) hue distance',d>=R['min_hue_distance_primary_danger'],f'{d:.0f} deg')

STEPS=['50','100','200','300','400','500','600','700','800','900','950']
def _lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def oklab_l(h):
    r,g,b=[_lin(int(h[i:i+2],16)/255) for i in (1,3,5)]
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3);m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3);s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return .2104542553*l+.7936177850*m-.0040720468*s
RAW=re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\(')
ALPHA={'white','black','ink','umber'}
GRAY={k for k in P if k.startswith('gray.')}
HUES=[k for k in P if k not in GRAY and k not in ALPHA]
for fam in HUES:
    rule(f'primitive {fam} has exactly the 11 standard steps 50 to 950 and nothing else',sorted(P[fam],key=int)==STEPS and len(P[fam])==11,' '.join(P[fam]))
    ordered=sorted(P[fam],key=int);Ls=[oklab_l(P[fam][s]) for s in ordered]
    rule(f'primitive {fam} lightness falls with every step (OKLCH)',all(a>b for a,b in zip(Ls,Ls[1:])),' '.join(f'{x:.2f}' for x in Ls))
    rule(f'primitive {fam} has no two identical steps',len(set(v.lower() for v in P[fam].values()))==len(P[fam]),f'{len(P[fam])} steps')
GSTEPS=['0']+STEPS+['1000'];RUL=T['primitive.rules']
for fam in GRAY:
    rule(f'primitive {fam} has the shared 13 steps (0, 50 to 950, 1000)',list(P[fam])==GSTEPS,f'{len(P[fam])} steps: '+' '.join(P[fam]))
    inner=[oklab_l(P[fam][s]) for s in STEPS];dl=[a-b for a,b in zip(inner,inner[1:])]
    rule(f'primitive {fam} lightness falls in even steps (OKLCH)',all(abs(d-dl[0])<=.004 for d in dl) and all(d>0 for d in dl),'steps '+' '.join(f'{d:.3f}' for d in dl))
    rule(f'primitive {fam} runs from white to black',P[fam]['0'].lower()=='#ffffff' and P[fam]['1000'].lower()=='#000000' and inner[0]<.97 and inner[-1]>0,f'{inner[0]:.2f} to {inner[-1]:.2f}')
    rule(f'primitive {fam} is tinted at every step 50 to 950',all(_lch(P[fam][s])[1]>=.0015 for s in STEPS),'min chroma '+f'{min(_lch(P[fam][s])[1] for s in STEPS):.4f}')
_gl=[[oklab_l(P[f][s]) for s in STEPS] for f in GRAY]
rule('grays share the same lightness at each step across families',all(max(abs(a-b) for a,b in zip(_gl[0],g))<=.005 for g in _gl[1:]),'warm, cool, plum within 0.005')
_gh=[sum(_lch(P[f][s])[2] for s in ('400','500','600'))/3 for f in GRAY]
rule('gray families lean to three different hues',min(hdist(a,b) for i,a in enumerate(_gh) for b in _gh[i+1:])>=30,' '.join(f'{x:.0f}' for x in _gh))
HNAME={'red':(20,40),'orange':(44,58),'amber':(62,78),'yellow':(84,98),'lime':(115,140),'green':(150,175),'teal':(175,195),'cyan':(200,222),'sky':(226,245),'blue':(246,264),'indigo':(266,282),'violet':(284,300),'purple':(304,320),'fuchsia':(326,345),'pink':(348,362),'rose':(4,20)}
_ang={f:_lch(P[f]['500'])[2] for f in HUES if f!='ember'}
rule('hue names match their colour (OKLCH angle at step 500)',all(HNAME[f][0]<=a%360<=HNAME[f][1] or (f=='pink' and a<3) for f,a in _ang.items()) and set(_ang)==set(HNAME),', '.join(f'{f} {a:.0f}' for f,a in _ang.items()))
_hs=sorted(_ang.items(),key=lambda kv:kv[1]);_gap=[(b[0]+'-'+a[0],(b[1]-a[1])%360) for a,b in zip(_hs,_hs[1:]+_hs[:1])]
rule('hue scales sit at least 15 degrees apart (ember excepted)',all(g>=15 for _,g in _gap),'closest '+min(_gap,key=lambda x:x[1])[0]+f' {min(g for _,g in _gap):.0f} deg')
rule('no hue scale carries a half step or an extra step',not [f'{f}.{s}' for f in HUES for s in P[f] if s not in STEPS],'none')
rule('the hues note counts the hue scales',RUL['hues'].startswith(f'{len(HUES)} hue scales') and f'The other {len(HUES)-1} ' in RUL['hues'],f'{len(HUES)} in data')
rule('every hue scale has the same step names',len({tuple(P[f]) for f in HUES})==1,f'{len(HUES)} hue scales share one list')
rule('ladder rule is written for every custom hue',set(RUL['ladder'])=={'orange','amber','lime','yellow'},', '.join(RUL['ladder']))
def resolves(ref,bare=None):
    if bare and '.' not in ref:ref=f'{bare}.{ref}'
    fam,_,step=ref.rpartition('.');return fam in P and step in P[fam]
def walk(o,path=''):
    if isinstance(o,dict):
        for k,v in o.items():yield from walk(v,f'{path}.{k}' if path else k)
    elif isinstance(o,list):
        for i,v in enumerate(o):yield from walk(v,f'{path}[{i}]')
    else:yield path,o
semref=[]
for tn,th in T['themes'].items():
    semref+=[(f'themes.{tn}.neutral',th['neutral'],None)] if False else []
    semref+=[(f'themes.{tn}.fill',r,None) for r in th['fill']['stops']]+[(f'themes.{tn}.focus.{m}',r,None) for m,r in th['focus'].items()]
    if 'glow' in th:semref.append((f'themes.{tn}.glow',th['glow'],None))
    for md,m in T['mode'].items():semref+=[(f'mode.{md}.{k}',v,th['neutral']) for k,v in m.items()]
for grp in ('status','state'):
    for md,m in T[grp].items():semref+=[(f'{grp}.{md}.{k}',v,None) for k,v in m.items()]
for tn,th in T['themes'].items():
    for md,m in T['tag'].items():semref+=[(f'tag.{tn}.{md}.{k}',v,th['neutral']) for k,v in m.items()]
USED={}
for _p,_v,_b in semref:
    _r=_v if '.' in _v else f'{_b}.{_v}'
    _f,_,_s=_r.rpartition('.');USED.setdefault(_f,set()).add(_s)
STD_L=[.97-.075*i for i in range(11)]
for fam in HUES:
    if sorted(P[fam],key=int)!=STEPS:continue
    ok=[_lch(P[fam][s]) for s in STEPS];cs=[o[1] for o in ok];pk=cs.index(max(cs))
    rule(f'primitive {fam} chroma rises to one peak between 400 and 600, then falls',3<=pk<=6 and all(cs[i]<=cs[i+1]+.006 for i in range(pk)) and all(cs[i]>=cs[i+1]-.006 for i in range(pk,10)),f'peak at {STEPS[pk]}: '+' '.join(f'{x:.2f}' for x in cs))
    hd=[abs(((ok[i+1][2]-ok[i][2]+180)%360)-180) for i in range(1,10)]
    rule(f'primitive {fam} hue stays within 8 degrees from step to step (100 to 950)',max(hd)<=8,f'max {max(hd):.1f} deg')
    Ls=[o[0] for o in [(oklab_l(P[fam][s]),) for s in STEPS]]
    d=[a-b for a,b in zip(Ls,Ls[1:])]
    if fam in RUL['ladder']:
        rule(f'primitive {fam} uses its own documented ladder, no step closer than 0.01',min(d)>=.01,f'min step {min(d):.3f}')
    elif fam in RUL['pinned_families']:
        pins=sorted(STEPS.index(s) for s in USED.get(fam,()) if s in STEPS)
        ok_seg=True;msg=[]
        cuts=[0]+pins+[10] if pins else [0,10]
        for a,b in zip(cuts,cuts[1:]):
            if b<=a:continue
            seg=d[a:b]
            if seg and max(seg)-min(seg)>.012:ok_seg=False;msg.append(f'{STEPS[a]}-{STEPS[b]} uneven {min(seg):.3f}-{max(seg):.3f}')
        rule(f'primitive {fam} steps between pinned steps are evenly spaced (OKLCH lightness)',ok_seg,'pinned '+','.join(str(STEPS[i]) for i in pins)+('; '+'; '.join(msg) if msg else ''))
        close=[f'{STEPS[i]}-{STEPS[i+1]}' for i in range(10) if d[i]<.03 and not (i in pins and i+1 in pins)]
        rule(f'primitive {fam} has no near-duplicate neighbours unless both are pinned',not close,', '.join(close) or 'none')
    else:
        rule(f'primitive {fam} runs from 0.97 to 0.22 in even OKLCH lightness steps',all(abs(a-b)<=.006 for a,b in zip(Ls,STD_L)),' '.join(f'{x:.3f}' for x in Ls))
neutrals_ok=all(th['neutral'] in P for th in T['themes'].values())
bad=[p for p,v,b in semref if not resolves(v,b)]
rule(f'every semantic value resolves to a primitive ({len(semref)+len(T["themes"])} values)',not bad and neutrals_ok,', '.join(bad[:6]) or 'all resolve')
sem_only={k:v for k,v in T.items() if k not in ('primitives','primitive.rules')}
rawhits=[p for p,v in walk(sem_only) if isinstance(v,str) and RAW.search(v)]
rule('no raw colour outside primitives',not rawhits,', '.join(rawhits[:6]) or 'none found')
sh_bad=[]
for md,d in T['shape']['shadow'].items():
    for k,v in d.items():
        for ref in re.findall(r'\{([^}]+)\}',v):
            if not resolves(ref):sh_bad.append(f'{md}.{k}:{ref}')
rule('every shadow colour names a primitive',not sh_bad,', '.join(sh_bad) or 'all resolve')
rule('alpha primitives are the only colours with opacity',all(RAW.search(v) for f in ALPHA for k,v in P[f].items() if k!='100') and not any('rgb' in v for f in P if f not in ALPHA for v in P[f].values()),'white, black, ink, umber')
parity=all(set(T['mode']['dark'])==set(T['mode']['light']) for _ in [0]) and set(T['status']['dark'])==set(T['status']['light'])
parity=parity and set(T['state']['dark'])==set(T['state']['light'])
rule('light and dark define the same semantic tokens',parity,'mode, status and state keys match')
import re
_css=(here/'dist'/'tokens.css').read_text()
rule('generated css has balanced braces',_css.count('{')==_css.count('}'),f"{_css.count('{')} open, {_css.count('}')} close")
_blocks=re.findall(r'\[data-theme="(\w+)"\]\[data-mode="(\w+)"\]\{([^}]*)\}',_css)
rule('every theme and mode has a closed block',len(_blocks)==len(T['themes'])*2,f'{len(_blocks)} blocks')
_sets=[frozenset(re.findall(r'(--[a-z0-9-]+):',b[2])) for b in _blocks]
rule('every block defines the same variables',len(set(_sets))==1,f'{len(set(_sets))} different sets')
rule('tag colours match in light and dark',set(T['tag']['dark'])==set(T['tag']['light']),'keys match')
LAY=T['shape']['layout'];bp=LAY['breakpoint'];names=list(bp)
rule('layout: breakpoints start at 0 and ascend',[bp[k] for k in names]==sorted(set(bp.values())) and bp[names[0]]==0,str(bp))
rule('layout: every breakpoint has columns, margin and gutter',all(set(LAY[g])==set(bp) for g in ('columns','margin','gutter')),'keys match')
rule('layout: columns never shrink as the screen grows',[LAY['columns'][k] for k in names]==sorted(LAY['columns'][k] for k in names),str(LAY['columns']))
rule('layout: columns are 4, 8 or 12',all(c in (4,8,12) for c in LAY['columns'].values()),str(LAY['columns']))
rule('layout: margins come from the space scale',all(v in T['shape']['space'] for v in LAY['margin'].values()),str(LAY['margin']))
rule('layout: gutters come from the space scale',all(v in T['shape']['space'] for v in LAY['gutter'].values()),str(LAY['gutter']))
rule('layout: margin and gutter never shrink as the screen grows',all(sorted(LAY[g].values())==[LAY[g][k] for k in names] for g in ('margin','gutter')),'ascending')
rule('layout: container max width is at or above the widest breakpoint',LAY['max']>=bp[names[-1]],f'{LAY["max"]}rem')
_mq={float(m.group(1)):m.group(2) for m in re.finditer(r'@media \(min-width: ([\d.]+)rem\) \{\n:root\{\n(.*?)\n\}\n\}',_css,re.S)}
rule('layout: generated css has one min-width block per breakpoint, same rem',sorted(_mq)==sorted(float(v) for v in bp.values() if v),f'css {sorted(_mq)} tokens {sorted(v for v in bp.values() if v)}')
for k in names:
    if not bp[k]:continue
    blk=_mq.get(float(bp[k]),'')
    want=[f'--layout-columns: {LAY["columns"][k]};',f'--layout-margin: var(--space-{LAY["margin"][k]});',f'--layout-gutter: var(--space-{LAY["gutter"][k]});']
    rule(f'layout: generated {k} block matches columns, margin, gutter',all(w in blk for w in want),blk.replace('\n',' ')[:90])
for _q in ('component.queries','container.queries'):
    rule(f'layout: {_q} are plain rem numbers with a reason',bool(LAY.get(_q)) and all(re.fullmatch(r'\d+(\.\d+)?',k) and isinstance(v,str) and v for k,v in LAY[_q].items()),str(list(LAY.get(_q,{}))))
rule('layout: no query threshold sits within 1rem of a breakpoint without being it',all(not any(0<abs(float(k)-b)<1 for b in bp.values()) for k in list(LAY['component.queries'])+list(LAY['container.queries'])),'thresholds')
rule('layout: no unused breakpoint variables are emitted','--breakpoint-' not in _css,'media queries carry the rem values')
rule('layout: generated css exposes the container max width',f'--layout-max: {LAY["max"]}rem;' in _css,'--layout-max')
def _bpname(w):
    r=w/16;return [k for k in names if r>=bp[k]][-1]
for d in LAY['devices']:
    rule(f'layout: {d["name"]} {d["w"]} falls in {d["breakpoint"]}',_bpname(d['w'])==d['breakpoint'],f'tokens say {_bpname(d["w"])}, {LAY["columns"][_bpname(d["w"])]} columns')
tot=len(rows);ok=sum(1 for r in rows if r[1])
print(f'{ok}/{tot} checks pass')
for n,o,d in rows:
    if not o: print('FAIL',n,d)
for f in fails:
    if f.startswith('trace'): print('FAIL',f)
if '-v' in sys.argv:
    for n,o,d in rows: print('ok  ' if o else 'FAIL',n,d)
sys.exit(1 if fails else 0)
