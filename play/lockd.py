"""Holds the hidden locks. Draws them at random, prints only a sha256, answers the four tools, and writes the truth out only after every attempt has ended.
usage: lockd.py STATE_DIR PORT N_LOCKS"""
import os; os.environ['LOCKSPEC']='real'      # the engineered lock
import sys,json,time,hashlib,secrets,threading,numpy as np
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from machine import *
class Bad(Exception): pass
def num(v,lo,hi,what):
    try: v=float(v)
    except Exception: raise Bad(f'{what} must be a number')
    if not lo<=v<=hi: raise Bad(f'{what} must be between {lo:g} and {hi:g}')
    return v
class Srv:
    def __init__(s,sd,n):
        s.sd=sd; os.makedirs(sd,exist_ok=True); f=f'{sd}/sealed.json'; assert not os.path.exists(f),'this folder already holds locks'
        rows=[]
        for i in range(n):
            seed=1000+secrets.randbits(40); p,l=rnd_real(seed); rows.append(dict(code=secrets.token_hex(4),seed=seed,lift_mm=[None if np.isnan(v) else float(v) for v in l/mm],trick=sorted(p['spool']),door_err=door_err_for(seed)))
        s.blob=json.dumps(dict(salt=secrets.token_hex(16),rows=rows)); s.hash=hashlib.sha256(s.blob.encode()).hexdigest()
        open(f,'w').write(s.blob); os.chmod(f,0o400)
        json.dump(dict(sha256=s.hash,codes=[r['code'] for r in rows]),open(f'{sd}/public.json','w')); print('sha256',s.hash,flush=True)
        s.live={r['code']:dict(M=None,seed=r['seed'],n=dict(slide=0,push=0,try_key=0),done=False,open=False,l=threading.Lock()) for r in rows}
    def log(s,**k): open(f"{s.sd}/log_{k['code']}.jsonl",'a').write(json.dumps(dict(ts=time.time(),**k))+'\n')
    def save(s,c,M):
        np.savez_compressed(f'{s.sd}/motion_{c}.npz',**{f'{i:02d}_{r[0]}':np.array(r[1]) for i,r in enumerate(M.rec)},keys=json.dumps([[i,r[2],r[3]] for i,r in enumerate(M.rec) if r[0]=='key']))
    def do(s,q):
        op=q['op']
        if op=='reveal':
            if not all(a['done'] for a in s.live.values()): raise Bad('attempts still open')
            open(f'{s.sd}/truth.json','w').write(s.blob); return dict(ok=s.hash)
        a=s.live.get(q.get('code'))
        if not a: raise Bad('unknown attempt')
        with a['l']:
            if a['done']: raise Bad('The attempt is over.')
            if op=='finish': a['done']=True; s.log(code=q['code'],op=op,args=q['args'],open=a['open']); return dict(n=0,max=0)
            if a['open']: raise Bad('The door is already open. Call finish.')
            mx=dict(slide=MAXS,push=MAXP,try_key=MAXK)[op]; g=q['args']
            if a['n'][op]>=mx: raise Bad(f'No {op} left (limit {mx}).')
            if op=='slide':
                v=[num(g['height'],0,SMAX,'height'),num(g['from_position'],0,PMAX,'from_position'),num(g['to_position'],0,PMAX,'to_position')]
                if abs(v[1]-v[2])<3: raise Bad('slide at least 3 mm')
            elif op=='push': v=[num(g['position'],0,PMAX,'position'),num(g['height'],0,HMAX,'height'),num(g['turning_force'],0,1,'turning_force')]
            else:
                P,H=g['positions'],g['heights']
                if len(P)!=len(H) or not 1<=len(P)<=15: raise Bad('give 1 to 15 positions and the same number of heights')
                P=[num(p,0,PMAX,'each position') for p in P]; H=[num(h,0,KMAX,'each height') for h in H]
                if len(P)>1 and min(np.diff(sorted(P)))<4: raise Bad('positions must be at least 4 mm apart')
                v=[P,H]
            if a['M'] is None: a['M']=Machine(a['seed'])
            M=a['M']; a['n'][op]+=1; t0=time.time()
            if op=='try_key':
                t,r=M.try_key(*v); a['open']=r['door']>20; truth=r; out=dict(rows=t.tolist(),open=bool(a['open']))
            else: o=getattr(M,op)(*v); truth=dict(plug_deg=float(np.degrees(M.g.d.joint('plug').qpos[0])),pins_mm=[float(M.g.d.joint(f'kp{i}').qpos[0]/mm) for i in range(len(M.g.lift)) if np.isfinite(M.g.lift[i])]); out=dict(rows=o.tolist())
            s.log(code=q['code'],op=op,args=g,n=a['n'][op],out=out,hidden=truth,seconds=time.time()-t0); s.save(q['code'],M)
            return dict(out,n=a['n'][op],max=mx)
if __name__=='__main__':
    S=Srv(sys.argv[1],int(sys.argv[3]))
    class R(BaseHTTPRequestHandler):
        def do_POST(h):
            try: b=S.do(json.loads(h.rfile.read(int(h.headers['Content-Length']))))
            except Bad as x: b=dict(error=str(x))
            except Exception as x:
                import traceback; traceback.print_exc(); b=dict(error='The machine had an internal error. The call may have counted.')
            h.send_response(200); h.end_headers(); h.wfile.write(json.dumps(b).encode())
        def log_message(h,*a): pass
    ThreadingHTTPServer(('127.0.0.1',int(sys.argv[2])),R).serve_forever()
