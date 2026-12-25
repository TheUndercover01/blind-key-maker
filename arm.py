"""Step 2: a Franka Panda (mujoco_menagerie, Apache-2.0) puts a free key into the lock in a hinged door and turns it.
python arm.py 10           pass test: 10 correct keys, 10 wrong keys
The robot is told where the door is (LOCK); the door is really placed with a small random error it does not know.
The arm is torque controlled: the hand behaves like a damped spring with a cap on force (Cartesian impedance control).
The tool is welded to the hand while held: a stand-in for a grasp. Arm collisions are off; only lock contacts are simulated."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys, numpy as np, mujoco
from multiprocessing import Pool
from lock2 import *
HERE=os.path.dirname(os.path.abspath(__file__))
PANDA=os.path.join(HERE,'third_party/menagerie/franka_emika_panda/panda.xml')
LOCK=np.array([.70,0.,.75])          # where the robot thinks the first pin is on the plug axis (world); plug axis along +x
TCP=.1034                            # fingertip centre, metres along the hand axis
ARMJ=[f'panda/joint{i}' for i in range(1,8)]
TAUMAX=np.array([87,87,87,87,12,12,12.])
Q_SEED=np.array([0,-.2,0,-2.0,0,3.3,.785])
GRIP_Q=[0,np.sqrt(.5),0,np.sqrt(.5)] # tool x = hand z, tool y = -hand y, tool z = hand x
# hand stiffness (N/m, Nm/rad), damping, and force caps, along x y z then about x y z
SOFT=dict(K=[3000,1000,1000,10,20,20],D=[220,130,130,2,4,4],cap=[40,30,30,2,3,3])      # key
HOLD=dict(K=[3000,3000,3000,10,30,30],D=[220,220,220,2,5,5],cap=[60,30,30,2,3,3])       # key, arm with joint friction: firmer up-down and sideways so it does not sag
FIRM=dict(K=[3000,3000,3000,50,150,50],D=[220,220,220,5,9,5],cap=[30,30,40,5,10,5])    # feeler

def build(p,cuts=None,door_err=(0,0,0,0,0),tool='key',post=False,jfric=None,**k):
    """post: draw a door post around the strike (looks only, for pictures). door_err: (dy m, dz m, rx, ry, rz rad), how far the door really is from where the robot thinks."""
    dy,dz,rx,ry,rz=door_err
    xml=make(**p,keycuts=None if cuts is None else np.asarray(cuts),mode='hand',arm=True,ret='xml',tool=tool,stop=tool=='feeler',
             door=dict(pos=LOCK+[0,dy,dz],euler=(rx,ry,rz)),**k)
    sp=mujoco.MjSpec.from_string(xml); arm=mujoco.MjSpec.from_file(PANDA)
    for g in arm.geoms: g.contype=0; g.conaffinity=0
    for b in arm.bodies: b.gravcomp=1                              # the Panda controller compensates its own weight
    for i in range(7):                                             # plain torque motors with the Panda's torque limits
        a=arm.actuator(f'actuator{i+1}'); t=TAUMAX[i]
        a.gainprm[0]=1; a.biasprm[:3]=0; a.ctrlrange=[-t,t]; a.forcerange=[-t,t]
    grip=[-Z0,0,TCP+FR+15*mm] if tool=='key' else [HK,0,TCP-FH]    # tool origin in the hand frame
    arm.body('hand').add_site(name='tool',pos=grip,quat=GRIP_Q)
    if jfric is not None:                                          # dry friction in the arm's joints, Nm
        for i,f in enumerate(jfric): arm.joint(f'joint{i+1}').frictionloss=f
    if post: sp.worldbody.add_geom(name='post',type=mujoco.mjtGeom.mjGEOM_BOX,pos=LOCK+[.05,.102,.025],size=[.055,.034,.44],rgba=[.80,.78,.74,1],contype=0,conaffinity=0,mass=0)
    sp.worldbody.add_frame().attach_body(arm.body('link0'),'panda/','')
    e=sp.add_equality(); e.name='grip'; e.type=mujoco.mjtEq.mjEQ_WELD; e.objtype=mujoco.mjtObj.mjOBJ_BODY
    e.name1='panda/hand'; e.name2='key'; e.solref=[WELD,1]; e.solimp=[.99,.999,.001,.5,2]
    dat=np.zeros(12); dat[3:6]=grip; dat[6:10]=GRIP_Q; dat[10]=1; e.data=dat
    return sp.compile()

def roll_quat(th):
    q=np.zeros(4); mujoco.mju_axisAngle2Quat(q,np.array([-1.,0,0]),th); return q
def rot_err(a,b):
    """Rotation vector (world) that takes orientation b to a."""
    n=np.zeros(4); e=np.zeros(4); r=np.zeros(3); mujoco.mju_negQuat(n,b); mujoco.mju_mulQuat(e,a,n); mujoco.mju_quat2Vel(r,e,1); return r

class Arm:
    """The arm holding a tool. `track` moves the hand; everything it senses comes from joint positions and torques."""
    def __init__(s,m,start,gains,record=None):
        s.m=m; s.d=d=mujoco.MjData(m); s.g={k:np.array(v,float) for k,v in gains.items()}; s.record=record
        s.sid=m.site('panda/tool').id; s.kb=m.body('key').id; s.db=m.body('door').id
        J=[m.joint(j) for j in ARMJ]; s.qa=np.array([j.qposadr[0] for j in J]); s.va=np.array([j.dofadr[0] for j in J])
        s.lo=np.array([j.range[0] for j in J]); s.hi=np.array([j.range[1] for j in J])
        s.act=[m.actuator(f'panda/actuator{i}').id for i in range(1,8)]; s.jp=np.zeros((3,m.nv)); s.jr=np.zeros((3,m.nv))
        s.contact=0.; s.W=np.zeros(6)
        q=Q_SEED.copy()
        for _ in range(300):                                       # inverse kinematics for the start pose only
            d.qpos[s.qa]=q; mujoco.mj_kinematics(m,d); mujoco.mj_comPos(m,d); P,Q=s.pose(); J=s.jac()
            q=np.clip(q+J.T@np.linalg.solve(J@J.T+1e-6*np.eye(6),np.r_[start-P,rot_err(roll_quat(0),Q)]),s.lo,s.hi)
        assert np.linalg.norm(start-P)<1e-5,'start pose out of reach'
        s.q0=q; d.qpos[s.qa]=q; d.ctrl[m.actuator('panda/actuator8').id]=255*3*mm/.04
        for j in('panda/finger_joint1','panda/finger_joint2'): d.qpos[m.joint(j).qposadr[0]]=3*mm
        mujoco.mj_kinematics(m,d); a=m.joint('key').qposadr[0]; P,Q=s.pose(); d.qpos[a:a+3]=P; d.qpos[a+3:a+7]=Q; mujoco.mj_forward(m,d)
        s.last=P.copy(); s.dt=m.opt.timestep
    def pose(s):
        q=np.zeros(4); mujoco.mju_mat2Quat(q,s.d.site_xmat[s.sid]); return s.d.site_xpos[s.sid].copy(),q
    def jac(s): mujoco.mj_jacSite(s.m,s.d,s.jp,s.jr,s.sid); return np.vstack([s.jp,s.jr])[:,s.va]
    def track(s,T,target,each=None):
        """target(fraction) -> position, orientation. Torques are updated every ms. each(): called every step after physics."""
        m,d=s.m,s.d; N=int(T/s.dt); cf=np.zeros(6)
        for i in range(N):
            if i%10==0:
                pos,quat=target(i/N); P,Q=s.pose(); J=s.jac(); qd=d.qvel[s.va]; v=-(J@qd); v[:3]+=(pos-s.last)/(10*s.dt); s.last=np.array(pos)
                w=np.clip(s.g['K']*np.r_[pos-P,rot_err(quat,Q)]+s.g['D']*v,-s.g['cap'],s.g['cap']); s.W=w
                null=np.eye(7)-J.T@np.linalg.pinv(J.T)
                d.ctrl[s.act]=J.T@w+null@(10*(s.q0-d.qpos[s.qa])-3*qd)
            mujoco.mj_step(m,d)
            if i%20==0:
                for c in range(d.ncon):
                    if s.kb in m.geom_bodyid[d.contact[c].geom]: mujoco.mj_contactForce(m,d,c,cf); s.contact=max(s.contact,cf[0])
            if each: each(i)
            if s.record is not None and int(round(d.time/s.dt))%100==0: s.record.append(d.qpos.copy())

def attempt(p,cuts,door_err=(0,)*5,t_in=2.4,t_turn=1.,t_door=1.5,record=None,hook=None,gains=None,**k):
    """hook(arm, run): called for the turning move, so that the caller can sample the torques while run() runs."""
    INS_=INS+(len(p['L'])-5)*SP; m=build(p,cuts,door_err,**k); A=Arm(m,LOCK+[-INS_,0,0],gains or SOFT,record); d=A.d; deg=lambda j:float(np.degrees(d.joint(j).qpos[0]))
    end=INS_+12*mm; t_in+=(INS_-INS)/(45*mm); at=lambda x,th=0.:(LOCK+[-INS_+x,0,0],roll_quat(th)); full=np.radians(100)
    A.track(t_in,lambda f:at(min(end,f*t_in*45*mm)))                     # push until the shoulder stops it
    R=d.xmat[A.db].reshape(3,3); out=dict(short=float(-(R.T@(d.xpos[A.kb]-d.xpos[A.db]))[0]/mm))
    turn=lambda:A.track(t_turn,lambda f:at(end,min(1,f/.8)*full))
    hook(A,turn) if hook else turn()
    out.update(angle=deg('plug'),bolt=float(d.joint('bolt').qpos[0]/mm))
    d.eq_active[m.equality('grip').id]=0; x=A.pose()[0][0]-LOCK[0]+INS_   # let go, back the hand off
    A.track(t_door,lambda f:at(x-min(1,f/.3)*40*mm,full))
    out.update(door=deg('door'),peak_contact=A.contact); return out

def door_err_for(seed,scale=1.):
    r=np.random.default_rng(seed+7000)
    return tuple(np.r_[r.uniform(-1,1,2)*1*mm, r.uniform(-1,1,3)*np.radians(.5)]*scale)
def job(a):
    s,pin,err=a; p,lift=rnd(s); r=attempt(p,Z0+lift+AIM+np.eye(5)[pin]*err*mm,door_err=door_err_for(s)); return dict(r,seed=s,pin=pin,err=err)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 10
    with Pool() as P: rs=P.map(job,[(s,0,0) for s in range(n)]+[(s,s%5,1 if s%2==0 else -1) for s in range(n)],chunksize=1)
    for r in rs: print(f"lock {r['seed']:2d} "+('correct key  ' if r['err']==0 else f"pin {r['pin']} {r['err']:+d} mm")+' '+', '.join(f'{k} {v:.1f}' for k,v in r.items() if k not in('seed','pin','err'))+(' OPEN' if r['door']>20 else ' SHUT'))
    ng=sum(r['door']>20 for r in rs[:n]); nw=sum(r['door']>20 for r in rs[n:])
    print(f"correct key opened the door {ng} of {n} (want all)\nwrong key opened the door {nw} of {n} (want 0)\n{'PASS' if ng==n and nw==0 else 'FAIL'}")
