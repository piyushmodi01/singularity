import re,shutil,subprocess,pathlib,tempfile,json
here=pathlib.Path(__file__).parent
def fails(d):
    r=subprocess.run(['python3',str(here/'check_components.py'),str(d)],capture_output=True,text=True)
    return {l[5:].split('\t')[0] for l in r.stdout.splitlines() if l.startswith('FAIL ')},('Traceback' in r.stderr)
def caught(base,d):
    new,tb=fails(d);return bool(new-base) and not tb
def baseline(comp):
    return fails(here/comp)[0]
src=(here/'button/button.css').read_text()
muts=[
 ('raw hex colour',lambda c:c.replace('color: var(--text-on-primary);','color: #ffffff;')),
 ('raw radius px',lambda c:c.replace('border-radius: var(--radius-full);','border-radius: 12px;',1)),
 ('ghost hover removed',lambda c:re.sub(r'\.sg-btn--ghost:hover,\n\.sg-btn--ghost\[data-state="hover"\][^\n]*\n','',c)),
 ('focus rule removed',lambda c:re.sub(r'\.sg-btn:focus-visible,[^}]*\}','',c)),
 ('undefined token',lambda c:c.replace('var(--status-danger);','var(--color-brand);',1)),
 ('disabled removed',lambda c:re.sub(r'\.sg-btn\[disabled\][^}]*\}','',c)),
 ('loading removed',lambda c:c.replace('aria-busy','aria-x')),
 ('lg height raw',lambda c:c.replace('height: var(--control-lg);','height: 50px;')),
 ('reduced motion removed',lambda c:c.split('@media (prefers-reduced-motion')[0]),
 ('secondary pressed removed',lambda c:re.sub(r'\.sg-btn--secondary:active,\n\.sg-btn--secondary\[data-state="pressed"\][^\n]*\n','',c)),
 ('rgb literal',lambda c:c.replace('background: var(--state-hover);','background: rgb(255 255 255 / 8%);',1)),
 ('glow on touch too',lambda c:c.replace('@media (hover: hover) and (pointer: fine) {','@media all {')),
 ('glow shown under reduced motion',lambda c:c.replace('  .sg-btn--primary::before { display: none; }','')),
 ('glow snaps home',lambda c:c.replace('--sg-mx var(--duration-glide) var(--easing), --sg-my var(--duration-glide) var(--easing)','color var(--duration-fast) var(--easing)')),
 ('glow above the label',lambda c:c.replace('z-index: -1;','z-index: 1;')),
 ('primary hover rule deleted but its glow rule kept',lambda c:c.replace('.sg-btn--primary:hover,\n',''  ,1)),
 ('primary forced hover deleted',lambda c:c.replace('.sg-btn--primary[data-state="hover"] {','.sg-btn--primary[data-x="hover"] {',1) if '.sg-btn--primary[data-state="hover"] {' in c else re.sub(r'\.sg-btn--primary\[data-state="hover"\]','.sg-btn--primary[data-x="hover"]',c,count=1)),
 ('danger real hover deleted',lambda c:re.sub(r'\.sg-btn--danger:hover,?\n?','',c,count=1)),
 ('danger pressed deleted',lambda c:re.sub(r'\.sg-btn--danger:active,\n\.sg-btn--danger\[data-state="pressed"\][^\n]*\n','',c)),
 ('focus outline off-token',lambda c:c.replace('outline: 2px solid var(--focus-ring);','outline: 1px solid red;')),
]
BB=baseline('button');nc=0
for name,f in muts:
    tmp=pathlib.Path(tempfile.mkdtemp())/'button';tmp.mkdir()
    (tmp/'spec.json').write_text((here/'button/spec.json').read_text());(tmp/'button.css').write_text(f(src))
    ok=caught(BB,tmp)
    nc+=ok;print(('CAUGHT ' if ok else 'MISSED ')+name)
print(f'{nc}/{len(muts)} seeded violations caught')

more=[
 ('tag','raw hex colour',lambda c:c.replace('color: var(--text-primary);','color: #eeeeee;',1)),
 ('tag','focus rule removed',lambda c:re.sub(r'button\.sg-tag:focus-visible,\na\.sg-tag:focus-visible,\n\.sg-tag\[data-state="focus"\]\s*\{[^}]*\}','',c)),
 ('tag','selected state removed',lambda c:c.replace('aria-pressed="true"','aria-x="true"')),
 ('field','error state removed',lambda c:c.replace('[data-invalid="true"]','[data-x="true"]')),
 ('field','raw radius',lambda c:c.replace('border-radius: var(--radius-10);','border-radius: 9px;',1)),
 ('field','focus ring off-token',lambda c:c.replace('outline: 2px solid var(--focus-ring);','outline: 2px solid blue;',1)),
 ('choice','indeterminate state removed',lambda c:c.replace(':indeterminate',':x-indeterminate')),
 ('choice','undefined token',lambda c:c.replace('var(--fill-primary)','var(--fill-brand)',1)),
 ('modal','scrim token removed',lambda c:c.replace('var(--state-scrim)','rgba(0,0,0,.5)')),
 ('modal','raw z-index token',lambda c:c.replace('var(--layer-modal)','var(--layer-nothing)')),
 ('segmented','reduced motion removed',lambda c:c.split('@media (prefers-reduced-motion')[0]),
 ('tabs','disabled state removed',lambda c:c.replace('[aria-disabled="true"]','[data-x]').replace(':disabled','x')),
 ('toast','danger kind removed',lambda c:c.replace('.sg-toast--danger','.sg-toast--x')),
 ('nav','raw px width',lambda c:c.replace('width: var(--control-md);','width: 44px;',1)),
 ('card','hover removed',lambda c:c.replace(':hover','x-hover')),
 ('tooltip','!important added',lambda c:c.replace('opacity: 0;','opacity: 0 !important;',1)),
 ('layout','tablet breakpoint drifts from tokens (48rem to 50rem)',lambda c:c.replace('@media (min-width: 48rem)','@media (min-width: 50rem)')),
 ('layout','span wider than the tablet grid (sg-col-tablet-9)',lambda c:c.replace('.sg-col-tablet-8 { grid-column: span 8; }','.sg-col-tablet-8 { grid-column: span 8; }\n  .sg-col-tablet-9 { grid-column: span 9; }')),
 ('layout','raw px container margin',lambda c:c.replace('padding-inline: var(--layout-margin);','padding-inline: 20px;')),
 ('layout','columns hard-coded instead of --layout-columns',lambda c:c.replace('repeat(var(--layout-columns), minmax(0, 1fr))','repeat(12, minmax(0, 1fr))')),
 ('layout','wide breakpoint block removed',lambda c:c.split('@media (min-width: 90rem)')[0]),
 ('layout','ad hoc page query at 55rem',lambda c:c+'@media (min-width: 55rem) { .sg-col-5 { grid-column: span 5; } }\n'),
 ('layout','page clearance raw px',lambda c:c.replace('var(--space-16) + var(--control-lg)','64px')),
 ('layout','readable column in px',lambda c:c.replace('max-width: 40rem;','max-width: 640px;')),
 ('layout','pair gap raw px',lambda c:c.replace('gap: var(--space-20) var(--space-16);','gap: 20px;')),
 ('layout','pair stays one column on tablet',lambda c:c.replace('repeat(2, minmax(0, 1fr))','minmax(0, 1fr)')),
 ('layout','action bar not sticky',lambda c:c.replace('position: sticky;','position: relative;')),
 ('layout','action bar off the layer token',lambda c:c.replace('z-index: var(--layer-sticky);','z-index: 5;')),
 ('layout','action bar row on phone (primary last)',lambda c:c.replace('flex-direction: column-reverse;','flex-direction: row;')),
 ('layout','raw gutter px',lambda c:c.replace('column-gap: var(--layout-gutter);','column-gap: 24px;')),
 ('modal','ad hoc width query (39.99rem to 43.99rem)',lambda c:c.replace('max-width: 39.99rem','max-width: 43.99rem',1)),
]
mc=0
for comp,name,f in more:
    s2=(here/comp/f'{comp}.css').read_text();tmp=pathlib.Path(tempfile.mkdtemp())/comp;tmp.mkdir()
    (tmp/'spec.json').write_text((here/comp/'spec.json').read_text());mut=f(s2)
    if mut==s2:print(f'NOOP   {comp}: {name}');continue
    (tmp/f'{comp}.css').write_text(mut)
    ok=caught(baseline(comp),tmp);mc+=ok;print(('CAUGHT ' if ok else 'MISSED ')+f'{comp}: {name}')
print(f'{mc}/{len(more)} seeded violations caught on other components')

import shutil,json
T0=json.load(open(here.parent/'tokens/tokens.json'))
def tmut(name,fn):
    d=pathlib.Path(tempfile.mkdtemp())/'tokens';(d/'dist').mkdir(parents=True)
    shutil.copy(here.parent/'tokens/check.py',d/'check.py')
    tj=json.loads(json.dumps(T0));css=(here.parent/'tokens/dist/tokens.css').read_text()
    css2=fn(tj,css)
    (d/'tokens.json').write_text(json.dumps(tj,indent=1));(d/'dist/tokens.css').write_text(css2)
    r=subprocess.run(['python3',str(d/'check.py')],capture_output=True,text=True)
    ok=r.returncode!=0 and 'Traceback' not in r.stderr
    print(('CAUGHT ' if ok else 'MISSED ')+'tokens: '+name);return ok
def _m1(t,c):return t,c.replace('@media (min-width: 48rem)','@media (min-width: 49rem)')
def _m2(t,c):t['shape']['layout']['margin']['phone']=18;return t,c
def _m3(t,c):t['shape']['layout']['devices'][3]['breakpoint']='phone';return t,c
def _m4(t,c):t['shape']['layout']['columns']['tablet']=6;return t,c
def _m5(t,c):return t,c.replace('--layout-gutter: var(--space-24);','--layout-gutter: var(--space-20);',1)
tm=[('generated css breakpoint drifts from tokens.json',_m1),('margin not on the space scale',_m2),('device mapped to the wrong breakpoint',_m3),('tablet columns 6 (not 4, 8 or 12)',_m4),('generated gutter differs from tokens.json',_m5)]
tc=0
for n,f in tm:
    def fn(t,c,f=f):
        t2,c2=f(t,c);return c2
    tc+=tmut(n,fn)
print(f'{tc}/{len(tm)} seeded violations caught on layout tokens')

def _m6(t,c):t['mode']['light']['text.muted']='400';return t,c
def _m7(t,c):t['mode']['dark']['bg.card']='950';return t,c
def _m8(t,c):t['primitives']['white']['a14']='rgba(255,255,255,.4)';return t,c
def _m9(t,c):t['state']['dark']['hover']='rgba(255,255,255,.08)';return t,c
def _m10(t,c):del t['primitives']['red']['300'];return t,c
def _m11(t,c):t['primitives']['red']['400'],t['primitives']['red']['500']=t['primitives']['red']['500'],t['primitives']['red']['400'];return t,c
def _m12(t,c):t['status']['dark']['danger']='rose.450';return t,c
def _m13(t,c):t['mode']['dark']['text.disabled']='300';return t,c
tm2=[('light muted text too pale on hover and pressed grounds',_m6),('card fill the same as the page (dark)',_m7),('pressed overlay so strong that text fails 3:1',_m8),('raw rgba in a semantic value',_m9),('hue loses a step',_m10),('hue steps out of lightness order',_m11),('semantic names a missing primitive',_m12),('disabled text under 3:1 (dark)',_m13)]
tc2=0
for n,f in tm2:
    def fn(t,c,f=f):
        t2,c2=f(t,c);return c2
    tc2+=tmut(n,fn)
print(f'{tc2}/{len(tm2)} seeded violations caught on contrast tokens')

def smut(comp,name,fn):
    d=pathlib.Path(tempfile.mkdtemp())/comp;d.mkdir()
    (d/f'{comp}.css').write_text((here/comp/f'{comp}.css').read_text())
    s=json.load(open(here/comp/'spec.json'));fn(s);json.dump(s,open(d/'spec.json','w'))
    ok=caught(baseline(comp),d);print(('CAUGHT ' if ok else 'MISSED ')+f'{comp} spec: {name}');return ok
def _s_surf(s):s['surfaces']=['page','panel']
def _s_noviewer(s):s.pop('viewer')
def _s_ph(s):s['viewer']['template']=s['viewer']['template'].replace('{label}','{lable}',1)
def _s_when(s):s['viewer']['controls'][0]['options'][0]['when']={'nope':['x']}
def _s_one(s):s['viewer']['controls'][0]['options']=s['viewer']['controls'][0]['options'][:1]
def _s_miss(s):
    for o in s['viewer']['controls'][0]['options']:o['set'].pop(next(iter(o['set'])))
def _s_class(s):s['viewer']['template']=s['viewer']['template'].replace(s['class'],'zz')
sm=[('button','surfaces field comes back',_s_surf),('button','viewer block removed',_s_noviewer),('button','viewer placeholder misspelled',_s_ph),('tag','viewer when names an unknown key',_s_when),('tag','viewer control with one option',_s_one),('button','option does not set the placeholder the template uses',_s_miss),('tag','viewer template ignores the component class',_s_class)]
sc=sum(smut(*a) for a in sm)
print(f'{sc}/{len(sm)} seeded violations caught on specs and viewer')

def discover():
    t=pathlib.Path(tempfile.mkdtemp());c=t/'components';(c/'zznew').mkdir(parents=True);(t/'tokens'/'dist').mkdir(parents=True)
    for f in ('check_components.py','viewer_lib.py'):shutil.copy(here/f,c/f)
    shutil.copy(here.parent/'tokens/tokens.json',t/'tokens/tokens.json');shutil.copy(here.parent/'tokens/dist/tokens.css',t/'tokens/dist/tokens.css')
    (c/'zznew'/'zznew.css').write_text('.sg-zz { color: var(--text-primary); }\n')
    r=subprocess.run(['python3',str(c/'check_components.py')],capture_output=True,text=True)
    a='zznew: folder has a spec.json' in r.stdout
    shutil.copy(here/'tag/spec.json',c/'zznew'/'spec.json')
    s=json.load(open(c/'zznew'/'spec.json'));s['component']='zznew';s['class']='sg-zz';s.pop('viewer');json.dump(s,open(c/'zznew'/'spec.json','w'))
    r=subprocess.run(['python3',str(c/'check_components.py')],capture_output=True,text=True)
    b='zznew: viewer block valid and every template renders' in r.stdout
    print(('CAUGHT ' if a else 'MISSED ')+'a new component folder without a spec is picked up');print(('CAUGHT ' if b else 'MISSED ')+'a new component folder without a viewer is picked up')
    return a+b
dc=discover();print(f'{dc}/2 seeded violations caught on auto-discovery')

rr=[
 ('card wider than its stage','.sg-card{width:90rem!important;max-width:none!important}','card'),
 ('button under 24px','.sg-btn{min-height:20px!important;height:20px!important;padding-block:0!important}','button'),
 ('popover pushed off screen','.sg-popover{margin-inline-start:100rem!important}','popover'),
]
rc=0;skipped=False
for name,css,comp in rr:
    r=subprocess.run(['python3',str(here/'check_responsive.py'),'--quick','--inject='+css,comp],capture_output=True,text=True)
    if 'skip browser part' in r.stdout:skipped=True;print('SKIPPED '+name+' (no headless Chrome)');continue
    ok=r.returncode==1 and f'FAIL {comp}' in r.stdout;rc+=ok;print(('CAUGHT ' if ok else 'MISSED ')+f'responsive: {name}')
if not skipped:print(f'{rc}/{len(rr)} seeded violations caught by the responsive check')
