"""The long version all other films borrow from: opening, then all three keys"""
from story import *; import tl; from pch import PC
import opening; g_=vars(opening)
GLASS=GHOST=False; SMOOTH=41; BLOOM=lambda v:0
_u=[0,.95,1.15,2.55,2.72,3.05,3.5,4.0,4.35,4.85,5.95,6.3,7.42,8.2]; _v=[0,1.4,1.75,4.1,4.4,5.5,6.2,7.0,7.4,8.1,9.6,10.7,12.5,13.6]
pm=lambda u:float(np.interp(u,_u,_v)); um=lambda v:float(np.interp(v,_v,_u))
B=13.6; q=lambda t:B+1.08*(tl.unwarp(t)-8.2)
k1=q(12.4); c1=k1+5.35; C1=first_change(c1); k2=C1['end']; c2=k2+5.35; C2=second_change(c2); k3=C2['end']; END=round(k3+10.6,1); N=int(END*FPS)
P0,P1,P2=g_['PST']; F0=g_['ST'][0][1]
SEG=[('F0',[(pm(a),b) for a,b in P0[1]]),('K3',[(pm(a),b) for a,b in P1[1]]),('F0',[(pm(8.08),655)]+[(q(a),b) for a,b in F0 if a>1.4]),tryseg('K1',k1),C1['seg'],tryseg('K2',k2),C2['seg'],ending(k3)]
OFF=[(pm(a),b) for a,b in g_['POFF'] if a<8.5]+[(pm(8.2)+.5,0),(q(10.95),0),(q(11.8),-16)]+tryoff(k1)+C1['off']+tryoff(k2)+C2['off']+[(k3,-16),(k3+.55,-16),(k3+1.15,0),(END+2,0)]
SETTLE=[(pm(2.58),pm(3.0)),(q(11.3),k1),C1['settle'],C2['settle']]
KEYS=[('blank','K3',pm(2.3),pm(2.85),pm(2.72),pm(3.05),pm(3.05)+.05,pm(8.08)),('blank','K1',q(10.55),q(11.25),q(11.2),k1-.15,k1-.1,c1),(*C1['key'],c2),(*C2['key'],999)]
MORPH=[C1['morph'],C2['morph']]
CAM=[(pm(a),*r) for a,*r in tl.CAMV if a<=8.11]+[(q(a),*r) for a,*r in tl.CAM if 1.6<a<12.0]+[(k1-.1,(-1.3,-50,2.1),(1.6,0,.38),112),(k1+1.6,(-8.6,-48.4,5.6),(-.1,0,1.35),98),(k1+4.2,*WIDE)]+C1['cam']+[(k2+1.6,(-8.8,-48.4,5.7),(-.05,0,1.35),99),(k2+4.2,*WIDE)]+C2['cam']+endcam(k3)
WORDS=[(-1,1.7,["Claude can't see this lock."],0),(1.8,4.1,["It feels the pins."],0),(4.3,6.8,["It makes a key."],0),(7.9,9.9,["The door opens."],0),(10.0,11.7,["That was its third try."],0),(11.8,14.2,["Here's how it got there."],0),
 (14.35,q(5.45),["First, it feels around inside."],0),(q(5.8),q(8.1)+1,["It pushes each pin up."],0),(q(11.0),k1+.9,["Then it makes a key."],0),(k1+1.3,k1+4.9,["It tries the key.",(k1+2.9,"It won't turn.")],0)]+C1['words']+[(k2+1.2,k2+4.9,["It tries key 2.",(k2+2.9,"Still shut.")],0)]+C2['words']+[(k3+1.5,k3+4.1,["Key 3. This one fits."],0),(k3+7.0,99999,["It never saw the lock."],0)]
ARROWS=[]; TWISTS=[(k1+2.55,k1+4.1),(k2+2.55,k2+4.1)]; MARK=[C1['mark']]; LABS=[C1['lab'],C2['lab']]
ENDLABEL=lambda v:("Opened 1 of 3 locks. Claude Opus 5.6.",ss(v,k3+7.6,k3+8.))
r0,r1=q(2.2),q(3.5)
print('slow END',END,'k1 c1 k2 c2 k3',[round(x,2) for x in(k1,c1,k2,c2,k3)])
CLOSE=L(inn=.38)
def state(v,r):
    u=um(v)
    if v<B:
        k=looks(v,[(pm(.35),OUTL),(pm(1.0),INL),(pm(2.4),INL),(pm(2.9),KEYL),(pm(3.9),KEYL),(pm(4.4),INL),(pm(4.5),INL),(pm(4.95),OUTL),(pm(5.0),OUTL),(pm(5.8),FARL),(pm(6.75),FARL),(pm(7.5),OUTL)])
        dy=(-1000. if u<.3 else -14+14.002*ss(u,.3,1.0)) if u<3 else (.002-14*ss(u,4.42,4.88) if u<4.88 else -1000.); room=1-ss(u,.7,1.1) if u<3 else ss(u,4.3,4.7)
        return st(v,k,dy=dy,room=room,lamps=lamps(v,pm(4.0)),lampvis=ss(u,3.92,4.)*(1-ss(u,4.42,4.55)),fstop=4*2**(5*(ss(u,.25,.8) if u<4 else 1-ss(u,7.2,7.9))),cutaway=ss(u,.9,1.05)*(1-ss(u,4.6,4.75)))
    k=looks(v,[(r0,OUTL),(r1,INL),(k1+.2,INL),(k1+1.2,KEYL),(c1-.3,KEYL),(c1+.8,INL),(c1+4.1,INL),(c1+5.2,CLOSE),(k2-1.2,CLOSE),(k2-.3,INL),(k2+1.2,KEYL),(c2-.3,KEYL),(c2+.8,INL),(c2+3.9,INL),(c2+5.0,CLOSE),(k3-1.2,CLOSE),(k3-.3,INL),(k3+3.8,INL),(k3+4.35,OUTL),(k3+4.8,OUTL),(k3+6.2,FARL)])
    dy=(-1000. if v<r0 else -14+14.002*ss(v,r0,r1)) if v<k1 else (.002-14*ss(v,k3+3.7,k3+4.3) if v<k3+4.3 else -1000.); room=1-ss(v,q(2.9),q(3.7)) if v<k1 else ss(v,k3+3.6,k3+4.1)
    lp=lamps(v,k3+2.6,.13) if v>k3 else [0.]*5
    return st(v,k,dy=dy,room=room,lamps=lp,lampvis=1-ss(v,k3+3.7,k3+3.9),fstop=4*2**(5*ss(v,q(1.6),q(3.0))),cutaway=ss(v,q(2.9),q(3.2))*(1-ss(v,k3+4.1,k3+4.3)))
