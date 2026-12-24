"""Nightfall Condensed: our own typeface, drawn here from scratch. Two cuts: Head (bold, narrow) and Text (medium, a little wider).
Every letter is a set of pen strokes; overlapping strokes are allowed in TrueType. Only numpy-free python, writes a plain .ttf.
usage: python typeface.py [preview folder]"""
import struct,math,pathlib,sys
OUT=pathlib.Path(__file__).resolve().parents[2]/"Assets/Hunt/Resources/Fonts"
CAP,XH,ASC,DESC=720,530,740,-170
class Cut:
    """s: vertical stem, t: horizontal stem, W: width factor, side: side bearing"""
    def __init__(k,name,style,s,t,W,side,weight): k.name,k.style,k.s,k.t,k.W,k.side,k.weight=name,style,s,t,W,side,weight; k.glyphs={}
    # ---- pen
    def pen(k,nx,ny,s=1,t=1):
        a,b=k.s*s/2,k.t*t/2; q=math.sqrt((a*nx)**2+(b*ny)**2) or 1; return a*a*nx/q,b*b*ny/q
    def round(k,pts,closed):
        """points (x,y[,r]) -> polyline with rounded corners (slightly squarish, like road signs)"""
        n=len(pts); out=[]
        for i,p in enumerate(pts):
            x,y=p[:2]; r=p[2] if len(p)>2 else 0
            if r==0 or(not closed and i in(0,n-1)): out.append((x,y)); continue
            a,b=pts[i-1],pts[(i+1)%n]; da=math.hypot(a[0]-x,a[1]-y); db=math.hypot(b[0]-x,b[1]-y)
            ra=min(r,da*(.5 if closed or i-1 not in(0,) else 1)); rb=min(r,db*(.5 if closed or i+1!=n-1 else 1)); r=min(ra,rb)
            ax,ay=x+(a[0]-x)/da*r,y+(a[1]-y)/da*r; bx,by=x+(b[0]-x)/db*r,y+(b[1]-y)/db*r; c=.60
            c1=(ax+(x-ax)*c,ay+(y-ay)*c); c2=(bx+(x-bx)*c,by+(y-by)*c); N=9
            for j in range(N+1):
                u=j/N; v=1-u; out.append(tuple(v**3*A+3*v*v*u*B+3*v*u*u*C+u**3*D for A,B,C,D in zip((ax,ay),c1,c2,(bx,by))))
        q=[out[0]]
        for p in out[1:]:
            if math.hypot(p[0]-q[-1][0],p[1]-q[-1][1])>.5: q.append(p)
        if closed and math.hypot(q[0][0]-q[-1][0],q[0][1]-q[-1][1])<=.5: q.pop()
        return q
    def stroke(k,*pts,closed=False,s=1,t=1):
        P=k.round(pts,closed); n=len(P); L=[];R=[]
        for i,(x,y) in enumerate(P):
            a=P[i-1] if closed or i else P[0]; b=P[(i+1)%n] if closed or i<n-1 else P[-1]
            d1=(x-a[0],y-a[1]); d2=(b[0]-x,b[1]-y); l1=math.hypot(*d1) or 1; l2=math.hypot(*d2) or 1
            if not closed and i==0: d1,l1=d2,l2
            if not closed and i==n-1: d2,l2=d1,l1
            dx,dy=d1[0]/l1+d2[0]/l2,d1[1]/l1+d2[1]/l2; l=math.hypot(dx,dy) or 1; nx,ny=-dy/l,dx/l; ox,oy=k.pen(nx,ny,s,t)
            m=1/max(.5,(d1[0]*d2[0]+d1[1]*d2[1])/(l1*l2)*.5+.5)**.5; L.append((x+ox*m,y+oy*m)); R.append((x-ox*m,y-oy*m))
        if closed:
            o,i=(L,R) if abs(area(L))>abs(area(R)) else (R,L); k.g+=[cw(o),cw(i)[::-1]]
        else: k.g.append(cw(L+R[::-1]))
    def poly(k,*p): k.g.append(cw(list(p)))
    def box(k,x0,y0,x1,y1): k.poly((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    def diag(k,x0,y0,x1,y1,w):   # slanted stem with flat ends; x at the left edge
        k.poly((x0,y0),(x0+w,y0),(x1+w,y1),(x1,y1))
    def put(k,ch,w,side=None,right=None):
        a=k.side if side is None else side; b=a if right is None else right
        k.glyphs[ch]=(round(w+a+b),[[(x+a,y) for x,y in c] for c in k.g]); k.g=[]
def area(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def cw(p): return p if area(p)<0 else p[::-1]
def draw(k):
    k.g=[]; s,t=k.s,k.t; h=s/2; v=t/2; H=CAP; X=XH; q=k.side; o=7   # o: overshoot of round shapes
    def bowl(w,y0,y1,r): k.stroke((h,y0+v,r),(w-h,y0+v,r),(w-h,y1-v,r),(h,y1-v,r),closed=True)
    W=lambda n:n*k.W
    R=W(178); w=W(400); D=s*1.10      # corner radius, normal capital width, diagonal stem width
    mid=H*.505
    # capitals
    a=W(440); k.diag(0,0,a/2-D/2-s*.04,H,D*.98); k.diag(a-D*.98,0,a/2-D/2+s*.06,H,D*.98); k.box(a*.20,H*.175,a*.80,H*.175+t); k.put('A',a,q*.30)
    k.box(0,0,s,H); k.stroke((h,H-v),(w-h,H-v,R*.9),(w-h,mid,R*.9),(h,mid)); k.stroke((h,mid),(w-h+4,mid,R*.9),(w-h+4,v,R*.9),(h,v)); k.put('B',w+4,q,q*.62)
    k.stroke((w-h,H*.690),(w-h,H-v+o,R),(h,H-v+o,R),(h,v-o,R),(w-h,v-o,R),(w-h,H*.310)); k.put('C',w,q*.80,q*.60)
    k.box(0,0,s,H); k.stroke((h,H-v),(w-h,H-v,R),(w-h,v,R),(h,v)); k.put('D',w,q,q*.80)
    e=W(345); k.box(0,0,s,H); [k.box(h,y,x,y+t) for y,x in((0,e),(H-t,e),(mid-v,e*.93))]; k.put('E',e,q,q*.50)
    k.box(0,0,s,H); [k.box(h,y,x,y+t) for y,x in((H-t,e),(mid-v-10,e*.92))]; k.put('F',e,q,q*.30)
    k.stroke((w-h,H*.700),(w-h,H-v+o,R),(h,H-v+o,R),(h,v-o,R),(w-h,v-o,R),(w-h,H*.50)); k.box(w*.52,H*.50-t,w,H*.50); k.put('G',w,q*.80,q*.85)
    k.box(0,0,s,H); k.box(w-s,0,w,H); k.box(h,mid-v,w-h,mid+v); k.put('H',w)
    k.box(0,0,s,H); k.put('I',s)
    j=W(300); k.stroke((j-h,H),(j-h,v-o,R),(h*.7,v-o,R),(h*.7,H*.25)); k.put('J',j,q*.35,q)
    a=W(420); k.box(0,0,s,H); k.poly((s*.8,H*.30),(s*.8,H*.30+D*1.35),(a-D*1.12,H),(a,H)); k.poly((a*.36,H*.52),(a*.36+D*.98,H*.62),(a+6,0),(a+6-D*1.12,0)); k.put('K',a,q,q*.12)
    k.box(0,0,s,H); k.box(h,0,W(330),t); k.put('L',W(330),q,q*.30)
    a=W(540); d=s*1.02; k.box(0,0,s*.96,H); k.box(a-s*.96,0,a,H); k.poly((0,H),(d,H),(a/2+d*.42,H*.20),(a/2-d*.42,H*.20)); k.poly((a,H),(a-d,H),(a/2-d*.42,H*.20),(a/2+d*.42,H*.20)); k.put('M',a)
    a=W(425); k.box(0,0,s*.97,H); k.box(a-s*.97,0,a,H); k.poly((0,H),(d*1.02,H),(a,0),(a-d*1.02,0)); k.put('N',a)
    bowl(w+6,-o,H+o,R); k.put('O',w+6,q*.80)
    k.box(0,0,s,H); k.stroke((h,H-v),(w-h,H-v,R),(w-h,H*.415,R),(h,H*.415)); k.put('P',w,q,q*.45)
    bowl(w+6,-o,H+o,R); k.poly((w*.52,H*.20),(w*.52+D*1.0,H*.20),(w+34,-70),(w+34-D*1.05,-70)); k.put('Q',w+6,q*.80)
    k.box(0,0,s,H); k.stroke((h,H-v),(w-h,H-v,R),(w-h,H*.44,R),(h,H*.44)); k.poly((w*.44,H*.47),(w*.44+D,H*.47),(w+14,0),(w+14-D*1.08,0)); k.put('R',w+8,q,q*.30)
    k.stroke((w-h,H*.715),(w-h,H-v+o,R*.92),(h,H-v+o,R*.92),(h,mid+2,R*.86),(w-h,mid-2,R*.86),(w-h,v-o,R*.92),(h,v-o,R*.92),(h,H*.285)); k.put('S',w,q*.62)
    a=W(385); k.box(0,H-t,a,H); k.box(a/2-h,0,a/2+h,H); k.put('T',a,q*.24)
    k.stroke((h,H),(h,v-o,R),(w-h,v-o,R),(w-h,H)); k.put('U',w,q*.92)
    a=W(430); k.diag(a/2-D/2,0,0,H,D*.98); k.diag(a/2-D/2,0,a-D*.98,H,D*.98); k.put('V',a,q*.22)
    a=W(630); z=D*.88; c=a*.285; k.diag(c-z/2-4,0,0,H,z); k.diag(c-z/2-4,0,a/2-z/2,H,z); k.diag(a-c-z/2+4,0,a/2-z/2,H,z); k.diag(a-c-z/2+4,0,a-z,H,z); k.put('W',a,q*.25)
    a=W(430); k.diag(0,0,a-D*1.06,H,D*1.06); k.diag(a-D*1.06,0,0,H,D*1.06); k.put('X',a,q*.18)
    k.box(a/2-h,0,a/2+h,H*.42); k.diag(a/2-D*.52,H*.36,0,H,D*1.0); k.diag(a/2-D*.48,H*.36,a-D,H,D*1.0); k.put('Y',a,q*.12)
    a=W(370); k.box(0,H-t,a,H); k.box(0,0,a,t); k.poly((0,t*.6),(D*1.18,t*.6),(a,H-t*.6),(a-D*1.18,H-t*.6)); k.put('Z',a,q*.45)
    # figures: one width, so counters do not jump
    f=W(372); r=W(166); F=lambda ch,wd=f:k.put(ch,wd,(f+2*q*.74-wd)/2)
    bowl(f,-o,H+o,r); F('0')
    a=W(230); k.box(a-s,0,a,H); k.poly((a-s*.6,H),(a-s*.6,H-t*1.25),(0,H*.755),(0,H*.755+t*1.12)); k.put('1',a,(f+2*q*.74-a)/2-4,(f+2*q*.74-a)/2+4)
    k.stroke((h,H*.69),(h,H-v+o,r),(f-h,H-v+o,r),(f-h,H*.52,r*.8),(h,v+4,0)); k.box(0,0,f,t); F('2')
    k.stroke((h,H*.72),(h,H-v+o,r),(f-h,H-v+o,r),(f-h,mid+6,r*.86),(f*.36,mid+6)); k.stroke((f*.36,mid+6),(f-h,mid+6,r*.86),(f-h,v-o,r),(h,v-o,r),(h,H*.28)); F('3')
    k.box(f*.60,0,f*.60+s,H*.56); k.box(0,H*.165,f+10,H*.165+t); k.poly((0,H*.165+t*.3),(0,H*.165+t*1.25),(f*.44,H),(f*.44+D*1.04,H),(D*1.0,H*.165+t*.6)); F('4',f+10)
    k.box(0,H-t,f*.93,H); k.stroke((h,H-v),(h,H*.565-4)); k.stroke((h*.96,H*.572),(f-h,H*.572,r),(f-h,v-o,r),(h,v-o,r),(h,H*.27)); F('5')
    k.stroke((f-h,H*.735),(f-h,H-v+o,r),(h,H-v+o,r),(h,H*.30)); bowl(f,-o,H*.588,r); F('6')
    k.box(0,H-t,f*.98,H); k.poly((f*.98,H-t*.4),(f*.98-D*1.10,H-t*.8),(f*.18,0),(f*.18+D*1.05,0),(f*.98,H-t)); F('7')
    u=f*.035; k.stroke((h+u,mid,r*.9),(f-h-u,mid,r*.9),(f-h-u,H-v+o,r*.9),(h+u,H-v+o,r*.9),closed=True); bowl(f,-o,mid+v,r*.96); F('8')
    k.stroke((h,H*.265),(h,v-o,r),(f-h,v-o,r),(f-h,H*.70)); bowl(f,H*.412,H+o,r); F('9')
    # small letters
    w=W(345); r=W(152); xo=X+o
    def arch(x0,x1,y=xo): k.stroke((x0+h,X*.52),(x0+h,y-v,r*.95),(x1-h,y-v,r*.95),(x1-h,0))
    k.stroke((h*1.2,X*.74),(h*1.2,xo-v,r*.9),(w-h,xo-v,r*.9),(w-h,0)); k.stroke((w-h,X*.585),(h,X*.585,r*.72),(h,v-o,r*.72),(w-h,v-o,r*.9),(w-h,X*.45)); k.put('a',w,q*.62,q*.92)
    k.box(0,0,s,H+10); bowl(w,-o,xo,r); k.put('b',w,q*.92,q*.70)
    c=w*.95; k.stroke((c-h,X*.665),(c-h,xo-v,r),(h,xo-v,r),(h,v-o,r),(c-h,v-o,r),(c-h,X*.335)); k.put('c',c,q*.70,q*.48)
    k.box(w-s,0,w,H+10); bowl(w,-o,xo,r); k.put('d',w,q*.70,q*.92)
    k.stroke((w-h,X*.30),(w-h,v-o,r),(h,v-o,r),(h,xo-v,r),(w-h,xo-v,r),(w-h,X*.455)); k.box(h,X*.445,w-h*.6,X*.445+t*.9); k.put('e',w,q*.70,q*.62)
    a=W(255); m=a*.26; k.stroke((m+h,0),(m+h,H+10-v,r*.8),(a+6,H+10-v)); k.box(0,X-t,a-4,X); k.put('f',a,q*.18,q*.10)
    k.stroke((w-h,X),(w-h,DESC+v+4,r),(h,DESC+v+4,r),(h,DESC*.42)); bowl(w,-o+6,xo,r); k.put('g',w,q*.70,q*.92)
    k.box(0,0,s,H+10); arch(0,w); k.put('h',w,q*.92,q*.86)
    k.box(0,0,s,X); k.box(0,X+t*.95,s,X+t*.95+s*.98); k.put('i',s,q*.92)
    k.stroke((s+22-h,X),(s+22-h,DESC+v+4,r*.62),(-34,DESC+v+4)); k.box(22,X+t*.95,s+22,X+t*.95+s*.98); k.put('j',s+22,q*.55,q*.92)
    a=W(355); k.box(0,0,s,H+10); k.poly((s*.8,X*.32),(s*.8,X*.32+D*1.12),(a-D*1.14,X),(a-4,X)); k.poly((a*.36,X*.55),(a*.36+D*.9,X*.66),(a+6,0),(a+6-D*1.1,0)); k.put('k',a,q*.92,q*.12)
    k.stroke((h,H+10),(h,v,r*.6),(h+s*.95+10,v)); k.put('l',s*1.42+10,q*.92,q*.30)
    a=W(545); k.box(0,0,s*.96,X); m=a/2; arch(0,m+h); arch(m-h,a); k.put('m',a,q*.92,q*.86)
    k.box(0,0,s,X); arch(0,w); k.put('n',w,q*.92,q*.86)
    bowl(w+4,-o,xo,r); k.put('o',w+4,q*.70)
    k.box(0,DESC,s,X); bowl(w,-o,xo,r); k.put('p',w,q*.92,q*.70)
    k.box(w-s,DESC,w,X); bowl(w,-o,xo,r); k.put('q',w,q*.70,q*.92)
    a=W(238); k.box(0,0,s,X); k.stroke((h,X*.45),(h,xo-v,r*.86),(a,xo-v)); k.put('r',a,q*.92,q*.10)
    a=W(318); m=X*.5; k.stroke((a-h,X*.72),(a-h,xo-v,r*.8),(h,xo-v,r*.8),(h,m+2,r*.70),(a-h,m-2,r*.70),(a-h,v-o,r*.8),(h,v-o,r*.8),(h,X*.28)); k.put('s',a,q*.52)
    a=W(258); m=a*.24; k.stroke((m+h,X+135),(m+h,v-o+4,r*.72),(a+2,v-o+4)); k.box(0,X-t,a,X); k.put('t',a,q*.18,q*.30)
    k.stroke((h,X),(h,v-o,r),(w-h,v-o,r),(w-h,X)); k.box(w-s,0,w,X); k.put('u',w,q*.86,q*.92)
    a=W(368); k.diag(a/2-D/2,0,0,X,D*.98); k.diag(a/2-D/2,0,a-D*.98,X,D*.98); k.put('v',a,q*.16)
    a=W(560); z=D*.88; c=a*.285; k.diag(c-z/2-3,0,0,X,z); k.diag(c-z/2-3,0,a/2-z/2,X,z); k.diag(a-c-z/2+3,0,a/2-z/2,X,z); k.diag(a-c-z/2+3,0,a-z,X,z); k.put('w',a,q*.20)
    a=W(372); k.diag(0,0,a-D*1.10,X,D*1.10); k.diag(a-D*1.10,0,0,X,D*1.10); k.put('x',a,q*.12)
    a=W(368); k.diag(a/2-D/2,0,0,X,D*.98); e=(a-D*.98)-(a/2-D/2); y=DESC; k.diag(a/2-D/2+e*y/X,y,a-D*.98,X,D*.98); k.put('y',a,q*.16)
    a=W(318); k.box(0,X-t,a,X); k.box(0,0,a,t); k.poly((0,t*.6),(D*1.2,t*.6),(a,X-t*.6),(a-D*1.2,X-t*.6)); k.put('z',a,q*.40)
    # marks
    p=s*1.04; k.box(0,0,p,p); k.put('.',p,q*.62); k.box(0,0,p,p); k.poly((p*.30,0),(p,0),(p*.52,-p*1.0),(0,-p*1.0)); k.put(',',p,q*.62)
    k.box(0,0,p,p); k.box(0,X*.66,p,X*.66+p); k.put(':',p,q*.70); k.box(0,X*.66,p,X*.66+p); k.box(0,0,p,p); k.poly((p*.30,0),(p,0),(p*.52,-p),(0,-p)); k.put(';',p,q*.70)
    k.box(0,0,p,p); k.poly((0,H),(p,H),(p*.86,p*1.75),(p*.14,p*1.75)); k.put('!',p,q*.80)
    a=W(335); k.stroke((h,H*.70),(h,H-v+o,r),(a-h,H-v+o,r),(a-h,H*.50,r*.7),(a*.46,H*.40,r*.4),(a*.46,p*1.75)); k.box(a*.46-p/2,0,a*.46+p/2,p); k.put('?',a,q*.40)
    k.box(0,H*.70,s*.86,H); k.put("'",s*.86,q*.60); k.box(0,H*.70,s*.86,H); k.box(s*1.6,H*.70,s*2.46,H); k.put('"',s*2.46,q*.60)
    k.stroke((h+4,H+10),(h+4,H*.40),(h+4,H*.40)) if False else None
    a=W(190); k.stroke((a,H+30-v),(h,H+30-v,r),(h,-80+v,r),(a,-80+v)); k.put('(',a,q*.75,q*.20); k.stroke((0,H+30-v),(a-h,H+30-v,r),(a-h,-80+v,r),(0,-80+v)); k.put(')',a,q*.20,q*.75)
    a=W(170); k.box(0,-80,s,H+30); k.box(0,H+30-t,a,H+30); k.box(0,-80,a,-80+t); k.put('[',a,q*.8,q*.3); k.box(a-s,-80,a,H+30); k.box(0,H+30-t,a,H+30); k.box(0,-80,a,-80+t); k.put(']',a,q*.3,q*.8)
    a=W(215); y=H/2-20; k.stroke((a,H+30-v),(a*.45,H+30-v,r*.6),(a*.45,y+v,r*.4),(0,y+v)); k.stroke((0,y-v+t),(a*.45,y+v,r*.4),(a*.45,-80+v,r*.6),(a,-80+v)); k.put('{',a,q*.4); k.stroke((0,H+30-v),(a*.55,H+30-v,r*.6),(a*.55,y+v,r*.4),(a,y+v)); k.stroke((a,y+v),(a*.55,y+v,r*.4),(a*.55,-80+v,r*.6),(0,-80+v)); k.put('}',a,q*.4)
    m=H*.44; a=W(215); k.box(0,m-v,a,m+v); k.put('-',a,q*.65); a=W(400); k.box(0,-90,a,-90+t*.8); k.put('_',a,0)
    a=W(345); k.box(0,m-v,a,m+v); k.box(a/2-t/2,m-a/2,a/2+t/2,m+a/2); k.put('+',a,q*.65); k.box(0,m+t*.55,a,m+t*1.55); k.box(0,m-t*1.55,a,m-t*.55); k.put('=',a,q*.65)
    a=W(290); z=D*.92; k.diag(0,-60,a-z,H+20,z); k.put('/',a,q*.10); k.diag(a-z,-60,0,H+20,z); k.put('\\',a,q*.10); k.box(0,-120,t*.9,H+60); k.put('|',t*.9,q*1.1)
    a=W(330); k.poly((0,m+t*.62),(0,m-t*.62),(a,m-a*.52-t*.2),(a,m-a*.52+t*1.0)); k.poly((0,m-t*.62),(0,m+t*.62),(a,m+a*.52+t*.2),(a,m+a*.52-t*1.0)); k.put('<',a,q*.6)
    k.poly((a,m+t*.62),(a,m-t*.62),(0,m-a*.52-t*.2),(0,m-a*.52+t*1.0)); k.poly((a,m-t*.62),(a,m+t*.62),(0,m+a*.52+t*.2),(0,m+a*.52-t*1.0)); k.put('>',a,q*.6)
    # percent, ampersand, at, hash, dollar, star, caret, tilde, grave
    a=W(610); u=W(245); y=H*.46; S_=dict(s=.80,t=.86); g=s*.4; r2=W(96)
    k.stroke((g,H-v*.86-y,r2),(u-g,H-v*.86-y+t*.86,r2),(u-g,H-v*.86,r2),(g,H-v*.86,r2),closed=True,**S_) if False else k.stroke((g,H*.54,r2),(u-g,H*.54,r2),(u-g,H-v*.86,r2),(g,H-v*.86,r2),closed=True,**S_)
    k.stroke((a-u+g,v*.86,r2),(a-g,v*.86,r2),(a-g,H*.46,r2),(a-u+g,H*.46,r2),closed=True,**S_); k.diag(a*.27,0,a*.73-z*.8,H,z*.8); k.put('%',a,q*.5)
    a=W(470); k.stroke((a*.80,H*.42),(a*.80,v-o,r),(h,v-o,r),(h,H*.44,r*.6),(a*.62,H*.60,r*.5),(a*.62,H-v+o,r*.7),(a*.17,H-v+o,r*.7),(a*.17,H*.62,r*.5),(a-h*.6,0)); k.put('&',a,q*.5,q*.2)
    a=W(620); k.stroke((a*.80,-20+v),(h,-20+v,r*1.2),(h,H-v,r*1.2),(a-h,H-v,r*1.2),(a-h,H*.24,r*.5),(a*.70,H*.24,r*.4),(a*.70,H*.66),s=.72,t=.8); k.stroke((a*.32,H*.26,r*.6),(a*.70,H*.26,r*.6),(a*.70,H*.68,r*.6),(a*.32,H*.68,r*.6),closed=True,s=.72,t=.8); k.put('@',a,q*.5)
    a=W(480); [k.diag(x,0,x+a*.10,H,s*.74) for x in(a*.16,a*.60)]; [k.box(0,y,a,y+t*.84) for y in(H*.25,H*.60)]; k.put('#',a,q*.35)
    w=W(385); k.stroke((w-h,H*.715),(w-h,H-v-20,R*.92),(h,H-v-20,R*.92),(h,mid+2,R*.8),(w-h,mid-2,R*.8),(w-h,v+20,R*.92),(h,v+20,R*.92),(h,H*.285)); k.box(w/2-s*.36,-60,w/2+s*.36,H+60); k.put('$',w,q*.55)
    a=W(270); cx,cy=a/2,H*.80
    for i in range(3):
        an=math.radians(90+60*i); dx,dy=math.cos(an)*a*.5,math.sin(an)*a*.5; k.stroke((cx-dx,cy-dy),(cx+dx,cy+dy),s=.62,t=.72)
    k.put('*',a,q*.5)
    a=W(330); k.diag(0,H*.56,a/2-D*.42,H,D*.84); k.diag(a-D*.84,H*.56,a/2-D*.42,H,D*.84); k.put('^',a,q*.4)
    a=W(360); k.stroke((v,m-t*.7),(v+8,m+t*.55,r*.5),(a*.5,m,r*.5),(a-v-8,m-t*.55,r*.5),(a-v,m+t*.7),s=.8); k.put('~',a,q*.5)
    a=W(150); k.poly((0,H+20),(D,H+20),(a,H*.80),(a-D*.7,H*.80)); k.put('`',a,q*.4)
    k.glyphs[' ']=(round(W(205)),[]); k.glyphs['\u00a0']=k.glyphs[' ']
    def take(ch,src,f=lambda x,y:(x,y),adv=None): a,cs=k.glyphs[src]; k.glyphs[ch]=(adv or a,[cw([f(x,y) for x,y in c]) for c in cs])
    a=k.glyphs[',']; take('\u2019',',',lambda x,y:(x,y+H-p)); take('\u2018',',',lambda x,y:(a[0]-x,H-p-y)); 
    for ch,wd in(('\u2013',W(330)),('\u2014',W(520))): k.box(0,m-v,wd,m+v); k.put(ch,wd,q*.4)
    k.box(0,m-p/2,p,m+p/2); k.put('\u00b7',p,q*.8); [k.box(x,0,x+p,p) for x in(0,p*2,p*4)]; k.put('\u2026',p*5,q*.62)
    a=W(300); y=m-20; [k.diag(x0,y-a/2+D*.3,x1,y+a/2-D*.3,D) for x0,x1 in((0,a-D),(a-D,0))]; k.put('\u00d7',a,q*.6)
    # the accented letters most names need
    for ch,base,ac in[(c,b,m_) for c,b,m_ in zip('\u00c1\u00c9\u00cd\u00d3\u00da\u00e1\u00e9\u00f3\u00fa\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00cb\u00eb\u00c0\u00c8\u00e0\u00e8','AEIOUaeouAOUaouEeAEae',"''''''''':::::::: ````".replace(' ',''))]:
        adv,cs=k.glyphs[base]; y=(H if base.isupper() else X)+40; cx=adv/2; k.g=[]
        if ac=="'": k.poly((cx-s*.55,y),(cx+s*.2,y),(cx+s*.85,y+120),(cx-s*.10,y+120))
        elif ac=='`': k.poly((cx+s*.55,y),(cx-s*.2,y),(cx-s*.85,y+120),(cx+s*.10,y+120))
        else: k.box(cx-s*1.25,y+8,cx-s*.35,y+8+s*.9); k.box(cx+s*.35,y+8,cx+s*1.25,y+8+s*.9)
        k.glyphs[ch]=(adv,cs+k.g); k.g=[]
def ttf(k,path):
    chars=sorted(k.glyphs); w=W=370; k.g=[]; k.box(0,0,w,CAP); inner=[(70,70),(70,CAP-70),(w-70,CAP-70),(w-70,70)]; k.g.append(inner if area(inner)>0 else inner[::-1]); nd=(w+80,[[(x+40,y) for x,y in c] for c in k.g])
    gl=[nd]+[k.glyphs[c] for c in chars]; data=b''; loca=[0]; hm=b''; box=[9999,9999,-9999,-9999]; mp=mc=0; ext=[]
    for adv,cs in gl:
        cs=[[(round(x),round(y)) for x,y in c] for c in cs]; cs=[[p for i,p in enumerate(c) if p!=c[i-1]] for c in cs]; cs=[c for c in cs if len(c)>2]; pts=[p for c in cs for p in c]; b=b''
        if pts:
            x0,y0,x1,y1=min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts); box=[min(box[0],x0),min(box[1],y0),max(box[2],x1),max(box[3],y1)]
            b=struct.pack('>5h',len(cs),x0,y0,x1,y1); e=-1
            for c in cs: e+=len(c); b+=struct.pack('>H',e)
            b+=struct.pack('>H',0)+bytes([1|0x40 if i==0 else 1 for i in range(len(pts))]); px=py=0; xs=ys=b''
            for x,y in pts: xs+=struct.pack('>h',x-px); ys+=struct.pack('>h',y-py); px,py=x,y
            b+=xs+ys; b+=b'\0'*(-len(b)%4); mp=max(mp,len(pts)); mc=max(mc,len(cs)); ext.append((adv,x0,x1))
        data+=b; loca.append(len(data)); hm+=struct.pack('>Hh',adv,x0 if pts else 0)
    n=len(gl); segs=[]
    for i,c in enumerate(chars):
        o=ord(c)
        if segs and segs[-1][1]==o-1: segs[-1][1]=o
        else: segs.append([o,o,i+1])
    segs.append([0xffff,0xffff,0]); sc=len(segs); sr=2*2**int(math.log2(sc)); cm=struct.pack('>4H',sc*2,sr,int(math.log2(sc)),sc*2-sr)+b''.join(struct.pack('>H',x[1]) for x in segs)+b'\0\0'+b''.join(struct.pack('>H',x[0]) for x in segs)+b''.join(struct.pack('>H',(x[2]-x[0])&0xffff if x[2] else 1) for x in segs)+b'\0\0'*sc
    cmap=struct.pack('>HHHHI',0,1,3,1,12)+struct.pack('>HHH',4,len(cm)+6,0)+cm
    names=[(0,'Copyright 2026 Nightfall. Original typeface drawn for the game.'),(1,k.name),(2,'Regular'),(3,k.name+' 1.0'),(4,k.name),(5,'Version 1.0'),(6,k.name.replace(' ',''))]; st=b''; nr=b''
    for i,v in names: u=v.encode('utf-16-be'); nr+=struct.pack('>6H',3,1,0x409,i,len(u),len(st)); st+=u
    UP,DN,GAP=940,-260,0
    T={'OS/2':struct.pack('>HhHHH11h10s4I4sHHHhhhHHIIhhHHH',4,430,k.weight,4,0,650,600,0,75,650,600,0,350,50,250,0,bytes(10),1,0,0,0,b'NGHT',0x40,32,0x2026,UP,DN,GAP,UP,-DN,1,0,XH,CAP,0,32,1),
       'cmap':cmap,'glyf':data,'head':struct.pack('>IIIIHHQQhhhhHHhhh',0x10000,0x10000,0,0x5F0F3CF5,3,1000,3800000000,3800000000,*box,0,8,2,1,0),
       'hhea':struct.pack('>IhhhHhhhhhhhhhhhH',0x10000,UP,DN,GAP,max(a for a,_ in gl),min(x[1] for x in ext),min(a-x1 for a,_,x1 in ext),max(x[2] for x in ext),1,0,0,0,0,0,0,0,n),
       'hmtx':hm,'loca':b''.join(struct.pack('>I',x) for x in loca),'maxp':struct.pack('>IHHHHHHHHHHHHHH',0x10000,n,mp,mc,0,0,1,0,0,0,0,0,0,0,0),
       'name':struct.pack('>HHH',0,len(names),6+len(nr))+nr+st,'post':struct.pack('>IIhhIIIII',0x30000,0,-90,60,0,0,0,0,0)}
    m=len(T); p=2**int(math.log2(m)); head=struct.pack('>IHHHH',0x10000,m,p*16,int(math.log2(p)),m*16-p*16); off=12+16*m; body=b''; dirs=b''; at={}
    ck=lambda b:sum(struct.unpack('>%dI'%(len(b)//4),b))&0xffffffff
    for tag in sorted(T): b=T[tag]; ln=len(b); b+=b'\0'*(-ln%4); at[tag]=off+len(body); dirs+=tag.encode()+struct.pack('>III',ck(b),off+len(body),ln); body+=b
    f=bytearray(head+dirs+body); struct.pack_into('>I',f,at['head']+8,(0xB1B0AFBA-ck(bytes(f)))&0xffffffff); path.write_bytes(f); print(path.name,len(f),'bytes',n,'glyphs')
if __name__=='__main__':
    out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else OUT
    for name,args in(('NightfallHead',dict(s=112,t=94,W=.98,side=46,weight=700)),('NightfallText',dict(s=90,t=76,W=1.06,side=55,weight=600))):
        k=Cut(name.replace('Night','Night').replace('Head',' Head').replace('Text',' Text'),'Regular',**args); draw(k); ttf(k,out/(name+'.ttf'))
