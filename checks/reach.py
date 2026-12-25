"""Can the feeler lift every pin past its click? python checks/reach.py 100 124"""
import os,sys; os.environ['LOCKSPEC']='real'; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from machine import *
B=np.c_[[0,.416,0,-.090,0,-.100,0],[0,-.688,0,.713,0,.320,0]]; F=lambda o:o[:,1:]@np.linalg.pinv(B).T
def one(s):
    M=Machine(s); k=int(np.isfinite(M.g.lift).sum()); f=F(M.slide(2.5,0.,85.)); bad=[]; mx=[]
    for i in range(k):
        o=M.push(i*SP/mm+X0P,18.,0.); q=np.array(M.rec[-1][1]); a=M.g.A.m.joint(f'kp{i}').qposadr[0]; m=q[-400:,a].max()/mm; mx.append(round(m-M.g.lift[i]/mm,1))
        if m<M.g.lift[i]/mm+.3: bad.append(i)
    return s,k,np.round([M.g.err[0]/mm,M.g.y/mm,M.g.yaw*1000,M.g.err[4]*1000],2).tolist(),'slide back-push max %.1f'%f[5:,0].max(),'lift past click',mx,'CANNOT REACH' if bad else '',bad
if __name__=='__main__':
    with Pool(24) as P:
        for r in P.imap(one,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=1): print(*r,flush=True)
