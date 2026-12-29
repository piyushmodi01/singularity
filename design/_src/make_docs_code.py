import re,html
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
