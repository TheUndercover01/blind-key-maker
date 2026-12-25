"""Engineered lock (rnd_real): the right key must open; a key with one cut a single depth step off must not. python hardtest.py LO HI"""
import os; os.environ["LOCKSPEC"]="real"
from arm import *
JF=[.3,.3,.3,.3,.15,.15,.15]     # Nm, dry friction in the arm's joints
l0=ZC-Z0-.165*IN-.1*mm     # lift of depth 0, the shallowest cut
def job(a):
    s,w=a; p,l=rnd_real(s); on=np.where(np.isfinite(l))[0]; c=Z0+l[on]+AIM; i=s%len(on)
    if w: up=(s%2 and l[on][i]<l0) or l[on][i]<2*mm; c[i]+=STEP if up else -STEP
    r=attempt(p,c,door_err=door_err_for(s),keyx=on*SP,jfric=JF,gains=HOLD); return s,w,len(on),sorted(p['spool']),r
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    with Pool(44) as P: R=P.map(job,[(s,w) for w in(0,1) for s in range(lo,hi)],chunksize=1)
    for s,w,n,sp,r in R:
        if (r['door']>20)==bool(w): print('UNEXPECTED',s,'wrong key' if w else 'right key',n,'pins, trick',sp,{k:round(v,1) for k,v in r.items()})
    for w in(0,1): print('wrong' if w else 'right','key opened',sum(r['door']>20 for s,q,n,sp,r in R if q==w),'of',hi-lo)
