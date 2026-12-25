"""Quick check that the lock behaves on this machine. About a minute. Run it after any change to lock.py."""
from lock import *
from multiprocessing import Pool
def job(a): return turn(a[0],np.eye(5)[a[1]]*a[2]*mm,a[3])>89
if __name__=='__main__':
    with Pool() as p:
        good=p.map(job,[(s,0,0,1.) for s in range(10)])
        bad=p.map(job,[(s,s%5,e,T) for s in range(10) for e in(1,-1) for T in(1.,10.)])
    print(f'correct key opened {sum(good)} of {len(good)} (want all)\nkey with one tooth 1 mm off opened {sum(bad)} of {len(bad)} (want 0)')
    print('PASS' if all(good) and not any(bad) else 'FAIL')
