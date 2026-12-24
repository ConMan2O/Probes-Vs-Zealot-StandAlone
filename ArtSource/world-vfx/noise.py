import sys;from texlib import *
t=T(1024,7);a=t.noise(2,None,1.75);b=t.noise(3,120,1.35);f1,f2,i=t.vor(9)
c=t.noise(4,None,1.5);d=t.norm(1-np.abs(t.noise(2,None,1.7)-.5)*2+.5*t.noise(2,None,1.6))
png(sys.argv[1]+'/HuntNoise.png',np.dstack([a,b,c,d]))
