"""Macro (3x) pin-tumbler lock in MuJoCo. Units SI. Plug axis = x, pins along z.
Nothing about 'set' or 'unlocked' is coded: blocking comes only from contact geometry."""
import numpy as np, mujoco
mm=1e-3
AIM=.15*mm   # aim the key this much above the shear height: the middle of the working window
# R plug radius, GAP plug-to-housing gap, RP pin radius, CH key-pin chamfer, DC driver chamfer, SP pin spacing, TH half slice
# DC must stay smaller than the step between pin clearances, or set drivers slide back in and picking fails
R=18*mm; GAP=0.30*mm; RH=R+GAP; RP=4*mm; CH=0.35*mm; DC=0.10*mm; SP=12*mm; TH=5*mm
ZC=np.sqrt(R**2-RP**2)          # top corner of plug bore = shear height
Z0=ZC-16*mm                     # tip height of every key pin at rest (nothing to read here)
def hull(p): return ' '.join('%.7f'%v for v in np.asarray(p).ravel())
def prism(poly,x0,x1): return [(x,y,z) for x in(x0,x1) for y,z in poly]
def lathe(rings,n=24):
    return [(r*np.cos(a),r*np.sin(a),z) for r,z in rings for a in np.arange(n)*2*np.pi/n]
def make(L,tol,preload,spool=None,keycuts=None,mode='key',mu=0.2,dt=1e-4,ks=150.,chamfer=CH,kp=2000.,spools=1.2*mm,stop=False):
    """L key-pin lengths, tol bore clearance per pin, preload spring N at rest,
    spool: index set of spool drivers. keycuts: key height under each pin (metres, same frame as Z0).
    mode: 'key' puts a key on a rail in front of the plug, 'probe' puts a feeler ball under the pins.
    stop: block the plug at 0.1 rad (5.7 deg) so that feeling the pins cannot open the lock."""
    n=len(L); spool=spool or set(); mesh=[];hs=[];pl=[];pins=[];pairs=[]
    def M(name,v): mesh.append(f'<mesh name="{name}" vertex="{hull(v)}"/>')
    def G(name,cls='',extra=''): return f'<geom name="{name}" type="mesh" mesh="{name}" {extra}/>'
    for i in range(n):
        x=i*SP; b=RP+tol[i]
        for s,sg in(('p',1),('m',-1)):
            a0=np.arccos(b/R); an=np.linspace(-a0,a0,41)
            M(f'plug{i}{s}',prism([(sg*R*np.cos(a),R*np.sin(a)) for a in an],x-TH,x+TH)); pl.append(G(f'plug{i}{s}'))
            y0=RP+1.0*mm; an=[np.arcsin(y0/RH)]+list(np.radians(np.arange(18,112,6)))
            for j in range(len(an)-1):
                q=[(sg*r*np.sin(a),r*np.cos(a)) for a in an[j:j+2] for r in(RH,)]
                # flat tile chord would intrude; push out to stay >= RH
                f=1/np.cos((an[j+1]-an[j])/2); q=[(y*f,z*f) for y,z in q]
                if j==0: q[0]=(sg*y0,np.sqrt(RH**2-y0**2)); 
                o=[(sg*(RH+6*mm)*np.sin(a),(RH+6*mm)*np.cos(a)) for a in an[j:j+2]]
                if j==0:o[0]=(sg*y0,RH+6*mm)
                nm=f'hs{i}{s}{j}'; M(nm,prism(q+o,x-TH,x+TH)); hs.append(G(nm)); pairs.append((f'kp{i}',nm))
            pairs.append((f'dr{i}',f'plug{i}{s}'))
        # key pin: cone tip, chamfered top; origin at tip
        M(f'kp{i}',lathe([(1*mm,0),(RP-.1*mm,3*mm-.1*mm),(RP,3*mm),(RP,L[i]-chamfer),(RP-chamfer,L[i])]))
        pl.append(f'<body name="kp{i}" pos="{x} 0 {Z0}"><joint name="kp{i}" type="slide" axis="0 0 1" limited="true" range="0 .02" damping=".3" solreflimit="{3*dt} 1" solimplimit=".98 .999 .00002"/><inertial pos="0 0 0" mass=".008" diaginertia="1e-6 1e-6 1e-6"/>{G(f"kp{i}")}</body>')
        D=14*mm; z=Z0+L[i]
        if i in spool:
            w=spools; parts=[[(RP-DC,0),(RP,DC),(RP,1.5*mm)],[(RP-w,1.5*mm),(RP-w,7*mm)],[(RP,7*mm),(RP,D)]]
        else: parts=[[(RP-DC,0),(RP,DC),(RP,D)]]
        gs=''
        for k,p in enumerate(parts):
            nm=f'dr{i}' if k==0 else f'dr{i}_{k}'; M(nm,lathe(p)); gs+=G(nm)
            if k: pairs+= [(nm,f'plug{i}p'),(nm,f'plug{i}m')]
        pins.append(f'<body name="dr{i}" pos="{x} 0 {z}"><joint name="dr{i}" type="slide" axis="0 0 1" damping=".3" stiffness="{ks}" springref="{-preload[i]/ks}"/><inertial pos="0 0 0" mass=".008" diaginertia="1e-6 1e-6 1e-6"/>{gs}</body>')
        pairs.append((f'dr{i}',f'kp{i}'))
    act='<motor name="tq" joint="plug"/>'; extra=''
    if mode=='key':
        pts=[(-9*mm,Z0-1.5*mm)]
        # nose is at +x end (key inserted toward +x)
        for i in range(n): pts+= [(i*SP-1.5*mm,keycuts[i]),(i*SP+1.5*mm,keycuts[i])]
        pts=pts[1:]; pts=[(-30*mm,keycuts[0])]+pts; pts.append((pts[-1][0]+ (pts[-1][1]-(Z0-1.5*mm))*1.3,Z0-1.5*mm))
        kg=''
        for j in range(len(pts)-1):
            (xa,za),(xb,zb)=pts[j:j+2]; zb0=Z0-3*mm
            M(f'key{j}',[(x,y,z) for y in(-1.8*mm,1.8*mm) for x,z in((xa,za),(xb,zb),(xa,zb0),(xb,zb0))]); kg+=G(f'key{j}')
            pairs+=[(f'kp{i}',f'key{j}') for i in range(n)]
        pl.append(f'<body name="key" pos="{-n*SP-14*mm} 0 0"><joint name="key" type="slide" axis="1 0 0" damping="20"/><inertial pos="0 0 0" mass=".05" diaginertia="1e-5 1e-5 1e-5"/>{kg}</body>')
        act+=f'<position name="key" joint="key" kp="20000" forcerange="-80 80"/>'
    else:
        extra=f'<body name="probe" pos="{-SP} 0 {Z0-2.2*mm}"><joint name="px" type="slide" axis="1 0 0" damping="30"/><joint name="pz" type="slide" axis="0 0 1" damping="30"/><inertial pos="0 0 0" mass=".1" diaginertia="1e-5 1e-5 1e-5"/><geom name="probe" type="sphere" size="{1.2*mm}"/></body>'
        pairs+=[(f'kp{i}','probe') for i in range(n)]
        act+=f'<position name="px" joint="px" kp="{kp}"/><position name="pz" joint="pz" kp="{kp}"/>'
    pr=''.join(f'<pair geom1="{a}" geom2="{b}" condim="3" friction="{mu} {mu} .001 .0001 .0001"/>' for a,b in pairs)
    xml=f'''<mujoco><compiler angle="radian" inertiafromgeom="false" boundmass="0"/>
<option timestep="{dt}" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="10" iterations="60" tolerance="1e-12"/>
<size memory="64M"/>
<default><geom contype="0" conaffinity="0" solref="{3*dt} 1" solimp=".98 .999 .00002"/><pair solref="{3*dt} 1" solimp=".98 .999 .00002"/></default>
<asset>{''.join(mesh)}</asset><worldbody>{''.join(hs)}
<body name="plug"><joint name="plug" type="hinge" axis="-1 0 0" {'limited="true" range="-1 .1"' if stop else ""} damping=".002" armature="2e-4"/><inertial pos="0 0 0" mass=".3" diaginertia="5e-5 5e-5 5e-5"/>{''.join(pl)}</body>{''.join(pins)}{extra}</worldbody>
<contact>{pr}</contact><actuator>{act}</actuator></mujoco>'''
    return mujoco.MjModel.from_xml_string(xml)
def rnd(seed,n=5):
    r=np.random.default_rng(seed)
    lift=r.uniform(1.5,8,n)*mm                 # tip lift that sets each pin
    tol=(0.10+0.15*r.permutation(n))*mm        # machining spread -> binding order
    return dict(L=16*mm-lift,tol=tol,preload=r.uniform(1.5,3,n)),lift
def try_key(p,cuts,tmax=1.,record=None,**k):
    """Push a key in, then ramp torque up to tmax. cuts: key height under each pin. Returns the final plug angle in degrees."""
    n=len(cuts); m=make(**p,keycuts=np.asarray(cuts),mode='key',**k); d=mujoco.MjData(m); goal=n*SP+14*mm
    dt=m.opt.timestep; a=m.joint('plug').qposadr[0]; T=.5
    for s in range(int(T/dt)):
        d.ctrl[1]=min(1,s*dt/(T*.8))*goal; mujoco.mj_step(m,d)
        if record is not None and s%100==0: record.append(d.qpos.copy())
    for s in range(int(.8/dt)):
        d.ctrl[0]=tmax*min(1,s*dt/.5); mujoco.mj_step(m,d)
        if record is not None and s%100==0: record.append(d.qpos.copy())
        if d.qpos[a]>np.pi/2: break
    return float(np.degrees(d.qpos[a]))
def turn(seed,err=0.,tmax=1.,**k):
    """Key for lock `seed` with a height error (metres, one number or one per pin)."""
    p,lift=rnd(seed); return try_key(p,Z0+lift+AIM+err*np.ones(5),tmax,**k)
