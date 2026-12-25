"""numbers: size, foot slip of Move, contact of the feet and the hammer per frame"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proxy import *; import numpy as np
o = proxy(); r = anim.animate(o); g = {x.index: x.name for x in o.vertex_groups}
own = np.array([g[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in o.data.vertices])
def co(n, f):
    ac.use(r, n, f); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', c); e.to_mesh_clear(); return (c.reshape(-1, 3)@np.array(o.matrix_world)[:3, :3].T)
c = co('Idle', 0); h = np.isin(own, ['Hammer', 'Blade_R', 'Blade_L']); print('X SIZE idle', np.ptp(c[~h], 0).round(3), 'top', c[~h].max(0).round(3)); b = np.array([v.co for v in o.data.vertices]); print('X SIZE bind', b[~h].min(0).round(3), b[~h].max(0).round(3)); hd_ = own == 'Head'; print('head top', b[hd_].max(0).round(3), 'pauldron', b[own == 'Pauldron_L'].max(0).round(3))
for s in 'LR':
    k = np.isin(own, ['Toe_'+s]); L = []
    for f in range(25): x = co('Move', f)[k]; L.append((x[:, 1].mean(), x[:, 2].min()))
    print('MOVE', s, [f'{y:.3f}/{z:.3f}' for y, z in L]); print('  speed m/s', [round((L[i+1][0]-L[i][0])*30, 2) for i in range(24) if L[i][1] < .03 and L[i+1][1] < .03])
for n, N, _, lp in anim.CLIPS:
    a = [co(n, f) for f in range(N+1)]; print(n, 'hammer low', [round(float(x[h][:, 2].min()), 2) for x in a][:(60 if N < 60 else 1)], 'loop', round(float(np.abs(a[0]-a[-1]).max()), 4) if lp else '', 'start-idle', round(float(np.abs(a[0]-c).max()), 3), 'end-idle', round(float(np.abs(a[-1]-c).max()), 3)); d = [float(np.linalg.norm(a[i+1]-a[i], axis=1).max()) for i in range(N)]; 
    for i in sorted(range(N), key=lambda i: -d[i])[:3]:
        q = np.linalg.norm(a[i+1]-a[i], axis=1); w = {}; [w.__setitem__(b_, round(float(q[own == b_].max()), 2)) for b_ in set(own)]; print('   step', i, sorted(w.items(), key=lambda z: -z[1])[:7])
    print('   lowest', int(np.argmin([x[:, 2].min() for x in a])), round(min(float(x[:, 2].min()) for x in a), 3))
