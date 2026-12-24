"""python icons.py [names]     -> Assets/Hunt/Resources/Icons/*.png (painted tiles) and Glyphs/*.png (white, tintable)
python icons.py sheet [prefix|glyph] [out.png]"""
from sdf import *
import sys,pathlib
import os
ROOT=pathlib.Path(os.environ.get("NF_OUT") or pathlib.Path(__file__).resolve().parents[2]/"Assets/Hunt/Resources")
ICON=ROOT/"Icons"; GLYPH=ROOT/"Glyphs"
CMD,PRB,HNT,ECO,NEU=("2f7fa8","18c8c8","e8481e","d99a1e","6a7c92")
W="e8f1f6";S="9fb2c2";K="3a4656";GO="ffbe45";CY="4df3ff";OR="ff6a2a";RE="ff3b30";GR="5dffa8";VI="b58cff";BL="4aa3ff"
R={}
GEAR=__import__("pathlib").Path(__file__).resolve().parents[1]/"art-gear"/"icons"
def icon(name,hue,*layers,glyph=True): R[name]=(hue,layers,glyph)
def l(d,c=W,bevel=.09,gloss=.55,emit=0,o=.035): return (d,c,bevel,gloss,emit,o)
def P(x,y,a,s=1):
    c,n=np.cos(np.radians(a)),np.sin(np.radians(a)); return lambda u,v:(x+s*(u*c-v*n),y+s*(u*n+v*c))
def arrow(x,y,a,s=1):
    p=P(x,y,a,s); return poly([p(.55,0),p(.02,.46),p(.02,.18),p(-.55,.18),p(-.55,-.18),p(.02,-.18),p(.02,-.46)],.02)
def chev(x,y,a,s=1,w=.1):
    p=P(x,y,a,s); return path([p(-.22,.42),p(.22,0),p(-.22,-.42)],w)
def at(x,y,s,pts,r=.02): return poly([(x+s*a,y+s*b) for a,b in pts],r)
def shield(x=0,y=0,s=1): return at(x,y,s,((0,.72),(.58,.5),(.55,-.05),(.36,-.46),(0,-.76),(-.36,-.46),(-.55,-.05),(-.58,.5)),.03)
def heart(x=0,y=0,s=1): return at(x,y,s,((0,-.7),(-.62,-.02),(-.62,.3),(-.36,.55),(0,.32),(.36,.55),(.62,.3),(.62,-.02)),.04)
def plus(x,y,s,w=.3): return U(box(x,y,s,s*w,.02),box(x,y,s*w,s,.02))
def gear(x,y,r,n=8,hole=.4):
    d=circ(x,y,r*.78)
    for i in range(n):
        a=i*360/n; d=U(d,box(x+r*.8*np.cos(np.radians(a)),y+r*.8*np.sin(np.radians(a)),r*.2,r*.17,.02,a))
    return D(d,circ(x,y,r*hole))
def wrench(a=45,s=1,x=0,y=0):
    p=P(x,y,a,s)
    h=D(circ(*p(.5,0),.3*s),box(*p(.66,0),.24*s,.12*s,0,a)); t=D(circ(*p(-.52,0),.2*s),circ(*p(-.52,0),.08*s))
    return U(h,seg(*p(.3,0),*p(-.36,0),.12*s),t)
def bolt(x=0,y=0,s=1): return at(x,y,s,((.12,.8),(-.42,-.08),(-.06,-.08),(-.16,-.8),(.44,.14),(.06,.14),(.34,.8)))
def runner(x=0,y=0,s=1):
    return U(ell(x,y+.05*s,.42*s,.28*s),seg(x-.3*s,y,x-.6*s,y-.42*s,.09*s),seg(x+.3*s,y,x+.6*s,y-.42*s,.09*s),seg(x-.12*s,y-.1*s,x-.2*s,y-.48*s,.07*s),seg(x+.12*s,y-.1*s,x+.2*s,y-.48*s,.07*s))
def crystal(x,y,s,lean=0): return at(x,y,s,[(a+lean*b,b) for a,b in ((0,.8),(.28,.4),(.24,-.5),(-.24,-.5),(-.28,.4))],.01)
def cface(x,y,s,lean=0): return at(x,y,s,[(a+lean*b,b) for a,b in ((0,.74),(.03,.34),(.0,-.46),(-.2,-.46),(-.23,.38))],0)
def drop(x=0,y=0,s=1): return U(circ(x,y-.2*s,.44*s),at(x,y,s,((0,.78),(.38,.02),(-.38,.02))))
def skull(x=0,y=0,s=1):
    d=U(ell(x,y+.15*s,.5*s,.46*s),box(x,y-.32*s,.27*s,.22*s,.08*s))
    return D(d,ell(x-.2*s,y+.08*s,.14*s,.15*s,20),ell(x+.2*s,y+.08*s,.14*s,.15*s,-20),at(x,y,s,((0,-.08),(.08,-.24),(-.08,-.24)),0),*[box(x+q*s,y-.48*s,.02*s,.1*s) for q in (-.1,0,.1)])
def eye(x=0,y=0,s=1): return I(circ(x,y-.42*s,.88*s),circ(x,y+.42*s,.88*s))
def hourglass(s=1): return U(at(0,0,s,((-.42,.62),(.42,.62),(.07,0),(.42,-.62),(-.42,-.62),(-.07,0)),.03),box(0,.68*s,.52*s,.09*s,.04),box(0,-.68*s,.52*s,.09*s,.04))
def sword(x,y,a,s=1,w=.13):
    p=P(x,y,a,s); return poly([p(.82,0),p(.62,w),p(-.28,w*.9),p(-.28,-w*.9),p(.62,-w)],.005)
def hilt(x,y,a,s=1):
    p=P(x,y,a,s); return U(seg(*p(-.32,.27),*p(-.32,-.27),.065*s),seg(*p(-.34,0),*p(-.68,0),.06*s),circ(*p(-.72,0),.09*s))
def boot(x,y,s): return at(x,y,s,((-.34,.74),(.14,.74),(.18,.02),(.62,-.22),(.7,-.56),(-.38,-.56)),.04)
def sole(x,y,s): return at(x,y,s,((-.4,-.58),(.72,-.58),(.72,-.72),(-.4,-.72)))
def commands():
    icon("move",CMD,l(arrow(0,0,45,1.2)))
    icon("stop",CMD,l(D(ngon(0,0,.74,8,22.5,.02),ngon(0,0,.42,8,22.5))))
    icon("hold",CMD,l(shield(0,0,.98),S,bevel=.14),l(U(box(-.17,.03,.085,.3,.03),box(.17,.03,.085,.3,.03)),W))
    icon("patrol",CMD,l(U(arc(0,0,.52,.1,25,155),poly([(.76,.36),(.28,.3),(.62,-.04)],.03))),l(U(arc(0,0,.52,.1,205,335),poly([(-.76,-.36),(-.28,-.3),(-.62,.04)],.03)),CY))
    icon("attack",HNT,l(U(ring(0,0,.52,.07),*[box(.62*np.cos(a),.62*np.sin(a),.2,.065,.02,np.degrees(a)) for a in (0,pi/2,pi,3*pi/2)]),OR),l(ngon(0,0,.17,4,90,.01),W,emit=.3))
    icon("build",CMD,l(box(-.22,-.42,.42,.24,.04),S),l(box(.4,-.42,.16,.24,.03),S),l(box(.14,.08,.38,.2,.04)),l(box(-.42,.08,.13,.2,.03)),l(plus(.02,.6,.2,.36),CY,emit=.5))
    icon("rally",CMD,l(ell(0,-.58,.5,.16),GR,emit=.5),l(ell(0,-.58,.33,.08),"0a1c1c",o=0),l(box(-.12,.08,.05,.66,.02)),l(poly([(-.07,.72),(.6,.46),(-.07,.16)],.02),GR,emit=.35))
    icon("advanced",CMD,l(gear(-.12,-.12,.62),S),l(plus(.5,.5,.3),CY,emit=.5))
    icon("repair",CMD,l(wrench(45,1.15,.03,.03)),l(plus(-.45,.45,.26),GR,emit=.5))
    icon("upgrade",ECO,l(poly([(0,.78),(.56,.16),(.24,.16),(.24,-.18),(-.24,-.18),(-.24,.16),(-.56,.16)],.02),GO),l(box(0,-.4,.26,.075,.02),GO),l(box(0,-.65,.26,.06,.02),GO))
    icon("cancel",HNT,l(U(seg(-.48,.48,.48,-.48,.13),seg(-.48,-.48,.48,.48,.13)),RE))
    icon("dismantle",HNT,l(box(0,-.36,.6,.3,.04),S),l(poly([(-.1,-.04),(.06,-.26),(-.04,-.4),(.1,-.68),(.16,-.68),(.05,-.4),(.18,-.26),(.02,-.04)]),"10161f",o=0),l(arrow(0,.38,-90,.68),RE))
    icon("salvage",ECO,l(U(*[arc(0,0,.54,.09,a+20,a+88) for a in (0,120,240)],*[poly([P(0,0,a)(.54,-.12),P(0,0,a)(.8,.16),P(0,0,a)(.28,.16)],.01) for a in (0,120,240)]),GR),l(crystal(0,-.02,.36),BL,emit=.2))
    icon("back",CMD,l(U(chev(-.22,0,180,1.1,.12),box(.18,0,.5,.115,.05))))
    icon("next",CMD,l(U(chev(-.22,0,0,1.0,.11),chev(.28,0,0,1.0,.11))))
    icon("options",NEU,l(gear(0,0,.82,8,.36)))
    icon("learn",PRB,l(poly([(-.04,-.5),(-.72,-.36),(-.72,.5),(-.04,.36)],.02)),l(poly([(.04,-.5),(.72,-.36),(.72,.5),(.04,.36)],.02),S),l(star(0,.1,.4,.14,4),CY,emit=.7))
    icon("shop",HNT,l(arc(0,.24,.3,.07,0,180),S),l(poly([(-.6,.26),(.6,.26),(.5,-.66),(-.5,-.66)],.04),OR),l(ngon(0,-.18,.26,4,90,.01),GO,emit=.3))
    icon("rally",CMD,l(box(-.3,-.02,.06,.76,.03),S),l(poly([(-.2,.7),(.6,.42),(-.2,.1)],.02),GR),l(ell(-.3,-.7,.4,.1),S))
    icon("autorepair",PRB,l(U(arc(0,0,.72,.07,35,145),arc(0,0,.72,.07,215,325),poly([(.9,.46),(.46,.42),(.74,.08)],.02),poly([(-.9,-.46),(-.46,-.42),(-.74,-.08)],.02)),GO,emit=.35),l(wrench(45,.62,.0,.0)))
    icon("auto",PRB,l(U(arc(0,0,.62,.085,30,150),arc(0,0,.62,.085,210,330),poly([(.84,.42),(.38,.36),(.66,.02)],.02),poly([(-.84,-.42),(-.38,-.36),(-.66,-.02)],.02)),GO,emit=.35),l(poly([(-.2,.3),(.32,0),(-.2,-.3)],.03)))
    icon("locked",NEU,l(U(arc(0,.16,.32,.09,0,180),box(-.32,.1,.09,.12),box(.32,.1,.09,.12)),S),l(box(0,-.3,.5,.4,.08),GO),l(U(circ(0,-.22,.1),box(0,-.42,.045,.14)),"141a22",o=0))
    icon("unlocked",NEU,l(U(arc(.24,.3,.3,.09,0,180),box(-.06,.18,.09,.16)),S),l(box(-.14,-.32,.5,.4,.08),S),l(U(circ(-.14,-.24,.1),box(-.14,-.44,.045,.14)),"141a22",o=0))
    icon("sell",ECO,l(ell(-.14,-.5,.52,.2),GO),l(ell(-.14,-.3,.52,.2),GO),l(ell(-.14,-.1,.52,.2),GO),l(arrow(.42,.38,-90,.66),RE))
    icon("trade",ECO,l(crystal(-.38,.06,.62),BL),l(cface(-.38,.06,.62),"9fe0ff",o=0),l(drop(.4,-.02,.62),GR,emit=.2),l(arrow(0,.7,0,.34)),l(arrow(0,-.7,180,.34)))
    icon("invest",ECO,l(U(box(-.5,-.5,.14,.2,.02),box(-.12,-.4,.14,.3,.02),box(.26,-.26,.14,.44,.02)),S),l(U(path([(-.62,-.06),(-.2,.26),(.1,.24),(.52,.66)],.07),poly([(.74,.86),(.34,.76),(.66,.44)],.01)),GR,emit=.3))
def probe():
    icon("prison",PRB,l(ngon(0,0,.78,6,90,.02),"7b52e0",bevel=.2,emit=.25),l(ell(0,-.03,.2,.26),RE,emit=.5),l(U(*[box(x,0,.045,.6,.03) for x in (-.36,0,.36)],box(0,.5,.46,.06,.02),box(0,-.5,.46,.06,.02))))
    icon("chrono",PRB,l(ring(0,.06,.6,.08),GO),l(U(seg(0,.06,0,.46,.055),seg(0,.06,.27,-.06,.055))),l(circ(0,.06,.09),GO,o=0),l(U(chev(-.6,-.55,90,.42,.07),chev(.6,-.55,90,.42,.07)),CY,emit=.7))
    icon("cloak",PRB,l(eye(0,0,1),"2b7fa0",emit=.15),l(circ(0,0,.27),CY,emit=.6),l(circ(0,0,.12),"06202c",o=0),l(seg(-.62,-.62,.62,.62,.075)))
    icon("speed",PRB,l(chev(-.38,0,0,1.15,.1),"1d8fa0"),l(chev(0,0,0,1.15,.1),"35c9d8"),l(chev(.38,0,0,1.15,.1),W,emit=.4))
    icon("teleport",PRB,l(ell(0,.55,.62,.17),VI,emit=.5),l(ell(0,-.55,.62,.17),VI,emit=.5),l(U(*[box(x,0,.022,.5) for x in (-.5,.5)]),VI,emit=.8,o=0),l(runner(0,.02,.72)))
    icon("blink",PRB,l(runner(-.42,-.34,.46),"1d6f86"),l(U(seg(-.2,-.1,.12,.12,.04),seg(-.02,-.3,.25,-.1,.03),seg(-.4,.08,-.08,.3,.03)),CY,emit=.8,o=.01),l(runner(.32,.28,.64)),l(star(.72,.74,.2,.06,4),CY,emit=.8,o=0))
    icon("sacrifice",PRB,l(heart(),RE,emit=.2),l(bolt(0,-.02,.62),W,emit=.4))
    icon("timewarp",PRB,l(circ(0,0,.78),"233f8a",bevel=.3),l(U(*[arc(0,0,r,.045,a,a+230) for r,a in ((.62,20),(.42,140),(.22,260))]),BL,emit=.7,o=.01),l(circ(0,0,.09),W,emit=.8))
    icon("shieldup",PRB,l(shield(0,0,1),"1f86a8",bevel=.16),l(plus(0,0,.32),W,emit=.3))
    icon("spirit",PRB,l(U(ell(0,.18,.42,.46),poly([(-.42,.2),(-.5,-.7),(-.22,-.48),(0,-.74),(.22,-.48),(.5,-.7),(.42,.2)],.02)),"8fe9ff",emit=.45),l(U(ell(-.16,.2,.09,.13),ell(.16,.2,.09,.13)),"06303c",o=0))
def claws(): return U(*[D(circ(x+.95,.0,1.15),circ(x+1.10,-.05,1.13),box(x+.05,.95,.9,.35),box(x+.05,-.95,.9,.35)) if 0 else path([(x-.12,.66),(x+.06,.3),(x+.1,-.1),(x-.02,-.62)],.075) for x in (-.42,.02,.46)])
def hunter():
    icon("scan",HNT,l(circ(0,0,.78),"5a1c12",bevel=.08),l(U(ring(0,0,.68,.045),ring(0,0,.4,.03),box(0,0,.66,.018),box(0,0,.018,.66)),OR,emit=.4,o=0),l(I(circ(0,0,.64),poly([(0,0),(.2,1),(.95,.75)])),GO,emit=.75,o=0),l(circ(.24,.36,.08),W,emit=.6,o=.02))
    icon("recall",HNT,l(ell(0,-.56,.66,.18),OR,emit=.5),l(U(poly([(0,.78),(.6,.18),(-.6,.18)],.02),box(0,-.1,.42,.32,.02))),l(box(0,-.22,.13,.21,.01),"5a1c12",o=0))
    icon("stealth",HNT,l(poly([(0,.78),(.52,.34),(.6,-.66),(.2,-.5),(0,-.74),(-.2,-.5),(-.6,-.66),(-.52,.34)],.03),"5c2c3e",bevel=.2),l(poly([(0,.46),(.3,.16),(.2,-.24),(-.2,-.24),(-.3,.16)],.02),"0c0608",o=0),l(U(ell(-.13,.08,.1,.045,-20),ell(.13,.08,.1,.045,20)),OR,emit=.8,o=0))
    icon("disorient",HNT,l(U(*[arc(0,0,r,.06,a,a+200) for r,a in ((.68,0),(.46,120),(.24,240))]),VI,emit=.4),l(U(*[star(.62*np.cos(a),.62*np.sin(a),.24,.09,4) for a in (.9,3.0,5.1)]),GO,emit=.5))
    icon("critical",HNT,l(star(0,0,.88,.36,8),OR,emit=.3),l(star(0,0,.5,.22,8),GO,emit=.6,o=0),l(sword(-.02,-.02,45,1.0,.1)),l(hilt(-.02,-.02,45,1.0),K))
    icon("aura_damage",HNT,l(U(ring(0,-.1,.64,.05),ring(0,-.1,.48,.02)),OR,emit=.6),l(sword(0,0,90,1),S),l(hilt(0,0,90,1),OR))
    icon("aura_life",HNT,l(ring(0,0,.7,.05),GR,emit=.6),l(plus(0,0,.44),GR,emit=.2))
    icon("siphon",HNT,l(drop(0,-.02,1),"d01f2f",bevel=.2),l(arc(0,-.22,.26,.05,190,280),"ffb0a8",emit=.5,o=0))
    icon("regen",HNT,l(heart(),"e02a3a",bevel=.16),l(plus(0,0,.28),W,emit=.3))
    icon("strength",HNT,l(poly([(-.72,-.5),(-.7,-.12),(-.3,.12),(.12,-.02),(.22,.3),(.1,.5),(.18,.72),(.5,.76),(.66,.52),(.62,-.1),(.4,-.46),(-.1,-.6)],.04),OR,bevel=.16))
    icon("agility",HNT,l(boot(.06,.02,.9),OR,bevel=.13),l(U(*[poly([(-.24,.46-q),(-.84+q*.6,.62-q),(-.26,.26-q)]) for q in (0,.24,.48)])))
    icon("intelligence",HNT,l(ngon(0,0,.76,6,90,.02),"7a2ec0",bevel=.18),l(star(0,0,.52,.16,4),W,emit=.6))
    icon("bloodlust",HNT,l(claws(),RE,emit=.35))
    icon("nova",HNT,l(ring(0,0,.7,.06),OR,emit=.5),l(star(0,0,.62,.18,6),GO,emit=.6))
    icon("minion",HNT,l(U(*[path([(s*.3,y),(s*.62,y+.24),(s*.78,y-.24)],.06) for s in (-1,1) for y in (.16,-.14)]),"6a2416"),l(ell(0,0,.44,.38),"a83a22",bevel=.18),l(U(ell(-.15,.08,.09,.06),ell(.15,.08,.09,.06)),GO,emit=.8,o=0))
    icon("summon",HNT,l(ring(0,0,.72,.05),OR,emit=.5),l(D(ngon(0,0,.66,3),ngon(0,0,.46,3)),OR,emit=.5,o=0),l(circ(0,0,.15),GO,emit=.7))
M=[("9a6a3a","5c4024",None),("c9743a","6e3d20",None),("8d98a4","4a5460",None),("b7c6d2","5a6b7c",None),("e3ecf4","7d8ea0",None),("ffc84a","8a5a1c",None),("dfeaff","5b6fb0",BL),("a8ffe0","1f7a68",GR),("ffb0a0","a02818",OR),("d8b8ff","5a2ea0",VI),("fff0b0","c07010",GO),("b8fbff","0f7890",CY),("ffd0e8","a01860","ff4fa8"),("ffffff","b02010",RE),("ffffff","ffb020",W),("ffe0b8","c02060","ff7a30"),("ffffff","101828","46efff")]
def gems():
    for t in range(1,18):
        b,k,e=M[t-1]; w=.1+.006*t; q=P(.02,.02,45,1.12); A=[]; g=t==4
        if e: A.append(l(sword(.02,.02,45,1.12,w+.07),e,emit=.8,o=0))
        A+=[l(sword(.02,.02,45,1.12,w),b),l(sword(.0,.0,45,1.0,.022),e or k,emit=.7 if e else 0,o=0),l(hilt(.02,.02,45,1.12),k)]
        if t>9: A+=[l(poly([q(u,s*v) for u,v in ((-.24,.1),(.16,.36),(-.12,.14))],.03),k) for s in (1,-1)]
        A.append(l(circ(*q(-.32,0),.09),e or k,emit=.6 if e else 0)); icon(f"blade{t}",HNT,*A,glyph=g)
        c=poly([(-.3,.62),(-.12,.44),(.12,.44),(.3,.62),(.62,.46),(.56,.1),(.44,-.02),(.4,-.6),(0,-.74),(-.4,-.6),(-.44,-.02),(-.56,.1),(-.62,.46)],.02)
        A=[l(c,b,bevel=.14),l(U(ell(-.54,.4,.25,.21,25),ell(.54,.4,.25,.21,-25)),k,bevel=.12),l(U(box(0,-.32,.32,.03),box(0,-.5,.28,.03)),k,o=0),l(ngon(0,.1,.19,6),e or k,emit=.7 if e else 0)]
        icon(f"armor{t}","b8461e",*A,glyph=g)
        f=boot(-.02,.02,.95)
        A=[l(f,b,bevel=.13),l(sole(-.02,.02,.95),k),l(I(f+.02,box(-.1,.62,.6,.1)),k,o=0),l(I(f+.02,box(-.0,-.02,.6,.05,0,25)),k,o=0)]
        if t>3: A.append(l(U(*[poly([(-.3,.4-z),(-.86+z*.6,.6-z),(-.32,.2-z)]) for z in ((0,.24) if t<8 else (0,.22,.44))]),e or W,emit=.6 if e else 0))
        icon(f"boots{t}","2f8f7a",*A,glyph=g)
        A=[l(U(*[seg(x,.08,x*1.12,y,.1) for x,y in ((-.3,.5),(-.08,.64),(.14,.58))],seg(.3,-.05,.56,.26,.105),box(-.06,-.05,.32,.26,.1)),b,bevel=.1),l(poly([(-.4,-.28),(.28,-.28),(.38,-.74),(-.5,-.74)],.03),k),l(U(*[circ(x,.1,.075) for x in (-.3,-.08,.14)]),e or k,emit=.7 if e else 0,o=.015)]
        icon(f"gloves{t}","a8581e",*A,glyph=g)
        n=6 if t%2 else 8
        A=[l(arc(0,.4,.5,.045,0,360),b),l(ngon(0,-.24,.46,n,90,.02),b),l(ngon(0,-.24,.33,n),["d63848","3b7be0","2fc46a","f0b030","9a4fe0","30c8d0","f05a20","e8e8f8"][t%8],bevel=.16,gloss=1,emit=.35)]
        icon(f"amulet{t}","7a3fb0",*A,glyph=g)
        A=[l(D(ell(0,-.2,.56,.52),ell(0,-.18,.38,.36)),b),l(ngon(0,.42,.34,6,90,.01),["4aa3ff","5dffa8","ffbe45","b58cff","ff6a2a","4df3ff","ff4fa8","ffffff"][t%8],bevel=.15,gloss=1,emit=.4)]
        icon(f"ring{t}","2f6fb0",*A,glyph=g)
        q="c83232 e04848 ff5a5a ff3b6b ff4fa8 d04fff 9a5cff 5c7bff 3fa8ff 30d8ff 30ffd0 5dff80 c8ff4a ffd23a ffffff ffffff ffffff".split()[t-1]
        z=U(circ(0,-.2,.48),box(0,.32,.17,.26,.02))
        icon(f"potion{t}","b02a4a",l(z,"b8ccd8",bevel=.07),l(I(z+.06,box(0,-.42,.6,.42)),q,bevel=.2,emit=.35,o=0),l(box(0,.62,.21,.09,.03),"8a5a30"),l(ell(-.2,-.05,.06,.14,-25),W,emit=.8,o=0),glyph=g)
def items():
    icon("cloak_immunity",HNT,l(poly([(-.2,.72),(.2,.72),(.62,-.6),(.3,-.72),(0,-.62),(-.3,-.72),(-.62,-.6)],.03),"6a3fd0",bevel=.2),l(U(seg(-.1,.5,-.3,-.55,.02),seg(.1,.5,.3,-.55,.02)),"d8c8ff",o=0),l(shield(0,-.1,.4),GO,emit=.3))
    icon("scroll",HNT,l(box(0,0,.42,.56,.03),"e8d8b0"),l(U(box(0,.58,.54,.11,.1),box(0,-.58,.54,.11,.1)),"b08040"),l(U(ring(0,.05,.2,.035),*[box(0,y,.26,.025) for y in (-.28,-.38)]),"5a2ea0",o=0))
    icon("vehicle",ECO,l(U(box(-.22,.06,.5,.34,.04),poly([(.32,.26),(.6,.26),(.78,-.02),(.78,-.28),(.32,-.28)],.02)),GO),l(poly([(.42,.16),(.56,.16),(.66,-.02),(.42,-.02)]),"0c1a26",o=0),l(U(circ(-.42,-.4,.18),circ(.44,-.4,.18)),K),l(U(circ(-.42,-.4,.07),circ(.44,-.4,.07)),o=0))
    icon("doom",HNT,l(ngon(0,0,.84,8,22.5,.02),"3a0c10"),l(skull(0,.02,1.05),"ffd8c8"),l(U(ell(-.21,.1,.09,.09),ell(.21,.1,.09,.09)),RE,emit=1,o=0))
    icon("miner",ECO,l(seg(-.5,-.62,.34,.44,.065),"8a5a30"),l(poly([(-.3,.62),(.1,.74),(.54,.46),(.76,.0),(.68,-.12),(.42,.18),(.1,.42),(-.26,.5)],.02),S),l(crystal(-.42,.02,.4),BL,emit=.2))
    icon("mine",ECO,l(poly([(-.7,-.62),(-.44,.2),(.44,.2),(.7,-.62)],.02),K),l(poly([(-.34,-.62),(-.24,-.16),(.24,-.16),(.34,-.62)],.01),"0a0f16",o=0),l(crystal(0,.32,.56),BL),l(cface(0,.32,.56),"9fe0ff",o=0))
    icon("merc",ECO,l(U(ell(0,.1,.5,.52),box(0,-.36,.38,.28,.08)),"6b7f92",bevel=.16),l(poly([(-.4,.16),(.4,.16),(.3,-.08),(.07,-.12),(0,-.26),(-.07,-.12),(-.3,-.08)],.01),GO,emit=.6,o=.02),l(box(0,.62,.06,.14,.02),RE))
    icon("mines",ECO,l(crystal(-.4,-.12,.62,-.2),"2f78d8"),l(crystal(.42,-.16,.56,.2),"2f78d8"),l(crystal(0,0,.95),BL),l(cface(0,0,.95),"9fe0ff",o=0))
    icon("turrets",PRB,l(poly([(-.54,-.7),(-.34,-.26),(.34,-.26),(.54,-.7)],.02),S),l(U(box(.42,.24,.4,.07,.02,35),box(.3,.42,.4,.07,.02,35)),S),l(circ(0,0,.38)),l(circ(0,0,.15),CY,emit=.8))
def status():
    f=icon
    f("gas","1f9a5a",l(drop(0,-.02,1.05),GR,bevel=.2),l(arc(0,-.24,.27,.05,190,280),W,emit=.6,o=0))
    f("minerals","1f5fb0",l(crystal(-.36,-.1,.64,-.18),"2f78d8"),l(crystal(.38,-.14,.57,.2),"2f78d8"),l(crystal(0,.02,1),BL),l(cface(0,.02,1),"9fe0ff",o=0))
    f("supply",NEU,l(U(circ(0,.34,.3),I(circ(0,-.62,.66),box(0,-.3,.8,.36)))))
    f("income","1f9a5a",l(U(chev(0,.34,90,1.1,.1),chev(0,-.14,90,1.1,.1)),GR))
    f("clock",NEU,l(ring(0,0,.66,.09)),l(U(seg(0,0,0,.38,.065),seg(0,0,.28,-.12,.065))))
    f("event",ECO,l(poly([(0,.74),(.76,-.58),(-.76,-.58)],.06),GO),l(U(box(0,.1,.07,.26,.03),circ(0,-.36,.09)),"1a1206",o=0))
    f("health","a02030",l(heart(0,0,1.05),RE,bevel=.16))
    f("shield","1f6fa0",l(D(shield(0,0,1.05),shield(0,0,.72)),CY),l(shield(0,0,.44)))
    f("damage",HNT,l(sword(.05,.05,45,1.1)),l(hilt(.05,.05,45,1.1),OR))
    f("range",CMD,l(U(ring(0,0,.66,.06),circ(0,0,.12),seg(.12,0,.56,0,.045))))
    f("sight",CMD,l(D(eye(0,0,1),eye(0,0,.76))),l(circ(0,0,.22),CY))
    f("interval",HNT,l(hourglass(1)))
    f("feed",HNT,l(skull(0,.06,1.2),"ffd8c8"))
    f("crown",ECO,l(poly([(-.7,.42),(-.36,.02),(0,.66),(.36,.02),(.7,.42),(.54,-.4),(-.54,-.4)],.03),GO),l(box(0,-.6,.54,.08,.02),GO))
    f("alert",HNT,l(D(ngon(0,0,.82,4,90,.02),ngon(0,0,.62,4)),RE),l(U(box(0,.12,.075,.24,.03),circ(0,-.32,.095))))
    f("ping",CMD,l(U(ring(0,0,.7,.055),ring(0,0,.42,.055),circ(0,0,.15))))
    f("menu",NEU,l(U(*[box(0,y,.6,.09,.05) for y in (-.42,0,.42)])))
    f("play",CMD,l(poly([(-.42,.6),(.62,0),(-.42,-.6)],.06)))
    f("network",CMD,l(U(circ(0,.5,.2),circ(-.55,-.4,.2),circ(.55,-.4,.2),seg(0,.5,-.55,-.4,.05),seg(0,.5,.55,-.4,.05),seg(-.55,-.4,.55,-.4,.05))))
    f("help",CMD,l(U(arc(0,.3,.3,.1,-50,190),seg(.17,.06,0,-.16,.1),circ(0,-.54,.12))))
    f("exit",HNT,l(D(box(-.18,0,.44,.66,.05),box(-.0,0,.44,.5,.02)),S),l(arrow(.3,0,0,.75),RE))
    f("magic","6a2fb0",l(shield(0,0,1.05),"7a45e0",bevel=.18),l(star(0,.02,.5,.15,4),W,emit=.6))
    f("time",CMD,l(hourglass(1),GO))
    f("runner",PRB,l(runner(0,.1,1.25)),l(circ(0,.16,.15),CY,emit=.8))
    f("hunter",HNT,l(poly([(0,.78),(.46,.48),(.52,-.12),(.22,-.7),(0,-.52),(-.22,-.7),(-.52,-.12),(-.46,.48)],.03),"a83420",bevel=.16),l(U(poly([(-.4,.18),(-.06,.0),(-.1,-.12),(-.38,-.0)]),poly([(.4,.18),(.06,.0),(.1,-.12),(.38,-.0)])),GO,emit=.9,o=0))
def extra():
    icon("forcefield",PRB,l(ell(0,-.42,.74,.24),"1f86a8",emit=.3),l(D(circ(0,-.3,.74),box(0,-.9,1,.46)),"2fb8d8",bevel=.3,emit=.25),l(I(circ(0,-.3,.70),U(ring(0,-.3,.44,.022),*[seg(0,-.3,.74*np.cos(a),-.3+.74*np.sin(a),.02) for a in (.5,1.05,1.57,2.09,2.64)],box(0,.02,.7,.02)),-(Y+.42)),W,emit=.6,o=0))
    icon("psishield",PRB,l(ring(0,0,.76,.045),VI,emit=.6),l(shield(0,0,.86),"8a5cff",bevel=.18,emit=.15),l(ell(0,.02,.3,.2),W,emit=.3),l(circ(0,.02,.12),"3a1a80",o=0))
    icon("blink2",PRB,l(runner(-.44,-.36,.44),"3a2a80"),l(U(seg(-.2,-.1,.12,.12,.05),seg(-.02,-.3,.25,-.1,.04),seg(-.4,.08,-.08,.3,.04)),VI,emit=.8,o=.01),l(runner(.3,.26,.68),W),l(U(star(.7,.76,.22,.07,4),star(-.66,.62,.26,.08,4)),VI,emit=.8,o=0))
    icon("scan2",HNT,l(circ(-.2,-.16,.58),"5a1c12",bevel=.08),l(circ(.3,.26,.52),"6a2414",bevel=.08),l(U(ring(-.2,-.16,.5,.035),ring(.3,.26,.44,.035)),OR,emit=.4,o=0),l(I(circ(.3,.26,.42),poly([(.3,.26),(.4,1),(1.1,.8)])),GO,emit=.75,o=0),l(I(circ(-.2,-.16,.48),poly([(-.2,-.16),(-.9,-.1),(-.7,.6)])),GO,emit=.6,o=0))
    icon("shadow",HNT,l(poly([(0,.8),(.46,.42),(.54,-.3),(.2,-.2),(0,-.44),(-.2,-.2),(-.54,-.3),(-.46,.42)],.03),"3b2468",bevel=.2,emit=.1),l(poly([(0,.5),(.28,.22),(.18,-.1),(-.18,-.1),(-.28,.22)],.02),"08050f",o=0),l(U(ell(-.12,.14,.09,.04,-20),ell(.12,.14,.09,.04,20)),RE,emit=.8,o=0),l(U(sword(-.3,-.32,-50,.62,.12),sword(.3,-.32,230,.62,.12)),W),l(U(hilt(-.3,-.32,-50,.62),hilt(.3,-.32,230,.62)),OR))
    icon("holdfire",PRB,l(poly([(-.6,-.62),(-.42,-.24),(.2,-.24),(.38,-.62)],.02),S),l(box(.24,.2,.44,.08,.02,30),S),l(circ(-.1,0,.32)),l(D(circ(.0,.0,.8),circ(0,0,.66)),RE),l(seg(-.5,.5,.5,-.5,.07),RE))
    icon("freefire",PRB,l(poly([(-.7,-.66),(-.52,-.28),(.1,-.28),(.28,-.66)],.02),S),l(box(.14,.16,.44,.08,.02,30),S),l(circ(-.2,-.04,.32)),l(star(.64,.5,.34,.13,8),GO,emit=.7))
    icon("research",ECO,l(poly([(-.16,.7),(.16,.7),(.16,.2),(.56,-.52),(.44,-.7),(-.44,-.7),(-.56,-.52),(-.16,.2)],.02),"b8ccd8",bevel=.07),l(poly([(-.3,-.12),(.3,-.12),(.48,-.52),(.4,-.62),(-.4,-.62),(-.48,-.52)],.01),CY,bevel=.2,emit=.4,o=0),l(box(0,.7,.24,.06,.03),S),l(U(circ(-.1,.02,.05),circ(.1,.12,.04)),W,o=0))
    icon("detect",ECO,l(eye(-.08,.08,.86),W),l(circ(-.08,.08,.24),OR,emit=.5),l(circ(-.08,.08,.1),"200a04",o=0),l(U(ring(.36,-.3,.26,.06),seg(.55,-.5,.76,-.72,.075)),GO))
    icon("board",ECO,l(U(box(-.1,-.24,.6,.3,.05),box(.1,.2,.3,.2,.04)),S),l(U(circ(-.4,-.56,.17),circ(.24,-.56,.17)),K),l(arrow(-.4,.42,-90,.56),GR,emit=.2))
    icon("leave",ECO,l(U(box(-.1,-.24,.6,.3,.05),box(.1,.2,.3,.2,.04)),S),l(U(circ(-.4,-.56,.17),circ(.24,-.56,.17)),K),l(arrow(-.4,.36,90,.56),GO,emit=.2))
    icon("car",ECO,l(poly([(-.76,-.3),(-.76,.0),(-.46,.08),(-.26,.38),(.26,.38),(.5,.08),(.76,.0),(.76,-.3)],.03),CY),l(U(poly([(-.34,.08),(-.2,.28),(-.03,.28),(-.03,.08)]),poly([(.05,.08),(.05,.28),(.2,.28),(.36,.08)])),"0c1a26",o=0),l(U(circ(-.42,-.32,.19),circ(.42,-.32,.19)),K),l(U(circ(-.42,-.32,.08),circ(.42,-.32,.08)),W,o=0))
    icon("train",ECO,l(poly([(-.8,.34),(.3,.34),(.78,-.04),(.78,-.32),(-.8,-.32)],.03),"d8e2ea"),l(U(*[box(x,.1,.13,.11,.02) for x in (-.56,-.2,.16)],poly([(.38,.2),(.6,.02),(.38,.02)])),"0c1a26",o=0),l(box(-.02,-.17,.78,.035),RE,o=0),l(U(*[circ(x,-.42,.12) for x in (-.6,-.25,.25,.58)]),K),l(box(0,-.62,.84,.04,.01),S))
    icon("constructor",ECO,l(box(-.1,-.42,.6,.18,.16),K),l(box(-.18,-.08,.4,.2,.04),GO),l(box(-.3,.24,.22,.18,.03),GO),l(box(-.3,.26,.14,.1,.01),"0c1a26",o=0),l(path([(.12,.0),(.42,.48),(.66,.1)],.06),S),l(poly([(.5,.14),(.8,.14),(.74,-.18),(.46,-.12)],.02),W))
    icon("speedup",ECO,l(box(-.5,0,.05,.4,.02),S,o=.02),l(U(chev(-.08,.0,0,1.2,.1),chev(.36,0,0,1.2,.1)),GO,emit=.3))
    icon("vespene",HNT,l(drop(-.18,-.04,.95),GR,bevel=.2),l(crystal(.44,-.2,.5),BL),l(arrow(.36,.56,180,.4),W))
    for t in range(1,10):
        b,k,e=M[[1,3,5,6,7,8,9,10,13][t-1]]
        q=[l(ring(0,0,.74,.045),b,o=.02),l(seg(-.42,-.5,.26,.36,.06),"8a5a30"),l(poly([(-.26,.5),(.1,.6),(.46,.38),(.62,.0),(.54,-.1),(.34,.16),(.08,.36),(-.22,.4)],.02),b)]
        q.append(l(star(-.36,.04,.24,.09,4) if e else crystal(-.4,.0,.3),e or BL,emit=.7 if e else .2)); icon(f"miner{t}",ECO,*q,glyph=False)
    for t,cx in ((1,"6b7f92"),(2,"a8b4c0"),(3,"c07838"),(4,"7a3fd0")):
        q=[l(U(ell(0,.1,.5,.52),box(0,-.36,.38,.28,.08)),cx,bevel=.16)]
        if t>1:q.append(l(U(poly([(-.44,.3),(-.78,.62),(-.5,.02)],.02),poly([(.44,.3),(.78,.62),(.5,.02)],.02)),S))
        if t>2:q.append(l(poly([(-.1,.5),(0,.84),(.1,.5)],.02),GO))
        q+=[l(poly([(-.4,.16),(.4,.16),(.3,-.08),(.07,-.12),(0,-.26),(-.07,-.12),(-.3,-.08)],.01),[GO,CY,OR,GR][t-1],emit=.6,o=.02)]
        icon(f"merc{t}",ECO,*q,glyph=False)
G={}
def glyphs():
    """Small HUD signs drawn again for 18 px: heavy strokes, two or three tones, nothing thinner than a pixel."""
    def g(name,*layers): G[name]=layers
    W,M_,D_="ffffff","b4b4b4","7c7c7c"
    def cr(x,y,s,a=0,w=.30,cut=.40):          # a standing shard: lit left face, shaded right face, dark foot
        q=P(x,y,a,s); L=[(-w,.38),(0,.92),(.06,.30),(.02,-.80),(-w*.86,-.62)]; Q=[(0,.92),(w,.30),(w*.86,-.62),(.02,-.80),(.06,.30)]
        return [l(poly([q(*p) for p in L+Q[:0]],.01),W,bevel=.03),l(poly([q(*p) for p in Q],.01),D_,bevel=.03,o=0)]
    g("minerals",*cr(-.50,-.22,.74,14),*cr(.52,-.26,.68,-14),*cr(0,.0,.96,0,.36)); G["mines"]=G["minerals"]
    g("gas",l(drop(0,-.06,1.18),W,bevel=.24),l(I(drop(0,-.06,1.18),.02-X),"858585",bevel=.05,o=0))
    G["vespene"]=G["gas"]
    g("supply",l(circ(0,.42,.33)),l(I(U(ell(0,-.72,.78,.72),box(0,-.8,.78,.1)),box(0,-.35,.9,.44)),W,bevel=.16))
    g("income",l(chev(0,.42,90,1.45,.14),W),l(chev(0,-.22,90,1.45,.14),M_))
    g("speed",l(chev(-.34,0,0,1.5,.14),M_),l(chev(.30,0,0,1.5,.14),W)); g("speedup",l(chev(-.34,0,0,1.5,.14),M_),l(chev(.30,0,0,1.5,.14),W)); g("next",l(chev(-.34,0,0,1.4,.13),M_),l(chev(.30,0,0,1.4,.13),W))
    g("clock",l(ring(0,0,.74,.115)),l(U(seg(0,.02,0,.42,.085),seg(0,.02,.30,-.14,.085))))
    q=P(.02,.02,45,1.14)
    g("damage",l(poly([q(.86,0),q(.58,.17),q(-.26,.17),q(-.26,0)]),W,bevel=.02),l(poly([q(.86,0),q(.58,-.17),q(-.26,-.17),q(-.26,0)]),M_,bevel=.02,o=0),l(U(seg(*q(-.34,.34),*q(-.34,-.34),.095),seg(*q(-.36,0),*q(-.72,0),.095),circ(*q(-.78,0),.13)),W))
    g("attack",l(U(*[arc(0,0,.60,.10,a+20,a+70) for a in (0,90,180,270)],*[box(.70*np.cos(a),.70*np.sin(a),.24,.095,.02,np.degrees(a)) for a in (0,pi/2,pi,3*pi/2)])),l(circ(0,0,.17)))
    g("sight",l(D(eye(0,0,1.04),eye(0,0,.72))),l(circ(0,0,.27)),l(circ(-.08,.09,.075),"060606",o=0))
    g("detect",*G["sight"]); g("scan",l(ring(0,0,.76,.10)),l(ring(0,0,.40,.08),M_),l(I(circ(0,0,.78),poly([(0,0),(.35,1.2),(1.2,.75)])),W),l(circ(0,0,.13)))
    g("shield",l(D(shield(0,0,1.16),shield(0,0,.82))),l(I(shield(0,0,.60),X),M_),l(I(shield(0,0,.60),-X),W,o=0)); g("hold",l(shield(0,0,1.14),W,bevel=.16),l(U(box(-.18,.04,.09,.32,.02),box(.18,.04,.09,.32,.02)),"060606",o=0))
    g("health",l(heart(0,.02,1.2),W,bevel=.2)); g("regen",l(heart(0,.02,1.24),W,bevel=.2),l(plus(0,.04,.34,.32),"060606",o=0))
    g("interval",l(U(box(0,.78,.60,.11,.04),box(0,-.78,.60,.11,.04))),l(at(0,0,1,((-.46,.60),(.46,.60),(.08,0),(-.08,0)),.03),M_),l(at(0,0,1,((-.46,-.60),(.46,-.60),(.08,0),(-.08,0)),.03),W)); G["time"]=G["interval"]
    g("range",l(ring(0,0,.76,.10)),l(circ(0,0,.18)),l(seg(.18,0,.70,0,.075),M_))
    g("repair",l(wrench(45,1.42,0,0),W)); g("autorepair",l(U(arc(0,0,.76,.095,35,140),arc(0,0,.76,.095,215,320),poly([(1.0,.46),(.44,.44),(.78,.02)],.02),poly([(-1.0,-.46),(-.44,-.44),(-.78,-.02)],.02))),l(wrench(45,.74),W,bevel=.05))
    g("auto",l(U(arc(0,0,.76,.095,35,140),arc(0,0,.76,.095,215,320),poly([(1.0,.46),(.44,.44),(.78,.02)],.02),poly([(-1.0,-.46),(-.44,-.44),(-.78,-.02)],.02))),l(poly([(-.22,.36),(.38,0),(-.22,-.36)],.03)))
    g("crown",l(poly([(-.82,.50),(-.42,.06),(0,.80),(.42,.06),(.82,.50),(.64,-.38),(-.64,-.38)],.04),W,bevel=.1),l(box(0,-.64,.68,.12,.03),M_)); g("turrets",l(poly([(-.74,-.80),(-.48,-.32),(.36,-.32),(.62,-.80)],.02),M_),l(box(.36,.24,.52,.11,.02,32)),l(circ(-.08,.02,.40)),l(circ(-.08,.02,.13),"060606",o=0))
    g("alert",l(D(ngon(0,0,.98,4,90,.02),ngon(0,0,.66,4))),l(U(box(0,.13,.095,.25,.03),circ(0,-.33,.12)))); g("event",l(D(poly([(0,.80),(.86,-.68),(-.86,-.68)],.08),box(0,.10,.095,.30,.03),circ(0,-.42,.12))))
    g("runner",l(U(*[seg(s_*.30,-.02,s_*.72,-.10,.10) for s_ in (-1,1)],*[seg(s_*.72,-.10,s_*.66,-.62,.10) for s_ in (-1,1)],*[seg(s_*.22,-.2,s_*.28,-.62,.09) for s_ in (-1,1)]),M_),l(U(ell(0,.14,.56,.38),*[seg(s_*.24,.4,s_*.46,.80,.065) for s_ in (-1,1)]),W,bevel=.2),l(circ(0,.10,.17),"060606",o=0),l(circ(0,.10,.075),W,o=0))
    g("hunter",l(U(poly([(0,.62),(.50,.40),(.56,-.12),(.24,-.78),(-.24,-.78),(-.56,-.12),(-.50,.40)],.02),*[poly([(s_*x,.36),(s_*(x+.22),.36),(s_*(x*1.75+.12),.98-.14*i)]) for i,x in enumerate((.02,.24)) for s_ in (-1,1)]),W,bevel=.14),l(U(*[poly([(s_*.44,.16),(s_*.08,-.06),(s_*.12,-.24),(s_*.42,-.08)]) for s_ in (-1,1)],box(0,-.52,.035,.2)),"060606",o=0))
    g("feed",l(skull(0,.10,1.42),W,bevel=.2)); g("nova",l(ring(0,0,.80,.08),M_),l(star(0,0,.74,.24,4),W,bevel=.06))
    g("build",l(U(box(-.40,-.52,.42,.26,.03),box(.50,-.52,.36,.26,.03)),M_),l(U(box(.06,.10,.42,.26,.03)),W),l(plus(-.02,.74,.26,.38),W)); g("salvage",*[q for q in R["salvage"][1]])
    g("miner",l(seg(-.60,-.70,.32,.40,.10),M_),l(poly([(-.44,.62),(.10,.86),(.62,.60),(.88,.06),(.78,-.10),(.44,.24),(.10,.48),(-.38,.46)],.03),W,bevel=.06))
    g("shop",l(D(ell(0,.34,.36,.40),ell(0,.34,.20,.24)),M_),l(poly([(-.74,.30),(.74,.30),(.60,-.76),(-.60,-.76)],.04),W,bevel=.12),l(ngon(0,-.24,.24,4),"060606",o=0)); g("upgrade",l(poly([(0,.90),(.72,.14),(.30,.14),(.30,-.30),(-.30,-.30),(-.30,.14),(-.72,.14)],.03),W),l(box(0,-.66,.30,.13,.03),M_))
def glyph(name,ls):
    """White, tinted by the HUD: full cover everywhere, the form is told by grey tones and a lit bevel, not by see-through parts."""
    a=np.zeros((N,N)); v=np.ones((N,N))
    for d,c,b,gl,e,o in ls:
        lum=float(hexc(c)@np.array([.35,.5,.15])); k=cover(d)
        if o and a.max()>0: a=a*(1-cover(d-.075))
        if lum<.14: a=a*(1-k); continue
        t=.52+.48*min(1,lum*1.12) if name not in G else .44+.56*lum
        h=np.sqrt(np.clip(1-(1-np.clip(-d/max(b,.05),0,1))**2,0,1))*max(b,.05); h=blur(h,2.); gy,gx=np.gradient(h,2/N); s=np.clip(1+.34*(gx*.55-gy*-.9)*-1,.62,1.25)
        s=1+(-gx*-.0)+np.clip(-gy*1.0*-.24+gx*.12,-.30,.10); tone=np.clip(t*(.90+.10*np.clip(Y+.3,-1,1))*s,0,1)
        a=a*(1-k)+k; v=np.where(k>.02,tone,v)
    png(GLYPH/f"{name}.png",np.dstack([v,v,v,a]))
PAINTED=set((pathlib.Path(__file__).resolve().parents[1]/"icons"/"painted.txt").read_text().split())     # rendered by ArtSource/icons, never drawn over
def build(names=None):
    ICON.mkdir(parents=True,exist_ok=True);GLYPH.mkdir(parents=True,exist_ok=True);glyphs()
    for n,(h,ls,g) in R.items():
        if names and n not in names: continue
        if not (GEAR/f"{n}.png").exists() and n not in PAINTED:
            img=tile(h,seed=zlib.crc32(n.encode())); glow(img,U(*[q[0] for q in ls]),h,.10,18)
            for q in ls: layer(img,*q)
            png(ICON/f"{n}.png",img)
        if g: glyph(n,G.get(n,ls))
def rd(p):
    b=open(p,"rb").read(); w,h,_,ct=struct.unpack(">IIBB",b[16:26]); i=8;z=b""
    while i<len(b):
        n=struct.unpack(">I",b[i:i+4])[0]
        if b[i+4:i+8]==b"IDAT": z+=b[i+8:i+8+n]
        i+=12+n
    c=4 if ct==6 else 3; return np.frombuffer(zlib.decompress(z),np.uint8).reshape(h,-1)[:,1:].reshape(h,w,c)/255
commands();probe();hunter();gems();items();status();extra()
if __name__=="__main__":
    a=sys.argv[1:]
    if a and a[0]=="sheet":
        pre=a[1] if len(a)>1 else ""; dd=GLYPH if pre=="glyph" else ICON
        ns=[n for n in R if (dd/f"{n}.png").exists() and (pre in("","glyph") or n.startswith(pre))]
        cols=16; rows=-(-len(ns)//cols); s=np.zeros((rows*100,cols*100,3))+.1
        for i,n in enumerate(ns):
            q=blur(rd(dd/f"{n}.png"),(1,1,0))[1::8//3+0 or 1][:0] if 0 else rd(dd/f"{n}.png")
            q=q.reshape(128,2,128,2,-1).mean((1,3)); q=q[16:112,16:112] if 0 else q
            q=np.stack([np.stack([np.interp(np.linspace(0,127,96),np.arange(128),r) for r in np.stack([np.interp(np.linspace(0,127,96),np.arange(128),col) for col in q[...,k].T],1)]) for k in range(q.shape[2])],2)
            y,x=i//cols*100+2,i%cols*100+2
            s[y:y+96,x:x+96]=q if q.shape[2]==3 else q[...,:3]*q[...,3:]+.1*(1-q[...,3:])
        png(a[2],s); print(len(ns),ns[:0])
    else: build(a); print(len(R))
