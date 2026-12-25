"""Clip of the correct key opening the door, replayed from one recorded physics run (lock 0). python clip.py record | render"""
import os; os.environ.setdefault('MUJOCO_GL','egl')
import subprocess
from arm import *
from PIL import Image, ImageDraw, ImageFont
S=0; OUT='pictures/key_and_hole.mp4'
def cuts(): p,l=rnd(S); return p,Z0+l+AIM
def record():
    p,c=cuts(); rec=[]; r=attempt(p,c,door_err=door_err_for(S),record=rec); print(r); np.save('results/clip-lock0.npy',np.array(rec))
def model():
    p,c=cuts(); dy,dz,rx,ry,rz=door_err_for(S)
    m=build(p,c,door_err_for(S),post=True); m.vis.global_.offwidth=1920; m.vis.global_.offheight=1080; m.vis.map.znear=.002
    m.vis.headlight.ambient[:]=.45; m.vis.headlight.diffuse[:]=.8; m.vis.headlight.specular[:]=.3; return m
HIDE=('rose','hface','cover','facem','lipm','wallm','lug','tongue','cam','strike','post')
def frame(r,m,d,q,cam,cut=False):
    d.qpos[:]=q; mujoco.mj_forward(m,d); save=m.geom_rgba.copy(); mat=m.geom_matid.copy(); door=m.body('door').id
    if cut:
        for i in range(m.ngeom):
            n=m.geom(i).name
            if n.startswith('panda/') or n.startswith(HIDE) or (n.startswith('plug') and n.endswith('m')) or (n.startswith('hs') and n[3]=='m') or (n=='' and m.geom_bodyid[i]==door): m.geom_rgba[i]=0; m.geom_matid[i]=-1
        for b in range(m.nbody):
            if m.body(b).name.startswith('panda/'):
                g=m.geom_bodyid==b; m.geom_rgba[g]=0; m.geom_matid[g]=-1
    c=mujoco.MjvCamera(); c.lookat[:],c.distance,c.azimuth,c.elevation=cam; opt=mujoco.MjvOption(); opt.sitegroup[:]=0; opt.geomgroup[3]=0; r.update_scene(d,c,opt); r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW]=not cut; r.scene.flags[mujoco.mjtRndFlag.mjRND_SKYBOX]=0
    im=r.render(); m.geom_rgba[:]=save; m.geom_matid[:]=mat; 
    if cut: im=np.where((im.max(2)<3)[...,None],np.array([226,230,236],np.uint8),im)
    else: im=np.where((im.max(2)<3)[...,None],np.array([200,207,216],np.uint8),im)
    return im
OUTSIDE=(LOCK+[-.045,0,.0],.27,52,-24); INSIDE=(LOCK+[.004,0,.002],.13,90,-4); WIDE=(LOCK+[-.15,-.1,-.12],1.7,50,-14)
def frames(rec,test=None):
    """(kind, state index, text). Real speed is 100 states a second; slowed 2x at 60 frames a second -> 0.83 states a frame."""
    k=lambda a,b,sp:np.arange(a,b,sp)
    return ([('out',i,'') for i in k(0,340,1.2)]+[('in',i,'') for i in k(0,340,.8)]+[('wide',i,'') for i in k(200,len(rec)-1,1.67)]+[('wide',len(rec)-1,'')]*40)
def render(test=False,part=None):
    rec=np.load('results/clip-lock0.npy'); m=model(); d=mujoco.MjData(m); fs=frames(rec); cam=dict(out=OUTSIDE,wide=WIDE)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44); r=mujoco.Renderer(m,1080,1920)
    def img(kind,i):
        a=int(i); w=i-a; q=rec[a]*(1-w)+rec[min(a+1,len(rec)-1)]*w
        im=Image.fromarray(frame(r,m,d,q,INSIDE if kind=='in' else cam[kind],kind=='in'))
        if kind=='in': ImageDraw.Draw(im).text((60,50),'Cut-open view (only for us)',font=font,fill=(40,44,52))
        return im
    if test:
        for n,(kind,i) in enumerate([('out',20),('out',150),('out',320),('in',230),('in',335),('wide',480)]): img(kind,i).resize((960,540)).save(f'pictures/test{n}.png')
        return
    fs=[f for f in fs if part in(None,f[0])]; out=OUT if part is None else f'{OUT[:-4]}_{part}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for kind,i,_ in fs: p.stdin.write(np.asarray(img(kind,i)).tobytes())
    p.stdin.close(); p.wait(); print(OUT,len(fs)/60,'s')
if __name__=='__main__': dict(record=record,render=lambda:render(part=sys.argv[2] if len(sys.argv)>2 else None),test=lambda:render(True))[sys.argv[1]]()
