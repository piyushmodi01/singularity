import re,sys,json,pathlib
from html.parser import HTMLParser
root=pathlib.Path(__file__).resolve().parent.parent
css=(root/'design/dist/singularity.css').read_text()
known=set(re.findall(r'\.(sg-[a-z0-9_-]+)',css))
tokens=set(re.findall(r'(--[a-z0-9-]+):',(root/'tokens/dist/tokens.css').read_text()))
class P(HTMLParser):
    def __init__(s):
        super().__init__();s.tags=[];s.labels=set();s.issues=[];s.h1=0;s.links=[];s.inputs=[];s.stack=[];s.style=[];s.in_style=False;s.text_in={}
    def handle_starttag(s,tag,attrs):
        a=dict(attrs);s.tags.append((tag,a,s.getpos()[0]));s.stack.append(tag)
        if tag=='h1':s.h1+=1
        if tag=='style':s.in_style=True
        if tag=='label' and a.get('for'):s.labels.add(a['for'])
    def handle_endtag(s,tag):
        if tag=='style':s.in_style=False
        if s.stack:s.stack.pop()
    def handle_data(s,d):
        if s.in_style:s.style.append(d)
def lint(path,responsive=False):
    src=pathlib.Path(path).read_text();p=P();p.feed(src);out=[]
    def bad(rule,line,msg):out.append((rule,line,msg))
    for tag,a,line in p.tags:
        for c in (a.get('class') or '').split():
            if c.startswith('sg-') and c not in known:bad('unknown-class',line,f'{c} is not in singularity.css')
        st=a.get('style','')
        if re.search(r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(',st):bad('raw-colour',line,'inline style uses a raw colour; use a var(--token)')
        for m in re.findall(r'(?<![\w.-])(\d+(?:\.\d+)?)px',re.sub(r'var\([^)]*\)','',st)):
            if m not in('0','1','2'):bad('raw-px',line,f'inline style uses {m}px; use a space or control token')
        for v in re.findall(r'var\((--[a-z0-9-]+)',st):
            if v not in tokens and not v.startswith('--sg-'):bad('unknown-token',line,f'{v} is not a token')
        if tag=='input' and a.get('type','text') not in('hidden','submit','button','checkbox','radio') or tag in('textarea','select'):
            if not(a.get('id') in p.labels or a.get('aria-label') or a.get('aria-labelledby')):bad('unlabelled-field',line,f'<{tag}> has no label (for/id, aria-label)')
            if 'sg-field__input' in (a.get('class') or '') and tag in('input','textarea') and a.get('placeholder')!=' ':bad('field-placeholder',line,'sg-field__input needs placeholder=" " for the floating label (never a real placeholder)')
        if tag in('input',) and a.get('type') in('checkbox','radio') and not(a.get('id') in p.labels or a.get('aria-label')):
            pass
        if tag=='img' and 'alt' not in a:bad('img-alt',line,'<img> has no alt')
        if tag=='button' and 'sg-btn--icon' in (a.get('class') or '') and not a.get('aria-label'):bad('icon-button-name',line,'icon-only button needs aria-label')
        if tag=='div' and ('onclick' in a):bad('div-click',line,'use a real button or a for clicks')
        if 'data-sg-oneoff' in a:bad('one-off',line,'one-off marker: '+a['data-sg-oneoff']+' (needs design-system owner review)')
    css_text=''.join(p.style)
    for m in re.findall(r'#[0-9a-fA-F]{3,8}\b|rgba?\(',css_text):bad('raw-colour',0,f'<style> uses raw colour {m}')
    if p.h1!=1:bad('one-h1',0,f'page has {p.h1} h1 (needs exactly 1)')
    if 'singularity.css' not in src or 'tokens.css' not in src:bad('missing-stylesheets',0,'page must load tokens.css and singularity.css')
    if re.search(r'class="[^"]*sg-modal[ "]',src) and 'sg-modal__title' not in src:bad('modal-title',0,'modal without sg-modal__title')
    if responsive:
        if not re.search(r'<meta[^>]+name="viewport"',src):bad('viewport',0,'missing viewport meta')
        for tag,a,line in p.tags:
            if 'sg-btn--sm' in (a.get('class') or '') and 'sg-btn--primary' in (a.get('class') or '') and 'data-demo' not in a:bad('touch-target',line,'primary sm button (32) is below the touch minimum; use md or lg')
            if a.get('data-sg-tooltip') and not (a.get('aria-label') or tag in('button','a')):bad('tooltip-only',line,'tooltip on a non-interactive element: touch users cannot reach it')
            for w in re.findall(r'(?:^|;)\s*(?:min-)?width:\s*(\d+)px',a.get('style','')):
                if int(w)>360:bad('fixed-width',line,f'fixed width {w}px will overflow on phones')
        for m in re.finditer(r'([^{}]+):hover\s*\{',css_text):
            before=css_text[:m.start()]
            if '@media (hover: hover)' not in before[-200:] and '@media (hover:hover)' not in before[-200:]:bad('hover-only',0,f'{m.group(1).strip()[:40]}:hover outside a hover media query')
    return out
if __name__=='__main__':
    args=[a for a in sys.argv[1:] if not a.startswith('--')];resp='--responsive' in sys.argv
    bad=0
    for f in args:
        r=lint(f,resp);print(f'{f}: {len(r)} issue(s)')
        for rule,line,msg in r:print(f'  [{rule}] line {line}: {msg}')
        bad+=len(r)
    sys.exit(1 if bad else 0)
