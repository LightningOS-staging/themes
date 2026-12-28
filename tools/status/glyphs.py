# SPDX-FileCopyrightText: 2026 LightningOS
# SPDX-License-Identifier: Apache-2.0
import math
DIM=.3
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
# Every icon is draw(level 0..4) -> SVG elements on an 18x14 grid (1 unit = 1dp).

def C(x,y,r): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>'
def R(x,y,w,h,r=0): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(min(r,w/2,h/2))}"/>'
def F(d): return f'<path d="{d}"/>'
def S(d,w,cap='round',extra=''):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{f(w)}" stroke-linecap="{cap}" stroke-linejoin="round"{extra}/>'
def G(body,on=True): return body if on else f'<g opacity="{DIM}">{body}</g>'
def P(parts):  # part i lights at level i+1
    return lambda l:''.join(G(p,i<l) for i,p in enumerate(parts))
def pt(r,a,cx=9,cy=13):
    a=math.radians(a); return cx+r*math.sin(a), cy-r*math.cos(a)
def xy(p): return f'{f(p[0])} {f(p[1])}'
def arc(r,a0=-45,a1=45,cx=9,cy=13):
    return f'M{xy(pt(r,a0,cx,cy))}A{f(r)} {f(r)} 0 {int(a1-a0>180)} 1 {xy(pt(r,a1,cx,cy))}'
def poly(pts): return 'M'+'L'.join(xy(p) for p in pts)+'Z'
N=[0]
def nid():
    N[0]+=1; return f'u{N[0]}'
def fill(shape,top,bot):  # dim silhouette filling bottom-up
    def draw(l):
        s=G(shape,False)
        if l:
            u=nid(); y=bot-(bot-top)*l/4
            s+=f'<clipPath id="{u}"><rect x="0" y="{f(y)}" width="18" height="{f(14-y)}"/></clipPath><g clip-path="url(#{u})">{shape}</g>'
        return s
    return draw

X=[1.6+i*4 for i in range(4)]; H=(4,7,9.5,12); RAD=(5,8.1,11.1)
def bars(fn): return [fn(i,X[i],13-H[i],H[i]) for i in range(4)]
def waves(fn,dot=None): return [dot or C(9,11.4,1.6)]+[fn(i,r) for i,r in enumerate(RAD)]
def pill(i,x,t,h): return R(x,t,2.8,h,1.4)
def warc(i,r): return S(arc(r),2)
PULSE_S=P(bars(pill)); PULSE_W=P(waves(warc))

# ---------- matched pairs: (name, note, signal, wifi)
def beads_s(l): return ''.join(pill(i,x,13-H[i],H[i]) if i<l else G(C(x+1.4,11.6,1.4),False) for i,x in enumerate(X))
def beads_w(l): return G(C(9,11.2,1.8),l>=1)+''.join(S(arc(r),2.2) if l>=i+2 else G(S(arc(r),1.1),False) for i,r in enumerate((4.7,7.8,10.9)))
def hollow_s(l): return ''.join(pill(i,x,13-H[i],H[i]) if i<l else f'<g opacity=".55">'+S(f'M{f(x+.5)} {f(13-H[i]+1.4)}a.9 .9 0 0 1 1.8 0V11.6a.9 .9 0 0 1 -1.8 0Z',.9)+'</g>' for i,x in enumerate(X))
def tube(r):
    a,b=r+1.15,r-1.15
    return S(f'M{xy(pt(a,-45))}A{f(a)} {f(a)} 0 0 1 {xy(pt(a,45))}L{xy(pt(b,45))}A{f(b)} {f(b)} 0 0 0 {xy(pt(b,-45))}Z',.8)
def hollow_w(l): return (C(9,11.4,1.8) if l>=1 else G(C(9,11.4,1.8),False))+''.join(S(arc(r),2.3) if l>=i+2 else '<g opacity=".55">'+tube(r)+'</g>' for i,r in enumerate(RAD))
def echo(body): return body
def segs(i,x,t,h): return ''.join(R(x,13-2.4-k*3.15,2.8,2.4,.7) for k in range(i+1))
def dashw(i,r):
    n=i+2; step=90/n
    return ''.join(S(arc(r,-45+k*step+3.5*8/r,-45+(k+1)*step-3.5*8/r),2) for k in range(n))
def split_s(i,x,t,h): return R(x,t,1.15,h,.55)+R(x+1.65,t,1.15,h,.55)
def split_w(i,r): return S(arc(r+.65,-44,44),.95)+S(arc(r-.65,-44,44),.95)
def cap_s(i,x,t,h): return C(x+1.4,11.6,1.4) if i==0 else C(x+1.4,t+1.4,1.4)+R(x,t+3.6,2.8,13-t-3.6,1.1)
def cap_w(i,r): return S(arc(r,-27,27),2)+C(*pt(r,-46),1.05)+C(*pt(r,46),1.05)
def notch_w(i,r):
    g=math.degrees(2.1/r)
    return S(arc(r,-47,-g),2)+S(arc(r,g,47),2)
def notch_s(i,x,t,h): return F(f'M{f(x)} {f(t)}L{f(x+1.4)} {f(t+1.5)}L{f(x+2.8)} {f(t)}V{f(12.3)}Q{f(x+2.8)} 13 {f(x+2.1)} 13H{f(x+.7)}Q{f(x)} 13 {f(x)} 12.3Z')
def wave_d(x,t):
    d=f'M{f(x+1.4)} 12.2'; y=12.2; s=1
    while y-t>2.2:
        d+=f'q{f(1.5*s)} -1.2 0 -2.4'; y-=2.4; s=-s
    return d+f'L{f(x+1.4)} {f(t+.8)}'
def wave_s(i,x,t,h): return S(wave_d(x,t),1.7)
def squig(r,a=45,amp=.6,n=None):
    n=n or max(2,round(r/2.6))
    pts=[pt(r,-a+2*a*k/(2*n)) for k in range(2*n+1)]
    d='M'+xy(pts[0])
    for k in range(2*n):
        m=-a+2*a*(k+.5)/(2*n); d+='Q'+xy(pt(r+(amp if k%2==0 else -amp)*2,m))+' '+xy(pts[k+1])
    return d
def squig_w(i,r): return S(squig(r),1.6)
def dot_s(i,x,t,h): return ''.join(C(x+1.4,11.7-k*3.3,1.35) for k in range(i+1))
def dot_w(i,r):
    n=i+3
    return ''.join(C(*pt(r,-44+88*k/(n-1)),1.15) for k in range(n))
def dia(cx,cy,w,h): return F(f'M{f(cx)} {f(cy-h)}Q{f(cx+w*.45)} {f(cy-h*.45)} {f(cx+w)} {f(cy)}Q{f(cx+w*.45)} {f(cy+h*.45)} {f(cx)} {f(cy+h)}Q{f(cx-w*.45)} {f(cy+h*.45)} {f(cx-w)} {f(cy)}Q{f(cx-w*.45)} {f(cy-h*.45)} {f(cx)} {f(cy-h)}Z')
def gem_s(i,x,t,h): return dia(x+1.4,13-h/2,1.9,h/2)
def gem_w(i,r): return S(arc(r),1.2)+''.join(C(*pt(r,a),1.3) for a in (-45,0,45))
def hexa(cx,cy,r): return S(poly([pt(r,a,cx,cy) for a in range(30,390,60)]),.5)+F(poly([pt(r,a,cx,cy) for a in range(30,390,60)]))
def hex_w(i,r): return S(f'M{xy(pt(r,-58))}L{xy(pt(r,-22))}L{xy(pt(r,22))}L{xy(pt(r,58))}',1.7)
def step_w(i,r):  # square-cornered brackets
    hw=r*.74; top=13-r
    return S(f'M{f(9-hw)} {f(top+2.3)}V{f(top+1)}Q{f(9-hw)} {f(top)} {f(10-hw)} {f(top)}H{f(8+hw)}Q{f(9+hw)} {f(top)} {f(9+hw)} {f(top+1)}V{f(top+2.3)}',1.8)
def brk_s(i,x,t,h): return S(f'M{f(x+2.3)} {f(t+.6)}H{f(x+.7)}V12.4H{f(x+2.3)}',1.2)
def drop(cx,cy,r):  # round base, pointed top
    return F(f'M{f(cx)} {f(cy-r*2)}C{f(cx+r*.5)} {f(cy-r*1.2)} {f(cx+r)} {f(cy-r*.6)} {f(cx+r)} {f(cy)}A{f(r)} {f(r)} 0 0 1 {f(cx-r)} {f(cy)}C{f(cx-r)} {f(cy-r*.6)} {f(cx-r*.5)} {f(cy-r*1.2)} {f(cx)} {f(cy-r*2)}Z')
def leaf_w(i,r):
    a,b=pt(r,-48),pt(r,48); m=2*(13-r)-a[1]
    return F(f'M{xy(a)}Q9 {f(m-1.7)} {xy(b)}Q9 {f(m+2.3)} {xy(a)}Z')
def taper_s(i,x,t,h): return F(f'M{f(x+1.4)} {f(t)}C{f(x+2.2)} {f(t+h*.4)} {f(x+3.1)} {f(13-2.4)} {f(x+3)} 11.5A1.6 1.6 0 0 1 {f(x-.2)} 11.5C{f(x-.3)} 10.6 {f(x+.6)} {f(t+h*.4)} {f(x+1.4)} {f(t)}Z')
def duo_s(i,x,t,h): return f'<g opacity=".45">{R(x,t,2.8,h,1.4)}</g>'+R(x,13-max(2.8,h*.5),2.8,max(2.8,h*.5),1.4)
def duo_w(i,r): return f'<g opacity=".45">{S(arc(r),2.2)}</g>'+S(arc(r,-18,18),2.2)
def knot_s(i,x,t,h): return S(f'M{f(x+1.4)} {f(t+1.2)}V11.8',1)+C(x+1.4,t+1.2,1.2)+C(x+1.4,11.8,1.2)
def knot_w(i,r): return S(arc(r,-43,43),1)+C(*pt(r,-43),1.25)+C(*pt(r,43),1.25)
def rail_s(l): return G(S('M2 13H16',1.2),True)+''.join(G(R(x+.3,13-H[i]-.2,2.2,H[i]-1.8,1.1),i<l) for i,x in enumerate(X))
def rail_w(l): return G(C(9,11.6,1.4),l>=1)+S('M2.5 13.4H15.5',.8)+''.join(G(S(arc(r,-52,52),1.7),l>=i+2) for i,r in enumerate(RAD))
def badge_s(l):
    return ''.join(G(R(x,13-H[i],2.8,H[i],1.4),i<l) for i,x in enumerate(X) if i)+G(F(poly([(3.6,7.6),(1,11),(2.6,11),(2,13.6),(4.8,10),(3.2,10)])),l>=1)
def badge_w(l):
    return G(F('M10 8.6L7.4 11.4H8.9L8 13.8L10.8 10.8H9.3Z'),l>=1)+''.join(G(S(arc(r,-47,47),1.9),l>=i+2) for i,r in enumerate((6,8.8,11.6)))
def tile_s(i,x,t,h): return R(x,t,2.8,2.8,.9)+S(f'M{f(x+1.4)} {f(t+4)}V12.4',1.2) if h>4.5 else R(x,t+1.2,2.8,2.8,.9)
def tile_w(i,r):
    return ''.join(f'<g transform="rotate({a} {xy(pt(r,a))})">{R(pt(r,a)[0]-1.1,pt(r,a)[1]-1.1,2.2,2.2,.5)}</g>' for a in [-45+90*k/(i+2) for k in range(i+3)])

def echo_s(i,x,t,h): return R(x,7-h/2,2.8,h,1.4)
def echo_w(i,r): return S(arc(r*1.05,58,122,3,7),2)
def neon_s(i,x,t,h): return f'<g opacity=".35">{R(x-.3,t-.3,3.4,h+.6,1.7)}</g>'+R(x+.8,t+.8,1.2,h-1.6,.6)
def neon_w(i,r): return f'<g opacity=".35">{S(arc(r),2.8)}</g>'+S(arc(r),1)
def marker(parts,thin):
    return lambda l:''.join(parts[i] if i==l-1 else (f'<g opacity=".6">{thin[i]}</g>' if i<l else G(thin[i],False)) for i in range(4))
mark_s=marker(bars(lambda i,x,t,h:R(x-.2,t,3.2,h,1.6)),bars(lambda i,x,t,h:R(x+.5,t,1.8,h,.9)))
mark_w=marker(waves(lambda i,r:S(arc(r),2.7),C(9,11.3,1.8)),waves(lambda i,r:S(arc(r),1.4),C(9,11.4,1.2)))

def pp(s,w,dot=None): return P(bars(s)),P(waves(w,dot))
PAIRS=[('Pulse','Pills and round arcs.',PULSE_S,PULSE_W),
 ('Beads','Unlit levels rest as dots and hairlines.',beads_s,beads_w),
 ('Sweep','Quarter arcs.',P([C(5.2,11.2,1.8)]+[S(f'M4.4 {f(13-r)}A{r} {r} 0 0 1 {f(4.4+r)} 13',1.9) for r in RAD]),P(waves(warc,C(9,11.2,1.8)))),
 ('Hollow','Unlit levels are empty outlines.',hollow_s,hollow_w),
 ('Segments','LED blocks and dashes.',*pp(segs,dashw)),
 ('Crown','Detached round heads.',*pp(cap_s,cap_w)),
 ('Notch','V-cut tops, parted arcs.',*pp(notch_s,notch_w,R(7.9,10,2.2,3,1.1))),
 ('Squiggle','Wavy lines.',*pp(wave_s,squig_w)),
 ('Dots','Built only from dots.',*pp(dot_s,dot_w)),
 ('Hive','Hexagons and angular arcs.',*pp(lambda i,x,t,h:''.join(hexa(x+1.4,11.6-k*3.3,1.25) for k in range(i+1)),hex_w,hexa(9,11.3,1.7))),
 ('Frame','Square-cornered brackets.',*pp(brk_s,step_w,R(7.6,10.2,2.8,2.8,.8))),
 ('Ink','Tapered brush strokes.',*pp(taper_s,leaf_w)),
 ('Duotone','Two tones inside each level.',*pp(duo_s,duo_w)),
 ('Ground','Levels standing on a base line.',rail_s,rail_w),
 ('Echo','Centred capsules and side waves.',*pp(echo_s,echo_w,C(3,7,1.8))),
 ('Neon','Bright core with a halo.',*pp(neon_s,neon_w)),
 ('Marker','The current level stands out.',mark_s,mark_w),
 ('Bolt','A small bolt marks level one.',badge_s,badge_w),
]

# ---------- signal only
def ringseg(cx,cy,r,a0,a1,w,cap='butt'): return S(arc(r,a0,a1,cx,cy),w,cap)
def star(cx,cy,r): return dia(cx,cy,r,r)
HEART='M9 13.2C5 10.6 2 8.2 2 5.2C2 2.8 3.8 1.2 5.8 1.2C7.2 1.2 8.4 2 9 3.2C9.6 2 10.8 1.2 12.2 1.2C14.2 1.2 16 2.8 16 5.2C16 8.2 13 10.6 9 13.2Z'
BOLT='M10.6 0L3.6 8H8L6.8 14L14.4 5.4H9.8Z'
def sq(cx,cy,r,rr,w): return S(f'M{f(cx-r+rr)} {f(cy-r)}H{f(cx+r-rr)}Q{f(cx+r)} {f(cy-r)} {f(cx+r)} {f(cy-r+rr)}V{f(cy+r-rr)}Q{f(cx+r)} {f(cy+r)} {f(cx+r-rr)} {f(cy+r)}H{f(cx-r+rr)}Q{f(cx-r)} {f(cy+r)} {f(cx-r)} {f(cy+r-rr)}V{f(cy-r+rr)}Q{f(cx-r)} {f(cy-r)} {f(cx-r+rr)} {f(cy-r)}Z',w)
def digit(l):
    seg={0:'abcdef',1:'bc',2:'abged',3:'abgcd',4:'fgbc'}[l]
    d={'a':'M6 2H12','b':'M12 2V7','c':'M12 7V12','d':'M6 12H12','e':'M6 7V12','f':'M6 2V7','g':'M6 7H12'}
    return ''.join(S(d[k],2) for k in seg)+''.join(G(C(2,11.6-i*3.2,1.2),i<l) for i in range(4))
FLAME='M9.6 .4C10.4 3.4 15 5 15 9C15 11.8 12.4 13.6 9 13.6S3 11.8 3 9C3 6.6 4.6 5.4 5.6 4C6.2 5.4 6.8 6 7.6 6.2C7.2 3.8 8 1.8 9.6 .4Z'
MOON='M10.5 .8A6.3 6.3 0 1 0 15.8 10.2A5.4 5.4 0 0 1 10.5 .8Z'
SIG=[('Ring','Quarter ring.',P([ringseg(9,7,4.9,7+i*90,83+i*90,2.6) for i in range(4)])),
 ('Dial','Gauge.',lambda l:P([ringseg(9,11.5,6.8,-87+i*45,-48+i*45,3.2) for i in range(4)])(l)+C(9,11.5,1.6)),
 ('Quad','Four tiles.',P([R(x,y,5.6,5.6,1.9) for x,y in ((3,7.4),(3,1),(9.4,1),(9.4,7.4))])),
 ('Pins','Round-headed stems.',P([R(2.4+i*4,y,1.2,13-y,.6)+C(3+i*4,y,1.6) for i,y in enumerate((9.5,7,4.6,2.6))])),
 ('Meter','Four cells in a capsule.',lambda l:S('M5 3.5H13A3.5 3.5 0 0 1 13 10.5H5A3.5 3.5 0 0 1 5 3.5Z',1)+''.join(G(R(3.4+i*2.9,5.2,2.3,3.6,.9),i<l) for i in range(4))),
 ('Equal','Equal-height capsules.',P([R(X[i],2,2.8,10,1.4) for i in range(4)])),
 ('Trail','Four dots in a row.',P([C(2.7+i*4.2,7,1.8) for i in range(4)])),
 ('Compass','Four diamonds.',P([dia(x,y,3,3) for x,y in ((5.6,7),(9,3.6),(12.4,7),(9,10.4))])),
 ('Clover','Four petals.',P([f'<g transform="rotate({a} 9 7)">{F("M9.4 6.6C8.2 2.4 9.6 .6 12 .8C14.4 1 15.8 2.4 15.4 4.2C14.9 6.4 12.6 7 9.4 6.6Z")}</g>' for a in (0,90,180,270)])),
 ('Tank','Disc filling up.',lambda l:S('M9 .9a6.1 6.1 0 1 1 -.01 0Z',1)+(fill(C(9,7,4.5),2.5,11.5)(l) if l else '')),
 ('Volt','Bolt filling up.',fill(F(BOLT),0,14)),
 ('Heart','Heart filling up.',fill(F(HEART),1.2,13.2)),
 ('Sparkle','Growing stars.',P([F(f'M{x} {y-q}Q{x} {y} {x+q} {y}Q{x} {y} {x} {y+q}Q{x} {y} {x-q} {y}Q{x} {y} {x} {y-q}Z') for x,y,q in ((2,11.2,1.8),(5,7.2,2.3),(8.8,10,2.9),(13.6,4.6,4.2))])),
 ('Rain','Drops in a row.',P([drop(2.7+i*4.2,9.4,1.7) for i in range(4)])),
 ('Orbit','Dots climbing an arc.',P([C(*pt(9,a,11.5,12),r) for a,r in zip((-85,-57,-27,6),(1.2,1.5,1.9,2.3))])),
 ('Cross','Plus sign, arm by arm.',P([R(7.3,.8,3.4,4.6,1.5),R(10.6,5.3,4.6,3.4,1.5),R(7.3,8.6,3.4,4.6,1.5),R(2.8,5.3,4.6,3.4,1.5)])),
 ('Pulse Line','Heartbeat trace.',P([S(d,1.8) for d in ('M1 9H3.6','M3.6 9L5.6 5L7 9','M7 9L9.6 1.5L12 12.5','M12 12.5L13.6 9H17')])),
 ('Stack','Level strips.',P([R(3,10.6-i*3.2,12,2.4,1.2) for i in range(4)])),
 ('Digits','Level as a number.',digit),
 ('Shield','Shield filling up.',fill(F('M9 .6L15.4 3V7Q15.4 11.4 9 13.6Q2.6 11.4 2.6 7V3Z'),.6,13.6)),
 ('Honey','Honeycomb cells.',P([F(poly([pt(3.4,a,x,y) for a in range(30,390,60)])) for x,y in ((4.2,9.8),(10.6,9.8),(7.4,4.3),(13.8,4.3))])),
 ('Flame','Flame filling up.',fill(F(FLAME),.4,13.6)),
 ('Bricks','Brick wall, bottom first.',P([R(x,y,7.4,5,1.4) for x,y in ((1.3,8),(9.3,8),(1.3,2),(9.3,2))])),
 ('Moon','Crescent filling up.',fill(F(MOON),.8,13.4)),
 ('Corners','Viewfinder corners.',P([S(d,2) for d in ('M2.5 9V11.5Q2.5 12.5 3.5 12.5H6','M2.5 5V2.5Q2.5 1.5 3.5 1.5H6','M12 1.5H14.5Q15.5 1.5 15.5 2.5V5','M15.5 9V11.5Q15.5 12.5 14.5 12.5H12')])),
]

# ---------- Wi-Fi only
def fan(d,n=4): return P(d)
def ellipse(a,L=7.5,w=2.7): return f'<ellipse cx="9" cy="{f(13-L)}" rx="{f(w/2)}" ry="3.3" transform="rotate({a} 9 13)"/>'
def arch(r): return S(f'M{f(9-r*.75)} 13V{f(13-r*.55)}Q{f(9-r*.75)} {f(13-r)} 9 {f(13-r)}Q{f(9+r*.75)} {f(13-r)} {f(9+r*.75)} {f(13-r*.55)}V13',1.5)
CLOUD='M5 12.6A3.8 3.8 0 0 1 4.4 5.1A5 5 0 0 1 13.9 4.8A3.9 3.9 0 0 1 13.4 12.6Z'
HOUSE='M8 .9Q9 .2 10 .9L15.4 5.2Q16 5.8 16 6.6V12Q16 13.4 14.6 13.4H3.4Q2 13.4 2 12V6.6Q2 5.8 2.6 5.2Z'
WIF=[('Broadcast','Waves on both sides.',P([C(9,7,1.7)]+[S(arc(r,s-a,s+a,9,7),1.5) + S(arc(r,s+180-a,s+180+a,9,7),1.5) for r,a,s in ((3.6,48,90),(6,45,90),(8.3,40,90))])),
 ('Twin','Arcs parted down the middle.',P(waves(lambda i,r:S(arc(r,-48,-math.degrees(1.5/r)),2)+S(arc(r,math.degrees(1.5/r),48),2),R(7.9,10,2.2,3,1.1)))),
 ('Side','Waves travelling right.',P([C(3.6,7,2)]+[S(arc(r,45,135,3.6,7),2) for r in (5,8.4,11.8)])),
 ('Beam','Fan from the top.',P([C(9,2.4,1.6)]+[S(arc(r,135,225,9,1),2) for r in RAD])),
 ('Portal','Rounded arches.',P([R(7.6,10,2.8,3,1.4)]+[arch(r) for r in RAD])),
 ('Flare','Short rays.',P([S(f'M{xy(pt(4,a))}L{xy(pt(11.3,a))}',2.3) for a in (-51,-17,17,51)])),
 ('Petals','Four rounded petals.',P([ellipse(a) for a in (-55.5,-18.5,18.5,55.5)])),
 ('Comet','Dots on a single arc.',P([C(*pt(8.4,a,9,11.5),1.8) for a in (-64,-22,22,64)])),
 ('Bubbles','Circles growing outward.',P([C(9,11.8,1.2),C(9,8.4,1.8),C(5.2,4,2.6),C(12.8,4,2.6)])),
 ('Drop Fill','Water drop filling up.',fill(drop(9,9,4.6),0,13.6)),
 ('Cloud','Cloud filling up.',fill(F(CLOUD),1,12.6)),
 ('Globe','Meridians.',P([C(9,7,1.7),S('M9 .9a3.2 6.1 0 1 1 -.01 0Z',1.1),S('M9 .9a6.1 6.1 0 1 1 -.01 0Z',1.1),S('M3.2 5H14.8M3.2 9H14.8',1.1)])),
 ('Router','Box with two antennas.',P([R(3,9.4,12,4,1.6),S('M5.5 9V5.2M12.5 9V5.2',1.6),S(arc(3,-50,50,9,7.6),1.6),S(arc(6,-50,50,9,7.6),1.6)])),
 ('Mast','Tower with side waves.',P([S('M6.8 13.2L9 6L11.2 13.2',1.5),C(9,4.6,1.7),S(arc(4,45,135,9,4.6),1.4)+S(arc(4,225,315,9,4.6),1.4),S(arc(6.8,55,125,9,4.6),1.4)+S(arc(6.8,235,305,9,4.6),1.4)])),
 ('Radar','Open rings.',P([C(9,7,1.6)]+[S(arc(r,30,330,9,7),1.2) for r in (3.1,4.7,6.3)])),
 ('Crest','Single soft hump per level.',P([C(9,11.8,1.3)]+[S(f'M{f(9-w)} {f(y+2)}C{f(9-w*.4)} {f(y+2)} {f(9-w*.45)} {f(y)} 9 {f(y)}S{f(9+w*.4)} {f(y+2)} {f(9+w)} {f(y+2)}',1.7) for w,y in ((4.2,7.4),(6.4,4.3),(8.4,1.2))])),
 ('Volt Waves','Bolt under waves.',badge_w),
 ('Home','House filling up.',fill(F(HOUSE),.4,13.4)),
 ('Dish','Satellite dish.',P([F('M2.2 4.6A6.2 6.2 0 0 0 10.9 13.3Z')+S('M6.5 9L8.6 6.9',1.4)]+[S(arc(r,5,85,8.6,6.9),1.5) for r in (1.6,4,6.4)])),
 ('Sunrise','Sun and rays.',P([F('M4.6 13A4.4 4.4 0 0 1 13.4 13Z'),S('M1 12H2.4M15.6 12H17',1.8),S('M3 6.6L4.4 7.9M15 6.6L13.6 7.9',1.8),S('M9 2V5.4',1.8)])),
 ('Pinwheel','Four curved blades.',P([f'<g transform="rotate({a} 9 7)">{F("M9 7C9 3.4 10.4 .6 13 .8C15 1.2 14.6 4.4 9 7Z")}</g>' for a in (0,90,180,270)])),
 ('Satellites','Core with four moons.',P([C(9,7,3)+S('M9 7',0)]+[C(x,y,1.6)+C(18-x,14-y,1.6) for x,y in ((3,7),(5,2.6),(13,2.6))])),
 ('Needle','Gauge needle.',lambda l:P([S(arc(8.6,-90+i*45+4,-45+i*45-4,9,11.5),2.4,'butt') for i in range(4)])(l)+S(f'M9 11.5L{xy(pt(5.2,(-90,-67,-22,22,67)[l],9,11.5))}',1.4)+C(9,11.5,1.8)),
]

# pairs that reuse two single designs
def _get(lst,n): return next(x[2] for x in lst if x[0]==n)
for name,a,b in (('Gauge','Dial','Needle'),('Liquid','Tank','Drop Fill'),('Bloom','Clover','Petals'),('Orbit','Orbit','Comet'),('Radar','Ring','Radar'),('Home','Bricks','Home')):
    PAIRS.append((name,f'{a} signal with {b} Wi-Fi.',_get(SIG,a),_get(WIF,b)))

