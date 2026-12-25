"""One pin, close up: the pin stack, and the same stack with a feeler-high key pin cut away inside the lock."""
from photo import *
hide=('panel','rose','hface','facem','facep','facet','lug','tongue','cam','strike','key','bow','shoulder','wall','lip','floor')
if __name__=='__main__':
    m=scene(); only=hide+tuple(f'{a}{i}' for a in('plug','hs','kp','dr') for i in range(5) if i!=2)
    shot(m,-.3,(24*mm,0,14*mm),.085,115,-8,'pin_alone',hide=only+('hs2','plug2'))
    shot(m,-.3,(24*mm,0,10*mm),.12,180,-3,'pin_in_lock',hide=only)
