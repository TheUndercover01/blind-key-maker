"""Score finished attempts against the unsealed locks, then let the script play the same locks. usage: score.py STATE_DIR"""
import sys,os,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
os.environ['LOCKSPEC']='real'
from machine import *
import scriptplayer as sp
D=sys.argv[1]
if __name__=='__main__':
    rows=json.load(open(f'{D}/truth.json'))['rows']
    for r in rows:
        L=[json.loads(l) for l in open(f"{D}/log_{r['code']}.jsonl")]; print('\nlock',r['code'],'true heights',[round(v,2) for v in r['lift_mm'] if v is not None],'at',[round(i*SP/mm+X0P,1) for i,v in enumerate(r['lift_mm']) if v is not None],'trick pins',[i+1 for i in r['trick']],'| slides',sum(l['op']=='slide' for l in L),'pushes',sum(l['op']=='push' for l in L))
        for l in L:
            if l['op']=='try_key':
                o=np.argsort(l['args']['positions']); P,H=[np.array(l['args'][k],float)[o] for k in('positions','heights')]
                e=[(round(float(H[j]-v),2) if abs(P[j]-x)<3 else 'no cut here') for i,v in enumerate(r['lift_mm']) if v is not None for x in[i*SP/mm+X0P] for j in[int(np.argmin(abs(P-x)))]]
                print(' key',l['n'],'at',P.tolist(),'asked',H.tolist(),'| finished tooth minus true',e,'| lock turned %.0f deg, door %.0f deg'%(l['hidden']['angle'],l['hidden']['door']),'OPEN' if l['out']['open'] else 'shut')
    with Pool(3) as P: S=P.map(sp.one,[r['seed'] for r in rows])
    print('\nscript on the same locks:'); [print(' ',r['code'],'OPEN' if s['door']>20 else 'SHUT','keys',s.get('keys'),'pushes',s['pushes'],'pins',s['pins']) for r,s in zip(rows,S)]
