"""Step 1 test: a free key held by a simple hand goes into the real slot and turns the plug by itself.
python keytest.py            full pass test (20 correct keys, 40 keys with one tooth 1 mm off)
"""
import sys, numpy as np, mujoco
from multiprocessing import Pool
from lock2 import *

HJ=['hx','hy','hz','hr','hp','hw']

def insert_turn(p,cuts,tmax=1.,mis=(0,0,0,0,0),t_in=1.,t_turn=1.,t_door=1.5,record=None,**k):
    """mis: hand misalignment (y m, z m, roll rad, pitch rad, yaw rad), held for the whole attempt.
    Returns dict: plug angle (deg), how far short of seated the key stopped (mm), peak push force (N), peak turn torque (Nm)."""
    m=make(**p,keycuts=np.asarray(cuts),mode='hand',tmax=tmax,**k); d=mujoco.MjData(m)
    dy,dz,rx,ry,rz=mis; q0=dict(hx=0,hy=dy,hz=dz,hr=rx,hp=ry,hw=rz)
    adr={j:m.joint(j).qposadr[0] for j in HJ}; act={j:m.actuator(j).id for j in HJ}
    for j in HJ: d.qpos[adr[j]]=q0[j]; d.ctrl[act[j]]=q0[j]
    mujoco.mj_kinematics(m,d); kq=m.joint('key').qposadr[0]; b=m.body('hw').id
    d.qpos[kq:kq+3]=d.xpos[b]; d.qpos[kq+3:kq+7]=d.xquat[b]; mujoco.mj_forward(m,d)
    a=m.joint('plug').qposadr[0]; dt=m.opt.timestep; kb=m.body('key').id
    fx=fr=0.; goal=INS+5*mm   # aim past the seat: the shoulder stops the key
    def step():
        nonlocal fx,fr
        mujoco.mj_step(m,d); fx=max(fx,abs(d.actuator_force[act['hx']])); fr=max(fr,abs(d.actuator_force[act['hr']]))
        if record is not None and int(round(d.time/dt))%100==0: record.append(d.qpos.copy())
    for s in range(int(t_in/dt)):
        d.ctrl[act['hx']]=min(1,s*dt/(t_in*.8))*goal; step()
    for s in range(int(.3/dt)): step()
    short=(-d.xpos[kb][0])/mm                    # key frame sits at x=0 when fully seated
    fx_in=fx
    for s in range(int(t_turn/dt)):
        d.ctrl[act['hr']]=rx+min(1,s*dt/(t_turn*.8))*np.radians(100); step()
        if d.qpos[a]>np.pi/2: break
    for s in range(int(.2/dt)):
        step()
        if d.qpos[a]>np.pi/2: break
    out=dict(angle=float(np.degrees(d.qpos[a])),short=float(short),push=float(fx_in),torque=float(fr))
    if m.njnt and 'door' in [m.joint(i).name for i in range(m.njnt)]:
        dj=m.joint('door').qposadr[0]; bj=m.joint('bolt').qposadr[0]; rel=None
        out['door_before_release']=float(np.degrees(d.qpos[dj]))
        d.eq_active[0]=0                                     # the hand lets go of the key
        for s in range(int(t_door/dt)): step()
        out.update(door=float(np.degrees(d.qpos[dj])),bolt=float(d.qpos[bj]/mm),angle_end=float(np.degrees(d.qpos[a])))
    return out

def mis_for(seed,scale=1.):
    r=np.random.default_rng(seed+5000)
    return tuple(np.r_[r.uniform(-1,1,2)*1*mm, r.uniform(-1,1,3)*np.radians(1)]*scale)

def job(a):
    seed,pin,err,T=a; p,lift=rnd(seed); cuts=Z0+lift+AIM+np.eye(5)[pin]*err*mm
    r=insert_turn(p,cuts,tmax=T,mis=mis_for(seed)); r.update(seed=seed,pin=pin,err=err,T=T); return r

if __name__=='__main__':
    good_seeds=range(20)
    bad=[(s,s%5,e,T) for s in range(10) for e in(1,-1) for T in(1.,10.)]
    with Pool() as pool:
        g=pool.map(job,[(s,0,0,1.) for s in good_seeds]); w=pool.map(job,bad)
    for r in g: print(f"lock {r['seed']:2d} correct: plug {r['angle']:6.1f} deg, short {r['short']:+.2f} mm, push {r['push']:.1f} N, torque {r['torque']:.2f} Nm")
    for r in w: print(f"lock {r['seed']:2d} pin {r['pin']} {r['err']:+.0f} mm @ {r['T']:.0f} Nm: plug {r['angle']:6.1f} deg, short {r['short']:+.2f} mm")
    ng=sum(r['angle']>89 for r in g); nw=sum(r['angle']>89 for r in w)
    print(f'correct key opened {ng} of {len(g)} (want all)\none tooth 1 mm off opened {nw} of {len(w)} (want 0)')
    print('PASS' if ng==len(g) and nw==0 else 'FAIL')
