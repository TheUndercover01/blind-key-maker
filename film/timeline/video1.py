"""Video 1, final: horizontal, 27 s. The words on screen, camera and pacing are set here"""
import first2 as ONE
from first2 import *
from pch import PC
LONGROD=False; ONLYSIM=True; RES=(2560,1440)
_t=[0,2.5,5.7,8.3,10.6,12.6,14.6,15.5,17.9,19.6,21.3,26.6]; _v=[0,1.65,3.7,5.35,6.8,8.1,9.4,9.9,11.85,12.75,14.1,18.1]
_w=PC(_t,_v)
def VWARP(t): return float(_w(min(max(t,0),_t[-1])))
END=_t[-1]; N=int(END*FPS)
sd=lambda c,dx,dz=0,k=1.: (c[0],(c[1][0]+dx,c[1][1],c[1][2]+dz),(c[2][0]+dx,c[2][1],c[2][2]+dz),c[3]*k)
def _m(c):
    t=c[0]
    if t<.3: return sd(c,-3.5)
    if t<1.: return sd(c,-6.5)
    if t<9.: return sd(c,-4.6)
    if t<11.2: return sd(c,-4.2)
    if t<12.5: return sd(c,-6.8)
    if t<13.: return sd(c,-7.5,0,1.08)
    return sd(c,-9.,-2.,1.22) if t>13.5 else sd(c,-9.,0,1.05)
CAM=[_m(c) for c in ONE.CAM]
WORDS=[(-1,1.45,["Claude can't see this lock."],0),(1.75,3.3,["It pushes a pin","to feel how far it moves."],0),(3.4,5.9,["Then it shapes a 3D model","of the key to fit that pin."],0),(6.0,9.0,["It does that","for all five pins."],0),(9.9,12.1,["It tries the key."],0),(12.75,14.4,["The door opens."],0),(14.55,99,["78,396 possible keys.",(15.75,"It did it in three tries.")],0)]
def state(v,r):
    q=ONE.state(v,r); u=um(max(v-K,0)) if v>9 else 0
    if u>4.2:      # the door is whole again before it starts to move
        d=.002-14*ss(u,4.22,4.46); q['dy']=-1000. if u>4.70 else min(d,grow(((u-4.40)/.30)**1.4)) if u>4.40 else d
        q['room']=ss(u,4.15,4.42); q['cutaway']=1-ss(u,4.4,4.55)
    return q
print('video1',END,N)
