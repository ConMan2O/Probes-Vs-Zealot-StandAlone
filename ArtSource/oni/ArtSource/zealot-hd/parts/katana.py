"""The long blade in the right fist, second version: a broad machined steel back with a segmented channel, and an edge that is a band of heat which grows wider and hotter towards a molten tip (bone Blade_R);
stepped collar, big round openwork guard, wrapped hilt with a metal cap (bone Hilt_R).   bl.sh parts/katana.py preview [close]
d = metres from the fist towards the tip (world -Y in bind pose), edge down. The back is the outer side of the curve and sweeps down to the point, as in the owner's picture."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from okit import _cord as okit_cord
from hd import HANDT
from mathutils.geometry import tessellate_polygon
H0 = V((-HANDT[0], HANDT[1], HANDT[2])); I = np.interp; GUARD = .078; BASE = .100; TIP = 1.300; HOT = .215
def arc(d): s = np.clip((np.asarray(d, float)-BASE)/(TIP-BASE), 0, 1.1); return .072*s-.138*s**2.4
at = lambda x, d, z: np.stack(np.broadcast_arrays(H0[0]+x, H0[1]-np.asarray(d, float), H0[2]+np.asarray(z, float)+arc(d)), -1)
bump = lambda x, c, w, e: step(c-w/2-e, c-w/2+e, x)*(1-step(c+w/2-e, c+w/2+e, x))                                   # soft edged box

# ------------------------------------------------------------------ materials: UV = (metres from the very edge, d)
def _edge(N, co):
    """dark steel that takes on heat: deep red, red, nearly white on the last millimetres; past the middle the heat eats further into the steel, the tip is melt with a thin dark crust"""
    r = hd._metal(N, co, '3a3b3f', '8d8f93', .38, .5, .6, ('2a1512', .35), .3); x, d = hd._uv(N, 1., 1.); k = N.ramp(d, HOT, TIP); m = N.ramp(d, TIP-.42, TIP-.03); m = N.m('POWER', m, 1.5); wob = N.sub(N.noise(co, 42., 5, .65), .5); fine = N.sub(N.noise(co, 150., 4, .7, .8), .5)
    wide = N.add(N.add(.0098, N.mul(k, .0022)), N.mul(m, .0220)); q = N.sub(1., N.m('DIVIDE', N.add(x, N.add(N.mul(wob, N.add(.0012, N.mul(m, .018))), N.mul(fine, N.mul(m, .010)))), wide)); q = N.m('MINIMUM', N.m('MAXIMUM', q, 0.), 1.)      # 1 on the edge, 0 where the heat ends
    start = N.ramp(d, HOT-.012, HOT+.004); q = N.mul(q, start); body = N.ramp(q, .0, .62); core = N.ramp(q, N.sub(.62, N.mul(m, .16)), N.sub(1., N.mul(m, .12))); glow = N.mul(body, body)
    crust = N.mul(N.ramp(N.noise(co, 62., 5, .7, .9), .50, .60), N.mul(m, N.ramp(q, .92, .55))); live = N.sub(1., N.mul(crust, .72))
    r['color'] = N.mix(N.mul(body, .9), r['color'], (.05, .004, .004)); r['metal'] = N.f(body, r['metal'], .0); r['emis'] = N.mix(core, (1., .016, .010), N.mix(m, (1., .20, .10), (1., .50, .34))); r['power'] = N.mul(N.mul(live, N.add(N.mul(glow, 1.15), N.mul(core, N.add(2.3, N.add(N.mul(k, 1.2), N.mul(m, 3.4)))))), N.add(.80, N.mul(k, .45))); r['height'] = N.add(N.mul(r['height'], .5), N.mul(crust, N.mul(m, .9))); return r
hd.RECIPE['oni_edge'] = _edge
hd.RECIPE['oni_blade'] = lambda N, co: _steel(N, co)
def _steel(N, co):
    """brushed dark steel; towards the heat a paler polished zone that ends in a wavy temper line"""
    r = hd._metal(N, co, '92979d', 'cdd1d5', .40, .45, .45, ('3a2c25', .16), .10, .35); x, d = hd._uv(N, 1., 1.); s = N.n('ShaderNodeCombineXYZ'); N.set(s.inputs[0], N.mul(x, 900.)); N.set(s.inputs[1], N.mul(d, 7.)); br = N.sub(N.noise(s.outputs[0], 1., 3, .6), .5); w = N.sub(N.noise(N.vm('MULTIPLY', co, (0, 1, 0)), 34., 4, .6), .5)
    y = N.add(x, N.mul(w, .014)); pol = N.ramp(y, .0262, .0250); line = N.mul(pol, N.ramp(y, .0225, .0250)); c = N.vm('SCALE', r['color'], scale=N.add(1., N.mul(br, .55))); c = N.mix(N.mul(pol, .35), c, hd._lin('a8adb3')); c = N.mix(N.mul(line, .75), c, hd._lin('c6cace')); r['color'] = c; r['metal'] = N.mul(r['metal'], .28); r['rough'] = N.add(N.f(pol, .46, .34), N.mul(br, .16)); r['height'] = N.add(N.mul(r['height'], .35), N.mul(br, .10)); return r
def _guard(N, co): r = hd._metal(N, co, '6c7177', 'd0d4d8', .40, 1.1, .8, ('3a261b', .28), .35); r['metal'] = N.mul(r['metal'], .40); return r
hd.RECIPE['guardmetal'] = _guard
hd.RECIPE['oni_glowline'] = lambda N, co: dict(color=(.05, .002, .002), metal=0., rough=.35, emis=(1., .035, .025), power=2.4, height=0., dist=.0001)

hd.RECIPE['gripwrap'] = okit_cord('232224', '171618', '0b0a0a')

# ------------------------------------------------------------------ small tools
def slab(b, poly, t, mat, bev=.0010, x0=0., A=at):
    """prism of an outline [(d, z)] through the blade, half thickness t, chamfered; closed"""
    P = V(poly); a = sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P))); P = P if a > 0 else P[::-1]; n = len(P); e = _nrm(np.roll(P, -1, 0)-P); nr = np.stack([-e[:, 1], e[:, 0]], -1); n0 = np.roll(nr, 1, 0); mi = nr+n0; mi = mi/np.maximum((mi*nr).sum(1, keepdims=True), .35); Q = P+mi*bev
    G = np.stack([A(x0+x, S[:, 0], S[:, 1]) for x, S in ((-t, Q), (-t+bev, P), (t-bev, P), (t, Q))]); b.grid(G, mat, loop_u=True, flip=True); tr = np.array(tessellate_polygon([[Vector((*q, 0)) for q in Q]])); tr = np.concatenate([tr, tr[:, 2:]], 1); c = Q[tr[:, 1]]-Q[tr[:, 0]]; g = Q[tr[:, 2]]-Q[tr[:, 0]]; neg = c[:, 0]*g[:, 1]-c[:, 1]*g[:, 0] < 0; tr[neg] = tr[neg][:, [2, 1, 0, 0]]
    b.add(G[3], tr, mat, flip=False); b.add(G[0], tr, mat, flip=True)
def band(b, P, N, w, th, mat):
    """ribbon with an underside and ends: closed"""
    ribbon(b, P, N, w, th, mat); P, N = V(P), V(N); _, S, M = hd._frames(P, N); h, c = w/2, th*.45; q = V([(-h, -.0004), (-h, th-c), (-h+c, th), (0, th*1.08), (h-c, th), (h, th-c), (h, -.0004)][::-1]); G = P[:, None]+S[:, None]*q[None, :, :1]+M[:, None]*q[None, :, 1:]; b.grid(G[:, [-1, 0]], mat)
    for i in (0, -1): b.add(G[i], [[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 6]], mat)
def tidy(o, dist=.00012):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); dist and bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist); dist and bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist*.5); dist and bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

# ------------------------------------------------------------------ blade
CUTS = (.262, .372, .468, .598, .690, .806, .905, 1.010)                                       # slanted joints between the plates of the back
DRIPS = ((1.105, .0010, .0100), (1.158, .0020, .0085), (1.198, .0013, .0100), (1.224, .0034, .0070), (1.258, .0018, .0085))
def outline(d):
    """top, bottom, line between steel and heat"""
    s = np.clip((d-BASE)/(TIP-BASE), 0, 1); w = I(d, [BASE, .45, 1.00, TIP], [.0740, .0715, .0640, .0560]); k = np.clip((d-1.015)/(TIP-1.015), 0, 1); bot = -.034+0*d+.004*s; top = bot+w*np.maximum(1-k**1.85, .0)
    for i, c in enumerate(CUTS): top = top-(.0030 if i % 2 else .0018)*np.clip(1-(d-c)/.075, 0, 1)*step(c-.0012, c+.0012, d)*(1-k)                                                               # every plate starts with a little step in the back
    drip = sum(h*np.clip(1-((d-c)/w_)**2, 0, 1)**.95 for c, h, w_ in DRIPS); mel = step(1.04, 1.22, d); bot = bot-drip-mel*.0006*(np.sin(d*190)+.6*np.sin(d*331+1))*(1-k**6); band = np.minimum(.0175+.0195*step(.95, 1.24, d), (top-bot)*.80); return top, bot, bot+drip+band, drip
def blade():
    b = hd.Buf(); d = np.concatenate([np.linspace(BASE-.02, 1.03, 640), np.linspace(1.03, TIP, 300)[1:]]); k = np.clip((d-1.05)/(TIP-1.05), 0, 1); D0 = d[None]
    a0 = np.concatenate([np.linspace(0, .14, 9), np.linspace(.14, 1, 50)[1:]])[:, None]; tent = I(a0, [0, .16, .30, .74, .97, 1], [0, 0, 1, 1, 0, 0]); jog = .075*(sum((-1)**i*step(c+.030, c+.052, D0) for i, c in enumerate(CUTS))*2-1); a = a0+jog*tent                                  # the net of the mesh follows the channel ...
    D = D0+I(a0, [0, .42, .60, 1], [0, -.023, -.023, 0])*step(BASE-.01, BASE+.06, D0)*(1-step(1.03, 1.20, D0)); D = D+0*a; top, bot, ham, _ = outline(D); f = I(a0, [0, .3], [1, 0]); top = outline(D0+0*a)[0]*f+top*(1-f)                                                               # ... and the slant of the cuts, so every line is clean
    th = I(D, [BASE, .5, 1.05, TIP], [.0058, .0053, .0046, .0026]); h = th*I(a0, [0, .025, .34, .40, .70, 1], [.42, .60, 1.12, 1.10, .80, .72]); fade = 1-step(.93, 1.02, D0); ch = bump(a0, .52, I(D0, [BASE, .95], [.25, .13]), .022)
    gaps = sum(bump(D0, c-.006, .020 if i % 2 else .034, .0016) for i, c in enumerate(CUTS)); h = h-.0034*ch*(1-np.clip(gaps, 0, 1))*fade                                                                # segmented channel with bridges left standing
    cut = sum(bump(D0, c, .0032, .0010) for c in CUTS)*(1-step(.36, .38, a0)); cut2 = sum(bump(D0, c+.050, .0030, .0010) for c in CUTS[:-1])*step(.67, .69, a0); h = h-.0015*np.clip(cut+cut2, 0, 1)
    pl = sum(bump(D0, (CUTS[i]+CUTS[i+1])/2, CUTS[i+1]-CUTS[i]-.006, .0010) for i in (0, 2, 3, 5))*step(.13, .16, a0)*(1-step(.34, .37, a0)); h = h+.0008*np.clip(pl, 0, 1); lip = step(.955, .985, a0); h = np.maximum(h-.0012*lip, .0010)      # plates; the steel ends in a lip over the heat
    zz = top*(1-a)+ham*a; us = zz-bot; top, bot, ham, drip = outline(d); v = np.linspace(0, 1, 19)[:, None]; zb = ham*(1-v)+bot*v; t1 = h[-1:]; tb = np.maximum(.00235-.0004*k, .0016); hb = np.where(v < .06, t1*(1-v/.06)+(t1-.0008)*v/.06, 0)+np.where(v >= .06, tb+(np.maximum(t1-.0008, tb)-tb)*(1-np.clip((v-.06)/.60, 0, 1))**1.1, 0); hb = hb*np.sqrt(np.clip(1-np.clip((v-.80)/.20, 0, 1)**2, 0, 1))
    floor = (ch*(1-np.clip(gaps, 0, 1))*fade > .55)[:-1, :-1].astype(int)
    for q in (h, hb): q[:, 0] = 0; q[:, -1] = 0
    for s in (1, -1):
        b.grid(at(s*h, D, zz), (floor.ravel(), ['oni_blade', 'gun2']), np.stack(np.broadcast_arrays(us, D), -1), flip=s > 0); b.grid(at(s*hb, D0, zb), 'oni_edge', np.stack(np.broadcast_arrays(np.maximum(zb-bot-drip, 0)+0*D0, D0), -1), flip=s > 0)
    for s in (1, -1): b.grid(at(s*h[0]*np.linspace(1, 0, 3)[:, None], D0, top), 'oni_blade', np.stack(np.broadcast_arrays(np.full((3, 1), .06), D0), -1), flip=s < 0)                                    # flat back
    o = [tidy(b.make('katana_blade', 'Blade_R', 30), 0)]
    return o

# ------------------------------------------------------------------ guard, collar, hilt
def fittings():
    L = []; b = hd.Buf()                                         # stepped collar: three sleeves, a long jaw under the blade where the heat starts
    slab(b, [(GUARD+.004, -.040), (.150, -.040), (.158, -.030), (.158, .030), (.150, .0385), (GUARD+.004, .0385)], .0118, 'mechd', .0016)
    slab(b, [(.120, -.0425), (.196, -.0400), (.222, -.0310), (.206, -.0170), (.170, -.0100), (.120, -.0100)], .0098, 'bronzed', .0016)
    slab(b, [(.120, .0060), (.176, .0060), (.190, .0180), (.186, .0400), (.120, .0400)], .0088, 'gun', .0016); slab(b, [(GUARD+.002, -.0440), (.104, -.0440), (.110, -.0380), (.110, .0370), (.104, .0425), (GUARD+.002, .0425)], .0150, 'gun2', .0018)
    for s in (1, -1):
        slab(b, [(.117, -.026), (.143, -.026), (.149, -.018), (.149, .012), (.141, .021), (.117, .021)], .0016, 'gun', .0008, s*.0124); hd._lathe(b, [(0, 0), (.0042, 0), (.0042, .0012), (.0034, .0020), (.0020, .0020), (.0018, .0008), (0, .0008)], hd.frame(tuple(at(s*.0136, .131, -.003)), (s, 0, 0)), 'bronzed', 18)
        hd._block(b, hd.frame(tuple(at(s*.0099, .180, -.0255)), (s, 0, 0), (0, -1, .12)), (.030, .0030, .0014), 'oni_glowline', .0003)
    L.append(b.make('katana_collar', 'Hilt_R', 32)); b = hd.Buf(); M = hd.frame(tuple(at(0., GUARD, 0.)), (0, -1, 0), (1, 0, 0)); n = 192; A = np.linspace(0, 2*pi, n, endpoint=False)
    def ring(prof, mat, notch=0., nn=12, w=.12, sq=0.):
        c = np.abs(np.mod(A*nn/(2*pi)+.5, 1)-.5); nt = 1-step(w*.5, w*.5+.035, c); G = np.stack([np.stack([(r-notch*nt*o)*(1+sq*np.cos(8*A))*np.cos(A), (r-notch*nt*o)*(1+sq*np.cos(8*A))*np.sin(A), z*(1-.32*nt*o)+0*A], -1) for r, z, o in prof]); G = np.concatenate([G, G[:1]]); b.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), mat, loop_u=True, flip=True)
    ring([(.0580, -.0070, 0), (.0600, -.0092, 0), (.0640, -.0098, 1), (.0790, -.0098, 1), (.0815, -.0074, 1), (.0815, .0074, 1), (.0790, .0098, 1), (.0640, .0098, 1), (.0600, .0092, 0), (.0580, .0070, 0)], 'guardmetal', .0052, 12, .16, .012)
    ring([(.0520, -.0045, 0), (.0535, -.0060, 0), (.0590, -.0060, 0), (.0590, .0060, 0), (.0535, .0060, 0), (.0520, .0045, 0)], 'mechd'); ring([(.0100, -.0080, 0), (.0330, -.0080, 0), (.0360, -.0055, 0), (.0360, .0055, 0), (.0330, .0080, 0), (.0100, .0080, 0)], 'gun2'); ring([(.0265, -.0105, 0), (.0300, -.0105, 0), (.0310, -.0095, 0), (.0310, .0095, 0), (.0300, .0105, 0), (.0265, .0105, 0)], 'bronzed')
    for i in range(8):
        t = 2*pi*(i+.5)/8; hd._block(b, M@R(t, 4, 'Z')@T((.0445, 0, 0)), (.0240, .0120 if i % 2 else .0080, .0090), 'guardmetal', .0014)
    for i in range(12):
        t = 2*pi*(i+.5)/12
        for z in (-1, 1): hd._block(b, M@R(t, 4, 'Z')@T((.0708, 0, z*.0098)), (.0090, .0200, .0024), 'guardmetal', .0007); 
        if i % 3 == 0:
            for z in (-1, 1): hd._lathe(b, [(0, 0), (.0034, 0), (.0034, .0012), (.0026, .0020), (0, .0020)], M@R(t, 4, 'Z')@T((.0708, 0, z*.0105))@(R(pi, 4, 'X') if z < 0 else Matrix()), 'bronzed', 16)
    L.append(b.make('katana_guard', 'Hilt_R', 32)); b = hd.Buf(); m = 170; d = np.linspace(.066, -.262, m); P = at(0*d, d, 0); s = np.linspace(0, 1, m); k = 1-.06*np.sin(pi*s); rx, rz = .0140, .0178; a = np.linspace(0, 2*pi, 32, endpoint=False); up = np.tile((0, 0, 1.), (m, 1)); hd._sweep(b, P, [(rx*cos(t), rz*sin(t)) for t in a], 'lamek', up, k); L.append(b.make('katana_core', 'Hilt_R', 60)); b = hd.Buf(); T_, S, N = hd._frames(P, up); turns = 6.
    for sg in (1, -1):                                            # crossed leather, one band over the other in turn
        for ph in (0, pi): t = ph+sg*2*pi*s*turns; c = np.cos(t); e = (S*(c*rx)[:, None]+N*(np.sin(t)*rz)[:, None])*k[:, None]; nn = _nrm(S*(c/rx)[:, None]+N*(np.sin(t)/rz)[:, None]); band(b, P+e+nn*(.0006+.0020*(.5+.5*sg*np.cos(2*t)))[:, None], nn, .0150, .0030, 'gripwrap')
    L.append(b.make('katana_wrap', 'Hilt_R', 45)); b = hd.Buf(); A = np.linspace(0, 2*pi, 64, endpoint=False); el = lambda q, z: np.stack([rx*q*np.cos(A), rz*q*np.sin(A), 0*A+z], -1)
    for dd, rr, mt in ((GUARD-.012, ((.9, -.016), (1.22, -.016), (1.32, -.013), (1.32, -.007), (1.24, -.0055), (1.24, -.003), (1.40, -.001), (1.40, .006), (.9, .006)), 'mechd'), (-.262, ((.0, -.0230), (.50, -.0230), (.55, -.0215), (.62, -.0215), (.70, -.0235), (1.12, -.0235), (1.26, -.0195), (1.26, -.0100), (1.18, -.0085), (1.18, -.0060), (1.30, -.0045), (1.30, .0090), (1.22, .0120), (.9, .0120)), 'gun')):
        G = np.stack([el(q, z) for q, z in rr]+([el(rr[0][0], rr[0][1])] if dd > 0 else [el(.0, .0120)])); b.grid(hd._xf(hd.frame(tuple(at(0., dd, 0.)), (0, -1, 0), (1, 0, 0)), G.reshape(-1, 3)).reshape(G.shape), mt, loop_u=True)
    for x in (1, -1): hd._block(b, hd.frame(tuple(at(x*.0158, -.262, 0)), (x, 0, 0), (0, -1, 0)), (.009, .012, .010), 'bronzed', .001)
    L.append(b.make('katana_fittings', 'Hilt_R', 35)); return L
def build(): hd.part('katana'); return blade()+[tidy(o, 0) for o in fittings()]
if __name__ == '__main__' and 'preview' in sys.argv:
    hd.reset(); O = build(); hd.stats(O); c = (-.425, -.60, 1.0)
    if 'close' in sys.argv: hd.render('katana_close.png', O, [((-.425, -.22, 1.0), .75, -62, 10), ((-.425, -1.22, .97), .62, -90, 0), ((-.425, -.68, 1.02), .8, -80, 14)], 1000, 760, 64)
    else: hd.render('katana.png', O, [(c, 4.4, -90, 0), ((-.425, -.40, 1.0), 2.6, -40, 25)], 1500, 640, 48)
