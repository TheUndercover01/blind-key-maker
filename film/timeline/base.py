"""Shared pieces: easing, light presets, and the state of the scene at one moment"""
import numpy as np
FPS=60
def ss(t,a=None,b=None):
    if a is None: x=np.clip(t,0,1)
    else: x=np.clip((t-a)/(b-a),0,1)
    return float(x*x*(3-2*x))
def win(t,a,b,c,d): return ss(t,a,b)*(1-ss(t,c,d))
def L(out=0,inn=0,key=0,far=0,warm=None,bg=.5): return np.array([out,inn,key,far,far if warm is None else warm,bg],float)
OUTL=L(out=1); INL=L(inn=1); KEYL=L(inn=1,key=1); FARL=L(far=1,bg=.7); LIT=L(far=.8,bg=.56); DARK=L(far=.12,bg=.084); ENDD=L(far=.12,warm=1.3,bg=.084)
def looks(v,kn):
    if v<=kn[0][0]: return kn[0][1]
    for (a,x),(b,y) in zip(kn,kn[1:]):
        if v<=b: return x+(y-x)*ss(v,a,b)
    return kn[-1][1]
def st(v,look,**k):
    q=dict(dy=-1000.,room=1.,door=1.,half=1.,pins=[1.]*5,pglow=[0.]*5,light=dict(zip(('out','in','key','far'),look[:4])),warm=look[4],bg=look[5],lamps=[0.]*5,lampvis=0.,tip=0.,pulse=(-1,.2),nerve=0.,motor=[.1]*7,ghost=None,fstop=64.,beyond=1.,dark=0.,cutaway=0.); q.update(k); return q
def lamps(v,t0,step=.06): return [ss(v,t0+step*i,t0+step*i+.08) for i in range(5)]
LIFT=[4.7,7.9,7.0,5.9,8.2]
POKE=[(0,1800),(.08,1880),(.3,2285),(.36,2360),(.44,2445),(.66,2845),(.72,2920),(.8,2965),(1.02,3405),(1.08,3440),(1.16,3525),(1.38,3925),(1.45,4000)]
ENDTXT="Opened with its third key. 1 of 3 locks. Claude Opus 5.6."
OUTCAM=lambda a:[(a,(-16.5,-38.5,8.6),(-.3,0,1.2),88),(a+.6,(-36,-36,15),(-5,-1.5,1.8),55),(a+1.2,(-88,-65,28),(-9.5,-8,4),41.5)]
CX0=.04
