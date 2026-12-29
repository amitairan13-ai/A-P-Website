import bpy, math, numpy as np, random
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
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.font=bpy.data.fonts.load(HERE+font+'.ttf',check_existing=True); c.size=size; c.extrude=ext; c.align_x=align; c.materials.append(M[m]); o=bpy.data.objects.new(s,c); o.location=(x,y,z); o.rotation_euler=(pi/2,0,0); COL.objects.link(o); o.lightgroup=g; return o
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
