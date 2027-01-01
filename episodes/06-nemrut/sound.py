import sys;sys.path.insert(0,'tools');from soundlib import *
s=Mix('episodes/06-nemrut',17);L=s.L;D=s.D;S=lambda k:L[k]['s'];X=lambda k:L[k]['e']
def rocks(a,b,g,n):
    s.bed(a,b,300,3800,g*.55,.25);s.bed(a,b,60,260,g*.8,.3)
    for _ in range(n):t=a+(b-a)*s.rg.beta(1.6,1.5);x=np.arange(int(.09*R))/R;f=s.rg.uniform(500,1900);s.add((np.sin(2*np.pi*f*x)*.5+s.f(s.rg.normal(size=len(x)),f*.8,f*3))*np.exp(-x*70),t,g*s.rg.uniform(.15,.6),s.rg.uniform(-.7,.7))

def pluck(at,f,g,pan=0,d=1.4):
    n=int(R/f);buf=s.rg.uniform(-1,1,n);out=np.zeros(int(d*R))
    for i in range(0,len(out),n):
        m=min(n,len(out)-i);out[i:i+m]=buf[:m];buf=.994*.5*(buf+np.roll(buf,1))
    out*=np.clip((len(out)-np.arange(len(out)))/(.2*R),0,1);s.add(out,at,g,pan)
def ney(at,f,d,g,pan=0):
    x=np.arange(int(d*R))/R;v=1+.006*np.sin(2*np.pi*5.2*x)*np.clip(x/.6,0,1);ph=2*np.pi*np.cumsum(f*v)/R
    w=np.sin(ph)+.25*np.sin(2*ph)+.12*np.sin(3*ph)+.5*s.f(s.rg.normal(size=len(x)),f*.95,f*1.05)
    s.add(w*np.clip(x/.35,0,1)*np.clip((d-x)/.6,0,1),at,g,pan)
def drum(at,g):
    x=np.arange(int(.5*R))/R;s.add(np.sin(2*np.pi*(62*x+1.6*(1-np.exp(-x*30))))*np.exp(-x*11),at,g)
    s.add(s.f(s.rg.normal(size=len(x)),200,1200)*np.exp(-x*45),at,g*.25)
nt=lambda m:440*2**((m-69)/12)
END=L['f2']['e']+.15
# D hijaz: D Eb F# G A Bb C
s.pad([(0,S('c1'),[nt(38),nt(45),nt(50),nt(57)]),(S('c1'),S('d1'),[nt(39),nt(46),nt(51),nt(58)]),(S('d1'),S('e1'),[nt(43),nt(50),nt(55),nt(58)]),(S('e1'),S('f2'),[nt(38),nt(45),nt(50),nt(55)]),(S('f2'),D,[nt(38),nt(45),nt(50),nt(54),nt(57)])],.09)
pat=[50,57,62,63,66,63,62,57];b=60/84/2;i=0;T=.4
while T<END-.6:
    hot=S('c1')<=T<S('d1');quiet=S('d1')<=T<S('e1')
    if not quiet or i%4==0:pluck(T,nt(pat[i%8]+(1 if hot else 0)),.055 if i%8 else .075,.25 if i%2 else -.25)
    if T>=S('b1') and not quiet and i%4==0:drum(T,.16 if i%8==0 else .09)
    if hot and i%2==1:drum(T,.05)
    T+=b;i+=1
for at,m,d,g in [(S('a2'),69,2.6,.028),(S('a2')+2.4,70,.8,.025),(S('b2'),66,2.4,.03),(S('e1'),69,2.0,.03),(S('e1')+1.9,72,1.4,.028),(S('e1')+3.2,70,1.6,.028),(S('f1'),69,2.9,.03),(END,62,D-END-.3,.05)]:ney(at,nt(m),d,g,.15)
drum(END,.3)
for k,m in enumerate([50,57,62,66,69,74]):pluck(END+k*.07,nt(m),.09,(k-2.5)/6,3.2)
s.bell(END,nt(74),.04)
s.bed(0,D,180,900,.045,1);s.boom(.02,.6,44);s.boom(1.55,.55,40);rocks(3.4,5.3,.10,26);s.whoosh(5.25,.6,.14);s.boom(8.7,.35,46);s.whoosh(11.3,.5,.13)
for t in(13.3,14.0):s.thud(t,.35);s.boom(t,.22,60)
s.boom(15.05,1.0,42);s.bed(15.05,16.4,60,1500,.34,.08);rocks(15.2,16.3,.14,26);rocks(16.3,20.0,.34,190)
for i in range(4):s.bell(21.2+i*.42,1568,.035)
s.boom(22.95,.6,38);s.whoosh(23.6,.6,.13);s.boom(25.1,.3,46);s.boom(27.75,.55,40);s.whoosh(29.5,.9,.12,300,2000);[s.bell(29.9+i*.7,392*(1,1.26,1.5,2)[i],.05) for i in range(4)];s.whoosh(D-.8,.8,.2,150,2500)
n=int(2.2*R);s.M[-n:]*=np.linspace(1,0,n)[:,None]**1.5
s.finish()
