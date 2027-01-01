import sys;sys.path.insert(0,'tools');from soundlib import *
s=Mix('episodes/06-nemrut',17);L=s.L;D=s.D;S=lambda k:L[k]['s'];X=lambda k:L[k]['e']
def rocks(a,b,g,n):
    s.bed(a,b,300,3800,g*.55,.25);s.bed(a,b,60,260,g*.8,.3)
    for _ in range(n):t=a+(b-a)*s.rg.beta(1.6,1.5);x=np.arange(int(.09*R))/R;f=s.rg.uniform(500,1900);s.add((np.sin(2*np.pi*f*x)*.5+s.f(s.rg.normal(size=len(x)),f*.8,f*3))*np.exp(-x*70),t,g*s.rg.uniform(.15,.6),s.rg.uniform(-.7,.7))
s.pad([(0,S('b1'),[49,73.4,98,146.8]),(S('b1'),S('c1'),[55,82.4,110,164.8]),(S('c1'),S('d1'),[46.2,69.3,92.5,110]),(S('d1'),S('e1'),[49,73.4,98,116.5]),(S('e1'),S('f1'),[43.7,65.4,87.3,103.8]),(S('f1'),D,[49,73.4,98,146.8])],.13)
s.bed(0,D,180,900,.045,1);s.boom(.02,.6,44);s.boom(1.55,.55,40);rocks(3.4,5.3,.10,26);s.whoosh(5.25,.6,.14);s.boom(8.7,.35,46);s.whoosh(11.3,.5,.13)
for t in(13.3,14.0):s.thud(t,.35);s.boom(t,.22,60)
s.boom(15.05,1.0,42);s.bed(15.05,16.4,60,1500,.34,.08);rocks(15.2,16.3,.14,26);rocks(16.3,20.0,.34,190)
for i in range(4):s.bell(21.2+i*.42,1568,.035)
s.boom(22.95,.6,38);s.whoosh(23.6,.6,.13);s.boom(25.1,.3,46);s.boom(27.75,.55,40);s.whoosh(29.5,.9,.12,300,2000);[s.bell(29.9+i*.7,392*(1,1.26,1.5,2)[i],.05) for i in range(4)];s.whoosh(D-.8,.8,.2,150,2500);s.finish()
