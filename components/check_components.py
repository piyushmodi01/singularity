import json,re,sys,pathlib,colorsys
here=pathlib.Path(__file__).parent
sys.path.insert(0,str(here))
import viewer_lib
root=here.parent
tokens_css=(root/'tokens/dist/tokens.css').read_text()
defined=set(re.findall(r'(--[a-z0-9-]+):',tokens_css))
T=json.load(open(root/'tokens/tokens.json'));P=T['primitives']
rows=[]
def rule(n,ok,d=''):rows.append((n,ok,d))
def lum(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda v:v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4
    r,g,b=map(f,c);return .2126*r+.7152*g+.0722*b
def cr(a,b):
    la,lb=lum(a),lum(b);hi,lo=max(la,lb),min(la,lb);return (hi+.05)/(lo+.05)
def over(rgba,base):
    m=re.match(r'rgba?\(([^)]*)\)',rgba);v=[x for x in re.split(r'[,/ ]+',m.group(1).strip()) if x]
    a=float(v[3].rstrip('%'))/(100 if v[3].endswith('%') else 1) if len(v)>3 else 1.0
    f=[float(x) for x in v[:3]];b=[int(base.lstrip('#')[i:i+2],16) for i in (0,2,4)]
    return '#'+''.join(f'{round(f[i]*a+b[i]*(1-a)):02x}' for i in range(3))
def rules_of(body):
    return [(sel.strip(),decl) for sel,decl in re.findall(r'([^{}]+)\{([^{}]*)\}',body)]
VISUAL=re.compile(r'^(background(-color|-image)?|color|border(-[a-z-]+)?|box-shadow|outline(-[a-z-]+)?|opacity|transform|filter|text-decoration(-color)?)$')
def has_state(body,base,real,forced):
    ok_r=ok_f=False
    for sel,decl in rules_of(body):
        if not any(VISUAL.match(p) for p in re.findall(r'(?:^|;)\s*([a-z-]+)\s*:',decl)):continue
        for part in (s.strip() for s in sel.split(',')):
            part=re.sub(r':not\([^)]*\)','',part)
            if '::' in part:continue
            if re.fullmatch(rf'{base}{re.escape(real)}',part):ok_r=True
            if re.fullmatch(rf'{base}{re.escape(forced)}',part):ok_f=True
    return ok_r,ok_f
def hx(ref):
    fam,step=ref.rsplit('.',1);return P[fam][step]
def check_component(d):
    if not (d/'spec.json').exists():rule(f'{d.name}: folder has a spec.json',False,'missing');return
    if not (d/f'{d.name}.css').exists():rule(f'{d.name}: folder has {d.name}.css',False,'missing');return
    spec=json.load(open(d/'spec.json'));css=(d/f'{d.name}.css').read_text();name=spec.get('component',d.name);cls=spec['class']
    rule(f'{name}: spec component name matches its folder',name==d.name,f'{name} vs {d.name}')
    rule(f'{name}: spec has no surfaces field','surfaces' not in spec,'remove it')
    g=spec.get('guidance') or {}
    rule(f'{name}: has a summary and at least two accessibility notes',len(str(spec.get('summary','')))>=20 and len(spec.get('a11y',[]))>=2,'add summary and a11y notes')
    rule(f'{name}: has at least two do and two do not lines',len(spec.get('do',[]))>=2 and len(spec.get('dont',[]))>=2,'add do and dont to spec.json')
    rule(f'{name}: has guidance (use, avoid, keyboard)',all(g.get(k) for k in ('use','avoid','keyboard')),'add guidance.use, .avoid and .keyboard')
    rule(f'{name}: lists its keyboard behaviour',len(spec.get('keyboard',[]))>=1,'add keyboard')
    ve=viewer_lib.validate(spec)
    if spec.get('viewerExempt') and 'viewer' not in spec:rule(f'{name}: viewer exemption has a reason',len(str(spec['viewerExempt']))>=20,'give the reason in viewerExempt')
    else:rule(f'{name}: viewer block valid and every template renders',not ve,'; '.join(ve[:2]))
    body=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    body=re.sub(r'@media \(forced-colors: active\) \{(?:[^{}]*\{[^{}]*\})*[^{}]*\}','',body)
    hexes=re.findall(r'#[0-9a-fA-F]{3,8}\b',body);funcs=re.findall(r'\b(?:rgb|rgba|hsl|hsla)\(',body)
    rule(f'{name}: no raw colour values',not hexes and not funcs,f'{len(hexes)+len(funcs)} found')
    noprop=re.sub(r'var\([^)]*\)','',body)
    raw=[m for m in re.findall(r'(?<![\w.-])(\d+(?:\.\d+)?)px',noprop) if m not in ('0','1','2')]
    rule(f'{name}: no raw px outside 0, 1 and 2',not raw,f'{len(raw)} found: {sorted(set(raw))[:6]}')
    used=set(re.findall(r'var\((--[a-z0-9-]+)',body))
    missing=sorted(u for u in used if u not in defined and not u.startswith('--sg-'))
    rule(f'{name}: every var() is a defined token',not missing,', '.join(missing))
    if name=='button':
        for v in spec['variants']:
            rule(f'{name}: variant {v} defined',bool(re.search(rf'\.{cls}--{v}\s*[{{,]',body)))
            for st,real,forced in (('hover',':hover','[data-state="hover"]'),('pressed',':active','[data-state="pressed"]')):
                r_,f_=has_state(body,rf'\.{cls}--{v}',real,forced)
                rule(f'{name}: {v} has {st} (real selector and data-state, each with a declaration)',r_ and f_,f'real {r_}, forced {f_}')
        rule(f'{name}: focus state',bool(re.search(rf'\.{cls}:focus-visible',body)))
        rule(f'{name}: disabled state',bool(re.search(r'\[disabled\]',body)) and 'aria-disabled' in body)
        rule(f'{name}: loading state','aria-busy' in body)
        for s in spec['sizes']:
            m=re.search(rf'\.{cls}--{s}\s*\{{[^}}]*height:\s*var\(--control-{s}\)',body)
            rule(f'{name}: size {s} uses control-{s}',bool(m))
        rule(f'{name}: reduced motion handled','prefers-reduced-motion' in body)
        if 'fill-primary-glow' in body:
            rule(f'{name}: glow only on hover-capable fine pointers',bool(re.search(r'@media \(hover: hover\) and \(pointer: fine\)\s*\{[^}]*::before',body)))
            rule(f'{name}: glow hidden under reduced motion',bool(re.search(r'prefers-reduced-motion.*?\.sg-btn--primary::before\s*\{\s*display: none',body,re.S)))
            rule(f'{name}: glow glides home (registered property with a transition)',bool(re.search(r'@property --sg-mx',body)) and bool(re.search(r'transition:[^;]*--sg-mx var\(--duration-glide\)',body)))
            rule(f'{name}: glow is behind the label',bool(re.search(r'isolation: isolate',body)) and bool(re.search(r'z-index: -1',body)))
    if name!='button':
        for sel in spec.get('selectors',[]):
            rule(f'{name}: selector {sel} present',sel in body)
        for st,pat in (('disabled',r':disabled|\[disabled\]|aria-disabled'),):
            if st in spec.get('states',[]):rule(f'{name}: {st} state',bool(re.search(pat,body)))
        for st,real,forced in (('hover',':hover','[data-state="hover"]'),('pressed',':active','[data-state="pressed"]'),('focus',':focus-visible','[data-state="focus"]')):
            if st in spec.get('states',[]):
                sels=[s.strip() for sel,_ in rules_of(body) for s in sel.split(',')]
                r_=any(re.search(re.escape(real),s) or (st=='focus' and ':focus-within' in s) for s in sels if '::' not in s.replace(':focus-within',''));f_=any(forced in s for s in sels)
                rule(f'{name}: {st} state (real selector and data-state)',r_ and f_,f'real {r_}, forced {f_}')
        rule(f'{name}: no !important','!important' not in body)
        rule(f'{name}: reduced motion handled','prefers-reduced-motion' in body or not re.search(r'transition|animation',body))
        outl=re.findall(r'outline:\s*([^;]+);',body)
        bad=[o for o in outl if o.strip() not in ('0','none') and 'var(--focus-ring)' not in o and 'var(--status-danger)' not in o]
        rule(f'{name}: every outline uses the focus token (or danger on invalid)',not bad,'; '.join(bad[:2]))
    LAY=T['shape']['layout'];bpr={k:v for k,v in LAY['breakpoint'].items() if v}
    allowed={float(v) for v in bpr.values()}|{float(v)-0.01 for v in bpr.values()}|{float(k)-0.01 for k in LAY['component.queries']}|{float(k) for k in LAY['component.queries']}
    qs=[float(x) for x in re.findall(r'@media[^{]*\((?:min|max)-width:\s*([\d.]+)rem\)',body)]
    bad_q=sorted({q for q in qs if not any(abs(q-a)<1e-6 for a in allowed)})
    rule(f'{name}: width queries are layout breakpoints or documented component queries',not bad_q,f'{bad_q} not in tokens.json shape.layout')
    cq=[float(x) for x in re.findall(r'@container[^{]*\((?:min|max)-width:\s*([\d.]+)rem\)',body)]
    cok={float(v) for v in bpr.values()}|{float(v)-0.01 for v in bpr.values()}|{float(k) for k in LAY['container.queries']}|{float(k)-0.01 for k in LAY['container.queries']}
    bad_c=sorted({q for q in cq if not any(abs(q-a)<1e-6 for a in cok)})
    rule(f'{name}: container queries are token breakpoints or documented container queries',not bad_c,f'{bad_c} not in tokens.json shape.layout.container.queries')
    rule(f'{name}: no px or em in container queries',not re.search(r'@container[^{]*width:\s*[\d.]+(px|em)\b',body),'use rem')
    rule(f'{name}: no px or em in media queries',not re.search(r'@media[^{]*width:\s*[\d.]+(px|em)\b',body),'use rem')
    if name=='layout':
        mq={}
        for m in re.finditer(r'@media \(min-width: ([\d.]+)rem\) \{(.*?)\n\}',body,re.S):mq[float(m.group(1))]=m.group(2)
        rule(f'{name}: media queries equal the breakpoint tokens',sorted(mq)==sorted(float(v) for v in bpr.values()),f'css {sorted(mq)} tokens {sorted(float(v) for v in bpr.values())}')
        for b,v in LAY['breakpoint'].items():
            n=LAY['columns'][b];pre='sg-col-' if not v else f'sg-col-{b}-'
            scope=body.split('@media')[0] if not v else mq.get(float(v),'')
            have=sorted(int(i) for i in re.findall(rf'\.{pre}(\d+)\s*\{{\s*grid-column:\s*span \1;',scope))
            rule(f'{name}: {b} spans 1 to {n} exactly, inside its own query',have==list(range(1,n+1)),f'found {have}')
        rule(f'{name}: no span class past the column count of its breakpoint',not any(int(i)>LAY['columns'][b] for b in LAY['breakpoint'] for i in re.findall(rf'\.sg-col-{"" if b=="phone" else b+"-"}(\d+)\b',re.sub(r'@media.*','',body,flags=re.S) if b=='phone' else mq.get(float(LAY['breakpoint'][b]),''))),'a span wider than the grid')
        rule(f'{name}: grid columns come from --layout-columns',bool(re.search(r'grid-template-columns:\s*repeat\(var\(--layout-columns\)',body)))
        rule(f'{name}: container margin comes from --layout-margin',bool(re.search(r'padding-inline:\s*var\(--layout-margin\)',body)))
        rule(f'{name}: container width comes from --layout-max',bool(re.search(r'max-width:\s*var\(--layout-max\)',body)))
        rule(f'{name}: gutter comes from --layout-gutter',len(re.findall(r'gap:\s*var\(--layout-gutter\)',body))==2)
        rule(f'{name}: sg-page clears the nav from tokens (space-16 + control-lg + gap)',bool(re.search(r'\.sg-page\s*\{\s*padding-block:\s*calc\(var\(--space-16\) \+ var\(--control-lg\) \+ var\(--space-\d+\)\)',body)))
        rule(f'{name}: sg-readable is capped in rem and centred',bool(re.search(r'\.sg-readable\s*\{[^}]*max-width:\s*[\d.]+rem;[^}]*margin-inline:\s*auto',body)))
        rule(f'{name}: sg-stack and sg-pair gaps are space tokens',len(re.findall(r'\.sg-(?:stack|pair)[a-z-]*\s*\{[^}]*gap:\s*var\(--space-\d+\)',body))>=3)
        rule(f'{name}: sg-pair is one column on phone and two from the tablet query',bool(re.search(r'\.sg-pair\s*\{[^}]*grid-template-columns:\s*minmax\(0, 1fr\)',body)) and 'repeat(2, minmax(0, 1fr))' in mq.get(48.0,''))
        rule(f'{name}: sg-actionbar is sticky on the sticky layer and stacks primary first on phone',bool(re.search(r'\.sg-actionbar\s*\{[^}]*position: sticky;[^}]*z-index: var\(--layer-sticky\);[^}]*flex-direction: column-reverse',body)))
        rule(f'{name}: sg-actionbar goes to a row from the tablet query',bool(re.search(r'\.sg-actionbar\s*\{\s*flex-direction: row',mq.get(48.0,''))))
        rule(f'{name}: grid children can shrink (min-width 0)',bool(re.search(r'\.sg-grid > \* \{ min-width: 0',body)))
    if name=='button':rule(f'{name}: focus ring uses the focus token','outline: 2px solid var(--focus-ring)' in body)
    if name=='button':
        R=T['rules']['contrast']
        for tn,th in T['themes'].items():
            for md in ('dark','light'):
                m=T['mode'][md];nb=th['neutral'];st={k:hx(v) for k,v in T['state'][md].items()}
                col=lambda k:hx(m[k] if '.' in m[k] else f'{nb}.{m[k]}')
                bases=[(col('bg.page'),'page'),(col('bg.card'),'card')]
                grounds=bases+[(over(st[k],b0),f'{n} {k}') for k in ('hover','pressed') for b0,n in bases]
                for on,onn in grounds:
                    need=R['pressed'] if 'pressed' in onn else R['text']
                    c1=cr(col('text.primary'),on);c2=cr(hx(T['status'][md]['danger']),on)
                    rule(f'{name}: {tn}/{md} secondary and ghost label on {onn}',c1>=need,f'{c1:.2f}')
                    rule(f'{name}: {tn}/{md} danger label and border on {onn}',c2>=need,f'{c2:.2f}')
dirs=[pathlib.Path(a) for a in sys.argv[1:]] or sorted(p for p in here.iterdir() if p.is_dir() and p.name!='base' and not p.name.startswith(('_','.')) and ((p/'spec.json').exists() or any(p.glob('*.css')) or any(p.glob('*.js'))))
for d in dirs: check_component(d)
if len(sys.argv)==1 and (here/'base'/'base.js').exists() and (root/'packages'/'css'/'package.json').exists():
    for n in ('base','choice','button','tabs','segmented','tag','accordion'):
        rule(f'{n}: has a forced-colors block','@media (forced-colors: active)' in (here/n/f'{n}.css').read_text())
    rule('component scripts use no random ids',not [f.name for f in here.glob('*/*.js') if 'Math.random' in f.read_text()],'use Singularity.uid')
    _v=re.search(r'S\.version = "([^"]+)"',(here/'base'/'base.js').read_text())
    _pv=json.load(open(root/'packages'/'css'/'package.json'))['version']
    rule('Singularity.version matches the package version',bool(_v) and _v.group(1)==_pv,f'{_v.group(1) if _v else None} vs {_pv}')
    _spec=json.load(open(root/'components'/'layout'/'spec.json'))
    rule('layout uses neutral device wording',not re.search(r'Ap'+r'ple|iPhone|iPad|MacBook',json.dumps(_spec)),'device widths')
ok=sum(1 for r in rows if r[1])
print(f'{ok}/{len(rows)} component checks pass')
for n,o,d in rows:
    if not o:print(f'FAIL {n}\t{d}')
sys.exit(0 if ok==len(rows) else 1)
