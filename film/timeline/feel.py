"""An early idea for video 2. Only its camera helper V is still used"""
from first import *
import first as FI
RINGS=(2,4,6); END=28.; N=int(END*FPS); SWAP=22.; LIVE=('blank','K3',SWAP); LONGROD=False
SEG=[('F0',[(0,2400),(1.2,2445),(3.5,2600),(11.,2735),(11.6,2775),(12.6,2800),(17.,2805),(18.5,3440),(21.,4001)]),('K3',[(22.2,0),(22.9,0),(23.7,262),(24.1,262),(24.8,350),(25.,380),(26.3,512),(40,515)])]
OFF=[(0,0),(21,0),(21.8,-16),(22.2,-16),(22.9,0),(40,0)]; SETTLE=[]; KEYS=[('blank','K3',13.,14.5,21,21.5,22.3,99)]
def V(x,z,w,y=-60.,dx=0,dz=0): return ((x+dx,y,z+dz),(x,0,z),36*abs(y)/(w*1.25))
CAM=[(0,*V(2.4,1.2,4.2,dx=-6,dz=3)),(3.,*V(2.2,1.0,4.4,dx=-6,dz=3)),(5.,*V(-8,-.5,17,y=-70,dx=-14,dz=9)),(6.3,*V(-20,-3,34,y=-90,dx=-16,dz=12)),(8.5,*V(-41,-28,84,y=-170,dx=-22,dz=22)),(12.8,*V(-40,-28,80,y=-170,dx=-16,dz=20)),(15.,*V(1.6,-1.2,11.5,dx=-9,dz=6)),(21,*V(2.,-1.2,11.5,dx=-8,dz=6))]+[(a+15.5,*r) for a,*r in SL.CAM if 6.9<a<10.]+[(30,(-122,-86,36.6),(-12.4,-12,5),40)]
WORDS=[(-1,1.9,["It pushes a pin."],0),(2.,3.9,["The pin pushes back."],0),(4.1,6.4,["The push runs up the arm."],0),(6.6,9.,["Three joints feel it."],0),(9.1,11.0,["The pin is stuck."],1),(11.3,13.4,["It let go!"],1),(14.3,17.4,["So the cut goes here."],0),(17.7,21.,["Pin by pin, it makes a key."],0),(23.8,99,["It felt its way in."],0)]
ENDLABEL=lambda v:("Opened 1 of 3 locks. Claude Opus 5.6.",ss(v,26.5,26.8))
WL=L(out=.75,inn=.35,bg=.55)
def state(v,r):
    k=looks(v,[(3.5,L(inn=1)),(6.,WL),(13.,WL),(14.6,L(inn=.9,key=.06)),(23.,INL),(24.,OUTL),(26,FARL)]); q=FI.state(3.,r)
    load=ss(v,1.2,2.4)*(1-.86*ss(v,11.1,11.35))*(1-ss(v,13.,14.)); w=lambda a:ss(v,a,a+.35)*load
    lift=[0.]*5; amt=[1.,1.,ss(v,14.6,15.4),ss(v,17.8,18.6),ss(v,18.8,19.8)]
    q.update(st(v,k,dy=.002-14*ss(v,24.3,24.8) if v<24.8 else -1000.,room=ss(v,24.2,24.6),cutaway=1-ss(v,24.3,24.6),live=dict(amt=amt,lift=lift,mv=2 if 14.6<v<17.4 else None,mg=1.)))
    q['ring']={6:2.*w(6.1),4:3.*w(6.9),2:3.*w(7.6)}; q['bead']=(2.4-float(np.interp(v,[2.4,3.6,4.6,6.2],[0,3,11,24])),3.*ss(v,1.9,2.3)*(1-ss(v,5.6,6.2))); return q
