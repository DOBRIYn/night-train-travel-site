# Landschaft als Streifen (kachelbar in x). Blender -b -P land.py -- OUT namen
import bpy,sys,math,time,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; WANT=a[1].split(',')
def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=True
    sc.cycles.device='GPU'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.sample_clamp_indirect=5; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True
def welt(c,s):
    b=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def sonne(e,c=(1,.95,.88),rx=52,rz=-48):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=.02; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(rx),0,math.radians(rz)); sc.collection.objects.link(o); return o
def mat(n,c,r=.8,e=0,noise=0,scale=3,rnd=0,stretch=(1,1,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    if noise:
        t=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; q=nt.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=8; q.inputs['Roughness'].default_value=.65; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-noise; mr.inputs[4].default_value=1+noise
        h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*c,1); nt.links.new(t.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],q.inputs['Vector']); nt.links.new(q.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],b.inputs['Base Color'])
    return m
def cube(x,y,z,w,d,h,m,rz=0,ry=0):
    v=[(sx*w/2,sy*d/2,sz*h/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return mesh(v,f,m,(x,y,z),(0,ry,rz))
def mesh(v,f,m,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new('o',me); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return o
def dach(x,y,z,w,d,h,m,ov=.4):
    W,D=w/2+ov,d/2+ov; return mesh([(-W,-D,0),(W,-D,0),(W,D,0),(-W,D,0),(-W,0,h),(W,0,h)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(0,3,2,1)],m,(x,y,z))
def giebel(x,y,z,w,d,h,m,wm):   # Giebel zum Zug
    W,D=w/2+.35,d/2; mesh([(-W,-D-.3,0),(0,-D-.3,h),(0,D,h),(-W,D,0)],[(0,1,2,3)],m,(x,y,z)); mesh([(W,-D-.3,0),(0,-D-.3,h),(0,D,h),(W,D,0)],[(1,0,3,2)],m,(x,y,z)); mesh([(-w/2,-D,0),(w/2,-D,0),(0,-D,h*.94)],[(0,1,2)],wm,(x,y,z))
LV=[]
def leaves(P,rad,C): LV.append((P,rad,C))
def flush(W,rng,wrap=True,trans=.35):
    by={}
    for P,r,C in LV: by.setdefault(P.shape[1],[]).append((P,np.full(len(P),r) if np.isscalar(r) else r,C))
    LV.clear()
    for k,l in by.items():
        P=np.concatenate([q[0] for q in l]); R=np.concatenate([q[1] for q in l]); C=np.concatenate([q[2] for q in l])
        if wrap:
            i=P[:,0,0]<-W/2+14; j=P[:,0,0]>W/2-14; s=np.array([W,0,0]); P,R,C=np.concatenate([P,P[i]+s,P[j]-s]),np.concatenate([R,R[i],R[j]]),np.concatenate([C,C[i],C[j]])
        n=len(P); c=bpy.data.hair_curves.new('c'); c.add_curves([k]*n); c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); q=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); q.data.foreach_set('value',(R[:,None]*np.linspace(1,.35,k)[None]).astype(np.float32).ravel()); w=c.attributes.new('col','FLOAT_COLOR','CURVE'); w.data.foreach_set('color',np.concatenate([C,np.ones((n,1))],1).astype(np.float32).ravel())
        m=bpy.data.materials.new('l'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; at=N('ShaderNodeAttribute'); at.attribute_name='col'; d=N('ShaderNodeBsdfDiffuse'); t=N('ShaderNodeBsdfTranslucent'); x=N('ShaderNodeMixShader'); x.inputs[0].default_value=trans; o=N('ShaderNodeOutputMaterial'); L=nt.links.new; L(at.outputs['Color'],d.inputs[0]); L(at.outputs['Color'],t.inputs[0]); L(d.outputs[0],x.inputs[1]); L(t.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); c.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('c',c))
def ast(p0,p1,r,rng,n=1):
    s=np.linspace(0,1,6)[None,:,None]; P=np.array(p0)[None,None]*(1-s)+np.array(p1)[None,None]*s+rng.normal(0,.05,(1,6,3))*s; leaves(P,np.array([r]),np.array([[.055,.042,.032]]))
def baum(x,y,z,R,h,rng,leaf=.13,q=16000,hue=None):
    cz=z+h*.60; m=int(48+R*6); c=rng.normal(size=(m,3)); c/=np.linalg.norm(c,axis=1)[:,None]; c*=rng.uniform(.25,.86,(m,1)); ex=np.array([R,R*.8,h*.42]); ci=rng.integers(0,m,q); d=rng.normal(size=(q,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=(c[ci]*rng.uniform(.82,1.12,(q,1))+d*np.abs(rng.normal(0,.62,(q,1)))*rng.uniform(.14,.30,(m,1))[ci]*np.array([1.25,1,.8]))*ex+np.array([x,y,cz]); f=rng.normal(size=p.shape)*leaf*.5
    b=np.array([.070,.112,.028]) if hue is None else np.array(hue); leaves(np.stack([p-f,p,p+f],1),leaf*.32,b*rng.uniform(.75,1.25)*rng.uniform(.6,1.4,(q,1)))
    ast((x,y,z-.3),(x+rng.normal(0,.2),y,cz),.022*h,rng)
    for i in range(0,m,2): ast((x,y,z+h*rng.uniform(.25,.5)),tuple(c[i]*ex*.9+np.array([x,y,cz])),.006*h,rng)
def fichte(x,y,z,R,h,rng,q=9000):
    t=rng.random(q)**.72; an=rng.uniform(0,6.283,q); lay=(t*h/.75); rr=R*(1-t)**.85*(.72+.28*np.abs(np.sin(lay*3.1416)))*rng.uniform(.35,1,q)**.5; p=np.stack([x+np.cos(an)*rr,y+np.sin(an)*rr,z+.05*h+t*h*.95-rr*.22],1); f=np.stack([np.cos(an),np.sin(an),-.45+0*an],1)*rng.uniform(.10,.24,(q,1))*(1-.86*t[:,None]); leaves(np.stack([p-f,p,p+f],1),.045,np.array([.030,.058,.030])*rng.uniform(.6,1.45,(q,1))); ast((x,y,z-.3),(x,y,z+h*.97),.014*h,rng)
def busch(x,y,z,R,h,rng,q=5000,leaf=.09):
    d=rng.normal(size=(q,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2]); p=d*rng.uniform(.55,1.05,(q,1))*np.array([R,R*.7,h])*(1+.25*np.sin(d[:,:1]*9+x))+np.array([x,y,z]); f=rng.normal(size=p.shape)*leaf*.5; leaves(np.stack([p-f,p,p+f],1),leaf*.3,np.array([.062,.090,.026])*rng.uniform(.6,1.4)*rng.uniform(.6,1.4,(q,1)))
def halme(W,ymin,ymax,n,h,rng,dry=.35):
    x=rng.uniform(-W/2,W/2,n); y=rng.uniform(ymin,ymax,n); hh=rng.gamma(7,1/7,n)*h; s=np.linspace(0,1,4)[None]; b=rng.normal(0,.28,n)*hh; P=np.stack([x[:,None]+b[:,None]*s**2,y[:,None]+0*s,hh[:,None]*(s-.12*s**2)],2); k=(rng.random(n)<dry)[:,None]; leaves(P,rng.uniform(.0025,.005,n)*h*1.6,np.where(k,[[.34,.27,.12]],[[.085,.13,.036]])*rng.uniform(.6,1.3,(n,1)))
def cam_o(W,H,px,z0=0):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=W; c.clip_end=5000; o=bpy.data.objects.new('c',c); o.location=(0,-400,z0+H/2); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=px; sc.render.resolution_y=int(round(px*H/W))
def shot(n,s=24): t=time.time(); sc.cycles.samples=s; sc.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True); print('done',n,round(time.time()-t,1),flush=True)
def nacht(): 
    for o in sc.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.data.energy=0
    welt((0,0,0),0)
WARM=[(1,.58,.24),(1,.70,.38),(1,.82,.58),(.85,.92,1)]
def fenster_(x,y,z,w,h,rng,on,glas,lit,fr):
    cube(x,y-.04,z,w+.22,.05,h+.22,fr); m=lit[rng.choice(4,p=[.42,.33,.2,.05])] if rng.random()<on else glas; cube(x,y-.09,z,w,.03,h,m); cube(x,y-.12,z,.07,.02,h,fr); cube(x,y-.12,z+h*.18,w,.02,.06,fr)
def lits(s): return [mat('l%d'%i,c,.5,s*(.7+.2*i)) for i,c in enumerate(WARM)]
def set_lit(l,s):
    for i,m in enumerate(l): next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=s*(.7+.2*i)
def haus(x,y,z,w,d,h,rng,on,lit,glas,fr,wall,roof,g=False):
    cube(x,y,z+h/2,w,d,h,wall); rh=w*.42 if g else d*.45; (giebel(x,y,z+h,w,d,rh,roof,wall) if g else dach(x,y,z+h,w,d,rh,roof)); cube(x+w*.22,y,z+h+rh*.85,.6,.6,1.6,wall)
    n=max(2,int(w/2.4)); 
    for f in range(int(h/2.7)):
        for i in range(n): fenster_(x-w/2+w*(i+.5)/n,y-d/2,z+1.55+2.75*f,1.0,1.35,rng,on,glas,lit,fr)
    if g: fenster_(x,y-d/2,z+h+rh*.32,.9,1.1,rng,on,glas,lit,fr)
def lampe(x,y,h,e,c=(1,.66,.34)):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=.15; o=bpy.data.objects.new('p',l); o.location=(x,y,h); sc.collection.objects.link(o); return o
def grund(W,m,d=60): mesh([(-W,-6,0),(W,-6,0),(W,d,0),(-W,d,0)],[(0,1,2,3)],m)
def tag(): welt((.62,.74,.92),.75); return sonne(3.1)
# ---------------------------------------------------------------- Streifen
def baeume():   # 90 x 17 m
    r=np.random.default_rng(11); W=90; xs=[-40,-31,-22,-6,1,9,27,36]
    for x in xs:
        baum(x+r.normal(0,1.2),r.uniform(-1,3),0,r.uniform(3.0,4.7),r.uniform(9.5,15),r,.17,26000,[.082,.115,.026] if r.random()<.4 else None)
    for x in(-15.5,-13,17.5,20): baum(x,1,0,1.15,r.uniform(12,15.5),r,.13,12000,[.075,.12,.035])
    for i in range(30): busch(r.uniform(-45,45),r.uniform(-1,2),0,r.uniform(1,2.4),r.uniform(.8,2.2),r,5000,.12)
    halme(W,-2,-1,26000,.8,r); flush(W,r); tag(); cam_o(W,17,4096); shot('baeume')
def wald():     # 190 x 20 m
    r=np.random.default_rng(5); W=190
    for i in range(150):
        x=-95+190*i/150+r.normal(0,.8); y=r.uniform(0,9); s=.5+.5*math.sin(x*2*math.pi/95*2)
        if r.random()<.35+.5*s: fichte(x,y,0,r.uniform(1.9,2.8),r.uniform(10,18.5),r,5200)
        else: baum(x,y,0,r.uniform(2.6,4.2),r.uniform(8,13),r,.24,6000)
    for i in range(90): busch(r.uniform(-95,95),-2,0,r.uniform(1.5,3),r.uniform(1,2.8),r,2200,.2)
    flush(W,r); tag(); cam_o(W,20,4096); shot('wald')
def busch_():   # 26 x 3.2 m, direkt am Gleis
    r=np.random.default_rng(8); W=26
    for i in range(26): busch(r.uniform(-13,13),r.uniform(0,1),0,r.uniform(.5,1.3),abs(r.normal(.8,.55))+.25,r,6500,.07)
    halme(W,-1,1,34000,.75,r,.45); flush(W,r); tag(); cam_o(W,3.2,3072); shot('busch')
def dorf():     # 150 x 27 m
    r=np.random.default_rng(21); W=150; lit=lits(0); glas=mat('g',(.05,.065,.08),.15); fr=mat('f',(.62,.60,.55)); roofs=[mat('r%d'%i,c,.85,0,.35,2,stretch=(1,1,6)) for i,c in enumerate([(.24,.085,.05),(.17,.07,.05),(.11,.10,.10),(.29,.12,.07)])]; walls=[mat('w%d'%i,c,.9,0,.12,.6) for i,c in enumerate([(.62,.56,.45),(.70,.68,.62),(.55,.42,.27),(.60,.50,.42),(.44,.46,.46)])]
    grund(150,mat('gr',(.09,.12,.045),.95,0,.3,.4)); x=-62
    while x<62:
        w=r.uniform(8,12.5)
        if abs(x-6)<9: x+=10; continue
        haus(x,r.uniform(0,9),0,w,r.uniform(7,9),r.uniform(3.2,6.2),r,.42,lit,glas,fr,walls[r.integers(5)],roofs[r.integers(4)],r.random()<.55); x+=w+r.uniform(1.5,8)
    kw=walls[1]; cube(6,6,4,9,16,8,kw); dach(6,6,8,9,16,6.5,roofs[2]); cube(-.4,3,8.5,4.6,4.6,17,kw); mesh([(-2.6,-2.6,0),(2.6,-2.6,0),(2.6,2.6,0),(-2.6,2.6,0),(0,0,8.6)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],roofs[2],(-.4,3,17)); cube(-.4,.66,14.2,1.5,.1,1.5,fr)
    for i in(-1,0,1): cube(6+i*2.6,-2.05,4.4,1.0,.1,3.6,lit[1])
    for i in range(17): baum(r.uniform(-73,73),r.uniform(9,16),0,r.uniform(2.4,4),r.uniform(6.5,11),r,.2,7000)
    for i in range(34): busch(r.uniform(-74,74),r.uniform(-5.5,-4.5),0,r.uniform(.8,2.2),r.uniform(.7,1.7),r,2500,.13)
    flush(W,r); tag(); cam_o(W,27,4096); shot('dorf_t'); nacht(); set_lit(lit,.85)
    for x in range(-68,70,17): lampe(x,-4.9,5,230); cube(x,-4.9,5.1,.5,.3,.12,lit[1])
    shot('dorf_n',40)
def stadt():    # 200 x 44 m
    r=np.random.default_rng(4); W=200; lit=lits(0); glas=mat('g',(.055,.07,.085),.12); fr=mat('f',(.58,.56,.52)); roofs=[mat('r%d'%i,c,.8,0,.3,1.5) for i,c in enumerate([(.20,.085,.055),(.10,.095,.10),(.15,.14,.14)])]; walls=[mat('w%d'%i,c,.9,0,.10,.4) for i,c in enumerate([(.60,.52,.40),(.68,.64,.56),(.50,.36,.27),(.42,.30,.25),(.52,.53,.50),(.62,.47,.36)])]; sims=mat('s',(.66,.62,.54)); dark=mat('d',(.05,.05,.055),.6)
    for reihe,(y0,hz) in enumerate([(16,1.25),(0,1)]):
        x=-100+reihe*3
        while x<98:
            w=min(r.uniform(9,17),100-x+reihe*3); 
            if w<6: break
            fl=int(r.integers(3,6)); h=(fl*3.5+1.2)*hz; m=walls[r.integers(6)]; cx=x+w/2; y=y0+r.uniform(-.4,.4); cube(cx,y,h/2,w,11,h,m); cube(cx,y-5.6,h,w+.3,.5,.45,sims); cube(cx,y-5.55,4.1,w,.2,.22,sims); k=r.random()
            rh=r.uniform(2.6,4.4); mesh([(-w/2,-5.6,0),(w/2,-5.6,0),(w/2,5.6,0),(-w/2,5.6,0),(-w/2+.6,-3,rh),(w/2-.6,-3,rh),(w/2-.6,3,rh),(-w/2+.6,3,rh)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],roofs[r.integers(3)],(cx,y,h))
            for j in range(int(r.integers(1,4))): cube(cx+r.uniform(-w*.4,w*.4),y+r.uniform(-2,2),h+rh+.7,.9,.7,1.9,walls[3]); 
            n=int(w/2.5)
            for f in range(fl):
                for i in range(n): fenster_(cx-w/2+w*(i+.5)/n,y-5.5,(2.1+3.5*f+(1.2 if f else 0))*hz,1.1,1.9 if f else 2.2,r,.40 if f else .25,glas,lit,fr)
            if rh>3.2:
                for i in range(max(1,n//2)): xx=cx-w/2+w*(i+.5)/max(1,n//2); cube(xx,y-4.7,h+1.35,1.5,1.6,1.7,m); fenster_(xx,y-5.5,h+1.35,.9,1.1,r,.4,glas,lit,fr)
            x+=w+(.0 if r.random()<.8 else r.uniform(2,5))
    kx=38; cube(kx,30,19,8,8,38,walls[2]); mesh([(-4.4,-4.4,0),(4.4,-4.4,0),(4.4,4.4,0),(-4.4,4.4,0),(0,0,11.5)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('ku',(.10,.24,.20),.5),(kx,30,38)); [cube(kx+dx,25.9,z,.9,.1,2.6,glas) for dx in(-1.6,0,1.6) for z in(33,24)]
    for i in range(26): baum(r.uniform(-98,98),-8.5,0,r.uniform(2,3.2),r.uniform(6,9),r,.2,6000)
    flush(W,r); tag(); cam_o(W,50,4096); shot('stadt_t'); nacht(); set_lit(lit,.80)
    for x in range(-92,98,23): lampe(x,-9.8,7,420); cube(x,-9.9,7.1,.7,.3,.14,lit[1])
    shot('stadt_n',40)
def noise(nx,ny,fx,fy,r):   # Gradientrauschen, periodisch in x
    g=r.uniform(0,6.2832,(fx,fy+2)); X=np.linspace(0,fx,nx,endpoint=False)[:,None]*np.ones((1,ny)); Y=np.ones((nx,1))*np.linspace(0,fy,ny)[None]; i=X.astype(int); j=Y.astype(int); u,v=X-i,Y-j; s=lambda t:t*t*t*(t*(t*6-15)+10); q=lambda a,b,du,dv:np.cos(g[a%fx,b])*du+np.sin(g[a%fx,b])*dv
    A=q(i,j,u,v); B=q(i+1,j,u-1,v); C=q(i,j+1,u,v-1); D=q(i+1,j+1,u-1,v-1); su,sv=s(u),s(v); return (A*(1-su)+B*su)*(1-sv)+(C*(1-su)+D*su)*sv
def berge():    # 200 x 46 Einheiten
    r=np.random.default_rng(17); W=200; nx,ny=2600,420; Z=np.zeros((nx,ny)); amp=1; w=np.ones((nx,ny))
    for o in range(8):
        f=2**o; n=1-np.abs(noise(nx,ny,5*f,2*f,r))*1.9; n=np.clip(n,0,1)**1.75; Z+=n*amp*w; w=np.clip(n*1.5,0,1); amp*=.47
    big=noise(nx,ny,7,2,r)*.5+.75; Y=np.linspace(0,1,ny)[None]; Z=(Z/1.75)*big; env=np.clip(Y*1.5,0,1)**.9; Z=Z*env*43-1.2; Z-=Z[:,:1]*0
    x=np.linspace(-W/2,W/2,nx,endpoint=False); x=np.append(x,W/2); Z=np.vstack([Z,Z[:1]]); yy=np.linspace(0,78,ny); V=np.stack([np.repeat(x[:,None],ny,1),np.repeat(yy[None],nx+1,0),Z],2).reshape(-1,3)
    me=bpy.data.meshes.new('b'); i=(np.arange(nx)[:,None]*ny+np.arange(ny-1)[None]).ravel(); F=np.stack([i,i+ny,i+ny+1,i+1],1); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o)
    m=bpy.data.materials.new('b'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.95; ge=N('ShaderNodeNewGeometry'); s1=N('ShaderNodeSeparateXYZ'); s2=N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'],s1.inputs[0]); L(ge.outputs['Position'],s2.inputs[0]); q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=.35; q.inputs['Detail'].default_value=10; L(ge.outputs['Position'],q.inputs['Vector'])
    ma=N('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=30; L(s1.outputs[2],ma.inputs[0]); L(s2.outputs[2],ma.inputs[2]); mb=N('ShaderNodeMath'); mb.operation='MULTIPLY_ADD'; mb.inputs[1].default_value=16; L(q.outputs[0],mb.inputs[0]); L(ma.outputs[0],mb.inputs[2]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=44; mr.inputs[2].default_value=48; L(mb.outputs[0],mr.inputs[0]); wa=N('ShaderNodeMapRange'); wa.inputs[1].default_value=16; wa.inputs[2].default_value=8; mc=N('ShaderNodeMath'); mc.operation='MULTIPLY_ADD'; mc.inputs[1].default_value=8; mc.inputs[2].default_value=-4; L(q.outputs[0],mc.inputs[0]); md=N('ShaderNodeMath'); L(mc.outputs[0],md.inputs[0]); L(s2.outputs[2],md.inputs[1]); L(md.outputs[0],wa.inputs[0])
    x1=N('ShaderNodeMix'); x1.data_type='RGBA'; x1.inputs[6].default_value=(.20,.19,.19,1); x1.inputs[7].default_value=(.045,.075,.045,1); L(wa.outputs[0],x1.inputs[0]); x2=N('ShaderNodeMix'); x2.data_type='RGBA'; x2.inputs[7].default_value=(.86,.89,.94,1); L(mr.outputs[0],x2.inputs[0]); L(x1.outputs[2],x2.inputs[6]); L(x2.outputs[2],b.inputs['Base Color']); me.materials.append(m)
    welt((.45,.60,.95),.55); sonne(4.2,(1,.80,.62),66,-62); cam_o(W,46,4096); shot('berge',32)
def venedig():  # 260 x 46 m
    r=np.random.default_rng(9); W=260; wl=[mat('w%d'%i,c,.9,0,.12,.5) for i,c in enumerate([(.66,.38,.24),(.72,.56,.38),(.60,.30,.22),(.76,.68,.56)])]; rf=mat('r',(.38,.16,.09),.9); gl=mat('g',(.09,.08,.08)); st=mat('st',(.80,.77,.70)); ku=mat('k',(.46,.52,.52),.5); x=-128
    def zwiebel(x,y,z,R):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R,location=(x,y,z),segments=48,ring_count=24); o=bpy.context.object; o.scale=(1,1,1.12); o.data.materials.append(ku); bpy.ops.object.shade_smooth(); cube(x,y,z+R*1.35,R*.28,R*.28,R*.6,st); bpy.ops.mesh.primitive_cylinder_add(radius=R*1.04,depth=R*1.0,location=(x,y,z-R*.45)); bpy.context.object.data.materials.append(st)
    def turm(x,y,h,b=6):
        cube(x,y,h/2,b,b,h,wl[2]); cube(x,y,h+2,b*1.06,b*1.06,4.4,st); mesh([(-b/2,-b/2,0),(b/2,-b/2,0),(b/2,b/2,0),(-b/2,b/2,0),(0,0,b*1.55)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],ku,(x,y,h+4.2))
    while x<126:
        w=r.uniform(7,15); h=r.uniform(7,13); cube(x+w/2,r.uniform(-2,2),h/2,w,14,h,wl[r.integers(4)]); dach(x+w/2,0,h,w,14,2.2,rf,.3)
        for f in range(int(h/3.4)):
            for i in range(int(w/2.2)): cube(x+(i+.7)*2.2,-9.1,2+3.3*f,.8,.4,1.7,gl)
        x+=w
    turm(-52,8,30,6.4); turm(64,12,22,4.6); turm(104,10,17,4)
    for dx,R,z in((0,7.5,22),(13,4.6,18.5)): zwiebel(20+dx,14,z,R)
    cube(24,12,8,34,14,16,st); welt((.60,.74,.95),.7); sonne(3.4,(1,.86,.66),60,-58); cam_o(W,46,4096); shot('venedig')
def rr(x0,x1,z0,z1,r,n=8):
    P=[]
    for cx,cz,a0 in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for i in range(n+1): t=math.radians(a0+90*i/n); P.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return P
def platte(loops,m,y,ext,bev):
    c=bpy.data.curves.new('k','CURVE'); c.dimensions='2D'; c.extrude=ext; c.bevel_depth=bev; c.fill_mode='BOTH'; c.materials.append(m)
    for P in loops:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,P): p.co=(q[0],q[1],0,1)
    o=bpy.data.objects.new('k',c); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); sc.collection.objects.link(o); return o
def kugel(x,y,z,r,sc3,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=sc3; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def zug():      # 27 x 4.6 m, ein Wagen mit echtem Innenraum
    r=np.random.default_rng(5); lack=mat('k',(.055,.012,.016),.22); creme=mat('cr',(.62,.52,.36),.3); dach_=mat('da',(.10,.105,.11),.55); d=mat('d',(.012,.013,.015),.5); gu=mat('gu',(.01,.011,.012),.4); alu=mat('al',(.55,.55,.53),.3)
    holz=mat('ho',(.42,.22,.10),.5,0,.3,3,stretch=(1,8,8)); decke=mat('de',(.75,.66,.52),.8); sitz=mat('si',(.05,.16,.15),.85); vor=mat('v',(.45,.13,.06),.9); haut=[mat('h0',(.55,.33,.22),.7),mat('h1',(.30,.17,.11),.7)]; kl=[mat('kl%d'%i,c,.9) for i,c in enumerate([(.10,.13,.22),(.35,.09,.06),(.40,.34,.22),(.05,.05,.06)])]; haar=[mat('ha%d'%i,c,.7) for i,c in enumerate([(.03,.02,.015),(.20,.10,.04),(.45,.42,.38)])]
    F=[(-9.9+i*2.2) for i in range(10)]; w,z0,z1=1.46,2.12,3.14
    L=[(x-w/2,x+w/2,z0,z1,.13) for x in F]; T=[(-12.35,-11.75,1.95,3.1,.11),(11.75,12.35,1.95,3.1,.11)]
    platte([rr(-13.2,13.2,1.62,3.55,.05)]+[rr(*l) for l in L+T],creme,-1.40,.02,.012); platte([rr(-13.2,13.2,1.02,1.66,.05)],lack,-1.41,.025,.012); platte([rr(-13.2,13.2,3.30,3.60,.05)],lack,-1.42,.02,.01)
    for l in L+T: x0,x1,a_,b_,q=l; platte([rr(x0-.05,x1+.05,a_-.05,b_+.05,q+.05),rr(x0+.02,x1-.02,a_+.02,b_-.02,q)],gu,-1.415,.03,.012)
    for x in(-12.05,12.05): platte([rr(x-.47,x+.47,1.10,3.38,.10),rr(x-.45,x+.45,1.12,3.36,.09)],d,-1.44,.004,.002); cube(x+.36*(1 if x<0 else -1),-1.47,2.0,.03,.05,.5,alu); cube(x,-1.30,.78,1.0,.4,.05,alu)
    cube(0,-1.45,1.66,26.3,.012,.035,alu)
    # Dach gewoelbt
    n=14; V=[];G=[]
    for i in range(n+1): t=math.pi*i/n; V+=[(-13.2,-1.40*math.cos(t),3.55+.55*math.sin(t)),(13.2,-1.40*math.cos(t),3.55+.55*math.sin(t))]
    for i in range(n): G.append((2*i,2*i+1,2*i+3,2*i+2))
    o=mesh(V,G,dach_); o.data.polygons.foreach_set('use_smooth',[True]*n)
    for x in(-8,-2.5,3,8.5): cube(x,-.2,4.08,1.7,1.2,.16,dach_)
    # Innenraum
    cube(0,1.2,2.5,26.2,.06,2.6,holz); cube(0,0,3.42,26.2,2.6,.05,decke); cube(0,0,1.25,26.2,2.6,.06,d)
    for i in range(11): cube(-11+i*2.2,.05,2.4,.05,2.3,2.2,holz)
    for i,x in enumerate(F):
        lampe(x,-.1,3.25,46 if i!=6 else 7,(1,.62,.30)); kugel(x,.0,3.33,.12,(1,1,.5),mat('l',(1,.72,.42),.5,3.0 if i!=6 else .4))
        for s_ in(-1,1): cube(x+s_*.86,.2,1.95,.34,1.9,1.25,sitz); cube(x+s_*.86,.2,2.66,.26,1.5,.22,creme)
        cube(x,1.15,2.75,.62,.03,.42,kl[2]); cube(x,-1.05,2.10,.55,.5,.04,holz); 
        if r.random()<.7: kugel(x+.1,-1.05,2.21,.05,(1,1,1.7),creme)
        for s_ in(-1,1):
            k=.16+.14*r.random()
            for j in range(5): kugel(x+s_*(w/2-.02-j*k/5),-1.28,2.62,.034,(1,1,16),vor)
        for s_ in(-1,1):
            if r.random()<.55:
                a_=x+s_*.52; y=-.55; kk=kl[r.integers(4)]; hh=haut[r.integers(2)]; kugel(a_,y,2.05,.25,(.95,.8,1.55),kk); kugel(a_-s_*.03,y,2.56,.115,(.95,1,1.2),hh); kugel(a_+s_*.015,y+.02,2.61,.122,(1,1,1.05),haar[r.integers(3)])
    # Fahrwerk
    for s_ in(-1,1):
        for dx in(-1.25,1.25):
            for R_,h_,m_,y_ in((.46,.10,d,-1.05),(.40,.03,alu,-1.10),(.34,.04,d,-1.11),(.10,.10,alu,-1.12)):
                bpy.ops.mesh.primitive_cylinder_add(radius=R_,depth=h_,location=(s_*9.1+dx,y_,.46),rotation=(math.pi/2,0,0),vertices=48); bpy.context.object.data.materials.append(m_)
        cube(s_*9.1,-1.2,.66,3.5,.12,.22,d); cube(s_*9.1,-1.24,.5,.7,.14,.34,d)
    for x,wd in((-4,2.6),(-.6,3.0),(3.4,3.2)): cube(x,-1.15,.72,wd,.4,.52,d)
    cube(0,0,.9,26,2,.24,d); cube(-13.35,-.2,2.3,.3,2.0,2.2,d); cube(13.35,-.2,2.3,.3,2.0,2.2,d)
    welt((.34,.44,.62),.75); sonne(1.6,(1,.80,.62),58,-30); cam_o(27,4.6,4096); shot('zug',64)
def boden():    # Draufsicht-Kacheln: gleis 8x16 m, wiese 24x24 m
    r=np.random.default_rng(6)
    m=bpy.data.materials.new('sch'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.9; oi=N('ShaderNodeObjectInfo'); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.10,.085,.072,1); cr.color_ramp.elements[1].color=(.34,.31,.28,1); L(oi.outputs['Random'],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color'])
    base=[]
    for i in range(6): 
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.045,location=(0,0,-50)); o=bpy.context.object
        for v in o.data.vertices: v.co*=r.uniform(.65,1.35)
        o.data.materials.append(m); base.append(o.data)
    def st(x,y,z): o=bpy.data.objects.new('x',base[r.integers(6)]); o.location=(x,y,z); o.rotation_euler=r.uniform(0,6.28,3); o.scale=(r.uniform(.7,1.5),)*3; sc.collection.objects.link(o)
    for x,y in zip(r.uniform(-4,4,15000),r.uniform(-4,4,15000)):
        st(x,y,r.uniform(0,.03)); 
        if x<-3.9: st(x+8,y,0)
        if y<-3.9: st(x,y+8,0)
    mesh([(-6,-6,-.03),(6,-6,-.03),(6,6,-.03),(-6,6,-.03)],[(0,1,2,3)],mat('e',(.10,.085,.07))); beton=mat('be',(.33,.31,.28),.9,0,.2,4); rost=mat('ro',(.16,.075,.045),.7,0,.3,8); blank=mat('bl',(.62,.64,.66),.22)
    for i in range(13): cube(-4+.31+i*.6154,0,.06,.25,2.6,.12,beton)
    for y in(-.75,.75): cube(0,y,.17,12,.15,.10,rost); cube(0,y,.23,12,.07,.03,blank)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=8; o=bpy.data.objects.new('c',c); o.location=(0,0,30); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=sc.render.resolution_y=1024; tag(); shot('gleis')
if __name__=='__main__':
    F=dict(baeume=baeume,wald=wald,busch=busch_,dorf=dorf,stadt=stadt,berge=berge,venedig=venedig,zug=zug,gleis=boden)
    for n in WANT:
        try: reset(); F[n]()
        except Exception as e:
            import traceback; print('Error',n); traceback.print_exc()
