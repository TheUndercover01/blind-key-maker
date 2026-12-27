"""first.py, with the near half of the door opening and closing smoothly"""
import first as ONE
from first import *
def grow(p): return -14.*60**min(max(p,0),1)
def state(v,r):
    q=ONE.state(v,r)
    if v<9: q['dy']=-1000. if v<=.12 else grow((.4-v)/.28) if v<.4 else q['dy']
    else:
        u=um(max(v-K,0))
        if u>4.42: d=.002-14*ss(u,4.42,4.66); q['dy']=-1000. if u>4.80 else min(d,grow(((u-4.59)/.21)**1.6)) if u>4.59 else d
    return q
