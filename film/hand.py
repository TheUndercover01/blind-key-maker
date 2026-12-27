"""a realistic hand holding the hook. make_hand(scene,...) returns the objects, in cm, placed so the tool points along +x"""
import bpy,json,math
import numpy as np
from mathutils import Matrix,Vector
import os; S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
def rx(a): a=math.radians(-a); X=np.eye(4); X[1:3,1:3]=[[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]; return X
def nn(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def skin():
    m=bpy.data.materials.new('skin'); m.use_nodes=True; t=m.node_tree; N=t.nodes; K=t.links.new; b=N['Principled BSDF']
    def A(n): a=N.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs['Fac']
    r=N.new('ShaderNodeAttribute'); r.attribute_name='rest'; R=r.outputs['Vector']
    def noise(s,d=4,ro=.55,vec=None): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=ro; K(vec or R,n.inputs['Vector']); return n.outputs['Fac']
    def M(op,a,b_=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b_,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: K(x,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,c):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; K(f,n.inputs[0]) if not isinstance(f,(int,float)) else setattr(n.inputs[0],'default_value',f)
        for i,x in ((6,a),(7,c)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: K(x,n.inputs[i])
        return n.outputs[2]
    def rng(x,a,b_,c=0.,d=1.): n=N.new('ShaderNodeMapRange'); K(x,n.inputs[0]); [setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((a,b_,c,d))]; return n.outputs[0]
    c=mix(rng(noise(.55),.35,.65),(.50,.262,.168),(.60,.335,.225)); c=mix(rng(noise(2.6,5),.42,.68,0,.38),c,(.55,.215,.145))
    c=mix(M('MULTIPLY',A('red'),rng(noise(1.8),.3,.7,.55,1.)),c,(.60,.185,.125)); c=mix(M('MULTIPLY',A('vein'),.30),c,(.30,.225,.215)); c=mix(rng(noise(9,3),.66,.74,0,.35),c,(.36,.16,.09)); c=mix(M('MULTIPLY',A('crease'),.38),c,(.34,.12,.075))
    nail=A('nail'); tip=A('ntip'); c=mix(nail,c,mix(tip,(.66,.34,.27),(.80,.68,.56))); K(c,b.inputs['Base Color'])
    vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=11.; w=N.new('ShaderNodeVectorMath'); w.operation='ADD'; nv=N.new('ShaderNodeTexNoise'); nv.inputs['Scale'].default_value=6; K(R,nv.inputs['Vector']); sc_=N.new('ShaderNodeVectorMath'); sc_.operation='SCALE'; sc_.inputs['Scale'].default_value=.12; K(nv.outputs['Color'],sc_.inputs[0]); K(R,w.inputs[0]); K(sc_.outputs[0],w.inputs[1]); K(w.outputs[0],vo.inputs['Vector'])
    v2=N.new('ShaderNodeTexVoronoi'); v2.feature='DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value=24.; K(w.outputs[0],v2.inputs['Vector'])
    cells=M('ADD',M('MULTIPLY',rng(vo.outputs['Distance'],0,.09),.6),M('MULTIPLY',rng(v2.outputs['Distance'],0,.10),.4))
    # fine folds running across each finger joint
    fold=M('SINE',M('ADD',M('MULTIPLY',A('along'),62.),M('MULTIPLY',noise(3.2,3),13.))); h=M('ADD',M('MULTIPLY',cells,.0085),M('MULTIPLY',M('MULTIPLY',fold,A('crease')),.0075)); h=M('ADD',h,M('MULTIPLY',noise(1.6,6),.02)); h=M('ADD',M('MULTIPLY',h,M('SUBTRACT',1.,nail)),M('MULTIPLY',M('MULTIPLY',noise(2.,2),nail),.012)); h=M('ADD',h,M('MULTIPLY',A('vein'),.035))
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.85; bu.inputs['Distance'].default_value=1.; K(h,bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal'])
    ro=M('ADD',rng(noise(3.5,4),.3,.7,.40,.54),M('MULTIPLY',nail,-.17)); K(ro,b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.42
    b.subsurface_method='RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value=1.; b.inputs['Subsurface Radius'].default_value=(1.,.36,.18); b.inputs['Subsurface Scale'].default_value=.17; b.inputs['Coat Weight'].default_value=.04; b.inputs['Coat Roughness'].default_value=.3
    return m
def cloth():
    m=bpy.data.materials.new('sleeve'); m.use_nodes=True; t=m.node_tree; N=t.nodes; K=t.links.new; b=N['Principled BSDF']; u=N.new('ShaderNodeUVMap'); u.uv_map='UVMap'
    b.inputs['Base Color'].default_value=(.030,.036,.048,1); b.inputs['Roughness'].default_value=.92; b.inputs['Sheen Weight'].default_value=.45; b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Sheen Tint'].default_value=(.5,.58,.7,1)
    hs=[]
    for d in ('X','Y'):
        w=N.new('ShaderNodeTexWave'); w.bands_direction=d; w.inputs['Scale'].default_value=5.5; w.inputs['Distortion'].default_value=.7; w.inputs['Detail'].default_value=2; K(u.outputs[0],w.inputs['Vector']); hs.append(w.outputs['Fac'])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; K(hs[0],a.inputs[0]); K(hs[1],a.inputs[1]); bu=N.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.03; bu.inputs['Strength'].default_value=.7; K(a.outputs[0],bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); return m
def make_hand(sc,grip=(0,0,0),roll=0.,mix=.5,wrist=32,left=True,hairs=1500,curl=0.,seed=3):
    n0=set(bpy.data.objects)
    with bpy.data.libraries.load(S+'/hand_rig.blend') as (a,b): b.objects=['rig','arm']
    ao,o=b.objects; [sc.collection.objects.link(x) for x in (ao,o)]; J=json.load(open(S+'/hand_pose.json')); bpy.context.view_layer.update()
    R0={x.name:np.array(x.matrix_local) for x in ao.data.bones}; LN={x.name:x.length for x in ao.data.bones}
    for k,v in J['A'].items(): ao.pose.bones[k].matrix_basis=Matrix((np.array(v)@(rx(curl) if k in('index1','middle1','thumb1') else np.eye(4))).tolist())
    ao.pose.bones['hand'].matrix_basis=Matrix(rx(wrist).tolist()); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=len(me.vertices)
    V=np.empty(n*3,'f'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); Rr=np.empty(n*3,'f'); o.data.vertices.foreach_get('co',Rr); Rr=Rr.reshape(-1,3).astype(float); Nr=np.empty(n*3,'f'); o.data.vertices.foreach_get('normal',Nr); Nr=Nr.reshape(-1,3)
    P={x.name:np.array(x.matrix) for x in ao.pose.bones}
    for k,a_ in (('ring0',-9),('ring1',-7),('little0',-13),('little1',-8)): ao.pose.bones[k].matrix_basis=Matrix((np.array(J['A'][k])@rx(a_)).tolist())
    bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V2=np.empty(n*3,'f'); m2.vertices.foreach_get('co',V2); V2=V2.reshape(-1,3).astype(float)
    H=P['hand']@np.linalg.inv(R0['hand'])
    I,T=[np.array(J['pads'][f][0]) for f in('index','thumb')]; ni=np.array(J['pads']['index'][1]); c=(H@np.r_[I+ni*J['TH']/2,1])[:3]; ni=nn(H[:3,:3]@ni)
    pal=nn(H[:3,:3]@np.array([0,0,-1.])); rad=nn(H[:3,:3]@np.array([-1.,0,0])); t=pal*(1-mix)+rad*mix; t=nn(t-ni*(t@ni)); u=np.cross(ni,t)
    # ---- masks painted from where the joints are
    red=np.zeros(n); cre=np.zeros(n); nail=np.zeros(n); ntip=np.zeros(n); along=np.zeros(n); best=np.full(n,9.)
    for f in('thumb','index','middle','ring','little'):
        for i in range(3):
            M=R0[f'{f}{i}']; q=(Rr-M[:3,3])@M[:3,:3]; L=LN[f'{f}{i}']; d=np.hypot(q[:,0],q[:,2]+.1); s_=1.15 if i else 1.5
            g=np.exp(-((q[:,1]/.75)**2+(q[:,0]/.8)**2))*np.clip(Nr@M[:3,2]*1.3+.1,0,1)*(np.abs(q[:,2])<1.6); red=np.maximum(red,g*(.85 if i else .75)); 
            if i: gc=np.exp(-(q[:,1]/.42)**2)*(d<1.35)*np.clip(np.abs(Nr@M[:3,2])*1.2+.15,0,1); k=gc>cre; cre=np.where(k,gc,cre)
            inside=(d<1.4)&(q[:,1]>-.6)&(q[:,1]<L+.6); k=inside&(np.abs(q[:,1])<best); along=np.where(inside,q[:,1],along)
            if i==2:
                red=np.maximum(red,.8*np.clip((q[:,1]-L*.45)/(L*.5),0,1)*(d<1.4)*(q[:,1]>0)); w=.64 if f=='thumb' else .47 if f=='little' else .55; y0,y1=L*.42,L+.12
                e=((q[:,0]/w)**4+((q[:,1]-(y0+y1)/2)/((y1-y0)/2))**4); z=np.clip((1.12-e)/.2,0,1)*np.clip((Nr@M[:3,2]-.45)/.12,0,1)*(d<1.5); nail=np.maximum(nail,z); ntip=np.maximum(ntip,np.clip((q[:,1]-(y1-.17))/.06,0,1)*(z>0))
    vein=np.zeros(n)
    for ln in ([(-1.6,-1.9),(-1.0,-3.4),(-.9,-5.6),(-.2,-8.6),(.6,-14)],[(1.0,-1.6),(.7,-3.),(-.9,-5.4)],[(3.0,-1.9),(2.2,-3.9),(1.6,-6.2),(1.9,-10),(1.2,-15)],[(.7,-3.),(2.2,-4.6)]):
        for (x0,y0),(x1,y1) in zip(ln,ln[1:]):
            p=np.array([x0,y0]); d=np.array([x1,y1])-p; w_=Rr[:,:2]+.13*np.c_[np.sin(Rr[:,1]*2.3),np.sin(Rr[:,0]*2.9)]; s_=np.clip((w_-p)@d/(d@d),0,1); vein=np.maximum(vein,np.exp(-(np.linalg.norm(w_-p-s_[:,None]*d,axis=1)/.13)**2)*np.clip(Nr[:,2]*2-.6,0,1))
    # ---- place: tool along +x, pinch direction rolled about it
    flip=-1. if left else 1.; Bh=np.stack([t,ni,np.cross(t,ni)],1); cr,sr=math.cos(math.radians(roll)),math.sin(math.radians(roll)); Rw=np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]])@np.diag([1,1,flip])
    X=lambda p:(np.asarray(p)-c)@Bh@Rw.T+np.asarray(grip)
    W=X(V); fk=P['fore']; e0,e1=X(fk[:3,3]),X((fk@np.r_[0,LN['fore'],0,1])[:3])
    me.vertices.foreach_set('co',W.astype('f').ravel()); 
    if left: me.flip_normals()
    for nm,a in(('red',red),('crease',cre),('nail',nail),('ntip',ntip),('along',along),('vein',vein)):
        at=me.attributes.get(nm) or me.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',a.astype('f'))
    me.materials.clear(); me.materials.append(skin()); me.shade_smooth(); me.update(); h=bpy.data.objects.new('hand_skin',me); sc.collection.objects.link(h); h.shape_key_add(name='a'); sk=h.shape_key_add(name='b',from_mix=False); sk.data.foreach_set('co',X(V2).astype('f').ravel())
    for x in(ao,o): bpy.data.objects.remove(x)
    out=[h]; rg=np.random.default_rng(seed)
    # ---- fine hairs on the back of the hand and wrist
    F=np.array([p.vertices[:3] for p in me.polygons]); fc=Rr[F].mean(1); fn=Nr[F].mean(1); k=(fc[:,1]<-1.5)&(fn[:,2]>.05)|((fn[:,2]>.6)&(fc[:,1]>.4)&(fc[:,1]<2.4)&(fc[:,0]>-3.4)); pr=k*np.where(fc[:,1]<-7,1.,np.where(fc[:,1]<-1.5,.35*(fc[:,0]>.2)+.10,.25)); pr=pr*np.linalg.norm(np.cross(Rr[F[:,1]]-Rr[F[:,0]],Rr[F[:,2]]-Rr[F[:,0]]),axis=1); pr/=pr.sum(); ix=rg.choice(len(F),hairs,p=pr)
    N_=np.empty(n*3,'f'); me.vertices.foreach_get('normal',N_); N_=N_.reshape(-1,3); fd=nn(W[Rr[:,1].argmax()]-e0); cu=bpy.data.curves.new('hair','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0032; cu.bevel_resolution=0
    uln=nn(W[Rr[:,0].argmax()]-W[Rr[:,0].argmin()])
    for f in ix:
        w=rg.dirichlet((1,1,1)); p=w@W[F[f]]; nv=nn(w@N_[F[f]]); d=nn(fd*.8+uln*.55+rg.normal(0,.28,3)); d=nn(d-nv*(d@nv)); L=rg.uniform(.35,1.05)*(1. if fc[f][1]<-7 else .6); s_=np.linspace(0,1,6); pt=p+np.outer(s_*L,d)+np.outer(L*.34*np.sin(s_*2.2)*.8,nv); q=cu.splines.new('POLY'); q.points.add(5); q.points.foreach_set('co',np.c_[pt,np.ones(6)].ravel().astype('f')); q.points.foreach_set('radius',np.linspace(1,.15,6).astype('f'))
    hm=bpy.data.materials.new('hairm'); hm.use_nodes=True; hb=hm.node_tree.nodes['Principled BSDF']; hb.inputs['Base Color'].default_value=(.10,.045,.02,1); hb.inputs['Roughness'].default_value=.4; cu.materials.append(hm); ho=bpy.data.objects.new('hand_hair',cu); sc.collection.objects.link(ho); out.append(ho)
    # ---- sleeve: soft cuff, then folds
    ax=nn(e0-e1); a1=nn(np.cross(ax,[0,1,0])); a2=np.cross(ax,a1); q=W-e1; along_=q@ax; ang=np.arctan2(q@a2,q@a1); ns,nt=420,360; sv=np.linspace(4.6,78,ns); tt=np.linspace(0,2*np.pi,nt,endpoint=False); ph=rg.uniform(0,6.28,40)
    # forearm outline at a few stations, held constant past the elbow
    st=np.linspace(4,24,11); prof=np.zeros((len(st),nt)); cen=np.zeros((len(st),2))
    for i,s0 in enumerate(st):
        k=np.abs(along_-s0)<.8; xy=np.c_[q[k]@a1,q[k]@a2]; cen[i]=(xy.max(0)+xy.min(0))/2; d=xy-cen[i]; an=np.arctan2(d[:,1],d[:,0]); r=np.linalg.norm(d,axis=1); od=np.argsort(an); prof[i]=np.interp(tt,np.r_[an[od]%(2*np.pi)][np.argsort(an[od]%(2*np.pi))],r[od][np.argsort(an[od]%(2*np.pi))],period=2*np.pi)
    prof=np.array([np.convolve(np.r_[p[-20:],p,p[:20]],np.ones(41)/41,'same')[20:-20] for p in prof]); SV=[]
    for s0 in sv:
        r=np.array([np.interp(min(s0,24),st,prof[:,j]) for j in range(0,nt,1)]); cc=np.array([np.interp(min(s0,24),st,cen[:,j]) for j in(0,1)]); cuff=1/(1+math.exp((s0-10.2)/.35)); g=.28+.95*(1-cuff)*(1-math.exp(-max(s0-9.6,0)/2.2))+.45*(1-cuff)*math.exp(-((s0-11.3)/1.1)**2)+.05*max(s0-20,0)
        rib=.055*np.sin(tt*62)*cuff; fo=(1-cuff)*sum(a*np.sin(k*tt+f*s0+p+1.1*np.sin(tt*2+p*2)+.7*np.sin(s0*.33+p)) for a,k,f,p in((.20,2,.95,ph[0]),(.16,3,-1.35,ph[1]),(.11,1,2.1,ph[2]),(.08,4,1.8,ph[3]),(.05,6,-2.7,ph[4]))); roll_=.10*math.exp(-((s0-4.6)/.18)**2)
        R_=r+g+rib+np.abs(fo)*1.5-.12*(1-cuff)+roll_*0; SV.append(e1+ax*s0+np.outer(cc[0]+R_*np.cos(tt),a1)+np.outer(cc[1]+R_*np.sin(tt),a2))
    r=np.array([np.interp(4.6,st,prof[:,j]) for j in range(nt)]); inn=[]
    for d_,g in((-.0,.17),(.5,.12),(3.,.10)): inn.append(e1+ax*(4.6+d_+.0)+np.outer(cen[0][0]+(r+g)*np.cos(tt),a1)+np.outer(cen[0][1]+(r+g)*np.sin(tt),a2))
    G=inn[::-1]+[SV[0]*.5+inn[0]*.5-ax*.12]+SV; Vv=np.concatenate(G); nr=len(G); Fc=[(i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j) for i in range(nr-1) for j in range(nt)]
    ms=bpy.data.meshes.new('sleeve'); ms.from_pydata(Vv.tolist(),[],Fc); uv=ms.uv_layers.new(name='UVMap'); li=np.empty(len(ms.loops),'i'); ms.loops.foreach_get('vertex_index',li); jj=(li%nt).astype(float); uj=np.arange(len(li))%4; jj=np.where((jj==0)&((uj==1)|(uj==2)),nt,jj); uv.data.foreach_set('uv',np.c_[jj/nt*26,(li//nt)*.18].ravel().astype('f')); ms.materials.append(cloth()); ms.shade_smooth(); so=bpy.data.objects.new('hand_sleeve',ms); sc.collection.objects.link(so); out.append(so)
    return out,dict(elbow=e0,wrist=e1)
