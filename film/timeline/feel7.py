"""feel5.py with a shorter opening and a short hold while the key lifts the pins"""
import feel5 as A
from feel5 import *
E=-.4; NOLABELS=True; sh=lambda L,k=0:[(a[0]+E,*a[1:]) for a in L if a[0]>=k]
SWAP=A.SWAP+E; LIVE=('blank','K3',SWAP); HUMAN=A.HUMAN+E
SEG=[('F0',[(0,1890),(1.95,2285),(2.8,2360),(4.1,2445)]+sh(A.SEG[0][1],6)),('K3',sh(A.SEG[1][1]))]
OFF=[(0,0)]+sh(A.OFF,1); KEYS=[tuple(x+E if not isinstance(x,str) and x<90 else x for x in A.KEYS[0])]
CAM=[(0,(-41.5,-47.5,11.3),(-11.4,-3.6,-4.5),55.5),(2.2,(-35,-42.8,8.9),(-8.9,-3.1,-3.2),61)]+sh(A.CAM,4)
_c=[c for c in CAM if c[0]<=24.6+2.6+E+.01]; _t=_c[-1][0]
CAM=_c+[(_t+1.2,(-9,-45,5.6),(1.4,0,.4),104),(_t+2.0,(-9,-45,5.6),(1.6,0,.4),104)]+[(a+.9,*r) for a,*r in CAM if a>_t+1.2]
WORDS=[(-1,2.15,["This is how people pick a lock."],0),(2.35,4.15,["They can't see inside."],0)]+[(a+E,b+E if b<90 else b,*r) for a,b,*r in A.WORDS if a>4]
HOLD0,HOLD1,SLOW=_t+1.2,_t+1.55,.22      # clock runs slower here, so the lifted pins can be seen
_x=HOLD0+(HOLD1-HOLD0)/SLOW
def VWARP(t): return t if t<HOLD0 else HOLD0+(t-HOLD0)*SLOW if t<_x else HOLD1+t-_x
END=A.END+E+.6; N=int((END+(_x-HOLD1))*FPS)
FLEX=lambda v:A.FLEX(v-E); CUTLABEL=lambda v:A.CUTLABEL(v-E); NOTE=lambda v:A.NOTE(v-E); ENDLABEL=lambda v:A.ENDLABEL(v-E)
def state(v,r): return A.state(max(v-E,min(v,3.5)),r)
print('feel7',END,N/FPS,'hold',round(HOLD0,2),round(HOLD1,2))
