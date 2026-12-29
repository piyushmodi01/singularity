import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import make_mark as m

a, b = m.paths(m.FULL)
d = a + b
fa, fb = m.paths(m.FAV)
fd = fa + fb

def u(sym, size, cls='mk'):
    return f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true"><use href="#{sym}"/></svg>'

sprite = f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{m.GRAD}{m.TAILCLIP}
<symbol id="m-full" viewBox="0 0 64 64"><path fill="currentColor" d="{d}"/></symbol>
<symbol id="m-ember" viewBox="0 0 64 64"><path fill="currentColor" d="{d}"/><path d="{d}" fill="url(#ember)" clip-path="url(#tongues)"/></symbol>
<symbol id="m-fav" viewBox="0 0 64 64"><path fill="currentColor" d="{fd}"/></symbol></defs></svg>'''

def card(k, h, desc, body):
    return f'<section class="c wide"><h3>{h}</h3><p class="d">{desc}</p>{body}</section>'

mark = card('Full mark', 'Ring and S', 'Two arcs of one ring: inner ends curl to the centre, outer ends taper into tails. The second half is the first turned 180 degrees.',
  f'<div class="big">{u("m-full",220)}{u("m-ember",220)}</div>'
  f'<div class="tiles"><div class="tab"><span>{u("m-full",24)}</span><small>24</small><span>{u("m-full",32)}</span><small>32</small><span>{u("m-full",48)}</span><small>48</small><span>{u("m-full",64)}</span><small>64</small></div></div>'
  f'<div class="tiles"><div class="tile">{u("m-full",54)}</div><div class="tile">{u("m-ember",54)}</div><div class="tile light">{u("m-full",54)}</div><div class="tile light">{u("m-ember",54)}</div></div>')

fav = card('Favicon cut', 'Ring and S, no tails', 'Same construction with a heavier ring, a wider tongue and no tails, 4 units of margin inside the 64 box. Shown at 16, 24 and 32.',
  f'<div class="big">{u("m-fav",150)}<div class="tiles">{u("m-fav",64)}</div></div>'
  f'<div class="tiles"><div class="tab"><span>{u("m-fav",16)}</span><small>16</small><span>{u("m-fav",24)}</span><small>24</small><span>{u("m-fav",32)}</span><small>32</small></div></div>'
  f'<div class="tiles"><div class="tile">{u("m-fav",54)}</div><div class="tile light">{u("m-fav",54)}</div></div>')

lock = card('Lockups', 'Stacked and horizontal', 'Stacked: wide-tracked capitals. Horizontal: Instrument Sans 600, letter-spacing -0.05em.',
  f'<div class="row"><div class="stackl">{u("m-full",96)}<span>SINGULARITY</span></div><div class="stackl">{u("m-ember",96)}<span>SINGULARITY</span></div></div>'
  f'<div class="row"><div class="lock">{u("m-full",40)}<b>Singularity</b></div><div class="lock">{u("m-ember",40)}<b>Singularity</b></div></div>')


sys.path.insert(0, os.path.dirname(__file__))
from docs_lib import PAGES
CSS = '''<style>
.lg .grid{display:grid;gap:var(--space-16);grid-template-columns:repeat(auto-fit,minmax(min(100%,26rem),1fr))}
.lg .c{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-20);padding:var(--space-24);display:flex;flex-direction:column;gap:var(--space-16)}
.lg .k{font:500 var(--text-caption-size)/1 var(--font-mono);color:var(--text-muted);letter-spacing:.08em;text-transform:uppercase}
.lg .c h3{font-size:var(--text-heading-2-size);letter-spacing:-.03em;margin-top:calc(var(--space-8)*-1)}
.lg .d{color:var(--text-muted);font-size:var(--text-body-sm-size);line-height:1.5;max-width:60ch}
.lg .mk{display:block;color:var(--text-primary)}
.lg .big{display:flex;gap:var(--space-24);justify-content:center;align-items:center;padding:var(--space-24);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14);box-shadow:var(--shadow-1)}
.lg .tiles{display:flex;gap:var(--space-12);align-items:center;flex-wrap:wrap}
.lg .tile{width:5.25rem;height:5.25rem;border-radius:var(--radius-20);display:grid;place-items:center;background:var(--gray-warm-950);border:1px solid var(--border-subtle)}
.lg .tile .mk{color:var(--gray-warm-50)}
.lg .tile.light{background:var(--gray-warm-50)}
.lg .tile.light .mk{color:var(--gray-warm-950)}
.lg .tab{display:flex;flex-wrap:wrap;gap:var(--space-8);align-items:center;background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-10);padding:var(--space-8) var(--space-12)}
.lg .tab small{font:var(--text-caption-size) var(--font-mono);color:var(--text-muted)}
.lg .tab span+small+span{margin-inline-start:var(--space-8)}
.lg .wide{grid-column:1/-1}
.lg .row{display:flex;gap:var(--space-16);flex-wrap:wrap}
.lg .row>*{flex:1;min-width:15rem}
.lg .lock{display:flex;align-items:center;gap:var(--space-12);justify-content:center}
.lg .lock b{font-size:var(--text-heading-1-size);font-weight:600;letter-spacing:-.05em}
.lg .stackl{display:flex;flex-direction:column;align-items:center;gap:var(--space-12);padding:var(--space-20);background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:var(--radius-14)}
.lg .stackl span{font:500 var(--text-caption-size) var(--font-sans);letter-spacing:.42em;padding-left:.42em}
</style>'''
import json as _j
css_inner = CSS.replace('<style>','').replace('</style>','')
html_ = f'''<section class="sec" id="logo"><div class="wrap lg">{sprite}<div class="grid">{mark}{lock}</div></div></section>'''
_j.dump({'html': html_, 'css': css_inner}, open(PAGES / 'frag' / '_logo.json', 'w'))
print('logo section written')
