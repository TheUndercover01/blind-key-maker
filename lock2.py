"""Macro (3x) pin-tumbler lock in MuJoCo. Units SI. Plug axis = x, pins along z.
Nothing about 'set' or 'unlocked' is coded: blocking comes only from contact geometry."""
import os, numpy as np, mujoco
REAL=os.environ.get('LOCKSPEC')=='real'   # LOCKSPEC=real: the engineered lock below. Default: the first lock (kept so that old runs replay).
mm=1e-3
AIM=.15*mm   # aim the key this much above the shear height: the middle of the working window
# R plug radius, GAP plug-to-housing gap, RP pin radius, CH key-pin chamfer, DC driver chamfer, SP pin spacing, TH half slice
# DC must stay smaller than the step between pin clearances, or set drivers slide back in and picking fails
R=18*mm; GAP=0.30*mm; RH=R+GAP; RP=4*mm; CH=0.35*mm; DC=0.10*mm; SP=12*mm; TH=5*mm
# key slot and hand (mode='hand')
KW=1.8*mm      # half width of the key blade's bottom flange
KU=1.2*mm      # half width of the blade above the flange (the cuts)
FL=2*mm        # height of the flange; lips on the slot walls sit over it so the key cannot lift (a simple keyway profile)
LIPC=.15*mm    # vertical play between flange and lips
SLOTC=.25*mm   # side clearance between blade and slot wall
FLOORC=0.      # slot floor is at the blade's design height
FUN=5*mm       # depth of the funnel at the slot mouth
FUNW=1.5*mm    # how much wider the funnel is at the mouth, per side and at the floor
INS=80*mm      # key starts this far in front of its seated position
FPUSH=40       # N, most the hand pushes along the slot
WELD=.002      # s, grip stiffness (weld time constant)
HANDGAIN=dict(x=3000,yz=3000,roll=5,tilt=2)   # N/m and Nm/rad
FR=TH           # plug face to first pin
CF=1.5*mm       # half width of the flat at the bottom of a cut
if REAL:
    # Schlage-pattern cylinder at 3 times size. IN = one inch at that scale.
    IN=3*25.4*mm
    SP=.156*IN; FR=.231*IN; CF=.035*IN/2       # Framon manual: cut spacing, first cut from the shoulder, flat of the Schlage cutter (45 degree flanks)
    STEP=.015*IN; DEPTHS=10; MACS=7            # depth step and number of depths; largest step between neighbours (Allegion / CLK)
    R=.500*IN/2; RP=.115*IN/2                  # plug and pin diameter
    AIM=0.                                     # keys are cut exactly to their code
    GAP=.002*IN; RH=R+GAP                      # plug-to-housing gap on the radius (assumed: ordinary commercial fit)
    KW=3.0*mm; KU=2.0*mm; FUN=3*mm; FUNW=1.2*mm # blade about 2 mm thick in real life; only a small bevel at the keyhole
ZC=np.sqrt(R**2-RP**2)          # top corner of plug bore = shear height
Z0=ZC-16*mm                     # tip height of every key pin at rest (nothing to read here)
KB=Z0-15.5*mm                   # bottom of the key blade (mode='hand'); deep enough for a feeler hook taller than the largest lift
KTOP=Z0+9.5*mm
if REAL:
    Z0=ZC-(.300*IN+1.2*mm)      # longest key pin (depth 9) is .300 in; at rest every tip hangs a little below the deepest cut
    KB=-R+.5*mm                 # blade runs down to the bottom of the plug
    KTOP=ZC-.158*IN             # uncut blade
    INS=93*mm
#                  # uncut top edge of the blade: the peaks between cuts reach up to here
HK=(9.8 if REAL else 11.5)*mm; RB=1.2*mm; FH=-110*mm   # feeler: hook height, ball radius, handle position along the shaft
GN=(1.2 if REAL else .6)*mm; GAB=Z0-(7.8 if REAL else 10)*mm; GBC=Z0-(4.4 if REAL else 6)*mm   # zigzag blade: half width left beside each side groove, and the heights where the grooves change side
def hull(p): return ' '.join('%.7f'%v for v in np.asarray(p).ravel())
def ring(M,nm,c,r0,r1,xa,xb,mat,n=48,hole=None,flat=False):
    """Looks only (no contact): a flat ring as wedges. flat=False: in the y-z plane, thick along x. flat=True: a key head in the x-z plane with a hole."""
    out=[]; an=np.linspace(0,2*np.pi,n+1)
    for k in range(n):
        q=[]
        for a in an[k:k+2]:
            u=np.array([np.cos(a),np.sin(a)]); o=np.array(c)+r1*u; i=np.array(hole[:2])+hole[2]*u if hole else np.array(c)+r0*u; q+=[i,o]
        v=[(p[0],t,p[1]) for t in(xa,xb) for p in q] if flat else [(t,p[0],p[1]) for t in(xa,xb) for p in q]
        M(f'{nm}{k}',v); out.append(f'<geom name="{nm}{k}" type="mesh" mesh="{nm}{k}" material="{mat}"/>')
    return out
def prism(poly,x0,x1): return [(x,y,z) for x in(x0,x1) for y,z in poly]
def lathe(rings,n=24):
    return [(r*np.cos(a),r*np.sin(a),z) for r,z in rings for a in np.arange(n)*2*np.pi/n]
# --- door (lock frame = door frame: plug axis along x, first pin at the origin) ---
XB=72*mm+(4*(SP-12*mm))                      # plane of the cam and bolt, behind the key tip
YE=.06                        # door edge (latch side), metres from the plug axis
HINGE=-.40                    # hinge line, metres from the plug axis
DOORK,DOORREF=.5,1.           # door spring: 0.5 Nm per rad toward 1 rad open (about 0.5 Nm when shut)
def xb(n): return XB+(n-5)*SP    # longer locks: everything behind the plug moves back
def cam(n): return f'<geom name="cam" type="box" pos="{xb(n)} 0 {-12.5*mm}" size="{3*mm} {2*mm} {6.5*mm}" rgba=".6 .6 .65 1"/>'
def door_xml(lock,door,n=5):
    """Wrap the lock in a hinged door. Spring bolt in the door; strike fixed in the world. Returns (door body xml, world extras)."""
    XB=xb(n); p=np.asarray(door['pos'],float); e=np.asarray(door.get('euler',(0,0,0)),float)
    b=f'<body name="bolt" pos="{XB} 0 0"><joint name="bolt" type="slide" axis="0 1 0" range="-.012 0" damping="2" stiffness="200" springref=".01" solreflimit=".0003 1"/>'\
      f'<inertial pos="0 0 0" mass=".02" diaginertia="1e-6 1e-6 1e-6"/>'\
      f'<geom name="lug" type="box" pos="0 {-14.5*mm} {-11*mm}" size="{4*mm} {1.5*mm} {15*mm}" rgba=".5 .5 .55 1"/>'\
      f'<geom name="tongue" type="box" pos="0 {(YE+5*mm-16*mm)/2} {-23.5*mm}" size="{4*mm} {(YE+5*mm+16*mm)/2} {2.5*mm}" rgba=".5 .5 .55 1"/></body>'
    h=27*mm; x0,x1=-FR,55*mm+(n-5)*SP; xc,xs=(x0+x1)/2,(x1-x0)/2; zlo,zhi=-.40,.45
    panel=''.join(f'<geom type="box" pos="{xc} {(ya+yb)/2} {(za+zb)/2}" size="{xs} {(yb-ya)/2} {(zb-za)/2}" rgba=".42 .27 .17 1"/>'
                  for ya,yb,za,zb in((HINGE,YE,h,zhi),(HINGE,YE,zlo,-h),(HINGE,-h,-h,h),(h,YE,-h,h)))
    body=f'<body name="door" pos="{p[0]} {p[1]} {p[2]}" euler="{e[0]} {e[1]} {e[2]}">'\
         f'<joint name="door" type="hinge" pos="0 {HINGE} 0" axis="0 0 -1" range="0 1.6" stiffness="{DOORK}" springref="{DOORREF}" damping=".5"/>'\
         f'<inertial pos="{xc} {(HINGE+YE)/2} 0" mass="3" diaginertia=".15 .2 .05"/>{panel}{lock}{b}</body>'
    # strike: a fixed block just past the tongue on the opening side (+x), beyond the door edge
    st=np.array([XB+4*mm+.3*mm+8*mm, YE+.5*mm+10*mm, -23.5*mm])
    q=np.zeros(4); mujoco.mju_euler2Quat(q,e,'xyz'); w=np.zeros(3); mujoco.mju_rotVecQuat(w,st,q); w+=p
    frame=f'<geom name="strike" type="box" pos="{w[0]} {w[1]} {w[2]}" euler="{e[0]} {e[1]} {e[2]}" size="{8*mm} {10*mm} {8*mm}" rgba=".3 .3 .3 1"/>'
    return body,frame
COP='material="copper"'
def make(L,tol,preload,spool=None,keycuts=None,mode='key',mu=0.2,dt=1e-4,ks=150.,chamfer=CH,kp=2000.,spools=1.2*mm,stop=False,tmax=1.,door=None,arm=False,ret='model',tool='key',keyx=None,empty=(),grooves=False):
    """L key-pin lengths, tol bore clearance per pin, preload spring N at rest,
    spool: index set of spool drivers. keycuts: key height under each pin (metres, same frame as Z0).
    mode: 'key' puts a key on a rail in front of the plug, 'probe' puts a feeler ball under the pins.
    stop: block the plug at 0.1 rad (5.7 deg) so that feeling the pins cannot open the lock.
    door: dict(pos=(x,y,z), euler=(rx,ry,rz)) puts the whole lock in a hinged door with a spring bolt that the plug's cam pulls back.
    arm: (mode 'hand') leave out the simple hand: the key is a free body for the Panda to hold (see arm.py).
    keyx: where along the slot each cut is (metres, 0 = first pin); default: one under each pin. Any number of cuts, 4 mm apart or more.
    empty: chambers with no pins in them. grooves: zigzag blade and keyway (real contacts) instead of the plain blade.
    tool: 'key', or 'feeler' (a ball on a tall hook on a thin shaft; adds the small motor that holds turning force on the plug)."""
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
                nm=f'hs{i}{s}{j}'; M(nm,prism(q+o,x-TH,x+TH)); hs.append(G(nm)); pairs+=[(f'kp{i}',nm)] if i not in empty else []
            pairs+=[(f'dr{i}',f'plug{i}{s}')] if i not in empty else []
        if i in empty: continue
        # key pin: cone tip, chamfered top; origin at tip
        M(f'kp{i}',lathe([(1*mm,0),(RP-.1*mm,3*mm-.1*mm),(RP,3*mm),(RP,L[i]-chamfer),(RP-chamfer,L[i])]))
        pl.append(f'<body name="kp{i}" pos="{x} 0 {Z0}"><joint name="kp{i}" type="slide" axis="0 0 1" limited="true" range="0 .02" damping=".3" solreflimit="{3*dt} 1" solimplimit=".98 .999 .00002"/><inertial pos="0 0 0" mass=".008" diaginertia="1e-6 1e-6 1e-6"/>{G(f"kp{i}",extra=COP)}</body>')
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
    act='<motor name="tq" joint="plug"/>'; extra=''; eq=''
    if mode=='hand':
        # --- key slot inside the plug: two side walls and a floor, open at the front, with a funnel ---
        act=''; X0=-FR; X1=(n-1)*SP+TH; XF=X0+FUN; wi=KW+SLOTC; wo=RP+min(tol); zt=Z0-.8*mm; zf=KB-FLOORC
        lb=KB+FL+LIPC; wu=KU+SLOTC
        zz=[]
        if grooves:   # zigzag keyway: wall pieces as (inner half width, bottom, top, bottom is a roof over the blade, top is a ledge under it)
            zb=KB+FL; c=LIPC; wn=GN+SLOTC
            W=dict(p=[(wi,zf-.5*mm,GAB+c,0,0),(wn,GAB+c,GBC-c,1,1),(wu,GBC-c,zt,0,0)],m=[(wi,zf-.5*mm,zb+c,0,0),(wn,zb+c,GAB-c,1,1),(wi,GAB-c,GBC+c,0,0),(wu,GBC+c,zt,1,0)])
            for sg,s in((1,'p'),(-1,'m')):
                for k,(yi,a,b,ra,rb) in enumerate(W[s]):
                    v=[(x,sg*y,z) for x,f in((X0,FUNW),(XF,0),(X1,0)) for y in(yi+f,wo) for z in(a+f*ra,b-f*rb)]; nm=f'wall{s}{k}'; M(nm,v); pl.append(G(nm)); zz.append(nm)
        for sg,s in((1,'p'),(-1,'m')) if not grooves else ():
            # lower wall beside the flange, and a lip above it; both flare open at the mouth
            v=[(x,sg*y,z) for x,yi,zh in((X0,wi+FUNW,lb+FUNW),(XF,wi,lb),(X1,wi,lb)) for y in(yi,wo) for z in(zf-.5*mm,zh)]
            M(f'wall{s}',v); pl.append(G(f'wall{s}'))
            v=[(x,sg*y,z) for x,yi,zl in((X0,wu+FUNW,lb+FUNW),(XF,wu,lb),(X1,wu,lb)) for y in(yi,wo) for z in(zl,zt)]
            M(f'lip{s}',v); pl.append(G(f'lip{s}'))
        v=[(x,y,z) for x,zt_ in((X0,zf-FUNW),(XF,zf),(X1,zf)) for y in(-wo,wo) for z in(KB-2*mm,zt_)]
        if FR>TH:
            for sg,s in((1,'p'),(-1,'m')):
                an=np.linspace(-np.arccos(wo/R),np.arccos(wo/R),41); M(f'plugf{s}',prism([(sg*R*np.cos(t),R*np.sin(t)) for t in an],X0,-TH)); pl.append(G(f'plugf{s}'))
        for sg,s in((1,'p'),(-1,'m')):   # front plate that narrows the plug's opening to a keyhole
            M(f'face{s}',[(x,sg*y,z) for x in(X0,X0+.9*mm) for y in(wu+FUNW-.3*mm,wo+.6*mm) for z in(zt-.2*mm,KTOP+1.2*mm)]); pl.append(G(f'face{s}',extra='material="plugm"'))
        M('facet',[(x,y,z) for x in(X0,X0+.9*mm) for y in(-wo-.6*mm,wo+.6*mm) for z in(KTOP+1.2*mm,ZC-.3*mm)]); pl.append(G('facet',extra='material="plugm"'))
        if door:
            for nm,r0,r1,xa,xb,mt in(('rose',24*mm,42*mm,X0-1.5*mm,X0,'steel'),('hface',RH,25*mm,X0,X0+.5*mm,'steel')):
                hs.extend(ring(M,nm,(0,0),r0,r1,xa,xb,mt))
        M('floor',v); pl.append(G('floor')); slot=(zz or ['wallp','wallm','lipp','lipm'])+['floor','facep','facem','facet']+[f'plug{i}{s}' for i in range(n) for s in 'pm']
        if tool=='feeler':
            act='<motor name="tq" joint="plug"/>'; fn=['ftip','fpost','fshaft']; c='rgba=".3 .6 .9 1"'; x1=.5*mm; x0=FH
            pb=np.asarray(door['pos'] if door else (0,0,0))+[-SP,0,Z0-2.2*mm]
            extra=(f'<body name="key" pos="{pb[0]} {pb[1]} {pb[2]}"><freejoint name="key"/><inertial pos="0 0 0" mass=".05" diaginertia="1e-5 1e-5 1e-5"/>'
                   f'<geom name="ftip" type="sphere" size="{RB}" {c}/><geom name="fpost" type="box" pos="0 0 {-HK/2}" size="{.5*mm} {.5*mm} {HK/2}" {c}/>'
                   f'<geom name="fshaft" type="box" pos="{(x0+x1)/2} 0 {-HK-.5*mm}" size="{(x1-x0)/2} {.5*mm} {.5*mm}" {c}/>'
                   f'<geom name="bow" type="box" pos="{FH} 0 {-HK}" size="{10*mm} {3*mm} {14*mm}" {c}/></body>')
            pairs+=[(a,b) for a in fn for b in slot]+[(f'kp{i}',k) for i in range(n) if i not in empty for k in fn]
        else:
            # --- key: blade with cuts (built in plug frame at full insertion), shoulder, bow ---
            kx=[i*SP for i in range(n)] if keyx is None else list(keyx); nc=len(kx)
            hf=min(KTOP,keycuts[0]+FR-1.5*mm+max(0.,kx[0])); pts=[(X0-1*mm,hf),(kx[0]-CF-(hf-keycuts[0]),hf)]   # same 45 degree flank behind the first cut
            for i in range(nc):
                pts+=[(kx[i]-CF,keycuts[i]),(kx[i]+CF,keycuts[i])]
                if i<nc-1:   # 45 degree flanks up to a peak between cuts, flattened at the uncut edge, like a real key
                    a,b=keycuts[i],keycuts[i+1]; w=kx[i+1]-kx[i]-2*CF; h=min(KTOP,(a+b+w)/2); xl=kx[i]+CF+(h-a); xr=kx[i+1]-CF-(h-b)
                    if h>max(a,b): pts+=[(xl,h)]+([(xr,h)] if xr-xl>.05*mm else [])
            xl=(n-1)*SP-1.5*mm      # the blade always has its full length: past the last cut it is left uncut
            if kx[-1]<xl: h=min(KTOP,keycuts[-1]+xl+1.5*mm-kx[-1]); pts+=[(kx[-1]+1.5*mm+(h-keycuts[-1]),h)]+([(xl+3*mm,h)] if xl+3*mm>kx[-1]+1.6*mm+(h-keycuts[-1]) else [])
            if REAL:      # a full-length tip: rises behind the last cut, then one long bevel, whatever the last depth is
                up=np.clip((13.05*mm-CF-1.3*(pts[-1][1]-Z0))/2.3,0,KTOP-pts[-1][1])
                if up>.05*mm: pts.append((pts[-1][0]+up,pts[-1][1]+up))
            pts.append((pts[-1][0]+(pts[-1][1]-(Z0-1.5*mm))*1.3,Z0-1.5*mm))
            kg=''; kn=[]; xe=pts[-1][0]
            # flange along the bottom of the blade; the tip is narrower and chamfered underneath so it rides up a funnel
            v=[(X0-1*mm,y,z) for y in(-KW,KW) for z in(KB,KB+FL)]+[(xe-4*mm,y,z) for y in(-KW,KW) for z in(KB,KB+FL)]+[(xe,y,z) for y in(-KW/2,KW/2) for z in(KB+.7*mm,KB+FL-.7*mm)]
            M('keyf',v); kg+=G('keyf',extra='material="brass"'); kn.append('keyf')
            if grooves:
                for nm,y0,y1,a,b in(('keya',-GN,KW,KB+FL,GAB),('keyb',-KW,GN,GAB,GBC)):
                    t=.7*mm; v=[(x,y,z) for x in(X0-1*mm,xe-5*mm) for y in(y0,y1) for z in(a,b)]+[(xe,y,z) for y in(-.3*mm,.3*mm) for z in(a+t,b-t)]
                    M(nm,v); kg+=G(nm,extra='material="brass"'); kn.append(nm)
            for j in range(len(pts)-1):
                (xa,za),(xb_,zb)=pts[j:j+2]; last=j==len(pts)-2; zl=GBC if grooves else KB+FL-.5*mm
                v=[(xa,y,z) for y in(-KU,KU) for z in(za,zl)]+[(xb_,y,z) for y in((-KU/2,KU/2) if last else(-KU,KU)) for z in(zb,zl+(1*mm if last and REAL else 0))]
                M(f'key{j}',v); kg+=G(f'key{j}',extra='material="brass"'); kn.append(f'key{j}')
            kg+=f'<geom name="shoulder" type="box" pos="{X0-2.5*mm} 0 {Z0}" size="{2.5*mm} {5*mm} {(13 if REAL else 10)*mm}" material="brass"/>'; kn.append('shoulder')
            kg+=''.join(ring(M,'bow',(X0-21*mm,Z0-2*mm),0,17*mm,-3*mm,3*mm,'brass',hole=((X0-31*mm),Z0-2*mm,3.5*mm),flat=True))
            pairs+=[(a,b) for a in kn for b in slot]+[(f'kp{i}',k) for i in range(n) if i not in empty for k in kn if k!='shoulder']
            ins=INS+(n-5)*SP
            kp0=np.asarray(door['pos'])+[-ins,0,0] if door else np.array([-ins,0,0])
            extra=(f'<body name="key" pos="{kp0[0]} {kp0[1]} {kp0[2]}"><freejoint name="key"/>'
                   f'<inertial pos="0 0 0" mass=".05" diaginertia="1e-5 5e-5 5e-5"/>{kg}</body>')
        if not arm:
          # --- simple hand: three slides and three hinges, each a force-limited position servo; the key is welded to the palm ---
          jd=dict(hx=('slide','1 0 0'),hy=('slide','0 1 0'),hz=('slide','0 0 1'),hr=('hinge','-1 0 0'),hp=('hinge','0 1 0'),hw=('hinge','0 0 1'))
          chain=''; close=''
          for nm,(t,ax) in jd.items():
              dmp=40 if t=='slide' else .05; ar=.05 if t=='slide' else 1e-4
              chain+=f'<body name="{nm}" gravcomp="1"><joint name="{nm}" type="{t}" axis="{ax}" damping="{dmp}" armature="{ar}"/><inertial pos="0 0 0" mass=".05" diaginertia="1e-6 1e-6 1e-6"/>'; close+='</body>'
          extra+=f'<body name="handbase" pos="{-ins} 0 0">{chain}<site name="palm"/>{close}</body>'
          g=HANDGAIN
          act=(f'<position name="hx" joint="hx" kp="{g["x"]}" forcerange="-{FPUSH} {FPUSH}"/>'
               f'<position name="hy" joint="hy" kp="{g["yz"]}" forcerange="-20 20"/><position name="hz" joint="hz" kp="{g["yz"]}" forcerange="-20 20"/>'
               f'<position name="hr" joint="hr" kp="{g["roll"]}" forcerange="-{tmax} {tmax}"/>'
               f'<position name="hp" joint="hp" kp="{g["tilt"]}" forcerange="-2 2"/><position name="hw" joint="hw" kp="{g["tilt"]}" forcerange="-2 2"/>')
          eq=f'<weld body1="hw" body2="key" relpose="0 0 0 1 0 0 0" solref="{WELD} 1"/>'
    elif mode=='key':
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
    body=f'''{''.join(hs)}
<body name="plug"><joint name="plug" type="hinge" axis="-1 0 0" {'limited="true" range="-1 .1"' if stop else ""} damping=".002" armature="2e-4"/><inertial pos="0 0 0" mass=".3" diaginertia="5e-5 5e-5 5e-5"/>{''.join(pl)}{cam(n) if door else ''}</body>{''.join(pins)}'''
    if door:
        body,dextra=door_xml(body,door,n); extra+=dextra; pairs+=[('cam','lug'),('tongue','strike')]
    pr=''.join(f'<pair geom1="{a}" geom2="{b}" condim="3" friction="{mu} {mu} .001 .0001 .0001"/>' for a,b in pairs)
    xml=f'''<mujoco><compiler angle="radian" inertiafromgeom="false" boundmass="0"/>
<option timestep="{dt}" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="10" iterations="60" tolerance="1e-12"/>
<size memory="64M"/>
<default><geom material="plugm" contype="0" conaffinity="0" solref="{3*dt} 1" solimp=".98 .999 .00002"/><pair solref="{3*dt} 1" solimp=".98 .999 .00002"/></default>
<asset><material name="plugm" rgba=".60 .61 .63 1" specular=".7" shininess=".5"/><material name="copper" rgba=".85 .42 .25 1" specular=".8" shininess=".6"/><material name="brass" rgba=".80 .62 .28 1" specular=".9" shininess=".6" reflectance=".15"/><material name="steel" rgba=".72 .74 .77 1" specular=".9" shininess=".7" reflectance=".2"/>{''.join(mesh)}</asset><worldbody>{body}{extra}</worldbody>
<contact>{pr}</contact><actuator>{act}</actuator>{'<equality>'+eq+'</equality>' if eq else ''}</mujoco>'''
    return xml if ret=='xml' else mujoco.MjModel.from_xml_string(xml)
def rnd(seed,n=5):
    r=np.random.default_rng(seed)
    lift=r.uniform(1.5,8,n)*mm                 # tip lift that sets each pin
    tol=(0.10+0.15*r.permutation(n))*mm        # machining spread -> binding order
    return dict(L=16*mm-lift,tol=tol,preload=r.uniform(1.5,3,n)),lift
def rnd_hard(seed):
    """A harder lock: 6 chambers of which 4, 5 or 6 hold pins, 1 or 2 of them trick (spool) pins, zigzag keyway. Lift is nan where there is no pin."""
    r=np.random.default_rng([seed,2]); n=6; k=int(r.integers(4,7)); on=np.sort(r.permutation(n)[:k]); lift=r.uniform(1.5,8,n)*mm
    tol=np.full(n,.4)*mm; tol[on]=(.10+.13*r.permutation(k))*mm; sp=set(int(i) for i in r.permutation(on)[:int(r.integers(1,3))])
    p=dict(L=16*mm-lift,tol=tol,preload=r.uniform(1.5,3,n),spool=sp,empty=tuple(i for i in range(n) if i not in on),grooves=True); lift=lift.copy(); lift[list(p['empty'])]=np.nan
    return p,lift
def rnd_real(seed):
    """An engineered lock: 6-chamber plug holding 5 or 6 pins (with 5, the last chamber is empty, as in real 5-pin locks), key code on the real depth steps
    within the neighbour limit, 1 or 2 spool drivers, ordinary drilling spread. Lift is nan where there is no pin."""
    r=np.random.default_rng([seed,3]); n=6; k=int(r.integers(5,7))
    while True:
        code=r.integers(0,DEPTHS,n)
        if np.abs(np.diff(code[:k])).max()<=MACS and len(set(code[:k]))>=3: break      # usual rules for key codes
    L=(.165+.015*code)*IN; lift=ZC-Z0-L; sp=set(int(i) for i in r.permutation(k)[:int(r.integers(1,3))])
    p=dict(L=L,tol=r.uniform(.0015,.0035,n)*IN,preload=r.uniform(1.5,3,n),spool=sp,empty=tuple(range(k,n)),grooves=True,spools=.022*IN)
    lift=lift.copy(); lift[k:]=np.nan; return p,lift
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
