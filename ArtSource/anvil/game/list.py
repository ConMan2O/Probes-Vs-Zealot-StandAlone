import sys; sys.path.insert(0,sys.argv[0] and __import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/'))
from common import *; import numpy as np,json,time
t=time.time(); K=figure(); print('load',time.time()-t); R=[]
for o in K.objs:
    m=o.data; c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); a=np.empty(len(m.polygons)); m.polygons.foreach_get('area',a); d=np.ptp(c,axis=0)
    R.append(dict(n=o.name,p=o['part'],b=A.bone_of(o),f=len(a),a=float(a.sum()),d=[round(float(x),3) for x in d],m=sorted({x.get('hd','?') for x in m.materials if x})))
json.dump(R,open(G+'/list.json','w'))
for r in R:
    if not r['n'].endswith('_m'): print(r['n'],r['b'],r['f'],round(r['a']*1e4),r['d'],','.join(r['m']))
print('TOTAL',len(R),sum(r['f'] for r in R),sum(r['a'] for r in R))
