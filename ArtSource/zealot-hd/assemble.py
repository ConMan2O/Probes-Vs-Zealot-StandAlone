"""assemble.py: collects every part of the HD knight, rigs it with the game's bones, poses it, looks for plates that cut each other, renders the hero shots.

    python assemble.py                       build what changed, collision report, the views (test quality)
    python assemble.py --final               the same at full size and samples, one Blender run per view
    python assemble.py --status              which parts exist, which are cached, which failed (no Blender)
Options
    --parts a,b,c      only these modules (default: every known part that exists; the undersuit always comes along unless --parts names a list)
    --also demo_breast extra modules
    --without a,b      leave modules out of the picture
    --views hero,front,portrait,bust,macro,back,rts,none     which pictures (hero = low three quarter, front = like ref.webp)
    --view "x,y,z,distance,azimuth,elevation,lens[,W,H]"     own camera (azimuth 0 front, 90 its left, 180 back); may be given several times
    --pose hero|idle|stalk|bind[@frame]                      pose for the pictures (views have their own default: hero; rts: idle)
    Every view may carry knobs after semicolons: --views "hero;key=.8;haze=.5,bust;az=-35;d=2.8"  (factors on the light: key fill cape hands rim top back env haze
                       smoke red slot, wet floor; rollr rolll = degrees the swords are turned round the blade (hero, idle, stalk); exposure bloom vignette grain; the camera: d az el lens f; capeside capeback; out=name). One run draws them all.
    --light hall|studio                  hall = the hero set, studio = the neutral light of hd.py
    --scale .5  --samples 64             picture size (1 = full) and samples; --final sets 1 and 384
    --nocheck / --checkonly              skip the collision report / only the report
    --poses bind,hero,idle               poses for the collision report
    --jobs 3           build that many parts at once (default 1; bl.sh allows 3 Blenders on this PC)
    --frozen           take the last cached version of every part, even when its file has changed since
    --crown .88        height factor of the helm above the brim (1 = as modelled)
    --rebuild          ignore the cache          --name x   prefix of the output files          --save   also write the posed, lit scene of the first picture as out/asm/scene_<pose>.blend
Output: out/asm/<view>.png, out/asm/collisions.txt (+ .json), out/asm/logs/<part>.log, out/asm/cache/<part>_<hash>.blend
A part that fails to build is replaced by its last good version if there is one, otherwise left out. It never stops the rest.
Environment: HD_BL = path of bl.sh (default ../tools/bl.sh), NF_PROJECT = the game project (default: found from here or on the desktop).
"""
import os, sys, re, json, hashlib, subprocess, time, glob
sys.dont_write_bytecode = True                                 # the game project is read only for us
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); ASM = HERE+'/out/asm'; CACHE = ASM+'/cache'; LOGS = ASM+'/logs'
PARTS = ['undersuit', 'breastplate', 'backplate', 'helm', 'pauldron_r', 'shoulder_l', 'arms', 'gauntlets', 'waist', 'legs_upper', 'legs_lower', 'cloth', 'swords', 'tech']
VIEW = dict(  # target, distance, azimuth, elevation, lens, size, pose, f-stop, focus point
    hero=dict(at=(.07, 0, 1.06), d=6.1, az=-14, el=-6, lens=78, size=(1600, 2000), pose='hero', f=2.0),
    front=dict(at=(-.005, 0, 1.05), d=6.15, az=0, el=-3, lens=78, size=(1600, 2000), pose='hero', f=2.0),
    portrait=dict(at=(.03, -.04, 1.63), d=3.55, az=-20, el=-4, lens=92, size=(1600, 2000), pose='hero', f=2.0, knobs=dict(red=.8, smoke=1.2, rim=.8)),
    bust=dict(at=(.02, -.05, 1.71), d=3.3, az=-24, el=1, lens=110, size=(1600, 2000), pose='hero', f=2.2, knobs=dict(red=1.5, smoke=1.25)),
    back=dict(at=(.12, 0, 1.06), d=7.6, az=147, el=5, lens=100, size=(1600, 2000), pose='hero', f=2.2, knobs=dict(key=.7, rim=.75)),
    macro=dict(at=(.005, -.10, 1.825), d=2.1, az=-27, el=3, lens=135, size=(1600, 1600), pose='hero', f=5.6, knobs=dict(smoke=1.2, red=.7, fill=1.5)),
    rts=dict(at=(.02, -.22, .92), d=27, az=0, el=53, lens=330, size=(1600, 1200), pose='idle', f=22, knobs=dict(env=.8, rim=1.4, key=1.3, back=.2, exposure=.55, wet=.30)))
LIGHT = dict(key=1., hands=1., cape=1., fill=1., rim=1., top=1., back=1., env=1., haze=1., smoke=1., red=1., slot=1., wet=1., rollr=-40., rolll=-40., exposure=.15, bloom=.055, vignette=.42, grain=.010, capeside=1., capeback=1.)   # knobs of a picture
def project():
    p = os.environ.get('NF_PROJECT'); c = [p] if p else []; d = HERE
    while os.path.dirname(d) != d: c.append(d); d = os.path.dirname(d)
    c.append(os.path.expanduser('~').replace('\\', '/')+'/Desktop/PvZStandAlone')
    for q in c:
        if os.path.exists(q+'/ArtSource/art-units/knight.py'): return q
    raise SystemExit('game project not found, set NF_PROJECT')
def digest(p, seen=None):
    """hash of a module, of the other modules in parts/ it imports, and of the geometry half of hd.py"""
    seen = seen if seen is not None else set(); top = not seen; seen.add(p); f = f'{HERE}/parts/{p}.py'; src = open(f, 'rb').read(); h = src
    for line in re.findall(r'^[ \t]*(?:from|import)[ \t]+([^\n#;]+)', src.decode('utf8', 'replace'), re.M):
        for w in re.findall(r'\w+', line):
            if w not in seen and w != 'undersuit' and os.path.exists(f'{HERE}/parts/{w}.py'): h += digest(w, seen)
    if top: h += open(HERE+'/hd.py', 'rb').read().split(b'# ------------------------------------------------------------------ materials')[0]
    return hashlib.md5(h).hexdigest()[:10].encode() if top else h

# ================================================================== driver (plain python)
def bl(args, log, lines=4000):
    sh = os.environ.get('HD_BL') or HERE+'/../tools/bl.sh'; env = dict(os.environ, BL_LINES=str(lines), PYTHONDONTWRITEBYTECODE='1'); bash = next((b for b in (r'C:\Program Files\Git\bin\bash.exe', r'C:\Program Files\Git\usr\bin\bash.exe') if os.path.exists(b)), 'bash')
    r = subprocess.run([bash, sh, HERE+'/assemble.py', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env); t = r.stdout.decode('utf8', 'replace'); open(log, 'w', encoding='utf8').write(t); return t
def opt(a, k, d=None, many=False):
    v = [a[i+1] for i, x in enumerate(a[:-1]) if x == k]; return v if many else v[-1] if v else d
def main(a):
    if '--help' in a or '-h' in a: print(__doc__); return
    for d in (CACHE, LOGS): os.makedirs(d, exist_ok=True)
    names = opt(a, '--parts'); names = names.split(',') if names else list(PARTS); names += [x for x in (opt(a, '--also') or '').split(',') if x and x not in names]; no = (opt(a, '--without') or '').split(','); use = {}; missing = []
    def one(p):
        try: h = digest(p).decode()
        except Exception as e: print(f'{p}: cannot read ({e})'); return
        f = f'{CACHE}/{p}_{h}.blend'; old = [q for q in sorted(glob.glob(f'{CACHE}/{p}_??????????.blend'), key=os.path.getmtime) if q.replace(chr(92), '/') != f]; bad = f'{CACHE}/{p}_{h}.failed'
        if '--status' in a: print(f'{p:12}', 'cached' if os.path.exists(f) else 'FAILED, see log' if os.path.exists(bad) else 'to build', '' if os.path.exists(f) or not old else '(older version there)'); return
        if '--rebuild' in a and os.path.exists(f): os.remove(f)
        if not os.path.exists(f) and '--frozen' in a and old: f = old[-1]
        if not os.path.exists(f):
            t = time.time(); log = f'{LOGS}/{p}.log'; tmp = f'{CACHE}/{p}_{h}.{os.getpid()}.tmp.blend'; out = bl(['_build', p, tmp], log)
            if os.path.exists(tmp) and '_BUILD_OK_' in out:
                os.replace(tmp, f); [os.remove(q) for q in old[:-1]]
                if os.path.exists(bad): os.remove(bad)
                print('\n    '.join([f'{p}: ok, {time.time()-t:.0f} s']+[l for l in out.splitlines() if l.startswith(('PART', 'NOTE'))][:8]), flush=True)
            else:
                open(bad, 'w').close(); err = [l for l in out.splitlines() if 'Error' in l]; print(f'{p}: FAILED ({err[-1] if err else "no result"}), log {log}'+('; using the last good version' if old else '; left out'), flush=True); f = old[-1] if old else None
        if f: use[p] = f
    todo = [p for p in names if p not in no and (os.path.exists(f'{HERE}/parts/{p}.py') or missing.append(p))]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(1 if '--status' in a else int(opt(a, '--jobs') or 1)) as ex: list(ex.map(one, todo))
    use = {p: use[p] for p in names if p in use}
    if missing: print('not there yet:', ' '.join(missing))
    if '--status' in a or not use: return
    fin = '--final' in a; views = [v for v in (opt(a, '--views') or ('none' if opt(a, '--view') else 'hero,front,portrait,back,rts,macro')).split(',') if v != 'none'] if '--checkonly' not in a else []; own = opt(a, '--view', many=True) if '--checkonly' not in a else []
    job = dict(use=use, poses=(opt(a, '--poses') or 'bind,hero,idle').split(','), pose=opt(a, '--pose'), light=opt(a, '--light') or 'hall', scale=float(opt(a, '--scale') or (1 if fin else .5)), samples=int(opt(a, '--samples') or (384 if fin else 64)), name=opt(a, '--name') or '', save='--save' in a, crown=float(opt(a, '--crown') or CROWN))
    todo = ([] if '--nocheck' in a else [dict(job, check=True, views=[])])+([dict(job, check=False, views=[v], save=job['save'] and i == 0) for i, v in enumerate(views+own)] if fin else [dict(job, check=False, views=views+own)] if views+own else [])
    for i, j in enumerate(todo):
        q = f'{ASM}/job_{os.getpid()}_{i}.json'; json.dump(j, open(q, 'w')); t = time.time(); what = 'collision report' if j['check'] else 'pictures '+' '.join(j['views']); print(what, '...', flush=True)
        out = bl(['_stage', q], f'{LOGS}/{"check" if j["check"] else "render_"+(re.sub(r"[^a-z].*", "", j["views"][0]) or "own")}.log'); os.remove(q); L = out.splitlines(); [print('  ', l) for l in L if l.startswith(('PNG', 'NOTE', 'HIT', 'SAVED', 'Traceback')) or 'Error' in l]; print(f'   {time.time()-t:.0f} s')

# ================================================================== inside Blender
def imp(p):
    import importlib
    [sys.path.insert(0, d) for d in (HERE, HERE+'/parts') if d not in sys.path]; return importlib.import_module(p)
def skeleton():
    """(ac, knight, bones) of the game; cape and skirt chains included"""
    r = project()+'/ArtSource/'; sys.path[:0] = [r+'art-common', r+'art-units']; mine = sys.modules.pop('arms', None); import ac, knight, knight_geo     # both folders have an arms.py
    if mine: sys.modules['arms'] = mine
    return ac, knight, {**knight.BONES, **knight_geo.cloth_bones()}
def do_build(p, out):
    import bpy, numpy as np, time; hd = imp('hd'); hd.reset(); t = time.time(); m = imp(p); objs = m.cached() if hasattr(m, 'cached') else m.build(); objs = [o for o in dict.fromkeys(objs) if o and o.type == 'MESH']; _, _, B = skeleton(); B = set(B)|{b[:-2]+'_R' for b in B if b.endswith('_L')}; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); n = 0
    for o in objs:
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; print('NOTE', o.name, 'had modifiers, applied')
        if np.abs(np.array(o.matrix_world)-np.eye(4)).max() > 1e-5: o.data.transform(o.matrix_world); print('NOTE', o.name, 'had a transform, applied to the mesh')
        o.parent = None; o.matrix_world = hd.Matrix(); b = o.get('bone'); soft = o.get('bones') == 'weights'
        if soft: bad = [g.name for g in o.vertex_groups if g.name not in B]; print('NOTE', o.name, 'weights on unknown bones', bad) if bad else None
        elif b not in B: print('NOTE', o.name, 'bone', b, 'does not exist, put on Chest'); o['bone'] = 'Chest'
        if not len(o.data.vertices): print('NOTE', o.name, 'is empty'); continue
        c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); n += len(o.data.polygons)
        if not np.isfinite(c).all(): print('NOTE', o.name, 'has broken coordinates (nan)')
    objs = [o for o in objs if len(o.data.vertices)]; hd.save_objs(out, objs); print('PART', p, len(objs), 'objects', n, 'faces', round(time.time()-t, 1), 's', sorted({bone_of(o) for o in objs})); print('_BUILD_OK_')
REBONE = {r'waist_module(_lid.*|_light.*|_b|_latch.*)?(_m)?$': 'Tasset_R', r'waist_(pouch(_flap|_strap).*|pouch|hang.*)$': 'Tasset_L'}    # belt hardware that lies on a tasset swings with it instead of cutting it
WEAR = .0012; DARK = .034; KEEP = .09                          # metal of the assembled knight: wear depth (m), linear brightness where darkening starts, how much of the rest stays
def blacken(hd):
    """the same metals as hd._metal, but blackened steel: short wear radius (thin lames stay dark), darker base, calmer clouds; bright only on edges. Every recipe that calls hd._metal (helm, swords, *_thin) follows"""
    def metal(N, co, c, bright, r0, wear=1., soot=1., tint=('2a1d14', .22), hammer=1., brush=0.):
        lin = np.array(hd._lin(c)); l = float(lin@(.2126, .7152, .0722)); lin = tuple(lin*((DARK+(l-DARK)*KEEP)/l if l > DARK else 1.)); hi = tuple(np.array(hd._lin(bright))*.62)
        big = N.noise(co, 7., 6, .60); mid = N.noise(co, 30, 8, .70); fine = N.noise(co, 170, 4, .6); grain = N.noise(co, 900, 2, .5); sc = hd._scratches(N, co); pat = N.noise(co, 95, 8, .74)
        conv = N.sub(1., N.ao(WEAR, True)); cav = N.sub(1., N.ao(.030)); tight = N.sub(1., N.ao(.007)); k = N.add(.66, N.add(N.mul(N.ramp(big, .30, .70), .16), N.add(N.mul(N.ramp(mid, .40, .60), .16), N.mul(N.ramp(pat, .42, .60), .22))))
        base = N.vm('SCALE', lin, scale=k); base = N.mix(N.mul(N.ramp(N.noise(co, 9., 7, .7), .50, .68), tint[1]*.7), base, hd._lin(tint[0])); base = N.mix(N.mul(N.ramp(N.add(N.mul(big, .4), N.mul(mid, .6)), .55, .70), .10*wear), base, hi)
        edge = N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .34)), .22, .50); edge = N.mul(edge, N.ramp(fine, .30, .62, .40, 1.)); base = N.mix(N.mul(edge, .80*wear), base, hi); base = N.mix(N.mul(sc, .22*wear), base, hi)
        so = N.mul(N.m('MAXIMUM', N.ramp(N.add(cav, N.mul(N.sub(mid, .5), .5)), .22, .85), N.ramp(tight, .25, .8)), soot); base = N.mix(N.mul(so, .80), base, (.005, .0048, .0045))
        ro = N.add(r0-.05, N.add(N.mul(N.sub(big, .5), .22), N.mul(N.sub(mid, .5), .36))); ro = N.add(ro, N.mul(N.sub(pat, .5), .34)); ro = N.f(edge, ro, r0*.80); ro = N.f(so, ro, .70); ro = N.m('MINIMUM', N.m('MAXIMUM', N.add(ro, N.mul(N.sub(fine, .5), .16)), .16), .9)
        h = N.add(N.mul(N.sub(mid, .5), .50*hammer), N.add(N.mul(N.sub(fine, .5), .12), N.add(N.mul(sc, -.05), N.mul(N.sub(grain, .5), .03)))); h = N.add(h, N.mul(N.ramp(N.noise(co, 75, 2), .66, .74), -.08*hammer))
        return dict(color=base, metal=N.f(N.mul(so, .8), 1., .20), rough=ro, height=h, dist=.0010)
    import numpy as np; hd._metal = metal
CROWN = .88                                                    # height of the helm above the brim, 1 = as modelled (--crown)
FOOT = .26                                                     # the sabatons lie flat under the lights: their steel is this much darker
def lights(hd, K):
    """small lights: deep red, no pink. The core gem: a hot centre that dies out to dark red at the rim. Darker steel for the feet"""
    hd.RECIPE['glow'] = lambda N, co: dict(color=(.05, .001, .001), metal=0., rough=.35, emis=(1., .0045, .0020), power=hd.GLOW, height=0., dist=.0001)
    def core(N, co):
        q = N.mul(N.vm('LENGTH', N.vm('SUBTRACT', co, tuple(K.gem))), 1/.0098); hot = N.ramp(q, .52, .05); mid = N.ramp(q, 1.05, .30); n = N.noise(co, 420, 3, .6)
        return dict(color=(.05, .001, .001), metal=0., rough=.2, emis=N.mix(hot, (1., .0040, .0018), (1., .20, .055)), power=N.mul(N.add(.35, N.add(N.mul(mid, 1.5), N.mul(hot, 9.))), N.ramp(n, .25, .75, .7, 1.2)), height=0., dist=.0001)
    hd.RECIPE['core_gem'] = core
    for n in ('steel', 'steel2', 'bronze', 'mech', 'steel_thin', 'steel2_thin', 'bronze_thin'):
        if n in hd.RECIPE:
            def foot(N, co, g=hd.RECIPE[n]): d = dict(g(N, co)); d['color'] = N.vm('SCALE', d['color'], scale=FOOT); d['rough'] = N.m('MINIMUM', N.add(d['rough'], .06), .9); return d
            hd.RECIPE['foot_'+n] = foot
def dim_cloth(hd):
    """cloth and leather one step darker too, so that the steel leads (after the modules have registered their recipes)"""
    red = (.30, .42, .40); coal = (.34, .29, .25)
    for n, f in (('cloth', coal), ('cape_cloth', coal), ('cape_fray', coal), ('lining', red), ('cape_lining', red), ('leather', .50)):
        if n in hd.RECIPE:
            def dim(N, co, g=hd.RECIPE[n], f=f): d = dict(g(N, co)); d['color'] = N.vm('MULTIPLY', d['color'], f if isinstance(f, tuple) else (f,)*3); d['spec'] = .10 if isinstance(f, tuple) else .4; return d     # little sheen: on so dark a cloth the reflection would be all one sees
            hd.RECIPE[n] = dim
class Knight:
    """every part on one armature. .objs, .arm, .pose(name)"""
    def __init__(s, use):
        import bpy; hd = s.hd = imp('hd'); hd.reset(); hd.GLOW = 1.5; blacken(hd); own = {}
        for p in use:                                          # modules register their own recipes
            try: own[p] = imp(p)
            except Exception as e: print('NOTE', p, 'module does not import, its own materials may be missing:', e)
        dim_cloth(hd); lights(hd, s); s.gem = (0, -.18, 1.62)
        s.ac, s.kn, B = skeleton(); s.objs = []; s.bpy = bpy
        d = bpy.data.objects.new('HD', bpy.data.meshes.new('HD')); bpy.context.scene.collection.objects.link(d); s.arm = s.ac.rig(d, B, 'Knight'); bpy.data.objects.remove(d); s.arm.hide_render = True
        for p, f in use.items():
            hd.part(p)
            with bpy.data.libraries.load(f) as (a, b): b.objects = list(a.objects)
            old = set(); L = [o for o in b.objects if o and o.type == 'MESH']; import numpy as np
            for o in L:
                if o.name == 'breastplate_core_gem': s.gem = [float(x) for x in np.array([v.co for v in o.data.vertices]).mean(0)]
                if p == 'helm' and CROWN != 1:                 # crown a little lower, brim and face stay
                    v = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', v); z = v[2::3]; z[:] = np.where(z > 1.948, 1.948+(z-1.948)*CROWN, z); o.data.vertices.foreach_set('co', v); o.data.update()
            for o in L:
                hd._link(o); o['part'] = p
                for i, m in enumerate(o.data.materials):
                    if not m: continue
                    k = 'core_gem' if o.name == 'breastplate_core_gem' else m.get('hd') or m.name.split('.')[0]
                    if o.get('bone', '')[:4] in ('Foot', 'Toe_') and p == 'legs_lower' and 'foot_'+k in hd.RECIPE: k = 'foot_'+k
                    if k in hd.RECIPE: old.add(m); o.data.materials[i] = hd.mat(k)
            [bpy.data.materials.remove(m) for m in old if m not in hd._mats.values()]; L = own['gauntlets'].hide_hand(L) if p == 'undersuit' and hasattr(own.get('gauntlets'), 'hide_hand') else L; 
            if p == 'undersuit':                               # the bare sole would come through the sabatons
                import bmesh
                for o in L:
                    if o.name.startswith('undersuit_skin') and 'legs_lower' in use: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .02], context='VERTS'); bm.to_mesh(o.data); bm.free()
            s.objs += L; print('loaded', p, len(L))
        for o in s.objs:
            for k, b in REBONE.items():
                if o['part'] == 'waist' and re.match(k, o.name): o['bone'] = b
            g = [x.name for x in o.vertex_groups]; h = len(g)//2; sw = lambda n: n[:-2]+{'_L': '_R', '_R': '_L'}.get(n[-2:], n[-2:])
            if h and len(g) == 2*h and g[h:] == [sw(n) for n in g[:h]] and g[:h] != g[h:] and '_m' in o.name:     # hd.mirror: the copied mesh brings the group names of the first side along, so the weights still point there
                for n in g[h:]: o.vertex_groups.remove(o.vertex_groups[n])
                T = [sw(n) for n in g[:h]]
                for i, n in enumerate(T): o.vertex_groups[i].name = f'tmp{i}'
                for i, n in enumerate(T): o.vertex_groups[i].name = n
                print('NOTE', o.name, 'mirrored weights put on the right side')
            if o.get('bones') != 'weights' and len(o.vertex_groups) > 1 and all(g.name in s.arm.data.bones for g in o.vertex_groups): o['bones'] = 'weights'; print('NOTE', o.name, 'is soft (weights without the mark, mirrored)')
            if o.get('bones') == 'weights': o.parent = s.arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = s.arm
            else: s.hang(o, o['bone'])
        bpy.context.view_layer.update(); s.rods = []; N = {o.name: o for o in s.objs}
        for o in s.objs:                                       # hydraulic pairs of hd.piston: cylinder X on one bone, rod X_rod on the other
            c = N.get(o.name.replace('_rod', ''))
            if '_rod' not in o.name or not c or c == o or 'weights' in (o.get('bones'), c.get('bones')): continue
            import numpy as np; q = []
            for e in (c, o): v = np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co', v); q.append(v.reshape(-1, 3))
            d = np.linalg.svd(q[0]-q[0].mean(0), full_matrices=False)[2][0]; d = d*np.sign((q[1].mean(0)-q[0].mean(0))@d); m = q[0].mean(0); a, b = m+d*(((q[0]-m)@d).min()+.008), m+d*(((q[1]-m)@d).max()-.008); s.rods.append((c, o, hd.Vector(a), hd.Vector(b)))
        print('hydraulic pairs', len(s.rods))
    def aim(s):
        """cylinder and rod point at each other in every pose; a pair that is squeezed or stretched too far, or whose joint bends beyond 60 degrees, is taken away"""
        M = s.hd.Matrix; D = lambda b: s.arm.pose.bones[b].matrix@s.arm.data.bones[b].matrix_local.inverted()
        for c, o, a, b in s.rods:
            A, B = D(c['bone']), D(o['bone']); p, q = A@a, B@b; rest = A.to_3x3()@(b-a); now = q-p; R = rest.rotation_difference(now).to_matrix()@A.to_3x3(); bend = (A.to_quaternion().rotation_difference(B.to_quaternion())).angle; bend = min(bend, 6.28319-bend)
            if bend > 1.0472 or not .72 < now.length/rest.length < 1.22: c.matrix_world = o.matrix_world = M.Translation((0, 0, -50)); continue
            c.matrix_world = M.Translation(p)@R.to_4x4()@M.Translation(-a); o.matrix_world = M.Translation(q)@R.to_4x4()@M.Translation(-b)
    def hang(s, o, bone):
        """rigid parenting: in bind pose the object stays where it was modelled"""
        b = s.arm.data.bones[bone]; o.parent = s.arm; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_parent_inverse = (b.matrix_local@s.hd.Matrix.Translation((0, b.length, 0))).inverted()
    def pose(s, name):
        """hero, bind, or a clip of the game (idle, stalk, move ...) with @frame"""
        n, _, f = name.partition('@'); f = int(f or 0); P = s.ac.Pose(s.arm)
        if n == 'hero': hero(P, s.kn, getattr(s, 'knob', LIGHT))
        elif n != 'bind':
            fr, fn = next((c[1], c[2]) for c in s.kn.CLIPS if c[0].lower() == n); w = getattr(s, 'knob', LIGHT); org = s.kn.sword
            if n in ('idle', 'stalk'): s.kn.sword = lambda P, sd, wr, d, pole=(.6, .8, -.2), roll=0: org(P, sd, wr, d, pole, roll+w['roll'+sd.lower()])     # flat of the blade towards the game camera
            try: fn(P, f/fr, f)
            finally: s.kn.sword = org
        for b in P.b: pb = s.arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.location, pb.rotation_quaternion, pb.scale = P.basis(b)
        s.bpy.context.view_layer.update(); s.aim(); s.bpy.context.view_layer.update(); return P
def hero(P, k, w=LIGHT):
    """the walk of ref.webp: right foot planted towards the camera, left leg trailing, swords low and wide, cape thrown to its left"""
    k.torso(P, (-.030, -.05, -.060), (2.5, 3.5, 4), (11, -3, -4), (-2.2, 1.6, 1.5), (10, -1), 0)
    k.foot(P, 'R', (.120, -.38, 0), 0, 6, (.10, -1, 0)); k.foot(P, 'L', (.175, .32, 0), 30, 18, (.10, -1, 0))
    k.sword(P, 'R', (.525, -.03, 1.100), (.36, -.54, -.72), (.72, .68, -.1), w['rollr']); k.sword(P, 'L', (.485, -.09, 1.100), (.36, -.56, -.70), (.72, .68, -.1), w['rolll'])
    k.sym(P, 'Shoulder', 0, 1.5); k.sym(P, 'Pauldron', 0, -6); k.drape(P, 16, 5, 1.1, 0)
    for c, a, o in (('A', (24, 28, 32, 26), (-14, -34, -46, -56)), ('B', (18, 24, 30, 24), (-12, -27, -36, -46)), ('C', (15, 20, 26, 22), (-8, -18, -26, -34))):
        for j in range(4): P.aim(f'Cape{c}{j+1}', (a[j]*w['capeback']*.62, o[j]*w['capeside']*.84, 0))
    for c, a, o in (('A', (14, 24, 30), (-10, -18, -26)), ('B', (22, 30, 34), (-5, -10, -16)), ('C', (8, 12, 20), (6, 8, 2))):
        for j in range(3): P.aim(f'Skirt{c}{j+1}', (a[j], o[j], 0))

# ------------------------------------------------------------------ collisions
CELL = .020
def bone_of(o): return 'soft' if o.get('bones') == 'weights' else o['bone']
def geometry(K):
    """rest vertices, triangles, owner of every triangle"""
    import numpy as np; V, T, O, n = [], [], [], 0
    for i, o in enumerate(K.objs):
        me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', t); V.append(v.reshape(-1, 3)); T.append(t.reshape(-1, 3)+n); O.append(np.full(len(T[-1]), i, np.int32)); n += len(V[-1])
    return np.concatenate(V), np.concatenate(T), np.concatenate(O), np.cumsum([0]+[len(v) for v in V])
def posed(K, V, start):
    import numpy as np; dg = K.bpy.context.evaluated_depsgraph_get(); W = np.empty_like(V)
    for i, o in enumerate(K.objs):
        a, b = start[i], start[i+1]
        if o.get('bones') == 'weights':
            ev = o.evaluated_get(dg); me = ev.to_mesh(); c = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); ev.to_mesh_clear()
        else: c = V[a:b]
        m = np.array(o.evaluated_get(dg).matrix_world); W[a:b] = c@m[:3, :3].T+m[:3, 3]
    return W
def collide(K, geo, W):
    """-> {(object a, object b): (depth m, place in bind pose, number of places)}. Depth = how far one of the two must be pushed back to be free; the smaller side counts (at most about 25 mm)"""
    import numpy as np; from mathutils.bvhtree import BVHTree; V, T, O, _ = geo; Q = W[T]; key = lambda p: ((np.floor(p/CELL).astype(np.int64)+2048)*np.array([1 << 24, 1 << 12, 1])).sum(-1)
    ks = [key(Q[:, i]) for i in range(3)]+[key(Q.mean(1))]; tid = [np.arange(len(T))]*4; big = np.nonzero((Q.max(1)-Q.min(1)).max(1) > CELL)[0]
    for t in big:  # large faces: sampled
        m = min(60, int((Q[t].max(0)-Q[t].min(0)).max()/CELL*1.6)+2); i, j = np.meshgrid(np.arange(m+1), np.arange(m+1)); g = i+j <= m; u, v = i[g]/m, j[g]/m; q = np.unique(key(Q[t, 0]*(1-u-v)[:, None]+Q[t, 1]*u[:, None]+Q[t, 2]*v[:, None])); ks.append(q); tid.append(np.full(len(q), t))
    k = np.concatenate(ks); tid = np.concatenate(tid); del ks; o = O[tid].astype(np.int64); full = (o << 40)|k; s = np.argsort(full, kind='stable'); full, tid = full[s], tid[s]; u = np.unique(full); uo, uk = u >> 40, u & ((1 << 40)-1); s = np.argsort(uk, kind='stable'); uo, uk = uo[s], uk[s]
    cut = np.nonzero(np.diff(uk))[0]+1; part = [x['part'] for x in K.objs]; bone = [bone_of(x) for x in K.objs]; pairs = {}
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(uk)]):
        if b-a < 2: continue
        q = uo[a:b]
        for i in range(len(q)):
            for j in range(i+1, len(q)):
                x, y = int(q[i]), int(q[j])
                if part[x] != part[y] or bone[x] != bone[y]: pairs.setdefault((min(x, y), max(x, y)), []).append(int(uk[a]))
    def tris(ob, cells):
        c = (np.int64(ob) << 40)|np.asarray(cells, np.int64); a, b = np.searchsorted(full, c), np.searchsorted(full, c, 'right'); return np.unique(np.concatenate([tid[i:j] for i, j in zip(a, b)] or [np.empty(0, np.int64)]))
    def tree(t): vi, inv = np.unique(T[t], return_inverse=True); return BVHTree.FromPolygons(W[vi].tolist(), inv.reshape(-1, 3).tolist(), all_triangles=True), vi
    near = np.array([(i << 24)+(j << 12)+l for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1)]); R = {}
    for (x, y), cells in pairs.items():
        tx, ty = tris(x, cells), tris(y, cells)
        if not len(tx) or not len(ty): continue
        hit = tree(tx)[0].overlap(tree(ty)[0])
        if not hit: continue
        hit = np.array(hit); ha, hb = tx[hit[:, 0]], ty[hit[:, 1]]; c = Q[ha].mean(1); g = np.floor(c/.03).astype(int); _, inv, cnt = np.unique(g, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); best = (0., None)
        for q in np.argsort(-cnt)[:6]:
            sel = inv == q; at = c[sel].mean(0); zone = key(at[None])[0]+near; zx, zy = tris(x, zone), tris(y, zone); d = []
            if not len(zx) or not len(zy): continue
            for A, B, hB in ((zx, zy, hb[sel]), (zy, zx, ha[sel])):
                e = Q[hB]; n = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]); n = np.linalg.eigh(n.T@n)[1][:, -1]; tr, _ = tree(B); vi = np.unique(T[A]); p = W[vi]; r = np.linalg.norm(p-at, axis=1); p = p[r < .028]
                if len(p) > 1500: p = p[::len(p)//1500+1]
                h = [float((np.array(w)-np.array(f[0]))@n) for w in p.tolist() for f in (tr.find_nearest(w),) if f[0]]; d.append(min(max(h, default=0), -min(h, default=0)))
            d = max(0., min(d))
            if d >= best[0]: best = (d, V[T[ha[sel]]].mean((0, 1)))
        if best[1] is not None: R[x, y] = (float(best[0]), [round(float(v), 3) for v in best[1]], len(cnt))
    return R
def report(K, poses):
    t = time.time(); geo = geometry(K); allr = {}
    for p in poses: K.pose(p); r = collide(K, geo, posed(K, geo[0], geo[3])); allr[p] = r; print('checked', p, len(r), 'pairs', round(time.time()-t), 's')
    rows = []
    for x, y in {q for r in allr.values() for q in r}:
        a, b = K.objs[x], K.objs[y]; d = {p: round(allr[p][x, y][0]*1000, 1) if (x, y) in allr[p] else None for p in poses}; w = max(poses, key=lambda p: d[p] if d[p] is not None else -1); name = lambda o: f"{o.name} [{bone_of(o)}]"
        rows.append(dict(parts=sorted((a['part'], b['part'])), a=name(a), b=name(b), depth=d, worst=d[w], pose=w, at=allr[w][x, y][1]))
    rows.sort(key=lambda r: -r['worst']); json.dump(dict(poses=poses, rows=rows), open(ASM+'/collisions.json', 'w'), indent=1); f = open(ASM+'/collisions.txt', 'w'); say = lambda s: f.write(s+'\n'); fm = lambda v: '     -' if v is None else f'{v:6.1f}'; head = '  '.join(f'{p[:6]:>6}' for p in poses)
    say('COLLISIONS between parts, and inside a part between pieces on different bones. Depth in mm = how far one piece must be pushed back to be free (25 = 25 or more).\nPlace = x y z in BIND pose, so it can be found in the part file. "-" = no contact in that pose. Below 2 mm: only touching.\n')
    parts = {tuple(r['parts']) for r in rows}; order = sorted(parts, key=lambda q: -max(r['worst'] for r in rows if tuple(r['parts']) == q)); body = lambda q: 'undersuit' in q
    for title, sel in (('ARMOUR AGAINST ARMOUR', [q for q in order if not body(q)]), ('ARMOUR AGAINST THE UNDERSUIT (shows only if the suit comes out through a plate)', [q for q in order if body(q)])):
        say(f'==== {title}\n')
        for q in sel:
            L = [r for r in rows if tuple(r['parts']) == q and r['worst'] >= 1.]
            if not L: continue
            m = {p: max((r['depth'][p] or 0 for r in L), default=0) for p in poses}; say(f'{q[0]}  x  {q[1]}   worst: '+', '.join(f'{p} {v:.0f}' for p, v in m.items())); say(f'   {head}   place (bind)            pieces')
            if not body(q): print('HIT', f'{q[0]:>12} x {q[1]:<12}', ' '.join(f'{p} {v:4.0f} mm' for p, v in m.items()), '|', L[0]['a'], 'x', L[0]['b'], L[0]['at'])
            for r in L[:14]: say('   '+'  '.join(fm(r['depth'][p]) for p in poses)+f"   {str(r['at']):24}{r['a']}  x  {r['b']}")
            say(f'   ... {len(L)-14} more in the json\n' if len(L) > 14 else '')
    f.close(); print('NOTE report', ASM+'/collisions.txt', len(rows), 'pairs', round(time.time()-t), 's')

# ------------------------------------------------------------------ the hall: set and light of the hero shots
def hall(K, samples):
    """dark hall, wet floor, haze, cold rims, soft key. Everything hangs on one empty that turns with the camera, so each view gets the same light"""
    import bpy; from math import radians, pi; hd = K.hd; Vec = hd.Vector; hd.studio(samples); s = bpy.context.scene; c = s.cycles; rig = bpy.data.objects['HD_rig']
    for n in [o.name for o in s.objects if o.name.startswith('HD_') and o.name not in ('HD_rig',)]: bpy.data.objects.remove(bpy.data.objects[n])
    c.max_bounces = 7; c.glossy_bounces = 4; c.volume_bounces = 0; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3.; c.adaptive_threshold = .015
    def link(n, d, at=(0, 0, 0), parent=True):
        o = bpy.data.objects.new(n, d); s.collection.objects.link(o); o.location = at
        if parent: o.parent = rig
        return o
    def mesh(n, v, f, m, at=(0, 0, 0), parent=True): me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m); return link(n, me, at, parent)
    def material(n): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.clear(); N = hd.NT(m.node_tree); o = N.n('ShaderNodeOutputMaterial'); return m, N, o, m.node_tree.links
    # what the metal mirrors: near black, long cold strips left and right, a dim ceiling. The camera sees only darkness there
    w = bpy.data.worlds.new('HALL'); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = hd.NT(nt); q = N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0], N.n('ShaderNodeTexCoord').outputs['Generated']); K.az = N.n('ShaderNodeValue').outputs[0]
    a = N.sub(N.m('ARCTAN2', q.outputs[0], N.mul(q.outputs[1], -1.)), K.az); a = N.m('WRAP', a, pi, -pi); z = q.outputs[2]
    strip = lambda c0, wd, p, z0=.25, zh=.6: N.mul(N.mul(N.ramp(N.m('ABSOLUTE', N.sub(a, radians(c0))), radians(wd), radians(wd*.35)), N.ramp(N.m('ABSOLUTE', N.sub(z, z0)), zh, zh*.7)), p)
    env = N.add(N.add(N.add(strip(-58, 15, 1.7), strip(47, 9, .9)), N.add(strip(118, 13, 2.2), strip(-128, 12, 2.2))), N.add(strip(-20, 6, .35, .5, .3), N.add(N.mul(N.ramp(z, .5, .95), .22), N.ramp(z, -.5, .6, .012, .10))))
    lp = N.n('ShaderNodeLightPath').outputs['Is Camera Ray']; b = N.n('ShaderNodeBackground'); N.set(b.inputs[0], (.80, .90, 1.)); K.env = N.n('ShaderNodeValue').outputs[0]; N.set(b.inputs[1], N.f(lp, N.mul(env, K.env), .0015)); o = N.n('ShaderNodeOutputWorld'); nt.links.new(b.outputs[0], o.inputs[0])
    # lights
    K.lamp = []
    def area(n, loc, at, size, e, col, spread=180, shape='RECTANGLE', knob='key'):
        l = bpy.data.lights.new(n, 'AREA'); l.shape = shape; l.size, l.size_y = size; l.energy = e; l.color = col; l.spread = radians(spread); o = link(n, l, loc); o.rotation_euler = (Vec(at)-Vec(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; K.lamp.append((l, e, knob)); return o
    area('H_key', (-2.3, -3.6, 4.3), (0, 0, 1.35), (1.5, 1.5), 98, (.95, .97, 1.)); area('H_fill', (3.4, -4.0, 1.7), (0, 0, 1.0), (2.2, 2.8), 30, (.62, .76, 1.), knob='fill'); area('H_fill2', (-3.6, -2.8, 1.2), (0, 0, .95), (1.8, 2.4), 11, (.62, .76, 1.), knob='fill')
    for sx in (-1, 1): area('H_hand', (sx*1.55, .75, 1.35), (sx*.52, -.08, .98), (.18, .6), 7, (.72, .86, 1.), 40, knob='hands')
    area('H_cape', (1.9, -2.6, .75), (.50, .35, .95), (.7, .7), 9, (1., .93, .90), 46, knob='cape')
    area('H_rimL', (2.9, 2.6, 3.1), (0, 0, 1.25), (.55, 2.8), 285, (.70, .84, 1.), 110, knob='rim'); area('H_rimR', (-2.9, 2.4, 2.7), (0, 0, 1.2), (.5, 2.8), 255, (.74, .86, 1.), 110, knob='rim')
    area('H_top', (0, 1.6, 5.2), (0, .1, 1.0), (1.0, 1.0), 42, (.72, .85, 1.), 75, knob='top'); area('H_floor', (-.6, 3.6, 1.9), (-.2, -.6, 0), (2.6, .5), 26, (.70, .83, 1.), knob='back')
    # floor: black stone under a film of water, dry patches, faint joints of big slabs
    m, N, o, ln = material('H_floor'); p = N.n('ShaderNodeBsdfPrincipled'); co = N.n('ShaderNodeTexCoord').outputs['Object']; big = N.noise(co, .75, 5, .6, .6); mid = N.noise(co, 5., 6, .65); fin = N.noise(co, 46., 4, .6); K.wet = N.n('ShaderNodeValue').outputs[0]; wet = N.mul(N.ramp(N.add(N.mul(big, .55), N.mul(mid, .45)), .68, .40), K.wet)
    xy = N.n('ShaderNodeSeparateXYZ'); N.set(xy.inputs[0], co); line = lambda v, off: N.ramp(N.m('ABSOLUTE', N.sub(N.m('FRACT', N.add(N.mul(v, 1/1.6), off)), .5)), .0025, .006); joint = N.mul(line(xy.outputs[0], .13), line(xy.outputs[1], .31))
    N.set(p.inputs['Base Color'], N.vm('SCALE', N.mix(wet, (.0085, .009, .0098), (.0042, .0046, .0052)), scale=N.mul(N.ramp(mid, .25, .8, .55, 1.4), N.f(joint, .3, 1.)))); N.set(p.inputs['Roughness'], N.add(N.f(wet, .46, .09), N.mul(N.sub(fin, .5), .12))); N.set(p.inputs['Specular IOR Level'], N.f(wet, .16, .75))
    bp = N.n('ShaderNodeBump'); bp.inputs['Distance'].default_value = .006; N.set(bp.inputs['Strength'], N.f(wet, .60, .20)); N.set(bp.inputs['Height'], N.add(N.add(N.mul(mid, .8), N.mul(fin, .28)), N.mul(joint, .22))); N.set(p.inputs['Normal'], bp.outputs[0]); ln.new(p.outputs[0], o.inputs[0]); k = 30
    mesh('H_floor', [(-k, -k, 0), (k, -k, 0), (k, k, 0), (-k, k, 0)], [(0, 1, 2, 3)], m, parent=False)
    # pillars far back and tall slots of cold light between them, all swallowed by haze and blur
    m, N, o, ln = material('H_wall'); p = N.n('ShaderNodeBsdfPrincipled'); N.set(p.inputs['Base Color'], (.018, .020, .023)); N.set(p.inputs['Roughness'], .55); ln.new(p.outputs[0], o.inputs[0]); e, N, o2, ln2 = material('H_slot'); q = N.n('ShaderNodeEmission'); N.set(q.inputs[0], (.60, .78, 1.)); N.set(q.inputs[1], .55); K.slot = q.inputs[1]; ln2.new(q.outputs[0], o2.inputs[0])
    def box(n, x0, x1, y0, y1, z0, z1, mm): mesh(n, [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6)], mm)
    for sx in (-1, 1):
        for i, (x, y) in enumerate(((2.9, 6.0), (2.7, 9.5), (2.5, 13.5))): box('H_pillar', sx*x-.45, sx*x+.45, y, y+.9, 0, 9, m); box('H_pillar', sx*x-.58, sx*x+.58, y-.13, y+1.03, 0, .5, m); box('H_slot', sx*(x+.95)-.05, sx*(x+.95)+.05, y+2.4, y+2.45, .8, 7, e)
    # haze: thin and even in the volume behind and around the figure, plus drifting sheets of smoke
    m, N, o, ln = material('H_haze'); v = N.n('ShaderNodeVolumeScatter'); N.set(v.inputs['Color'], (.86, .93, 1.)); K.dens = v.inputs['Density']; N.set(v.inputs['Anisotropy'], .45); ln.new(v.outputs[0], o.inputs['Volume']); x0, x1, y0, y1, z0, z1 = -8, 8, .45, 15, .001, 7; o_ = mesh('H_haze', [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6), (0, 2, 3, 1)], m); o_.display_type = 'WIRE'; K.haze = o_
    def smoke(y, x, z, w_, h_, power, scale, seed, lo=.42, hi=.78, cover=.0):
        """one soft sheet facing the camera. It glows a little by itself (haze lit from somewhere) and is invisible to everything but the camera and the floor"""
        m, N, o, ln = material('H_smoke'); uv = N.n('ShaderNodeTexCoord').outputs['Object']; q = N.vm('ADD', N.vm('MULTIPLY', uv, (1., 1., 1.25)), (seed*3.7, seed, seed*1.3)); n = N.noise(q, scale, 7, .56, .55); n2 = N.noise(q, scale*.35, 2, .5); sx = N.n('ShaderNodeSeparateXYZ'); N.set(sx.inputs[0], uv)
        r = N.vm('LENGTH', N.vm('MULTIPLY', uv, (2/w_, 0, 2/h_))); f = N.mul(N.mul(N.ramp(n, lo, hi), N.ramp(n2, .32, .62, .15, 1.)), N.ramp(r, 1., .25)); em = N.n('ShaderNodeEmission'); N.set(em.inputs[0], (.78, .86, 1.)); K.fog.append((em.inputs[1], power)); tr = N.n('ShaderNodeBsdfTransparent'); mx = N.n('ShaderNodeMixShader'); N.set(mx.inputs[0], N.mul(f, .85)); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], o.inputs[0])
        a, b = w_/2, h_/2; g = mesh('H_smoke', [(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)], [(0, 1, 2, 3)], m, (x, y, z)); g.visible_shadow = False; g.visible_diffuse = False; g.visible_volume_scatter = False; return g
    K.fog = []; K.smoke = [smoke(4.6, 0, 2.2, 12, 8, .085, .62, 1, .40, .70), smoke(3.0, -1.9, 1.5, 5.5, 4.6, .110, .85, 2, .42, .72), smoke(3.2, 2.0, 1.7, 5.5, 4.8, .095, .80, 3, .42, .72), smoke(1.6, .2, .30, 8, 1.2, .060, 1.1, 4, .40, .72), smoke(-1.25, .5, .08, 6, .5, .016, 1.5, 5, .45, .80)]
    # red spill: small lights the camera cannot see, on the bones of the blades, the visor and the core
    def red(n, bone, loc, to, size, e):
        l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = (1., .035, .012); l.use_shadow = True; o = link(n, l, loc, False); o.rotation_euler = (Vec(to)-Vec(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False; K.hang(o, bone); K.lamp.append((l, e, 'red'))
    have = {o['part'] for o in K.objs}
    for sx, sd in ((1, '_L'), (-1, '_R')):
        if 'swords' in have:
            for d in (-1, 1): red('H_blade', 'Blade'+sd, (sx*.425+d*.035, -.72, 1.0), (sx*.425+d*1.035, -.72, 1.0), (.03, 1.0), 5.)
    if 'helm' in have: red('H_visor', 'Head', (0, -.200, 1.880), (0, -.150, 1.50), (.16, .02), 1.6)
    if 'breastplate' in have or 'demo_breast' in have: red('H_core', 'Chest', (0, -.250, 1.62), (0, -.0, 1.62), (.04, .04), .3)
def grade(K, src, dst, bloom, vignette, grain, exposure, look='AgX - Medium High Contrast'):
    """linear picture -> bloom, cold shadows, vignette, grain -> filmic PNG"""
    import bpy, numpy as np; im = bpy.data.images.load(src); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3].copy(); bpy.data.images.remove(im); a = np.clip(np.nan_to_num(a), 0, 60); k = w/1600
    fy, fx = np.fft.fftfreq(h*2)[:, None], np.fft.rfftfreq(w*2)[None]; hot = a*np.clip((a.max(-1, keepdims=True)-.55)/.9, 0, 1); hot = np.minimum(hot, 7); P = np.zeros((h*2, w*2, 3), np.float32); P[:h, :w] = hot; H = np.fft.rfft2(P, axes=(0, 1)); G = 0
    for sig, wt in ((4, .9), (14, .75), (48, .7), (150, .45)): G = G+wt*np.exp(-2*(np.pi*sig*k)**2*(fx*fx+fy*fy))
    a += bloom*np.fft.irfft2(H*G[..., None], s=(h*2, w*2), axes=(0, 1))[:h, :w].astype(np.float32).clip(0)
    y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x/w-.5)*1.05, (y/h-.52)*.95)/.70; a *= (1-vignette*np.clip(r-.25, 0, 1)**1.6*1.3).clip(.15, 1)[..., None]; l = a@np.array([.2126, .7152, .0722], np.float32); t = np.exp(-l/.10)[..., None]; a = a*(1+t*(np.array([-.02, .0, .04], np.float32))); a = l[..., None]+(a-l[..., None])*.96
    rng = np.random.default_rng(7); a *= 1+grain*3.2*rng.standard_normal((h, w, 1)).astype(np.float32); a += grain*.02*rng.random((h, w, 1)).astype(np.float32); px = np.ones((h, w, 4), np.float32); px[..., :3] = a.clip(0); s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '8'
    im = bpy.data.images.new('graded', w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(px.ravel()); im.save_render(dst, scene=s); bpy.data.images.remove(im); print('PNG', dst)
def shoot(K, job):
    import bpy; from math import radians, sin, cos, tan; hd = K.hd; Vec = hd.Vector; s = bpy.context.scene; now = None; lit = job['light'] == 'hall'
    if lit: hall(K, job['samples'])
    for i, name in enumerate(job['views']):
        name, *kn = name.split(';'); kn = dict(q.split('=') for q in kn); lit_ = {**LIGHT, **VIEW.get(name, {}).get('knobs', {}), **{q: float(x) for q, x in kn.items() if q in LIGHT}}
        if name in VIEW: v = dict(VIEW[name]); v.update({q: float(x) for q, x in kn.items() if q in ('d', 'az', 'el', 'lens', 'f')}); v['pose'] = kn.get('pose', v['pose']); v['at'] = (v['at'][0]+float(kn.get('x', 0)), v['at'][1], v['at'][2]+float(kn.get('z', 0))); name = kn.get('out', name)
        else: q = [float(x) for x in name.split(',')]; v = dict(at=q[:3], d=q[3], az=q[4], el=q[5], lens=q[6] if len(q) > 6 else 100, size=(int(q[7]), int(q[8])) if len(q) > 8 else (1600, 1600), pose='hero', f=4.); name = f'own{i}'
        pose = job['pose'] or v['pose']; w, h = [int(x*job['scale']/2)*2 for x in v['size']]; out = f"{ASM}/{job['name']}{name}.png"
        if (pose, *[lit_[q] for q in ('capeside', 'capeback', 'rollr', 'rolll')]) != now: K.knob = lit_; K.pose(pose); now = (pose, *[lit_[q] for q in ('capeside', 'capeback', 'rollr', 'rolll')])
        if not lit: hd.render(out, None, [(v['at'], v['d'], v['az'], v['el'], v['lens'])], w, h, job['samples']); continue
        cam = bpy.data.objects.get('H_cam')
        if not cam: cam = bpy.data.objects.new('H_cam', bpy.data.cameras.new('H_cam')); s.collection.objects.link(cam); s.camera = cam
        a, e = radians(v['az']), radians(v['el']); p = Vec(v['at'])+Vec((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*v['d']; p.z = max(p.z, .12); cam.location = p; cam.rotation_euler = (Vec(v['at'])-p).to_track_quat('-Z', 'Y').to_euler(); c = cam.data; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = v['lens']; c.clip_start = .05; c.clip_end = 200
        bpy.data.objects['HD_rig'].rotation_euler = (0, 0, a); K.az.default_value = a; c.dof.use_dof = True; c.dof.aperture_fstop = v['f']; c.dof.aperture_blades = 7
        head = K.arm.pose.bones['Head'].matrix.translation; d = cam.rotation_euler.to_matrix()@Vec((0, 0, -1)); c.dof.focus_distance = max(.3, (head+Vec((0, -.12, .06))-p).dot(d)) if v['d'] < 20 else v['d']
        for l, e_, q in K.lamp: l.energy = e_*lit_[q]
        for q, e_ in K.fog: q.default_value = e_*lit_['smoke']*1.55
        K.env.default_value = .27*lit_['env']; K.wet.default_value = lit_['wet']; K.slot.default_value = .55*lit_['slot']; K.dens.default_value = .0055*lit_['haze']
        for g in K.smoke+[K.haze]: g.hide_render = v['el'] > 30
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'; f = f'{ASM}/{name}_{os.getpid()}.exr'; s.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', name, w, h, round(time.time()-t), 's'); grade(K, f, out, lit_['bloom'], lit_['vignette'], lit_['grain'], lit_['exposure']); os.remove(f)
        if job['save']: job['save'] = False; b = f"{ASM}/{job['name']}scene_{pose.replace('@', '_')}.blend"; bpy.ops.wm.save_as_mainfile(filepath=b, copy=True, compress=True); print('SAVED', b)
def do_stage(q):
    global CROWN; job = json.load(open(q)); CROWN = job.get('crown', CROWN); u = job['use']; u.pop('demo_breast', 0) if 'breastplate' in u else 0; K = Knight(job['use'])
    if job['check']: report(K, job['poses'])
    if job['views']: shoot(K, job)
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if A[:1] == ['_build']: do_build(A[1], A[2])
    elif A[:1] == ['_stage']: do_stage(A[1])
    else: main(A)
