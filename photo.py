"""Still pictures of the real simulated key and lock (same shapes the physics uses)."""
import os; os.environ.setdefault('MUJOCO_GL','egl')
from lock2 import *
from PIL import Image
def scene(seed=0,cut=False):
    p,l=rnd(seed); x=make(**p,keycuts=Z0+l+AIM,mode='hand',arm=True,ret='xml',door=dict(pos=(0,0,0)))
    s=mujoco.MjSpec.from_string(x); s.visual.global_.offwidth=1600; s.visual.global_.offheight=900
    s.visual.map.znear=.002; s.visual.headlight.ambient=[.35]*3; s.visual.headlight.diffuse=[.35]*3
    for pos in([-.3,-.3,.5],[-.4,.3,.2]): s.worldbody.add_light(pos=pos,dir=(-np.array(pos)).tolist(),diffuse=[.6]*3,specular=[.4]*3)
    s.add_texture(name='sky',type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,rgb1=[.85,.88,.92],rgb2=[.6,.64,.7],width=256,height=256)
    m=s.compile()
    return m
def shot(m,keyx,look,dist,az,el,name,hide=()):
    d=mujoco.MjData(m); a=m.joint('key').qposadr[0]; d.qpos[a]=keyx; mujoco.mj_forward(m,d); al=m.geom_rgba.copy()
    for i in range(m.ngeom):
        if any((m.geom(i).name or 'panel').startswith(h) for h in hide): m.geom_rgba[i,3]=0
    c=mujoco.MjvCamera(); c.lookat[:]=look; c.distance=dist; c.azimuth=az; c.elevation=el
    with mujoco.Renderer(m,900,1600) as r: r.update_scene(d,c); Image.fromarray(r.render()).save(f'pictures/{name}.png')
    m.geom_rgba[:]=al
if __name__=='__main__':
    m=scene()
    shot(m,-.085,(-.045,0,0),.20,38,-22,'key_and_lock')
    shot(m,-.09,(-.02,0,0),.24,90,-5,'inside_cutaway',hide=('panel','rose','hface','hs','plug0m','plug1m','plug2m','plug3m','plug4m','wallm','lipm','facem','lug','tongue','cam','strike'))
