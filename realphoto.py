import os,sys; os.environ['LOCKSPEC']='real'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import photo; from photo import *
def scene(seed):
    p,l=rnd_real(seed); on=np.isfinite(l); x=make(**p,keycuts=(Z0+l+AIM)[on],keyx=np.where(on)[0]*SP,mode='hand',arm=True,ret='xml',door=dict(pos=(0,0,0)))
    s=mujoco.MjSpec.from_string(x); s.visual.global_.offwidth=1600; s.visual.global_.offheight=900; s.visual.map.znear=.002; s.visual.headlight.ambient=[.3]*3; s.visual.headlight.diffuse=[.3]*3
    for pos in([-.3,-.3,.5],[-.4,.3,.2]): s.worldbody.add_light(pos=pos,dir=(-np.array(pos)).tolist(),diffuse=[.55]*3,specular=[.35]*3)
    s.add_texture(name='sky',type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,rgb1=[.85,.88,.92],rgb2=[.6,.64,.7],width=256,height=256); return s.compile()
m=scene(16); H=('panel','rose','hface','hs','wallm','facem','lug','tongue','cam','strike','plugfm')+tuple(f'plug{i}m' for i in range(6))
shot(m,-.105,(-.06,0,-.004),.23,42,-20,'real_key_and_lock'); shot(m,-.11,(-.035,0,.002),.21,90,-5,'real_inside_open',hide=H); 
_,l=rnd_real(16)
for i in np.where(np.isfinite(l))[0]:      # key fully in: each pin stands on its cut, as it does in the simulation
    for b in('kp','dr'): m.body(f'{b}{i}').pos[2]+=l[i]
shot(m,0,(.012,0,.004),.16,90,-5,'real_inside_key_in',hide=H)
shot(m,-.3,(-.0176,0,0),.075,0,0,'real_keyhole')
