# The street, modelled in Blender (metres). Run through render.py, which sets HERE.
import bpy, os, math, numpy as np, random
from mathutils import Vector as V
R=random.Random(7); pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; VL=S.view_layers[0]; COL=S.collection
GROUPS=['base','dorm','pg','shop','cafe','street']
for g in GROUPS: VL.lightgroups.add(name=g)
def hexc(h): 
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
# ── materials ──
M={}
def mat(n,col,rough=.6,metal=0,bump=0,scale=8,vary=.0,trans=0,coat=0,sheen=0,stain=0):
    m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N.get('Principled BSDF') or next(x for x in N if x.type=='BSDF_PRINCIPLED')
    c=hexc(col); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    if bump or vary or stain:
        g=N.new('ShaderNodeNewGeometry'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=6; no.inputs['Roughness'].default_value=.62; L.new(g.outputs['Position'],no.inputs['Vector'])
        if bump:
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; L.new(no.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
        if vary or stain:
            big=N.new('ShaderNodeTexNoise'); big.inputs['Detail'].default_value=8; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.35 if stain else 1.6); L.new(g.outputs['Position'],mp.inputs[0]); L.new(mp.outputs[0],big.inputs['Vector']); big.inputs['Scale'].default_value=1.3
            r=N.new('ShaderNodeValToRGB'); k=max(vary,stain); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.62; r.color_ramp.elements[0].color=tuple(x*(1-k) for x in c[:3])+(1,); r.color_ramp.elements[1].color=c; L.new(big.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    return m
mat('plaster','e6e3da',.82,bump=.35,scale=30,stain=.42); mat('cream','e9d9bd',.85,bump=.3,scale=30,stain=.35); mat('concrete','8f8d88',.85,bump=.5,scale=18,vary=.4)
mat('navy','1b2b63',.45,bump=.1,scale=30,stain=.3); mat('teal','0d7a78',.5,bump=.15,scale=25,stain=.3); mat('rust','b4491c',.6,bump=.25,scale=20,stain=.45); mat('room','efe4d2',.9); mat('roomcool','cfe0dc',.9)
mat('steel','9aa0a6',.32,1,vary=.3); mat('iron','15171a',.45,.7); mat('white','e9e9e6',.4); mat('black','0b0b0d',.35); mat('wood','8a5630',.5,bump=.2,scale=14,vary=.45,coat=.2); mat('darkwood','3c2415',.45,bump=.2,scale=14,vary=.4,coat=.3)
mat('tank','0a0a0b',.55,bump=.1); mat('bark','4a382a',.95,bump=1,scale=20,vary=.4); mat('terracotta','a8502c',.8,bump=.2,vary=.3); mat('soil','2a1d14',1); mat('tile','b9b2a5',.4,vary=.2); mat('brass','c79a4a',.25,1); mat('shutter','a9adb0',.38,.9,vary=.35); mat('paving','77726b',.62,bump=.5,scale=14,vary=.45); mat('kerb','9c968b',.8,bump=.5,vary=.4)
CL=['c23b32','e0a63a','2d6b8f','3f8f6b','e8dfd0','7b3f78','1f2f55','d77a8a','c8763a','8fb3c9']
for i,c in enumerate(CL): mat(f'cl{i}',c,.9,sheen=.4,bump=.15,scale=60)
def nodemat(n): m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree.nodes,m.node_tree.links
# brick
m=mat('brick','8c3b26',.85); N,L=m.node_tree.nodes,m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); c=N.new('ShaderNodeCombineXYZ'); ad=N.new('ShaderNodeMath'); br=N.new('ShaderNodeTexBrick'); L.new(g.outputs['Position'],s.inputs[0]); L.new(s.outputs[0],ad.inputs[0]); L.new(s.outputs[1],ad.inputs[1]); L.new(ad.outputs[0],c.inputs[0]); L.new(s.outputs[2],c.inputs[1]); L.new(c.outputs[0],br.inputs['Vector'])
for k,v in {'Scale':1,'Mortar Size':.007,'Brick Width':.23,'Row Height':.078,'Bias':-.1}.items(): br.inputs[k].default_value=v
br.inputs['Color1'].default_value=hexc('a04a2e'); br.inputs['Color2'].default_value=hexc('6d2c1d'); br.inputs['Mortar'].default_value=hexc('8d8175'); L.new(br.outputs['Color'],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Distance'].default_value=.012; bp.inputs['Strength'].default_value=.8; L.new(br.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
# glass
m,N,L=nodemat('glass'); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.96,.95,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; L.new(fr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
# wet road
m=mat('road','1c1d20',.5); N,L=m.node_tree.nodes,m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); g=N.new('ShaderNodeNewGeometry'); a1=N.new('ShaderNodeTexNoise'); a1.inputs['Scale'].default_value=.42; a1.inputs['Detail'].default_value=5; a1.inputs['Roughness'].default_value=.55; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.47; r.color_ramp.elements[1].position=.58; r.color_ramp.elements[0].color=(.045,)*3+(1,); r.color_ramp.elements[1].color=(.33,)*3+(1,); f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=55; f.inputs['Detail'].default_value=4; bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.008; ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=1.0
for q in (a1,f): L.new(g.outputs['Position'],q.inputs['Vector'])
L.new(a1.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness']); L.new(r.outputs[0],ml.inputs[0]); L.new(ml.outputs[0],bp.inputs['Strength']); L.new(f.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
# leaf
m,N,L=nodemat('leaf'); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.4; d=N.new('ShaderNodeBsdfPrincipled'); d.inputs['Roughness'].default_value=.42; t=N.new('ShaderNodeBsdfTranslucent'); at=N.new('ShaderNodeVertexColor'); at.layer_name='c'; L.new(at.outputs[0],d.inputs['Base Color']); L.new(at.outputs[0],t.inputs[0]); L.new(d.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
def glow(n,col,st):
    m,N,L=nodemat(n); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=hexc(col); e.inputs[1].default_value=st; L.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return n
glow('bulb','ffb765',28); glow('tube','eaf6ff',9); glow('warmtube','ffd9a0',8); glow('sgteal','55eadb',2.2); glow('sgwarm','ffe6bd',1.9); glow('sgred','ff4a36',5); glow('sgwhite','f3f6ff',2); glow('sgorange','ff8a2b',3.2); glow('win','ffb468',.55); glow('wincool','9cc4ff',.5); glow('screen','8fd8ff',2)
# ── geometry collectors ──
A={}
def acc(m,kind,g='base'): return A.setdefault((m,kind,g),[[],[],0])
CUBE=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); CF=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
def put(m,kind,v,f,g='base'):
    a=acc(m,kind,g); a[0].append(np.asarray(v,float)); a[1]+= [[i+a[2] for i in q] for q in f]; a[2]+=len(v)
def rot(v,rx=0,ry=0,rz=0):
    for ang,(i,j) in ((rx,(1,2)),(ry,(2,0)),(rz,(0,1))):
        if ang: c,s=math.cos(ang),math.sin(ang); v=v.copy(); a,b=v[:,i].copy(),v[:,j].copy(); v[:,i]=a*c-b*s; v[:,j]=a*s+b*c
    return v
def box(m,x,y,z,w,d,h,rx=0,ry=0,rz=0,g='base',k='bev'): put(m,k,rot(CUBE*[w,d,h],rx,ry,rz)+[x,y,z],CF,g)
def tube(m,p,q,r,n=12,g='base',r2=None):
    p,q=np.array(p,float),np.array(q,float); d=q-p; l=np.linalg.norm(d); d/=l; u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); a=np.arange(n)*2*pi/n; ring=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; r2=r if r2 is None else r2
    put(m,'smo',np.vstack([p+ring*r,q+ring*r2]),[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],g)
def lathe(m,x,y,z,prof,n=24,g='base',fold=0,nf=9):
    vs=[]; 
    for r,h in prof:
        for i in range(n): a=2*pi*i/n; rr=r*(1+fold*math.sin(a*nf)*(1 if h<prof[-1][1]*.5 else .2)); vs.append([x+rr*math.cos(a),y+rr*math.sin(a),z+h])
    k=len(prof); put(m,'smo',vs,[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k-1) for i in range(n)],g)
def ball(m,x,y,z,r,g='base',sz=1): lathe(m,x,y,z,[(r*math.sin(t*pi/8)+1e-4,-r*sz*math.cos(t*pi/8)) for t in range(9)],14,g)
def torus(m,x,y,z,Rr,r,n=36,k=8,ry=0,rz=0):
    v=[];f=[]
    for i in range(n):
        for j in range(k): a,b=2*pi*i/n,2*pi*j/k; v.append([(Rr+r*math.cos(b))*math.cos(a),r*math.sin(b),(Rr+r*math.cos(b))*math.sin(a)]); f.append([i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k])
    put(m,'smo',rot(np.array(v),0,ry,rz)+[x,y,z],f)
def cloth(m,x,y,z,w,h,amp=.04,nf=5,flat=0,rz=0,g='base'):
    nx,nz=max(16,int(nf*8)),6; v=[];f=[]; ph=R.random()*9
    for j in range(nz+1):
        for i in range(nx+1): u=i/nx; t=j/nz; v.append([(u-.5)*w*(1+.05*t),amp*(.35+.65*t)*math.sin(u*nf*2*pi+ph)+amp*.4*math.sin(u*nf*4.6+ph),-t*h])
    f=[[j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i] for j in range(nz) for i in range(nx)]; put(m,'smo',rot(np.array(v),0,0,rz)+[x,y,z],f,g)
def wall(m,x0,x1,z0,z1,y,th,ops):
    xs=sorted({x0,x1,*[o[0] for o in ops],*[o[0]+o[2] for o in ops]}); zs=sorted({z0,z1,*[o[1] for o in ops],*[o[1]+o[3] for o in ops]})
    for a,b in zip(xs,xs[1:]):
        run=None
        for c,d in list(zip(zs,zs[1:]))+[(None,None)]:
            solid=c is not None and not any(o[0]-1e-6<=a and b<=o[0]+o[2]+1e-6 and o[1]-1e-6<=c and d<=o[1]+o[3]+1e-6 for o in ops)
            if solid: run=[run[0] if run else c,d]
            elif run: box(m,(a+b)/2,y+th/2,(run[0]+run[1])/2,b-a,th,run[1]-run[0],k='raw'); run=None
def window(x,z,w,h,y,fm='iron',nx=2,nz=1,t=.05,sill=None,gl=True):
    for q in (0,h): box(fm,x+w/2,y,z+q+(t/2 if q==0 else -t/2),w,.07,t)
    for i in range(nx+1): box(fm,x+t/2+(w-t)*i/nx,y,z+h/2,t,.07,h)
    for i in range(1,nz): box(fm,x+w/2,y,z+h*i/nz,w,.05,t*.8)
    if gl: put('glass','raw',[[x,y,z],[x+w,y,z],[x+w,y,z+h],[x,y,z+h]],[[0,1,2,3]])
    if sill: box(sill,x+w/2,y-.16,z-.04,w+.16,.26,.07)
def text(s,x,y,z,size,m,g,font='jak',ext=.05,align='CENTER',back=None):
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.font=bpy.data.fonts.load(os.path.join(HERE,font+'.ttf'),check_existing=True); c.size=size; c.extrude=ext; c.align_x=align; c.materials.append(M[m]); o=bpy.data.objects.new(s,c); o.location=(x,y,z); o.rotation_euler=(pi/2,0,0); COL.objects.link(o); o.lightgroup=g; return o
def lamp(kind,x,y,z,e,col,g,size=.1,sx=None,rx=0,spot=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hexc(col)[:3]; o=bpy.data.objects.new('l',l); o.location=(x,y,z); o.rotation_euler=(rx,0,0); o.lightgroup=g; COL.objects.link(o); o.visible_camera=False; o.visible_glossy=kind!='AREA'
    if kind=='AREA': l.shape='RECTANGLE'; l.size=sx or size; l.size_y=size
    elif kind=='SPOT': l.spot_size=spot or 1.9; l.spot_blend=.8; l.shadow_soft_size=size
    elif kind=='POINT': l.shadow_soft_size=size
    return o
def shell(x0,x1,z0,h,y,dp,m,fl='tile'):  # a room behind the facade
    w=x1-x0; c=(x0+x1)/2; box(m,c,y+dp,z0+h/2,w,.1,h,k='raw'); box(m,x0+.05,y+dp/2,z0+h/2,.1,dp,h,k='raw'); box(m,x1-.05,y+dp/2,z0+h/2,.1,dp,h,k='raw'); box(fl,c,y+dp/2,z0+.03,w,dp,.06,k='raw'); box('white',c,y+dp/2,z0+h-.05,w,dp,.1,k='raw')
LEAF=[[],[],[]]
def leaves(P,size,tones):
    for p in P:
        d=np.array([R.gauss(0,1),R.gauss(0,1),R.gauss(-.3,.7)]); d/=np.linalg.norm(d); u=np.cross(d,[R.gauss(0,1),R.gauss(0,1),1]); u/=np.linalg.norm(u)+1e-9; n=np.cross(d,u); s=size*(.6+R.random()*.8); b=len(LEAF[0])*6; p=np.array(p)
        LEAF[0].append([p,p+d*s*.45+u*s*.3+n*s*.08,p+d*s*.5,p+d*s*.45-u*s*.3+n*s*.08,p+d*s*.85+u*s*.14+n*s*.02,p+d*s*1.1-n*s*.12]); LEAF[1]+=[[b,b+1,b+2],[b,b+2,b+3],[b+1,b+5,b+2],[b+2,b+5,b+3]]; c=hexc(tones[int(R.random()*len(tones))]); LEAF[2].append(c)
GR=['3f6b2a','567f2f','2f5526','6f9238','45702c']
def tree(x,y,h,r,n):
    pts=[(np.array([x,y,.1]),np.array([x+R.uniform(-.1,.1),y,h*.45]),.13)]; tips=[]; tube('bark',*pts[0][:2],.14,12,r2=.1)
    for i in range(8):
        a=i*.785+R.random()*.5; q=pts[0][1]; e=q+np.array([math.cos(a)*r*.62,math.sin(a)*r*.5,h*.22+R.random()*h*.22]); tube('bark',q-[0,0,R.random()*.5],e,.065,8,r2=.03)
        for j in range(4): e2=e+np.array([R.uniform(-.5,.5)*r,R.uniform(-.45,.45)*r,R.uniform(-.1,.5)*r]); tube('bark',e,e2,.025,6,r2=.008); tips.append(e2); tips.append((e+e2)/2)
    P=[]; 
    while len(P)<n: t=tips[int(R.random()*len(tips))]; P.append(t+np.array([R.gauss(0,.27),R.gauss(0,.27),R.gauss(0,.2)])*r*.62)
    leaves(P,.2,GR)
def pot(x,y,z,s=1,kind=0,m='terracotta'):
    lathe(m,x,y,z,[(.001,0),(.13*s,0),(.19*s,.3*s),(.21*s,.31*s),(.21*s,.36*s),(.17*s,.36*s),(.16*s,.31*s),(.001,.31*s)]); P=[]
    for _ in range(int((130 if kind==0 else 90)*s)):
        if kind==0: a=R.random()*6.28; q=R.random()**.5*.3*s; P.append([x+math.cos(a)*q,y+math.sin(a)*q,z+.4*s+R.random()*.5*s])
        else: P.append([x+R.gauss(0,.09)*s,y+R.gauss(0,.09)*s-.1*s,z+.42*s-R.random()**2*.75*s])
    leaves(P,.17*s,GR)
def chain(p,q,sag,n,r=.012,m='iron'):
    P=[np.array(p)+(np.array(q)-np.array(p))*i/n-np.array([0,0,sag*4*(i/n)*(1-i/n)]) for i in range(n+1)]
    for a,b in zip(P,P[1:]): tube(m,a,b,r,6)
    return P
def bulbs(P,g,e,step=1):
    for i,p in enumerate(P[1:-1:step]): ball('bulb',p[0],p[1],p[2]-.09,.04,g); tube('black',p,p-np.array([0,0,.06]),.018,6); (i%3==1) and lamp('POINT',p[0],p[1]-.02,p[2]-.12,e,'ffb060',g,.05)
# ── ground and surroundings ──
put('road','raw',[[-60,-40,0],[60,-40,0],[60,-3.2,0],[-60,-3.2,0]],[[0,1,2,3]])
for i in range(-26,27): box('kerb',i*1.2,-3.12,.07,1.18,.18,.2)
for i in range(-40,41):
    for j in range(5): box('paving',i*.6+(j%2)*.3,-2.72+j*.6,.115,.59,.59,.1+R.random()*.006)
mat('paint','c9c6bb',.55,vary=.75)
for i in range(-9,10): box('paint',i*3.4+.6,-11.5,.002,1.7,.13,.006,k='raw')
box('iron',4.4,-6.2,.0,.7,.7,.02); lathe('iron',-3,-8,0,[(.001,.012),(.36,.012),(.38,.004)],32)
for i in range(34):
    x=-40+i*2.5+R.random(); h=R.uniform(5,11); y=R.uniform(13,30); w=R.uniform(2.4,5); mat(f'far{i%4}',['24304a','2a3350','1f2942','303a55'][i%4],.95) if i<4 else 0; box(f'far{i%4}',x,y,h/2,w,3,h,k='raw')
    for _ in range(9): R.random()<.4 and box('win' if R.random()<.75 else 'wincool',x+R.uniform(-.38,.38)*w,y-1.52,R.uniform(.3,.92)*h,.45,.03,.6,k='raw')
for x,w,h,m in ((-17.9,6.4,8.2,'concrete'),(18.6,6.6,7.6,'cream')):
    s=1 if x>0 else -1; ops=[(x-w/2+.8+i*1.9,1.1+j*2.7,1.1,1.3) for i in range(3) for j in range(3)]; wall(m,x-w/2,x+w/2,0,h,.6,.25,ops); box('black',x,3,h/2,w-.3,4,h-.3,k='raw'); [window(*o,.7,nx=2) for o in ops]; [box('win' if k_%4==1 else 'black',o[0]+o[2]/2,.93,o[1]+o[3]/2,o[2],.03,o[3],k='raw') for k_,o in enumerate(ops)]; box(m,x,3,h,w,5.2,.2)
# ── DormBook ──
x0,x1,W=7.3,14.7,7.4; FH=2.85; Y=0; cx=11
ops=[(x0+.5,.35,4.3,2.1),(x0+5.3,.15,1.6,2.3)]+[(x0+.42+i*2.28,FH*f+.75,2.0,1.65) for f in (1,2,3) for i in range(3)]
wall('plaster',x0,x1,0,FH*4+.75,Y,.25,ops)
for f in range(4): shell(x0+.12,x1-.12,FH*f+.1,FH-.05,Y+.2,3.4,'roomcool'); box('teal' if f else 'concrete',cx,Y-.12,FH*(f+1),W+.1,.5,.16)
for f in (1,2,3):
    for i in range(3):
        x=x0+.42+i*2.28; z=FH*f+.75; window(x,z,2.0,1.65,Y+.14,'iron',2,1); box('teal',x+1,Y-.015,z-.31,2.0,.05,.5)
        for b in range(2):  # bunks
            bx=x+.52+b*1.0; by=Y+2.1
            for px in (-.42,.42):
                for py in (-.95,.95): tube('teal',(bx+px,by+py,FH*f+.1),(bx+px,by+py,FH*f+2.1),.028,8)
            for k,bz in enumerate((.55,1.52)):
                box('steel',bx,by,FH*f+bz,.86,1.92,.05); box('white',bx,by,FH*f+bz+.1,.8,1.86,.15); box(f'cl{(f*5+i*3+b*2+k*7)%10}',bx,by+.18,FH*f+bz+.19,.84,1.4,.07); box('white',bx,by-.72,FH*f+bz+.23,.55,.32,.1)
            box('cl4',bx,by-.98,FH*f+1.75,.84,.03,.2)
        cloth(f'cl{[9,4,2][f-1]}',x+.18,Y+.36,z+1.62,.34,1.6,.05,3)
    lamp('AREA',cx,Y+1.3,FH*(f+1)-.12,100,'f3f3ee','dorm',.5,6)
    [box('tube',x0+1.4+i*2.28,Y+1.3,FH*(f+1)-.14,1.2,.06,.04,g='dorm') for i in range(3)]
window(x0+.5,.35,4.3,2.1,Y+.12,'teal',3,1); window(x0+5.3,.15,1.6,2.3,Y+.12,'teal',2,1); box('steel',x0+6.05,Y+.02,1.2,.03,.05,.5); box('steel',x0+6.17,Y+.02,1.2,.03,.05,.5)
box('wood',x0+2.2,Y+2.2,.7,2.6,.6,1.1); box('teal',x0+2.2,Y+1.88,.7,2.5,.03,.9); box('black',x0+2.6,Y+2.1,1.42,.55,.03,.34); box('screen',x0+1.3,Y+3.45,1.85,1.1,.04,.65,g='dorm')
for i in range(6):
    for j in range(3): box('wood',x0+2.5+i*.3,Y+3.4,1.5+j*.3,.26,.2,.26); box('brass',x0+2.5+i*.3,Y+3.27,1.5+j*.3,.05,.02,.1)
box('cl2',x0+4.2,Y+1.9,.4,.9,.8,.35); box('cl2',x0+4.2,Y+2.25,.75,.9,.2,.6); pot(x0+.9,Y+1.1,.12,1.4)
lamp('AREA',cx-.6,Y+1.4,2.7,150,'ffe9cc','dorm',.6,5.5); lamp('AREA',x0+6.1,Y-.45,2.68,26,'fff0da','dorm',.3,1.3)
box('concrete',x0+6.1,Y-.55,2.72,2.0,1.3,.12); box('concrete',cx,Y+2,FH*4+.02,W,4.2,.14)
for i in range(4): tube('iron',(cx-2.8+i*1.47,Y+.5,FH*4+.7),(cx-2.8+i*1.47,Y+.5,FH*4+1.3),.03)
box('iron',cx-.6,Y+.5,FH*4+1.05,4.9,.05,.05); box('iron',cx-.6,Y+.5,FH*4+1.27,4.9,.05,.05); text('DormBook',cx-.6,Y+.45,FH*4+1.33,1.12,'sgteal','dorm',ext=.05)
def tank(x,y,z): lathe('tank',x,y,z,[(.001,0),(.6,0),(.62,.1)]+[(.62-(k%2)*.03,.1+k*.12) for k in range(9)]+[(.55,1.2),(.25,1.38),(.25,1.46),(.001,1.46)],28)
[tube('concrete',(14.0+a,Y+2.4+b,FH*4),(14.0+a,Y+2.4+b,FH*4+.8),.07) for a in(-.4,.4) for b in(-.4,.4)]; tank(14.0,Y+2.4,FH*4+.8)
# ── आपका PG ──
x0,x1,W=.4,6.8,6.4; FH=2.95; Y=-.25; cx=3.6
ops=[(x0+.5,.95,1.5,1.35),(x0+2.55,.15,1.3,2.2),(x0+4.4,.95,1.5,1.35)]+[(x0+.7+i*2.9,FH*f+.12,2.1,2.2) for f in (1,2) for i in range(2)]
wall('brick',x0,x1,0,FH*3+.35,Y,.3,ops); box('cream',cx,Y+.1,FH*3+.4,W+.3,.65,.14); box('cream',cx,Y-.03,.35,W+.02,.12,.5)
for f in range(3): shell(x0+.15,x1-.15,FH*f+.1,FH-.05,Y+.25,3.3,'room','wood'); f and box('room',cx,Y+1.9,FH*f+FH/2,.12,3.2,FH,k='raw')
window(x0+.5,.95,1.5,1.35,Y+.16,'darkwood',2,2,.07,'cream'); window(x0+4.4,.95,1.5,1.35,Y+.16,'darkwood',2,2,.07,'cream'); box('darkwood',x0+3.2,Y+.2,1.22,1.22,.07,2.15); [box('wood',x0+2.93+i*.54,Y+.15,.75+j*.95,.4,.03,.75) for i in range(2) for j in range(2)]; ball('brass',x0+3.12,Y+.1,1.2,.035)
for a in (0,1): box('cream',x0+2.47+a*1.46,Y-.05,1.2,.14,.14,2.4)
box('cream',x0+3.2,Y-.05,2.42,1.7,.2,.16); box('concrete',x0+3.2,Y-.45,.2,1.7,.7,.12)
for i,xx in enumerate((x0+.9,x0+4.8)): cloth('cl1',xx-.15,Y+.36,2.28,.5,1.3,.05,4); cloth('cl1',xx+.85,Y+.36,2.28,.5,1.3,.05,4)
for f in (1,2):
    for i in range(2):
        x=x0+.7+i*2.9; z=FH*f+.12; k=(f+i)%2; window(x,z,2.1,2.2,Y+.18,'darkwood',3,3,.06); bx=x+1.05; box('cream',bx,Y-.5,z-.1,2.75,1.1,.14)
        for j in range(20): tube('iron',(bx-1.3+j*.137,Y-1.0,z),(bx-1.3+j*.137,Y-1.0,z+.95),.011,6)
        for s in(-1,1):
            tube('iron',(bx+s*1.32,Y-1.0,z-.02),(bx+s*1.32,Y-1.0,z+1),.022); [tube('iron',(bx+s*1.32,Y-1+j*.14,z),(bx+s*1.32,Y-1+j*.14,z+.95),.011,6) for j in range(7)]; tube('darkwood',(bx+s*1.32,Y-1,z+.98),(bx+s*1.32,Y,z+.98),.03)
        tube('darkwood',(bx-1.35,Y-1,z+.98),(bx+1.35,Y-1,z+.98),.035)
        cloth(f'cl{[0,8,2,3][f*2+i-2]}',x+.25,Y+.4,z+2.15,.55,2.1,.06,4); cloth(f'cl{[0,8,2,3][f*2+i-2]}',x+1.88,Y+.4,z+2.15,.4,2.1,.06,3)
        box('darkwood',bx+.1,Y+2.6,z+.2,1.7,1.0,.3); box('white',bx+.1,Y+2.6,z+.42,1.65,.95,.18); box(f'cl{[6,3,5,0][f*2+i-2]}',bx+.35,Y+2.6,z+.53,1.15,1.0,.08); box('white',bx-.5,Y+2.7,z+.58,.35,.6,.12); box('darkwood',bx+.1,Y+3.1,z+.6,1.75,.07,.7)
        box('wood',bx-.2,Y+3.44,z+1.65,.6,.03,.45); box(f'cl{(f*3+i)%10}',bx-.2,Y+3.42,z+1.65,.5,.02,.35)
        lamp('POINT',bx,Y+1.5,z+2.0,62,'ffb062','pg',.12); ball('bulb',bx,Y+1.5,z+2.05,.07,'pg'); tube('black',(bx,Y+1.5,z+2.1),(bx,Y+1.5,z+2.6),.01,6)
        pot(bx-1.05,Y-.75,z-.02,.75,k); pot(bx+1.0,Y-.75,z-.02,.7,1-k); (f==2) and pot(bx+.6,Y-.78,z-.02,.6,1)
P=chain((x0+3.75,Y-.8,FH*2+1.95),(x0+6.25,Y-.8,FH*2+1.95),.08,8,.006); [cloth(f'cl{c}',P[i][0]+.1,Y-.8,P[i][2],.4,.6,.03,2) for i,c in ((1,4),(3,2),(5,7),(6,9))]
for i in range(2): lamp('POINT',x0+1.25+i*3.9,Y+1.5,2.2,55,'ffc07a','pg',.12)
for s in (-1,1): xx=x0+3.2+s*.95; box('iron',xx,Y-.1,1.95,.1,.14,.05); lathe('iron',xx,Y-.2,1.68,[(.05,0),(.09,.04),(.09,.05)]); ball('bulb',xx,Y-.2,1.82,.055,'pg'); lathe('iron',xx,Y-.2,1.92,[(.12,0),(.02,.12)]); lamp('POINT',xx,Y-.28,1.8,14,'ffa850','pg',.05)
box('darkwood',cx,Y-.08,FH*3-.02+.98,4.3,.14,1.12); text('आपका',cx+.72,Y-.17,FH*3+.74,.74,'sgwarm','pg','bal',.03,'RIGHT'); text('PG',cx+.93,Y-.17,FH*3+.74,.84,'sgwarm','pg',ext=.03,align='LEFT'); lamp('AREA',cx,Y-.6,FH*3+1.0,32,'ffd9a0','pg',.4,3.4,rx=pi/2)
for s in(-1,1): tube('iron',(cx+s*1.7,Y,FH*3+.4),(cx+s*1.7,Y+1.2,FH*3+.45),.03)
box('brick',5.9,Y+1.8,FH*3+1.0,1.4,1.4,1.5); pot(1.1,Y+.1,FH*3+.47,.8); pot(6.5,Y+.1,FH*3+.47,.7,1)
# ── Retail Book ──
x0,x1,W=-7.7,-.3,7.4; Y=.05; cx=-4; FH=3.5
ops=[(x0+.35,.45,4.7,2.35),(x0+5.45,.15,1.5,2.65)]+[(x0+.55+i*2.25,FH+.95,1.75,1.5) for i in range(3)]
wall('cream',x0,x1,0,FH+3.35,Y,.28,ops); box('navy',cx,Y-.02,.3,W,.1,.35); shell(x0+.15,x1-.15,.1,FH-.1,Y+.25,4.2,'room','wood'); shell(x0+.15,x1-.15,FH+.1,3,Y+.25,2.6,'room','wood'); box('cream',cx,Y-.05,FH+3.4,W+.3,.55,.16); box('concrete',cx,Y+1.9,FH+3.25,W,3.6,.12)
window(x0+.35,.45,4.7,2.35,Y+.12,'navy',2,1,.08); window(x0+5.45,.15,1.5,2.65,Y+.12,'navy',1,1,.1); tube('brass',(x0+5.7,Y,.9),(x0+5.7,Y,1.7),.02)
for i in range(3): window(x0+.55+i*2.25,FH+.95,1.75,1.5,Y+.15,'navy',2,2,.06,'cream'); [box('navy',x0+.55+i*2.25+(-.24 if s<0 else 1.99),Y-.04,FH+1.7,.42,.05,1.55) for s in(-1,1)]; [box('navy',x0+.55+i*2.25+(-.24 if s<0 else 1.99),Y-.08,FH+1.05+j*.12,.34,.04,.05,rx=.5) for s in(-1,1) for j in range(12)]
box('navy',cx,Y-.12,FH-.12,W+.05,.3,.95); text('Retail Book',cx,Y-.33,FH-.34,.66,'sgwhite','shop',ext=.03); lamp('AREA',cx,Y-.75,FH-.1,16,'ffe2b8','shop',.3,5.4,rx=pi/2)
n=20
for i in range(n):  # striped awning
    a=x0+.1+(W-.2)*i/n; w=(W-.2)/n; m='cl4' if i%2 else 'cl6'; put(m,'raw',[[a,Y-.15,FH-.62],[a+w,Y-.15,FH-.62],[a+w,Y-1.25,FH-1.02],[a,Y-1.25,FH-1.02]],[[0,1,2,3]]); put(m,'raw',[[a,Y-1.25,FH-1.02],[a+w,Y-1.25,FH-1.02]]+[[a+w*(1-j/8),Y-1.25,FH-1.02-.16-.07*math.sin(pi*j/8)] for j in range(9)],[list(range(11))])
for j,fx in enumerate((x0+1.0,x0+2.0,x0+3.0)):
    c=[0,2,1][j]; y=Y+.75; lathe('white',fx,y,.5,[(.18,0),(.18,.03),(.02,.05),(.02,.75)]); lathe(f'cl{c}',fx,y,1.0,[(.33,-.25),(.27,.1),(.17,.38),(.14,.5)],48,fold=.12); lathe(f'cl{c}',fx,y,1.45,[(.14,.03),(.17,.2),(.19,.32),(.2,.42),(.13,.5),(.06,.54)]); lathe('wood',fx,y,1.98,[(.055,0),(.05,.1),(.001,.13)])
for r_,(rx0,ry) in enumerate(((x0+.7,Y+2.3),(x0+3.2,Y+1.9))):
    tube('brass',(rx0,ry,1.75),(rx0+1.8,ry,1.75),.02); [tube('brass',(rx0+q,ry,.15),(rx0+q,ry,1.75),.02) for q in(0,1.8)]
    for i in range(17): cloth(f'cl{(i//2*3+r_*4)%10}',rx0+.1+i*.1,ry,1.68,.5,.95+.1*(i%3),.02,1.5,rz=1.15)
for i in range(6):
    for j in range(5):
        xx=x0+.8+i*1.0; zz=.55+j*.52; j or box('wood',xx,Y+4.1,1.7,1.0,.45,2.7); box('room',xx,Y+3.92,zz+.2,.9,.12,.44); [box(f'cl{(i*2+j*3+q)%10}',xx,Y+3.8,zz+.03+q*.075,.6,.3,.07) for q in range(4)]
box('wood',x0+6.2,Y+2.8,.65,1.3,.6,1.05); box('black',x0+6.2,Y+2.7,1.34,.45,.03,.32)
lamp('AREA',cx,Y+1.6,FH-.2,210,'ffdfb0','shop',.6,6); [box('warmtube',x0+1.2+i*1.7,Y+1.4,FH-.17,.9,.07,.04,g='shop') for i in range(4)]; lamp('AREA',x0+2.6,Y+.5,2.75,45,'fff0d8','shop',.3,4)
for i in range(3): lamp('POINT',x0+1.4+i*2.25,Y+1.3,FH+2.3,26,'ffc88c','shop',.1); [box('wood' if (i+j)%2 else 'terracotta',x0+.9+i*2.25+j*.45,Y+2.3,FH+.5+(j%2)*.2,.4,.4,.7+.4*(j%2)) for j in range(3)]
# ── FBOS ──
x0,x1,W=-14.2,-8.2,6.0; Y=-.1; cx=-11.2; FH=3.55
wall('rust',x0,x1,0,FH+.75,Y,.28,[(x0+.4,.15,3.6,2.6),(x0+4.45,.15,1.15,2.45)]); shell(x0+.15,x1-.15,.1,FH-.1,Y+.25,3.8,'room','tile'); box('concrete',cx,Y-.02,FH+.8,W+.2,.5,.12); box('concrete',cx,Y+2,FH+.08,W,4,.14)
for i in range(11): tube('shutter',(x0+.4,Y+.12,2.72-i*.085),(x0+4.0,Y+.12,2.72-i*.085),.05,8)
box('iron',x0+2.2,Y+.12,1.78,3.6,.06,.08); box('darkwood',x0+5.02,Y+.16,1.36,1.1,.07,2.4); box('warmtube',x0+5.02,Y+.115,1.75,.7,.01,1.0,g='cafe'); [box('darkwood',x0+5.02,Y+.1,1.42+i*.33,.74,.03,.035) for i in range(3)]
box('wood',x0+2.2,Y+1.5,.62,3.2,.6,1.0); box('darkwood',x0+2.2,Y+1.45,1.15,3.4,.75,.07); [box('cl8',x0+.85+i*.3,Y+1.18,.62,.27,.02,.85) for i in range(10)]
for i in range(4): xx=x0+.9+i*.85; lathe('darkwood',xx,Y+.75,.78,[(.001,0),(.17,0),(.17,.05),(.001,.05)]); [tube('iron',(xx+a*.08,Y+.75+b*.08,.8),(xx+a*.16,Y+.75+b*.16,.12),.012,6) for a in(-1,1) for b in(-1,1)]
for i in range(3): xx=x0+1.05+i*1.15; tube('black',(xx,Y+1.3,3.2),(xx,Y+1.3,1.95),.008,6); ball('bulb',xx,Y+1.3,1.72,.06,'cafe'); lathe('brass',xx,Y+1.3,1.75,[(.2,0),(.12,.13),(.03,.2)]); lamp('POINT',xx,Y+1.25,1.66,38,'ff9a48','cafe',.07)
for j in range(3): box('wood',x0+2.2,Y+3.85,1.35+j*.5,3.2,.25,.04); [lathe(['brass','white','cl0','cl3'][(i+j)%4],x0+.8+i*.24,Y+3.85,1.37+j*.5,[(.001,0),(.06,0),(.06,.18),(.025,.24),(.025,.3),(.001,.3)],10) for i in range(12)]
lamp('AREA',cx-.8,Y+2.4,3.2,60,'ffb878','cafe',.5,3.5); text('FBOS',cx-1.0,Y-.08,2.95,.64,'sgorange','cafe',ext=.03); lamp('AREA',cx-1,Y-.5,3.2,16,'ff8c40','cafe',.4,2,rx=pi/2)
glow('sgsoft','fff0d8',1.05); box('black',x0+5.02,Y-.04,3.2,1.72,.05,.46); text('Coming soon',x0+5.02,Y-.078,3.13,.215,'sgsoft','cafe',ext=.004)
for a in (x0+.3,cx,x1-.3):
    for b in (.3,3.2): box('darkwood',a,Y+b,FH+1.5,.1,.1,2.7)
[box('darkwood',cx,Y+b,FH+2.85,W-.3,.08,.14) for b in(.3,3.2)]; [box('wood',x0+.4+i*.52,Y+1.75,FH+2.97,.06,3.4,.09) for i in range(11)]
for b in (.35,1.7,3.1): bulbs(chain((x0+.3,Y+b,FH+2.75),(cx,Y+b,FH+2.75),.35,9,.006),'cafe',7); bulbs(chain((cx,Y+b,FH+2.75),(x1-.3,Y+b,FH+2.75),.35,9,.006),'cafe',7)
for i in range(6): pot(x0+.5+i*1.0,Y+.05,FH+.86,.72,i%2)
leaves([[x0+.3+R.random()*5.4,Y+.2+R.random()*3,FH+3.0+R.gauss(0,.09)] for _ in range(900)]+[[x1-.35+R.gauss(0,.12),Y+.25+R.gauss(0,.08),FH+3-R.random()**1.6*3.4] for _ in range(420)],.17,GR)
for x,g,c,e,y in ((8.45,'dorm','ffe2bd',110,-.75),(10.75,'dorm','ffe2bd',110,-.75),(13.05,'dorm','ffe2bd',110,-.75),(.62,'pg','ffb066',130,-.9),(2.1,'pg','ffb066',90,-1.5),(5.1,'pg','ffb066',90,-1.5),(6.6,'pg','ffb066',130,-.9)):
    lamp('SPOT',x,y,.25,e*2.2,c,g,.06,rx=pi-.16,spot=1.0); lathe('iron',x,y,.12,[(.001,0),(.07,0),(.07,.09),(.05,.1)],12)
for x in (-6.6,-4,-1.4): lamp('SPOT',x,-.75,3.75,120,'ffd9a6','shop',.05,rx=pi-.2,spot=1.5); box('black',x,-.6,3.7,.12,.3,.08)
for x in (-13.6,-11,-8.7): lamp('SPOT',x,-.8,3.9,60,'ff9a50','cafe',.05,rx=.45,spot=1.8)
# ── street furniture ──
for x in (-7.95,7.05):
    y=-2.65; tube('iron',(x,y,.1),(x,y,4.9),.055,14,r2=.04); lathe('iron',x,y,.15,[(.14,0),(.13,.35),(.07,.45)]); P=[(x,y-1.1*math.sin(t*pi/12)*.8,4.9+.45*math.sin(t*pi/6*.5)) for t in range(7)]; [tube('iron',a,b,.03) for a,b in zip(P,P[1:])]; e=P[-1]; lathe('iron',e[0],e[1],e[2]-.24,[(.27,0),(.2,.13),(.05,.22),(.03,.26)]); ball('bulb',e[0],e[1],e[2]-.26,.09,'street'); lamp('SPOT',e[0],e[1],e[2]-.45,1500,'ffbe78','street',.09,spot=2.5)
y=-2.75; x=.05; tube('concrete',(x,y,0),(x,y,9.6),.13,12,r2=.09); [box('iron',x,y,h,1.7,.09,.09) for h in (9.2,8.5)]; [lathe('white',x+a,y,9.25,[(.04,0),(.055,.05),(.03,.1),(.045,.14),(.001,.16)],10) for a in(-.75,-.35,.35,.75)]; box('shutter',x,y-.22,3.1,.42,.25,.6)
for a in(-.75,-.35,.35,.75): chain((x+a,y,9.4),(-24,y-.3+a*.3,9.7),1.1,30,.011); pass
chain((x,y,8.4),(3.6,-.4,9.0),.3,10,.012); chain((x,y,8.4),(-4,0,6.8),.4,10,.012); chain((x,y,8.2),(-8.6,0,6.4),.6,14,.012); chain((x,y,8.2),(7.5,0,9.2),.5,14,.012)
tree(-15.6,-2.2,6.4,1.9,6500); tree(15.6,-2.3,5.6,1.7,5500); tree(-.95,1.2+5.5,8.5,2,3000)
for x,s,k in ((-14.0,1.3,0),(-8.5,1.2,0),(-7.35,1.0,1),(-.75,1.25,0),(.75,1.3,0),(6.45,1.25,0),(7.65,1.1,1),(14.3,1.3,0),(2.75,.9,0),(4.45,.9,1)): pot(x,-.75 if x not in(2.75,4.45) else -.85,.16,s,k)
def bike(x,y,z,m):
    r=.34
    for dx in(-.53,.53): torus('black',x+dx,y,z+r,r,.022); torus('steel',x+dx,y,z+r,r-.035,.01); [tube('steel',(x+dx,y,z+r),(x+dx+math.cos(a)*.31,y,z+r+math.sin(a)*.31),.0025,4) for a in np.arange(16)*pi/8]
    p={'b':(x-.53,y,z+r),'f':(x+.53,y,z+r),'c':(x-.08,y,z+.3),'s':(x-.22,y,z+.85),'h':(x+.36,y,z+.88)}
    for a,b in('bc','cs','bs','sh','ch','hf'): tube(m,p[a],p[b],.017,10)
    tube('steel',p['s'],(x-.25,y,z+.96),.013); box('darkwood',x-.25,y,z+.98,.26,.14,.05); tube('steel',p['h'],(x+.34,y,z+1.02),.013); tube('black',(x+.28,y-.27,z+1.03),(x+.34,y,z+1.02),.014); tube('black',(x+.28,y+.27,z+1.03),(x+.34,y,z+1.02),.014); torus('steel',x-.08,y-.05,z+.3,.09,.008); box('wood',x+.62,y,z+.86,.3,.36,.22)
bike(1.55,-1.85,.17,'cl0'); bike(-6.7,-2.35,.17,'cl2')
box('wood',9.6,-1.5,.6,1.9,.42,.06); box('wood',9.6,-1.28,.95,1.9,.05,.3,rx=-.15); [box('iron',9.6+s*.75,-1.45,.38,.06,.4,.42) for s in(-1,1)]
for i,(a,b,c) in enumerate(((-9.2,-1.2,0),(-9.75,-1.15,0),(-9.45,-1.2,.34))): box('wood',a,b,.33+c,.5,.4,.3); [box('darkwood',a,b-.21,.24+c+j*.1,.5,.02,.06) for j in range(3)]
box('darkwood',-12.4,-1.3,.65,.75,.05,1.0,rx=-.18); box('black',-12.4,-1.335,.68,.62,.03,.8,rx=-.18); text('Opening soon',-12.4,-1.37,.75,.1,'white','base',ext=.001)
for z in (4.55,7.4):
    ax,ay=7.0,-.62; box('white',ax,ay,z,.82,.34,.58); torus('iron',ax-.12,ay-.18,z,.2,.012); torus('iron',ax-.12,ay-.18,z,.12,.008); [tube('iron',(ax-.12-.2*math.cos(q),ay-.18,z-.2*math.sin(q)),(ax-.12+.2*math.cos(q),ay-.18,z+.2*math.sin(q)),.006,6) for q in np.arange(6)*pi/6]; lathe('black',ax-.12,ay-.172,z,[(.001,0)],3) if 0 else None; [box('steel',ax+.27,ay-.172,z-.2+k_*.07,.2,.01,.02) for k_ in range(6)]; [tube('iron',(ax+q,ay-.1,z-.31),(ax+q,-.05,z-.31),.018,6) for q in(-.3,.3)]
# ── build meshes ──
for (m,k,g),(v,f,_) in A.items():
    me=bpy.data.meshes.new(m+k); me.from_pydata(np.vstack(v).tolist(),[],f); me.materials.append(M[m]); o=bpy.data.objects.new(m+k,me); COL.objects.link(o)
    if m in('bulb','tube','warmtube','screen','win','wincool') or g!='base': o.lightgroup=g
    if k=='smo': me.shade_smooth()
    if k=='bev': b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=2; b.limit_method='ANGLE'
    if m in('win','wincool','screen'): o.lightgroup=g
v=np.array(LEAF[0]).reshape(-1,3); me=bpy.data.meshes.new('leaf'); me.from_pydata(v.tolist(),[],LEAF[1]); ca=me.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.repeat(np.array(LEAF[2]),6,0).ravel().astype(np.float32)); me.materials.append(M['leaf']); COL.objects.link(bpy.data.objects.new('leaf',me)); print('leaves',len(LEAF[0]))
# ── sky ──
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.lightgroup='base'; N,L=w.node_tree.nodes,w.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputWorld'); bg=N.new('ShaderNodeBackground'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=hexc('8a5f63'); e[1].position=.75; e[1].color=hexc('0a1530')
for p,c in ((.09,'6c5a78'),(.22,'3a4a78'),(.42,'1b2c5a')): q=e.new(p); q.color=hexc(c)
no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.56; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.4); cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.46; cr.color_ramp.elements[1].position=.74; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['B'].default_value if 0 else None
ci=[i for i in mx.inputs if i.type=='RGBA']; ci[1].default_value=hexc('7c6f92'); fm=N.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=.5
L.new(tc.outputs['Generated'],sp.inputs[0]); L.new(sp.outputs[2],r.inputs[0]); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],no.inputs['Vector']); L.new(no.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],fm.inputs[0]); L.new(fm.outputs[0],mx.inputs[0]); L.new(r.outputs[0],ci[0]); L.new([q for q in mx.outputs if q.type=='RGBA'][0],bg.inputs[0]); L.new(bg.outputs[0],o.inputs[0]); bg.inputs[1].default_value=1.0
sun=bpy.data.lights.new('moon','SUN'); sun.energy=.6; sun.angle=.03; sun.color=(.55,.7,1); so=bpy.data.objects.new('moon',sun); so.rotation_euler=(math.radians(48),0,math.radians(-34)); so.lightgroup='base'; COL.objects.link(so)
def camera(x,y,z,tx,tz,lens,shx=0,shy=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x=shx; c.shift_y=shy; o=bpy.data.objects.new('c',c); o.location=(x,y,z); o.rotation_euler=(pi/2,0,math.atan2(-(tx-x),-y)); COL.objects.link(o); S.camera=o; return o
