"""Numbers for judging the score without hearing it.
python compare.py <old stem folder> <new stem folder> [sheet.png]   stems must be wav; scene levels below mirror Sound.cs"""
import sys,os; from dsp import *
from analyse import sheet
S=['mus_title','mus_calm','mus_pulse','mus_tension','mus_combat','mus_late']
def load(p):
    x=st(read(p)); n=(len(x)//(40*SR))*40*SR; return x[:n]        # Blender decodes a few samples past the end mark
def onsets(x):
    """audible attacks a second, and beat salience (0..1): strength of the best repeating period between 60 and 180 bpm.
    Octave bands in 10 ms steps; an attack is a rise of 4 dB within 80 ms in a band no more than about 25 dB under the loud parts."""
    m=x.mean(1); h=480; k=len(m)//h; E=[]
    for lo in (40,80,160,320,640,1280,2560,5120): E.append(np.convolve((band(m,lo,lo*2)[:k*h].reshape(k,h)**2).mean(1),np.ones(5)/5,'same'))
    E=np.stack(E,1); top=np.quantile(E.max(1),.95); G=10*np.log10(E+top*db(-50)); d=np.maximum(0,G[8:]-G[:-8]); o=np.where(d>4,d,0).sum(1)
    from scipy.signal import find_peaks
    pk=find_peaks(o,height=4,distance=12)[0]; o=o-o.mean(); a=np.fft.irfft(np.abs(np.fft.rfft(o,2*len(o)))**2)[:len(o)]; a/=a[0]+1e-9; return len(pk)/(len(m)/SR),float(a[33:101].max())
def line(name,x):
    m=x.mean(1); f,p=sg.welch(m,SR,nperseg=16384); c=(f*p).sum()/p.sum(); hi=p[f>2000].sum()/p.sum(); mid=p[(f>150)&(f<2000)].sum()/p.sum(); mx,ig=loud(x,3); r=10*np.log10((x**2).mean()+1e-20); n,b=onsets(x)
    return '%-18s rms %6.1f  lufs %6.1f  peak %6.1f  centroid %5.0f Hz  >2k %8.4f%%  150-2k %4.0f%%  events/s %4.2f  beat %.2f'%(name,r,ig,20*np.log10(np.abs(x).max()+1e-9),c,100*hi,100*mid,n,b)
def seam(x):
    d=np.abs(np.diff(x,axis=0)).max(1); j=np.abs(x[0]-x[-1]).max(); return 'seam step %.5f, normal steps up to %.5f'%(j,np.quantile(d,.999))
OLD={'opening':(0,1,0,0,0,0),'building':(0,.95,.75,0,0,0),'hunted':(0,.75,.8,.85,0,0),'fighting':(0,.45,.6,.65,1,0),'last stand':(0,.35,.5,.55,.9,.95)}
NEW={'opening':((0,.45,0,0,0,0),)*2,'building':((0,.50,0,0,0,0),(0,1,.75,.50,0,0)),'hunted':((0,.75,.45,.30,0,0),(0,.80,.85,.85,0,0)),'fighting':((0,.50,.55,.45,.70,0),(0,.45,.70,.75,1,0)),'last stand':((0,.40,.60,.60,.85,.75),(0,.35,.65,.70,1,1))}
if __name__=='__main__':
    o,n=[{s:load(f'{d}/{s}.wav') for s in S if os.path.exists(f'{d}/{s}.wav')} for d in sys.argv[1:3]]
    for s in S:
        for t,x in (('old',o),('new',n)):
            if s in x: print(line(t+' '+s[4:],x[s]),'' if t=='old' else seam(x[s]))
    print('new lengths',{len(x) for x in n.values()})
    mixd=lambda x,g:sum(np.sin(np.pi/2*v)*x[s] for s,v in zip(S,g) if v)
    for k in OLD:
        print(line('old '+k,mixd(o,OLD[k])))
        for t,g in zip(('low','full'),NEW[k]): print(line('new %s %s'%(k,t),mixd(n,g)))
    if len(sys.argv)>3: sheet([f'{d}/{s}.wav' for s in S for d in sys.argv[1:3]],sys.argv[3],2,760,230)
