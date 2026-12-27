"""Step 1. Which saved moment is on screen at each video frame. Everything the robot, pins and door do is read from the saved run.
prep.py video1"""
import os,sys; SPEC=sys.argv[1]; FILM=os.path.dirname(os.path.abspath(__file__))
from saved_run import *
import pickle; os.makedirs(FILM+'/build',exist_ok=True)
FPS=60
def keymodel(i):
    _,x,c=[k for k in keys if k[0]==i][0]; return build(p,np.array(c),door_err_for(seed),keyx=x,jfric=JF)
MD={'F0':(mf,z['00_feeler']),'F2':(mf,z['02_feeler']),'F4':(mf,z['04_feeler']),'K1':(keymodel(1),z['01_key']),'K2':(keymodel(3),z['03_key']),'K3':(mk,z['05_key'])}
DD={k:mujoco.MjData(m) for k,(m,q) in MD.items()}
sys.path.insert(0,FILM+'/timeline'); from pch import PC; import importlib; S=importlib.import_module(SPEC); N=S.N
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def poff(v):
    for (a,x),(b,y) in zip(S.OFF,S.OFF[1:]):
        if a<=v<=b: return x+(y-x)*ss((v-a)/max(b-a,1e-6))
    return S.OFF[-1][1]
names=sorted({m.body(i).name for m,_ in MD.values() for i in range(m.nbody)})
dbi=mf.body('door').id
def rel(m,d,b,ref): R,q=ref; return R.T@d.xmat[b].reshape(3,3),R.T@(d.xpos[b]-q)*100
REF={}
for k,(m,q) in MD.items():
    d=DD[k]; d.qpos[:]=q[0]; d.qpos[m.joint('door').qposadr[0]]=0; mujoco.mj_kinematics(m,d); b=m.body('door').id; REF[k]=(d.xmat[b].reshape(3,3).copy(),d.xpos[b].copy())
print('door ref',{k:(np.round(v[1]*1000,2).tolist(),np.abs(v[0]-np.eye(3)).max()) for k,v in REF.items()},'LOCK',np.array(LOCK)*1000)
FR=[]; print(len(names),'bodies')
fs=[(k,PC(*zip(*kn)),kn[0][0],kn[-1][0]) for k,kn in S.SEG]
for f in range(-1,N+2):
    v=S.VWARP(max(0,f/FPS)) if hasattr(S,'VWARP') else max(0,f/FPS); k,g,a,b=[s for s in fs if v>=s[2]-1e-9][-1]; x_=v; m,q=MD[k]; d=DD[k]; i=float(np.clip(g(min(x_,b)),0,len(q)-1)); i0=min(int(i),len(q)-2); w=i-i0
    x=q[i0]*(1-w)+q[i0+1]*w; d.qpos[:]=x; mujoco.mj_kinematics(m,d); J=lambda n:float(d.qpos[m.joint(n).qposadr[0]])
    r=dict(v=v,src=k,i=i,off=poff(v),kp=np.array([J(f'kp{j}')/mm for j in range(5)]),dr=np.array([J(f'dr{j}')/mm for j in range(5)]),plug=J('plug'),door=J('door'),B={})
    for j in range(m.nbody):
        n=m.body(j).name
        if 'panda' in n or n in('key','door','plug'): r['B'][n]=rel(m,d,j,REF[k])
    r['dr']=np.maximum(r['dr'],r['kp']); FR.append(r)
for a,b in S.SETTLE:
    nf=lambda t:max([j for j,r in enumerate(FR) if r['v']<=t+1e-9]+[0]); ia=nf(a); r0={q:FR[ia][q].copy() for q in('kp','dr')}
    for f in range(ia,nf(b)+1):
        w=1-ss((FR[f]['v']-a)/.12)
        for q in('kp','dr'): FR[f][q]=r0[q]*w
# meshes, joined per body and material, in the body's own frame
def parts(m,only=None):
    d=mujoco.MjData(m); mujoco.mj_kinematics(m,d); o=dump(m,d,m.qpos0.copy(),True); db={}
    for g in o['geoms']:
        if only and g['body'] not in only: continue
        b=m.body(g['body']).id; R=d.xmat[b].reshape(3,3); q=d.xpos[b]; g=dict(g); g['R'],g['p']=R.T@g['R'],R.T@(g['p']-q); db.setdefault(g['body'],[]).append(g)
    return db
G=dict(scene=parts(mf),K1=parts(MD['K1'][0],['key']),K2=parts(MD['K2'][0],['key']),K3=parts(mk,['key']))
_x=[k for k in keys if k[0]==getattr(S,'BLANKKEY',1)][0][1]; G['blank']=parts(build(p,np.full(len(_x)-2,KTOP) if 0 else np.r_[np.full(len(_x)-2,8.6*mm),np.array([k for k in keys if k[0]==getattr(S,'BLANKKEY',1)][0][2])[-2:]],door_err_for(seed),keyx=_x,jfric=JF),['key'])
m=MD['K3'][0]; d=DD['K3']; d.qpos[:]=m.qpos0; a=m.joint('key').qposadr[0]; d.qpos[a:a+3]=LOCK; d.qpos[a+3:a+7]=[1,0,0,0]; mujoco.mj_kinematics(m,d); T0=rel(m,d,m.body('key').id,REF['K3'])
statics={b:rel(mf,DD['F0'],mf.body(b).id,REF['F0']) for b in G['scene'] if not('panda' in b or b in('key','door','plug'))}; print('static',list(statics))
for i in range(mf.njnt):pass
JN=[(mf.joint(j).name,mf.body(mf.jnt_bodyid[j]).name,mf.jnt_pos[j].copy(),mf.jnt_axis[j].copy()) for j in range(mf.njnt) if 'panda' in mf.joint(j).name and 'finger' not in mf.joint(j).name]
pickle.dump(dict(FR=FR,G=G,T0=T0,static=statics,J=JN,P=SIZES,N=N,FPS=FPS,keys=keys),open(f'{FILM}/build/{SPEC}.pkl','wb'),protocol=4)
print(SPEC,N,'frames')
