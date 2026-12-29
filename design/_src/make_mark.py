import math, os, sys
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'logo')

def f(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def piece(p):
    R, r = p['R'], p['r']
    lowY, cutY, tip, tipY = p['lowY'], p['cutY'], p['tipX'], p['tipY']
    upY, ux = p['upY'], p['upCtrl']
    ye = -cutY
    xo = math.sqrt(R*R - cutY*cutY)
    xi = math.sqrt(r*r - cutY*cutY)
    qy = p['qy']
    qx = -math.sqrt(R*R - qy*qy)
    iy = p['iy']
    ix = -math.sqrt(r*r - iy*iy)
    tn = (iy, -ix) if False else (-iy, -ix)
    n = math.hypot(*tn); tn = (tn[0]/n, tn[1]/n)
    tl = p.get('tailX')
    seg = []
    if tl is None:
        qx, qy = -math.sqrt(R*R - lowY*lowY), lowY
        seg.append(f'M{f(qx)} {f(qy)}')
    else:
        seg.append(f'M{f(tl)} {f(p["tailY"])}')
        seg.append(f'C{f(tl+3.5)} {f(p["tailY"]+0.7)} {f(-R-1.5)} {f(lowY)} {f(-R+1.2)} {f(lowY)}')
    seg.append(f'C{f(-R*0.6)} {f(lowY)} {f(tip*2.6)} {f(lowY-0.2)} {f(tip)} {f(tipY)}')
    seg.append(f'C{f(tip-4.5)} {f(tipY-1.2)} {f(ix-0.5)} {f(iy+3.6)} {f(ix)} {f(iy)}')
    seg.append(f'A{f(r)} {f(r)} 0 0 1 {f(xi)} {f(ye)}')
    seg.append(f'L{f(xo)} {f(ye)}')
    seg.append(f'A{f(R)} {f(R)} 0 0 0 {f(qx)} {f(qy)}')
    if tl is not None:
        seg.append(f'C{f(qx-0.05)} {f(qy+1.3)} {f(-R-3.5)} {f(p["tailY"])} {f(tl)} {f(p["tailY"])}')
    seg.append('Z')
    return seg

def absolute(seg):
    return seg

def build(p):
    a = ' '.join(piece(p))
    return a

def shift(d, rot):
    toks = d.replace(',', ' ').split()
    out = []
    i = 0
    cmd = None
    while i < len(toks):
        t = toks[i]
        if t.isalpha() or (t[0].isalpha()):
            cmd = t[0]; rest = t[1:]
            out.append(cmd)
            if rest: toks[i] = rest; continue
            i += 1; continue
        if cmd in 'ML':
            x, y = float(toks[i]), float(toks[i+1]); i += 2
            out.append(pt(x, y, rot))
        elif cmd == 'C':
            for k in range(3):
                x, y = float(toks[i]), float(toks[i+1]); i += 2
                out.append(pt(x, y, rot))
        elif cmd == 'A':
            rx, ry, xr, la, sw = toks[i:i+5]; x, y = float(toks[i+5]), float(toks[i+6]); i += 7
            out.append(f'{rx} {ry} {xr} {la} {sw} {pt(x, y, rot)}')
    return ' '.join(out).replace(' Z', 'Z')

def pt(x, y, rot):
    if rot: x, y = -x, -y
    return f'{f(x+32)} {f(y+32)}'

FULL = dict(R=23, r=16.5, lowY=3.0, cutY=6.6, tipX=-1.6, tipY=2.4, upY=0.1, upCtrl=0, qy=-0.4, iy=-3.5,
            tailX=-31.2, tailY=1.3)
FAV = dict(R=28, r=17.5, lowY=5.2, cutY=10.2, tipX=-1.2, tipY=4.2, upY=0.9, upCtrl=0, qy=-5, iy=-5.0)

def paths(p):
    a = shift(' '.join(piece(p)), False)
    b = shift(' '.join(piece(p)), True)
    return a, b

GRAD = '<linearGradient id="ember" gradientUnits="userSpaceOnUse" x1="14" y1="0" x2="50" y2="0"><stop offset="0" stop-color="#8F2A08"/><stop offset=".5" stop-color="#ff8a3d"/><stop offset="1" stop-color="#ffd08a"/></linearGradient>'
TAILCLIP = f'<clipPath id="tongues"><circle cx="32" cy="32" r="{FULL["r"]}"/></clipPath>'

def svg(body, defs=''):
    d = f'<defs>{defs}</defs>' if defs else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="currentColor">{d}{body}</svg>\n'

if __name__ == '__main__':
    a, b = paths(FULL)
    d = a + b
    mark = svg(f'<path d="{d}"/>')
    ember = svg(f'<path d="{d}"/><path d="{d}" fill="url(#ember)" clip-path="url(#tongues)"/>', GRAD + TAILCLIP)
    fa, fb = paths(FAV)
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#000"/>'
           f'<g transform="translate(6.4 6.4) scale(.8)" fill="#fff"><path d="{fa}{fb}"/></g></svg>\n')
    for n, s in (('singularity-mark', mark), ('singularity-mark-ember', ember), ('singularity-mark-favicon', fav)):
        open(os.path.join(OUT, n + '.svg'), 'w').write(s)
    import json
    json.dump(dict(mark=mark, ember=ember, fav=fav, d=d, fd=fa+fb), open('/tmp/trace/out.json', 'w'))
    print(mark)
