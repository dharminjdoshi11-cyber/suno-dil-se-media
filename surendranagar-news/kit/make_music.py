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
DAILY=['news','desi','modern']   # rotate day to day; 'breaking' for major news; 'sober' for tragedies
def pick(date_iso,slot):
    """Next daily track: changes every post, so morning and evening always differ."""
    import datetime
    n=datetime.date.fromisoformat(date_iso).toordinal()*2+(1 if slot=='evening' else 0);return DAILY[n%3]
# chords: (bass, triad), one per 2 s bar at 120 bpm. Patterns are 16th-note steps.
ST={
 'news':dict(ch=[(50,[62,65,69]),(46,[62,65,70]),(48,[60,64,67]),(50,[62,65,69]),(43,[62,67,70]),(46,[62,65,70]),(48,[60,64,67]),(45,[61,64,69])],
   kick=[0,4,8,12],clap=[4,12],lo=[0,3,6,10,12],hi=[2,5,7,8,11,14,15],stab=[0,3,6],lo_g=.5,hi_g=.25,ost=.34,end=[62,65,69,74]),
 'desi':dict(ch=[(50,[62,66,69]),(50,[62,66,69]),(51,[63,67,70]),(50,[62,66,69]),(55,[62,67,70]),(55,[62,67,70]),(51,[63,67,70]),(50,[62,66,69])],
   kick=[0,8],clap=[4,12],lo=[0,3,8,10,11],hi=[2,4,5,6,7,12,13,14,15],stab=[0],lo_g=.95,hi_g=.5,ost=0,end=[62,66,69,74],
   lead=[74,None,75,74,78,None,75,74, 79,None,78,75,74,None,None,None, 81,None,79,78,79,None,78,75, 78,75,74,None,74,None,None,None]),
 'modern':dict(ch=[(45,[64,69,72]),(41,[65,69,72]),(48,[64,67,72]),(43,[62,67,71])]*2,
   kick=[0,4,8,12],clap=[4,12],lo=[],hi=[],stab=[],lo_g=0,hi_g=0,ost=0,end=[64,69,72,76],pad=1,arp=[0,1,2,3,2,1,2,3,0,2,1,3,2,3,1,2],off=1),
 'breaking':dict(ch=[(48,[60,63,67]),(48,[60,63,67]),(44,[60,63,68]),(43,[59,62,67]),(48,[60,63,67]),(49,[61,65,68]),(44,[60,63,68]),(43,[59,62,67])],
   kick=[0,3,6,8,11,14],clap=[12],lo=[0,2,3,6,8,10,11,14],hi=[],stab=[0,3,6,12],lo_g=.95,hi_g=0,ost=.5,low_ost=1,alarm=1,end=[60,63,67,72])}
def make(T,cuts,end,mood,path,seed=7):
    rng=np.random.default_rng(seed);N=int((T+.5)*SR);L=np.zeros(N);R=np.zeros(N)
    def add(x,t,g=1,pan=0):
        i=int(t*SR)
        if i>=N or i<0:return
        x=x[:N-i];L[i:i+len(x)]+=x*g*(1-max(0,pan));R[i:i+len(x)]+=x*g*(1+min(0,pan))
    if mood=='sober':
        for b in range(int(T/4)+1):
            r,c=ST['news']['ch'][b%8]
            for m in c+[r]:
                x=lp(saw(f(m),4.6,5,.004,rng),700);add(x*env(len(x),1.2,9,.8,1.2),b*4,.16)
            for k,m in enumerate([c[0],c[2],c[1],c[2]]):
                t=np.arange(int(2*SR))/SR;x=(np.sin(2*np.pi*f(m+12)*t)+.3*np.sin(4*np.pi*f(m+12)*t))*np.exp(-t*2.2);add(x,b*4+k,.14,.3*(-1)**k)
    else:
        q=ST[mood]
        def kick():
            t=np.arange(int(.32*SR))/SR;return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*11)+.25*rng.normal(size=len(t))*np.exp(-t*300)
        def drum(lo):
            big=mood=='breaking';t=np.arange(int((.6 if big else .3)*SR))/SR;fr=(62 if big else 78) if lo else 265
            return np.sin(2*np.pi*(fr*t+(4 if lo else 2)*(1-np.exp(-t*35))))*np.exp(-t*((6 if big else 11) if lo else 20))+.35*hp(rng.normal(size=len(t)),700 if big else 1200)*np.exp(-t*90)
        def noise(d,c,k):
            t=np.arange(int(d*SR))/SR;return hp(rng.normal(size=len(t)),c)*np.exp(-t*k)
        def boom():
            t=np.arange(int(2.2*SR))/SR;return 1.1*np.sin(2*np.pi*(36*t+7*(1-np.exp(-t*9))))*np.exp(-t*2.6)+.35*hp(rng.normal(size=len(t)),3000)*np.exp(-t*2.8)
        def riser(d):
            n=int(d*SR);t=np.linspace(0,1,n);return hp(rng.normal(size=n),2500)*t**3*.5+.25*np.sin(2*np.pi*np.cumsum(300+1500*t**2)/SR)*t**3
        def pluck(m,d,br):   # bright struck string
            t=np.arange(int(d*SR))/SR;return sum(np.sin(2*np.pi*f(m)*h*(1+.0004*h*h)*t)*np.exp(-t*(4+2.2*h))*br**h for h in range(1,9))
        S=.125
        for s in range(int(end/S)):
            t=s*S;r,c=q['ch'][int(t/2)%8];p=s%16;side=(-1)**s
            if q['ost']:
                if q.get('low_ost'):m=[c[0],c[0],c[1],c[0],c[0],c[2],c[1],c[0]][s%8]
                else:m=[r+12,r+24,c[2],r+24,c[1],r+24,c[2],r+12][s%8]
                x=lp(saw(f(m),.16,4,.007,rng),2600 if p%4==0 else 1900);add(x*env(len(x),.003,.07),t,q['ost'],.35*side)
            if q.get('arp'):
                x=pluck((c+[c[0]+12])[q['arp'][p]]+12,.5,.62);add(x,t,.2,.45*side)
            if q.get('lead'):
                m=q['lead'][(s//2)%32] if s%2==0 else None
                if m:add(pluck(m,1.1,.74),t,.34,.12);add(pluck(m,.9,.6),t+.19,.1,-.4)
            if q.get('pad') and p==0:
                for m in c:
                    x=lp(saw(f(m),2.05,6,.007,rng),1500);tt=np.arange(len(x))/SR;add(x*env(len(x),.05,9,.8,.08)*(.35+.65*np.minimum((tt%.5)/.3,1)),t,.17)
            if q.get('off'):
                if s%4==2:
                    x=lp(saw(f(r-12),.22,3,.004,rng),520);add(x*env(len(x),.004,.15,.4),t,.95)
            elif s%2==0:
                x=lp(saw(f(r-12),.24,3,.004,rng),420);add(x*env(len(x),.004,.16,.3),t,.62)
            if p in q['kick']:add(kick(),t,.85)
            if p in q['clap']:add(noise(.25,900,20),t,.33)
            add(noise(.09,7500,25 if p%4==2 else 70),t,.17 if p%4==2 else .08,.25*side)
            if p in q['lo']:add(drum(True),t,q['lo_g'],-.15)
            if p in q['hi']:add(drum(False),t,q['hi_g']*(1 if p%2==0 else .7),.2)
            if p in q['stab'] or (mood=='news' and p==12 and int(t/2)%2):
                long=p==6
                for m in c+[c[0]+12]+([c[0]-12] if mood=='breaking' else []):
                    x=lp(saw(f(m),.7 if long else .3,6,.008,rng),3400);add(x*env(len(x),.012,.45 if long else .2,.15,.05),t,.16)
            if q.get('alarm') and int(t/2)%4==0 and p in(0,2,4,6):
                n=int(.1*SR);tt=np.arange(n)/SR;add(np.sin(2*np.pi*(988 if p in(0,4) else 784)*tt)*env(n,.004,.2,.8,.02),t,.13)
        for z in [0]+list(cuts):
            add(boom(),z,.8)
            if z>1:add(riser(1.),z-1,.5)
        add(riser(1.),end-1,.5);add(boom(),end,1)
        for z,g in((end,1),(end+.375,.8),(end+.75,1)):
            add(kick(),z,.9*g);add(drum(True),z,.6*g)
            for m in [q['end'][0]-12]+q['end']:
                x=lp(saw(f(m),.3 if z<end+.7 else 1.5,6,.008,rng),3600);add(x*env(len(x),.01,.2 if z<end+.7 else .8,.1,.08),z,.2*g)
    ir_n=int(1.1*SR);tt=np.arange(ir_n)/SR;out=[]
    for ch in(L,R):
        ir=hp(rng.normal(size=ir_n),300)*np.exp(-tt*5);ir/=np.sqrt((ir**2).sum());out.append(ch+.16*fftconvolve(ch,ir)[:N])
    y=np.stack(out,1)[:int(T*SR)];y=np.tanh(y/np.percentile(np.abs(y),99.5)*.95);fo=int(.35*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]
    wavfile.write(path,SR,(y/np.abs(y).max()*.9*32767).astype(np.int16))
