"""The winning attempt, rebuilt from its saved joint angles, plus the shapes of the lock, keys and arm"""
import os,sys,json,pickle; os.environ['LOCKSPEC']='real'; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT)
import numpy as np
from machine import *
z=np.load(ROOT+'/results/blind2/motion_23b0c154.npz'); seed=640892779988; keys=json.loads(str(z['keys']))
p,l=rnd_real(seed)
M=Machine(seed); mf,df=M.g.A.m,M.g.A.d
_,kx,kc=[k for k in keys if k[0]==5][0]
mk=build(p,np.array(kc),door_err_for(seed),keyx=kx,jfric=JF); dk=mujoco.MjData(mk)
def dump(m,d,q,world):
    d.qpos[:]=q; mujoco.mj_kinematics(m,d); db=m.body('door').id; Rd,pd=(np.eye(3),np.zeros(3)) if world else (d.xmat[db].reshape(3,3),d.xpos[db]); out=[]
    for g in range(m.ngeom):
        if m.geom_group[g]==3: continue
        n=m.geom(g).name; b=m.body(m.geom_bodyid[g]).name; t=m.geom_type[g]
        Rg=Rd.T@d.geom_xmat[g].reshape(3,3); pg=Rd.T@(d.geom_xpos[g]-pd); mat=m.mat(m.geom_matid[g]).name if m.geom_matid[g]>=0 else ''; col=(m.mat_rgba[m.geom_matid[g]] if m.geom_matid[g]>=0 else m.geom_rgba[g]).tolist()
        e=dict(name=n,body=b,mat=mat,col=col,R=Rg,p=pg,size=m.geom_size[g].copy(),type=int(t))
        if t==mujoco.mjtGeom.mjGEOM_MESH:
            i=m.geom_dataid[g]; e['v']=m.mesh_vert[m.mesh_vertadr[i]:][:m.mesh_vertnum[i]].copy(); e['f']=m.mesh_face[m.mesh_faceadr[i]:][:m.mesh_facenum[i]].copy()
        out.append(e)
    J=lambda n:float(d.qpos[m.joint(n).qposadr[0]])
    return dict(geoms=out,kp=[J(f'kp{i}')/mm for i in range(5)],dr=[J(f'dr{i}')/mm for i in range(5)],plug=np.degrees(J('plug')),door=np.degrees(J('door')))
SIZES=dict(L=(p['L']/mm).tolist(),tol=(p['tol']/mm).tolist(),spool=sorted(p['spool']),lift=l[:5]/mm,SP=SP/mm,FR=FR/mm,R=.5*76.2/2,RP=RP/mm,ZC=ZC/mm,Z0=Z0/mm,KB=KB/mm,KTOP=KTOP/mm,TH=TH/mm,kx=np.array(kx)/mm,kc=np.array(kc)/mm,CF=CF/mm,LOCK=LOCK)
