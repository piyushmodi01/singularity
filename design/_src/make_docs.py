import json,pathlib,html,sys,re
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from docs_lib import *
from showcase import showcase
D=PAGES/'stub'
raw=(ROOT/'dist'/'components.js').read_text();S=json.loads(raw[raw.index('=')+1:raw.rindex(';')])
VOID={'input','br','img','hr','meta','link','path','circle','line','rect','use'}
def pretty(h):
    toks=[t for t in re.split(r'(<[^>]+>)',h) if t.strip()]
    out=[];ind=0;i=0
    while i<len(toks):
        t=toks[i]
        if t.startswith('</'):
            ind=max(0,ind-1);out.append('  '*ind+t)
        elif t.startswith('<'):
            name=re.match(r'<([a-zA-Z0-9]+)',t).group(1).lower()
            selfc=t.endswith('/>') or name in VOID
            if not selfc and i+2<len(toks) and not toks[i+1].startswith('<') and toks[i+2].startswith('</'):
                out.append('  '*ind+t+toks[i+1].strip()+toks[i+2]);i+=3;continue
            out.append('  '*ind+t)
            if not selfc:ind+=1
        else:out.append('  '*ind+t.strip())
        i+=1
    return '\n'.join(out)
def code(h):
    return f'<details class="code"><summary>Code</summary><button type="button" class="sg-btn sg-btn--ghost sg-btn--sm" data-copy>Copy</button><pre tabindex="0"><code>{html.escape(pretty(h))}</code></pre></details>'
def li(items):return ''.join(f'<li>{html.escape(x)}</li>' for x in items)
def comp_page(k,s):
    ex=''
    for e in s.get('examples',[]):
        cls='stage'+(' stage--contain' if s.get('contain') else '')+(' '+s['stageClass'] if s.get('stageClass') else '')
        mh=f' style="min-height:{s["minHeight"]}"' if s.get('minHeight') else ''
        ex+=f'<div class="ex"><h3>{html.escape(e["title"])}</h3><div class="{cls}"{mh}>{e["html"]}</div>{code(e["html"])}</div>'
    note='<p class="note">Links in examples do not navigate.</p>' if any('href=' in e['html'] for e in s.get('examples',[])) else ''
    props=''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>' for a,b,c in s.get('props',[]))
    kb=''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>' for a,b in s.get('keyboard',[]))
    toks=''.join(f'<span>{t}</span>' for t in s['tokens'])
    nsel=len(s.get('selectors',[]))
    hv=bool(s.get('viewer'))
    viewer_link='<a class="sg-subnav__link" href="#viewer" aria-current="true">Viewer</a>' if hv else ''
    ex_cur='' if hv else ' aria-current="true"'
    viewer_sec=viewer_section(k) if hv else ''
    body=f'''<div class="wrap head">{crumbs([('Home','#/'),('Components','#/components'),(s['level'].title()+'s','#/components/'+s['level']+'s'),(SHORT.get(k,s['title']),'')])}
<h1>{html.escape(s['title'])}</h1><p class="lead">{html.escape(s['summary'])}</p>
<div class="statrow"><span>{s['level']}</span><span>{len(s['tokens'])} tokens</span><span>{nsel} required selectors checked</span></div>{"" if hv else showcase(k)}</div>
<nav class="sg-subnav" aria-label="On this page" data-sg-spy>{viewer_link}<a class="sg-subnav__link" href="#examples"{ex_cur}>Examples</a><a class="sg-subnav__link" href="#usage">Usage</a><a class="sg-subnav__link" href="#keyboard">Keyboard</a><a class="sg-subnav__link" href="#a11y">Accessibility</a><a class="sg-subnav__link" href="#props">Props</a><a class="sg-subnav__link" href="#tokens">Tokens</a></nav>
{viewer_sec}<section class="sec" id="examples"><div class="wrap"><div class="sec__head"><h2>Examples</h2></div>{note}{ex}</div></section>
<section class="sec" id="usage"><div class="wrap"><h2>Usage</h2><div class="cols"><div class="sg-card do"><b>Do</b><ul>{li(s.get('do',[]))}</ul></div><div class="sg-card dont"><b>Do not</b><ul>{li(s.get('dont',[]))}</ul></div></div><p class="resp"><b>How it adapts.</b> {html.escape(s.get('responsive',''))}</p></div></section>
<section class="sec" id="keyboard"><div class="wrap"><h2>Keyboard</h2><div class="tblwrap" tabindex="0"><table class="tbl"><tr><th>Key</th><th>Behaviour</th></tr>{kb}</table></div></div></section>
<section class="sec" id="a11y"><div class="wrap"><h2>Accessibility</h2><ul class="prose">{li(s.get('a11y',[]))}</ul></div></section>
<section class="sec" id="props"><div class="wrap"><h2>Props and hooks</h2><div class="tblwrap" tabindex="0"><table class="tbl"><tr><th>Name</th><th>Values</th><th>Default</th></tr>{props}</table></div></div></section>
<section class="sec" id="tokens"><div class="wrap"><h2>Tokens it uses</h2><div class="toks">{toks}</div></div></section>'''
    return page(s['title'],'components',body,desc=s['summary'],side='c-'+k)
for k,s in S.items():
    (D/f'{k}.html').write_text(comp_page(k,s))
print('wrote',len(S),'component fragments')
