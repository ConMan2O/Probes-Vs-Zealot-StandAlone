"""The Zealot's landing in the menu: .40 s of falling air, a deep hit, steel and rubble. Writes hunter_land.wav."""
import numpy as np,wave,os
R=44100;rng=np.random.default_rng(5);n=int(R*2.3);t=np.arange(n)/R;hit=.40
def band(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);return np.fft.irfft(f,len(x))
noise=lambda:rng.standard_normal(n)
a=t-hit;on=(a>=0);e=lambda k:np.where(on,np.exp(-np.maximum(a,0)*k),0)
rise=np.where(on,0,(t/hit)**2.6);out=[]
for ch in range(2):
    s=band(noise(),500,2600)*rise*.55+band(noise(),120,500)*rise*.6
    ph=2*np.pi*np.cumsum(np.where(on,34+74*np.exp(-np.maximum(a,0)*13),0))/R
    s+=np.sin(ph)*e(4.2)*1.25+np.tanh(band(noise(),30,220)*e(8)*7)*.8+band(noise(),900,7000)*e(42)*1.1
    for f,k,g in((311,7,.10),(487,9,.08),(743,11,.06),(1180,15,.05)):s+=np.sin(2*np.pi*f*(1+.002*ch)*t)*e(k)*g
    for _ in range(46):
        w=hit+.10+rng.exponential(.38);i=int(w*R);m=int(R*rng.uniform(.01,.05))
        if i+m<n:s[i:i+m]+=band(rng.standard_normal(m),300,rng.uniform(1500,5000))*np.exp(-np.linspace(0,6,m))*rng.uniform(.05,.28)*np.exp(-(w-hit)*1.3)
    s+=band(noise(),60,700)*np.where(on,np.minimum(1,a*9)*np.exp(-np.maximum(a,0)*2.6),0)*.55;out.append(s)
s=np.stack(out,1);s=np.tanh(s*1.1);s*=.86/abs(s).max();s[-2000:]*=np.linspace(1,0,2000)[:,None]
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/Hunt/Resources/Audio/hunter_land.wav')
w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((s*32767).astype('<i2').tobytes());w.close()
