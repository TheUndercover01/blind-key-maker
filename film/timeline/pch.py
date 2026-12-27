"""Smooth curve through given points that never overshoots (monotone cubic)"""
import numpy as np
class PC:
    def __init__(s,x,y):
        s.x=x=np.array(x,float); s.y=y=np.array(y,float); y=y.reshape(len(x),-1); s.v=y; h=np.diff(x)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y)
        if len(x)>2:
            w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; ok=d[:-1]*d[1:]>0; a=np.where(ok,d[:-1],1); b=np.where(ok,d[1:],1); m[1:-1]=np.where(ok,(w1+w2)/(w1/a+w2/b),0)
        else: m[:]=d[0]
        s.m=m
    def __call__(s,t):
        i=int(np.clip(np.searchsorted(s.x,t,'right')-1,0,len(s.x)-2)); h=s.x[i+1]-s.x[i]; u=np.clip((t-s.x[i])/h,0,1)
        r=(2*u**3-3*u*u+1)*s.v[i]+(u**3-2*u*u+u)*h*s.m[i]+(-2*u**3+3*u*u)*s.v[i+1]+(u**3-u*u)*h*s.m[i+1]
        return float(r[0]) if s.y.ndim==1 else r
