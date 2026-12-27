"""Step 3. Background and words on top of the frames.
words.py video1 FRAMES_FOLDER OUT_FOLDER START STOP STEP SCALE"""
import sys,os,json,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter; import importlib; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/timeline'); S=importlib.import_module(sys.argv.pop(1)); ss=S.ss
src,out=sys.argv[1:3]; a,b,st=map(int,sys.argv[3:6]); SC=float(sys.argv[6]); os.makedirs(out,exist_ok=True); RW,RH=getattr(S,'RES',(1440,1800)); W,H=int(RW*SC),int(RH*SC); q=SC*4/3; VH=RH*.75
INT=HERE+'/assets/InterTight.ttf'
def F(s,w=700): f=ImageFont.truetype(INT,max(4,round(s*q))); f.set_variation_by_axes([w]); return f
y,x=np.mgrid[0:H,0:W]/q; g=np.exp(-(((x-RW*.75*.62)/(760*RW/1440))**2+((y-VH*.42)/780)**2)); BG=np.array([22,28,38])[None,None]+g[...,None]*np.array([34,44,58]); SHADE=(np.clip(1-y/480,0,1)**1.7*225/255)[...,None]
C=S.WORDS
BANDS=[]      # dark band behind the words: stays on across short gaps, so it doesn't blink between lines
for c in sorted(C):
    if BANDS and c[0]-BANDS[-1][1]<.7: BANDS[-1][1]=max(c[1],BANDS[-1][1])
    else: BANDS.append([c[0],c[1]])
GOLD=(255,190,92); fT,fS,fL=F(66),F(42,640),F(27,560)
def fade(t,a,b): return min(ss(t,a,a+.22),1-ss(t,b-.2,b))
def txt(L,xy,s,f,col,al,anchor='la'):
    d=ImageDraw.Draw(L); d.text(xy,s,font=f,fill=(*col,int(255*al)),anchor=anchor)
def over(im,L): im.alpha_composite(L)
AW=S.ARROWS; TW=S.TWISTS; DK=np.array([3,4,6.])[None,None]
for f in range(a,b,st):
    p=f'{src}/{f:05d}.png'; m=json.load(open(p[:-3]+'json')); t=v0=m['v']; r=np.asarray(Image.open(p).convert('RGBA').resize((W,H),Image.LANCZOS) if SC!=1 else Image.open(p).convert('RGBA')).astype('f4'); al=r[...,3:]/255; v=r[...,:3]*al+(BG*(1-m['dark'])+DK*m['dark'])*(1-al)
    ep=f'{src}/e_{f:05d}.jpg'
    if os.path.exists(ep) and S.BLOOM(v0)>0:
        g8=Image.open(ep).convert('RGB').resize((W//2,H//2),Image.LANCZOS); b1,b2=[np.asarray(g8.filter(ImageFilter.GaussianBlur(z*q/2)).resize((W,H),Image.BILINEAR)).astype('f4') for z in(9,34)]; v=v+S.BLOOM(v0)*(.5*b1+.8*b2)
   
    act=[c for c in C if c[0]<v0<c[1]]; k=max([fade(v0,*c) for c in BANDS if c[0]<v0<c[1]]+[0]); v=v*(1-SHADE*k)+np.array([12,16,22])*SHADE*k
    v+=np.random.default_rng(f).normal(0,1.1,(H,W,1)); im=Image.fromarray(np.clip(v,0,255).astype('uint8')).convert('RGBA'); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for c0,c1,ls,think in act:
        yy=70
        if think: k=fade(v0,c0,c1); txt(L,(56*q,66*q),'Claude thinks:',fS,GOLD,k); yy=124
        for i,l in enumerate(ls):
            s0=c0+(.25 if think else 0)
            if isinstance(l,tuple): s0,l=l
            k=fade(v0,s0,c1); w=d.textlength(l,font=fT); assert w<W-100*q,(l,w); txt(L,(56*q,(yy+78*i+14*(1-ss(v0,s0,s0+.3)))*q),l,fT,(255,255,255),k)
    for t0,t1,i,up in AW:
        if t0<t<t1:
            k=fade(t,t0,t1); (x0,y0),(x1,y1)=np.array(m['cut'][i])*SC; u=ss(t,t0,t0+.35); bob=-10*q*abs(np.sin((t-t0-.35)*5))*(t>t0+.35); sg=-1 if up else 1; tip=(y0-14*q) if not up else (y0-122*q); tail=tip-sg*108*q; o=(-sg*(1-u)*70*q)+sg*bob; tip+=o; tail+=o; c=(*GOLD,int(255*k)); d.line([(x0,tail),(x0,tip-sg*20*q)],fill=c,width=int(11*q)); d.polygon([(x0-24*q,tip-sg*26*q),(x0+24*q,tip-sg*26*q),(x0,tip)],fill=c)
    for t0,t1 in TW:
        if t0<t<t1:
            k=fade(t,t0,t1); A=np.array(m['arc'])*SC; n=int(6+(len(A)-6)*ss(t,t0,t0+.55)); A=A[:n]; c=(*GOLD,int(255*k)); LL=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); dd=ImageDraw.Draw(LL); A2=A*2; dd.line([tuple(p) for p in A2],fill=c,width=int(22*q),joint='curve'); e=A2[-1]; vv=e-A2[-4]; vv=vv/(np.linalg.norm(vv)+1e-6); w=np.array([-vv[1],vv[0]]); dd.polygon([tuple(e+w*50*q),tuple(e-w*50*q),tuple(e+vv*68*q)],fill=c); L.alpha_composite(LL.resize((W,H),Image.LANCZOS))
    for a0,a1 in getattr(S,'MARK',[]):
        if a0<t<a1:
            k=fade(t,a0,a1); (h0,h1),(p0,p1)=np.array(m['pin'])*SC; x1=W*.60; f_=F(34,640)
            def ln(y,x0,c,lab,below):
                d.line([(x0,y),(x1,y)],fill=(*c,int(255*k)),width=max(1,int(5*q))); txt(L,(x1+14*q,y+(6*q if below else -44*q)),lab,f_,c,k)
            y_h,y_p=(h0[1]+h1[1])/2,(p0[1]+p1[1])/2; ln(y_h,h0[0],(225,232,240),'Key 1 held it here',False); k*=ss(t,a0+1.95,a0+2.25); ln(y_p,p0[0],GOLD,'It belongs here',True)
    if m.get('ghosta',0)>0:
        g=Image.open(f'{src}/g_{f:05d}.png').resize((W,H),Image.LANCZOS); n_=max(3,int(4*q)|1); e_=np.asarray(g.filter(ImageFilter.MaxFilter(n_))).astype('f4')-np.asarray(g.filter(ImageFilter.MinFilter(n_))); yy_,xx_=np.mgrid[0:H,0:W]/q; e_*=((xx_*1.0+yy_*1.0)%22<13); LL=np.zeros((H,W,4),'u1'); LL[...,:3]=(235,240,246); LL[...,3]=np.clip(e_*m['ghosta']*.9,0,255); L.alpha_composite(Image.fromarray(LL))
    if 'edge' in m:
        A=np.array(m['edge'])*SC*2; LL=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); ImageDraw.Draw(LL).line([tuple(p) for p in A],fill=(255,214,130,int(255*m['edge_a'])),width=int(22*q),joint='curve'); L.alpha_composite(LL.resize((W,H),Image.LANCZOS))
    if 'old' in m:
        for a0,a1 in getattr(S,'LABS',[]):
            if a0<t<a1:
                k=fade(t,a0,a1); O_=np.array(m['old'])*SC; N_=np.array(m['new'])*SC; LL=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); dd=ImageDraw.Draw(LL); g_=np.abs(O_[:,1]-N_[:,1])
                for i in range(len(O_)-1):
                    if max(g_[i],g_[i+1])>.6*q: dd.polygon([tuple(2*O_[i]),tuple(2*O_[i+1]),tuple(2*N_[i+1]),tuple(2*N_[i])],fill=(*GOLD,int(120*k)))
                for i in range(0,len(O_)-1):
                    if max(g_[i],g_[i+1])>.6*q: dd.line([tuple(2*N_[i]),tuple(2*N_[i+1])],fill=(*GOLD,int(255*k)),width=int(9*q))
                s_=0.
                for i in range(len(O_)-1):
                    e_=float(np.linalg.norm(O_[i+1]-O_[i])); n_=max(1,int(e_/(3*q)))
                    for j in range(n_):
                        if (s_+e_*j/n_)%(26*q)<16*q: dd.line([tuple(2*(O_[i]+(O_[i+1]-O_[i])*j/n_)),tuple(2*(O_[i]+(O_[i+1]-O_[i])*(j+1)/n_))],fill=(235,240,246,int(235*k)),width=int(7*q))
                    s_+=e_
                L.alpha_composite(LL.resize((W,H),Image.LANCZOS))
    def label(s,k,right=False):
        if k<=0 or getattr(S,'NOLABELS',False): return
        X=(W-56*q) if right else 56*q; Y=(VH-62)*q; an='ra' if right else 'la'; b_=d.textbbox((X,Y),s,font=fL,anchor=an); d.rounded_rectangle((b_[0]-14*q,b_[1]-10*q,b_[2]+14*q,b_[3]+11*q),10*q,fill=(14,18,24,int(235*k))); d.text((X,Y),s,font=fL,fill=(214,221,230,int(255*k)),anchor=an)
    sim=getattr(S,'ONLYSIM',False); cu=0 if sim else m['cut_away']; label(S.CUTLABEL(v0) if cu else '',cu); label('Simulation',1-cu if cu in(0,1) else max(0,1-2*cu)); label(*S.ENDLABEL(v0),True) if not sim else None
    for a0,a1 in getattr(S,'LABS',[]): label('New key each try. Dashed: the old one.',fade(t,a0,a1) if a0<t<a1 else 0,True)
    if hasattr(S,'NOTE'): label(*S.NOTE(v0),True)
    over(im,L); im.convert('RGB').save(f'{out}/{f:05d}.png',compress_level=1)
