"""The long blade in the right fist: curved, single edged, hair-thin burning edge (bone Blade_R); wrapped two-handed hilt, machined guard and collar (bone Hilt_R).
d = metres from the fist towards the tip (world -Y in bind pose), edge down.   bl.sh parts/katana.py preview"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from hd import HANDT
H0 = V((-HANDT[0], HANDT[1], HANDT[2])); I = np.interp; TIP = 1.50; BASE = .098; sori = lambda d: .050*np.clip(np.asarray(d, float)-.09, 0, None)**2
at = lambda x, d, z: np.stack(np.broadcast_arrays(H0[0]+x, H0[1]-np.asarray(d, float), H0[2]+np.asarray(z, float)+sori(d)), -1)
def _edge(N, co):
    """polished edge field with a cloudy temper line; the last millimetres burn. v of the UV = 0 at the temper line, 1 on the edge"""
    r = hd._metal(N, co, 'aab0b8', 'ffffff', .24, .5, .4, ('6a6660', .06), 0.); u, v = hd._uv(N, 1., 1.); r['color'] = N.mix(.55, r['color'], (.42, .44, .48)); v = u; q = N.ramp(v, .30, .97); q2 = N.mul(q, q); hot = N.ramp(v, .80, .98)
    r['emis'] = N.mix(hot, EMI, (1., .075, .16)); r['power'] = N.add(N.mul(N.mul(q2, q2), .55), N.mul(hot, 2.1)); r['height'] = 0.; return r
hd.RECIPE['oni_edge'] = _edge
hd.RECIPE['oni_blade'] = lambda N, co: hd._metal(N, co, '5a5e66', 'c8ced6', .27, .7, .9, ('1c1613', .20), .16)
hd.RECIPE['oni_glowline'] = _gleam(2.2)
def blade():
    b = hd.Buf(); d = np.concatenate([np.linspace(BASE, 1.40, 150), np.linspace(1.40, TIP, 46)[1:]]); w = I(d, [BASE, .3, 1.40], [.0520, .0490, .0400]); th = I(d, [BASE, 1.40, TIP], [.0046, .0034, .0012]); k = np.clip((d-1.40)/(TIP-1.40), 0, 1)
    top = w*.42*(1-.0*k)-.004*k; bot = -w*.58*(1-k**2.2)+(w*.42-.0046)*k**2.2; mid = bot+(top-bot)*.70; ham = bot+(mid-bot)*(.42+.05*np.sin(d*46)+.035*np.sin(d*117+1)+.02*np.sin(d*233))
    ridge = np.stack([at(0*d, d, top+.0010*(1-k)), at(th*.75, d, top-.0004), at(th*.94, d, top*.86+mid*.14), at(th*.70, d, top*.80+mid*.20), at(th*.66, d, top*.40+mid*.60), at(th*1.0, d, top*.24+mid*.76), at(th, d, mid)])       # spine, groove, ridge line
    L = np.concatenate([[0], np.cumsum(np.diff(d))]); f = lambda s: (s, 1, 1)
    for s in (1, -1):
        mir = lambda G: np.stack([(G[..., 0]-H0[0])*s+H0[0], G[..., 1], G[..., 2]], -1); b.grid(mir(ridge), 'oni_blade', flip=s > 0); xh = th*np.clip((ham-bot)/np.maximum(mid-bot, 1e-4), 0, 1)
        v = np.linspace(0, 1, 5)[:, None]; b.grid(mir(at((th*(1-v)+xh*v), d[None], mid*(1-v)+ham*v)), 'oni_blade', flip=s > 0); v = np.linspace(0, 1, 9)[:, None]; b.grid(mir(at(xh*(1-v)**1.08+.00010, d[None], ham*(1-v)+bot*v)), 'oni_edge', np.stack(np.broadcast_arrays(v, d[None]), -1), flip=s > 0)
    q = b.make('katana_blade', 'Blade_R', 28); import bmesh; bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00028); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free()      # both halves become one closed blade
    o = [q]; b = hd.Buf()                                                                     # segmented light deep in the groove near the guard
    for i in range(9):
        q = np.linspace(.150+i*.030, .172+i*.030, 6); t2 = I(q, [BASE, 1.40], [.0046, .0034]); w2 = I(q, [BASE, .3, 1.40], [.0520, .0490, .0400]); z = w2*.42*.60+w2*.42*.30*.40
        for s in (1, -1): hd._sweep(b, at(s*t2*.70, q, z), [(-.0013, -.0004), (-.0013, .0003), (.0013, .0003), (.0013, -.0004)][::-1], 'oni_glowline', np.tile((s, 0, 0.), (6, 1)))
    o.append(b.make('katana_blade_light', 'Blade_R', 40)); b = hd.Buf(); M = lambda d_: hd.frame(tuple(at(0., d_, 0.)), (0, -1, 0), (1, 0, 0)); el = lambda rx, rz, z: np.stack([rx*np.sign(np.cos(A))*np.abs(np.cos(A))**.8, rz*np.sign(np.sin(A))*np.abs(np.sin(A))**.8, 0*A+z], -1); A = np.linspace(0, 2*pi, 48, endpoint=False)
    G = np.stack([el(x, y, z) for x, y, z in ((.004, .020, .0), (.0092, .0300, .0), (.0100, .0310, .0010), (.0100, .0310, .0180), (.0090, .0300, .0190), (.0090, .0300, .0230), (.0100, .0310, .0240), (.0092, .0295, .0400), (.0066, .0270, .0440), (.0040, .0235, .0440))]); b.grid(hd._xf(M(.075), G.reshape(-1, 3)).reshape(G.shape), 'silver', loop_u=True); G = np.stack([el(.0093, .0303, z) for z in (.0192, .0228)]); b.grid(hd._xf(M(.075), G.reshape(-1, 3)).reshape(G.shape), 'oni_glowline', loop_u=True); o.append(b.make('katana_collar', 'Hilt_R', 40)); return o
def hilt():
    L = []; b = hd.Buf(); up = lambda n: np.tile((0, 0, 1.), (n, 1)); d = np.linspace(.064, -.300, 130); P = at(0*d, d, 0); s = np.linspace(0, 1, 130); k = 1-.07*np.sin(pi*s); rx, rz = .0128, .0163; a = np.linspace(0, 2*pi, 28, endpoint=False); hd._sweep(b, P, [(rx*cos(t), rz*sin(t)) for t in a], 'bone', up(130), k); L.append(b.make('katana_core', 'Hilt_R', 60)); b = hd.Buf(); T_, S, N = hd._frames(P, up(130))
    turns = 6.5                                                 # crossed silk wrapping: the crossings lie on both flats
    for sg in (1, -1):
        for ph in (0, pi): t = ph+sg*2*pi*s*turns; c = np.cos(t); e = (S*(c*rx)[:, None]+N*(np.sin(t)*rz)[:, None])*k[:, None]; n = _nrm(S*(c/rx)[:, None]+N*(np.sin(t)/rz)[:, None]); lift = .0004+.0012*(.5+.5*sg*np.cos(2*t*sg+(0 if ph == 0 else 0))); ribbon(b, P+e+n*lift[:, None], n, .0118, .0019, 'cord')
    L.append(b.make('katana_wrap', 'Hilt_R', 45)); b = hd.Buf()
    for x in (1, -1):                                            # small silver ornament under the silk: a machined bar
        for dd in (-.055, -.185): hd._block(b, hd.frame(tuple(at(x*.0120, dd, 0)), (x, 0, 0), (0, -1, 0)), (.040, .0075, .0050), 'silver', .0016, (.8, .6))
    A = np.linspace(0, 2*pi, 96, endpoint=False); M = hd.frame(tuple(at(0., .069, 0.)), (0, -1, 0), (1, 0, 0)); out = lambda f, z: np.stack([.0410*f*(1+.055*np.cos(4*A)-.02*np.cos(8*A))*np.cos(A), .0450*f*(1+.055*np.cos(4*A)-.02*np.cos(8*A))*np.sin(A), 0*A+z], -1)
    pr = [(.30, -.0030), (.62, -.0030), (.66, -.0022), (.84, -.0022), (.87, -.0038), (.97, -.0038), (1.0, -.0028), (1.0, .0028), (.97, .0038), (.87, .0038), (.84, .0022), (.66, .0022), (.62, .0030), (.30, .0030)]; G = np.stack([out(f, z) for f, z in pr]); m = np.zeros((len(pr)-1, 96), int); m[[2, 10]] = 1; ix = np.arange(len(pr)*96).reshape(-1, 96); ix = np.concatenate([ix, ix[:, :1]], 1); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); b.add(hd._xf(M, G.reshape(-1, 3)), f, (m.ravel(), ['silver', 'dark']))
    for t in np.linspace(0, 2*pi, 16, endpoint=False):
        for z in (-1, 1): r = .75*.0430; hd._block(b, M@T((r*cos(t), r*1.06*sin(t), z*.0026))@R(t, 4, 'Z'), (.0088, .0030, .0016), 'silver', .0005)
    el = lambda rx, rz, z: np.stack([rx*np.cos(A), rz*np.sin(A), 0*A+z], -1)
    for dd, rr in ((.0600, ((1.02, -.012), (1.18, -.011), (1.22, -.008), (1.22, .002), (1.12, .0045), (.8, .0045))), (-.300, ((.6, -.030), (.95, -.029), (1.12, -.024), (1.20, -.014), (1.20, .008), (1.12, .012), (1.0, .012)))): G = np.stack([el(rx*q, rz*q, z) for q, z in rr]+([el(.0001, .0001, .0045)] if dd > 0 else [])); G = G if dd > 0 else np.concatenate([el(.0001, .0001, -.030)[None], G]); b.grid(hd._xf(hd.frame(tuple(at(0., dd, 0.)), (0, -1, 0), (1, 0, 0)), G.reshape(-1, 3)).reshape(G.shape), 'silver', loop_u=True)
    L.append(b.make('katana_fittings', 'Hilt_R', 35)); return L
def build(): hd.part('katana'); return blade()+hilt()
if __name__ == '__main__' and 'preview' in sys.argv:
    hd.reset(); O = build(); hd.stats(O); c = (-.425, -.70, 1.03); hd.render('katana.png', O, [(c, 3.0, -90, 5), ((-.425, -.12, 1.0), .9, -70, 12), ((-.425, -1.42, 1.07), .7, -80, 5)], 800, 560, 48)
