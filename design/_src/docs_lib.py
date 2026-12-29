import json,pathlib,html
ROOT=pathlib.Path(__file__).resolve().parents[1]
MARK='<svg viewBox="0 0 64 64" fill="currentColor" aria-hidden="true"><path d="M 0.8 33.3 C 4.3 34 7.5 35 10.2 35 C 18.2 35 27.84 34.8 30.4 34.4 C 25.9 33.2 15.38 32.1 15.88 28.5 A 16.5 16.5 0 0 1 47.12 25.4 L 54.03 25.4 A 23 23 0 0 0 9 31.6 C 8.95 32.9 5.5 33.3 0.8 33.3ZM 63.2 30.7 C 59.7 30 56.5 29 53.8 29 C 45.8 29 36.16 29.2 33.6 29.6 C 38.1 30.8 48.62 31.9 48.12 35.5 A 16.5 16.5 0 0 1 16.88 38.6 L 9.97 38.6 A 23 23 0 0 0 55 32.4 C 55.05 31.1 58.5 30.7 63.2 30.7Z"/></svg>'
V='?v=53'
SHORT={'button':'Button','choice':'Choice','field':'Field','tag':'Tag','tooltip':'Tooltip','breadcrumbs':'Breadcrumbs','card':'Card','pagination':'Pagination','segmented':'Segmented control','select':'Select','tabs':'Tabs','toast':'Toast','tokenfield':'Token field','footer':'Footer','modal':'Modal','nav':'Nav','sidenav':'Side nav','datepicker':'Date picker','layout':'Layout'}
PAGES=ROOT/'_pages'
(PAGES/'frag').mkdir(parents=True,exist_ok=True);(PAGES/'stub').mkdir(parents=True,exist_ok=True)
def _specs():
    raw=(ROOT/'dist'/'components.js').read_text();return json.loads(raw[raw.index('=')+1:raw.rindex(';')])
FOUND=[('type','Type'),('space','Space'),('radius','Radius'),('elevation','Elevation'),('colour','Colour'),('themes','Themes'),('controls','Controls and motion'),('logo','Logo'),('rules','Rules')]
STD=[('forms','Forms and validation'),('navigation','Navigation'),('overlays','Overlays'),('modal','Modal guidelines'),('feedback','Feedback and states'),('layout','Layout grid'),('responsive','Responsive and touch')]
def route_of(side,cur):
    s=side or cur
    if s.startswith('c-'):return 'components/'+s[2:]
    if s.startswith('standards-'):return 'standards/'+s[10:]
    if s.startswith('f-'):return 'foundations/'+s[2:]
    return {'agents':'build-with-ai','changed':'what-changed'}.get(s,s)
def sidenav_app():
    S=_specs()
    def a(route,label):return f'<li><a class="sg-sidenav__link" href="#/{route}" data-route="{route}">{label}</a></li>'
    comps=a('components','Overview')
    for l,name in (('atom','Atoms'),('molecule','Molecules'),('organism','Organisms')):
        comps+=f'<li class="sg-sidenav__label">{name}</li>'+''.join(a('components/'+k,SHORT.get(k,sp.get('title',k))) for k,sp in S.items() if sp.get('level')==l)
    std=''.join(a('standards/'+k,t) for k,t in STD)
    def grp(g,title,items):return f'<details class="sg-sidenav__group" data-group="{g}"><summary class="sg-sidenav__summary">{title}</summary><ul class="sg-sidenav__list">{items}</ul></details>'
    return f'''<nav class="sg-sidenav" aria-label="Design system"><a class="sg-sidenav__brand" href="#/">{MARK}<span>Singularity</span></a><button type="button" class="sg-sidenav__toggle" aria-expanded="false" aria-controls="sg-side-tree">Menu <span class="sg-sidenav__current">Introduction</span></button><div class="sg-sidenav__tree" id="sg-side-tree">
<a class="sg-sidenav__top" href="#/introduction" data-route="introduction">Introduction</a>
{grp('foundations','Foundations',''.join(a('foundations/'+k,t) for k,t in FOUND))}
{grp('components','Components',comps)}
{grp('standards','Standards',std)}
<a class="sg-sidenav__top" href="#/build-with-ai" data-route="build-with-ai">Build with AI</a>
<a class="sg-sidenav__top" href="#/what-changed" data-route="what-changed">What changed</a>
</div></nav>'''
def slim_footer():
    return f'''<footer class="sg-footer sg-footer--slim"><a class="sg-footer__logo" href="#/">{MARK}<span>Singularity</span></a><div class="sg-footer__legal"><span>A personal project by Piyush Modi. Not affiliated with any company or product of the same name.</span><span>Hero render: NASA Goddard Space Flight Center, Jeremy Schnittman (SVS 13326).</span><span>v0.1 draft</span></div></footer>'''
def crumbs(items):
    out=[]
    for i,(t,h) in enumerate(items):
        if i==len(items)-1:out.append(f'<li class="sg-crumbs__item" aria-current="page">{t}</li>')
        elif h:out.append(f'<li class="sg-crumbs__item"><a class="sg-crumbs__link" href="{h}">{t}</a></li>')
        else:out.append(f'<li class="sg-crumbs__item">{t}</li>')
    return f'<nav class="sg-crumbs" aria-label="Breadcrumb"><ol class="sg-crumbs__list">{"".join(out)}</ol></nav>'
SWITCH=''
def page(title,cur,body,*,depth='ds',crumb=None,head_extra='',scripts='',desc='',side=None):
    route=route_of(side,cur)
    json.dump({'route':route,'title':title,'desc':desc,'body':body,'head':head_extra,'scripts':scripts},open(PAGES/'frag'/(route.replace('/','__')+'.json'),'w'))
    return ''
def viewer_section(k):
    return f'<section class="sec" id="viewer"><div class="wrap"><div class="sec__head"><h2>Viewer</h2></div><div data-viewer="{k}"></div></div></section>'
