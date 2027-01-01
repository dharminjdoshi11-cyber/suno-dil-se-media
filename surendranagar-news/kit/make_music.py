"""Original news theme, synthesised here (no samples, no borrowed melody). make(seconds, cuts, end, mood, path)"""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100
def f(m):return 440*2**((m-69)/12)
def lp(x,c):return sosfilt(butter(2,min(c,20000),fs=SR,output='sos'),x)
def hp(x,c):return sosfilt(butter(2,c,'high',fs=SR,output='sos'),x)
def saw(fr,d,voices=5,spread=.006,rng=None):
    t=np.arange(int(d*SR))/SR;o=0
    for k in np.linspace(-1,1,voices):
        o=o+2*((fr*(1+k*spread)*t+rng.random())%1)-1
    return o/voices
def env(n,a,dec,sus=0.,rel=.02):
    t=np.arange(n)/SR;e=np.minimum(t/a,1)*(sus+(1-sus)*np.exp(-np.maximum(t-a,0)/dec));r=max(1,int(rel*SR));e[-r:]*=np.linspace(1,0,r);return e
def make(T,cuts,end,mood,path,seed=7):
    rng=np.random.default_rng(seed);N=int((T+.5)*SR);L=np.zeros(N);R=np.zeros(N)
    def add(x,t,g=1,pan=0):
        i=int(t*SR)
        if i>=N or i<0:return
        x=x[:N-i];L[i:i+len(x)]+=x*g*(1-max(0,pan));R[i:i+len(x)]+=x*g*(1+min(0,pan))
    chords=[(50,[62,65,69]),(46,[62,65,70]),(48,[60,64,67]),(50,[62,65,69]),(43,[62,67,70]),(46,[62,65,70]),(48,[60,64,67]),(45,[61,64,69])]
    if mood=='sober':
        for b in range(int(T/4)+1):
            r,c=chords[b%8]
            for m in c+[r]:
                x=lp(saw(f(m),4.6,5,.004,rng),700);add(x*env(len(x),1.2,9,.8,1.2),b*4,.16)
            for k,m in enumerate([c[0],c[2],c[1],c[2]]):
                t=np.arange(int(2*SR))/SR;x=(np.sin(2*np.pi*f(m+12)*t)+.3*np.sin(4*np.pi*f(m+12)*t))*np.exp(-t*2.2);add(x,b*4+k,.14,.3*(-1)**k)
    else:
        def kick():
            t=np.arange(int(.32*SR))/SR;return np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*28))))*np.exp(-t*11)+.25*rng.normal(size=len(t))*np.exp(-t*300)
        def dhol(lo):
            t=np.arange(int(.3*SR))/SR;fr=78 if lo else 265
            return np.sin(2*np.pi*(fr*t+(4 if lo else 2)*(1-np.exp(-t*35))))*np.exp(-t*(11 if lo else 20))+.35*hp(rng.normal(size=len(t)),1200)*np.exp(-t*90)
        def clap():
            t=np.arange(int(.25*SR))/SR;return hp(rng.normal(size=len(t)),900)*np.exp(-t*20)
        def hat(o):
            t=np.arange(int(.09*SR))/SR;return hp(rng.normal(size=len(t)),7500)*np.exp(-t*(25 if o else 70))
        def boom():
            t=np.arange(int(2.2*SR))/SR;return 1.1*np.sin(2*np.pi*(36*t+7*(1-np.exp(-t*9))))*np.exp(-t*2.6)+.35*hp(rng.normal(size=len(t)),3000)*np.exp(-t*2.8)
        def riser(d):
            n=int(d*SR);t=np.linspace(0,1,n);return hp(rng.normal(size=n),2500)*t**3*.5+.25*np.sin(2*np.pi*np.cumsum(300+1500*t**2)/SR)*t**3
        S=.125;steps=int(end/S)
        for s in range(steps):
            t=s*S;r,c=chords[int(t/2)%8];p=s%16
            m=[r+12,r+24,c[2],r+24,c[1],r+24,c[2],r+12][s%8]
            x=lp(saw(f(m),.16,4,.007,rng),2600 if p%4==0 else 1900);add(x*env(len(x),.003,.07),t,.34,.35*(-1)**s)
            if s%2==0:
                x=lp(saw(f(r-12),.24,3,.004,rng),420);add(x*env(len(x),.004,.16,.3),t,.62)
            if p%4==0:add(kick(),t,.85)
            if p in(4,12):add(clap(),t,.33)
            add(hat(p%4==2),t,.17 if p%4==2 else .08,.25*(-1)**s)
            if p in(0,3,6,10,12):add(dhol(True),t,.5,-.15)
            if p in(2,5,7,8,11,14,15):add(dhol(False),t,.25,.2)
            if p in(0,3,6) or (p==12 and int(t/2)%2):
                for m in [c[0],c[1],c[2],c[0]+12]:
                    x=lp(saw(f(m),.3 if p!=6 else .7,6,.008,rng),3400);add(x*env(len(x),.012,.2 if p!=6 else .45,.15,.05),t,.15)
        for q in [0]+list(cuts):
            add(boom(),q,.8)
            if q>1:add(riser(1.),q-1,.5)
        add(riser(1.),end-1,.5);add(boom(),end,1)
        for q,g in((end,1),(end+.375,.8),(end+.75,1)):
            add(kick(),q,.9*g);add(dhol(True),q,.6*g)
            for m in(50,62,66 if q>end+.5 else 65,69,74):
                x=lp(saw(f(m),.3 if q<end+.7 else 1.5,6,.008,rng),3600);add(x*env(len(x),.01,.2 if q<end+.7 else .8,.1,.08),q,.2*g)
    ir_n=int(1.1*SR);tt=np.arange(ir_n)/SR;out=[]
    for ch in(L,R):
        ir=hp(rng.normal(size=ir_n),300)*np.exp(-tt*5);ir/=np.sqrt((ir**2).sum());out.append(ch+.16*fftconvolve(ch,ir)[:N])
    y=np.stack(out,1)[:int(T*SR)];y=np.tanh(y/np.percentile(np.abs(y),99.5)*.95);fo=int(.35*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]
    wavfile.write(path,SR,(y/np.abs(y).max()*.9*32767).astype(np.int16))
