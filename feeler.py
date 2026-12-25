"""Step 2, last part: the scripted opener working through a feeler held by the Panda, then cutting the key and opening the door with it.
python feeler.py 100 120 --raw     calibration locks: prints the raw height error (used to set OFFSET)
python feeler.py 10 20             test locks
Finds the pins itself. A small motor on the lock holds the turning force. All readings are what a real arm has:
position from joint encoders, force from joint torques, plus the lock motor's angle. Noise as in script.py."""
from arm import *
from script import tick
OFFSET=.26    # mm, how far the tick reads below the true height; see results/feeler-calibration.txt
class ArmRig:
    def __init__(s,seed,sF=.05,sH=.05,sA=.02,record=None,lock=None,**k):
        s.p,s.lift=lock or rnd(seed); s.r=np.random.default_rng(seed+999); s.n=(sF,sH,sA); s.err=door_err_for(seed)
        s.A=Arm(build(s.p,None,s.err,tool='feeler',**k),LOCK+[-SP,0,Z0-2.2*mm],FIRM,record); s.d=s.A.d; s.tq=s.A.m.actuator('tq').id
        s.y=s.yaw=0.; s.x0=-SP; s.x=-SP; s.z=0.; s.T=0.; s.lifts=0
    def go(s,x=None,z=None,T=None,t=.1,rec=10):
        """x along the slot (m, 0 = where the robot thinks pin 1 is), z height (m). Rows: x mm, force N, height mm, lock angle deg."""
        x=s.x if x is None else x; z=s.z if z is None else z; T=s.T if T is None else T; x0,z0,T0=s.x,s.z,s.T; out=[]; F=[]; N=int(t/s.A.dt)
        def target(f):
            f=min(1,f/.9); return LOCK+[x0+(x-x0)*f,s.yat(x0+(x-x0)*f),Z0-2.2*mm+z0+(z-z0)*f],roll_quat(0)
        def each(i):
            s.d.ctrl[s.tq]=T0+(T-T0)*min(1,(i+1)/(N*.9)); F.append(s.A.W[2]-.05*9.81)
            if i%(rec*10)==0:
                P,_=s.A.pose(); e=s.r.normal(size=3)*s.n
                out.append(((P[0]-LOCK[0])/mm,np.mean(F)+e[0],(P[2]-LOCK[2]-Z0+RB)/mm+e[1],np.degrees(s.d.joint('plug').qpos[0])+e[2])); F.clear()
        s.A.track(t,target,each); s.x,s.z,s.T=x,z,T; return np.array(out)
    def yat(s,x): return s.y+s.yaw*(x-s.x0)
    def centre(s):
        """Press lightly on both side walls at two depths; the middle of the slot is halfway between. Uses only joint positions."""
        mid=[]; s.y=s.yaw=0.; X=(-SP,(len(s.p['L'])-1.5)*SP); s.x0=X[0]
        for x in X:
            s.go(x=x,t=max(.3,abs(x-s.x)/.048)); y0=s.y; P=[]
            for e in(2.5*mm,-2.5*mm): s.y=y0+e; s.go(t=.3); s.go(t=.1); P.append(s.A.pose()[0][1]-LOCK[1])
            s.y=(P[0]+P[1])/2; s.go(t=.3); mid.append(s.y)
        s.y=mid[0]; s.yaw=(mid[1]-mid[0])/(X[1]-X[0]); s.go(x=X[0],t=(X[1]-X[0])/.048)
    def lift_pin(s,x,h=13.):
        """Go under x, settle, rise slowly until past first contact, then push up. Returns (slow part, push)."""
        s.lifts+=1; s.go(z=0.); s.go(x=x,t=.25); s.go(t=.25); a=s.go(z=3*mm,t=1.); b=s.go(z=h*mm,t=1.4); s.go(z=0.,t=.4); return a,b
def find_pins(g):
    """Slide along just above the pin tips with no turning force; every pin pushes down once."""
    g.go(z=3*mm,t=.2); o=g.go(x=5.2*SP-SP+4*mm,t=3.,rec=5); x,f=o[:,0],np.convolve(o[:,1],np.ones(7)/7,'same'); on=f>.8; runs=[]
    for i in range(1,len(x)):
        if on[i]:
            if runs and x[i]-runs[-1][-1]<1.5: runs[-1].append(x[i])
            else: runs.append([x[i]])
    g.go(z=0.,t=.2); return np.array([(r[0]+r[-1])/2 for r in runs if r[-1]-r[0]>2])*mm
def touch(o):
    """Resting height of the pin: where the push rises for good to half its steady value (the arm's own wobble makes shorter pushes)."""
    f=np.convolve(o[:,1],np.ones(5)/5,'same')[2:-2]; h=o[2:-2,2]; lo=np.where(f<.5*np.median(f[-12:]))[0]; i=lo[-1]+1 if len(lo) else 0
    return np.median(h[i:i+5])
def decode(g,xs,T=.3,thr=.2,maxl=40):
    g.go(T=T,t=.2); est={}; stalls=0
    while len(est)<len(xs) and g.lifts<maxl and stalls<2:
        n=len(est)
        for i,x in enumerate(xs):
            if i in est or g.lifts>=maxl: continue
            a,b=g.lift_pin(x); step,h=tick(np.vstack([a,b])[:,1:])
            if step>thr: est[i]=h-touch(a)
        stalls+=len(est)==n
    return np.array([est.get(i,np.nan) for i in range(len(xs))])
def one(s):
    g=ArmRig(s); xs=find_pins(g); r=dict(seed=s,pins=len(xs),x=(xs/mm).round(1).tolist(),lifts=0,door=0.)
    if len(xs)!=5: return r
    h=decode(g,xs); r.update(raw=(h-g.lift/mm).round(2).tolist(),lifts=g.lifts,force=g.A.contact)
    if np.isfinite(h).all() and '--raw' not in sys.argv: r.update(attempt(g.p,Z0+(h+OFFSET)*mm+AIM,door_err=g.err))
    return r
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    with Pool() as P: rs=P.map(one,range(lo,hi),chunksize=1)
    for r in rs: print(f"lock {r['seed']}: found {r['pins']} pins at {r['x']}, height error before offset {r.get('raw')}, {r['lifts']} lifts, door {r['door']:.0f} deg {'OPEN' if r['door']>20 else 'SHUT'}")
    a=np.array([v for r in rs for v in r.get('raw',[])]); print(f'pins counted right {sum(r["pins"]==5 for r in rs)} of {hi-lo}; pins that ticked {np.isfinite(a).sum()} of {len(a)}; raw error median {np.nanmedian(a):.3f}, 5-95% {np.nanpercentile(a,[5,95]).round(2)}')
    if '--raw' not in sys.argv: print(f"script opened the door {sum(r['door']>20 for r in rs)} of {hi-lo}")
