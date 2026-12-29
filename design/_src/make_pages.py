import sys,pathlib,html,json,re,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from docs_lib import *
from docs_lib import _specs
from docs_copy import *
T=json.load(open(ROOT.parent/'tokens'/'tokens.json'));sh=T['shape']
SP=_specs()
def sec(i,h,inner,note=''):return f'<section class="sec" id="{i}"><div class="wrap">{f"<h2>{h}</h2>" if h else ""}{f"<p class=note>{note}</p>" if note else ""}{inner}</div></section>'
def subnav(items):return '<nav class="sg-subnav" aria-label="On this page" data-sg-spy>'+''.join(f'<a class="sg-subnav__link" href="#{i}"{" aria-current=\"true\"" if n==0 else ""}>{h}</a>' for n,(i,h) in enumerate(items))+'</nav>'
TK=json.load(open(PAGES/'frag'/'_tokens.json'));LG=json.load(open(PAGES/'frag'/'_logo.json'))
# ---------- foundations pages
def fpage(key,title,lead,why,sections,*,subs=None,head_extra='',scripts=''):
    idx=[k for k,_ in FOUND].index(key);nx=FOUND[idx+1] if idx<len(FOUND)-1 else None
    nav=subnav(subs) if subs else ''
    nxt=f'<a class="sg-btn sg-btn--secondary" href="#/foundations/{nx[0]}" aria-label="Next: {nx[1]}">{nx[1]} &rarr;</a>' if nx else ''
    body=f"""<div class="wrap head">{crumbs([('Home','#/'),('Foundations','#/foundations/type'),(title,'')])}<h1>{title}</h1><p class="lead">{lead}</p><p class="why"><b>Why</b> {why}</p></div>
{nav}{sections}
<div class="wrap pn"><span></span>{nxt}</div>"""
    page(title,'foundations',body,desc=lead,head_extra=head_extra,scripts=scripts,side='f-'+key)
scale=sh['type']['scale']
sizes=sorted({v[0] for v in scale.values()});small=[x for x in sizes if x<=16];big=[x for x in sizes if x>16]
ratios=[b/a for a,b in zip(sizes,sizes[1:])]
wts={400:'regular',500:'medium',600:'semibold'};used=sorted({v[2] for v in scale.values()})
types=''.join(f'<div class="row" style="justify-content:space-between;padding-block:var(--space-8);border-bottom:1px solid var(--border-subtle);gap:var(--space-16)"><span style="font-size:var(--text-{k}-size);line-height:var(--text-{k}-line);font-weight:var(--text-{k}-weight);letter-spacing:{"-.03em" if k.startswith(("display","heading")) else "0"}">Every loose end, tied</span><span class="mono" style="color:var(--text-muted);font-size:var(--text-caption-size)">{k} {v[0]}/{v[1]} {v[2]}</span></div>' for k,v in scale.items() if k.startswith(('display','heading','body','label-md','caption')))
fpage('type','Type','Instrument Sans for all text and a system mono stack for code.','one family and few sizes keep dense screens calm and the hierarchy easy to see.',
 sec('type',None,f'<div style="max-width:60rem">{types}</div>',f'The scale is set by hand, not by a strict ratio: {", ".join(map(str,small))} for dense UI text, then {", ".join(map(str,big[:-1]))} and {big[-1]} for headings. Steps grow from about {min(ratios):.1f} to {max(ratios):.1f} times: dense product UI needs small gaps between body sizes and bigger jumps between headings.<br>{len(used)} weights: {", ".join(f"{w} {wts[w]}" for w in used)}.'))
space=''.join(f'<div class="row" style="gap:var(--space-12)"><span class="mono" style="width:3rem;color:var(--text-muted);font-size:var(--text-caption-size)">{s}</span><i style="display:block;height:var(--space-8);width:var(--space-{s});background:var(--fill-primary);border-radius:var(--radius-full)"></i></div>' for s in sh['space'])
fpage('space','Space',f'A short scale in pixels: {", ".join(map(str,sh["space"]))}. Components use these steps and nothing else.','a short list means two designers pick the same gap.',
 sec('space',None,'<div style="display:flex;flex-direction:column;gap:var(--space-8)">'+space+'</div>'))
rad=''.join(f'<div style="text-align:center"><div style="width:var(--space-56);height:var(--space-56);background:var(--bg-card);border:1px solid var(--border-strong);border-radius:{"var(--radius-full)" if k=="full" else f"var(--radius-{k})"}"></div><span class="mono" style="font-size:var(--text-caption-size);color:var(--text-muted)">{k}</span></div>' for k in sh['radius'])
fpage('radius','Radius','Each part takes one step: field 10, card 14, large container 20, dialog 28. Buttons, tabs and tags are full.','fixed steps keep nested shapes related. The inner radius is the parent radius minus the gap.',
 sec('radius',None,'<div class="row" style="gap:var(--space-24);align-items:flex-end">'+rad+'</div>'))
shad=''.join(f'<div class="sg-card sg-card--sm" style="background:var(--bg-card);box-shadow:var(--shadow-{k});border:0;min-height:5rem"><p class="sg-card__eyebrow">shadow-{k}</p><p class="sg-card__body">{", ".join(v)}</p></div>' for k,v in sh['shadow.use'].items())
fpage('elevation','Elevation','Four shadow tiers, heavier in dark mode. Each part is assigned one.','shadow marks what sits above the page, so most parts stay flat.',
 sec('elevation',None,'<div class="grid">'+shad+'</div>'))
fpage('colour','Colour','Primitives are the raw scales. Semantic tokens name one primitive each and are what components use.','a theme change then reaches every component through the semantic layer.',
 TK['primitives']+TK['semantic'],subs=[('primitives','Primitives'),('semantic','Semantic tokens')],head_extra='<style>'+TK['css']+'</style>',scripts='<script>'+TK['js']+'</script>')
def swatch(fam):return ''.join(f'<i style="flex:1;height:var(--space-24);background:var(--{fam.replace(".","-")}-{s})"></i>' for s in ('100','300','500','700','900'))
TH={'accretion':('ember','linear-gradient(135deg, var(--ember-600), var(--ember-700))'),'blue':('blue','var(--blue-600)'),'aurora':('violet','linear-gradient(135deg, var(--violet-600), var(--violet-800))')}
TN={'gray.warm':'warm','gray.cool':'cool','gray.plum':'plum'}
th=''.join(f'<div class="sg-card"><p class="sg-card__eyebrow">{TN[T["themes"][n]["neutral"]].title()} grays</p><h3 class="sg-card__title">{n.title()}</h3><div style="height:var(--space-40);border-radius:var(--radius-full);background:{TH[n][1]}"></div><div style="display:flex;border-radius:var(--radius-6);overflow:hidden">{swatch(T["themes"][n]["neutral"])}</div><p class="sg-card__body">{TN[T["themes"][n]["neutral"]].title()} grays, {TH[n][0]} fill, glow and focus.</p></div>' for n in T['themes'])
THD={'accretion':'Warm, ember glow. The default.','blue':'Cool, crisp blue.','aurora':'Plum with violet glow.'}
th=''.join(f'<div class="sg-card"><p class="sg-card__eyebrow">{TN[T["themes"][n]["neutral"]].title()} grays</p><h3 class="sg-card__title">{n.title()}</h3><div style="height:var(--space-40);border-radius:var(--radius-full);background:{TH[n][1]}"></div><div style="display:flex;border-radius:var(--radius-6);overflow:hidden">{swatch(T["themes"][n]["neutral"])}</div><p class="sg-card__body">{THD[n]} <code>data-theme="{n}"</code></p></div>' for n in T['themes'])
USE='<div class="vw-code"><button type="button" class="sg-btn sg-btn--ghost sg-btn--sm" data-copy>Copy</button><pre tabindex="0"><code>'+html.escape('<html lang="en" data-theme="accretion" data-mode="dark">')+'</code></pre></div>'
fpage('themes','Themes','Three themes, each in dark and light. A theme sets the gray family (page, card, border and text colours), the primary fill, its glow and the focus colour.','changing the look should not mean redrawing components.',
 sec('use','Use it','<p class="note">Set both attributes on the <code>html</code> tag. <code>data-theme</code> is <code>accretion</code>, <code>blue</code> or <code>aurora</code>. <code>data-mode</code> is <code>dark</code> or <code>light</code>. With neither, you get accretion in dark.</p>'+USE)+
 sec('themes','The three themes','<div class="grid">'+th+'</div>','Layout, type, radius and status colours do not change with the theme. Switch theme at the top right to see it.'))
fpage('controls','Controls and motion','Four control heights and four durations with one easing curve.','shared heights let buttons, fields, tabs and tags sit on one line.',
 TK['controls'],head_extra='<style>'+TK['css']+'</style>')
fpage('logo','Logo','Ring and S, point-symmetric. The fill follows the text colour.','one mark in one colour works on any background. Use the full mark everywhere; the ember cut adds the inner tongues.',
 LG['html'],head_extra='<style>'+LG['css']+'</style>')
rules='<div class="cols"><div class="sg-card"><b>Reserved colours</b><ul><li>Red, green and neutral are never a brand or primary colour.</li><li>Themes cannot change status colours.</li><li>Tag colours are categories and never mean status.</li></ul></div><div class="sg-card"><b>Checked, not hoped</b><ul><li>Every semantic token traces to a primitive.</li><li>Light and dark have the same tokens.</li><li>Text 4.5:1, focus 3:1, white on every primary stop.</li></ul></div></div>'
fpage('rules','Rules','The rules the tokens follow.','rules that a script can check do not depend on anyone remembering them.',sec('rules',None,rules))
# ---------- components overview
LV=[('atom','Atoms','Small parts that do one job.'),('molecule','Molecules','Parts built from atoms.'),('organism','Organisms','Larger parts built from molecules.')]
def first(t):
    m=re.match(r'(.+?[.!?])(\s|$)',t);return (m.group(1) if m else t)
grp=''
for lv,name,desc in LV:
    cards=''.join(f'<a class="cmp" href="#/components/{k}" data-name="{html.escape((sp["title"]+" "+sp["class"]+" "+sp["summary"]).lower())}"><b>{html.escape(SHORT.get(k,sp["title"]))}</b><span>{html.escape(first(sp["summary"]))}</span><code>{sp["class"]}</code></a>' for k,sp in SP.items() if sp.get('level')==lv)
    grp+=f'<section class="sec" id="{lv}s" data-group><div class="wrap"><h2>{name}</h2><p class="note">{desc}</p><div class="cmps">{cards}</div></div></section>'
filt='<div class="wrap"><div class="cmp-filter"><div class="sg-field"><div class="sg-field__control"><input class="sg-field__input" id="cmpq" type="search" placeholder=" " autocomplete="off" spellcheck="false"><label class="sg-field__label" for="cmpq">Find a component</label></div></div><p class="note" id="cmpn" role="status"></p></div></div>'
cmp_css='.cmps{display:grid;grid-template-columns:repeat(auto-fill,minmax(16rem,1fr));gap:var(--space-12)}.cmp{display:flex;flex-direction:column;gap:var(--space-4);padding:var(--space-16);border:1px solid var(--border-subtle);border-radius:var(--radius-14);background:var(--bg-card);color:var(--text-muted);text-decoration:none;transition:border-color var(--duration-fast) var(--easing),background var(--duration-fast) var(--easing)}.cmp b{color:var(--text-primary);font-weight:600}.cmp code{margin-top:auto;padding-top:var(--space-8);font:var(--text-caption-size) var(--font-mono)}.cmp:hover{border-color:var(--border-control)}.cmp:focus-visible{outline:2px solid var(--focus-ring);outline-offset:2px}.cmp[hidden],[data-group][hidden]{display:none}.cmp-filter{max-width:24rem;padding-block:var(--space-8) 0}.cmp-filter .note{margin:var(--space-8) 0 0}@media (prefers-reduced-motion:reduce){.cmp{transition:none}}'
cmp_js="""<script>(function(){var q=document.getElementById('cmpq');if(!q)return;var cards=[].slice.call(document.querySelectorAll('.cmp')),groups=[].slice.call(document.querySelectorAll('[data-group]')),n=document.getElementById('cmpn');
function run(){var t=q.value.trim().toLowerCase(),c=0;cards.forEach(function(a){var ok=!t||a.dataset.name.indexOf(t)>-1;a.hidden=!ok;if(ok)c++});groups.forEach(function(g){g.hidden=!g.querySelector('.cmp:not([hidden])')});n.textContent=t?(c?c+(c===1?' component':' components'):'No component matches'):''}
q.addEventListener('input',run)})();</script>"""
body=f'''<div class="wrap head">{crumbs([('Home','#/'),('Components','')])}<h1>Components</h1><p class="lead">{len(SP)} components, grouped by size. Each page has a live viewer, examples, keyboard behaviour and the tokens it uses.</p></div>
{filt}{grp}'''
page('Components','components',body,desc='All components.',head_extra='<style>'+cmp_css+'</style>',scripts=cmp_js,side='components')
# ---------- counts for the check summary
def _count(cmd,pat):
    try:
        r=subprocess.run(cmd,cwd=ROOT.parent,capture_output=True,text=True);m=re.search(pat,r.stdout);return m.group(1) if m else None
    except Exception:return None
n_tok=_count(['python3','tokens/check.py'],r'(\d+)/\d+ checks pass');n_cmp=_count(['python3','components/check_components.py'],r'(\d+)/\d+ component checks pass')
# ---------- introduction
nav_rows=[('#/foundations/type','Foundations','Type, space, radius, elevation, colour, themes, controls, logo and rules.'),('#/components','Components',f'{len(SP)} components with live examples, code, keyboard behaviour and tokens.'),('#/standards/forms','Standards','How to combine components: forms, navigation, overlays, feedback and touch.'),('#/build-with-ai','Build with AI','Download the starter, paste one prompt, and an AI agent builds with the system.'),('#/what-changed','What changed','The latest changes.')]
rows=''.join(f'<a class="intro__row" href="{h}"><b>{t}</b><span>{d}</span></a>' for h,t,d in nav_rows)
START='''<!-- in <head> -->
<link rel="stylesheet" href="singularity/tokens.css">
<link rel="stylesheet" href="singularity/singularity.css">

<!-- the look goes on the html tag -->
<html lang="en" data-theme="accretion" data-mode="dark">

<!-- a component, then the script at the end of <body> -->
<button type="button" class="sg-btn sg-btn--primary">Save changes</button>
<script src="singularity/singularity.js"></script>'''
def codebox(t,mh='',wrap=False):return f'<div class="vw-code{" vw-code--wrap" if wrap else ""}"><button type="button" class="sg-btn sg-btn--ghost sg-btn--sm" data-copy>Copy</button><pre tabindex="0"{mh}><code>{html.escape(t)}</code></pre></div>'
GLOS='<dl class="glos">'+''.join(f'<dt>{html.escape(t)}</dt><dd>{html.escape(d)}</dd>' for t,d in GLOSSARY)+'</dl>'
NOTYET=f'<p class="note">Not in Singularity yet: {NOT_YET}. {NOT_YET_NOTE}</p>'
def count_line():
    return f'{n_tok} token checks and {n_cmp} component checks passed at the last build.' if n_tok and n_cmp else 'Run the checks to see the counts.'
body=f"""<div class="wrap head">{crumbs([('Home','#/'),('Introduction','')])}<h1>Introduction</h1><p class="lead">Singularity is a small design system of tokens, {len(SP)} components and the standards for using them. {STATUS_LINE}</p></div>
<section class="sec" id="inside"><div class="wrap"><h2>What is inside</h2><div class="intro">{rows}</div></div></section>
<section class="sec" id="start"><div class="wrap"><h2>Start here</h2>
<ol class="start">
<li><b>Download the starter.</b> <a class="sg-btn sg-btn--primary" href="dist/singularity-starter.zip" download>Download starter (zip)</a></li>
<li><b>Unzip it and double-click <code>index.html</code>.</b> No install, no server. If the page looks styled, the files are linked correctly.</li>
<li><b>Use it in your own page.</b> Copy the <code>singularity</code> folder next to your page and add the lines below. Keep the <code>fonts</code> folder inside it.</li>
<li><b>Choose the look.</b> On the <code>html</code> tag, set <code>data-theme</code> (<code>accretion</code>, <code>blue</code> or <code>aurora</code>) and <code>data-mode</code> (<code>dark</code> or <code>light</code>).</li>
<li><b>Add components.</b> Open a component page, set the options in the Viewer, press Show code and copy the markup. Or let an AI agent do it: <a href="#/build-with-ai">Build with AI</a>.</li>
</ol>
{codebox(START)}
<h3 class="gh">Words used here</h3>{GLOS}
<h3 class="gh">Using an AI agent</h3><p class="note">Open your agent in the <code>singularity-starter</code> folder (the one with <code>AGENTS.md</code>) and paste:</p>{codebox(PROMPT,wrap=True)}
{NOTYET}
</div></section>
<section class="sec" id="about"><div class="wrap"><h2>About me</h2><div class="prose"><p>I am Piyush, a senior designer who builds design systems and internal platforms.</p><p>I made Singularity so designers and AI tools can prototype fast without the generic look of most AI output. It is dark and spacious, with a space theme because I love space and Interstellar. The theme is a starting point: the tokens let you change it. It is small on purpose, a head start rather than a framework.</p><p>I direct the design with a team of Claude agents, and we write scripts that check accessibility and other reviews.</p><p>This is a passion project. My other work is at <a href="https://www.piyushmodi.com">piyushmodi.com</a>.</p></div></div></section>
<section class="sec" id="status"><div class="wrap"><h2>Status</h2><div class="prose"><p>{STATUS_LINE} The API may change before 1.0. Questions or bugs: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p><p>The checks run when you ask: <code>python3 design/_src/make_all.py</code> (needs python3 and headless Chrome). {count_line()} <a href="#/what-changed">What changed</a> lists the latest changes.</p></div></div></section>"""
page('Introduction','introduction',body,desc='What Singularity is and who made it.',head_extra='<style>.glos{display:grid;grid-template-columns:12rem 1fr;gap:var(--space-8) var(--space-16);max-width:48rem;margin:0 0 var(--space-24);color:var(--text-muted)}.glos dt{color:var(--text-primary);font-weight:600}.glos dd{margin:0}.gh{margin:var(--space-24) 0 var(--space-8)}@media (max-width:40rem){.glos{grid-template-columns:1fr}}.intro{display:flex;flex-direction:column;max-width:48rem}.intro__row{display:grid;grid-template-columns:11rem 1fr;gap:var(--space-16);padding:var(--space-16) var(--space-8);border-top:1px solid var(--border-subtle);color:var(--text-muted);text-decoration:none;border-radius:var(--radius-6);transition:background var(--duration-fast) var(--easing)}.intro__row:last-child{border-bottom:1px solid var(--border-subtle)}.intro__row b{color:var(--text-primary);font-weight:600}.intro__row:hover{background:var(--state-hover)}.intro__row:focus-visible{outline:2px solid var(--focus-ring);outline-offset:2px}.start{max-width:48rem;margin:0 0 var(--space-24);padding-left:var(--space-24);display:flex;flex-direction:column;gap:var(--space-16);color:var(--text-muted)}.start b{color:var(--text-primary);font-weight:600}.start li{padding-left:var(--space-4)}.start .sg-btn{margin-left:var(--space-8);vertical-align:middle}.start code{font-family:var(--font-mono);font-size:.9em}.vw-code+.note{margin-top:var(--space-16)}@media (max-width:40rem){.intro__row{grid-template-columns:1fr;gap:var(--space-4)}}</style>')
# ---------- build with AI
def skill_block(path,title,blurb):
    txt=(ROOT.parent/path).read_text().strip()
    return f'<section class="sec" id="{path.split("/")[1]}"><div class="wrap"><h2>{title}</h2><p class="note">{blurb}</p><div class="vw-code"><button type="button" class="sg-btn sg-btn--ghost sg-btn--sm" data-copy>Copy</button><pre tabindex="0" style="max-height:28rem"><code>{html.escape(txt)}</code></pre></div></div></section>'
TOOLS_HTML='<ul class="prose">'+''.join(f'<li><b>{html.escape(t)}.</b> {html.escape(d)}</li>' for t,d in TOOLS)+'</ul>'
body=f"""<div class="wrap head">{crumbs([('Home','#/'),('Build with AI','')])}<h1>Build with AI</h1><p class="lead">Download the starter, open your AI agent in it and paste one prompt. {STATUS_LINE}</p></div>
<section class="sec" id="steps"><div class="wrap"><h2>Three steps</h2>
<ol class="start"><li><b>Download the starter.</b> <a class="sg-btn sg-btn--primary" href="dist/singularity-starter.zip" download>Download starter (zip)</a></li><li><b>Unzip it and open your AI agent in the <code>singularity-starter</code> folder.</b></li><li><b>Paste the prompt.</b> Fill the square brackets: what to build, the theme, the mode.</li></ol>
{codebox(PROMPT,wrap=True)}
<p class="note">The agent reads <code>AGENTS.md</code> and the files in <code>singularity/</code>, builds with the system, and checks its own page with <code>python3 singularity/check.py</code>. If you ask for something the system lacks, it should tell you.</p>
<h3 class="gh">Your tool</h3>{TOOLS_HTML}
<h3 class="gh">One command</h3><p class="note">If you are comfortable with a terminal:</p>{codebox(ONE_COMMAND,wrap=True)}
{NOTYET}
</div></section>
<section class="sec" id="advanced"><div class="wrap"><h2>Advanced</h2><p class="note">Agent skills for people who work on Singularity itself. You do not need them to build with the starter.</p></div></section>
{skill_block('skills/singularity/SKILL.md','Claude skill: build and review','Builds from Singularity components and tokens only, says so when the system lacks a component, and reviews the result at phone, tablet and laptop widths. It expects the full repository (<code>components/check_page.py</code>), not only the starter.')}
{skill_block('skills/singularity-to-sketch/SKILL.md','HTML to Sketch (internal tool, advanced)','Turns a rendered Singularity page into editable Sketch layers. It needs a Sketch tool setup that is not part of the starter, and its build step is not tested end to end.')}
<section class="sec" id="licence"><div class="wrap"><p class="note">{STATUS_LINE} A Figma skill is not built.</p><p class="note">{HELP_LINE}</p></div></section>"""
page('Build with AI','agents',body,desc='Download the starter and let an AI agent build with Singularity.')
# ---------- what changed
def changelog():
    t=(ROOT.parent/'CHANGELOG.md').read_text();out=[];cur=None
    for line in t.splitlines():
        if line.startswith('## '):cur=[line[3:].strip(),[]];out.append(cur)
        elif line.startswith('- ') and cur:cur[1].append(line[2:].strip())
        elif line.strip() and cur and cur[1] and not line.startswith('#'):cur[1][-1]+=' '+line.strip()
    return out
def md(x):
    x=html.escape(x);return re.sub(r'`([^`]+)`',r'<code>\1</code>',x)
secs=''.join(f'<section class="sec" id="v{i}"><div class="wrap"><h2>{html.escape(h)}</h2><ul class="prose">{"".join(f"<li>{md(b)}</li>" for b in bl[:(10 if i==0 else 4)])}</ul></div></section>' for i,(h,bl) in enumerate(changelog()))
body=f"""<div class="wrap head">{crumbs([('Home','#/'),('What changed','')])}<h1>What changed</h1><p class="lead">The latest changes to tokens, components and docs. The full list, with the colour history, is in <code>CHANGELOG.md</code>.</p></div>{secs}"""
page('What changed','changed',body,desc='Changes to Singularity.')
print('foundations, components overview, introduction, build with ai, what changed written')
