"""Music: "Return of the Mummy" (qanun, tar, strings) by Kevin MacLeod, CC BY 4.0, cut so that its drop lands on the demolition
and its own last chord lands right after the last word. Effects are synthesised here."""
import sys;sys.path.insert(0,'tools');from soundlib import *
import librosa
s=Mix('episodes/07-pamukkale',29);L=s.L;D=s.D;S=lambda k:L[k]['s']
P='/home/claude/music/mummy.wav';y,r=librosa.load(P,sr=22050);on=librosa.onset.onset_detect(y=y,sr=r,units='time',backtrack=True)
DROP=on[(on>27.2)&(on<27.8)][-1];LAST=on[on<164][-1];print('drop',DROP,'last hit',LAST)
fall=S('d2')+.02;calm=S('e1')-.05;END=L['f1']['e']+.28
s.track(P,0,calm+.25,DROP-fall,.62,fo=.5)
s.track(P,calm-.25,D,LAST-END+calm-.25,.50,fi=.5,fo=.1)
for k,m in enumerate([48,55,60,64,67,72]):s.pluck(END+.02+k*.07,nt(m),.10,(k-2.5)/6,3.0,.997)
s.pad([(END-.1,D,[nt(m) for m in(36,48,55,60,64)])],.07)
s.bed(0,S('b1'),500,4000,.030,.5);s.bed(S('f1')-.2,D,500,4000,.034,.8)
s.boom(.03,.35,50);s.whoosh(S('b1')-.3,.5,.12);s.whoosh(S('c1')-.25,.5,.08);s.whoosh(fall-.45,.5,.14)
s.boom(fall,1.0,42);s.boom(fall+.9,.45,38);s.bed(fall,fall+3.1,50,900,.20,.12)
for _ in range(150):
    t=fall+3.0*s.rg.beta(1.3,2.6);x=np.arange(int(.09*R))/R;f=s.rg.uniform(300,1500);s.add((np.sin(2*np.pi*f*x)*.5+s.f(s.rg.normal(size=len(x)),f*.8,f*3))*np.exp(-x*60),t,.10*s.rg.uniform(.2,.8),s.rg.uniform(-.7,.7))
n=int(1.6*R);s.M[-n:]*=(np.linspace(1,0,n)**1.2)[:,None]
s.finish()
