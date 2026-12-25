"""The scripted lock opener: the expert score a model is compared with.
python script.py 10 15           pin positions given
python script.py 10 15 --blind   finds the pins first by sliding the probe along
add --spool for one spool pin"""
import sys
from lock import *
OFFSET=.34   # mm. The tick shows up a little below the true shear height. Median error on locks 0-9; never refit on test locks.
class Rig:
    """Everything a player can do: set plug tension, move the probe. Everything a player can read: noisy force, height, plug angle."""
    def __init__(s,seed,spool=False,sF=.05,sH=.05,sA=.02,**k):
        s.p,s.lift=rnd(seed); s.r=np.random.default_rng(seed+999)        # s.lift is the hidden answer: only for scoring
        s.sp={int(s.r.integers(5))} if spool else set()
        s.m=make(**s.p,mode='probe',spool=s.sp,stop=True,**k); s.d=mujoco.MjData(s.m); s.n=(sF,sH,sA)
        q=lambda j:s.m.joint(j).qposadr[0]; s.a,s.z,s.x=q('plug'),q('pz'),q('px')
        s.cz=s.cx=s.T=0; s.lifts=0; s.kp=s.m.actuator('pz').gainprm[0]; s.off=1.0*mm
    def go(s,x=None,z=None,T=None,t=.1,rec=10):
        """Move smoothly to probe position x, height z, tension T over t seconds.
        Returns rows of (force N, height mm above the resting pin tips, plug angle deg), one per rec ms."""
        x=s.cx if x is None else x; z=s.cz if z is None else z; T=s.T if T is None else T
        dt=s.m.opt.timestep; N=int(t/dt); every=int(rec*1e-3/dt); out=[]; F=[]; x0,z0,T0=s.cx,s.cz,s.T
        for i in range(N):
            f=min(1,(i+1)/(N*.9)); s.d.ctrl[:]=T0+(T-T0)*f,x0+(x-x0)*f,z0+(z-z0)*f
            mujoco.mj_step(s.m,s.d); F.append(s.kp*(s.d.ctrl[2]-s.d.qpos[s.z])-.1*9.81)
            if i%every==0:
                q=s.d.qpos; e=s.r.normal(size=3)*s.n
                out.append((np.mean(F)+e[0],(q[s.z]-s.off)/mm+e[1],np.degrees(q[s.a])+e[2])); F=[]
        s.cx,s.cz,s.T=x,z,T; return np.array(out)
    def lift_pin(s,x,h=12.):
        """Drop the probe, go under x (probe coordinate, metres), push up."""
        s.lifts+=1; s.go(z=-.5*mm); s.go(x=x,t=.15); o=s.go(z=(h+1)*mm,t=.8); s.go(z=-.5*mm); return o
def tick(o,w=5,thr=.15):
    """First lasting step in plug angle during a lift: (largest step in deg, height in mm where it starts)."""
    a=o[:,2]; k=np.array([np.median(a[i:i+w])-np.median(a[i-w:i]) for i in range(w,len(a)-w)])
    j=int(np.argmax(k>max(thr,.6*min(k.max(),.6)))); return k.max(),o[j+w,1]
def find_pins(g):
    """Slide the probe along just above the resting pin tips, no tension. Each pin pushes down on it once."""
    a,b,t=.2*SP,6.3*SP,2.; g.go(z=2*mm,x=a,t=.2); o=g.go(x=b,t=t,rec=5); n=int(len(o)*.9); x=np.linspace(a,b,n)
    on=(o[:n,0]>1).astype(int); on=np.array([np.median(on[max(0,i-3):i+4])>.5 for i in range(n)]).astype(int)
    st=np.where(np.diff(on)==1)[0]; en=np.where(np.diff(on)==-1)[0]; runs=[]
    for i,j in zip(x[st],x[en]):
        if runs and i-runs[-1][1]<2*mm: runs[-1][1]=j      # one bump split by noise
        else: runs.append([i,j])
    return np.array([(i+j)/2 for i,j in runs])-.9*mm       # the probe trails its command by about 0.9 mm
def decode(g,xs,T=.3,thr=.2,maxl=40):
    """Hold tension. Lift every unset pin in turn. When the plug ticks, that pin is set: note its height. Repeat until all are set."""
    g.go(T=T,t=.2); est={}; stalls=0
    while len(est)<len(xs) and g.lifts<maxl and stalls<2:
        before=len(est)
        for i,x in enumerate(xs):
            if i in est or g.lifts>=maxl: continue
            step,h=tick(g.lift_pin(x))
            if step>thr: est[i]=h+OFFSET
        stalls+=len(est)==before
    return np.array([est.get(i,np.nan) for i in range(len(xs))])
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); won=0
    for s in range(lo,hi):
        g=Rig(s,spool='--spool' in sys.argv); xs=find_pins(g) if '--blind' in sys.argv else (np.arange(5)+1)*SP
        if len(xs)!=5: print(f'lock {s}: found {len(xs)} pins, really 5, FAIL',flush=True); continue
        h=decode(g,xs); ang=try_key(g.p,Z0+np.nan_to_num(h,nan=0)*mm+AIM) if np.isfinite(h).all() else 0
        won+=ang>89; print(f'lock {s}: height error mm {(h-g.lift/mm).round(2).tolist()}, {g.lifts} lifts, plug {ang:.0f} deg, {"OPEN" if ang>89 else "FAIL"}',flush=True)
    print(f'opened {won} of {hi-lo}')
