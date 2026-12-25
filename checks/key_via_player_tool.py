"""Right and one-step-wrong keys through the player's own try_key tool."""
import os,sys; os.environ['LOCKSPEC']='real'; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from machine import *
def one(a):
    s,w=a; M=Machine(s); l=M.g.lift/mm; on=np.where(np.isfinite(l))[0]; h=l[on].copy()
    if w: i=s%len(on); h[i]+=STEP/mm*(1 if h[i]<2 else -1)
    _,r=M.try_key((on*SP/mm+X0P).tolist(),h.tolist()); return s,w,r['door']>20
if __name__=='__main__':
    with Pool(24) as P: R=P.map(one,[(s,w) for w in(0,1) for s in range(100,112)],chunksize=1)
    for w in(0,1): print('wrong' if w else 'right','key through player tool opened',sum(o for s,q,o in R if q==w),'of 12')
