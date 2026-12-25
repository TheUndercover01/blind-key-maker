"""Why lock acecc4e0 stayed shut: repair Opus's first key one part at a time."""
from verify_blind2 import *
if __name__=='__main__':
    r=[r for r in json.load(open(D+'/truth.json'))['rows'] if r['code']=='acecc4e0'][0]; t=r['lift_mm']; P=[i*SP/mm+X0P for i in range(6)]; O=[22.6,34.6,46.6,58.6,70.5,82.5]; k=[4.6,6.88,9.08,6.62,6.95,5.5]
    J=[('true heights, Opus positions',O,t),('Opus key 1 heights, true positions',P,k)]
    h=list(k); h[3]=t[3]; h[5]=t[5]; J.append(('Opus key 1 with pins 4 and 6 fixed',O,h))
    with Pool(3) as p:
        for x in p.imap(one,[(r['code'],r['seed'],*j) for j in J]): print(x[1],'angle %.0f'%x[2],'OPEN' if x[3]>20 else 'shut')
