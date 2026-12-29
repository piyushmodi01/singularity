import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
raw=(ROOT/'dist'/'components.js').read_text();S=json.loads(raw[raw.index('=')+1:raw.rindex(';')])
X='<svg class="sg-icon" viewBox="0 0 16 16" fill="none"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
TI='<svg class="sg-icon" viewBox="0 0 16 16" fill="none"><circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5"/><path d="M5.2 8.2l1.9 1.9 3.7-3.9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def item(slot,scale,html):return f'<div class="show__item at-{slot} s{scale}">{html}</div>'
def tag(h,t,rm=False):return f'<span class="sg-tag sg-tag--{h}">{t}'+(f'<button type="button" class="sg-tag__remove" tabindex="-1" aria-label="Remove {t}">{X}</button>' if rm else '')+'</span>'
def field(i,label,val='',err=None):
    f=f'<div class="sg-field"{" data-invalid=\"true\"" if err else ""}><div class="sg-field__control"><input class="sg-field__input" id="sh-{i}" placeholder=" " value="{val}" tabindex="-1"><label class="sg-field__label" for="sh-{i}">{label}</label></div>'
    return f+(f'<div class="sg-field__foot"><p class="sg-field__error">{err}</p></div>' if err else '')+'</div>'
def ex(k,i):
    h=S[k]['examples'][i]['html']
    import re
    return re.sub(r'\bid="([^"]+)"',r'id="sh-\1"',re.sub(r'\b(for|aria-describedby|data-sg-open)="([^"]+)"',lambda m:f'{m.group(1)}="sh-{m.group(2)}"',h))
R={
'button':[('c','2','<button class="sg-btn sg-btn--primary sg-btn--lg" tabindex="-1">Publish</button>'),('l','12','<button class="sg-btn sg-btn--secondary" tabindex="-1">Preview</button>'),('r','12','<button class="sg-btn sg-btn--ghost" tabindex="-1">Cancel</button>'),('bl','1','<button class="sg-btn sg-btn--danger sg-btn--sm" tabindex="-1">Delete</button>'),('tr','1','<button class="sg-btn sg-btn--secondary sg-btn--sm" tabindex="-1">Share</button>')],
'choice':[('c','15','<div class="sg-choice-group"><label class="sg-choice sg-choice--check"><input type="checkbox" class="sg-choice__input" checked tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Email digest</span></label><label class="sg-choice sg-choice--check"><input type="checkbox" class="sg-choice__input" tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Release notes</span></label></div>'),('tr','15','<label class="sg-choice sg-choice--switch"><input type="checkbox" role="switch" class="sg-choice__input" checked tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Notifications</span></label>'),('bl','15','<div class="sg-choice-group"><label class="sg-choice sg-choice--radio"><input type="radio" name="sh-r" class="sg-choice__input" checked tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Comfortable</span></label><label class="sg-choice sg-choice--radio"><input type="radio" name="sh-r" class="sg-choice__input" tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Compact</span></label></div>')],
'field':[('c','15',field(1,'Work email','piyush@company.com')),('tr','1',field(2,'Display name','Piyush')),('bl','1',field(3,'Work email','piyush@','Enter a full address, like name@company.com.')),('br','1',ex('field',1))],
'datepicker':[('c','7',ex('datepicker',5))],
'tag':[('c','2','<div class="row">'+tag('ember','Foundations')+tag('blue','Components')+tag('cyan','Standards')+'</div>'),('bl','15','<div class="row">'+tag('violet','Accessibility',True)+tag('fuchsia','Motion',True)+'</div>'),('tr','15','<div class="row">'+tag('slate','Draft')+tag('blue','Review')+'</div>')],
'tooltip':[('c','15','<div class="stack" style="align-items:center"><span class="sg-tooltip sg-tooltip--static" data-open="true" style="opacity:1;transform:none">Shortcut: press / to search</span><button class="sg-btn sg-btn--secondary" tabindex="-1">Share</button></div>')],
'breadcrumbs':[('c','2',ex('breadcrumbs',1)),('b','12',ex('breadcrumbs',0))],
'card':[('l','12',ex('card',0)),('r','12',ex('card',2))],
'pagination':[('c','15','<nav class="sg-pager" data-total="20" data-page="7"></nav>'),('b','1','<nav class="sg-pager sg-pager--sm" data-total="9" data-page="3"></nav>')],
'segmented':[('c','2','<div class="sg-segmented sg-segmented--lg" aria-label="View"><button type="button" class="sg-segmented__item" role="radio" aria-checked="true" tabindex="-1">List</button><button type="button" class="sg-segmented__item" role="radio" aria-checked="false" tabindex="-1">Grid</button><button type="button" class="sg-segmented__item" role="radio" aria-checked="false" tabindex="-1">Board</button></div>'),('b','1','<div class="sg-segmented sg-segmented--sm" aria-label="Range"><button type="button" class="sg-segmented__item" role="radio" aria-checked="false" tabindex="-1">Day</button><button type="button" class="sg-segmented__item" role="radio" aria-checked="true" tabindex="-1">Week</button><button type="button" class="sg-segmented__item" role="radio" aria-checked="false" tabindex="-1">Month</button></div>')],
'select':[('tl','12',ex('select',0)),('br','12',ex('select',2))],
'tabs':[('c','15',ex('tabs',0))],
'toast':[('tl','12','<div class="sg-toast sg-toast--success" style="animation:none"><span class="sg-toast__icon">'+TI+'</span><div class="sg-toast__body"><p class="sg-toast__title">Saved</p><p class="sg-toast__message">Your changes are live.</p></div></div>'),('br','12','<div class="sg-toast sg-toast--danger" style="animation:none"><span class="sg-toast__icon">'+TI+'</span><div class="sg-toast__body"><p class="sg-toast__title">Upload failed</p><p class="sg-toast__message">Check your connection and try again.</p></div></div>')],
'tokenfield':[('c','15',ex('tokenfield',1).replace('data-sg-tokenfield data-max','data-sg-tokenfield data-filled="true" data-max'))],
'footer':[('c','1',ex('footer',0))],
'modal':[('c','12','<div class="sg-modal__panel" style="animation:none"><div class="sg-modal__header"><div><h2 class="sg-modal__title">Delete this project?</h2><p class="sg-modal__desc">Its 14 pages and all comments are removed for everyone.</p></div></div><div class="sg-modal__footer"><button class="sg-btn sg-btn--secondary" tabindex="-1">Keep project</button><button class="sg-btn sg-btn--danger" tabindex="-1">Delete project</button></div></div>')],
'nav':[('c','1','<div class="show__nav">'+ex('nav',0).replace('sg-btn--primary sg-btn--sm','sg-btn--primary sg-btn--md').replace('position:absolute;top:0;bottom:0;align-items:center','position:static')+'</div>')],
'sidenav':[('c','1',ex('sidenav',0))],
}
def showcase(k):
    items=R.get(k)
    if not items:return ''
    inner=''.join(item(*i) for i in items)
    return f'<div class="show" aria-hidden="true" inert>{inner}</div>'
PS={'footer':'.4','nav':'.7','modal':'.7','card':'.75','tabs':'.8','tokenfield':'.8','sidenav':'.7','breadcrumbs':'.8','toast':'.9','button':'1','pagination':'1','segmented':'1'}
PEEK_FIRST={'button':1,'pagination':0,'segmented':0}
def peek(k):
    items=R.get(k)
    if not items:return ('','1')
    return (items[0][2],PS.get(k,'1'))

ICON='<svg class="sg-icon" viewBox="0 0 16 16" fill="none"><path d="M3 8.5l3 3 7-7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
R['button']=[('c','2','<div class="row"><button class="sg-btn sg-btn--primary" tabindex="-1">Publish</button><button class="sg-btn sg-btn--secondary" tabindex="-1">Preview</button><button class="sg-btn sg-btn--ghost" tabindex="-1">Cancel</button></div>')]
R['choice']=[('c','15','<div class="stack"><label class="sg-choice sg-choice--check"><input type="checkbox" class="sg-choice__input" checked tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Email digest</span></label><label class="sg-choice sg-choice--switch"><input type="checkbox" role="switch" class="sg-choice__input" checked tabindex="-1"><span class="sg-choice__box"></span><span class="sg-choice__label">Notifications</span></label></div>')]
R['field']=[('c','12','<div class="stack">'+field(1,'Work email','piyush@company.com')+ex('field',2).replace('type="search"','type="search" tabindex="-1"').replace('class="sg-field__clear"','class="sg-field__clear" tabindex="-1"')+'</div>')]
R['tag']=[('c','2','<div class="row">'+tag('ember','Foundations')+tag('blue','Components')+tag('cyan','Standards')+'</div>')]
R['tooltip']=[('c','15','<div class="stack" style="align-items:center"><span class="sg-tooltip sg-tooltip--static" data-open="true" style="opacity:1;transform:none">Shortcut: press / to search</span><button class="sg-btn sg-btn--secondary" tabindex="-1">Search</button></div>')]
R['breadcrumbs']=[('c','15',ex('breadcrumbs',1))]
R['card']=[('c','12',ex('card',0))]
R['pagination']=[('c','15','<nav class="sg-pager" data-total="20" data-page="7"></nav>')]
R['segmented']=[('c','2',R['segmented'][0][2])]
R['select']=[('c','15',ex('select',0))]
R['tabs']=[('c','15',ex('tabs',0))]
R['toast']=[('c','15',R['toast'][0][2])]
R['tokenfield']=[('c','14',R['tokenfield'][0][2])]
R['footer']=[('c','1',ex('footer',0))]
R['modal']=[('c','12',R['modal'][0][2])]
R['nav']=[('c','12',R['nav'][0][2])]
R['sidenav']=[('c','6',R['sidenav'][0][2])]
R['datepicker']=[('c','7',ex('datepicker',5))]
