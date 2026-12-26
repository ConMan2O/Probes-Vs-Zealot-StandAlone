"""What every part of the Oni shares: lacquer, cord and cloth materials, rows of scales (one forged sheet whose relief is the scales), the lacing between the rows, braided rope."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import pi, sin, cos, radians
from mathutils import Matrix, Vector
from hd import V, step, _nrm
T = Matrix.Translation; R = Matrix.Rotation; EMI = (1., .021, .080)            # ff2850

# ------------------------------------------------------------------ materials
def _lacquer(body, deep, worn, r0=.24, metal=.55):
    """many coats over steel: deep glossy colour, darker in the hollows, rubbed to the brown primer and then to the metal on the edges, fine crackle, dust"""
    def fn(N, co):
        lin = hd._lin; big = N.noise(co, 8., 5, .6); mid = N.noise(co, 34., 7, .68); fine = N.noise(co, 190., 4, .6); sc = hd._scratches(N, co); cav = N.sub(1., N.ao(.022)); conv = N.sub(1., N.ao(.0012, True))
        c = N.mix(N.ramp(big, .32, .68), lin(deep), lin(body)); c = N.vm('SCALE', c, scale=N.ramp(mid, .25, .75, .80, 1.18))
        e = N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .50)), .26, .50); e = N.mul(e, N.ramp(fine, .30, .60, .35, 1.)); prim = N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .55)), .16, .30)
        c = N.mix(N.mul(prim, .45), c, lin('4a2a22')); c = N.mix(N.mul(e, .80), c, lin(worn)); c = N.mix(N.mul(sc, .20), c, lin(worn)); so = N.ramp(N.add(cav, N.mul(N.sub(mid, .5), .4)), .30, .92); c = N.mix(N.mul(so, .62), c, (.010, .0085, .0085))
        cr = N.sub(1., N.ramp(N.m('ABSOLUTE', N.sub(N.noise(co, 120., 6, .75, 1.2), .5)), .0, .018)); ro = N.add(r0, N.add(N.mul(N.sub(big, .5), .16), N.mul(N.sub(mid, .5), .30))); ro = N.f(e, ro, .34); ro = N.f(so, ro, .66); ro = N.m('MINIMUM', N.m('MAXIMUM', ro, .12), .85)
        return dict(color=c, metal=N.f(e, N.f(so, metal, .15), .95), rough=ro, height=N.add(N.mul(N.sub(mid, .5), .30), N.add(N.mul(cr, -.05), N.mul(sc, -.05))), dist=.0009, spec=.7)
    return fn
def _cord(a, b, dust):
    """flat silk braid: herring-bone plait from the UV (u across, v along, metres)"""
    def fn(N, co):
        x, y = hd._uv(N, .0052, .0036); z = N.m('ABSOLUTE', N.sub(N.m('FRACT', x), .5)); w = N.m('FRACT', N.add(y, N.mul(z, 1.3))); h = N.m('SQRT', N.m('MAXIMUM', N.sub(1., N.m('POWER', N.sub(N.mul(w, 2.), 1.), 2.)), .0)); big = N.noise(co, 16, 4, .6); fz = N.noise(co, 700, 2, .6); cav = N.sub(1., N.ao(.012))
        c = N.mix(N.ramp(big, .3, .7), hd._lin(a), hd._lin(b)); c = N.vm('SCALE', c, scale=N.mul(N.ramp(h, .1, .95, .35, 1.12), N.ramp(fz, .25, .7, .8, 1.15))); c = N.mix(N.mul(N.ramp(cav, .25, .9), .75), c, hd._lin(dust))
        return dict(color=c, metal=0., rough=.62, height=N.add(h, N.mul(fz, .2)), dist=.0011, spec=.45)
    return fn
def _strand(a, b, dust):
    """fibres along the strand"""
    def fn(N, co):
        x, y = hd._uv(N, .0011, .012); f = N.m('SINE', N.mul(N.add(x, y), 2*pi)); f = N.add(.5, N.mul(f, .5)); big = N.noise(co, 14, 5, .65); fz = N.noise(co, 500, 3, .7); cav = N.sub(1., N.ao(.020))
        c = N.mix(N.ramp(big, .3, .7), hd._lin(a), hd._lin(b)); c = N.vm('SCALE', c, scale=N.mul(N.ramp(f, 0., 1., .55, 1.15), N.ramp(fz, .25, .7, .75, 1.2))); c = N.mix(N.mul(N.ramp(cav, .2, .85), .8), c, hd._lin(dust))
        return dict(color=c, metal=0., rough=.85, height=N.add(N.mul(f, .6), N.mul(fz, .5)), dist=.0010, spec=.3)
    return fn
def _weave(a, b, worn, dust):
    def fn(N, co):
        h, w, _, _ = hd._twill(N, .0014); big = N.noise(co, 5., 5, .65); mid = N.noise(co, 26., 6, .7); slub = N.noise(N.vm('MULTIPLY', co, (260, 260, 16)), 1., 3, .6); cav = N.sub(1., N.ao(.06)); q = N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0], co)
        ridge = N.ramp(N.add(N.sub(1., N.ao(.012, True)), N.mul(N.sub(mid, .5), .4)), .30, .85); low = N.mul(N.ramp(q.outputs[2], .70, .28), N.ramp(mid, .35, .65, .2, 1.)); lin = hd._lin
        c = N.mix(N.ramp(big, .32, .68), lin(a), lin(b)); c = N.mix(N.mul(low, .40), c, lin(dust)); c = N.mix(N.mul(ridge, .45), c, lin(worn)); c = N.vm('SCALE', c, scale=N.mul(N.ramp(h, .1, 1., .55, 1.15), N.ramp(slub, .3, .7, .78, 1.2))); c = N.mix(N.mul(N.ramp(cav, .2, .9), .72), c, (.0045, .004, .0045))
        return dict(color=c, metal=0., rough=N.add(.78, N.mul(N.sub(mid, .5), .2)), height=N.add(N.mul(h, .5), N.mul(slub, .4)), dist=.0011, spec=.30)
    return fn
def _gleam(p): return lambda N, co: dict(color=(.05, .002, .006), metal=0., rough=.35, emis=EMI, power=p, height=0., dist=.0001)
hd.RECIPE.update(
 urushi=_lacquer('25272c', '15161a', '9aa0a8', .22), blood=_lacquer('530b12', '2f060a', '9a8a84', .23, .45), crimson=_lacquer('6c0c14', '37060b', 'a08c86', .21, .40), urushi2=_lacquer('1b1d21', '111215', '6f757d', .36, .45),
 cord=_cord('74777c', '575a60', '191718'), cordred=_cord('6a1219', '480b11', '140809'), rope=_strand('716d66', '504c47', '171412'), ropered=_strand('4a0d13', '30080c', '120607'),
 hakama=_weave('111116', '18181e', '2c2b32', '26211f'), hakama_in=_weave('2c060b', '3d0a10', '6a2a2a', '2c1814'), gi=_weave('101014', '19191e', '3c3b41', '232020'), oni_glow=_gleam(1.7))
hd.RECIPE['bone'] = lambda N, co: hd._metal(N, co, 'c4c0b4', 'fffdf2', .30, .8, 1., ('4a3a2c', .45), .2)
hd.RECIPE['silver'] = lambda N, co: hd._metal(N, co, '85888e', 'd6dade', .40, .8, 1.15, ('2c2622', .45), .35)
hd.RECIPE['horn'] = lambda N, co: hd._metal(N, co, '3a3c42', 'c0c6ce', .34, .9, 1., ('1a1210', .4), .5)

# the second Oni: near black gunmetal rubbed bare on its edges, ox-blood lames over black iron, heavy wool, dark red silk, aged bronze
_M = lambda *a: (lambda N, co: hd._metal(N, co, *a))
hd.RECIPE.update(gun=_M('2b2d31', '8b9097', .44, 1.0, 1.0, ('3a2217', .30), .5), gun2=_M('1b1c1f', '6a6f76', .50, .8, 1.1, ('2f1c14', .35), .6), mechd=_M('232427', '7d7f83', .38, .9, 1.2, ('4a2a18', .45), .3), bronzed=_M('54422f', 'b3946a', .42, .9, 1.2, ('22140c', .5), .4),
 lame=_lacquer('3c0e12', '1d0709', '80695e', .40, .35), lamek=_lacquer('201b1c', '121011', '77716c', .42, .40),
 wool=_weave('131315', '1b1b1e', '38383d', '1d1a1a'), woolred=_weave('360b10', '220709', '5a2226', '180a0b'), silk=_cord('5a1016', '3c0a0f', '120607'), silkrope=_strand('4e0e14', '330a0e', '110506'), core_hot=lambda N, co: dict(color=(.05, .002, .006), metal=0., rough=.35, emis=(1., .10, .10), power=3.2, height=0., dist=.0001))

# ------------------------------------------------------------------ rows of scales
def kozane(n, h=.0030, head=.30, lap=.75):
    """relief of one row: n narrow scales, each lies over its neighbour (saw tooth with a round back) and ends in a round head at the top"""
    def f(u, v, P):
        x = np.mod(np.clip(u, 0, .99999)*n, 1); saw = h*(lap*x+(1-lap)*(1-(2*x-1)**2)-.45); drop = -.55*h*np.clip((x-.93)/.07, 0, 1)
        hh = head*(1-np.sqrt(np.clip(1-(1.9*(x-.5))**2, 0, 1)))*.9+.02; top = -h*1.25*(1-step(hh, hh+.05, v)); g = -.0011*np.exp(-((v-.80)/.035)**2)*(1-np.abs(2*x-1)**4)
        return (saw+drop+g)*step(0, .02, u)*step(0, .02, 1-u)+top
    return f
def ribbon(b, P, N, w=.0052, th=.0019, mat='cord'):
    """flat braid along points P with normals N"""
    h = w/2; c = th*.45; q = [(-h, -.0004), (-h, th-c), (-h+c, th), (0, th*1.08), (h-c, th), (h, th-c), (h, -.0004)][::-1]; P, N = V(P), V(N); T_, S, Nn = hd._frames(P, N); pr = np.array(q); G = P[:, None]+S[:, None]*pr[None, :, :1]+Nn[:, None]*pr[None, :, 1:]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); uv = np.stack(np.broadcast_arrays((pr[:, 0]/w*.0052+.0026)[None], L[:, None]), -1); b.grid(G, mat, uv)
def smooth_path(pts, nrm, m=14):
    c, n = hd.curve(pts), hd.curve(nrm); q = np.linspace(0, 1, m); return c(q), _nrm(n(q))
def lace(b, A, B, us, va=.70, vb=.36, mat='cord', w=.0052, pair=True, gap=.0066, wid=.3):
    """cords from holes in row A over its lower edge down to holes in row B"""
    for u in us:
        for s in ((-1, 1) if pair else (0,)):
            a = np.array([u+s*gap/2/wid]); P = []; N = []
            for F, vs, l in ((A, (va, va+.05, (va+1)/2, .97), (-.0014, .0022, .0026, .0028)), (B, ((vb+.02), vb-.0, vb+.10), (.0040, .0022, -.0020))):
                vv = vs if F is A else (max(vb-.06, .02), vb, vb+.05)
                for v, d in zip(vv, l): q = np.array([v]); n = F.n(a, q)[0]; P.append(F(a, q)[0]+n*d); N.append(n)
            Q, M = smooth_path(P, N, 18); ribbon(b, Q, M, w, .0019, mat)
def cross(b, F, us, v, wid, size=.011, mat='cordred'):
    """hishinui: small X knots on the last row"""
    for u in us:
        for s in (-1, 1):
            q = np.linspace(-1, 1, 9); U = u+q*size*.5/wid; W = v+s*q*.13; P = F(U, W); N = F.n(U, W); l = .0010+.0026*(1-q**4)+(.0014*(1-q*q) if s > 0 else 0); ribbon(b, P+N*l[:, None], N, .0044, .0018, mat)
def rows(name, S, n, a, t, mats, bones, scales, up=.007, over=.34, lacing=None, th=.0036, rim=None, rim_mat='silver', left=None, right=None, bot=None, res=.0022, cordmat='cord', knots=True, solid=(), scale_h=.0030, top0=None, corner=.004, relief=None, widths=None, va=.68, lastbot=None):
    """lamellar: n rows between t0 and t1 of surface S. a = (a0, a1) or fn(row) -> (a0, a1); mats, bones, scales: one value or fn(row). -> (objects, sheets)"""
    f = lambda q, i: q(i) if callable(q) else q; t0, t1 = t; p = (t1-t0)/(n-1+1/(1-over)+0) if n > 1 else (t1-t0); H = p/(1-over) if n > 1 else p; out = []; Fs = []
    for i in range(n):
        a0, a1 = f(a, i); k = f(scales, i); ta = t0+p*i; sheet = i in solid; rel = [lambda u, v, P: up*np.clip(v, 0, 1)**1.15-up*.55]+([] if sheet else [kozane(k, scale_h)])+([relief] if relief else [])
        F = hd.patch(S, hd.box(a0, a1, ta, ta+H, bot=(lastbot if i == n-1 and lastbot else bot), top=top0 if i == 0 else bot, left=left, right=right), relief=rel); Fs.append(F)
        out.append(hd.plate(f'{name}_{i}', F, f(bones, i), f(mats, i), th=th, rim='roll', rim_r=.0024, rim_mat=rim_mat if rim is None or i in rim else f(mats, i), edges='b' if not sheet else 'tblr', corner=corner, res=res, inner='urushi2'))
    if lacing is not None:
        us = f(lacing, 0) if callable(lacing) else lacing
        for i in range(n-1):
            b = hd.Buf(); q = np.linspace(0, 1, 30); wid = np.linalg.norm(np.diff(Fs[i](q, q*0+.6), axis=0), axis=1).sum(); us = lacing(i) if callable(lacing) else lacing; lace(b, Fs[i], Fs[i+1], us, va, over+.07, cordmat, wid=wid); out.append(b.make(f'{name}_lace{i}_seam', f(bones, i), 40))
    if knots and n-1 not in solid:
        b = hd.Buf(); q = np.linspace(0, 1, 30); wid = np.linalg.norm(np.diff(Fs[-1](q, q*0+.6), axis=0), axis=1).sum(); us = lacing(n-1) if callable(lacing) else lacing if lacing is not None else np.linspace(.1, .9, 7); cross(b, Fs[-1], us, .78, wid); out.append(b.make(f'{name}_knots_seam', f(bones, n-1), 40))
    return out, Fs

# ------------------------------------------------------------------ rope: strands wound round a path
def rope(name, pts, r, bone, strands=3, pitch=None, mats=('rope',), n=12, step_=.004, taper=None, ends=False, phase=0., soft=None, dense=None):
    """thick laid rope; r = outer radius, one number or one per point"""
    b = hd.Buf(); P = hd._dense(pts, step_) if dense is None else V(dense); q = np.linspace(0, 1, len(P)); rr = np.full(len(P), r) if np.isscalar(r) else np.interp(q, np.linspace(0, 1, len(r)), r); T_, S, N = hd._frames(P); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); pitch = pitch or float(np.mean(rr))*5.2
    for k in range(strands): a = 2*pi*(k/strands+L/pitch)+phase; Q = P+(S*np.cos(a)[:, None]+N*np.sin(a)[:, None])*(rr*.50)[:, None]; hd._sweep(b, Q, hd._circle(1, n), mats[k % len(mats)], None, rr*.56)
    return b.make(name, bone, 60)
def braid(name, pts, w, bone, mats=('cord', 'cord', 'cordred'), step_=.003, pitch=None, th=.5, n=10):
    """flat three strand plait"""
    b = hd.Buf(); P = hd._dense(pts, step_); T_, S, N = hd._frames(P); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); pitch = pitch or w*2.6
    for k in range(3): a = 2*pi*(L/pitch+k/3); Q = P+S*(np.sin(a)*w*.30)[:, None]+N*(np.sin(2*a)*w*.13)[:, None]; hd._sweep(b, Q, hd._circle(w*.20, n, 1., .9), mats[k], None)
    return b.make(name, bone, 60)
def tassel(name, p, d, bone, l=.10, r=.014, mat='rope', n=26, seed=0):
    """bound head and a skirt of threads"""
    rng = np.random.default_rng(seed); b = hd.Buf(); d = _nrm(V(d)); M = hd.frame(p, d); hd._lathe(b, [(0, -.012), (r*.45, -.011), (r*.75, -.004), (r*.80, .004), (r*.62, .010), (r*.60, .012), (r*.72, .013), (r*.72, .020), (r*.60, .021), (0, .021)], M, mat, 20)
    for i in range(n):
        a = 2*pi*i/n*2.4; q = (.35+.65*(i/n)); g = np.linspace(0, 1, 9); x = r*q*(.65+.45*g**.7+rng.uniform(-.05, .10)*g); ln = l*rng.uniform(.88, 1.04); Q = np.stack([x*np.cos(a+.15*g), x*np.sin(a+.15*g), .018+ln*g], -1); hd._sweep(b, hd._xf(M, Q), hd._circle(.0021, 6), mat, None, 1-.45*g)
    return b.make(name, bone, 60)
# ------------------------------------------------------------------ weights
def group(o, W):
    """vertex groups from {bone: weight array}"""
    s = np.maximum(sum(W.values()), 1e-6)
    for k, w in W.items():
        w = np.round(np.asarray(w)/s*40).astype(int)
        if not w.any(): continue
        gp = o.vertex_groups.new(name=k); [gp.add(np.nonzero(w == q)[0].tolist(), q/40, 'REPLACE') for q in range(1, 41) if (w == q).any()]
    o['bones'] = 'weights'; return o
co = lambda o: (lambda c: (o.data.vertices.foreach_get('co', c), c.reshape(-1, 3))[1])(np.empty(len(o.data.vertices)*3))

__all__ = [n for n in globals() if not n.startswith('__')]
hd.RECIPE['oni_glowline'] = lambda N, co: dict(color=(.05, .002, .002), metal=0., rough=.35, emis=(1., .035, .025), power=2.4, height=0., dist=.0001)
