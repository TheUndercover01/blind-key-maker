"""Video 1, first version: the key takes shape while each pin is pushed, then the door opens"""
from slow import *
import slow as SL
GHOST=False; LONGROD=True; BLANKKEY=5; MORPH=[]; MARK=[]; LABS=[]; TWISTS=[]; ARROWS=[]
T=[1.65,3.7,5.35,6.8,8.1]; DD_=[2.0,1.6,1.4,1.25,1.25]
_p=[(1320,1440,1765,1800),(1800,1880,2285,2360),(2360,2445,2845,2920),(2920,2965,3405,3440),(3440,3525,3925,4000)]
kn=[(0,1320)]
for t,d,(a,b,c,e) in zip(T,DD_,_p): kn+=[(t,a),(t+.18*d,b),(t+.68*d,c),(t+.9*d,e-2)]
K=4.65; SW=9.85
SEG=[('F0',kn+[(SW,4001)]),('K3',[(SW,0),(6.2+K,0),(7.0+K,262),(7.4+K,262),(8.1+K,350),(8.3+K,380),(9.6+K,512),(10.23+K,515),(40,515)])]
OFF=[(0,-4.6),(.35,-4.6),(1.55,0),(9.3,0),(9.8,-16),(5.45+K,-16),(6.15+K,0),(40,0)]; SETTLE=[(9.3,SW)]
SWAP=9.6; KEYS=[('blank','K3',.9,1.6,9.0,9.5,5.4+K,99)]; LIVE=('blank','K3',SWAP)
END=16.6; N=int(END*FPS)
CAM=[c for c in SL.CAM if c[0]<1.0]+[(1.75,(-10.5,-45,5.6),(1.0,0,-.15),103),(3.6,(-8.5,-45,5.0),(1.5,0,-.3),109),(8.6,(-6.5,-45.5,4.7),(2.1,0,-.3),109),(9.9,(-12,-45,6.6),(.1,0,.2),93),(11.0,(-14,-41.5,7.6),(.1,0,1.0),92)]+[(a+K,*r) for a,*r in SL.CAM if 6.9<a<10.]+[(15.5,(-120,-84.5,36),(-12.2,-12,5),40),(17.5,(-122,-86,36.6),(-12.4,-12,5),40)]
WORDS=[(-1,1.45,["Claude can't see this lock."],0),(1.65,3.6,["It feels a pin."],0),(3.75,6.7,["The key changes to match."],0),(6.85,9.3,["One pin, one cut."],0),(9.9,12.1,["It tries the key."],0),(12.75,14.5,["The door opens."],0),(14.65,99,["That was its third try."],0)]
ENDLABEL=lambda v:("Opened 1 of 3 locks. Claude Opus 5.6.",ss(v,14.7,15.0))
def state(v,r):
    u=um(max(v-K,0)) if v>9 else 0
    W_=L(inn=.9,key=.06)
    k=looks(v,[(.5,OUTL),(1.5,W_),(9.4,W_),(10.2,KEYL)]) if v<11 else looks(v-K,[(pm(3.9),KEYL),(pm(4.4),INL),(pm(4.5),INL),(pm(4.95),OUTL),(pm(5.0),OUTL),(pm(5.8),FARL)])
    if v<9: dy=-1000. if v<.4 else -14+14.002*ss(v,.4,1.5); room=1-ss(v,1.0,1.65); fs=4*2**(5*ss(v,.35,1.2)); cu=ss(v,1.3,1.55); la=[0.]*5; lv=0
    else: dy=.002-14*ss(u,4.42,4.88) if u<4.88 else -1000.; room=ss(u,4.3,4.7); fs=64.; cu=1-ss(u,4.6,4.75); la=lamps(v,7.0+K); lv=ss(u,3.92,4.)*(1-ss(u,4.42,4.55))
    amt=[ss(v,t+.1*d,t+.3*d) for t,d in zip(T,DD_)]; pk=[t+.68*d for t,d in zip(T,DD_)]
    lift=[max((r['kp'][i]-LIFT[i])*(1-ss(v,pk[i],pk[i]+.12)),-2.5) if v>T[i]+.1*DD_[i] else 0. for i in range(5)]
    mv=next((i for i in range(4,-1,-1) if T[i]+.1*DD_[i]<=v<T[i]+DD_[i]*1.02),None); mg=0 if mv is None else ss(v,T[mv]+.1*DD_[mv],T[mv]+.2*DD_[mv])*(1-ss(v,T[mv]+.8*DD_[mv],T[mv]+1.*DD_[mv]))
    return st(v,k,dy=dy,room=room,lamps=la,lampvis=lv,fstop=fs,cutaway=cu,live=dict(amt=amt,lift=lift,mv=mv,mg=mg))
print('first',END)
