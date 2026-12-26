# Abteil und Bahnhof. Blender -b -P abteil.py -- OUT breit|hoch|halt
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import land as L, bpy, numpy as np
from land import *
OUT=L.OUT
def rrect(x0,x1,z0,z1,r,n=10):
    P=[]
    for cx,cz,a0 in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for i in range(n+1): t=math.radians(a0+90*i/n); P.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return P
def kurve(loops,m,y,ext=0,bev=0,fill=True,bres=3):
    c=bpy.data.curves.new('k','CURVE'); c.dimensions='2D' if fill else '3D'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=bres
    if fill: c.fill_mode='BOTH'
    for P in loops:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,P): p.co=(q[0],q[1],0,1)
    o=bpy.data.objects.new('k',c); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); c.materials.append(m); L.sc.collection.objects.link(o); return o
def rot(profil,m,loc,seg=64):   # Drehkoerper
    V=[];F=[];n=len(profil)
    for i in range(seg):
        a=2*math.pi*i/seg; V+=[(r*math.cos(a),r*math.sin(a),z) for r,z in profil]
    for i in range(seg):
        for j in range(n-1): a,b=i*n+j,((i+1)%seg)*n+j; F.append((a,b,b+1,a+1))
    o=mesh(V,F,m,loc); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); return o
def stoff(x0,x1,z0,z1,y,m,rng,falten=7,tie=0):
    nu,nv=260,60; V=[]; ph=rng.uniform(0,6)
    for j in range(nv):
        t=j/(nv-1); k=1-tie*math.exp(-((t-.42)/.20)**2)
        for i in range(nu):
            u=i/(nu-1); a=falten*2*math.pi*u+.5*math.sin(3*u*6.28+ph)+.35*math.sin(t*5+u*4); xx=x0+(x1-x0)*u*k; V.append((xx,y-.022*math.sin(a)-.008*math.sin(a*2.1+t*3),z1+(z0-z1)*t+.004*math.sin(a)*(t>.98)))
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]; o=mesh(V,F,m); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); return o
def abteil(name,VW,VH,px,hole,tisch,lx,bx,cx,scale=1):
    x0,x1,z0,z1=hole; r=np.random.default_rng(3); py=int(round(px*VH/VW))
    wand=mat('wand',(.80,.77,.69),.55,0,.035,1.2); pol=mat('pol',(.030,.125,.118),.95,0,.22,60); alu=mat('alu',(.60,.61,.61),.32); next(n for n in alu.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=.9; gummi=mat('gu',(.012,.014,.016),.55); holz=mat('ho',(.26,.145,.075),.38,0,.35,5,stretch=(1.2,14,14)); mess=mat('me',(.62,.43,.18),.28); next(n for n in mess.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=1
    kurve([[(-3,-3),(3,-3),(3,3),(-3,3)],rrect(x0-.03,x1+.03,z0-.03,z1+.03,.10)],wand,0,ext=.004,bev=.004)
    kurve([rrect(x0-.045,x1+.045,z0-.045,z1+.045,.115),rrect(x0-.008,x1+.008,z0-.008,z1+.008,.082)],alu,-.010,ext=.006,bev=.006)
    kurve([rrect(x0-.030,x1+.030,z0-.030,z1+.030,.10),rrect(x0+.010,x1-.010,z0+.010,z1-.010,.07)],gummi,.045,ext=.045,bev=.006)
    for sx in(x0-.026,x1+.026):
        for k in range(4): o=rot([(0,.004),(.006,.003),(.0075,0)],alu,(sx,-.018,z0+.12+(z1-z0-.24)*k/3),20); o.rotation_euler=(math.pi/2,0,0)
    # Fuge, Sockel, Polster
    for zz in(z1+.085,): cube(0,-.006,zz,6,.006,.006,gummi)
    if VW>1.5: cube(x1+.085,-.006,0,.005,.006,6,gummi); 
    # Vorhang links, rechts schmal
    st=mat('st',(.042,.150,.140),.92,0,.12,90); nb=next(n for n in st.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); nb.inputs['Sheen Weight'].default_value=.35
    stoff(x0-.075,x0+(.17 if VW>1.5 else .09),z0-.09,z1+.045,-.075,st,r,5 if VW>1.5 else 4,.30); 
    if VW>1.5: stoff(x1+.065,x1-.075,z0-.09,z1+.045,-.075,st,r,3,.22)
    bpy.ops.mesh.primitive_cylinder_add(radius=.0085,depth=(x1-x0)+.22,location=((x0+x1)/2,-.075,z1+.052),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(mess); bpy.ops.object.shade_smooth()
    # Klapptisch
    tx0,tx1,tz,td=tisch; o=kurve([rrect(tx0,tx1,-td,-.03,.05)],holz,0,ext=.010,bev=.006); o.rotation_euler=(0,0,0); o.location=(0,0,tz-.016); VW>1.5 and cube((tx0+tx1)/2,-td*.55,tz-.05,.03,td*.8,.045,alu)
    # Lampe
    s=scale; ly=-.17; rot([(0,0),(.062*s,0),(.062*s,.010*s),(.020*s,.018*s),(.0065*s,.028*s),(.0065*s,.235*s),(0,.235*s)],mess,(lx,ly,tz)); sch=bpy.data.materials.new('sch'); sch.use_nodes=True; nt=sch.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); t=nt.nodes.new('ShaderNodeBsdfTranslucent'); x=nt.nodes.new('ShaderNodeMixShader'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); d.inputs[0].default_value=(.62,.47,.30,1); t.inputs[0].default_value=(.36,.165,.055,1); x.inputs[0].default_value=.5; nt.links.new(d.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],ou.inputs[0])
    rot([(.088*s,.185*s),(.052*s,.315*s)],sch,(lx,ly,tz)); [rot([(q-.0012,h_),(q+.0015,h_-.001),(q+.0015,h_+.004),(q-.0012,h_+.005)],mess,(lx,ly,tz)) for q,h_ in((.088*s,.183*s),(.052*s,.312*s))]; birne=lampe(lx,ly,tz+.245*s,0,(1,.62,.30)); birne.data.shadow_soft_size=.022
    # Becher mit Kaffee
    em=mat('em',(.86,.84,.78),.18); bl=mat('bl',(.015,.06,.085),.2); kf=mat('kf',(.045,.018,.008),.08); R_=.040*s; H_=.078*s; rot([(0,.003),(R_*.86,.0),(R_*.96,.012*s),(R_,H_),(R_*.93,H_),(R_*.90,.012*s),(0,.010)],em,(cx,-.24,tz)); rot([(R_*1.03,H_-.004),(R_*1.03,H_+.003),(R_*.92,H_+.003),(R_*.92,H_-.004)],bl,(cx,-.24,tz)); rot([(0,H_*.86),(R_*.93,H_*.86)],kf,(cx,-.24,tz)); bpy.ops.mesh.primitive_torus_add(location=(cx+R_*1.05,-.24,tz+H_*.52),rotation=(math.pi/2,0,0),major_radius=.024*s,minor_radius=.0052*s); bpy.context.object.data.materials.append(em); bpy.ops.object.shade_smooth()
    # Offenes Buch
    pap=mat('pa',(.80,.74,.60),.9); tin=mat('ti',(.30,.27,.23),.9); ein=mat('ei',(.42,.055,.035),.7); bw,bd=.135*s,.20*s; nu=40; prof=lambda u:.030*s*(1-(1-min(1,u*3.2))**2)*(1-.62*u)+.004
    g=[]; 
    for sg in(-1,1):
        V=[];
        for i in range(nu): u=i/(nu-1); V+=[(sg*u*bw,-bd/2,prof(u)),(sg*u*bw,bd/2,prof(u)),(sg*u*bw,-bd/2,.002),(sg*u*bw,bd/2,.002)]
        F=[]; 
        for i in range(nu-1): a=i*4; F+=[(a,a+4,a+5,a+1),(a+2,a+6,a+4,a),(a+3,a+1,a+5,a+7)]
        F.append(((nu-1)*4,(nu-1)*4+2,(nu-1)*4+3,(nu-1)*4+1)); g.append(mesh(V,F,pap))
        for k in range(15):
            e=1 if (k*7+(sg>0)*3)%6 else .55; y=bd/2-.022*s-k*.0108*s; V=[]
            for i in range(24): u=.12+(.78*e)*i/23; V+=[(sg*u*bw if sg>0 else -(1.02-u)*bw,y,prof(u if sg>0 else 1.02-u)+.0006),(sg*u*bw if sg>0 else -(1.02-u)*bw,y-.0036*s,prof(u if sg>0 else 1.02-u)+.0006)]
            g.append(mesh(V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(23)],tin))
    g.append(cube(0,0,.001,bw*2.06,bd*1.05,.003,ein)); 
    e=bpy.data.objects.new('buch',None); L.sc.collection.objects.link(e); e.location=(bx,-.235,tz); e.rotation_euler=(0,0,.22)
    for o in g: o.parent=e
    # Bettkante unten
    lak=mat('la',(.80,.80,.78),.95); 
    if VW<1.5: pass
    # Kamera
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); D=2.3; o.location=(0,-D,.30); o.rotation_euler=(math.pi/2,0,0); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36*D/VW; c.shift_y=-.30/VW; L.sc.collection.objects.link(o); L.sc.camera=o; L.sc.render.resolution_x=px; L.sc.render.resolution_y=py; L.sc.view_settings.view_transform='Standard'
    fl=bpy.data.lights.new('f','AREA'); fl.shape='RECTANGLE'; fl.size=(x1-x0)*1.5; fl.size_y=(z1-z0)*1.3; fo=bpy.data.objects.new('f',fl); fo.location=((x0+x1)/2-.2,.9,(z0+z1)/2+.55); fo.rotation_euler=(math.radians(-62),0,0); fo.visible_camera=False; L.sc.collection.objects.link(fo)
    sun=sonne(0,(1,.80,.55),0,0); sun.rotation_euler=(math.radians(-66),0,math.radians(-24))
    ob=bpy.data.lights.new('o','AREA'); ob.size=.8; oo=bpy.data.objects.new('o',ob); oo.location=(.9 if VW>1.5 else .1,-1.6,1.5); oo.rotation_euler=(math.radians(48),0,math.radians(14)); oo.visible_camera=False; L.sc.collection.objects.link(oo)
    ob.color=(.25,.95,.88)
    welt((.012,.082,.080),.62); birne.data.energy=1.7*s; fl.energy=.35; fl.color=(.45,.62,1); ob.energy=1.25; shot(name+'_nacht',72)
    birne.data.energy=0; fl.energy=.05; ob.energy=.22; welt((.012,.060,.066),.22); shot(name+'_tunnel',48)
    welt((.83,.90,.93),.92); fl.energy=16; fl.color=(1,.95,.88); ob.energy=5; ob.color=(1,.98,.95); sun.data.energy=5.5; shot(name+'_tag',64)
    print('HOLE',name,[round(v,4) for v in((x0+VW/2)/VW,(x1+VW/2)/VW,(VH/2-z1)/VH,(VH/2-z0)/VH)],flush=True)
def breit(): abteil('breit',2.35,1.47,2000,(-1.09,.40,-.49,.61),(-.86,.20,-.505,.40),-.66,-.26,.06)
def hoch():  abteil('hoch',1.0,2.165,960,(-.455,.455,.02,1.02),(-.40,.40,.005,.34),-.27,.05,.29,.82)
# ---------------------------------------------------------------- Halt 00:48. Kamera wie im Shader: F=1, Horizont .46
def halt():
    r=np.random.default_rng(12); lit=lits(3.2); glas=mat('g',(.02,.03,.04),.1); fr=mat('f',(.45,.42,.36)); 
    zi=bpy.data.materials.new('zi'); zi.use_nodes=True; nt=zi.node_tree; N=nt.nodes.new; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.9; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); br=N('ShaderNodeTexBrick'); br.inputs['Color1'].default_value=(.30,.115,.065,1); br.inputs['Color2'].default_value=(.20,.075,.045,1); br.inputs['Mortar'].default_value=(.24,.20,.16,1); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.25; br.inputs['Row Height'].default_value=.078; br.inputs['Mortar Size'].default_value=.008; nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],br.inputs['Vector']); nt.links.new(br.outputs[0],b.inputs['Base Color'])
    dk=mat('dk',(.035,.045,.045),.45); pf=.62; A=[];B=[]
    # nasser Bahnsteig
    nb=bpy.data.materials.new('nass'); nb.use_nodes=True; nt=nb.node_tree; N=nt.nodes.new; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); tc=N('ShaderNodeNewGeometry'); q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=.55; q.inputs['Detail'].default_value=6; q2=N('ShaderNodeTexNoise'); q2.inputs['Scale'].default_value=60; q2.inputs['Detail'].default_value=4; mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.60; mr.inputs[3].default_value=.05; mr.inputs[4].default_value=.62; bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.10; bu.inputs['Distance'].default_value=.01; K=nt.links.new; K(tc.outputs['Position'],q.inputs['Vector']); K(tc.outputs['Position'],q2.inputs['Vector']); K(q.outputs[0],mr.inputs[0]); K(mr.outputs[0],b.inputs['Roughness']); K(q2.outputs[0],bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.085,.080,.074,1)
    A.append(cube(0,6.4,pf-.5,60,8.8,1.0,nb)); A.append(cube(0,2.55,pf+.004,60,.12,.006,mat('li',(.72,.70,.62),.5))); A.append(cube(0,2.02,pf-.04,60,.14,.12,mat('ka',(.30,.29,.27),.7)))
    # Gebaeude
    n0=len(L.sc.objects); y=10.6
    cube(0,y+3,pf+3,17,6,6,zi); mesh([(-9.2,-3.8,0),(9.2,-3.8,0),(9.2,3.8,0),(-9.2,3.8,0),(-6.5,0,3.1),(6.5,0,3.1)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat('da',(.075,.055,.05),.7,0,.3,3),(0,y+3,pf+6)); cube(0,y-.06,pf+3.25,17.1,.12,.22,fr); cube(0,y-.05,pf+.3,17.1,.1,.6,mat('so',(.20,.19,.175)))
    for i in range(6):
        x=-7+i*2.8
        if i==2: cube(x,y-.05,pf+1.25,1.5,.1,2.5,fr); cube(x,y-.11,pf+1.2,1.2,.05,2.3,mat('tu',(.05,.13,.115),.4)); cube(x,y-.14,pf+1.75,.8,.03,.9,lit[1])
        else: fenster_(x,y,pf+1.75,1.15,1.75,r,1 if i in(1,3,4) else 0,glas,lit,fr); cube(x,y-.12,pf+.82,1.5,.22,.07,fr)
        fenster_(x,y,pf+4.55,1.0,1.4,r,1 if i==4 else 0,glas,lit,fr)
    # Vordach
    cube(-1,y-1.3,pf+3.55,11.5,2.7,.10,dk); cube(-1,y-2.62,pf+3.48,11.6,.08,.26,dk)
    for x in(-6.2,-2.7,.8,4.3): cube(x,y-2.4,pf+1.7,.12,.12,3.5,dk); cube(x+.32,y-2.4,pf+3.15,.06,.06,.95,dk,ry=.78); cube(x-.32,y-2.4,pf+3.15,.06,.06,.95,dk,ry=-.78)
    for x in(-4.4,-.9,2.6): lampe(x,y-1.3,pf+3.25,70,(1,.74,.44)); cube(x,y-1.3,pf+3.46,.9,.14,.06,lit[2])
    # Uhr 00:48
    ux=6.6; uz=pf+4.0; uo=y-.35; weiss=mat('we',(1,.95,.84),.5,1.5)
    for rr,mm,yy in((.50,dk,0),(.44,weiss,-.07)): bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=.12,location=(ux,uo+yy,uz),rotation=(math.pi/2,0,0),vertices=64); bpy.context.object.data.materials.append(mm)
    for k in range(12): a_=k*math.pi/6; cube(ux+.37*math.sin(a_),uo-.14,uz+.37*math.cos(a_),.025,.02,.08,dk,ry=a_)
    for a_,l,w in((math.radians(24),.22,.045),(math.radians(288),.34,.03)): cube(ux+l/2*math.sin(a_),uo-.15,uz+l/2*math.cos(a_),w,.02,l,dk,ry=a_)
    for x in(-10.5,10.8,13): baum(x,y+4,pf,2.4,9,r,.2,9000)
    flush(200,r,False)
    A+=[o for o in L.sc.objects if o not in A]
    # vorn: Schild, Laterne, Bank
    m0=set(L.sc.objects); sy=5.0; blau=mat('blau',(.012,.035,.13),.35,0); weis=mat('w2',(.9,.9,.88),.5); cube(0,sy,pf+2.38,2.7,.07,.62,weis); cube(0,sy-.03,pf+2.38,2.62,.05,.54,blau)
    t=bpy.data.curves.new('t','FONT'); t.body='Irgendwo'; t.size=.47; t.align_x='CENTER'; t.align_y='CENTER'; t.extrude=.002; t.materials.append(weis)
    try: t.font=bpy.data.fonts.load('/System/Library/Fonts/HelveticaNeue.ttc')
    except Exception as e: print('font',e)
    o=bpy.data.objects.new('t',t); o.location=(0,sy-.062,pf+2.38); o.rotation_euler=(math.pi/2,0,0); L.sc.collection.objects.link(o)
    for x in(-1.15,1.15): cube(x,sy+.05,pf+1.35,.08,.08,2.7,dk)
    for x in(-5.2,4.6):
        cube(x,sy+.4,pf+2.2,.10,.10,4.4,dk); cube(x,sy+.1,pf+4.4,.10,.9,.07,dk); cube(x,sy-.25,pf+4.35,.26,.6,.05,lit[2]); lampe(x,sy-.25,pf+4.2,150,(1,.80,.52))
    lampe(0,sy-1.2,pf+4.6,38,(1,.86,.64))
    ho=mat('ho',(.24,.13,.07),.5)
    for k in range(3): cube(2.75,sy+.3+.14*k,pf+.46,1.7,.11,.035,ho); cube(2.75,sy+.74,pf+.62+.14*k,1.7,.03,.10,ho)
    for x in(2.1,3.4): cube(x,sy+.45,pf+.23,.05,.45,.46,dk); cube(x,sy+.76,pf+.5,.05,.05,.95,dk)
    B=[o for o in L.sc.objects if o not in m0]
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=(0,0,2.3); o.rotation_euler=(math.pi/2,0,0); c.sensor_fit='VERTICAL'; c.sensor_height=24; c.lens=24; c.shift_y=.04/3; L.sc.collection.objects.link(o); L.sc.camera=o; L.sc.render.resolution_x=3000; L.sc.render.resolution_y=1000; c.shift_y=.04/3
    welt((.02,.045,.075),.55)
    for q in B:
        if q.type!='LIGHT': q.visible_camera=False
    shot('halt_a',72)
    for q in A:
        if q.type!='LIGHT': q.visible_camera=False
    for q in B: q.visible_camera=True
    shot('halt_b',48)
for n in a[1].split(','): L.reset(); globals()[n]()
