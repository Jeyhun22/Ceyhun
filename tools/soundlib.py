"""Every sound is synthesised here, so there is nothing to license."""
import numpy as np,soundfile as sf,json
from scipy.signal import butter,sosfilt,resample_poly
R=48000
class Mix:
    def __init__(s,ep,seed=3):
        s.ep=ep;J=json.load(open(f'{ep}/build/t.json'));s.L={l['id']:l for l in J['lines']};s.D=J['dur'];s.N=int(s.D*R);s.t=np.arange(s.N)/R;s.rg=np.random.default_rng(seed);s.M=np.zeros((s.N,2))
    f=staticmethod(lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),x))
    norm=staticmethod(lambda x:x/np.max(np.abs(x)))
    def add(s,sig,at,g,pan=0):
        i=max(0,int(at*R))
        if i>=s.N:return
        q=sig[:s.N-i];s.M[i:i+len(q),0]+=q*g*(1-max(0,pan));s.M[i:i+len(q),1]+=q*g*(1+min(0,pan))
    def noise(s,d,lo,hi):return s.norm(s.f(s.rg.normal(size=int(d*R)),lo,hi))
    def pad(s,secs,g=.10):
        p=np.zeros((s.N,2));t=s.t
        for a,b,ns in secs:
            e=np.clip((t-a+.25)/.5,0,1)*np.clip((b+.25-t)/.5,0,1)
            for k,n in enumerate(ns):
                for c in(0,1):d=1+(.0025 if c else -.0025);p[:,c]+=sum(np.sin(2*np.pi*n*d*h*t+h*k)/h**1.7 for h in range(1,6))*e*(.9 if k==0 else .5)
        s.M+=p/np.abs(p).max()*g
    def pulse(s,bpm=104,quiet=()):
        b=60/bpm;i=0
        while i*b<s.D:
            T=i*b;x=np.arange(int(.16*R))/R
            if not any(a<T<c for a,c in quiet):s.add(np.sin(2*np.pi*(52+60*np.exp(-x*40))*x)*np.exp(-x*22),T,.20 if i%4==0 else .10);s.add(s.f(s.rg.normal(size=len(x)),5000,9000)*np.exp(-x*70),T+b/2,.05,.4 if i%2 else -.4)
            i+=1
    def boom(s,at,g=.5,f0=48):x=np.arange(int(1.6*R))/R;s.add(np.sin(2*np.pi*(f0*x+22*(1-np.exp(-x*9))/9))*np.minimum(x/.004,1)*np.exp(-x/.4),at,g)
    def whoosh(s,at,d=.5,g=.16,lo=500,hi=4000):x=np.linspace(0,1,int(d*R));s.add(s.norm(s.f(s.rg.normal(size=len(x)),lo,hi))*np.sin(np.pi*x)**2,at,g)
    def bell(s,at,fr,g=.12):x=np.arange(int(2.2*R))/R;s.add(sum(np.sin(2*np.pi*fr*q*x)*np.exp(-x*(2+q))/q for q in(1,2.76,5.4)),at,g)
    def thud(s,at,g=.2):x=np.arange(int(.14*R))/R;s.add(np.sin(2*np.pi*120*x*np.exp(-x*3))*np.exp(-x*32)+.3*s.f(s.rg.normal(size=len(x)),900,3000)*np.exp(-x*60),at,g)
    def bed(s,a,b,lo,hi,g,fade=.3):
        n=int((b-a)*R);x=np.arange(n)/R;s.add(s.noise(b-a,lo,hi)[:n]*np.clip(x/fade,0,1)*np.clip((b-a-x)/fade,0,1),a,g)
    def click(s,at,g=.25):x=np.arange(int(.05*R))/R;s.add(s.f(s.rg.normal(size=len(x)),1500,7000)*np.exp(-x*120),at,g);s.add(s.f(s.rg.normal(size=len(x)),1500,7000)*np.exp(-x*120),at+.07,g*.6)
    def finish(s):
        vo,_=sf.read(f'{s.ep}/build/vo.wav');vo=resample_poly(vo,2,1)[:s.N];vo=np.pad(vo,(0,s.N-len(vo)));k=int(.12*R);e=np.convolve(np.abs(vo),np.ones(k)/k,'same');duck=1-.45*np.clip(e/.05,0,1)
        vo=sosfilt(butter(2,75,'high',fs=R,output='sos'),vo);vo=np.tanh(vo/np.max(np.abs(vo))*1.5)*.74;o=s.M*duck[:,None]*.95+vo[:,None];n=int(.02*R);o[-n:]*=np.linspace(1,0,n)[:,None];o[:200]*=np.linspace(0,1,200)[:,None];sf.write(f'{s.ep}/build/mix.wav',np.tanh(o*.95),R)

# instruments (original music per episode)
nt=lambda m:440*2**((m-69)/12)
def _pluck(s,at,f,g,pan=0,d=1.4,damp=.994):
    n=int(R/f);buf=s.rg.uniform(-1,1,n);out=np.zeros(int(d*R))
    for i in range(0,len(out),n):
        m=min(n,len(out)-i);out[i:i+m]=buf[:m];buf=damp*.5*(buf+np.roll(buf,1))
    out*=np.clip((len(out)-np.arange(len(out)))/(.2*R),0,1);s.add(out,at,g,pan)
def _flute(s,at,f,d,g,pan=0):
    x=np.arange(int(d*R))/R;v=1+.006*np.sin(2*np.pi*5.2*x)*np.clip(x/.6,0,1);ph=2*np.pi*np.cumsum(f*v)/R
    w=np.sin(ph)+.25*np.sin(2*ph)+.12*np.sin(3*ph)+.5*s.f(s.rg.normal(size=len(x)),f*.95,f*1.05)
    s.add(w*np.clip(x/.35,0,1)*np.clip((d-x)/.6,0,1),at,g,pan)
def _drum(s,at,g):
    x=np.arange(int(.5*R))/R;s.add(np.sin(2*np.pi*(62*x+1.6*(1-np.exp(-x*30))))*np.exp(-x*11),at,g);s.add(s.f(s.rg.normal(size=len(x)),200,1200)*np.exp(-x*45),at,g*.25)
Mix.pluck=_pluck;Mix.flute=_flute;Mix.drum=_drum
def _track(s,path,t0,t1,src0,g,fi=.03,fo=.03):
    """Licensed track: source second src0 is heard at t0. Credit it in the description."""
    y,r=sf.read(path);assert r==R;n=int((t1-t0)*R);a=int(src0*R);q=y[a:a+n].copy();x=np.arange(len(q))/R
    q*=(np.clip(x/fi,0,1)*np.clip((len(q)/R-x)/fo,0,1))[:,None]**.5;i=int(t0*R);q=q[:s.N-i];s.M[i:i+len(q)]+=q*g
Mix.track=_track
