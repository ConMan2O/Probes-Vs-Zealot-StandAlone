"""preview: bl.sh look.py part[,part] view[,view] width out [samples]. Finished parts are cached in out/cache/p_<part>.blend; the first list is rebuilt, '+x' only loads x"""
import os, sys, time; H = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.dont_write_bytecode = True; sys.path[:0] = [H, H+'/parts']
import hd, bpy, importlib, traceback
VW = dict(chest=((0, -.02, 1.58), 2.0, -25, 4), chestf=((0, -.02, 1.55), 2.0, 0, 2), chestb=((0, 0, 1.58), 2.0, 155, 8), hips=((0, 0, 1.12), 1.5, -28, 4), head=((0, -.05, 2.03), 1.35, 0, 0), head3=((0, -.05, 2.03), 1.35, -35, 6), heads=((0, -.02, 2.03), 1.5, 90, 4), headb=((0, 0, 2.03), 1.6, 155, 15), face=((0, -.08, 1.98), .62, -12, 0), sho=((.24, 0, 1.70), 1.3, 40, 12), shob=((.2, 0, 1.70), 1.5, 140, 20), arm=((.32, 0, 1.35), 1.6, 50, 5), armi=((.34, 0, 1.2), 1.4, -40, 5), hand=((.35, -.06, 1.05), .7, 60, 10), leg=((.12, 0, .62), 2.6, 25, 3), legs=((.12, 0, .62), 2.6, 90, 3), legb=((.12, 0, .62), 2.6, 165, 3), foot=((.13, -.08, .12), 1.0, 35, 18), top=((0, 0, 1.2), 9, -25, 55), blade=((-.36, -.90, 1.62), 3.3, -90, 3), blade2=((-.36, -1.03, 1.15), 1.0, -60, 12), haft=((-.36, -.35, 1.3), 6, -90, 3), waist=((0, 0, 1.33), 1.3, -20, 2), waistb=((0, 0, 1.4), 1.6, 165, 5))
def cachef(p): return f'{hd.CACHE}/p_{p}.blend'
def load(p):
    import importlib; importlib.import_module(p); L = hd.load_objs(cachef(p), p)
    for o in L: o['part'] = p
    return L
def make(p):
    m = importlib.import_module(p); t = time.time(); L = m.build()
    for o in L: o['part'] = p
    print(p, 'built', round(time.time()-t), 's'); hd.stats(L); hd.save_objs(cachef(p), L); return L
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]; hd.reset(); O = []
    try:
        for p in A[0].split(','): O += load(p[1:]) if p[0] == '+' else make(p)
        hd.render(A[3]+'.png', O, [VW.get(v, v) for v in A[1].split(',')], int(A[2]), int(int(A[2])*float(A[5]) if len(A) > 5 else int(A[2])*1.4), int(A[4]) if len(A) > 4 else 40)
    except Exception: traceback.print_exc(); print('FAILED')
