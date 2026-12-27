"""Video 2, final: horizontal, 34 s. The words on screen, camera and pacing are set here"""
import click as ONE
from click import *
RES=(2560,1440)
WORDS=[(-1,3.9,["This is how people pick a lock."],0)]+[w for w in ONE.WORDS if w[0]>4.5]
WORDS=[(a,28.55 if b==28.900000000000002 else b,*r) for a,b,*r in WORDS]
sd=lambda c,dx,dz=0,k=1.: (c[0],(c[1][0]+dx,c[1][1],c[1][2]+dz),(c[2][0]+dx,c[2][1],c[2][2]+dz),c[3]*k)
def _m(c):
    t=c[0]
    if t<5: return c
    if t<11: return sd(c,-1.4)
    if t<19: return c
    if t<29.8: return sd(c,-3.)
    return sd(c,-9.,-2.,1.22)
CAM=[_m(c) for c in ONE.CAM]
print('video2',N,WORDS)
