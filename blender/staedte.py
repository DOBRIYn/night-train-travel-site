# Ausblicke am Morgen und das Zweierabteil. Blender -b -P staedte.py -- OUT namen BREITE SAMPLES
import sys,os,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'.'))
import land as L, bpy, numpy as np
from land import *
OUT=a[0]; PX=int(a[2]) if len(a)>2 else 1600; SM=int(a[3]) if len(a)>3 else 72
RI=lambda nt:next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
def block(fn,loc=(0,0,0),s=(1,1,1),rz=0):
    """Streifen aus land.py als Modell verwenden: Licht, Kamera und Bild dort abschalten"""
    alt={k:getattr(L,k) for k in('cam_o','shot','welt','sonne','tag','nacht')}
    for k in alt: setattr(L,k,lambda *x,**y:type('n',(),{'data':None})())
    da=set(L.sc.objects); fn(); neu=[o for o in L.sc.objects if o not in da]
    for k,v in alt.items(): setattr(L,k,v)
    e=bpy.data.objects.new('e',None); L.sc.collection.objects.link(e); e.location=loc; e.scale=s; e.rotation_euler=(0,0,rz)
    for o in neu:
        if o.type=='LIGHT': bpy.data.objects.remove(o); continue
        if o.parent is None: o.parent=e
    return e
def himmel(oben,unten,sonne_,rz,hoehe,s=1.0,wolken=.35,seed=2):
    w=L.sc.world; nt=w.node_tree; N=nt.nodes.new; K=nt.links.new; b=next(n for n in nt.nodes if n.type=='BACKGROUND'); b.inputs[1].default_value=s
    tc=N('ShaderNodeTexCoord'); se=N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'],se.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[2].default_value=.55; mr.interpolation_type='SMOOTHERSTEP'; K(se.outputs[2],mr.inputs[0])
    def mix(f,A,B):
        m=N('ShaderNodeMix'); m.data_type='RGBA'
        for i,v in((6,A),(7,B)):
            if isinstance(v,tuple): m.inputs[i].default_value=(*v,1)
            else: K(v,m.inputs[i])
        K(f,m.inputs[0]); return m.outputs[2]
    c=mix(mr.outputs[0],unten,oben); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,9); mp.inputs['Location'].default_value=(seed,seed*.7,0); K(tc.outputs['Generated'],mp.inputs[0]); q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=2.1; q.inputs['Detail'].default_value=9; q.inputs['Roughness'].default_value=.58; K(mp.outputs[0],q.inputs['Vector'])
    wo=N('ShaderNodeMapRange'); wo.inputs[1].default_value=.50; wo.inputs[2].default_value=.72; wo.inputs[4].default_value=wolken; wo.interpolation_type='SMOOTHSTEP'; K(q.outputs[0],wo.inputs[0]); c=mix(wo.outputs[0],c,(1.0,.93,.86))
    d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; h=math.radians(hoehe); r=math.radians(rz); d.inputs[1].default_value=(math.sin(r)*math.cos(h),math.cos(r)*math.cos(h),math.sin(h)); K(tc.outputs['Generated'],d.inputs[0]); g=N('ShaderNodeMapRange'); g.inputs[1].default_value=.55; g.inputs[4].default_value=.6; g.interpolation_type='SMOOTHERSTEP'; K(d.outputs['Value'],g.inputs[0]); K(mix(g.outputs[0],c,sonne_),b.inputs[0])
def licht(e,c,rz,hoehe):   # Sonne aus Richtung rz (0 = vor uns, 90 = rechts)
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=.012; o=bpy.data.objects.new('s',l); from mathutils import Vector
    r,h=math.radians(rz),math.radians(hoehe); o.rotation_euler=Vector((math.sin(r)*math.cos(h),math.cos(r)*math.cos(h),math.sin(h))).to_track_quat('Z','Y').to_euler(); L.sc.collection.objects.link(o)
def dunst(farbe,D,stark=1):
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('d'): continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        m['d']=1; N=nt.nodes.new; K=nt.links.new; v=o.inputs[0].links[0].from_socket; c=N('ShaderNodeCameraData'); q=N('ShaderNodeMath'); q.operation='DIVIDE'; q.inputs[1].default_value=-D; K(c.outputs['View Distance'],q.inputs[0]); e=N('ShaderNodeMath'); e.operation='EXPONENT'; K(q.outputs[0],e.inputs[0]); f=N('ShaderNodeMath'); f.operation='SUBTRACT'; f.inputs[0].default_value=1; K(e.outputs[0],f.inputs[1]); em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*farbe,1); em.inputs[1].default_value=stark; mi=N('ShaderNodeMixShader'); K(f.outputs[0],mi.inputs[0]); K(v,mi.inputs[1]); K(em.outputs[0],mi.inputs[2]); K(mi.outputs[0],o.inputs[0])
def wasser(farbe,y0=-20,y1=9000,rau=.06,welle=.10,z=0):
    m=bpy.data.materials.new('wa'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; K=nt.links.new; b=RI(nt); b.inputs['Base Color'].default_value=(*farbe,1); b.inputs['Roughness'].default_value=rau; b.inputs['IOR'].default_value=1.33; g=N('ShaderNodeNewGeometry'); hh=None
    for sx,sy,sc_,st in((.10,.34,1,1),(.5,1.5,1,.35),(.02,.07,1,2.2)):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,1); K(g.outputs['Position'],mp.inputs[0]); q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=1.6; q.inputs['Detail'].default_value=5; K(mp.outputs[0],q.inputs['Vector']); u=N('ShaderNodeMath'); u.operation='MULTIPLY_ADD'; u.inputs[1].default_value=st; K(q.outputs[0],u.inputs[0]); 
        if hh: K(hh,u.inputs[2])
        hh=u.outputs[0]
    bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=welle; K(hh,bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); mesh([(-6000,y0,z),(6000,y0,z),(6000,y1,z),(-6000,y1,z)],[(0,1,2,3)],m)
def kamera(h,mm=30,horizont=.40,rx=0):
    c=bpy.data.cameras.new('c'); c.lens=mm; c.clip_end=20000; o=bpy.data.objects.new('c',c); o.location=(0,0,h); o.rotation_euler=(math.pi/2+rx,0,0); c.shift_y=(.5-horizont)/1.42; L.sc.collection.objects.link(o); L.sc.camera=o; r=L.sc.render; r.resolution_x=PX; r.resolution_y=int(PX/1.42); r.film_transparent=False; L.sc.view_settings.view_transform='AgX'
    try: L.sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    L.sc.view_settings.exposure=.22; L.sc.cycles.max_bounces=6
def bergwerk(loc,s,schnee=0,fels=(.20,.19,.19),gruen=(.045,.075,.045),rz=0,rund=24):   # Relief aus land.berge, Schneegrenze am Modell statt an der Welt
    e=block(berge,loc,s,rz); ob=[o for o in e.children if o.type=='MESH'][-1]; m=ob.data.materials[0]; q=len(ob.data.vertices); V=np.empty(q*3,np.float32); ob.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); z=np.maximum(V[:,2],0); V[:,2]=np.where(V[:,2]>0,rund*(1-np.exp(-z/rund))*1.25,V[:,2]); ob.data.vertices.foreach_set('co',V.ravel()); ob.data.update(); nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord')
    for n in list(nt.nodes):
        if n.type=='NEW_GEOMETRY':
            for l in list(n.outputs['Position'].links): z=l.to_socket; nt.links.new(tc.outputs['Object'],z)
    for n in nt.nodes:
        if n.type=='MIX' and n.data_type=='RGBA' and not n.inputs[6].links: n.inputs[6].default_value=(*fels,1); n.inputs[7].default_value=(*gruen,1)
        if n.type=='MAP_RANGE' and abs(n.inputs[1].default_value-44)<.1: n.inputs[1].default_value+=schnee; n.inputs[2].default_value+=schnee
    return e
def zwiebel(x,y,z,R,ku,st):
    rot_([(R*.72,0),(R*.98,R*.35),(R*1.02,R*.7),(R*.8,R*1.2),(R*.35,R*1.65),(R*.16,R*2.1),(R*.05,R*2.9),(0,R*3.0)],ku,(x,y,z))
def rot_(profil,m,loc,seg=40):
    V=[];F=[];n=len(profil)
    for i in range(seg): t=2*math.pi*i/seg; V+=[(r*math.cos(t),r*math.sin(t),z) for r,z in profil]
    for i in range(seg):
        for j in range(n-1): p,q=i*n+j,((i+1)%seg)*n+j; F.append((p,q,q+1,p+1))
    o=mesh(V,F,m,loc); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); return o
GLAS=lambda:mat('g',(.05,.065,.08),.08)
def zeile(x0,x1,y,z,farben,r,h=(11,16),b=(6.5,9.5),dachf=(.20,.09,.06),laden=False,giebelf=.5,tief=10):
    W=[mat('w%d'%i,c,.9,0,.09,.7) for i,c in enumerate(farben)]; D=[mat('d%d'%i,tuple(np.array(dachf)*q),.85,0,.3,2,stretch=(1,1,5)) for i,q in enumerate((1,.75,1.25))]; gl=GLAS(); fr=mat('f',(.74,.72,.66)); la=[mat('la%d'%i,c,.8) for i,c in enumerate([(.05,.13,.09),(.12,.07,.04)])]; x=x0; k=-1
    while x<x1:
        w=r.uniform(*b); H=r.uniform(*h); k=(k+int(r.integers(1,len(W))))%len(W); m=W[k]; cx=x+w/2; yy=y+r.uniform(-.3,.3); cube(cx,yy,z+H/2,w,tief,H,m); cube(cx,yy-tief/2-.1,z+H-.15,w+.1,.35,.3,fr); rh=r.uniform(2.6,4.2); d=D[r.integers(3)]
        (giebel(cx,yy,z+H,w,tief,rh*1.25,d,m) if r.random()<giebelf else dach(cx,yy,z+H,w,tief,rh,d,.25)); cube(cx+w*.25,yy,z+H+rh*.8,.7,.7,2.0,m); n=max(2,int(w/2.3)); fl=int((H-1)/3.1); q=la[r.integers(2)]
        for f in range(fl):
            for i in range(n):
                fx=x+w*(i+.5)/n; fz=z+2+3.1*f; cube(fx,yy-tief/2-.03,fz,1.2,.08,1.75,fr); cube(fx,yy-tief/2-.06,fz,1.0,.06,1.55,gl); cube(fx,yy-tief/2-.09,fz+.2,.07,.05,1.5,fr); cube(fx,yy-tief/2-.09,fz+.2,1.0,.05,.06,fr)
                if laden and f:
                    for s in(-1,1): cube(fx+s*.82,yy-tief/2-.08,fz,.48,.07,1.6,q)
        x+=w
def ufer(y,z0,z1,m,t=2): mesh([(-900,y,z0),(900,y,z0),(900,y+t,z1),(-900,y+t,z1),(900,y+900,z1+.1),(-900,y+900,z1+.1)],[(0,1,2,3),(3,2,4,5)],m)
def boot(x,y,rz,rumpf,s=1,kabine=True):
    da=set(L.sc.objects); V=[];n=14
    for i in range(n):
        t=i/(n-1); b=1.05*math.sin(math.pi*min(1,.12+t*.62))**.7*(1-max(0,t-.75)*3.6); b=max(b,.03); h=.55+.45*t**2; V+=[(-3.2+6.4*t,-b,h),(-3.2+6.4*t,-b*.65,-.25),(-3.2+6.4*t,b*.65,-.25),(-3.2+6.4*t,b,h)]
    F=[(4*i+j,4*i+j+1,4*i+j+5,4*i+j+4) for i in range(n-1) for j in range(3)]+[(4*i+3,4*i,4*i+4,4*i+7) for i in range(n-1)]+[(0,1,2,3)]; mesh(V,F,rumpf); we=mat('we',(.82,.80,.75),.4)
    if kabine: cube(-.5,0,1.05,2.2,1.3,.9,we); cube(-.5,-.66,1.2,1.7,.04,.4,GLAS()); cube(-.5,0,1.53,2.5,1.5,.08,rumpf)
    e=bpy.data.objects.new('b',None); L.sc.collection.objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,rz); e.scale=(s,)*3
    for o in [o for o in L.sc.objects if o not in da and o is not e]: o.parent=e
# ---------------------------------------------------------------- Städte
def s_venedig():
    r=np.random.default_rng(9); block(venedig,(-6,190,0)); f=(.98,.76,.62); himmel((.30,.46,.72),f,(1.6,1.05,.62),52,9,1.0,.6,3); licht(4.2,(1,.70,.44),62,13); wasser((.03,.085,.085),welle=.12)
    ho=mat('ho',(.13,.085,.055),.85,0,.4,3,stretch=(6,6,.6)); k=mat('kopf',(.55,.52,.46),.8)
    for x,y in((-13,30),(-19.5,52),(-29,84),(12.5,40),(19,66),(30,102),(-44,130)):   # Pfahlbündel an der Fahrrinne
        for i in range(3):
            t=i*2.1+r.uniform(0,1); bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=6.2,location=(x+.32*math.cos(t),y+.32*math.sin(t),1.5),rotation=(-.09*math.sin(t),.09*math.cos(t),0)); bpy.context.object.data.materials.append(ho)
        cube(x,y,3.3,.9,.9,.12,ho)
    boot(7,58,2.9,mat('ru',(.30,.05,.03),.35),1.25); boot(-34,112,.2,mat('ru2',(.03,.10,.16),.35),1.3); dunst((.95,.76,.66),620); kamera(4.4,34,.36)
def s_innsbruck():
    r=np.random.default_rng(4); bergwerk((250,700,-40),(17,17,25),-9,(.17,.17,.18),(.030,.060,.030)); f=(.86,.84,.80); himmel((.16,.34,.68),f,(1.3,1.0,.72),-128,20,1.0,.4,5); licht(3.9,(1,.80,.58),-128,24); wasser((.10,.24,.23),1,72,.12,.22)
    wi=mat('wi',(.07,.13,.035),.95,0,.35,.3); ma=mat('mau',(.32,.31,.28),.9,0,.3,1.2); ufer(70,-.3,3.6,ma,.8); mesh([(-900,78,3.7),(900,78,3.7),(900,1600,30),(-900,1600,30)],[(0,1,2,3)],wi)
    P=[(.72,.40,.30),(.80,.66,.36),(.42,.58,.50),(.78,.74,.64),(.62,.34,.32),(.46,.56,.68),(.82,.55,.32)]; zeile(-78,78,82,3.6,P,r,(11,16.5),(6.4,9),(.16,.08,.06),True,.6); zeile(-130,130,120,6,P,r,(11,17),(8,12),(.18,.085,.06),False,.3)
    st=mat('st',(.78,.74,.64),.9); ku=mat('ku',(.09,.27,.21),.45); gl=GLAS()
    for x,y,h,b in((-26,104,31,6.5),(-13.5,104,31,6.5),(38,138,38,7)):
        cube(x,y,3+h/2,b,b,h,st); cube(x,y,3+h,b+.8,b+.8,.7,st); cube(x,y-b/2,h-3,1.6,.2,3.6,gl); cube(x,y-b/2,h-11,1.1,.2,2.2,gl); zwiebel(x,y,3.3+h,b*.56,ku,st)
    for i in range(26): baum(r.uniform(-80,80),75.5,3.4,r.uniform(1.7,2.6),r.uniform(5,7.5),r,.17,17000,[.12,.19,.045])
    for i in range(120): x=r.uniform(-420,420); y=r.uniform(260,900); fichte(x,y,7+(y-78)*.0174,3.4,r.uniform(12,20),r,1500)
    flush(200,r,False); dunst((.66,.76,.90),7000,.9); kamera(7.5,31,.27)
def fels(x,y,rx,ry,h,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=96,ring_count=48,location=(x,y,-.25)); o=bpy.context.object; o.scale=(rx,ry,h); n=len(o.data.vertices); V=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); ph=r.uniform(0,6,6); s=.10*np.sin(V[:,0]*5+ph[0])*np.sin(V[:,1]*4+ph[1])+.05*np.sin(V[:,0]*13+ph[2]+V[:,1]*7)+.03*np.sin(V[:,1]*23+ph[3]+V[:,2]*9); V*=(1+s)[:,None]; o.data.vertices.foreach_set('co',V.ravel()); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return lambda px,py:max(0,1-((px-x)/rx)**2-((py-y)/ry)**2)**.5*h-.35
def s_stockholm():
    r=np.random.default_rng(12); f=(.98,.84,.66); himmel((.27,.46,.70),f,(1.7,1.15,.62),-46,9,1.0,.55,8); licht(4.4,(1,.76,.48),-56,14); wasser((.018,.050,.065),rau=.05,welle=.07); g=mat('gr',(.30,.25,.225),.85,0,.35,.7); rot=mat('rot',(.27,.035,.022),.85,0,.12,1.2,stretch=(9,9,.7)); we=mat('we',(.82,.80,.74),.6); da=mat('da',(.05,.05,.055),.7); gl=GLAS(); ho=mat('ho',(.30,.23,.16),.8,0,.3,4)
    def huette(x,y,z,w,d,h):
        cube(x,y,z+h/2,w,d,h,rot); giebel(x,y,z+h,w,d,w*.42,da,rot); [cube(x+s*w/2,y-d/2,z+h/2,.16,.16,h,we) for s in(-1,1)]; cube(x,y,z-.6,w*.96,d*.96,1.4,g); cube(x+w*.2,y,z+h+w*.36,.6,.6,1.5,mat('ka',(.30,.12,.08)))
        for fx in(-w*.28,w*.28): cube(x+fx,y-d/2-.02,z+1.65,1.25,.1,1.45,we); cube(x+fx,y-d/2-.05,z+1.65,1.0,.1,1.2,gl); cube(x+fx,y-d/2-.10,z+1.65,.08,.05,1.2,we)
        cube(x,y-d/2-.03,z+1.05,1.0,.1,2.1,we)
    I=[(-15,60,20,12,3.4),(27,98,24,14,4.4),(-46,150,34,18,5.5),(8,190,26,12,4),(66,215,44,20,7)]
    for n,(x,y,rx,ry,h) in enumerate(I):
        H=fels(x,y,rx,ry,h,r,g)
        for i in range((34,48,60,40,80)[n]):
            px=x+r.uniform(-.78,.78)*rx; py=y+r.uniform(-.2,.7)*ry; z=H(px,py)
            if z<.6 or (n<2 and abs(px-(x+(.2 if n==0 else -.25)*rx))<4.5 and py<y+4): continue
            fichte(px,py,z,r.uniform(1.3,2.1),r.uniform(6,12),r,5200 if n<2 else 2200) if r.random()<.78 else baum(px,py,z,1.5,r.uniform(5,8),r,.12,5200,[.12,.16,.04])
        for i in range(26 if n<2 else 0): px=x+r.uniform(-.8,.8)*rx; py=y+r.uniform(-.75,.1)*ry; z=H(px,py); z>.3 and busch(px,py,z-.1,r.uniform(.4,.9),r.uniform(.3,.7),r,1800,.07)
        if n==0: huette(x+4,y-2,H(x+4,y-2)-.1,5.2,6,2.9)
        if n==1: huette(x-6,y-3,H(x-6,y-3)-.1,6.6,7,3.2); huette(x+3.5,y-1,H(x+3.5,y-1)-.1,4.4,5,2.6)
        if n==3: huette(x,y-3,H(x,y-3),6,6,3)
    for i in range(9): cube(-7.5,46.5-i*1.0,.62,1.7,.86,.09,ho)
    for i in(0,4,8): [cube(-7.5+s*.8,46.5-i,.1,.14,.14,1.7,ho) for s in(-1,1)]
    boot(-4.7,41,1.75,mat('ru',(.80,.78,.72),.3),.8,False); flush(200,r,False); block(stadt,(30,520,1.5),(1.5,1,1.25)); dunst((.98,.82,.66),820,.95); kamera(5.2,34,.40)
def s_wien():
    r=np.random.default_rng(6); f=(.98,.80,.64); himmel((.34,.48,.70),f,(1.6,1.08,.66),62,8,1.0,.6,11); licht(4.2,(1,.72,.46),66,14); e=block(stadt,(0,170,0)); block(stadt,(-60,250,3),(1.1,1,1.15))
    mesh([(-900,-20,0),(900,-20,0),(900,3000,0),(-900,3000,0)],[(0,1,2,3)],mat('wi',(.085,.125,.035),.95,0,.35,.5)); halme(70,8,34,60000,.42,r,.25)
    # Riesenrad
    ro=mat('ro',(.36,.045,.03),.45); ei=mat('ei',(.10,.10,.105),.5); gl=GLAS(); we=mat('we',(.8,.77,.7)); X,Y,Z,R=-27,96,33.5,30
    def ring(rad,dy,d): bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=d,major_segments=96,minor_segments=8,location=(X,Y+dy,Z),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(ei)
    def stab(p,q,d,m=ei):
        from mathutils import Vector
        p,q=Vector(p),Vector(q); v=q-p; bpy.ops.mesh.primitive_cylinder_add(radius=d,depth=v.length,vertices=8,location=(p+q)/2); o=bpy.context.object; o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m)
    for dy in(-2.2,2.2): ring(R,dy,.24); ring(R-3.2,dy,.13)
    for i in range(30):
        t=2*math.pi*i/30; c,s=math.cos(t),math.sin(t); t2=t+math.pi/30
        for dy in(-2.2,2.2): stab((X+R*c,Y+dy,Z+R*s),(X,Y+dy*.6,Z),.055); stab((X+R*c,Y+dy,Z+R*s),(X+(R-3.2)*math.cos(t2),Y+dy,Z+(R-3.2)*math.sin(t2)),.07); stab((X+(R-3.2)*math.cos(t2),Y+dy,Z+(R-3.2)*math.sin(t2)),(X+R*math.cos(t+math.pi/15),Y+dy,Z+R*math.sin(t+math.pi/15)),.07)
        stab((X+R*c,Y-2.2,Z+R*s),(X+R*c,Y+2.2,Z+R*s),.10)
        if i%2==0:
            gx,gz=X+(R+.2)*c,Z+(R+.2)*s-1.3; cube(gx,Y,gz,2.5,5,2.6,ro); cube(gx,Y-2.52,gz+.25,2.0,.06,1.1,gl); cube(gx,Y-2.55,gz+.25,.12,.06,1.1,we); dach(gx,Y,gz+1.3,2.5,5,.7,ei,.1)
    for dy in(-5,5):
        for s in(-1,1): stab((X+s*11,Y+dy*1.4,0),(X,Y+dy*.7,Z),.42,ro)
        stab((X-6,Y+dy*1.2,Z*.46),(X+6,Y+dy*1.2,Z*.46),.2,ro)
    stab((X,Y-4,Z),(X,Y+4,Z),.8,ro)
    # Dom: Steildach und Turm
    sa=mat('sa',(.36,.32,.27),.95,0,.25,.4); zi=mat('zi',(.10,.11,.10),.6,0,.5,.9,stretch=(1,1,3)); cx,cy=46,232; cube(cx-22,cy,14,46,18,28,sa); dach(cx-22,cy,28,46,18,22,zi,.6); cube(cx+7,cy-6,24,12,12,48,sa)
    for q,(h0,h1,b0,b1) in enumerate([(48,66,9.5,7),(66,84,6.6,4.2)]): mesh([(-b0/2,-b0/2,h0),(b0/2,-b0/2,h0),(b0/2,b0/2,h0),(-b0/2,b0/2,h0),(-b1/2,-b1/2,h1),(b1/2,-b1/2,h1),(b1/2,b1/2,h1),(-b1/2,b1/2,h1)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],sa,(cx+7,cy-6,0))
    rot_([(2.9,0),(1.3,16),(.5,26),(.1,34)],sa,(cx+7,cy-6,83),8)
    for h0,b in((46,6.2),(64,4.2),(80,2.8)):
        for sx in(-1,1):
            for sy in(-1,1): rot_([(.95,0),(.8,5),(.05,12)],sa,(cx+7+sx*b*.92,cy-6+sy*b*.92,h0),6)
    for i in range(30): x=r.uniform(-90,90); baum(x,r.uniform(100,132) if abs(x-X)<16 else r.uniform(74,120),0,r.uniform(3,4.6),r.uniform(8,13),r,.2,13000,[.10,.13,.03] if r.random()<.5 else None)
    for i in range(46): busch(r.uniform(-70,70),r.uniform(58,72),0,r.uniform(1.2,2.6),r.uniform(1,2.2),r,3500,.13)
    flush(200,r,False); dunst((.96,.78,.66),760,.95); kamera(5.2,29,.26)
def s_comer():
    r=np.random.default_rng(17); f=(.93,.84,.76); himmel((.24,.42,.70),f,(1.6,1.12,.7),-122,13,1.0,.35,14); licht(3.9,(1,.78,.55),-122,22); wasser((.02,.075,.095),rau=.05,welle=.07)
    bergwerk((-420,1050,-70),(13,13,24),4,(.20,.19,.17),(.040,.070,.030),-.2); bergwerk((900,2600,-60),(24,24,36),-8,(.20,.20,.20),(.035,.060,.032),.15)
    ma=mat('mau',(.36,.32,.26),.9,0,.3,1); wi=mat('wi',(.050,.085,.028),.95,0,.45,.12); X=np.linspace(-75,420,260); Y=np.linspace(124,520,200); U,V=np.meshgrid(X,Y,indexing='ij'); nn=noise(260,200,9,8,r)*.5+noise(260,200,23,20,r)*.2; k=np.clip((U+62)/95,0,1); k=k*k*(3-2*k); Zh=np.where(V<139,2.4,2.4+(V-139)*.56)*k-1.2*(1-k)+nn*np.clip((V-150)/60,0,1)*34*k
    def hh(x,y): i=int(np.clip(np.searchsorted(X,x),0,259)); j=int(np.clip(np.searchsorted(Y,y),0,199)); return Zh[i,j]
    F=[(i*200+j,(i+1)*200+j,(i+1)*200+j+1,i*200+j+1) for i in range(259) for j in range(199)]; o=mesh([tuple(v) for v in np.stack([U,V,Zh],2).reshape(-1,3)],F,wi); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); mesh([(-14,123,-.5),(420,123,-.5),(420,124,2.8),(-14,124,2.6)],[(0,1,2,3)],ma)
    P=[(.80,.58,.30),(.78,.42,.28),(.84,.72,.50),(.72,.34,.24),(.82,.64,.42)]; zeile(0,150,134,2,P,r,(8,14),(7,11),(.32,.13,.075),True,.1); zeile(14,150,152,6,P,r,(8,13),(7,12),(.32,.13,.075),True,.1); zeile(34,150,172,15,P,r,(8,12),(7,12),(.32,.13,.075),True,.1)
    st=mat('st',(.72,.62,.46),.9,0,.15,1); cube(29,146,16,5.4,5.4,32,st); cube(29,146,29,3.0,5.6,3.4,mat('dk',(.03,.03,.03))); mesh([(-3.1,-3.1,0),(3.1,-3.1,0),(3.1,3.1,0),(-3.1,3.1,0),(0,0,4.4)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('zi',(.32,.13,.075)),(29,146,32))
    def zyp(x,y,z,h):
        q=6500; t=r.random(q)**.8; an=r.uniform(0,6.283,q); R=h*.105*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.6*r.uniform(.5,1,q); p=np.stack([x+np.cos(an)*R,y+np.sin(an)*R,z+t*h],1); d=np.stack([np.cos(an)*.05,np.sin(an)*.05,.22+0*an],1); leaves(np.stack([p-d,p,p+d],1),.05,np.array([.028,.055,.026])*r.uniform(.6,1.4,(q,1)))
    for x,y,h in((-9,127,13),(-5,128.5,16),(-1.5,127,12),(12,143,14),(45,143,15),(49,143.5,12),(66,162,15),(92,143,14),(24,162,14),(30,163,12),(-16,134,14),(10,186,15),(15,188,13)): zyp(x,y,hh(x,y)-.2,h)
    for i in range(420):
        x=r.uniform(-45,260); y=124+330*r.random()**.8; z=hh(x,y)
        if z<1 or (x>-3 and y<184): continue
        baum(x,y,z-.4,r.uniform(3,5.4),r.uniform(6,10),r,.34,2600,[.055,.095,.026] if r.random()<.6 else [.10,.125,.05])
    for i in range(16): baum(r.uniform(-9,90),126.5,2.2,r.uniform(1.2,1.9),r.uniform(3.5,5),r,.13,4500,[.08,.12,.045])
    boot(-15,62,.35,mat('ru',(.34,.15,.06),.25),1.2); boot(-50,190,2.7,mat('ru2',(.75,.73,.68),.3),1.6); flush(200,r,False); dunst((.84,.80,.82),3000,.92); kamera(4.8,30,.29)
# ---------------------------------------------------------------- Zweierabteil am Abend
def decke(x0,x1,y0,y1,z,d,m,r,um=0,falten=1.0):   # weiche Bettdecke: Kissenform mit Falten
    nx,ny=150,110; X=np.linspace(0,1,nx); Y=np.linspace(0,1,ny); U,V=np.meshgrid(X,Y,indexing='ij'); rand=lambda t,w:np.clip(np.minimum(t,1-t)/w,0,1); k=np.sqrt(np.clip(1-(1-rand(U,.10))**2,0,1))*np.sqrt(np.clip(1-(1-rand(V,.14))**2,0,1)); n=noise(nx,ny,7,5,r)*.5+noise(nx,ny,16,9,r)*.22; ripp=np.sin(U*21+3*np.sin(V*5)+n*6)*.10; Z=z+d*k*(1+falten*(n*.55+ripp)); PX_=x0+(x1-x0)*U; PY=y0+(y1-y0)*V
    if um: PY=PY+(U-.5)*.0; q=np.clip((PX_-(x1-um))/um,0,1); Z=Z-q**2*um*1.5; PX_=np.where(q>0,x1-um+um*np.sin(q*1.2)*.75,PX_)
    V_=np.stack([PX_,PY,Z],2).reshape(-1,3); F=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; o=mesh([tuple(v) for v in V_],F,m); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); s=o.modifiers.new('s','SUBSURF'); s.render_levels=1; return o
def kissen(x,y,z,w,l,h,m,r,rx=0,rz=0):
    n=60; t=np.linspace(-1,1,n); U,V=np.meshgrid(t,t,indexing='ij'); k=(np.clip(1-np.abs(U)**3.2,0,1)*np.clip(1-np.abs(V)**3.2,0,1))**.5; q=noise(n,n,5,5,r)*.35; pin=1-.07*(1-k); P=lambda s:np.stack([U*w/2*(1-.05*V**2)*pin,V*l/2*(1-.05*U**2)*pin,s*h/2*k*(1+q*(s>0))],2).reshape(-1,3); Vv=np.concatenate([P(1),P(-1)]); f=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]; F=f+[tuple(n*n+c for c in g[::-1]) for g in f]; o=mesh([tuple(v) for v in Vv],F,m,(x,y,z),(rx,0,rz)); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); return o
def s_abteil():
    from mathutils import Vector
    r=np.random.default_rng(5); w=mat('w',(.74,.70,.60),.55,0,.03,1.2); holz=mat('h',(.30,.165,.085),.4,0,.35,5,stretch=(14,1.2,14)); holz2=mat('h2',(.30,.165,.085),.4,0,.35,5,stretch=(14,14,1.2)); pol=mat('p',(.030,.125,.118),.95,0,.22,60); leinen=mat('l',(.84,.82,.77),.9,0,.04,180); wolle=mat('wo',(.030,.150,.140),.98,0,.25,140); gelb=mat('ge',(.80,.52,.05),.9,0,.2,140); mess=mat('m',(.72,.50,.22),.25); alu=mat('a',(.60,.61,.61),.3); gum=mat('gu',(.012,.014,.016),.5); tep=mat('t',(.045,.085,.085),.98,0,.35,120)
    for m,v in((mess,.95),(alu,.9)): RI(m.node_tree).inputs['Metallic'].default_value=v
    for m in(wolle,pol,gelb,leinen): RI(m.node_tree).inputs['Sheen Weight'].default_value=.3
    B,T_,H=1.92,2.10,2.42   # Raum: x -.96..96, y 0 (Tür) .. 2.10 (Fenster)
    cube(0,T_/2,-.02,B,T_+2,.04,tep); cube(0,T_/2,H+.02,B,T_+2,.04,w); cube(-B/2-.02,T_/2,H/2,.04,T_+2,H,w); cube(B/2+.02,T_/2,H/2,.04,T_+2,H,holz2)
    for z in(.0,): cube(B/2-.008,T_/2,1.02,.016,T_+2,.03,alu); [cube(B/2-.004,y,1.6,.01,.006,1.7,gum) for y in(.35,1.05,1.75)]
    fx0,fx1,fz0,fz1=-.10,.78,1.02,1.92; W=T_+.02   # Fensterwand mit Ausschnitt
    for x0,x1,z0,z1 in((-B/2,fx0,0,H),(fx1,B/2,0,H),(fx0,fx1,0,fz0),(fx0,fx1,fz1,H)): cube((x0+x1)/2,W+.02,(z0+z1)/2,x1-x0,.04,z1-z0,w)
    for o_,m in((.035,alu),(.012,gum)): [cube(x,W-.012,(fz0+fz1)/2,.03,.03,fz1-fz0+.06,m) for x in(fx0-o_,fx1+o_)]; [cube((fx0+fx1)/2,W-.012,z,fx1-fx0+.10,.03,.03,m) for z in(fz0-o_,fz1+o_)]
    # draußen: blaue Stunde mit Horizont und ein paar Lichtern
    n=bpy.data.materials.new('n'); n.use_nodes=True; nt=n.node_tree; nt.nodes.clear(); g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); q=nt.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value=-1.2; q.inputs[2].default_value=9; cr=nt.nodes.new('ShaderNodeValToRGB'); el=cr.color_ramp.elements; el[0].position=.18; el[0].color=(.004,.010,.014,1); el[1].position=1; el[1].color=(.010,.035,.085,1)
    for p,c in((.22,(.42,.17,.09,1)),(.34,(.16,.15,.20,1)),(.6,(.030,.085,.17,1))): e=el.new(p); e.color=c
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1.3; ou=nt.nodes.new('ShaderNodeOutputMaterial'); K=nt.links.new; K(g.outputs['Position'],s.inputs[0]); K(s.outputs[2],q.inputs[0]); K(q.outputs[0],cr.inputs[0]); K(cr.outputs[0],em.inputs[0]); K(em.outputs[0],ou.inputs[0]); mesh([(-30,22,-4),(30,22,-4),(30,22,20),(-30,22,20)],[(0,1,2,3)],n); lm=mat('lm',(1,.62,.28),.5,9)
    cube(0,21.6,-2.2,60,.02,5.2,mat('bo',(.003,.006,.008)))
    for i in range(13): cube(r.uniform(-4,12),21,r.uniform(.15,.75),.10,.02,.08,lm)
    for i in range(60): cube(-12+i*.45,21.4,.4,.5,.02,r.uniform(.5,1.7),mat('ba',(.004,.008,.010)) if i==0 else bpy.data.materials['ba'])
    # Betten links, Kopf am Fenster
    bx0,bx1=-B/2,-.20
    for z in(.42,1.42):
        cube((bx0+bx1)/2,T_/2-.02,z-.09,bx1-bx0,T_-.04,.10,holz); cube(bx1-.01,T_/2-.02,z-.06,.03,T_-.04,.17,holz); mz=cube((bx0+bx1)/2-.01,T_/2-.02,z+.03,bx1-bx0-.05,T_-.08,.15,leinen); mo=mz.modifiers.new('b','BEVEL'); mo.width=.055; mo.segments=6; [p for p in mz.data.polygons.foreach_set('use_smooth',[True]*6) or []]
        cube(bx0+.012,T_/2,z+.38,.024,T_-.06,.44,pol); kissen((bx0+bx1)/2-.01,T_-.30,z+.20,.62,.44,.20,leinen,r,-.38); kissen((bx0+bx1)/2+.01,T_-.40,z+.215,.56,.40,.17,leinen,r,-.16)
        decke(bx0+.02,bx1+.075,-.01,1.42,z+.075,.115,leinen,r,.16,.8); decke(bx0+.01,bx1+.088,.10,.78,z+.14,.085,wolle if z<1 else gelb,r,.17,.5); decke(bx0+.03,bx1+.025,1.18,1.46,z+.13,.085,leinen,r,.08,.6)
        ly,lz=T_-.10,z+.63; cube(bx0+.05,ly,lz,.05,.07,.07,mess); bpy.ops.mesh.primitive_cylinder_add(radius=.009,depth=.16,location=(bx0+.13,ly-.02,lz),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(mess); sch=rot_([(.022,.07),(.030,.065),(.062,-.045),(.058,-.045),(.028,.058)],mess,(bx0+.22,ly-.03,lz)); sch.rotation_euler=(0,-.25,0); bpy.ops.mesh.primitive_uv_sphere_add(radius=.024,location=(bx0+.215,ly-.03,lz-.012)); bpy.context.object.data.materials.append(mat('bi',(1,.72,.40),.5,14)); lampe(bx0+.225,ly-.035,lz-.075,8.5 if z<1 else 6.5,(1,.60,.29)).data.shadow_soft_size=.03
    cube(bx1-.012,1.42,1.62,.018,1.0,.02,alu); [cube(bx1-.012,y,1.53,.016,.016,.2,alu) for y in(.94,1.42,1.90)]   # Fallschutz
    # Leiter
    for y in(.38,.70): bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=1.72,location=(bx1+.11,y,.85),rotation=(0,-.10,0)); bpy.context.object.data.materials.append(alu); bpy.ops.object.shade_smooth()
    for z in(.26,.54,.82,1.10,1.38): cube(bx1+.168-.10*z,.54,z,.05,.32,.022,holz)
    # Tisch, Becher, Buch, Vorhang
    tz=.80; cube(.52,T_-.19,tz,.80,.36,.028,holz); em_=mat('em',(.86,.84,.78),.18); rot_([(0,.004),(.034,0),(.038,.01),(.040,.078),(.036,.078),(.034,.012),(0,.010)],em_,(.36,T_-.21,tz+.014)); cube(.66,T_-.20,tz+.030,.135,.20,.028,mat('bu',(.42,.055,.035),.7),.3); cube(.655,T_-.202,tz+.054,.12,.18,.02,mat('bu2',(.03,.09,.14),.7),.12)
    sys.path; ab=mat('st',(.042,.150,.140),.92,0,.12,90)
    def stoff(x0,x1,z0,z1,y,m,falten,tie):
        nu,nv=200,50; V=[]; ph=r.uniform(0,6)
        for j in range(nv):
            t=j/(nv-1); k=1-tie*math.exp(-((t-.45)/.2)**2)
            for i in range(nu): u=i/(nu-1); q=falten*6.283*u+.5*math.sin(3*u*6.28+ph)+.3*math.sin(t*5+u*4); V.append((x0+(x1-x0)*u*k,y-.020*math.sin(q)-.007*math.sin(q*2.1+t*3),z1+(z0-z1)*t))
        F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]; o=mesh(V,F,m); o.data.polygons.foreach_set('use_smooth',[True]*len(F))
    stoff(fx1+.09,fx1-.10,.95,1.99,T_-.05,ab,3,.25); stoff(fx0-.06,fx0+.10,.95,1.99,T_-.05,ab,3,.25); bpy.ops.mesh.primitive_cylinder_add(radius=.008,depth=1.12,location=(.34,T_-.05,2.0),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(mess)
    # Mantel am Haken, Tasche
    cube(B/2-.02,.95,1.72,.03,.05,.05,mess); le=mat('le',(.20,.085,.035),.5,0,.2,20); t=cube(.60,1.35,.17,.30,.50,.33,le); m=t.modifiers.new('b','BEVEL'); m.width=.05; m.segments=5; cube(.60,1.35,.30,.31,.51,.012,mess); rot_([(.012,0),(.012,.0)],le,(0,0,-9))
    for s in(-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.09,minor_radius=.010,location=(.60+s*.07,1.35,.34),rotation=(math.pi/2,0,math.pi/2)); bpy.context.object.data.materials.append(le)
    ar=bpy.data.lights.new('o','AREA'); ar.size=.7; ar.energy=11; ar.color=(1,.80,.58); o=bpy.data.objects.new('o',ar); o.location=(.35,.4,2.38); L.sc.collection.objects.link(o); o.visible_camera=False; f=bpy.data.lights.new('f','AREA'); f.size=.8; f.energy=5; f.color=(.35,.60,1); o=bpy.data.objects.new('f',f); o.location=(.34,T_+.25,1.5); o.rotation_euler=(-math.pi/2,0,0); L.sc.collection.objects.link(o); o.visible_camera=False
    welt((.05,.07,.08),.35); c=bpy.data.cameras.new('c'); c.lens=22; c.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',c); o.location=(.50,-1.06,1.36); d=Vector((-.13,2.1,1.12))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.clip_start=.05; L.sc.collection.objects.link(o); L.sc.camera=o; q=L.sc.render; q.resolution_x=int(PX*.75); q.resolution_y=int(PX*.875); q.film_transparent=False; L.sc.view_settings.view_transform='AgX'; L.sc.cycles.max_bounces=8
for n in a[1].split(','):
    try: L.reset(); globals()['s_'+n](); shot(n,SM)
    except Exception as e:
        import traceback; print('Error',n); traceback.print_exc()
