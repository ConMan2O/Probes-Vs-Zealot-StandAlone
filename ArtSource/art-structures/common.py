from math import sin,cos,pi,radians
import random
R="Root"
def octo(a,rot=22.5):
    r=a/cos(pi/8); return [(r*cos(radians(rot+45*i)),r*sin(radians(rot+45*i))) for i in range(8)]
def ngon(r,n,rot=0): return [(r*cos(radians(rot+360*i/n)),r*sin(radians(rot+360*i/n))) for i in range(n)]
def cut(a,c,b=None):
    b=b or a; return [(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c),(-a+c,-b),(a-c,-b)]
def pad(k,glow="glow_cyan",feet=True,trim="porcelain"):
    """Shared foundation: one solid dark slab, a thin light line and four heavy rounded feet."""
    k.prism("dark_metal",R,cut(.49,.15),.09,(0,0,.045),bevel=.024,axis='Z',detail=False)
    k.prism(glow,R,cut(.452,.14),.014,(0,0,.092),bevel=0,axis='Z')
    k.prism("hull",R,cut(.44,.14),.05,(0,0,.115),bevel=.018,axis='Z',detail=False)
    if feet:
        for a in(45,135,225,315):
            k.shell(trim,R,[(0,.555,.555,a-17,a+17),(.10,.55,.55,a-16,a+16),(.17,.50,.50,a-12,a+12)],th=.13,n=5,bevel=.022,detail=False)
def spawn_death(ac,arm,parts,seed=1,also=None):
    """parts: [(bone, delay 0-.6, 'drop'|'rise'|'grow'|(x,y,z) offset)]  Spawn 1.0s / Death 1.2s"""
    rnd=random.Random(seed); d={b:(rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(.3,1)) for b,_,_ in parts}
    def sp(P,t,f):
        for b,dl,kind in parts:
            u=max(0,min(1,(t-dl)/(.4)))
            e=ac.curve(u,[(0,0),(1,1,'back')]); q=1-ac.curve(u,[(0,0),(1,1,'out')])
            if kind=='rise': P.loc(b,0,0,-.9*q); P.scale(b,max(.02,.5+.5*e) if u>0 else .02)
            elif kind=='drop': P.loc(b,0,0,1.1*q); P.rot(b,0,0,70*q); P.scale(b,max(.02,min(1,u*4)))
            elif kind=='grow': P.scale(b,max(.02,e))
            else: P.loc(b,*[c*q for c in kind]); P.scale(b,max(.02,min(1,u*3)))
    ac.action(arm,"Spawn",30,sp)
    def de(P,t,f):
        for i,(b,dl,kind) in enumerate(parts):
            x,y,z=d[b]; u=max(0,min(1,(t-.06*(len(parts)-1-i)/max(1,len(parts)-1))/.94))
            if i==0:   # foundation: judder, then settle into the deck
                j=.02*sin(60*t)*(1-t); P.loc(b,j,-j,-.7*ac.curve(t,[(0,0),(.5,.02),(1,1,'in')])); P.rot(b,5*u*x,5*u*y,0); continue
            fall=ac.curve(u,[(0,0),(.14,-.12,'out'),(.62,.85,'in'),(.74,.78,'out'),(1,1,'in')])
            P.rot(b,x*62*max(0,fall),y*62*max(0,fall),z*40*max(0,fall))
            P.loc(b,x*.16*u,y*.16*u,-.62*fall*HEIGHT(arm,b)); P.scale(b,1-.6*ac.curve(u,[(0,0),(.6,0),(1,1,'in')]))
    ac.action(arm,"Death",36,de)
def HEIGHT(arm,b): return arm.data.bones[b].head_local.z
