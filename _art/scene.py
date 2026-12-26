"""Draws the sentry tower scene as an HTML page: scene.py ICON_PNG OUT_HTML"""
import random,math,sys
ICON,OUT=sys.argv[1],sys.argv[2]
W,H=2400,1200
def poly(p): return 'M'+' L'.join('%.1f %.1f'%q for q in p)+'Z'
def merlons(x0,x1,y,mw,mh,r):
    """Top edge of a crenellated wall, left to right."""
    n=max(2,round((x1-x0)/(mw*1.75))); step=(x1-x0)/(n-.43) ; p=[]
    for i in range(n):
        a=x0+i*step; b=min(x1,a+step*.57); t=y-mh+r.uniform(-2,2)
        p+=[(a,y),(a,t),(b,t),(b,y)]
    return p
defs=[];out=[];clipn=[0]
def block(x0,x1,ytop,ybase,mw=20,mh=20,seed=1,tone=1.0,head=0,shadow=.36,slits=(),win=()):
    """A stone tower or wall lit from the left. head = overhanging top."""
    r=random.Random(seed); w=x1-x0; o=head
    body=[(x0,ybase),(x0,ytop+(o*3 if o else 0))]
    if o: body+=[(x0-o,ytop+o*1.6),(x0-o,ytop)]+merlons(x0-o,x1+o,ytop,mw,mh,r)+[(x1+o,ytop),(x1+o,ytop+o*1.6),(x1,ytop+o*3)]
    else: body+=merlons(x0,x1,ytop,mw,mh,r)
    body+=[(x1+w*.03,ybase)]
    clipn[0]+=1; c=f'c{clipn[0]}'
    d=poly(body); defs.append(f'<clipPath id="{c}"><path d="{d}"/></clipPath>')
    seams='';y=ytop-mh;rh=max(9,mw*.62);k=0
    while y<ybase:
        seams+='M%.0f %.1fH%.0f'%(x0-o,y,x1+o)
        x=x0-o+(k%2)*rh+r.uniform(0,rh)
        while x<x1+o:
            seams+='M%.1f %.1fv%.1f'%(x,y,rh); x+=rh*r.uniform(1.4,2.6)
        y+=rh;k+=1
    stains=''.join(f'<rect x="{r.uniform(x0,x1):.0f}" y="{r.uniform(ytop,ybase):.0f}" width="{rh*r.uniform(1,2.2):.0f}" height="{rh:.0f}" fill="{r.choice(["#d9ccf2","#2a2346","#5a4c7c"])}" opacity="{r.uniform(.08,.3):.2f}"/>' for _ in range(int(w*(ybase-ytop)/2200)))
    sx=x0+w*(1-shadow)
    g=f'<g clip-path="url(#{c})"><path d="{d}" fill="url(#lit)"/>{stains}<path d="{seams}" stroke="#1c1634" stroke-width="{max(1,mw*.07):.1f}" opacity=".5" fill="none"/>'
    g+=f'<rect x="{x0-o-5}" y="{ytop-mh-5}" width="{w+2*o+40}" height="{ybase-ytop+mh+10}" filter="url(#tex)" opacity=".55" style="mix-blend-mode:multiply"/>' if w>60 else ''
    g+=f'<rect x="{sx:.0f}" y="0" width="{w+80}" height="{H}" fill="#120d28" opacity=".66"/><rect x="{sx-w*.12:.0f}" y="0" width="{w*.12:.0f}" height="{H}" fill="#1d1638" opacity=".3"/>'
    if o: g+=f'<path d="M{x0} {ytop+o*3+3}H{x1}V{ytop+o*3+mw*.7:.0f}H{x0}Z" fill="#0c0820" opacity=".55"/><path d="M{x0-o} {ytop+o*1.6:.0f}L{x0} {ytop+o*3}H{x1}L{x1+o} {ytop+o*1.6:.0f}Z" fill="#120d28" opacity=".45"/>'
    for fx,fy in slits: g+=f'<rect x="{x0+w*fx-mw*.11:.1f}" y="{fy}" width="{mw*.24:.1f}" height="{mw*1.3:.1f}" fill="#1a1220"/>'
    for fx,fy,s in win: g+=f'<path d="M{x0+w*fx-s*.5:.1f} {fy+s*1.7:.1f}v{-s*1.1:.1f}q0 {-s*.6:.1f} {s*.5:.1f} {-s*.75:.1f}q{s*.5:.1f} {s*.15:.1f} {s*.5:.1f} {s*.75:.1f}v{s*1.1:.1f}Z" fill="#ffc266"/>'
    g+=f'<rect x="{x0-o-5}" y="{ybase-160}" width="{w+2*o+30}" height="170" fill="url(#foot)"/><rect x="0" y="0" width="{W}" height="{H}" fill="#4f3f86" opacity="{1-tone:.2f}"/></g>'
    out.append(g)
eyes=[]
def banner(x,y,w,h):
    d=f'M{x} {y}h{w}v{h}l{-w/2} {-w*.34:.0f}l{-w/2} {w*.34:.0f}Z'
    out.append(f'<path d="M{x-w*.12:.0f} {y}h{w*1.24:.0f}" stroke="#2c1c12" stroke-width="{max(3,w*.09):.0f}"/><path d="{d}" fill="url(#cloth)" stroke="#c99a3e" stroke-width="{max(1.5,w*.05):.1f}"/><path d="{d}" fill="url(#folds)"/>')
    s=w*.92; eyes.append((x+w/2-s/2,y+h*.40-s/2,s))
def flag(x,y,h,s):
    out.append(f'<path d="M{x} {y}v{-h}" stroke="#2c1c12" stroke-width="{max(6,s*.09):.0f}"/><path d="M{x} {y-h}c{s*.4:.0f} {-s*.2:.0f} {s*.7:.0f} {s*.18:.0f} {s*1.3:.0f} {s*.02:.0f}l{-s*.35:.0f} {s*.3:.0f}l{s*.32:.0f} {s*.32:.0f}c{-s*.5:.0f} {s*.14:.0f} {-s*.9:.0f} {-s*.16:.0f} {-s*1.27:.0f} {s*.02:.0f}Z" fill="#7a50e0"/>')
def ridge(y,amp,step,seed,slope=0):
    r=random.Random(seed);v=0;p=[(-20,H+20)];x=-20
    while x<W+60: v+=r.uniform(-amp,amp)-v*.12; p.append((x,y+v+slope*(x/W-.5))); x+=step*r.uniform(.6,1.4)
    return poly(p+[(W+60,H+20)])
def trees(n,x0,x1,yf,smin,smax,seed,cols,hi="#7fae7a"):
    r=random.Random(seed);o=[]
    for _ in range(n):
        x=r.uniform(x0,x1); y=yf(x)+r.uniform(-8,26); s=r.uniform(smin,smax); o.append((y,x,s,r.choice(cols),r.random()))
    o.sort(); g=''
    for y,x,s,c,q in o:
        g+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{s:.0f}" ry="{s*.8:.0f}" fill="{c}"/><ellipse cx="{x-s*.28:.0f}" cy="{y-s*.3:.0f}" rx="{s*.55:.0f}" ry="{s*.38:.0f}" fill="{hi}" opacity="{.18+.25*q:.2f}"/><ellipse cx="{x+s*.3:.0f}" cy="{y+s*.35:.0f}" rx="{s*.7:.0f}" ry="{s*.4:.0f}" fill="#0a0a1c" opacity=".4"/>'
    return f'<g filter="url(#leaf)">{g}</g>'

def spires(y,seed,x0,x1,hmin,hmax,n):
    """Jagged burnt peaks."""
    r=random.Random(seed); p=[(x0,H),(x0,y)]; ws=[r.uniform(.45,1.6) for _ in range(n)]; k=(x1-x0)/sum(ws); a=x0
    for i in range(n):
        w=ws[i]*k
        f=1-abs((i+.5)/n-.35)*1.1; h=r.uniform(hmin,hmax)*max(.25,f)*(.6+.4*ws[i])
        p+=[(a+w*r.uniform(.3,.42),y-h*.55),(a+w*r.uniform(.45,.55),y-h),(a+w*r.uniform(.62,.72),y-h*.5),(a+w,y-h*r.uniform(.05,.25))]; a+=w
    return poly(p+[(x1,H)])
def dead(x,y,s,seed):
    """A bare burnt tree."""
    r=random.Random(seed); o=[]
    def go(x,y,a,l,w):
        x2,y2=x+l*math.cos(a),y+l*math.sin(a); o.append(f'<path d="M{x:.0f} {y:.0f}L{x2:.0f} {y2:.0f}" stroke-width="{w:.1f}"/>')
        if w>s*.022:
            for d in (-1,1): go(x2,y2,a+d*r.uniform(.25,.7),l*r.uniform(.65,.85),w*.68)
    go(x,y,-1.57+r.uniform(-.15,.15),s*.36,s*.1); return '<g stroke="#140a16" stroke-linecap="round">'+''.join(o)+'</g>'
small=[]
def post(x,y,h):
    """A small ward planted on the bank."""
    w=h*.09; small.append((x,y-h*1.02,h*.13))
    return f'<path d="M{x-w} {y}L{x-w*.7} {y-h*.8}h{w*1.4}L{x+w} {y}Z" fill="#2b2040"/><path d="M{x} {y-h*.72}c{-h*.3} {-h*.02} {-h*.32} {-h*.3} {-h*.16} {-h*.5}c{-h*.02} {h*.2} {h*.02} {h*.3} {h*.16} {h*.34}c{h*.14} {-h*.04} {h*.18} {-h*.14} {h*.16} {-h*.34}c{h*.16} {h*.2} {h*.14} {h*.48} {-h*.16} {h*.5}Z" fill="#3a2b58"/>'
EX,EY,ER=1960,262,104
# keep on the cliff, back to front
block(1770,1850,560,840,17,18,2,.86,head=8,slits=[(.4,700)],win=[(.45,620,20)])
block(2150,2250,530,860,18,20,3,.86,head=9,slits=[(.4,700)],win=[(.45,600,22)]); flag(2200,512,70,44)
block(1840,2170,640,860,20,20,4,.92,slits=[(.1,700),(.9,700)])
block(1660,1745,690,900,16,17,5,.94,head=8,win=[(.42,745,20)])
block(1735,1900,760,900,17,17,6,.95,slits=[(.3,810),(.7,810)])
block(2085,2330,750,920,18,18,7,.95,win=[(.3,800,20),(.6,800,20)])
# the sentry tower
block(1870,2050,470,900,26,28,1,1,head=22,shadow=.38,slits=[(.22,800),(.72,640)],win=[(.17,600,24),(.17,700,24)])
block(1960-88,1960-20,745,900,17,18,8,1,head=8,slits=[(.4,810)]); block(1960+20,1960+88,745,900,17,18,9,1,head=8,slits=[(.4,810)])
banner(1934,556,82,160)
out.append('<path d="M1934 905v-74q26 -44 52 0v74Z" fill="#f0a24a"/><path d="M1948 800v110M1972 800v110M1934 852h52" stroke="#1d1220" stroke-width="9"/>')
castle=''.join(out); out.clear()
# the ward on its roof: a carved post with two horns holding the eye
def horn(k):
    q=lambda x,y:f'{EX+k*x:.0f} {EY+y:.0f}'
    d=f'M{q(0,196)}C{q(80,190)} {q(172,110)} {q(166,-6)}C{q(163,-62)} {q(138,-112)} {q(92,-158)}C{q(116,-96)} {q(128,-48)} {q(124,2)}C{q(118,72)} {q(62,116)} {q(0,122)}Z'
    hi=f'M{q(20,186)}C{q(90,172)} {q(160,100)} {q(157,-6)}C{q(154,-52)} {q(136,-92)} {q(108,-128)}'
    bands=''.join(f'<path d="M{q(*a)}L{q(*b)}" stroke="#e0a94a" stroke-width="11"/><path d="M{q(*a)}L{q(*b)}" stroke="#6b4316" stroke-width="3" transform="translate(0 6)"/>' for a,b in (((121,34),(166,42)),((80,98),(112,136)),((124,-46),(160,-54))))
    return f'<path d="{d}" fill="url(#horn)" stroke="#120b22" stroke-width="5"/><path d="{hi}" fill="none" stroke="#b9a4ea" stroke-width="{7 if k<0 else 3}" opacity=".75"/>{bands}'
ward=f"""<path d="M{EX-34} 470L{EX-24} {EY+118}H{EX+24}L{EX+34} 470Z" fill="url(#horn)" stroke="#120b22" stroke-width="5"/><path d="M{EX-38} 432h76M{EX-34} 404h68" stroke="#e0a94a" stroke-width="10"/>
<path d="M{EX-54} {EY+128}L{EX} {EY+212}L{EX+54} {EY+128}Z" fill="#4b3a78" stroke="#120b22" stroke-width="5"/>{horn(-1)}{horn(1)}
<circle cx="{EX}" cy="{EY}" r="{ER}" fill="url(#orb)" stroke="#0c0718" stroke-width="7"/><circle cx="{EX}" cy="{EY}" r="{ER-8}" fill="none" stroke="#8f6cf0" stroke-width="4" opacity=".8"/>"""
river='M1010 792C1075 800 1090 812 1040 830S905 868 985 905S1330 950 1290 1010S1010 1090 960 1230L1720 1230C1660 1130 1600 1070 1590 1000S1390 905 1240 884S1110 850 1160 826S1130 796 1070 790Z'
bank=lambda x:905+16*math.sin(x/170)
GREEN=['#1f4a3a','#2a5a40','#173a33']; BURNT=['#3b1c2a','#4a2229','#2a1424']
r=random.Random(3); stairs='<path d="M1930 900C1922 960 1850 1000 1800 1060S1730 1150 1720 1230H1900C1900 1160 1935 1100 1965 1050S1996 950 1990 900Z" fill="#1c1636"/>'
for i in range(17):
    t=i/16; y=903+300*t; cx=1960-150*t-30*math.sin(t*3.1); w=27+52*t
    stairs+=f'<path d="M{cx-w:.0f} {y:.0f}h{2*w:.0f}l4 {8+6*t:.0f}h{-2*w-8:.0f}Z" fill="{r.choice(["#a093c4","#8d80b3","#b3a5d4"])}"/>'
svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{''.join(defs)}
<linearGradient id="sky" x2="0" y2="1"><stop offset="0" stop-color="#100b2c"/><stop offset=".3" stop-color="#2a1c66"/><stop offset=".5" stop-color="#5a3a94"/><stop offset=".62" stop-color="#b0659c"/><stop offset=".69" stop-color="#f0a184"/></linearGradient>
<linearGradient id="lit" x2="1"><stop offset="0" stop-color="#b3a3cf"/><stop offset=".55" stop-color="#7d6fa3"/><stop offset="1" stop-color="#4d4372"/></linearGradient>
<linearGradient id="foot" x2="0" y2="1"><stop offset="0" stop-color="#141830" stop-opacity="0"/><stop offset="1" stop-color="#14202c" stop-opacity=".85"/></linearGradient>
<linearGradient id="cloth" x2="1"><stop offset="0" stop-color="#8258ea"/><stop offset="1" stop-color="#38208a"/></linearGradient>
<linearGradient id="folds" x2=".34" spreadMethod="repeat"><stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".5" stop-color="#0c0428" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>
<linearGradient id="horn" x2="1" y2=".3"><stop offset="0" stop-color="#8a78bb"/><stop offset=".5" stop-color="#54447f"/><stop offset="1" stop-color="#2c2250"/></linearGradient>
<radialGradient id="orb"><stop offset="0" stop-color="#1c0f4a"/><stop offset=".7" stop-color="#150a38"/><stop offset="1" stop-color="#3b2391"/></radialGradient>
<linearGradient id="water" x2="0" y2="1"><stop offset="0" stop-color="#f3b0a0"/><stop offset=".18" stop-color="#a877c8"/><stop offset=".5" stop-color="#4a4fae"/><stop offset="1" stop-color="#1d2560"/></linearGradient>
<linearGradient id="green" x2="0" y2="1"><stop offset="0" stop-color="#4f8a5c"/><stop offset=".4" stop-color="#27553f"/><stop offset="1" stop-color="#0f2422"/></linearGradient>
<linearGradient id="burnt" x2="0" y2="1"><stop offset="0" stop-color="#8c3d3c"/><stop offset=".35" stop-color="#4c2230"/><stop offset="1" stop-color="#1a0d1c"/></linearGradient>
<linearGradient id="cliff" x2="1" y2="1"><stop offset="0" stop-color="#7a6c9e"/><stop offset=".5" stop-color="#443a66"/><stop offset="1" stop-color="#1a1532"/></linearGradient>
<linearGradient id="m1" x2="0" y2="1"><stop offset=".5" stop-color="#7a4a92"/><stop offset=".7" stop-color="#c0708f"/></linearGradient>
<linearGradient id="m2" x2="0" y2="1"><stop offset="0" stop-color="#3a1a3c"/><stop offset=".6" stop-color="#8a3344"/></linearGradient>
<radialGradient id="fire"><stop offset="0" stop-color="#ff6a3c" stop-opacity=".85"/><stop offset="1" stop-color="#ff3c3c" stop-opacity="0"/></radialGradient>
<filter id="tex" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="5" seed="3"/><feDiffuseLighting surfaceScale="5" lighting-color="#fff"><feDistantLight azimuth="200" elevation="42"/></feDiffuseLighting></filter>
<filter id="rock" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".018 .009" numOctaves="6" seed="12"/><feDiffuseLighting surfaceScale="16" lighting-color="#fff"><feDistantLight azimuth="205" elevation="38"/></feDiffuseLighting></filter>
<filter id="cloud1" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0021 .0046" numOctaves="7" seed="23"/><feColorMatrix values="0 0 0 0 .62  0 0 0 0 .42  0 0 0 0 .78  0 5 0 0 -2.5"/></filter>
<filter id="cloud2" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0021 .0046" numOctaves="7" seed="23"/><feOffset dx="30" dy="-40"/><feColorMatrix values="0 0 0 0 .10  0 0 0 0 .07  0 0 0 0 .26  0 5 0 0 -2.7"/></filter>
<filter id="cloud3" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".004 .015" numOctaves="6" seed="8"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .68  0 0 0 0 .55  4 0 0 0 -2.1"/></filter>
<filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012 .06" numOctaves="5" seed="6"/><feColorMatrix values="0 0 0 0 .04  0 0 0 0 .05  0 0 0 0 .10  0 4 0 0 -1.9"/></filter>
<filter id="wv" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".006 .09" numOctaves="4" seed="4"/><feColorMatrix values="0 0 0 0 .95  0 0 0 0 .75  0 0 0 0 1  4 0 0 0 -2.15"/></filter>
<filter id="leaf" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="3" seed="2"/><feDisplacementMap in="SourceGraphic" scale="34" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="4" seed="5"/><feDisplacementMap in="SourceGraphic" scale="40" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<linearGradient id="fg" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".55" stop-color="#fff"/></linearGradient><mask id="fade"><rect y="520" width="{W}" height="300" fill="url(#fg)"/></mask>
<clipPath id="rv"><path d="{river}"/></clipPath>
<clipPath id="cl"><path d="M1600 1220C1612 1130 1575 1085 1612 1010C1636 965 1622 930 1660 892C1760 862 2200 868 2420 890V1220Z"/></clipPath></defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="800" filter="url(#cloud1)" opacity=".6"/><rect width="{W}" height="800" filter="url(#cloud2)" opacity=".75"/><g mask="url(#fade)"><rect y="520" width="{W}" height="300" filter="url(#cloud3)" opacity=".6"/></g>
<ellipse cx="1080" cy="800" rx="700" ry="120" fill="#ffc29a" opacity=".6" filter="url(#blur)"/>
<path d="{ridge(735,24,80,31,20)}" fill="url(#m1)" opacity=".8"/>
<ellipse cx="330" cy="740" rx="560" ry="200" fill="url(#fire)"/>
<path d="{spires(800,5,-40,900,120,260,11)}" fill="url(#m2)"/>
<path d="{ridge(778,9,46,61,-30)}" fill="url(#green)"/><path d="M-20 1220V796C300 776 700 802 1010 792C1075 800 1090 812 1040 830S905 868 985 905S1330 950 1290 1010S1010 1090 960 1230Z" fill="url(#burnt)"/>
<g clip-path="none"><rect y="800" width="{W}" height="400" filter="url(#gr)" opacity=".6"/></g>
<path d="{river}" fill="url(#water)"/><g clip-path="url(#rv)"><rect y="780" width="{W}" height="420" filter="url(#wv)" opacity=".6"/></g><path d="{river}" fill="none" stroke="#0d0c22" stroke-width="7" opacity=".55"/>
{trees(60,1180,1700,lambda x:812+(x-1180)*.02,10,22,51,GREEN)}
{trees(44,-20,900,lambda x:826,8,18,52,BURNT,'#e0624a')}
{trees(44,1420,1640,lambda x:880+(x-1420)*.12,18,34,53,GREEN)}
{''.join(dead(x,y,s,i) for i,(x,y,s) in enumerate(((90,905,150),(235,868,105),(420,900,150),(590,860,95),(720,905,140),(860,868,90),(330,985,190),(30,1010,210))))}
{post(880,960,125)}{post(1440,935,115)}
<g clip-path="url(#cl)" ><rect x="1540" y="840" width="900" height="380" fill="url(#cliff)"/><rect x="1540" y="840" width="900" height="380" filter="url(#rock)" style="mix-blend-mode:multiply" opacity=".9"/></g>
{stairs}{castle}{ward}
{trees(40,1650,1870,lambda x:884,14,30,61,GREEN)}{trees(46,2050,2420,lambda x:900,18,38,62,GREEN)}
{trees(44,1590,2420,lambda x:1165-(x-1590)*.06,40,78,72,['#14352f','#1a4236','#0f2826'])}
{trees(40,-30,900,lambda x:1150+20*math.sin(x/130),36,66,73,['#2a1422','#381a28','#1c0e1c'],'#b8484a')}
</svg>"""
import json
open(OUT+'.json','w').write(json.dumps(dict(eye=(EX,EY,ER),small=small,banners=eyes)))
open(OUT,'w').write(f'<body style="margin:0;width:{W}px;height:{H}px;overflow:hidden">{svg}')
