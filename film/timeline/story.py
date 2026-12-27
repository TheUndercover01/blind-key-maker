"""Shared pieces: a slow key change from start to finish, trying a key, and the ending"""
from base import *
SENS=36.
def cl(x,z,w,y=-20.,dx=0,dz=0): return ((x+dx,y,z+dz),(x,0,z),SENS*abs(y)/(w*1.25))    # look straight at (x,z), picture w units wide
Z1C,Z5C,Z2C=-4.60,-4.24,-4.27 #                     # rough height of the floating key's cuts
F=.84
def first_change(c):          # key 1 -> key 2. c = moment key 1 has left the lock
    seg=('F2',[(c,2650),(c+F*1.15,2655),(c+F*3.3,2812),(c+F*6.2,2822)])
    off=[(c,-16),(c+F*.25,-16),(c+F*.95,0),(c+F*5.6,0),(c+F*6.15,-16)]
    cam=[(c+F*.2,(-6,-46,5),(.2,0,1.3),110),(c+F*1.5,*cl(.12,PINZ-.1,2.7,dx=-2.5,dz=.8)),(c+F*4.95,*cl(.12,PINZ-.1,2.1,dx=-2.2,dz=.7)),(c+F*6.5,*cl(.2,Z1C+.1,1.3,dx=-2.5,dz=2.2)),(c+F*9.6,*cl(.2,Z1C+.1,1.15,dx=-2.2,dz=2.)),(c+F*11.1,*cl(4.95,Z5C+.08,1.3,dx=-1.5,dz=2.)),(c+F*13.6,*cl(4.95,Z5C+.08,1.15,dx=-1.3,dz=2.)),(c+F*14.9,(-1.2,-50,2.1),(1.65,0,.36),112)]
    words=[(c+F*.7,c+F*3.2,["It pushes the first pin again."],0),(c+F*3.4,c+F*5.7,["That cut was too high."],1),(c+F*6.5,c+F*9.8,["So the first cut goes lower."],0),(c+F*10.7,c+F*13.7,["And the last cut goes higher."],0)]
    morph=('K1','K2',c+F*5.4,c+F*14.6,c+F*14.3,[(0,c+F*7.3,c+F*9.3,.56),(4,c+F*11.3,c+F*13.1,.56)],(c+F*9.6,c+F*10.6))
    return dict(seg=seg,off=off,cam=cam,words=words,morph=morph,key=('K1','K2',c+F*3.4,c+F*5.0,c+F*14.3,c+F*14.31,c+F*14.9),end=c+F*14.9,settle=(c+F*5.6,c+F*14.9),mark=(c+F*1.2,c+F*4.95),lab=(c+F*6.4,c+F*13.9))
def second_change(c):         # key 2 -> key 3
    seg=('F4',[(c,790),(c+F*.9,800),(c+F*1.1,830),(c+F*4.2,1140),(c+F*4.6,1165),(c+F*5.3,1200)])
    off=[(c,-16),(c+F*.2,-16),(c+F*.9,0),(c+F*4.5,0),(c+F*5.2,-16)]
    cam=[(c+F*.2,(-5,-46,4.5),(.6,0,1.4),108),(c+F*1.4,(-.5,-40,3),(2.5,0,1.5),150),(c+F*4.0,(-1.5,-40,3),(2.2,0,1.5),154),(c+F*6.2,*cl(1.35,Z2C+.08,1.3,dx=-2.3,dz=2.2)),(c+F*9.0,*cl(1.35,Z2C+.08,1.15,dx=-2.,dz=2.)),(c+F*10.4,*cl(2.4,-4.35,7.0,y=-30,dx=-2.,dz=1.5)),(c+F*13.4,*cl(2.4,-4.35,6.7,y=-30,dx=-1.7,dz=1.5)),(c+F*14.6,(-1.2,-50,2.1),(1.65,0,.36),112)]
    words=[(c+F*.7,c+F*3.6,["It feels along the pins again."],0),(c+F*3.8,c+F*6.0,["The second cut is too low."],1),(c+F*6.3,c+F*9.2,["So that cut goes higher."],0),(c+F*10.0,c+F*13.4,["And it trims the bumps."],0)]
    morph=('K2','K3',c+F*4.9,c+F*14.2,c+F*13.9,[(1,c+F*6.9,c+F*8.8,.2)],(c+F*10.6,c+F*12.8))
    return dict(seg=seg,off=off,cam=cam,words=words,morph=morph,key=('K2','K3',c+F*3.2,c+F*4.8,c+F*13.9,c+F*13.91,c+F*14.5),end=c+F*14.5,settle=(c+F*4.9,c+F*5.3),lab=(c+F*6.2,c+F*13.6))
PINZ=2.05
def tryseg(n,a): return (n,[(a,0),(a+1.2,0),(a+2.3,262),(a+2.5,262),(a+3.0,300),(a+3.9,340),(a+4.2,262),(a+5.0,0),(a+5.35,0)])
def tryoff(a): return [(a,-16),(a+.55,-16),(a+1.15,0),(a+4.95,0),(a+5.3,-16)]
def ending(a): return ('K3',[(a,0),(a+1.2,0),(a+2.4,262),(a+3.7,262),(a+4.5,350),(a+4.7,380),(a+6.5,512),(a+6.9,515),(a+40,515)])
def endcam(a): return [(a+2.0,(-7.5,-48,5.2),(.1,0,1.3),101),(a+3.1,(-6,-46,4.6),(.6,0,1.5),110),(a+3.8,(-9,-43,6),(.4,0,1.4),102)]+OUTCAM(a+4.2)[1:]+[(a+6.6,(-128,-85,42),(-15,-11,5),40.5),(a+7.6,(-150,-86,52),(-19,-9,5),40.5),(a+10.5,(-160,-90,55),(-20,-9,5),40.5)]
WIDE=(-9,-48,6),(-.05,0,1.4),100
