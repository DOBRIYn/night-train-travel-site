# Echte 3D-Welt vor dem Fenster, Fahrt als Schleife. Blender -b -P welt.py -- OUT szene bild|film [frames]
import sys,os,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import land as L, bpy, numpy as np
from land import *
from mathutils import Vector
P=180.0; FPS=30; SEK=12
r=np.random.default_rng(7)
_bm=[None]
def blattmat():
    m=bpy.data.materials.get('blatt')
    if m: return m
    m=bpy.data.materials.new('blatt'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; at=N('ShaderNodeAttribute'); at.attribute_name='c'; d=N('ShaderNodeBsdfDiffuse'); t=N('ShaderNodeBsdfTranslucent'); x=N('ShaderNodeMixShader'); x.inputs[0].default_value=.35; o=N('ShaderNodeOutputMaterial'); K=nt.links.new; K(at.outputs['Color'],d.inputs[0]); K(at.outputs['Color'],t.inputs[0]); K(d.outputs[0],x.inputs[1]); K(t.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0]); return m
def flush(W,rng,wrap=True,trans=.35):   # Baender statt Haare: leicht und kantig wie Blaetter
    TE=[(Q,np.full(len(Q),R) if np.isscalar(R) else np.asarray(R),np.asarray(C)) for Q,R,C in L.LV]; L.LV.clear(); by={}
    for Q,R,C in TE:
        if Q.shape[1]==3 and len(Q)>1 and Q.shape[1]!=12: Q=Q[:,[0,2]]; R=R*1.55
        by.setdefault(Q.shape[1],[]).append((Q,R,C))
    for k,l in by.items():
        Q=np.concatenate([q[0] for q in l]); R=np.concatenate([q[1] for q in l]); C=np.concatenate([q[2] for q in l]); ci=np.zeros(len(Q),int) if W!=P else np.clip((Q[:,0,0]//15).astype(int),0,11)
        for c_ in np.unique(ci):
            w=ci==c_; q=Q[w]; rr=R[w]; co=C[w]; n=len(q); T=q[:,-1]-q[:,0]; T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; B=np.array([0,1,0])[None]+(rng.normal(0,.9,(n,3)) if k==2 else rng.normal(0,.25,(n,3))); S=np.cross(T,B); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; ta=np.linspace(1,.18,k) if k>2 else np.array([1,.45])
            if k>=6: ta=np.linspace(1,.5,k)
            of=S[:,None]*rr[:,None,None]*ta[None,:,None]; V=np.stack([q-of,q+of],2).reshape(-1,3); b=np.arange(n)[:,None]*2*k+np.arange(k-1)[None]*2; b=b.ravel(); F=np.stack([b,b+1,b+3,b+2],1); me=bpy.data.meshes.new('b'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); a_=me.attributes.new('c','FLOAT_COLOR','POINT'); a_.data.foreach_set('color',np.repeat(np.concatenate([co,np.ones((n,1))],1),2*k,0).astype(np.float32).ravel()); me.materials.append(blattmat()); L.sc.collection.objects.link(bpy.data.objects.new('blatt',me))
def eins(obs,name):   # viele Netze -> ein Netz
    import bmesh
    ms=[o for o in obs if o.type=='MESH' and not o.data.attributes.get('c')]
    if len(ms)<2: return
    bpy.context.view_layer.update(); V=[];LV_=[];LS=[];MI=[];SM=[];mats=[];nv=nl=0
    for o in ms:
        m=o.data; n=len(m.vertices); c=np.empty(n*3,np.float32); m.vertices.foreach_get('co',c); M=np.array(o.matrix_world); V.append(c.reshape(-1,3)@M[:3,:3].T+M[:3,3]); k=len(m.loops); q=np.empty(k,np.int32); m.loops.foreach_get('vertex_index',q); LV_.append(q+nv); f=len(m.polygons); q=np.empty(f,np.int32); m.polygons.foreach_get('loop_start',q); LS.append(q+nl); q=np.empty(f,bool); m.polygons.foreach_get('use_smooth',q); SM.append(q); q=np.empty(f,np.int32); m.polygons.foreach_get('material_index',q); mp=[]
        for x in m.materials:
            if x not in mats: mats.append(x)
            mp.append(mats.index(x))
        MI.append(np.array(mp,np.int32)[q]); nv+=n; nl+=k
    me=bpy.data.meshes.new(name); V=np.concatenate(V); LV_=np.concatenate(LV_); LS=np.concatenate(LS); me.vertices.add(nv); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(nl); me.loops.foreach_set('vertex_index',LV_); me.polygons.add(len(LS)); me.polygons.foreach_set('loop_start',LS)
    for x in mats: me.materials.append(x)
    me.update(calc_edges=True); me.polygons.foreach_set('material_index',np.concatenate(MI)); me.polygons.foreach_set('use_smooth',np.concatenate(SM)); o=bpy.data.objects.new(name,me); L.sc.collection.objects.link(o)
    for q in ms: bpy.data.objects.remove(q)
def samm(name,fn,*k):   # alles, was fn baut, in eine Sammlung
    alt=set(L.sc.objects); fn(*k); eins([o for o in L.sc.objects if o not in alt],name); c=bpy.data.collections.new(name)
    for o in list(L.sc.objects):
        if o not in alt: L.sc.collection.objects.unlink(o); c.objects.link(o)
    return c
def inst(c,x,y,z=0,rot=0,s=1,ziel=None):
    o=bpy.data.objects.new('i',None); o.instance_type='COLLECTION'; o.instance_collection=c; o.location=(x,y,z); o.rotation_euler=(0,0,rot); o.scale=(s,s,s) if np.isscalar(s) else s; o.empty_display_size=.1; L.sc.collection.objects.link(o); return o
def per(n,x): return n1p(x,n)
def welle(x,y,A,seed):  # periodisch in x
    g=np.random.default_rng(seed); z=0
    for i in range(1,7): z=z+np.sin(2*np.pi*i*x/P+g.uniform(0,6.28)+y*g.uniform(-.03,.03)*(1+i*.3))*g.uniform(.4,1)/i
    return A*z
def flaeche(y0,y1,ny,fz,m,nx=240):
    X=np.linspace(0,P,nx+1); Y=np.linspace(0,1,ny)**1.6*(y1-y0)+y0; XX,YY=np.meshgrid(X,Y,indexing='ij'); ZZ=fz(XX,YY); V=np.stack([XX,YY,ZZ],2).reshape(-1,3); F=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx) for j in range(ny-1)]; o=mesh(V.tolist(),F,m); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); return o
def gmat(n,c1,c2,sx,sy,c3=None,bump=.0,fein=40):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; K=nt.links.new; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.95; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,1); q=N('ShaderNodeTexNoise'); q.inputs['Detail'].default_value=8; q.inputs['Scale'].default_value=1; K(tc.outputs['Object'],mp.inputs[0]); K(mp.outputs[0],q.inputs['Vector']); cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.36; e[1].position=.64; e[0].color=(*c1,1); e[1].color=(*c2,1); K(q.outputs[0],cr.inputs[0])
    f=N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=fein; f.inputs['Detail'].default_value=5; K(tc.outputs['Object'],f.inputs['Vector']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='OVERLAY'; mx.inputs[0].default_value=.85; K(cr.outputs[0],mx.inputs[6]); K(f.outputs[0],mx.inputs[7]); K(mx.outputs[2],b.inputs['Base Color'])
    if bump: bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.03; K(f.outputs[0],bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal'])
    return m
def viele(teile,m):  # viele Quader als ein Netz: (x,y,z,w,d,h)
    V=[];F=[]
    for x,y,z,w,d,h_ in teile:
        n=len(V); V+=[(x+a*w/2,y+b*d/2,z+c*h_/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; F+=[tuple(n+i for i in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    return mesh(V,F,m)
def gleis(y,sch,ro,bl,be):
    n=int(P/.6); viele([(.3+i*P/n,y,-.02,.26,2.6,.16) for i in range(n)],be)
    for s in(-.75,.75): cube(P/2,y+s,.12,P,.14,.14,ro); cube(P/2,y+s,.195,P,.07,.02,bl)
def steine(y0,y1,n):
    sm=bpy.data.materials.new('st'); sm.use_nodes=True; nt=sm.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.9; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='c'; nt.links.new(a.outputs['Color'],b.inputs['Base Color']); ico=np.array([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(.1,.1,.62)]); T=np.array([(0,1,4),(1,2,4),(2,3,4),(3,0,4)]); p=np.stack([r.uniform(0,P,n),r.uniform(y0,y1,n),np.full(n,.0)],1); an=r.uniform(0,6.28,n); s=r.uniform(.018,.040,n)*np.where(p[:,1]>9,1.7,1); R=np.stack([np.stack([np.cos(an),-np.sin(an),0*an],1),np.stack([np.sin(an),np.cos(an),0*an],1),np.stack([0*an,0*an,1+0*an],1)],1); q=ico[None]*r.uniform(.6,1.25,(n,5,3)); V=np.einsum('nij,nkj->nki',R,q)*s[:,None,None]+p[:,None]; F=(T[None]+np.arange(n)[:,None,None]*5).reshape(-1,3); o=mesh(V.reshape(-1,3).tolist(),F.tolist(),sm); g=r.uniform(.07,.22,(n,1))*np.array([[1,.93,.86]]); at=o.data.attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.repeat(np.concatenate([g,np.ones((n,1))],1),5,0).astype(np.float32).ravel())
def gras(y0,y1,n,h_,fz,dry=.3,col=(.085,.135,.034),bl=0):
    u=r.random(n); y=y0+(y1-y0)*u**1.7; x=r.uniform(0,P,n); pat=np.clip(.62+.5*np.sin(2*np.pi*x/P*7+np.sin(y*.5)*2)*np.sin(y*.7+np.sin(2*np.pi*x/P*4)*2),.25,1.25); hh=r.gamma(6,1/6,n)*h_*pat; s=np.linspace(0,1,4)[None]; be=r.normal(0,.38,(n,2))*hh[:,None]; z=fz(x,y); Q=np.stack([x[:,None]+be[:,:1]*s**2,y[:,None]+be[:,1:]*s**2,z[:,None]+hh[:,None]*(s-.15*s**2)],2); k=(r.random(n)<dry)[:,None]; leaves(Q,(.0045+.00055*y)*r.uniform(.7,1.4,n),np.where(k,[[.34,.27,.115]],[col])*r.uniform(.6,1.35,(n,1)))
    if bl:
        m=bl; x=r.uniform(0,P,m); y=y0+(y1-y0)*r.random(m)**1.5; z=fz(x,y)+r.uniform(.6,1.2,m)*h_; c=np.array([(.85,.84,.78),(.85,.62,.08),(.45,.25,.62),(.80,.12,.06)])[r.choice(4,m,p=[.45,.3,.15,.1])]; d=np.array([0,0,.022]); q=np.stack([x,y,z],1); leaves(np.stack([q-d,q,q+d],1),.017+.0006*y,c)
def nebel(c,k,mx):   # Dunst nach Entfernung in jedes Material
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        s=o.inputs[0].links[0].from_socket; N=nt.nodes.new; cd=N('ShaderNodeCameraData'); a_=N('ShaderNodeMath'); a_.operation='DIVIDE'; a_.inputs[1].default_value=-k; e=N('ShaderNodeMath'); e.operation='EXPONENT'; f=N('ShaderNodeMath'); f.operation='MULTIPLY_ADD'; f.inputs[1].default_value=-mx; f.inputs[2].default_value=mx; em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*c,1); x=N('ShaderNodeMixShader'); lp=N('ShaderNodeLightPath'); g=N('ShaderNodeMath'); g.operation='MULTIPLY'; K=nt.links.new; K(cd.outputs['View Distance'],a_.inputs[0]); K(a_.outputs[0],e.inputs[0]); K(e.outputs[0],f.inputs[0]); K(f.outputs[0],g.inputs[0]); K(lp.outputs['Is Camera Ray'],g.inputs[1]); K(g.outputs[0],x.inputs[0]); K(s,x.inputs[1]); K(em.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0])
def b_baum(i,q=13000):
    R=r.uniform(3,4.6); baum(0,0,0,R,r.uniform(9,13.5),r,.20,q,[(.080,.118,.026),(.066,.105,.028),(.10,.115,.024)][i%3]); flush(1,r,False)
def b_pappel(): baum(0,0,0,1.25,15,r,.16,12000,(.075,.118,.034)); flush(1,r,False)
def b_fichte(): fichte(0,0,0,r.uniform(2.2,3.0),r.uniform(13,19),r,8500); flush(1,r,False)
def b_fern(i):
    if i<3: fichte(0,0,0,r.uniform(2.4,3.2),r.uniform(13,19),r,1100); L.LV[0]=(L.LV[0][0]*1,.17,L.LV[0][2]*.8); q=L.LV[0][0]; m=q[:,1:2]; L.LV[0]=(m+(q-m)*2.6,.17,L.LV[0][2])
    else: baum(0,0,0,4,11,r,.62,1500)
    flush(1,r,False)
def b_busch(): busch(0,0,-.1,r.uniform(1.1,1.9),r.uniform(.9,1.9),r,5200,.10); flush(1,r,False)
def lichter(s): return [mat('l%d'%i,c,.5,s*(.8+.15*i)) for i,c in enumerate([(1,.50,.17),(1,.60,.27),(1,.74,.46),(.75,.86,1)])]
def seitenfenster(sx,w,d,h_,z0,dz,n,on,glas,lit,fr):
    for f in range(int(h_/dz)):
        for i in range(n):
            y=-d/2+d*(i+.5)/n; z=z0+dz*f; m=lit[r.choice(4,p=[.45,.33,.19,.03])] if r.random()<on else glas; cube(sx*(w/2+.03),y,z,.05,1.25,1.7,fr); cube(sx*(w/2+.07),y,z,.03,1.02,1.48,m); cube(sx*(w/2+.10),y,z,.02,.06,1.48,fr)
def b_stadthaus(wall,roof,sims,lit,glas,fr,dk,on):
    w,d=r.uniform(11,16),11.0; fl=int(r.integers(4,6)); h_=fl*3.4+1.4; cube(0,0,h_/2,w,d,h_,wall); cube(0,0,h_,w+.7,d+.7,.35,sims); cube(0,0,h_-.45,w+.35,d+.35,.25,sims); cube(0,0,4.35,w+.3,d+.3,.24,sims); cube(0,0,.35,w+.16,d+.16,.7,sims); rh=r.uniform(3,4.4); W,D=w/2+.2,d/2+.2; t=1.5
    mesh([(-W,-D,0),(W,-D,0),(W,D,0),(-W,D,0),(-W+t,-D+t+.6,rh),(W-t,-D+t+.6,rh),(W-t,D-t-.6,rh),(-W+t,D-t-.6,rh)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],roof,(0,0,h_+.17))
    n=int(w/2.6); er=r.random()<.55
    for f in range(fl):
        for i in range(n):
            x=-w/2+w*(i+.5)/n; z=2.3+3.4*f+(.75 if f else 0)
            for sg in(-1,):
                if f==0 and er: 
                    if i%2==0: cube(x+.6,-d/2-.05,1.95,3.9 if i<n-1 else 2,.08,2.7,fr); cube(x+.6,-d/2-.10,1.9,3.6 if i<n-1 else 1.7,.04,2.4,lit[1+r.integers(2)] if r.random()<.6 else glas); cube(x+.6,-d/2-.6,3.45,4 if i<n-1 else 2.1,1.15,.07,dk,0)
                    continue
                fenster_(x,-d/2,z,1.05,1.85,r,on,glas,lit,fr); cube(x,-d/2-.10,z+1.12,1.5,.18,.14,sims); cube(x,-d/2-.10,z-1.03,1.4,.18,.10,sims)
                if f in(2,3) and i==n//2 and r.random()<.7: cube(x,-d/2-.55,z-1.05,2.7,1.05,.14,sims); viele([(x-1.3+k*.13,-d/2-1.04,z-.55,.025,.025,.95) for k in range(21)]+[(x,-d/2-1.04,z-.06,2.7,.05,.05)]+[(x+s_*1.32,-d/2-.55,z-.06,.05,1.0,.05) for s_ in(-1,1)],dk)
    for sx in(-1,1): seitenfenster(sx,w,d,h_-3.6,5.4,3.4,3,on*.8,glas,lit,fr)
    for i in range(max(2,n//2)): x=-w/2+w*(i+.5)/max(2,n//2); cube(x,-d/2+1.5,h_+1.55,1.5,2.0,1.9,wall); fenster_(x,-d/2+.5,h_+1.6,.85,1.15,r,on,glas,lit,fr); cube(x,-d/2+1.35,h_+2.55,1.9,2.5,.12,roof)
    for i in range(3): x=r.uniform(-w*.36,w*.36); cube(x,r.uniform(-1,2),h_+rh+.8,1.1,.8,2.0,wall); [cube(x+k*.3,0,h_+rh+1.95,.16,.16,.35,dk) for k in(-1,0,1)]
def b_auto(c,lit): 
    m=mat('au',c,.25); g=mat('ag',(.02,.025,.03),.1); V=[(-2.1,.35),(-2.12,.85),(-1.5,1.0),(-.95,1.45),(.55,1.45),(1.2,.98),(2.05,.86),(2.1,.35)]; n=len(V); mesh([(x,s*.85,z) for s in(-1,1) for x,z in V],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m); mesh([(-1.35,-.87,1.0),(1.02,-.87,1.0),(.5,-.87,1.38),(-.9,-.87,1.38)],[(0,1,2,3)],g)
    for x in(-1.3,1.3): bpy.ops.mesh.primitive_cylinder_add(radius=.33,depth=1.75,location=(x,0,.33),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(g)
def b_laterne(e,lit,dk): cube(0,0,2.6,.10,.10,5.2,dk); cube(0,-.35,5.2,.07,.8,.06,dk); cube(0,-.7,5.14,.28,.5,.07,lit[1]); lampe(0,-.7,4.95,e,(1,.60,.27))
def stadt3():
    lit=lichter(.80); glas=mat('g',(.045,.055,.075),.08); fr=mat('f',(.60,.58,.53)); dk=mat('dk',(.03,.034,.036),.5); sims=mat('si',(.60,.55,.46),.85,0,.12,.8); roofs=[mat('r%d'%i,c,.8,0,.35,2.2) for i,c in enumerate([(.23,.085,.05),(.085,.082,.09),(.14,.125,.12)])]; W=[mat('w%d'%i,c,.9,0,.14,.35) for i,c in enumerate([(.60,.48,.32),(.66,.61,.51),(.46,.27,.18),(.40,.31,.27),(.46,.50,.47),(.62,.42,.29),(.55,.52,.46)])]
    H=[samm('H%d'%i,b_stadthaus,W[i%7],roofs[i%3],sims,lit,glas,fr,dk,.42) for i in range(8)]; Bm=[samm('B%d'%i,b_baum,i,9000) for i in range(4)]; Bu=[samm('U%d'%i,b_busch) for i in range(3)]; La=samm('La',b_laterne,240,lit,dk); Au=[samm('A%d'%i,b_auto,c,lit) for i,c in enumerate([(.30,.03,.02),(.04,.07,.11),(.45,.44,.41),(.02,.02,.022)])]
    ro=mat('ro',(.15,.075,.045),.7,0,.3,6); bl=mat('bl',(.62,.64,.66),.2); be=mat('be',(.24,.21,.18),.9,0,.3,3); sch=gmat('sch',(.10,.088,.075),(.19,.17,.15),.25,.6,bump=.6,fein=16); flaeche(1,28,24,lambda x,y:0*x-.03,sch,60); [gleis(y,sch,ro,bl,be) for y in(4.6,9.2,13.8,18.4)]; steine(2.4,8,90000); steine(8,21.5,90000)
    stein=mat('mau',(.30,.25,.20),.9,0,.3,1.2); cube(P/2,24,1.0,P,.5,2.6,stein); cube(P/2,24,2.4,P,.75,.2,sims); viele([(i*2.5+1,24,3.0,.05,.05,1.1) for i in range(72)]+[(P/2,24,3.5,P,.05,.05),(P/2,24,2.95,P,.04,.04)],dk)
    asph=gmat('as',(.060,.060,.062),(.095,.092,.088),.3,.3,bump=.2,fein=20); flaeche(24.2,230,8,lambda x,y:0*x+2.0,asph,20); geh=mat('ge',(.24,.225,.205),.9,0,.2,1); cube(P/2,43.4,2.08,P,3,.16,geh)
    Z=2.0; k=0
    # drei Querstrassen, dazwischen Bloecke; die Seiten der Strassen haben auch Fassaden
    gassen=[22,82,146]; 
    for gi,g in enumerate(gassen):
        e=gassen[(gi+1)%3]+(P if gi==2 else 0); x=g+7.5
        while x<e-7.5-9:
            c=H[k%8]; k+=1; w=max((max(v.co[0] for v in o.data.vertices)*2 for o in c.objects if o.type=='MESH'),default=14)-.7; rest=e-7.5-x; s=1.0
            if rest<w*1.6: s=rest/w
            inst(c,x+w*s/2,50.6,Z,0,(s,1,r.uniform(.94,1.06))); inst(H[(k*3)%8],x+w*s/2,98,Z,0,(s,1,r.uniform(1,1.2))); x+=w*s
        for q in range(4):
            for sg in(-1,1): inst(H[(k+q*3+sg)%8],g+sg*13.2,64+q*14.2,Z,sg*math.pi/2,(1,1,r.uniform(.95,1.08)))
        for q in range(5): inst(La,g-6.2,46+q*17,Z,-math.pi/2)
        for q in range(4): inst(Au[(q+gi)%4],g+5.6,55+q*11,Z,math.pi/2)
        for q in range(3): inst(Bm[(q+gi)%4],g+6.3,60+q*18,Z,r.uniform(0,6),.62)
    kx=22; ky=165; M=W[2]; cube(kx,ky,24,10,10,48,M); cube(kx,ky,40,10.6,10.6,.5,sims); cube(kx,ky,48,10.8,10.8,.6,sims); mesh([(-5.2,-5.2,0),(5.2,-5.2,0),(5.2,5.2,0),(-5.2,5.2,0),(0,0,19)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('ku',(.10,.25,.21),.5),(kx,ky,48.3)); cube(kx+17,ky+8,14,24,14,28,M); dach(kx+17,ky+8,28,24,14,11,roofs[1])
    for dx in(-2.4,0,2.4): cube(kx+dx,ky-5.1,44,1.2,.2,4.4,dk)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.1,depth=.2,location=(kx,ky-5.1,35),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(lit[2])
    for i in range(15): inst(La,6+i*12,27.6,Z,math.pi)
    for i in range(13): x=r.uniform(0,P); inst(Bm[i%4],i*P/13+r.uniform(-3,3),40.6+r.uniform(-.5,.5),Z,r.uniform(0,6),r.uniform(.6,.85))
    for i in range(13): inst(Bm[(i+2)%4],i*P/13+7+r.uniform(-3,3),26.4,Z,r.uniform(0,6),r.uniform(.42,.6))
    for i in range(14): inst(Au[r.integers(4)],i*P/14+r.uniform(-2,2),33+3.2*(i%2),Z,math.pi*(r.random()<.5))
    for i in range(46): inst(Bu[r.integers(3)],r.uniform(0,P),r.uniform(21.9,23.3),0,r.uniform(0,6),r.uniform(.4,.9))
    gras(21,23.8,16000,.45,lambda x,y:0*x,.5); flush(P,r,False)
    for x in(18,63,108,153): cube(x,21.2,4,.26,.26,8.4,dk); cube(x,13.6,8.1,.10,15.4,.12,dk)
    welt((.36,.40,.62),.62); sonne(3.0,(1,.46,.20),77,50); nebel((.62,.33,.25),760,.80)
def hoefe(on,lit,glas,fr):
    wa=[mat('w%d'%i,c,.9,0,.14,.6) for i,c in enumerate([(.62,.55,.42),(.70,.67,.60),(.50,.36,.22),(.58,.46,.38)])]; ro=[mat('r%d'%i,c,.85,0,.4,2,stretch=(1,1,5)) for i,c in enumerate([(.24,.085,.05),(.16,.065,.045),(.10,.09,.09)])]
    def H(i):
        w,d,h_=r.uniform(9,13),r.uniform(8,9.5),r.uniform(3.4,6.0); g=i%2==0; haus(0,0,0,w,d,h_,r,on,lit,glas,fr,wa[i%4],ro[i%3],g); seitenfenster(1,w,d,h_-.8,1.6,2.75,2,on,glas,lit,fr); seitenfenster(-1,w,d,h_-.8,1.6,2.75,2,on,glas,lit,fr); cube(w*.18,-d/2-.05,1.05,1.05,.1,2.1,mat('t%d'%i,(.10,.055,.03),.6))
    def K(): 
        k=wa[1]; cube(0,0,4.2,20,9,8.4,k); dach(0,0,8.4,20,9,7.5,ro[2]); cube(-12.2,0,10,5.4,5.4,20,k); mesh([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0),(0,0,14)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],ro[2],(-12.2,0,20)); [cube(-6+4*i,-4.55,4.6,1.2,.12,4.0,lit[1]) for i in range(4)]; cube(-12.2,-2.75,17,1.4,.12,2.4,glas)
    return [samm('F%d'%i,H,i) for i in range(6)],samm('K',K)
def boden3(kol): 
    ro=mat('ro',(.15,.075,.045),.7,0,.3,6); bl=mat('bl',(.62,.64,.66),.2); be=mat('be',(.24,.21,.18),.9,0,.3,3); sch=gmat('sch',(.10,.088,.075),(.19,.17,.15),.25,.6,bump=.6,fein=16); flaeche(1,9.4,24,lambda x,y:-.03-np.clip(y-6.4,0,9)*.36,sch,60); gleis(4.6,sch,ro,bl,be); steine(2.4,6.6,80000)
def feld3():
    lit=lichter(1.35); glas=mat('g',(.045,.055,.075),.1); fr=mat('f',(.60,.58,.53)); dk=mat('dk',(.05,.04,.03),.9); F,K=hoefe(.55,lit,glas,fr); Bm=[samm('B%d'%i,b_baum,i,14000) for i in range(5)]; Pa=samm('Pa',b_pappel); Fi=[samm('N%d'%i,b_fichte) for i in range(3)]; Bu=[samm('U%d'%i,b_busch) for i in range(4)]; La=samm('La',b_laterne,200,lit,dk)
    Fe=[samm('E%d'%i,b_fern,i) for i in range(5)]
    boden3(0); fz=lambda x,y: -.9*np.clip((y-6.3)/3,0,1)+welle(x,y,.35,3)*np.clip((y-14)/40,0,1)+7.5*np.clip((y-120)/160,0,1)**1.5
    flaeche(6.3,420,150,fz,gmat('wi',(.065,.098,.026),(.155,.150,.052),.030,.10,bump=.4,fein=9)); 
    gras(6.6,34,150000,.62,fz,.34,bl=2600); 
    # Kornfeld und Furchen als eigene Streifen
    n=60000; x=r.uniform(38,128,n); y=38+22*np.round(r.random(n)*36)/36+r.normal(0,.10,n); z=fz(x,y); s=np.linspace(0,1,3)[None]; hh=r.uniform(.75,1.0,n); b_=r.normal(0,.08,n); leaves(np.stack([x[:,None]+b_[:,None]*s,y[:,None]+0*s,z[:,None]+hh[:,None]*s],2),.036,np.array([[.42,.31,.12]])*r.uniform(.65,1.25,(n,1)))
    gras(34,75,45000,.5,fz,.25); flush(P,r,False)
    q=lambda x,y:float(fz(np.array(x),np.array(y)))
    for i in range(11): x,y=[(12,30),(24,46),(31,68),(140,36),(152,52),(168,28),(150,78),(4,84),(60,84),(98,92),(176,66)][i]; inst(Bm[i%5],x,y,q(x,y)-.1,r.uniform(0,6),r.uniform(.8,1.15))
    for i in range(7): x,y=134+r.uniform(-.4,.4)-i*5.6,72+i*3.4; inst(Pa,x,y,q(x,y),r.uniform(0,6),r.uniform(.85,1.1))
    for i in range(70): x=r.uniform(0,P); y=float(r.choice([13.5,24,62,88])+r.normal(0,1.2)); inst(Bu[r.integers(4)],x,y,q(x,y)-.1,r.uniform(0,6),r.uniform(.6,1.4))
    D=[(66,112,.3),(82,104,-.4),(97,118,.9),(110,107,.1),(52,122,-.8),(124,124,.5),(38,110,.2),(90,136,1.2),(112,140,-.3)]
    for i,(x,y,a_) in enumerate(D): inst(F[i%6],x,y,q(x,y)-.1,a_)
    inst(K,76,128,q(76,128),.25); [inst(La,x,y,q(x,y),r.uniform(0,6)) for x,y in((74,103),(92,109),(104,113),(58,114),(118,116))]; inst(F[2],160,44,q(160,44)-.1,-.5); inst(La,152,41,q(152,41))
    for i in range(16): x=r.uniform(30,135); y=r.uniform(100,145); inst(Bm[i%5],x,y,q(x,y),r.uniform(0,6),r.uniform(.6,.9))
    for i in range(620): x=r.uniform(0,P); y=175+r.gamma(2,26); inst(Fe[r.choice(5,p=[.27,.27,.26,.1,.1])],x,y,q(x,min(y,415))-.2,r.uniform(0,6),r.uniform(.8,1.15))
    for i in range(4): x=22+i*45; cube(x,15.5,3.2,.20,.20,8.4,dk); cube(x,15.5,6.9,1.7,.09,.11,dk)
    for sx in(-.7,.7):
        for i in range(4): x0=22+i*45; ast_=[(x0+45*t+0*sx,15.5+sx*.12,7.02-.75*4*t*(1-t)+sx*.0) for t in np.linspace(0,1,12)]; leaves(np.array([ast_]),np.array([.018]),np.array([[.03,.03,.03]]))
    flush(P,r,False)
    welt((.20,.28,.50),1.05); sonne(.75,(1,.50,.33),84,58); nebel((.115,.105,.165),420,.93)
def alpen3():
    lit=lichter(1.2); glas=mat('g',(.045,.055,.075),.1); fr=mat('f',(.60,.58,.53)); holz=mat('ho',(.20,.11,.055),.85,0,.45,3,stretch=(.6,.6,7)); alt=mat('al',(.13,.10,.08),.9,0,.4,3,stretch=(.6,.6,7)); sr=mat('sr',(.15,.13,.12),.9,0,.5,3); put=mat('pu',(.72,.69,.62),.9,0,.1,.6)
    def Al(i):
        w,d=r.uniform(10,12.5),9.5; cube(0,0,1.5,w,d,3,put); cube(0,0,4.3,w,d,2.8,holz); giebel(0,0,5.6,w+1.6,d+2.2,w*.27,sr,holz); mesh([(-w/2,-d/2-.02,5.6),(w/2,-d/2-.02,5.6),(0,-d/2-.02,5.6+w*.25)],[(0,1,2)],holz); cube(0,-d/2-.65,3.05,w+.6,1.3,.14,holz); viele([(-w/2+.2*k,-d/2-1.25,3.6,.13,.03,.95) for k in range(int(w/.2)+1)]+[(0,-d/2-1.25,4.12,w+.5,.09,.09)],holz)
        for z in(1.6,4.35):
            for k in range(4): fenster_(-w/2+w*(k+.5)/4,-d/2,z,1.0,1.25,r,.35,glas,lit,fr); 
        bm=[(-w/2+w*(k+.5)/4+o_,-d/2-1.33,4.05,.18,.12,.16) for k in range(4) for o_ in(-.35,-.1,.15,.4)]; viele(bm,mat('blu',(.62,.05,.04),.8)); seitenfenster(1,w,d,4,1.6,2.75,2,.3,glas,lit,fr); cube(w*.2,1,7.6,.8,.8,1.7,put)
    def St(): cube(0,0,1.5,5.5,4.5,3,alt); giebel(0,0,3,6.4,5.6,1.5,sr,alt); cube(0,-2.3,1.1,1.6,.1,2.0,mat('sd',(.03,.02,.015),.9))
    A=[samm('A%d'%i,Al,i) for i in range(3)]; S=samm('S',St); Fi=[samm('N%d'%i,b_fichte) for i in range(5)]; Bm=[samm('B%d'%i,b_baum,i,13000) for i in range(3)]; Bu=[samm('U%d'%i,b_busch) for i in range(3)]
    Fe=[samm('E%d'%i,b_fern,i) for i in range(3)]
    boden3(0); fz=lambda x,y: -.9*np.clip((y-6.3)/3,0,1)+welle(x,y,.75,5)*np.clip((y-12)/30,0,1)+15*np.clip((y-70)/230,0,1)**1.35*(1+.18*np.sin(2*np.pi*x/P*2+1))
    flaeche(6.3,330,170,fz,gmat('wi',(.060,.115,.022),(.115,.165,.040),.05,.12,bump=.4,fein=8)); gras(6.6,36,160000,.48,fz,.12,(.088,.170,.034),3600); gras(36,85,50000,.4,fz,.1,(.088,.165,.034)); flush(P,r,False); q=lambda x,y:float(fz(np.array(x),np.array(y)))
    for i,(x,y,a_) in enumerate([(46,58,.35),(70,84,-.45),(126,66,-.25),(144,96,.5),(20,92,.1)]): inst(A[i%3],x,y,q(x,y)-.3,a_)
    for x,y,a_ in((92,34,.5),(168,44,-.6),(104,72,.2),(6,52,.8),(58,104,.3)): inst(S,x,y,q(x,y)-.15,a_)
    for i in range(900): 
        x=r.uniform(0,P); y=108+r.gamma(2.2,34)
        if y<322 and not(math.sin(2*math.pi*x/P*3+y*.03)>.72 and y<200): inst(Fi[r.integers(5)] if y<135 else Fe[r.integers(3)],x,y,q(x,y)-.3,r.uniform(0,6),r.uniform(.75,1.1))
    for x,y in((30,40),(35,45),(38,38),(110,48),(114,54),(157,70),(162,76),(152,74),(84,58),(12,70),(16,64),(76,66)): inst(Fi[r.integers(5)],x,y,q(x,y)-.2,r.uniform(0,6),r.uniform(.6,.95))
    for x,y in((52,48),(134,56),(178,34)): inst(Bm[r.integers(3)],x,y,q(x,y)-.1,r.uniform(0,6),.8)
    for i in range(34): x=r.uniform(0,P); y=float(r.choice([11,20,46])+r.normal(0,1.5)); inst(Bu[r.integers(3)],x,y,q(x,y)-.1,r.uniform(0,6),r.uniform(.45,.95))
    N_=80; zz=[q(i*P/N_,22+1.5*math.sin(2*math.pi*i/N_*2)) for i in range(N_)]; viele([(i*P/N_,22+1.5*math.sin(2*math.pi*i/N_*2),zz[i]+.5,.11,.11,1.25) for i in range(N_)],alt)
    for hz in(.45,.85): leaves(np.array([[(i*P/N_,22+1.5*math.sin(2*math.pi*i/N_*2)-.08,(zz[i%N_])+hz) for i in range(N_+1)]]),np.array([.055]),np.array([[.17,.13,.10]]))
    flush(P,r,False)
    welt((.46,.46,.68),.80); sonne(5.2,(1,.58,.36),74,-56); nebel((.60,.42,.41),620,.85)
def fahrt(sz,art,fr=None):
    L.reset(); globals()[sz+'3'](); s=L.sc; eins([o for o in s.objects if o.type=='MESH' and not o.data.attributes.get('c')],'rest'); w=bpy.data.collections.new('welt')
    for o in list(s.objects):
        if o.type=='LIGHT' and o.data.type=='SUN': continue
        s.collection.objects.unlink(o); w.objects.link(o)
    for k in range(-2,3): inst(w,k*P,0)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.rotation_euler=(math.pi/2,0,0); c.sensor_fit='VERTICAL'; c.sensor_height=24; c.lens=24; c.clip_end=2000; s.collection.objects.link(o); s.camera=o; WX,HY=1168,864; c.shift_y=.04*HY/WX; s.render.resolution_x,s.render.resolution_y=WX,HY
    n=FPS*SEK; s.render.fps=FPS; s.frame_start,s.frame_end=0,n-1; o.location=(0,0,2.4); o.keyframe_insert('location',frame=0); o.location=(P,0,2.4); o.keyframe_insert('location',frame=n)
    ac=o.animation_data.action; fc=ac.fcurves if hasattr(ac,'fcurves') else [f for l in ac.layers for st_ in l.strips for cb in st_.channelbags for f in cb.fcurves]
    for f in fc:
        for kp in f.keyframe_points: kp.interpolation='LINEAR'
        f.extrapolation='LINEAR'
    s.render.use_persistent_data=True
    s.render.engine=next(e for e in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] or e=='BLENDER_EEVEE')
    ee=s.eevee; ee.taa_render_samples=20
    for k_,v_ in dict(use_shadows=True,use_raytracing=False,use_fast_gi=True,fast_gi_distance=6.0,fast_gi_quality=.35,shadow_ray_count=1,shadow_step_count=6,shadow_resolution_scale=.7).items():
        if hasattr(ee,k_): setattr(ee,k_,v_)
    s.render.image_settings.color_mode='RGBA'; 
    print('gebaut',sz,round(time.time()-T0,1),flush=True); os.makedirs(f'{OUT}/{sz}',exist_ok=True)
    F_=[int(x) for x in fr.split(',')] if fr else range(n)
    for f in F_:
        p=f'{OUT}/{sz}/{f:04d}.png'
        if art=='film' and os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); 
        if art=='bild' or f%30==0: print('bild',sz,f,round(time.time()-t,2),flush=True)
OUT=a[0]
for sz in a[1].split(','):
    T0=time.time()
    try: fahrt(sz,a[2],a[3] if len(a)>3 else None)
    except Exception: import traceback; print('Error',sz); traceback.print_exc()
