import json,math,pathlib
here=pathlib.Path(__file__).parent
STEPS=[50,100,200,300,400,500,600,700,800,900,950]
L_TOP,L_BOT=.97,.22
BELL=[.15,.35,.6,.8,.92,.98,1,.92,.78,.62,.48]
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def gam(v):return 12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
def to_oklch(h):
    r,g,b=[lin(int(h[i:i+2],16)/255) for i in (1,3,5)]
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3);m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3);s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L=.2104542553*l+.7936177850*m-.0040720468*s;a=1.9779984951*l-2.4285922050*m+.4505937099*s;bb=.0259040371*l+.7827717662*m-.8086757660*s
    return L,math.hypot(a,bb),math.degrees(math.atan2(bb,a))%360
def rgb_of(L,C,H):
    a=C*math.cos(math.radians(H));b=C*math.sin(math.radians(H))
    l=(L+.3963377774*a+.2158037573*b)**3;m=(L-.1055613458*a-.0638541728*b)**3;s=(L-.0894841775*a-1.2914855480*b)**3
    return [4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.7076147010*s]
def to_hex(L,C,H):
    lo,hi=0.0,C
    ok=lambda c:all(-.0005<=x<=1.0005 for x in rgb_of(L,c,H))
    if not ok(C):
        for _ in range(30):
            mid=(lo+hi)/2
            if ok(mid):lo=mid
            else:hi=mid
        C=lo
    return '#'+''.join(f'{round(min(1,max(0,gam(max(0,x))))*255):02x}' for x in rgb_of(L,C,H))
def hue_lerp(a,b,t):
    d=((b-a+180)%360)-180;return (a+d*t)%360
def idx(s):return STEPS.index(s)
def fill(anchors):
    ai={int(k):to_oklch(v) for k,v in anchors.items() if int(k) in STEPS}
    lo,hi=min(ai,key=idx),max(ai,key=idx);out={}
    for s in STEPS:
        if s in ai:continue
        i=idx(s)
        below=[a for a in ai if idx(a)<i];above=[a for a in ai if idx(a)>i]
        if below and above:
            a=max(below,key=idx);b=min(above,key=idx);t=(i-idx(a))/(idx(b)-idx(a))
            (L1,C1,H1),(L2,C2,H2)=ai[a],ai[b]
            out[str(s)]=to_hex(L1+(L2-L1)*t,C1+(C2-C1)*t,hue_lerp(H1,H2,t))
        elif above:
            b=min(above,key=idx);L,C,H=ai[b];t=(idx(b)-i)/idx(b)
            out[str(s)]=to_hex(L+(L_TOP-L)*t,C*BELL[i]/BELL[idx(b)],H)
        else:
            a=max(below,key=idx);L,C,H=ai[a];t=(i-idx(a))/(10-idx(a))
            out[str(s)]=to_hex(L+(min(L_BOT,L*.8)-L)*t,C*BELL[i]/BELL[idx(a)],H)
    return out
def fresh(h,c):
    return {str(s):to_hex(L_TOP-.075*i,c*BELL[i],h) for i,s in enumerate(STEPS)}

# Hue scales. FROZEN keep every hex already in tokens.json (components render them). The rest are made here.
ORDER=['gray.warm','gray.cool','gray.plum','ember','red','orange','amber','yellow','lime','green','teal','cyan','sky','blue','indigo','violet','purple','fuchsia','pink','rose','white','black','ink','umber']
FROZEN=['ember','rose','green','cyan','fuchsia','sky']
PINS={'ember':[400,500,600],'cyan':[400,600],'rose':[400,700],'green':[400,700],'fuchsia':[400,600]}
REFILL={'green':['500','600'],'rose':['500','600'],'cyan':['500','700','800','900','950'],'ember':['700','800','900','950']}
EMBER_TINT_HUE={'300':56,'200':61,'100':67,'50':72}
EVEN={'blue':(258,.182),'violet':(291,.219),'red':(31,.23),'teal':(185,.12),'indigo':(274,.22),'purple':(312,.24),'pink':(356,.22)}
LADDER={
 'orange':(51,.21,[.975,.94,.895,.84,.78,.71,.63,.54,.45,.36,.27]),
 'amber':(70,.19,[.975,.945,.905,.86,.81,.76,.67,.57,.47,.37,.27]),
 'lime':(128,.22,[.98,.965,.935,.895,.85,.78,.67,.56,.45,.36,.27]),
}
YELLOW=(91,.16,{'500':.77,'600':.62})
GRAY_L50,GRAY_STEP=.95,.082
GRAYS={
 'gray.warm':(78,[.010,.014,.017,.017,.014,.012,.010,.007,.005,.003,.002]),
 'gray.cool':(258,[.011,.016,.024,.027,.032,.032,.031,.030,.024,.017,.011]),
 'gray.plum':(292,[.017,.031,.050,.050,.050,.055,.054,.050,.042,.032,.017]),
}
GRAY_STEPS=['0']+[str(s) for s in STEPS]+['1000']
def ladder(h,c,Ls):return {str(s):to_hex(L,c*BELL[i],h) for i,(s,L) in enumerate(zip(STEPS,Ls))}
def gray(h,cs):
    d={'0':'#ffffff'}
    for i,s in enumerate(STEPS):d[str(s)]=to_hex(GRAY_L50-GRAY_STEP*i,cs[i],h)
    d['1000']='#000000';return d
if __name__=='__main__':
    T=json.load(open(here/'tokens.json'));P=T['primitives'];N={}
    for k in FROZEN:N[k]={s:v.lower() for s,v in sorted(P[k].items(),key=lambda kv:int(kv[0])) if s in [str(x) for x in STEPS]}
    for k,want in REFILL.items():
        f=fill({str(p):N[k][str(p)] for p in PINS[k]})
        for w in want:N[k][w]=f[w]
    for s_,h_ in EMBER_TINT_HUE.items():
        _,C,_=to_oklch(N['ember'][s_]);L_=.97-(.97-to_oklch(N['ember']['400'])[0])/4*STEPS.index(int(s_)) 
        N['ember'][s_]=to_hex(L_,C,h_)
    for k,(h,c) in EVEN.items():N[k]=fresh(h,c)
    for k,(h,c,Ls) in LADDER.items():N[k]=ladder(h,c,Ls)
    y=dict(P['yellow']);h,c,Ls=YELLOW
    for s,L in Ls.items():y[s]=to_hex(L,c*BELL[idx(int(s))],h if s=='500' else h-3)
    N['yellow']=y
    for k,(h,cs) in GRAYS.items():N[k]=gray(h,cs)
    for k in ('white','black','ink','umber'):N[k]=P[k]
    T['primitives']={k:N[k] for k in ORDER}
    json.dump(T,open(here/'tokens.json','w'),indent=1);print('ok')
