"""After the runs: true keys, one-step-wrong keys and the winning key on the three sealed locks."""
import os,sys,json; os.environ['LOCKSPEC']='real'; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from machine import *
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../results/blind2')
def one(a):
    c,s,nm,P,H=a; M=Machine(s); _,r=M.try_key(P,H); return c,nm,r['angle'],r['door']
if __name__=='__main__':
    J=[]
    for r in json.load(open(D+'/truth.json'))['rows']:
        t=[v for v in r['lift_mm'] if v is not None]; P=[i*SP/mm+X0P for i in range(len(t))]; J.append((r['code'],r['seed'],'true key',P,t))
        for i in range(len(t)):
            h=list(t); h[i]+=STEP/mm*(1 if h[i]<2 else -1); J.append((r['code'],r['seed'],f'pin {i+1} one step off',P,h))
        for l in map(json.loads,open(f"{D}/log_{r['code']}.jsonl")):
            if l['op']=='try_key' and l['out']['open']: J.append((r['code'],r['seed'],'winning key again',l['args']['positions'],l['args']['heights'])); print(l['args'],l['hidden'])
    with Pool(24) as p:
        for x in p.imap(one,J,chunksize=1): print(x[0],x[1],'angle %.0f door %.0f'%x[2:],'OPEN' if x[3]>20 else 'shut')
