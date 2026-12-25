"""The script playing through exactly the player's tools and limits: it sees only joint torques.
python scriptplayer.py 100 124 [--raw]    100 and up: practice locks; 10 to 19: pass test"""
from machine import *
# what the player is told about the arm: Nm in joints 1-7 for 1 N pushing back along the slot (x) and 1 N down on the feeler (z)
PZ=np.array([0,-.688,0,.713,0,.320,0]); PX=np.array([0,.416,0,-.090,0,-.100,0]); GIVE=1/3   # mm per N
def forces(o): B=np.c_[PX,PZ]; return o[:,1:]@np.linalg.pinv(B).T
def smooth(f,n=3): return np.convolve(np.pad(f,n//2,mode='edge'),np.ones(n)/n,'valid')
def bumps(o,thr=.7):
    f=smooth(forces(o)[:,1]); f=f-np.percentile(f,15); on=f>thr; on[:4]=False; runs=[]   # the arm is still speeding up in the first rows
    for i,p in enumerate(o[:,0]):
        if on[i]:
            if runs and i-runs[-1][-1]<=1: runs[-1].append(i)
            else: runs.append([i])
    return [float(np.average(o[r,0],weights=f[r])) for r in runs if len(r)>1]
def play(M,T=.3,thr=1.):
    xs=bumps(M.slide(2.,0.,PMAX)); ns=1
    for h in(3.,3.8):
        if ns>=MAXS or (len(xs)>1 and max(np.diff(xs))<1.5*np.median(np.diff(xs)) and xs[-1]+np.median(np.diff(xs))>PMAX-2 and xs[0]-np.median(np.diff(xs))<8): break
        ns+=1
        for x in bumps(M.slide(h,0.,PMAX)):
            if all(abs(x-y)>5 for y in xs): xs=sorted(xs+[x])
    est={}; n=0; dry=0
    while len(est)<len(xs) and n<MAXP and dry<2:
        k=len(est)
        for i,x in enumerate(xs):
            if i in est or n>=MAXP: continue
            o=M.push(x,HMAX,T); n+=1; f=forces(o)[:,1]; f=f-np.median(f[2:9]); z=o[:,0]-GIVE*f
            a=np.where(np.minimum(f[:-1],f[1:])>1.)[0]
            if not len(a): continue
            a=a[0]; drop=f[a+6:-4]-f[a+10:]
            c=np.where(drop>thr)[0]
            if len(c): j=c[0]+a+6; k0=j+int(np.argmax(f[j:j+4]-f[j+1:j+5])); est[i]=np.mean(z[k0-9:k0+1]-o[k0-9:k0+1,0])+o[k0,0]-np.median(z[a:a+4])   # just before the steepest fall; steady climb averaged over the last mm
        dry+=len(est)==k
    return xs,[est.get(i,np.nan) for i in range(len(xs))],ns,n
def one(s):
    M=Machine(s); xs,h,ns,n=play(M); r=dict(seed=s,pins=len(xs),slides=ns,pushes=n,door=0.,angle=0.); t=M.g.lift[np.isfinite(M.g.lift)]/mm; r['true']=len(t)
    if len(xs)==len(t): r['err']=(np.array(h)-t).round(2).tolist()
    r['x']=(np.array(xs)-X0P).round(1).tolist()
    if '--raw' not in sys.argv and np.isfinite(h).all() and len(xs):
        for k,sh in enumerate((0.,-.12,.12)):   # same limits as the player: 3 keys; a second and third key a little shorter, then taller
            _,q=M.try_key(xs,np.array(h)+sh); r.update(door=q['door'],angle=q['angle'],keys=k+1)
            if q['door']>20: break
    return r
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    with Pool(min(44,hi-lo)) as P: rs=P.map(one,range(lo,hi),chunksize=1)
    for r in rs: print({k:(round(v) if k in('door','angle') else v) for k,v in r.items()},'OPEN' if r['door']>20 else 'SHUT')
    e=np.array([v for r in rs for v in r.get('err',[])]); print(f"all pins found {sum(r['pins']==r['true'] for r in rs)} of {hi-lo}; height minus true: median {np.nanmedian(e):.3f}, 5-95% {np.nanpercentile(e,[5,95]).round(2)}, missing {np.isnan(e).sum()}; most pushes {max(r['pushes'] for r in rs)}")
    if '--raw' not in sys.argv: print(f"opened the door {sum(r['door']>20 for r in rs)} of {hi-lo}, with the first key {sum(r['door']>20 and r['keys']==1 for r in rs)}")
