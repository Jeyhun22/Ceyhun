import sys;sys.path.insert(0,'tools');from soundlib import *
s=Mix('episodes/02-derinkuyu');L=s.L;D=s.D;S=lambda k:L[k]['s'];X=lambda k:L[k]['e']
s.pad([(0,S('b1'),[73.4,110,146.8,174.6]),(S('b1'),S('c1'),[58.3,87.3,116.5,138.6]),(S('c1'),S('e1'),[87.3,130.8,174.6,220]),(S('e1'),S('f1'),[98,146.8,196,233.1]),(S('f1'),S('g1'),[55,82.4,110,130.8]),(S('g1'),D,[73.4,110,146.8,174.6])])
s.pulse(104,[(S('g1')-.1,S('g2'))])
def hit(at,g):x=np.arange(int(.35*R))/R;s.add(np.sin(2*np.pi*(150*x-120*x*x))*np.exp(-x*18)+.7*s.f(s.rg.normal(size=len(x)),700,5000)*np.exp(-x*30),at,g)
s.boom(0,.5);s.whoosh(X('a1')-.2,1,.2);s.whoosh(S('b1')-.2,1,.17);H=S('b1')+(X('b1')-S('b1'))*.72;hit(H-1.7,.28);hit(H-.85,.32);hit(H,.55);s.boom(H,.45);[s.thud(H+.12+s.rg.uniform(0,.8),.16*s.rg.uniform(.4,1)) for _ in range(16)]
s.bell(S('b2')+.9,440,.1);s.whoosh(S('c1')+.2,2.3,.22);[s.bell(S('c1')+.6+k*.26,[293.7,349.2,392,440,523.3,587.3,698.5,784][k],.055) for k in range(8)];s.boom(X('c1')-.35,.45)
for o in(0,.55,1.3,2.25):s.whoosh(S('d1')+o-.12,.32,.13);s.thud(S('d1')+o+.12,.2)
s.bell(S('d1')+2.6,587.3,.1);s.bed(S('e2'),S('f1'),500,2600,.15,.6);s.boom(S('f1')+.2,.5,42);s.boom(S('f1')+.9,.35,42);s.bed(S('f2')+.1,S('f2')+1.85,45,260,.34);s.boom(S('f2')+1.8,.65,44);hit(S('f2')+1.78,.3)
s.whoosh(S('g1'),1.2,.16);s.bell(S('g1')+1.2,349.2,.1);[s.thud(S('g2')+.3+i*.42,.07) for i in range(9)];s.whoosh(S('g3'),2.2,.14);s.bell(X('g3')-.2,293.7,.12);s.finish()
