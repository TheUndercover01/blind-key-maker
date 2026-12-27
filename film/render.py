"""Step 2. Draws the frames with Blender (Cycles, NVIDIA card).
render.py video1 FRAMES SAMPLES SCALE OUT_FOLDER     FRAMES is 0,60,120 or 0:1596. Finished frames are skipped"""
import sys,os,pickle,json,math; HERE=os.path.dirname(os.path.abspath(__file__)); SPEC=sys.argv.pop(1)
fs=[int(x) for x in sys.argv[1].split(',') if x] if ',' in sys.argv[1] or sys.argv[1].isdigit() else list(range(*map(int,sys.argv[1].split(':')))); SPP=int(sys.argv[2]); SC=float(sys.argv[3]); OUTD=sys.argv[4]; os.makedirs(OUTD,exist_ok=True)
fs=[f for f in fs if not os.path.exists(f'{OUTD}/{f:05d}.json')]
if not fs: sys.exit()
spp=SPP; OUTD=os.path.abspath(OUTD); P=pickle.load(open(f'{HERE}/build/{SPEC}.pkl','rb'))['P']; sys.path.insert(0,HERE+'/timeline')
import bpy,sys,pickle,math,numpy as np
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
mm=1.  # cutaway scene in mm/10
U=.1
def reset(W=1080,H=1350):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    k=0
    for d in p.devices:
        d.use=d.type=='OPTIX' and k==0; k+=d.type=='OPTIX'
    s.cycles.device='GPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.transparent_max_bounces=96; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.07,.1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35; return s
def mat(n,col,metal=0,rough=.35,em=None,es=0,alpha=1,brushed=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Alpha'].default_value=alpha
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
def holo():
    m=bpy.data.materials.new('holo'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.05,.75,1,1); e.inputs[1].default_value=1.1; mx.inputs[0].default_value=.16
    t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def emis(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; t.links.new(e.outputs[0],o.inputs[0]); return m
def add(n,v,f,m,smooth=False,bev=0):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]); me.update(); ob=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m)
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
    if bev: b=ob.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return ob
def box(n,a,b,m,bev=0):
    a,b=np.array(a),np.array(b); v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]; return add(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev=bev)
def lathe(n,rings,c,m,N=64):
    v=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z) for r,z in rings for a in np.arange(N)*2*math.pi/N]; f=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(rings)-1) for j in range(N)]+[tuple(range(N))[::-1],tuple((len(rings)-1)*N+j for j in range(N))]
    return add(n,v,f,m,smooth=True)
def cyl(n,ax,c,r,a,b,m,N=128):
    pts=[(r*math.cos(t),r*math.sin(t)) for t in np.arange(N)*2*math.pi/N]
    v=[((s,c[0]+u,c[1]+w) if ax=='x' else (c[0]+u,c[1]+w,s)) for s in(a,b) for u,w in pts]; f=[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]+[tuple(range(N))[::-1],tuple(range(N,2*N))]
    ob=add(n,v,f,m,smooth=True)
    import bmesh; bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
def cut(ob,tools):
    for t in tools:
        q=ob.modifiers.new('c','BOOLEAN'); q.operation='DIFFERENCE'; q.solver='EXACT'; q.object=t; t.hide_render=True; t.hide_viewport=False
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data=me; me.set_sharp_from_angle(angle=math.radians(30))
    for t in tools: bpy.data.objects.remove(t)
def area(loc,to,size,pw,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=pw; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def camera(loc,to,lens):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_start=.01; c.clip_end=1e4; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; bpy.context.view_layer.update(); return o
def bg(v): bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=v
def simgeom(g,m,sc,off=(0,0,0),smooth=False):
    if g['type']==7: v,f=g['v'],g['f']
    elif g['type']==6:
        s=g['size']; v=np.array([(x,y,z) for x in(-s[0],s[0]) for y in(-s[1],s[1]) for z in(-s[2],s[2])]); f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    elif g['type']==2:
        ob=None; bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=float(g['size'][0]*sc),location=tuple(np.array(g['p'])*sc+np.array(off))); ob=bpy.context.object; ob.data.materials.append(m); ob.data.shade_smooth(); return ob
    else: return
    if smooth and g['type']==7:
        v,inv=np.unique(np.round(np.asarray(v),6),axis=0,return_inverse=True); inv=np.ravel(inv); f=[t for t in inv[np.asarray(f)] if len(set(t))==3]
    return add(g['name'] or 'g',(np.asarray(v)@g['R'].T+g['p'])*sc+np.array(off),f,m,smooth=smooth)
# ---------- cutaway ----------
X0,X1=-P['FR'],5*P['SP']+P['TH']; ZC,Z0,R=P['ZC'],P['Z0'],P['R']; RH=R+.15; DZ=-46.   # DZ: where the blueprint key hangs, below the lock
def keyprofile(done):
    """outline of the winning key in x-z; pins not felt yet are left uncut"""
    kx,kc=list(P['kx']),list(P['kc']); K=P['KTOP']; pi=[int(np.argmin(abs(P['kx']-i*P['SP']))) for i in range(5)]
    X=np.linspace(X0-1,P['kx'][-1]+8,1600); y=np.full_like(X,K)
    use=set(range(len(kx))) if len(done)==5 else {pi[i] for i in done}
    for j in use:
        y=np.minimum(y,kc[j]+np.maximum(0,abs(X-kx[j])-P['CF'])) if not(j==0) else np.minimum(y,np.where(X<kx[0],kc[0]+np.maximum(0,abs(X-kx[0])-P['CF']),kc[0]+np.maximum(0,abs(X-kx[0])-P['CF'])))
    tip=5*P['SP']+4; y=np.minimum(y,Z0-1.5+np.maximum(0,(tip-X)/1.3)); X=X[X<=tip]; y=y[:len(X)]
    return X,y
def cutscene(fr,o,key=None,done=()):
    s=reset(); k=U
    steel=mat('steel',(.30,.33,.38),1,.36); plugm=mat('plug',(.20,.22,.26),1,.36); cop=mat('kp',(.86,.42,.20),1,.22); drv=mat('dr',(.72,.75,.80),1,.18); spr=mat('sp',(.75,.77,.8),1,.25); brass=mat('brass',(.88,.50,.10),1,.27); fe=mat('fe',(.05,.5,.75),.3,.3,em=(.1,.75,1),es=1.6)
    M=mat('x',(1,1,1)); n=len(P['L']); top=ZC+30
    bores=lambda e:[cyl(f'b{i}','z',(i*P['SP']*k,0),(P['RP']+P['tol'][i]+e)*k,(Z0-3)*k,top*k,M) for i in range(n)]
    h=box('housing',(X0*k,0,(-RH-7)*k),(X1*k,30*k,(top+5)*k),steel); cut(h,[cyl('pc','x',(0,0),RH*k,(X0-1)*k,(X1+1)*k,M)]+bores(.05))
    q=cyl('plug','x',(0,0),R*k,X0*k,X1*k,plugm); cut(q,[box('front',((X0-1)*k,-40*k,-40*k),((X1+1)*k,0,40*k),M),box('slot',((X0-1)*k,-3.3*k,(P['KB']-.2)*k),((X1+1)*k,3.3*k,(Z0-.6+7.5)*k),M)]+bores(0))
    g={x['name']:x for x in o['geoms']}
    for i in range(5):
        if which_hide and i in which_hide: continue
        L=P['L'][i]; z=Z0+o['kp'][i]; c=(i*P['SP']*k,0,z*k); r=P['RP']-.02
        lathe(f'kp{i}',[(a*k,b*k) for a,b in[(1,0),(r-.1,2.9),(r,3),(r,L-.35),(r-.35,L)]],c,cop)
        zd=Z0+L+max(o['dr'][i],o['kp'][i]); a=[(r-.1,0),(r,.1)]+([(r,1.5),(r-1.68,1.55),(r-1.68,6.95),(r,7)] if i in P['spool'] else [])+[(r,13.7),(r-.3,14)]
        lathe(f'dr{i}',[(x*k,y*k) for x,y in a],(i*P['SP']*k,0,zd*k),drv)
        za,zb=zd+14,top; T=7; cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.42*k; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); N=T*40; sp.points.add(N-1)
        for j in range(N): t=j/(N-1); sp.points[j].co=((i*P['SP']+3.2*math.cos(2*math.pi*T*t))*k,3.2*math.sin(2*math.pi*T*t)*k,(za+(zb-za)*t)*k,1)
        so=bpy.data.objects.new('s',cu); cu.materials.append(spr); s.collection.objects.link(so)
    for x in o['geoms']:
        if x['body']=='key':
            if x['name'].startswith(('ftip','fpost','fshaft')): ob=simgeom(x,fe,1000*k)
            elif x['name']!='bow' or True:
                if 'bow' == x['name']: continue
                simgeom(x,brass,1000*k)
    cx,cz,ln=(13.,-10.,139) if fr!='f5' else (11.5,3.,146); cam=camera((cx*k-4.5,-62,(cz)*k+8),(cx*k,0,cz*k),ln)
    area((-12,-22,20),(1.5,0,1),8,3400,(1,.96,.9)); area((20,-14,8),(3,0,1),5,2200,(.55,.8,1)); area((3,-26,-6),(3,0,0),12,1500,(.8,.9,1)); area((2,-3,22),(2,1,3),6,900)
    meta=dict(pins=[],line=[],outline=[])
    pj=lambda x,y,z:(lambda c:(c.x*1080,(1-c.y)*1350))(w2c(s,cam,Vector((x*k,y*k,z*k))))
    meta.update(pin=[[pj(i*P['SP'],-4,Z0+o['kp'][i]),pj(i*P['SP'],-4,ZC),pj(i*P['SP'],-4,top)] for i in range(5)],line=[pj(X0,-.2,ZC),pj(X1,-.2,ZC)],box=[pj(X0,0,-RH-7),pj(X1,0,-RH-7),pj(X1,0,top+5),pj(X0,0,top+5)],plug=[pj(X0,0,-R),pj(X1,0,-R),pj(X1,0,R),pj(X0,0,R)],slot=[pj(X0,0,P['KB']),pj(X1,0,P['KB']),pj(X1,0,Z0),pj(X0,0,Z0)],tip=None)
    t=[x for x in o['geoms'] if x['name']=='ftip']; 
    if t: q=t[0]['p']*1000; meta['tip']=pj(*q)
    Xk,Yk=keyprofile(done); meta['key']=[pj(x,0,y+DZ) for x,y in zip(Xk,Yk)]; meta['keybot']=[pj(x,0,P['KB']+DZ) for x in Xk]; bc=(X0-21,Z0-2+DZ); meta['shoulder']=[pj(a,0,b) for a,b in((X0-5,Z0-13+DZ),(X0,Z0-13+DZ),(X0,Z0+13+DZ),(X0-5,Z0+13+DZ))]
    meta['bow']=[pj(bc[0]+17*math.cos(a),0,bc[1]+17*math.sin(a)) for a in np.linspace(0,2*math.pi,120)]; meta['hole']=[pj(X0-31+3.5*math.cos(a),0,bc[1]+3.5*math.sin(a)) for a in np.linspace(0,2*math.pi,60)]
    pi=[int(np.argmin(abs(P['kx']-i*P['SP']))) for i in range(5)]; meta['tooth']=[pj(P['kx'][j],0,P['kc'][j]+DZ) for j in pi]; meta['toothtop']=[pj(P['kx'][j],0,P['KTOP']+DZ) for j in pi]
    json.dump(meta,open(f'm_{fr}.json','w')); 
    # feeler alone, over everything
    out(fr)
    if t:
        for ob in list(s.objects):
            if ob.type in('MESH','CURVE') and not ob.name.startswith(('ftip','fpost','fshaft','Sphere')): ob.hide_render=True
        out(fr+'_feeler')
# ---------- outside, whole scene ----------

def dof(cam,at,f):
    cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(at)-cam.location).length; cam.data.dof.aperture_fstop=f
def keylights(c,s=1.,e=1.):
    x,y,z=c; area((x-10*s,y-20*s,z+18*s),c,7*s,2800*s*s*e,(1,.95,.87)); area((x+18*s,y-12*s,z+7*s),c,4*s,1300*s*s*e,(.62,.80,1)); area((x,y-24*s,z-9*s),c,10*s,900*s*s*e,(.9,.93,1)); area((x+1*s,y-3*s,z+20*s),c,5*s,700*s*s*e)
def clip(m):
    """cut away everything on the near side of the lock's middle (y<0)"""
    t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=o.inputs[0].links[0].from_socket
    g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeSeparateXYZ'); c=t.nodes.new('ShaderNodeMath'); c.operation='LESS_THAN'; c.inputs[1].default_value=.002; tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader')
    t.links.new(g.outputs['Position'],x.inputs[0]); t.links.new(x.outputs[1],c.inputs[0]); t.links.new(c.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
from pch import PC; import importlib; S=importlib.import_module(SPEC)
ss=S.ss
D=pickle.load(open(f'{HERE}/build/{SPEC}.pkl','rb')); FR=D['FR']; P=D['P']; k=U; T0=D['T0']; SP,Z0,ZC,R=P['SP'],P['Z0'],P['ZC'],P['R']
RW,RH_=getattr(S,'RES',(1440,1800)); s=reset(int(RW*SC),int(RH_*SC)); s.render.use_persistent_data=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.cycles.motion_blur_position='CENTER'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.012; s.cycles.denoiser='OPTIX'; s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
# ---- materials
white=mat('w',(.75,.77,.8),0,.35); black=mat('b',(.03,.03,.035),.1,.4); face=mat('face',(.55,.57,.6),1,.25); brassy=mat('plugface',(.65,.5,.25),1,.28); door=mat('door',(.055,.072,.098),0,.40); fe=mat('fe',(.86,.88,.92),1,.18)
steel=mat('steel',(.34,.37,.42),1,.34); plugm=mat('plug',(.30,.31,.33),1,.34); hollow=mat('hollow',(.012,.014,.018),0,.7); cop=mat('kp',(.86,.42,.20),1,.22); drv=mat('dr',(.74,.77,.82),1,.17); spr=mat('sp',(.75,.77,.8),1,.25); M=mat('x',(1,1,1)); slab=mat('slab',(.085,.105,.14),0,.5)
wall=mat('wall',(.10,.115,.14),0,.75); trim=mat('trim',(.26,.28,.32),0,.45); room=mat('room',(.9,.62,.38),0,.8); flo=mat('fl',(.35,.22,.13),0,.5)
def cutter(m,axis,less):
    """hide the part of this material below (or above) a plane; returns the plane's knob"""
    t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=o.inputs[0].links[0].from_socket; g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeSeparateXYZ'); c=t.nodes.new('ShaderNodeMath'); c.operation='LESS_THAN' if less else 'GREATER_THAN'; tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader')
    t.links.new(g.outputs['Position'],x.inputs[0]); t.links.new(x.outputs[axis],c.inputs[0]); t.links.new(c.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return c.inputs[1]
pinm=[(mat(f'kp{i}',(.86,.42,.20),1,.22,em=(1,.5,.12)),mat(f'dr{i}',(.74,.77,.82),1,.17),mat(f'sp{i}',(.75,.77,.8),1,.25)) for i in range(5)]
kn_door=[cutter(m,1,True) for m in(face,brassy,door)]; kn_room=[cutter(m,1,True) for m in(wall,trim,room,flo)]
def glowedge(m):      # hot line where the cut is being made
    t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeSeparateXYZ'); a=t.nodes.new('ShaderNodeMath'); a.operation='SUBTRACT'; ab=t.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=.11; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=0
    t.links.new(g.outputs['Position'],x.inputs[0]); t.links.new(x.outputs[0],a.inputs[0]); t.links.new(a.outputs[0],ab.inputs[0]); t.links.new(ab.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],mu.inputs[0]); b.inputs['Emission Color'].default_value=(1,.62,.22,1); t.links.new(mu.outputs[0],b.inputs['Emission Strength']); return a.inputs[1],mu.inputs[1]
KM={}
for n in('blank','K1','K2','K3'):
    m=mat('brass'+n,(.90,.54,.13),1,.24); e=glowedge(m); KM[n]=dict(m=m,edge=e[0],glow=e[1],full=None,now=None)
# ---- meshes per body
def merge(name,gs,m,smooth):
    V,F_,o=[],[],0
    for g in gs:
        if g['type']==7:
            v,f=np.asarray(g['v']),np.asarray(g['f'])
            if smooth: v,inv=np.unique(np.round(v,6),axis=0,return_inverse=True); f=np.array([t for t in np.ravel(inv)[f] if len(set(t))==3])
        elif g['type']==6:
            z=g['size']; v=np.array([(x,y,w) for x in(-z[0],z[0]) for y in(-z[1],z[1]) for w in(-z[2],z[2])]); f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        elif g['type']==2:
            n,q=48,24; r=g['size'][0]; v=np.array([(r*math.sin(math.pi*a/q)*math.cos(2*math.pi*b/n),r*math.sin(math.pi*a/q)*math.sin(2*math.pi*b/n),r*math.cos(math.pi*a/q)) for a in range(q+1) for b in range(n)]); f=[(a*n+b,(a+1)*n+b,(a+1)*n+(b+1)%n,a*n+(b+1)%n) for a in range(q) for b in range(n)]
        else: print('skip type',g['type'],g['name']); continue
        V+=list((v@g['R'].T+g['p'])*100); F_+=[tuple(int(i)+o for i in t) for t in f]; o+=len(v)
    ob=add(name,V,F_,m,smooth=smooth); return ob
def ballsmooth(ob): ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(35))
MOV=[]   # (object, how to get its pose in frame r)
def bodyparts(db,tag,keymat=None,only=None):
    for b,gs in db.items():
        grp={}
        for g in gs:
            nm,mt=g['name'],g['mat']
            if nm=='strike' or nm.startswith(('hs','kp','dr','cam','wall','floor')) or (nm.startswith('plug') and not nm.startswith('plugf')) or b=='bolt': continue
            if only and b not in only: continue
            if 'panda' in b: m=black if 'black' in mt else white
            elif b=='key': m=(fe if nm in('ftip','fpost','fshaft') else(KM[keymat]['m'] if keymat and mt=='brass' else black))
            elif b=='plug': m=brassy
            else: m=face if mt=='steel' else door
            grp.setdefault(m.name,[]).append(g)
        for mn,g in grp.items():
            ob=merge(f'{tag}_{b}_{mn}',g,bpy.data.materials[mn],'panda' in b or mn=='fe')
            if mn=='face':      # the round steel plate was 24 flat pieces: same size, now truly round
                assert len(g)==96 and all(x['name'].startswith(('rose','hface')) for x in g)
                V_,Q_=[],[]; n_=288
                for pf in('rose','hface'):
                    w=np.vstack([np.asarray(x['v'])@x['R'].T+x['p'] for x in g if x['name'].startswith(pf)])*100; rr=np.hypot(w[:,1],w[:,2]); r0,r1,x0,x1=rr.min(),rr.max(),w[:,0].min(),w[:,0].max(); e_=.015; pr=[(x1,r0),(x0+e_,r0),(x0,r0+e_),(x0,r1-e_),(x0+e_,r1),(x1,r1)]; k_=len(pr); o_=len(V_)
                    V_+=[(x,r*math.cos(2*math.pi*i/n_),r*math.sin(2*math.pi*i/n_)) for i in range(n_) for x,r in pr]; Q_+=[(o_+i*k_+j,o_+i*k_+(j+1)%k_,o_+((i+1)%n_)*k_+(j+1)%k_,o_+((i+1)%n_)*k_+j) for i in range(n_) for j in range(k_)]
                me=bpy.data.meshes.new('plate'); me.from_pydata(V_,[],Q_); me.update(); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
                me.materials.append(ob.data.materials[0]); ob.data=me; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(30))
            yield b,ob
TOOL=[]; HELD={n:[] for n in KM}; BODY=[]
for b,ob in bodyparts(D['G']['scene'],'s'):
    if b=='key': TOOL.append(ob)
    elif b in D['static']:
        r,p_=D['static'][b]; ob.matrix_world=Matrix.Translation(Vector(p_))@Matrix(r.tolist()).to_4x4()
    else: BODY.append((b,ob))
for n in KM:
    for b,ob in bodyparts(D['G'][n],n,n,('key',)): HELD[n].append(ob)
# ---- the cut-open half lock (hidden inside the door until the near half goes)
X0=-P['FR']; X1=5*SP+P['TH']; RH=R+.15; top=ZC+30; xa=-16.4; xb=69.; n=len(P['L']); n0=set(bpy.data.objects)
h=box('housing',(xa*k,0,(-RH-7)*k),(xb*k,30*k,(top+5)*k),steel); q=cyl('plug','x',(0,0),R*k,xa*k,X1*k,plugm)
bores=lambda e:[cyl(f'b{i}','z',(i*SP*k,0),(P['RP']+P['tol'][i]+e)*k,(Z0-3)*k,top*k,M) for i in range(n)]
cut(h,[cyl('pc','x',(0,0),RH*k,(xa-1)*k,(X1+.2)*k,M)]+bores(.05)); cut(q,[box('front',((xa-1)*k,-40*k,-40*k),((X1+1)*k,0,40*k),M),box('slot',((xa-1)*k,-3.3*k,(P['KB']-.2)*k),((X1-3)*k,3.3*k,7.*k),M)]+bores(0))
box('back',(xa*k,3.2*k,(P['KB']-.2)*k),((X1-3)*k,3.29*k,7.*k),hollow); box('su',(xa*k,0,(top+5.05)*k),(xb*k,60*k,4000*k),slab); box('sd',(xa*k,0,-4000*k),(xb*k,60*k,(-RH-7.05)*k),slab)
KP,DR,SPG=[],[],[]
def spring(ln):
    T,Nn,Q,w=7,420,12,.42*k; rr=3.2*k; t=np.linspace(0,1,Nn); a=2*np.pi*T*t; c=np.c_[rr*np.cos(a),rr*np.sin(a),ln*k*t]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; e1=np.c_[np.cos(a),np.sin(a),0*a]; e2=np.cross(d,e1); ph=np.arange(Q)*2*np.pi/Q
    return (c[:,None]+w*(np.cos(ph)[None,:,None]*e1[:,None]+np.sin(ph)[None,:,None]*e2[:,None])).reshape(-1,3),[(j*Q+b,j*Q+(b+1)%Q,(j+1)*Q+(b+1)%Q,(j+1)*Q+b) for j in range(Nn-1) for b in range(Q)]
for i in range(5):
    L=P['L'][i]; r=P['RP']-.02
    KP.append(lathe(f'kp{i}',[(a*k,c*k) for a,c in[(1,0),(r-.1,2.9),(r,3),(r,L-.35),(r-.35,L)]],(0,0,0),pinm[i][0])); a=[(r-.1,0),(r,.1)]+([(r,1.5),(r-1.68,1.55),(r-1.68,6.95),(r,7)] if i in P['spool'] else [])+[(r,13.7),(r-.3,14)]
    DR.append(lathe(f'dr{i}',[(x*k,y*k) for x,y in a],(0,0,0),pinm[i][1])); v,f=spring(4.); ob=add(f'sp{i}',v,f,pinm[i][2],smooth=False); ob.data.shade_smooth(); ob.shape_key_add(name='a'); sk=ob.shape_key_add(name='b',from_mix=False); sk.data.foreach_set('co',spring(24.)[0].ravel().astype('f4')); SPG.append((ob,sk))
def lampmat(nm,c,rough=.5): m=mat(nm,(.03,.035,.04),0,rough,em=c,es=0); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0; return m.node_tree.nodes['Principled BSDF'],m
lnb,lnm=lampmat('ln',(.55,.62,.7)); ln_ob=box('ln',(xa*k,-4.72*k,(ZC-.1)*k),(X1*k,-4.68*k,(ZC+.1)*k),lnm); LAMP=[]
for i in range(5): b,m=lampmat(f'lamp{i}',(1.,.60,.14)); LAMP.append((b,box(f'lamp{i}',((i*SP-4.4)*k,-5.1*k,(ZC-.42)*k),((i*SP+4.4)*k,-4.75*k,(ZC+.42)*k),m,.02)))
HALF=[o for o in bpy.data.objects if o not in n0]
a,b=-1.8,9.5; ROOM=[box(nm,p0,p1,mm_) for nm,p0,p1,mm_ in(('wl',(a,6.6,-2000),(b,6000,2000),wall),('wr',(a,-400,-200),(b,-40.5,200),wall),('wt',(a,-40.5,45.5),(b,6.6,200),wall),('wb',(a,-40.5,-200),(b,6.6,-40.5),wall),('jl',(a-1.2,6.6,-40.5),(b+.5,9.5,48.5),trim),('jr',(a-1.2,-43.5,-40.5),(b+.5,-40.5,48.5),trim),('jt',(a-1.2,-43.5,45.5),(b+.5,9.5,48.5),trim),('bk',(160,-400,-90),(162,400,200),room),('fl',(9.5,-400,-42),(160,400,-40.5),flo))]
capb,capm=lampmat('cap',(0,0,0)); capb.inputs['Base Color'].default_value=(.085,.105,.14,1); CAP=add('cap',[(xa*k,0,-90),(xb*k,0,-90),(xb*k,0,90),(xa*k,0,90)],[(0,1,2,3)],capm)
def xmat(m,col,lo,hi,blend):
    t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=t.nodes.new('ShaderNodeBsdfTransparent'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.12; g.inputs['Color'].default_value=(.8,.9,1,1); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=hi
    ad=t.nodes.new('ShaderNodeAddShader'); t.links.new(g.outputs[0],ad.inputs[0]); t.links.new(e.outputs[0],ad.inputs[1]); lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=blend; pw=t.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; t.links.new(lw.outputs['Facing'],pw.inputs[0])
    sc=t.nodes.new('ShaderNodeMath'); sc.operation='MULTIPLY_ADD'; sc.inputs[1].default_value=1-lo; sc.inputs[2].default_value=lo; t.links.new(pw.outputs[0],sc.inputs[0]); ge=t.nodes.new('ShaderNodeNewGeometry'); nb=t.nodes.new('ShaderNodeMath'); nb.operation='SUBTRACT'; nb.inputs[0].default_value=1; t.links.new(ge.outputs['Backfacing'],nb.inputs[1]); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; t.links.new(sc.outputs[0],mu.inputs[0]); t.links.new(nb.outputs[0],mu.inputs[1])
    mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(mu.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(ad.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
NERVE=[]; MOTOR={}
if S.GLASS:
    s.cycles.transparent_max_bounces=64; xmat(white,(.35,.62,1.),.035,.6,.5); xmat(black,(.3,.5,.9),.02,.18,.5)
    motor=mat('motor',(.30,.33,.38),1,.32); shift={'1':(0,0,-14.),'2':(0,0,0),'3':(0,0,-12.),'4':(0,0,0),'5':(0,0,-20.),'6':(0,0,0),'7':(0,0,3.)}; JB={nm[-1]:bd for nm,bd,_,_ in D['J']}
    for nm,bd,ps,ax in D['J']:
        j=nm[-1]; X=Matrix.Translation(Vector(tuple(map(float,np.array(ps)*100+np.array(shift[j])))))@Vector(tuple(map(float,ax))).to_track_quat('Z','Y').to_matrix().to_4x4(); rr=3.6 if j in '1234' else 2.7; hh=6.4 if j in '24' else 4.6; MOTOR[j]=mat('mg'+j,(.1,.08,.05),.5,.4,em=(1.,.43,.06),es=0)
        def put(o,m): o.data.materials.append(m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40)); o.data.transform(X); BODY.append((bd,o))
        bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=hh,vertices=96); put(bpy.context.object,motor)
        for z_ in(-.42,0,.42):
            bpy.ops.mesh.primitive_torus_add(major_radius=rr+.05,minor_radius=.24,major_segments=96,minor_segments=10); o=bpy.context.object; o.data.transform(Matrix.Translation((0,0,z_*hh))); put(o,MOTOR[j])
    for i in range(90): bpy.ops.mesh.primitive_cylinder_add(radius=.34,depth=1,vertices=16); o=bpy.context.object; o.data.shade_smooth(); o.name=f'nv{i}'; o.data.materials.append(mat(f'nv{i}',(.1,.08,.05),0,.5,em=(1.,.43,.06),es=.05)); NERVE.append(o)
def nervepts(r):
    o=np.array([r['off'],0,0]); B=r['B']; W3=lambda j,p:B[JB[j]][0]@(np.array(p,float)*100)+B[JB[j]][1]+o
    P_=[r['B']['key'][1]+o+np.array([-9.,0,-1.1])] if r['src'][0]=='F' else [W3('7',(0,0,.13))]
    P_=np.array(P_+[W3('7',(0,0,.107)),W3('7',(0,0,0)),W3('6',(0,0,0)),W3('4',(-.0825,.26,0)),W3('4',(-.0825,.1,0)),W3('4',(0,0,0)),W3('3',(0,0,0)),W3('3',(0,0,-.14)),W3('2',(0,0,0)),W3('1',(0,0,-.2))])
    d_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; cx=PC(d_,P_); return np.array([cx(u*d_[-1]) for u in np.linspace(0,1,91)])
# ---- see-through key: its outline, a faint filled sheet, and the cut that is moving
from PIL import Image as PI,ImageDraw as PD
def emt(n,c,es,al):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=es; tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=al; t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m,mx.inputs[0],e.inputs[1]
if S.GHOST:
    px=.004; X0_,X1_,Z0_,Z1_=-7.5,8.6,-3.2,3.2; gw,gh=int((X1_-X0_)/px),int((Z1_-Z0_)/px)
    def sil(n):
        im=PI.new('L',(gw,gh),0); d=PD.Draw(im)
        for ob in HELD[n]:
            V=np.array([v.co for v in ob.data.vertices]); 
            for p_ in ob.data.polygons: d.polygon([((V[i][0]-X0_)/px,(Z1_-V[i][2])/px) for i in p_.vertices],fill=255)
        return np.asarray(im)>0
    mk_,mb_=sil('K3'),sil('blank'); cols=np.where(mk_.any(0))[0]; GX=X0_+cols*px; top_=lambda m:Z1_-np.argmax(m[:,cols],0)*px; GT,GBt=top_(mk_),np.maximum(top_(mb_),top_(mk_)); GB=Z1_-(gh-1-np.argmax(mk_[::-1][:,cols],0))*px
    GBt=np.where(GX<-.75,GT,np.where(GX>5.55,GT,GBt)); print('ghost x',GX[0],GX[-1],'cut heights',[round(float(np.interp(i*1.2,GX,GT)),2) for i in range(5)],'blank',[round(float(np.interp(i*1.2,GX,GBt)),2) for i in range(5)])
    gl_b,gb_al,_=emt('ghl',(.30,.62,1.),1.7,1.); gl_f,gf_al,_=emt('ghf',(.25,.55,1.),.8,.07); gl_g,gg_al,_=emt('ghg',(1.,.50,.10),5.,1.); gl_h,gh_al,_=emt('ghh',(1.,.50,.10),3.,.35)
    def newc(n,m,r_): c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r_; c.bevel_resolution=3; o=bpy.data.objects.new(n,c); s.collection.objects.link(o); c.materials.append(m); return o
    gO=newc('gO',gl_b,.022); gC=newc('gC',gl_g,.036); gA=newc('gA',gl_h,.016); gG=newc('gG',gl_f,.007); gF=bpy.data.objects.new('gF',bpy.data.meshes.new('gF')); s.collection.objects.link(gF); GH=[gO,gC,gA,gG,gF]
    ys=np.where(mk_[:, :int((-1.0-X0_)/px)].any(1))[0]; hc=None
    inner=~mk_; 
    # the hole in the bow
    from collections import deque
    q4=(~mk_)[::4,::4]; seen=np.zeros_like(q4); seen[0,:]=seen[-1,:]=seen[:,0]=seen[:,-1]=True; dq=deque(map(tuple,np.argwhere(seen&q4)))
    while dq:
        a_,b_=dq.popleft()
        for da,db in((1,0),(-1,0),(0,1),(0,-1)):
            c_,e_=a_+da,b_+db
            if 0<=c_<q4.shape[0] and 0<=e_<q4.shape[1] and q4[c_,e_] and not seen[c_,e_]: seen[c_,e_]=True; dq.append((c_,e_))
    lab=np.argwhere(q4&~seen)*4; lab=lab[lab[:,1]*px+X0_<-1.2]
    if len(lab): c_=lab.mean(0); hr=math.sqrt(len(lab)*16/math.pi)*px; hc=(X0_+c_[1]*px,Z1_-c_[0]*px,hr); print('hole',hc)
def setcurve(o,lines):
    c=o.data; c.splines.clear()
    for L,cyc in lines:
        if len(L)<2: continue
        q=c.splines.new('POLY'); q.points.add(len(L)-1); q.points.foreach_set('co',np.c_[L[:,0],np.zeros(len(L)),L[:,1],np.ones(len(L))].ravel().astype('f4')); q.use_cyclic_u=cyc
def ghost(g):
    """g: amt[i] 0 uncut..1 cut to depth, lift[i] shift up in mm, mv = cut moving now or None, x0 = left limit (already brass), al = strength"""
    if not g or g['al']<=0: show(GH,False); return
    show(GH,True); T=GBt.copy()
    for i in range(5):
        hp=.6; lo=i*1.2-hp if i else -.75; hi=i*1.2+hp if i<4 else 5.55; k_=(GX>=lo)&(GX<hi); w=np.clip((hp*1.02-np.abs(GX-i*1.2))/(hp*.25),0,1); T=np.where(k_,GBt+(np.minimum(GT+g['lift'][i]*.1*w,GBt)-GBt)*g['amt'][i],T)
    k_=GX>=g['x0']; st_=slice(None,None,4); x,t_,b_=GX[k_][st_],T[k_][st_],GB[k_][st_]; Lt=np.c_[x,t_]; Lb=np.c_[x,b_][::-1]; y0=-.12; lines=[(np.r_[Lt,Lb],True)]
    if hc and g['x0']<hc[0]-hc[2]: a_=np.linspace(0,2*np.pi,60)[:-1]; lines.append((np.c_[hc[0]+hc[2]*np.cos(a_),hc[1]+hc[2]*np.sin(a_)],True))
    setcurve(gO,lines); n_=len(x); me=gF.data; me.clear_geometry()
    if n_>1: me.from_pydata([(a,0,c) for a,c in zip(x,t_)]+[(a,0,c) for a,c in zip(x,b_)],[],[(i,i+1,n_+i+1,n_+i) for i in range(n_-1)]); me.materials.clear(); me.materials.append(gl_f); me.update()
    gr=[]
    for xg in np.arange(-6.9,8.3,.3):
        if x.size and x[0]<xg<x[-1]: gr.append((np.array([[xg,np.interp(xg,x,b_)],[xg,np.interp(xg,x,t_)]]),False))
    setcurve(gG,gr); m_=g['mv']
    if m_ is None: show([gC,gA],False)
    else:
        k_=np.abs(GX-m_*1.2)<.57; L=np.c_[GX[k_],T[k_]][::3]; setcurve(gC,[(L,False)]); setcurve(gA,[(L+np.array([0,d_]),False) for d_ in(-.2,-.1,.1,.2)])
    gb_al.default_value=g['al']; gf_al.default_value=.07*g['al']; gg_al.default_value=g['al']*g.get('mg',1); gh_al.default_value=.3*g['al']*g.get('mg',1)
RING={}
if hasattr(S,'RINGS'):
    # gold ring on the outside of each joint that feels the push, on the side facing the camera
    hx,hm=glowedge(fe); [n for n in fe.node_tree.nodes if n.type=='MAP_RANGE'][0].inputs['From Max'].default_value=5.
    r_=FR[1]
    for j in S.RINGS:
        bd=f'panda/link{j}'; Rj,pj_=np.asarray(r_['B'][bd][0]),r_['B'][bd][1]; ax=Rj[:,2]; sg=-1 if ax[1]>0 else 1; mx=0
        for b_,o in BODY:
            if 'panda' not in b_: continue
            Rb,pb=np.asarray(r_['B'][b_][0]),r_['B'][b_][1]; W_=np.array([v.co for v in o.data.vertices])@Rb.T+pb-pj_; a_=W_@ax*sg; ra=np.linalg.norm(W_-np.outer(W_@ax,ax),axis=1); k_=(ra<5.)&(a_<14); mx=max(mx,a_[k_].max() if k_.any() else 0)
        print('ring',j,'depth',round(float(mx),2)); bpy.ops.mesh.primitive_torus_add(major_radius=4.6,minor_radius=.42,major_segments=96,minor_segments=20); o=bpy.context.object; o.name=f'ring{j}'; o.data.shade_smooth(); o.data.transform(Matrix.Translation((0,0,sg*(mx+.15)))); m=mat(f'ringm{j}',(.12,.09,.05),.3,.35,em=(1.,.50,.10),es=0); o.data.materials.append(m); BODY.append((bd,o)); RING[j]=m
MAN=[]
if hasattr(S,'HANDX'):      # the person's hand, only in video 2
    from hand import make_hand
    _R0,_p0=[np.asarray(x) for x in FR[1]['B']['key']]; _p0=_p0+np.array([FR[1]['off'],0,0]); woodm=mat('wood',(.6,.38,.2),0,.42)
    for ob in TOOL:
        if ob.data.materials[0].name=='fe':
            w_=np.array([v.co for v in ob.data.vertices])@_R0.T+_p0; print('ends FE',w_.min(0).round(2),w_.max(0).round(2)); k_=w_[:,0]<-4; print('ends SHAFT',w_[k_].min(0).round(2),w_[k_].max(0).round(2)) if k_.any() else 0
    HK=dict(roll=-56,left=True,wrist=-38,mix=.35,hairs=1700); HK.update(getattr(S,'HAND',{})); GY,GZ=getattr(S,'GRIPY',0.),S.HANDZ
    MAN,HI=make_hand(s,grip=(S.HANDX,GY,GZ),**HK); print('ends HAND',HI)
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.data.transform(Matrix.Diagonal((5.6,.50,.95,1))); o.data.transform(Matrix.Rotation(math.radians(HK['roll']),4,'X')); o.data.transform(Matrix.Translation((S.HANDX+.35,GY,GZ))); hm_=mat('handle',(.50,.52,.55),1,.30); o.data.materials.append(hm_); bv_=o.modifiers.new('b','BEVEL'); bv_.width=.09; bv_.segments=4; MAN.append(o)
def handpose(r,v):
    """the hand rides on the tool, with the small unsteadiness of a real hand"""
    R_,p_=[np.asarray(x) for x in r['B']['key']]; p_=p_+np.array([r['off'],0,0]); a=[.35*math.sin(v*2.1+.4)+.18*math.sin(v*5.3),.30*math.sin(v*1.7+2)+.12*math.sin(v*6.1+1),0]; Q=R_@_R0.T; c=np.array([S.TIPX,0,S.TIPZ]); rz=np.array(Matrix.Rotation(math.radians(a[0]),3,'Z')@Matrix.Rotation(math.radians(a[1]),3,'Y')); return rz@Q,rz@(p_-Q@_p0-c)+c
def flexpose(r,out,cm):
    """bend shoulder, elbow and wrist so the hand sinks by cm while the hook tip stays on its pin"""
    B_=r['B']; P_=[np.asarray(B_[f'panda/link{j}'][1])[[0,2]] for j in(2,4,6)]; H_=np.asarray(B_['panda/hand'][1])[[0,2]]; tip=np.array([S.TIPX,S.TIPZ]); a_=math.atan2(cm,tip[0]-H_[0])
    rt=lambda a:np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); goal=tip+rt(a_)@(H_-tip)
    def fk(q):
        c=[P_[0].copy()]; t1=q[0]; e=P_[0]+rt(t1)@(P_[1]-P_[0]); t2=t1+q[1]; w=e+rt(t2)@(P_[2]-P_[1]); t3=t2+q[2]; h=w+rt(t3)@(H_-P_[2]); return e,w,h,t1,t2,t3
    q=np.zeros(3); er=lambda q:(lambda z:np.array([*(z[2]-goal),10*(z[5]-a_)]))(fk(q))
    for _ in range(25):
        e0=er(q); J=np.array([(er(q+1e-5*np.eye(3)[c])-e0)/1e-5 for c in range(3)]).T; q=q-np.linalg.solve(J,e0)
    e,w,h,t1,t2,t3=fk(q); mv={}
    for nm in B_:
        if 'panda' not in nm: continue
        b=nm.split('/')[1]
        if b in('link0','link1'): continue
        p0,t,o_=(P_[0],t1,P_[0]) if b in('link2','link3') else (P_[1],t2,e) if b in('link4','link5') else (P_[2],t3,w); mv[nm]=(p0,t,o_)
    mv['key']=(P_[2],t3,w)
    def ap(Rm,p,m):
        p0,t,o_=m; c,s_=math.cos(t),math.sin(t); M_=np.array([[c,0,-s_],[0,1,0],[s_,0,c]]); d=np.asarray(p)-np.array([p0[0],0,p0[1]]); return M_@np.asarray(Rm),M_@d+np.array([o_[0],0,o_[1]])
    for b,ob in BODY:
        if b in mv: out[ob]=ap(*out[ob],mv[b])
    for ob in TOOL: out[ob]=ap(*out[ob],mv['key'])
    return q
# ---- lights, in groups whose strength follows the story
n0=set(bpy.data.objects); L_G={}
def group(nm,fn):
    a0=set(bpy.data.objects); fn(); L_G[nm]=[(o.data,o.data.energy) for o in bpy.data.objects if o not in a0]
def g_out():
    for l,sz,p,c in(((-32,-24,30),12,210,(1,.93,.84)),((-16,34,16),12,150,(.6,.8,1)),((-11,-30,-15),12,45,(.8,.9,1)),((-35,3,5),8,60,(1,.97,.92))): area(l,(-3,0,0),sz,p*100,c)
def g_in(): keylights((2.4,0,.6)); area((2,-3,22),(2,1,3),6,700); area((-32,-24,20),(-10,0,0),12,9000,(1,.95,.9))
def g_far():
    for l,t,sz,p,c in(((-90,50,70),(-2,-15,0),40,170000,(.95,.96,1)),((-40,15,40),(26,-16,0),10,42000,(1,.95,.9)),((80,20,34),(35,5,-10),30,260000,(1,.72,.42)),((90,10,40),(160,10,0),40,180000,(1,.76,.48))): area(l,t,sz,p,c)
group('out',g_out); group('in',g_in); group('key',lambda:area((-4,-46,-16),(0,0,-1),22,11000,(1,.96,.9))); group('far',g_far)
for g in L_G.values():
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.visible_camera=False
cd=bpy.data.cameras.new('c'); cd.clip_start=.05; cd.clip_end=2000; cam=bpy.data.objects.new('c',cd); s.collection.objects.link(cam); s.camera=cam; cam.rotation_mode='QUATERNION'
CX=PC([c[0] for c in S.CAM],[[*c[1],*c[2],math.log(c[3])] for c in S.CAM])
_g=np.arange(-1.5,S.END+3,1/60); _v=np.array([CX(max(t,0)) for t in _g]); w=np.hanning(S.SMOOTH); w/=w.sum(); _v=np.stack([np.convolve(np.pad(_v[:,j],S.SMOOTH//2,'edge'),w,'valid') for j in range(7)],1)
campose=lambda t:np.array([np.interp(t,_g,_v[:,j]) for j in range(7)])
FLO=(T0[0],T0[1]+np.array([0,-.9,-4.5]))
def nrm(R): u,_,v=np.linalg.svd(R); return u@v
if getattr(S,'LONGROD',0):
    R_,p_=FR[1]['B']['key']; n_=0
    for ob in TOOL:
        if ob.data.materials[0].name!='fe': continue
        for v in ob.data.vertices:
            w_=np.asarray(R_)@np.array(v.co)
            if w_[0]<-6 : w_[0]-=16; v.co=Vector(tuple(map(float,np.asarray(R_).T@w_))); n_+=1
        ob.data.update()
    print('LONGROD moved',n_)
# S.KEYS: (old, new, rise0, rise1, sweep0, sweep1, grab, gone)
def heldpose(n,v,r):
    ev=[e for e in S.KEYS if n in e[:2] and v>=e[2]-.02]
    if not ev: return FLO[0],FLO[1]+np.array([0,0,-9.])
    old,new,r0,r1,s0,s1,g,gone=ev[-1]; fl=FLO[1]+np.array([0,0,-9*(1-ss(v,r0,r1))])
    if n==old or v<g or r['src'] not in('K1','K2','K3'): return FLO[0],fl
    R1,p1=r['B']['key']; w1,w2,w3=ss(v,g,g+.42),ss(v,g+.1,g+.5),ss(v,g+.2,g+.52)
    if v>g+.6: return nrm(R1),p1      # the key waits for the hand
    w=np.array([w1,w3,w2]); return nrm(FLO[0]*(1-w2)+R1*w2),fl*(1-w)+p1*w
def pose(f):
    r=FR[f+1]; v=r['v']; out={}; o=np.array([r['off'],0,0])
    for b,ob in BODY:
        R_,p_=r['B'][b]; out[ob]=(R_,p_+(o if 'panda' in b else 0))
    R_,p_=r['B']['key']
    for ob in TOOL: out[ob]=(R_,p_+o)
    for n in KM:
        Rk,pk=heldpose(n,v,r)
        for ob in HELD[n]: out[ob]=(Rk,pk)
    if hasattr(S,'FLEX'):
        rest={ob:out[ob] for b,ob in BODY if 'panda' in b}; out['rest']=rest
        if S.FLEX(v)>1e-3: flexpose(r,out,S.FLEX(v))
    I=np.eye(3)
    for i in range(5):
        zk=Z0+r['kp'][i]; zd=Z0+P['L'][i]+max(r['dr'][i],r['kp'][i]); out[KP[i]]=(I,(i*SP*k,0,zk*k)); out[DR[i]]=(I,(i*SP*k,0,zd*k)); out[SPG[i][0]]=(I,(i*SP*k,0,(zd+14)*k)); out[SPG[i][1]]=(top-zd-14-4.)/20.
    hp_=handpose(r,v) if MAN else None
    for ob in MAN: out[ob]=hp_
    if NERVE:
        pts=nervepts(r)
        for i,ob in enumerate(NERVE):
            a_,b_=Vector(pts[i]),Vector(pts[i+1]); d_=b_-a_; out[ob]=(np.array(d_.to_track_quat('Z','Y').to_matrix()),tuple((a_+b_)/2))
    c=campose(v); loc,to=Vector(c[:3]),Vector(c[3:6]); out[cam]=(np.array((to-loc).to_track_quat('-Z','Y').to_matrix()),tuple(loc)); out['lens']=math.exp(c[6]); out['v']=v; return out
def keyall(lo,hi):
    fr=list(range(lo-1,hi+2)); ps=[pose(min(max(f,-1),len(FR)-2)) for f in fr]; X=np.array(fr,float)
    def curves(idb,rows):
        idb.animation_data_create(); ac=bpy.data.actions.new('a')
        for path,ix,y in rows:
            fc=ac.fcurves.new(path,index=ix); fc.keyframe_points.add(len(X)); fc.keyframe_points.foreach_set('co',np.c_[X,y].ravel().astype('f4')); fc.keyframe_points.foreach_set('interpolation',[1]*len(X)); fc.update()
        idb.animation_data.action=ac; idb.animation_data.action_slot=ac.slots[0]
    for ob in ps[0]:
        if isinstance(ob,str): continue
        if isinstance(ob,bpy.types.ShapeKey): continue
        ob.rotation_mode='QUATERNION'; qs=np.array([tuple(Matrix(np.asarray(q[ob][0]).tolist()).to_quaternion()) for q in ps])
        for j in range(1,len(qs)):
            if qs[j]@qs[j-1]<0: qs[j]*=-1
        L_=np.array([q[ob][1] for q in ps],float); curves(ob,[('location',c,L_[:,c]) for c in range(3)]+[('rotation_quaternion',c,qs[:,c]) for c in range(4)])
    curves(cd,[('lens',0,np.array([q['lens'] for q in ps]))])
    hk_=[o for o in MAN if o.data.shape_keys]
    for o in hk_: curves(o.data.shape_keys,[('key_blocks["b"].value',0,np.array([.5+.32*math.sin(q['v']*1.9)+.18*math.sin(q['v']*3.7+1) for q in ps]))])
    for ob,sk in SPG: curves(ob.data.shape_keys,[('key_blocks["b"].value',0,np.array([q[sk] for q in ps]))])
for sp_ in SPG: sp_[1].slider_min=-1; sp_[1].slider_max=2
keyall(min(fs),max(fs))
import bmesh
MO=getattr(S,'MORPH',[]); KV={n:{ob.name.split('_',1)[1]:(ob,np.array([v.co for v in ob.data.vertices])) for ob in HELD[n]} for n in KM}
for n in KM: print('MESH',n,[(a,ob.name,len(V)) for a,(ob,V) in KV[n].items()])
def topline(V,E,xs):
    a,b=V[E[:,0]],V[E[:,1]]; o=np.full(len(xs),-9.)
    for i,x in enumerate(xs):
        k_=(np.minimum(a[:,0],b[:,0])<=x)&(np.maximum(a[:,0],b[:,0])>=x)&(np.abs(a[:,0]-b[:,0])>1e-7); u=(x-a[k_,0])/(b[k_,0]-a[k_,0]); z=a[k_,2]+u*(b[k_,2]-a[k_,2]); o[i]=z.max() if len(z) else -9
    return o
def brassof(n): return [(ob,V) for a,(ob,V) in KV[n].items() if ob.data.materials[0].name.startswith('brass')][0]
DN={}
def dense(n):
    """the same key with extra points along its length, so its top edge can move smoothly"""
    if n not in DN:
        ob,_=brassof(n); bm=bmesh.new(); bm.from_mesh(ob.data)
        for x in np.arange(-.68,6.0,.02): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(float(x)+1e-4,0,0),plane_no=(1,0,0))
        me=bpy.data.meshes.new('dn'+n); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(ob.data.materials[0]); V=np.array([v.co for v in me.vertices]); E=np.array([e.vertices[:] for e in me.edges]); o0=KV[n]['key_brass'+n][0].data; E0=np.array([e.vertices[:] for e in o0.edges]); DN[n]=(me,V,E,o0,E0)
    return DN[n]
def morph(v):
    for old,new,a,b,sw,parts,rest in MO:
        ob,V0=brassof(old); _,V1=brassof(new)
        if not a<=v<b:
            if old in DN and ob.data is DN[old][0]: ob.data=DN[old][3]
            continue
        me,V,E,o0,E0=dense(old); E1=np.array([e.vertices[:] for e in brassof(new)[0].data.edges]); xg=np.arange(-.70,6.0,.01)+3e-5
        if ('g',old) not in DN: DN['g',old]=(topline(V0,E0,xg),topline(V1,E1,xg)); print('ends',old,[round(float(V_[:,0].max()),3) for V_ in(V0,V1)],'tops at swap max gap')
        T0_,T1_=DN['g',old]; zb=-.5; T1_=np.maximum(T1_,zb+.01); T0_=np.maximum(T0_,zb+.01)
        def W_(x):
            w=np.full(len(x),ss(v,*rest))
            for i,t0,t1,hw in parts: m_=np.clip((hw-np.abs(x-1.2*i-getattr(S,'CX0',.04)))/.08,0,1); w=w*(1-m_)+ss(v,t0,t1)*m_
            return w
        Tn=T0_+(T1_-T0_)*W_(xg)
        if v<sw:
            x=V[:,0]; t0,tn=np.interp(x,xg,T0_),np.interp(x,xg,Tn); V2=V.copy(); u=(V[:,2]-zb)/(t0-zb); k_=(x>-.69)&(V[:,2]>zb); V2[k_,2]=zb+u[k_]*(tn[k_]-zb); me.vertices.foreach_set('co',V2.ravel().astype('f4')); me.update(); ob.data=me
        k_=xg<5.4; y=V0[V0[:,0]>0,1].min(); return xg[k_],T0_[k_],Tn[k_],y
    return None
def live(g,v):
    # the blank's top edge follows the pin being felt; ends as the new key
    old,new,sw=S.LIVE; ob,V0=brassof(old); _,V1=brassof(new)
    if v>=sw: return None
    xg=np.arange(-.90,6.0,.01)+3e-5
    if ('l',old) not in DN:
        o1=brassof(new)[0]; bm=bmesh.new(); bm.from_mesh(o1.data)
        for x in np.arange(-.88,6.0,.02): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(float(x)+1e-4,0,0),plane_no=(1,0,0))
        me=bpy.data.meshes.new('lv'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(ob.data.materials[0]); ed_=lambda m_:np.array([e.vertices[:] for e in m_.edges]); t1=topline(V1,ed_(o1.data),xg); t0=np.maximum(topline(V0,ed_(ob.data),xg),t1); t0=np.where((xg<-.87)|(xg>5.55),t1,t0); DN['l',old]=(t0,t1); DN['lm',old]=(me,np.array([v.co for v in me.vertices]))
    me,V=DN['lm',old]
    zb=-.5; T0_,T1_=[np.maximum(t,zb+.01) for t in DN['l',old]]; Tn=T0_.copy()
    for i in range(5):
        hp=.6; lo=i*1.2-hp if i else -9; hi=i*1.2+hp if i<4 else 9; k_=(xg>=lo)&(xg<hi); w=np.clip((hp*1.02-np.abs(xg-i*1.2))/(hp*.25),0,1); Tn=np.where(k_,T0_+(np.minimum(T1_+g['lift'][i]*.1*w,T0_)-T0_)*g['amt'][i],Tn)
    x=V[:,0]; t0,tn=np.interp(x,xg,T1_),np.interp(x,xg,Tn); V2=V.copy(); u=(V[:,2]-zb)/(t0-zb); k_=(x>-.89)&(V[:,2]>zb); V2[k_,2]=zb+u[k_]*(tn[k_]-zb); me.vertices.foreach_set('co',V2.ravel().astype('f4')); me.update(); ob.data=me
    if g['mv'] is None or g['mg']<=0: return None
    k_=(np.abs(xg-g['mv']*1.2)<.59)&(xg>-.6); return xg[k_],Tn[k_],V0[V0[:,0]>0,1].min(),g['mg']
def slicekey(n,hi,lo):
    for ob in HELD[n]:
        if 'full' not in KM[n] or KM[n]['full'] is None: KM[n]['full']={}
        full=KM[n]['full'].setdefault(ob.name,ob.data)
        if hi>=1e4 and lo<=-1e4:
            if ob.data is not full: ob.data=full
            continue
        bm=bmesh.new(); bm.from_mesh(full); x0=FLO[1][0]
        for v,no in((hi,1),(lo,-1)):
            if abs(v)<1e4: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(v-x0,0,0),plane_no=(no,0,0),clear_outer=True)
        me=bpy.data.meshes.new('sl'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(full.materials[0]); old=ob.data; ob.data=me
        if old is not full: bpy.data.meshes.remove(old)
def show(obs,v):
    for o in obs: o.hide_render=not v
A_=lambda m,a:setattr(m.node_tree.nodes['Principled BSDF'].inputs['Alpha'],'default_value',a)
s.view_layers[0].use_pass_emit=True; s.use_nodes=True; nt=s.node_tree; nt.nodes.clear(); rl=nt.nodes.new('CompositorNodeRLayers'); cp=nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'],cp.inputs['Image']); nt.links.new(rl.outputs['Alpha'],cp.inputs['Alpha']) if 'Alpha' in cp.inputs else None
fo=nt.nodes.new('CompositorNodeOutputFile'); fo.base_path=OUTD; fo.file_slots[0].path='e_#####'; fo.format.file_format='JPEG'; fo.format.quality=92; fo.format.color_management='OVERRIDE'; fo.format.view_settings.view_transform='Standard'; nt.links.new([o for o in rl.outputs if o.name.lower().startswith('emi')][0],fo.inputs[0])
def setf(f):
    r=FR[f+1]; v=r['v']; q=S.state(v,r); dy=q['dy']; src=r['src']; meta=dict(v=v,src=src,dark=q['dark'],cut_away=q['cutaway'])
    show(ROOM,q['room']>0)
    for m in(wall,trim): A_(m,q['room'])
    for m in(room,flo): A_(m,q['room']*q['beyond'])
    show([o for o in ROOM if o.name[:2] in('bk','fl')],q['room']*q['beyond']>0)
    for m in(face,brassy,door): A_(m,q['door'])
    for m in(steel,plugm,hollow,slab): A_(m,q['half'])
    CAP.location=(0,dy-.001,0); ca=(1-ss(dy,-9,-.6))*q['door']; capb.inputs['Alpha'].default_value=ca; show([CAP],-40<dy and ca>0)
    for x in kn_door: x.default_value=dy
    for x in kn_room: x.default_value=max(dy,-1000.)
    show(HALF,dy>-900 and q['half']>0); show([ob for b_,ob in BODY if b_ in('door','plug')]+[o for o in bpy.data.objects if o.name.startswith('s_') and 'panda' not in o.name and not o.name.startswith('s_key') and o not in[x for _,x in BODY]],q['door']>0)
    for i in range(5):
        a=q['pins'][i]; [A_(m,a) for m in pinm[i]]; pinm[i][0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=q['pglow'][i]; show([KP[i],DR[i],SPG[i][0]],a>0 and dy>-900)
    show(TOOL,src[0]=='F'); show([o for o in TOOL if o.data.materials[0].name!='fe'],src[0]=='F' and q.get('arm',1)>0); show([ob for b_,ob in BODY if 'panda' in b_]+NERVE,q.get('arm',1)>0)
    for g,w in q['light'].items():
        for l,e in L_G[g]: l.energy=e*w
    for l,e in L_G['far'][2:]: l.energy=e*q['warm']
    bg(q['bg']); c=.055+.02*q['light']['far']; door.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(c,c*1.3,c*1.75,1)
    BIG=1e4; st={n:(0,BIG,-BIG) for n in KM}; gl=ed=0
    for old,new,r0,r1,s0,s1,g,gone in S.KEYS:
        if not r0<=v<gone: continue
        mo_=[m for m in MO if m[0]==old and m[1]==new]
        if mo_: st[old]=(v<mo_[0][4],BIG,-BIG); st[new]=(v>=mo_[0][4],BIG,-BIG); continue
        if hasattr(S,'LIVE'): st[old]=(v<S.LIVE[2],BIG,-BIG); st[new]=(v>=S.LIVE[2],BIG,-BIG); continue
        x=-1.5+9.8*ss(v,s0,s1); st[new]=((v>=s0 or old is not None) and v<gone,x if v<s1+.03 else BIG,-BIG); ed=x; gl=min(ss(v,s0,s0+.08),1-ss(v,s1-.08,s1+.03))
        if old: st[old]=(v<s1+.03,BIG,x)
    PR=morph(v); LV=live(q['live'],v) if hasattr(S,'LIVE') else None
    for n in KM: vis,hi,lo=st[n]; show(HELD[n],vis); slicekey(n,hi,lo) if not any(m[0]==n and m[2]<=v<m[4] for m in MO) and not (hasattr(S,'LIVE') and n==S.LIVE[0]) else None; KM[n]['edge'].default_value=ed; KM[n]['glow'].default_value=6*gl
    if S.GHOST:
        g=q['ghost']; g and g.update(x0=(ed-FLO[1][0]) if gl>0 or ed>-1.4 else -99); ghost(g)
        for o in GH: o.matrix_world=Matrix.Translation(Vector(tuple(map(float,FLO[1]+np.array([0,0,g['dz'] if g else 0])))))@Matrix(nrm(FLO[0]).tolist()).to_4x4()
    la=max(q['lamps']+[0]); la=min(1,la*3) if la<.34 else 1.; la*=q['lampvis']; lnb.inputs['Alpha'].default_value=la; lnb.inputs['Emission Strength'].default_value=.55*la; show([ln_ob]+[b for _,b in LAMP],la>0)
    for i,(b,o) in enumerate(LAMP): b.inputs['Alpha'].default_value=la; b.inputs['Emission Strength'].default_value=7*q['lamps'][i]*q['lampvis']
    b=fe.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.14,1); b.inputs['Emission Strength'].default_value=q['tip']
    show([bpy.data.objects[f'ring{j}'] for j in RING if q['ring'].get(j,0.)<=.01],False); show([bpy.data.objects[f'ring{j}'] for j in RING if q['ring'].get(j,0.)>.01],True)
    for j,m in RING.items(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=q['ring'].get(j,0.)
    if hasattr(S,'RINGS'): hx.default_value,hm.default_value=q['bead']
    if NERVE:
        pu,tl_=q['pulse']; us=np.linspace(0,1,91); pts=nervepts(r)
        for i,o in enumerate(NERVE):
            u=(us[i]+us[i+1])/2; es=.05+q['nerve']*(math.exp(-((pu-u)/tl_)**2) if u<=pu else math.exp(-((u-pu)/.012)**2) if pu>=0 else 0); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=es; o.scale=(1,1,float(np.linalg.norm(pts[i+1]-pts[i]))*1.12)
        for j,m in MOTOR.items(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=q['motor'][int(j)-1]
    fst=q['fstop']; cd.dof.use_dof=fst<60; cd.dof.focus_distance=pose_d(v); cd.dof.aperture_fstop=fst
    am=q.get('arm',1); show(MAN,am<.5); [A_(m,am) for m in(white,black)]
    if q.get('ghosta',0)>0:
        s.frame_set(f); from PIL import Image as PI2,ImageDraw as PD2
        P0=pose(f)['rest']; Mi=np.array(cam.matrix_world.inverted()); im=PI2.new('L',(RW,RH_),0); dd=PD2.Draw(im); fl_=cd.lens/36*RH_
        for ob,(Rm,p) in P0.items():
            if ob.name.startswith('ring'): continue
            Vw=np.array([x.co for x in ob.data.vertices])@np.asarray(Rm).T+np.asarray(p); C_=Vw@Mi[:3,:3].T+Mi[:3,3]; X=np.c_[RW/2+fl_*C_[:,0]/-C_[:,2],RH_/2-fl_*C_[:,1]/-C_[:,2]]
            for pg in ob.data.polygons: dd.polygon([tuple(X[i]) for i in pg.vertices],fill=255)
        im.save(f'{OUTD}/g_{f:05d}.png'); meta['ghosta']=q['ghosta']
    s.frame_set(f); W_,H_=RW,RH_; pj=lambda x,y,z:(lambda q:(q.x*W_,(1-q.y)*H_))(w2c(s,cam,Vector((x*.1,y*.1,z*.1))))
    meta.update(cut=[[pj(i*SP,-11,-45+Z0+h),pj(i*SP,-11,-45+Z0+h+10)] for i,h in enumerate([4.5,7.8,6.7,5.6,8.])],arc=[pj(-34,26*math.sin(a),26*math.cos(a)) for a in np.linspace(-1.9,.9,60)])
    if PR:
        xs,o_,n_,y_=PR; pk=lambda x,z:(lambda p:pj(*(p*10)))(FLO[1]+nrm(FLO[0])@np.array([x,y_,z])); meta['old']=[pk(a,b) for a,b in zip(xs,o_)]; meta['new']=[pk(a,b) for a,b in zip(xs,n_)]
    if LV: pk=lambda x,z:(lambda p:pj(*(p*10)))(FLO[1]+nrm(FLO[0])@np.array([x,LV[2],z])); meta['edge']=[pk(a,b) for a,b in zip(LV[0],LV[1])]; meta['edge_a']=LV[3]
    pt=lambda h,x:pj(x,-P['RP'],Z0+P['L'][0]+h); meta['pin']=[[pt(5.27,-6),pt(5.27,6)],[pt(r['kp'][0],-6),pt(r['kp'][0],6)]]; return meta
cd.sensor_fit='VERTICAL'; cd.sensor_height=36
def pose_d(t): v=campose(t); return float(np.linalg.norm(v[:3]-v[3:6]))
# the light behind the door grazes the palm and leaves a white patch, so it skips the hand
_nc=bpy.data.collections.new('skip_hand'); [_nc.objects.link(o) for o in MAN]
bpy.context.view_layer.update()
for c_ in _nc.collection_objects: c_.light_linking.link_state='EXCLUDE'
for o in bpy.data.objects:
    if MAN and o.type=='LIGHT' and o.matrix_world.translation.y>10 and o.matrix_world.translation.x<0 and o.matrix_world.translation.x>-30: o.light_linking.receiver_collection=_nc; print('ends LIGHT skips hand',o.name,tuple(o.matrix_world.translation))
import time
for f in fs:
    t0=time.time(); m=setf(f); s.cycles.seed=f; s.render.filepath=f'{OUTD}/{f:05d}.png'; s.render.image_settings.compression=30; bpy.ops.render.render(write_still=True); json.dump(m,open(f'{OUTD}/{f:05d}.json','w')); print('FRAME',f,round(time.time()-t0,2),flush=True)
