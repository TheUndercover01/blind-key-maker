"""The machine the player works through. The only sensor reading that leaves it is the arm's 7 joint torques.
Heights and positions the player uses are the ones it commands. Never returned: lock angle, measured height, contact forces, pin states."""
from arm import *
from feeler import ArmRig
X0P=15.      # player's position 0 is 15 mm in front of the first pin (never told)
Z0P=1.       # player's height 0 = commanded height at which the ball's top is level with the resting pin tips if the door were exactly in place
NT=.05       # Nm, noise on every torque sample (100 samples a second)
CUT=.28      # mm, every key is cut this much higher than asked, the same for everyone: .20 because the click reads low through the arm (40 practice locks, results/step3-calibration.txt) + .08, the middle of the working window (-.15 to +.33)
VZ=3.5; VX=20.
MAXS,MAXP,MAXK=3,20,3
PMAX,HMAX,SMAX,KMAX=70.,12.,4.,9.     # ranges: position, push height, slide height, key height
if REAL:     # the engineered lock: keys are cut exactly as asked, more pushes, wider ranges
    X0P=22.; CUT=0.; MAXP=35; PMAX,HMAX,SMAX,KMAX=85.,18.,4.,12.
JF=[.3,.3,.3,.3,.15,.15,.15]     # Nm, dry friction in the arm's joints (hard version)
class Machine:
    def __init__(s,seed,hard=False):
        """hard: trick pins, 4 to 6 pins in 6 chambers, zigzag keyway, friction and drift in the arm's joints."""
        hard=hard or REAL; s.hard=hard; s.nt=NT*(2 if hard else 1); s.drift=np.zeros(7); s.seed=seed; s.rec=[]; s.r=np.random.default_rng(seed+31337); s.fresh(); s.log=[]
    def fresh(s):
        """Feeler back in the hand; the lock's motor is off and everything in the lock has sprung back."""
        q=[]; s.rec.append(('feeler',q)); s.g=ArmRig(s.seed,record=q,**(dict(lock=(rnd_real if REAL else rnd_hard)(s.seed),jfric=JF) if s.hard else {})); s.g.go(z=-.5*mm,t=.3)
        if s.hard: s.g.centre()
    def sense(s,T,f,n):
        """Run f() while sampling the joint torques; mean per time bin, n bins."""
        A=s.g.A if T is None else T; out=[]; buf=[]; old=A.track
        def track(t,target,each=None):
            def e2(i):
                if each: each(i)
                if i%10==0: buf.append(A.d.ctrl[A.act].copy())       # a real torque sensor averages over its 10 ms sample
                if i%100==99: out.append(np.mean(buf,0)+s.r.normal(size=7)*s.nt+s.drift); buf.clear()
            old(t,target,e2)
        if s.hard: s.drift=.8*s.drift+s.r.normal(size=7)*.1     # torque sensors wander a little between moves
        A.track=track
        try: f()
        finally: A.track=old
        return np.array([b.mean(0) for b in np.array_split(np.array(out),n)])
    def ramp(s,axis,a,b,v,dz):
        """Move at a constant speed. Rows: commanded value at the middle of the bin, then 7 torques."""
        n=max(1,round(abs(b-a)/dz)); g=s.g; T=abs(b-a)/v
        def f():
            x0,z0=g.x,g.z
            def target(q):
                w=(a+(b-a)*q)*mm; x,z=(w,z0) if axis=='x' else (x0,w); return LOCK+[x,g.yat(x),Z0-2.2*mm+z],roll_quat(0)
            g.A.track(T,target,lambda i:None)
        t=s.sense(None,f,n); 
        if axis=='x': g.x=b*mm
        else: g.z=b*mm
        return np.c_[a+(b-a)*(np.arange(n)+.5)/n,t]
    def goto(s,x):
        g=s.g; g.go(z=-.5*mm,t=.4); g.go(x=x*mm,t=max(.25,abs(x-g.x/mm)/48)); g.go(t=.25)
    def slide(s,height,a,b):
        s.goto(a-X0P); s.g.go(z=(height+Z0P)*mm,t=.3); s.g.go(t=.15); o=s.ramp('x',a-X0P,b-X0P,VX,1.); s.g.go(z=-.5*mm,t=.4); o[:,0]+=X0P; return o
    def push(s,pos,height,T):
        s.goto(pos-X0P); s.g.go(T=T,t=.2); s.g.go(t=.1); o=s.ramp('z',-.5,height+Z0P,VZ,.1); s.g.go(z=-.5*mm,t=.4); o[:,0]-=Z0P; return o
    def try_key(s,pos,h):
        o=np.argsort(pos); x=(np.array(pos,float)[o]-X0P)*mm; c=Z0+(np.array(h,float)[o]+CUT)*mm; q=[]
        if s.hard: on=(x>=-2*mm)&(x<=(len(s.g.p['L'])-1)*SP+2*mm); x,c=x[on],c[on]     # cuts that would miss the blade do nothing
        if not len(x): x,c=np.array([0.]),np.array([KTOP])
        s.rec.append(('key',q,x.tolist(),c.tolist()))
        tr=[]; r=attempt(s.g.p,c,door_err=s.g.err,record=q,keyx=x,**(dict(jfric=JF,gains=HOLD) if s.hard else {}),hook=lambda A,f:tr.append(s.sense(A,f,20))); s.fresh(); return tr[0],r
