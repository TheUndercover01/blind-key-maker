"""Video 2: a hand shows "push it up until it clicks", then the robot does the same"""
from first import *
import first as FI
from feel import V
D_=2.6; END=30.+D_; N=int(END*FPS); SWAP=24.+D_; LIVE=('blank','K3',SWAP); LONGROD=False; RINGS=(); HANDX,HANDZ=-9.9,-2.2; TIPX,TIPZ=2.4,.5; HUMAN=10.3
SEG=[('F0',[(0,1890),(2.3,2285),(3.3,2360),(4.5,2445),(6.2,2452),(7.8,2630),(9.0,2742),(9.22,2776),(10.2,2790),(12.,2610),(13.6,2660),(16.3,2742),(16.52,2776),(18.6,2795),(22.,2805),(20.8+D_,3440),(23.2+D_,4001)]),('K3',[(a+D_,b) for a,b in [(24.3,0),(25.0,0),(25.8,262),(26.1,262),(26.8,350),(27.,380),(28.3,512),(40,515)]])]
OFF=[(0,0)]+[(a+D_,b) for a,b in [(23.2,0),(23.9,-16),(24.3,-16),(25.0,0),(40,0)]]; SETTLE=[]; KEYS=[('blank','K3',18.6,19.8,23+D_,23.5+D_,24.4+D_,99)]
FLEX=lambda v:3.6*ss(v,12.,13.8)*(1-.5*ss(v,16.3,16.5))*(1-ss(v,18.4,19.4))
CL=lambda d=0:V(2.3+d,1.1,4.4,dx=-6,dz=3); MED=lambda x=0:V(-5.4+x,-1.6,25,y=-120,dx=-9,dz=7)
CAM=[(0,(-37,-42,9.5),(-9.6,-3.5,-3.6),58),(2.4,(-34,-42,8.6),(-8.6,-3,-3.),62),(4.2,(-24,-44,7),(-4.5,-1.5,-1.6),84),(6.3,*CL()),(10.2,*CL(-.1)),(12.3,*V(-39,-20,78,y=-170,dx=-14,dz=12)),(13.9,*V(-38,-19,76,y=-170,dx=-14,dz=12)),(15.5,*MED()),(18.3,*MED(.3)),(17.4+D_,*V(1.6,-1.2,11.5,dx=-9,dz=6)),(23+D_,*V(2.,-1.2,11.5,dx=-8,dz=6)),(24.6+D_,(-12,-45,6.6),(.1,0,.4),94)]+[(a+17.5+D_,*r) for a,*r in SL.CAM if 7.4<a<10.]+[(32+D_,(-122,-86,36.6),(-12.4,-12,5),40)]
WORDS=[(-1,3.9,["This is how people pick a lock."],0),(5.5,7.5,["A lock has pins inside."],0),(7.6,10.6,["Push one up","until it clicks."],0),(11.9,14.3,["Claude does the same.","Its arm bends a little."],0),(14.6,16.3,["No click yet."],1),(16.5,18.9,["Click! I felt that."],1),(19.4,22.3,["So the key is cut","to lift it that far."],0),(22.6,25.8,["Same for all five pins."],0),(27.3,29.3,["Now the key","lifts them all."],0),(29.7,99,["And that's how","Claude opened it."],0)]
ENDLABEL=lambda v:("Opened 1 of 3 locks. Claude Opus 5.6.",ss(v,28.3+D_,28.6+D_))
NOTE=lambda v:("Real bend: 2.4 mm. Shown 15x bigger.",ss(v,12.3,12.7)*(1-ss(v,18.2,18.5)))
CUTLABEL=lambda v:"Cutaway view." if v<HUMAN else "Cutaway view. Claude can't see it."
WL=L(out=.75,inn=.5,far=.1,bg=.6); HL=L(out=.85,inn=.16,far=.16,bg=.62); ML=L(out=.6,inn=.8,far=.08,bg=.58)
def state(v,r):
    k=looks(v,[(3.6,HL),(6.,L(inn=1)),(10.2,L(inn=1)),(12.,WL),(14.,WL),(15.4,ML),(18.2,ML),(19.4,L(inn=.9,key=.06)),(25.+D_,INL),(26.1+D_,INL),(26.8+D_,OUTL),(28+D_,FARL)]); q=FI.state(3.,r); w=v-D_
    amt=[1.,1.,ss(w,17.2,18.2),ss(w,20.,20.8),ss(w,21.,22.)]
    q.update(st(v,k,dy=.002-14*ss(w,26.2,26.8) if w<26.8 else -1000.,room=ss(w,26.1,26.5),cutaway=1-ss(w,26.2,26.5),live=dict(amt=amt,lift=[0.]*5,mv=2 if 17.2<w<19.6 else None,mg=1.)))
    q['ring']={}; q['bead']=(2.4,3.*(ss(v,7.2,7.8)*(1-ss(v,9.0,9.2))+ss(v,14.6,15.2)*(1-ss(v,16.3,16.5)))); q['arm']=float(v>=HUMAN); q['ghosta']=ss(v,12.1,12.7)*(1-ss(v,18.2,18.7))
    q['pglow']=[0,0,.55*(ss(v,9.0,9.18)*(1-ss(v,9.6,10.3))+ss(v,16.3,16.5)*(1-ss(v,17.4,18.4))),0,0]
    if v<6.2: q.update(dy=-1000. if v<4.3 else -14+14.002*ss(v,4.4,5.6),room=1-ss(v,4.9,5.6),cutaway=ss(v,5.2,5.6))
    return q
