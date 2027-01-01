import sys;sys.path.insert(0,'tools');from soundlib import *
s=Mix('episodes/05-wall',11);L=s.L;D=s.D;S=lambda k:L[k]['s'];X=lambda k:L[k]['e'];DO=18.95
def hit(at,g):x=np.arange(int(.5*R))/R;s.add(np.sin(2*np.pi*(130*x-90*x*x))*np.exp(-x*16)+.9*s.f(s.rg.normal(size=len(x)),900,6000)*np.exp(-x*26),at,g)
s.pad([(0,S('b2'),[55,82.4,110,130.8]),(S('b2'),S('d1'),[58.3,87.3,116.5,174.6]),(S('d1'),S('e1'),[49,73.4,98,116.5]),(S('e1'),S('f1'),[58.3,87.3,116.5,138.6]),(S('f1'),D,[55,82.4,110,130.8])],.12)
s.bed(0,4.7,60,300,.05);hit(.5,.5);s.thud(.62,.15);hit(1.45,.6);[s.thud(1.5+s.rg.uniform(0,.5),.1) for _ in range(5)]
hit(2.5,.9);s.boom(2.5,.75,44);s.bed(2.5,4.0,80,1800,.30,.15);[s.thud(2.62+s.rg.uniform(0,1.1),.26*s.rg.uniform(.4,1)) for _ in range(26)]
s.bed(4.6,11.7,150,700,.045,.6);[s.bell(4.9+i*1.9,1300+i*170,.018) for i in range(4)];s.whoosh(7.2,.6,.14,200,1800);s.whoosh(9.05,.6,.14,200,1800);s.boom(9.25,.45,42)
s.whoosh(11.7,2.6,.34,120,1600);s.boom(14.05,.7,38);s.bell(14.5,392,.06);s.whoosh(15.8,.5,.12)
s.bed(DO+.55,DO+4.4,35,210,.60,.5);s.bed(DO+.6,DO+4.35,700,2600,.07,.4);hit(DO+4.35,.5);s.boom(DO+4.35,.95,40);s.boom(DO+4.5,.4,33)
s.whoosh(24.75,.7,.15);s.bed(24.9,33.2,250,1400,.05,.8);s.boom(29.45,.4,42);s.whoosh(33.1,.8,.13);s.bed(33.3,D,90,500,.08,.6);s.whoosh(D-1.1,1.1,.25,150,2500);s.finish()
