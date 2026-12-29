import re,html,itertools,random
from html.parser import HTMLParser
PH=re.compile(r'\{([A-Za-z_][\w-]*)\}')
VOID={'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr'}
def _match(cond,vals):
    return all(str(vals.get(k,'')) in [str(x) for x in (v if isinstance(v,list) else [v])] for k,v in (cond or {}).items())
def values(v,sel):
    vals={}
    for c in v['controls']:
        if c.get('type')!='text':
            i=sel.get(c['id'],c.get('default',0));o=c['options'][i if 0<=i<len(c['options']) else 0];vals.update(o.get('set',{}))
    for c in v['controls']:
        if c.get('type')=='text':vals[c['id']]=sel.get(c['id'],vals.get(c['id'],c.get('default','')))
    return vals
def settle(v,sel):
    sel=dict(sel)
    for _ in range(12):
        vals=values(v,sel);changed=False
        for c in v['controls']:
            if c.get('type')=='text':continue
            vis=[n for n,o in enumerate(c['options']) if _match(o.get('when'),vals)]
            if vis and sel.get(c['id'],c.get('default',0)) not in vis:sel[c['id']]=vis[0];changed=True
        if not changed:break
    return sel
def control_visible(c,vals):return _match(c.get('when'),vals)
def tidy(h):
    def tag(m):
        t=m.group(0)
        t=re.sub(r'\s+data-[\w-]+=""','',t)
        t=re.sub(r'(class=")([^"]*)(")',lambda x:x.group(1)+' '.join(x.group(2).split())+x.group(3),t)
        t=re.sub(r'\s+',' ',t);t=re.sub(r'\s+(/?>)$',r'\1',t);t=re.sub(r'^(<[\w-]+)\s+(/?>)',r'\1\2',t)
        return t
    return re.sub(r'<[A-Za-z][^<>]*>',tag,h)
def render(v,sel):
    sel=settle(v,sel);vals=values(v,sel)
    texts={c['id'] for c in v['controls'] if c.get('type')=='text'}
    safe={k:(html.escape(str(x),quote=True) if k in texts else str(x)) for k,x in vals.items()}
    fill=lambda t:PH.sub(lambda m:safe.get(m.group(1),m.group(0)),t)
    safe={k:(x if k in texts else fill(x)) for k,x in safe.items()}
    return tidy(fill(v['template']))
def caption(v,sel):
    sel=settle(v,sel);vals=values(v,sel);return PH.sub(lambda m:str(vals.get(m.group(1),m.group(0))),v.get('caption',''))
class _Bal(HTMLParser):
    def __init__(s):super().__init__();s.stack=[];s.err=[]
    def handle_starttag(s,t,a):
        if t not in VOID:s.stack.append(t)
    def handle_endtag(s,t):
        if t in VOID:return
        if s.stack and s.stack[-1]==t:s.stack.pop()
        else:s.err.append(f'unbalanced </{t}>')
def balanced(h):
    p=_Bal();p.feed(h);p.close();return p.err+([f'unclosed <{t}>' for t in p.stack] if p.stack else [])
def selections(v,cap=4000,seed=1):
    ctrls=[c for c in v['controls'] if c.get('type')!='text']
    sizes=[len(c['options']) for c in ctrls];total=1
    for s in sizes:total*=s
    ids=[c['id'] for c in ctrls]
    if total<=cap:
        for combo in itertools.product(*[range(s) for s in sizes]):yield dict(zip(ids,combo))
    else:
        yield {}
        for c in ctrls:
            for n in range(len(c['options'])):yield {c['id']:n}
        r=random.Random(seed)
        for _ in range(cap//4):yield {c['id']:r.randrange(len(c['options'])) for c in ctrls}
def validate(spec,name=None):
    """Return a list of problems with spec['viewer']; empty means valid and every template renders."""
    errs=[];v=spec.get('viewer')
    if not isinstance(v,dict):return ['no viewer block']
    t=v.get('template')
    if not isinstance(t,str) or not t.strip():errs.append('template is missing')
    cs=v.get('controls')
    if not isinstance(cs,list) or not cs:errs.append('controls is missing or empty')
    if errs:return errs
    if v.get('stage') not in (None,'overlay'):errs.append('stage must be "overlay" or absent')
    if 'stageHeight' in v and not (isinstance(v['stageHeight'],int) and 80<=v['stageHeight']<=900):errs.append('stageHeight must be an integer from 80 to 900')
    ids=set();keys=set()
    for c in cs:
        cid=c.get('id')
        if not cid or not isinstance(cid,str):errs.append('a control has no id');continue
        if cid in ids:errs.append(f'duplicate control id {cid}')
        ids.add(cid)
        if not c.get('label'):errs.append(f'control {cid} has no label')
        if c.get('type')=='text':
            if 'default' not in c:errs.append(f'text control {cid} has no default')
            keys.add(cid)
        else:
            os_=c.get('options')
            if not isinstance(os_,list) or len(os_)<2:errs.append(f'control {cid} needs at least 2 options');continue
            for o in os_:
                if not o.get('label') or not isinstance(o.get('set'),dict):errs.append(f'control {cid} has an option without label or set')
                else:keys|=set(o['set'])
    for c in cs:
        for o in c.get('options',[]):
            for k in (o.get('when') or {}):
                if k not in keys:errs.append(f'when refers to unknown key {k}')
        for k in (c.get('when') or {}):
            if k not in keys:errs.append(f'when refers to unknown key {k}')
    if errs:return errs
    used=set(PH.findall(t))|set(PH.findall(v.get('caption','')));missing=sorted(used-keys)
    if missing:errs.append('placeholders no control provides: '+', '.join(missing))
    cls=spec.get('class')
    if cls and cls not in t:errs.append(f'template never uses the class {cls}')
    if errs:return errs
    seen=0
    for sel in selections(v):
        out=render(v,sel);seen+=1
        left=PH.findall(out)+PH.findall(caption(v,sel))
        if left:errs.append('unresolved '+','.join(sorted(set(left)))+f' for {sel}');break
        if re.search(r'[{}]',re.sub(r'style="[^"]*"','',out)):errs.append(f'stray brace in output for {sel}');break
        b=balanced(out)
        if b:errs.append(f'{b[0]} for {sel}');break
    return errs
