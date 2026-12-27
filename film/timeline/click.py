"""feel7.py, with the near half of the door opening and closing smoothly"""
import feel7
from feel7 import *
import feel7 as SIX, feel5 as FIVE; _e=SIX.E; _D=FIVE.D_
def grow(p): return -14.*60**min(max(p,0),1)
def state(v,r):
    q=SIX.state(v,r); a=v-_e; w=a-_D
    if a<6.2: q['dy']=-1000. if a<=4.02 else grow((4.4-a)/.38) if a<4.4 else q['dy']
    elif w>26.2: d=.002-14*ss(w,26.2,26.6); q['dy']=-1000. if w>26.74 else min(d,grow(((w-26.45)/.29)**1.6)) if w>26.45 else d
    return q
print('click',N)
