import sys;sys.path.insert(0,'tools');from soundlib import *
s=Mix('episodes/04-ekranoplan',7);L=s.L;D=s.D;S=lambda k:L[k]['s'];X=lambda k:L[k]['e'];sit=S('e1')+1.2;stuck=S('f2')+(X('f2')-S('f2'))*.62;fire=S('d1')+1.25
s.pad([(0,S('c1'),[65.4,98,130.8,164.8]),(S('c1'),S('d1'),[87.3,130.8,174.6,220]),(S('d1'),S('e1'),[73.4,110,146.8,174.6]),(S('e1'),S('f1'),[58.3,87.3,116.5,138.6]),(S('f1'),D,[65.4,98,130.8,155.6])])
s.pulse(112,[(S('c1')-.1,S('c2')),(sit,S('f1'))])
s.bed(0,sit+.2,90,520,.17,.4);s.bed(0,sit+.2,1800,4200,.035,.4);s.bed(S('d2'),X('d2')+.4,700,3800,.16,.5);s.bed(0,S('e1'),300,1500,.05);s.bed(S('e1'),S('f1'),120,1100,.24,.6);s.bed(S('f1'),D,200,1300,.08,.5)
s.boom(0,.55);s.whoosh(.55,.5,.2);s.thud(.95,.3);s.whoosh(X('a1')-.1,.7,.2);s.boom(S('a2')+.05,.5);s.bell(S('b1')+.5,523.3,.08);s.whoosh(X('b1')-1.3,.8,.2);s.bell(X('b1')-.95,784,.07);s.whoosh(S('b2'),1,.16);s.whoosh(S('c1')-.1,1,.16);s.bed(S('c2'),X('c2'),900,3000,.09,.6)
s.whoosh(S('d1'),.6);s.click(fire-.15,.5);s.boom(fire,.9,46);s.whoosh(fire-.03,1.9,.42,150,3500);s.whoosh(S('d2')-.1,1.4,.28);s.boom(S('e1')+.9,.6,40);s.whoosh(S('e1')+.3,1.3,.24,120,1500);s.boom(sit+.4,.7,38);s.whoosh(sit+.3,1.3,.34,250,3000);s.whoosh(S('e2')+1,1.6,.18,150,1800)
s.bell(S('f1')+.3,392,.1);s.bell(S('f2')+.2,349.2,.06);s.bed(stuck-.5,stuck+.6,60,600,.4,.2);s.boom(stuck,.75,40);[s.thud(X('f2')-1.4+i*.17,.07) for i in range(8)];s.bell(S('g1')+.2,293.7,.1);s.whoosh(D-.5,.5,.18);s.finish()
