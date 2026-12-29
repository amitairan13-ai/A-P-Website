# The lobby and the four shops. python3 inside.py lobby.exr 1680 1400 40 lobby   (or dorm, pg, shop, cafe)
import os,sys; HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
import sys; exec(open(HERE+'lib2.py').read().replace("GROUPS=['base','dorm','pg','shop','cafe','street']","GROUPS=['base','in']")); exec(open(HERE+'common.py').read()); exec(open(HERE+'props.py').read())
mat('marble','d9d3c7',.10,vary=.10,coat=.4); mat('stone','ddd5c6',.75,bump=.15,scale=16,vary=.08); mat('dnavy','16244f',.42,bump=.05,scale=30,vary=.1); mat('oak','a9774a',.45,bump=.08,scale=5,vary=.25); mat('tealw','1b6a6a',.75,bump=.08,scale=20,vary=.08); mat('mint','cfe0d9',.85,bump=.08,scale=20); mat('clay','c77f5c',.85,bump=.1,scale=20,vary=.06); mat('navyw','25366f',.8,bump=.08,scale=20,vary=.06); mat('rustw','a34a22',.75,bump=.15,scale=20,vary=.12); mat('rug','b9a98f',1,sheen=.5,bump=.4,scale=70); mat('phone','101114',.25,.7)
def tiles(x0,x1,y0,y1,s,m='marble',z=0):
    nx,ny=round((x1-x0)/s),round((y1-y0)/s)
    for i in range(nx):
        for j in range(ny): box(m,x0+(i+.5)*s,y0+(j+.5)*s,z-.05,s-.008,s-.008,.1+R.random()*.0015,k='raw')
view=sys.argv[5]
def cam(D,Wm,cz,z,yb=0,cx=0): look((cx,yb-D,z),(cx,yb,z),36*D/Wm,shx=-.10,shy=(cz-z)/Wm)
if view=='lobby':
    tiles(-10,10,-14,1,1.0); H=8.4
    box('stone',0,3.6,H/2,22,.2,H,k='raw')
    def front(cx,z,col,sign,props,wallm,floor='wood'):
        w,h=3.7,3.35; x0,x1=cx-w/2,cx+w/2; shell(x0+.1,x1-.1,z,h,.1,3.3,wallm,floor)
        for s in(-1,1): box(col,cx+s*(w/2-.1),0,z+h/2,.2,.3,h)
        box(col,cx,-.05,z+h-.3,w,.4,.62); box('brass',cx,-.26,z+h-.62,w-.36,.02,.03)
        [window(x,z+.12,.92,h-.78,0,'iron',1,1,.05) for x in(x0+.2,x1-1.12)]; [box(col,x+.46,0,z+.2,.92,.12,.36) for x in(x0+.2,x1-1.12)]
        sign(cx,z+h-.43); props(cx,z+.06); lamp('AREA',cx,1.3,z+h-.12,105,'ffe0b4','in',1.4,2.8); [lamp('SPOT',cx+q,-.55,z+h-.02,24,'ffdca8','in',.04,rx=.55,spot=1.5) for q in(-1,1)]
    sg=lambda t,m='sgwhite',f='jak',s=.42: (lambda cx,z: text(t,cx,-.27,z,s,m,'in',f,.02))
    def s_pg(cx,z): text('आपका',cx+.18,-.27,z,.42,'sgwarm','in','bal',.02,'RIGHT'); text('PG',cx+.3,-.27,z,.46,'sgwarm','in',ext=.02,align='LEFT')
    def p_dorm(cx,z): [bunk(cx+q,2.1,z,int(3+q*2)) for q in(-1.15,1.15)]; box('tealw',cx,3.2,z+1.2,1.1,.1,1.5); box('screen',cx,3.12,z+1.5,.95,.02,.6,g='in',k='raw')
    def p_pg(cx,z): bed(cx+.55,2.0,z,0); box('darkwood',cx-1.2,2.7,z+1.0,.9,.6,2.0); pot(cx-.5,2.8,z,.9); pend(cx+.5,1.9,z+2.1,z+3.1,14)
    def p_shop(cx,z): [dress(cx+q,.9,z,c) for q,c in((-1.15,0),(1.15,1))]; folded(cx,2.9,z+.1,2.9,5,4); rack(cx-.75,2.1,z,1.5)
    def p_cafe(cx,z): bar(cx,1.9,z,2.7); [stool(cx-.9+i*.6,1.25,z) for i in range(4)]; bottles(cx,3.15,z+1.4,2.8); [pend(cx+q,1.7,z+2.0,z+3.1,12) for q in(-.8,0,.8)]
    U=4.1
    front(-2.05,U,'teal',sg('DormBook','sgteal'),p_dorm,'mint'); front(2.05,U,'brick',s_pg,p_pg,'room'); front(-2.05,0,'navy',sg('Retail Book'),p_shop,'room'); front(2.05,0,'rust',sg('FBOS','sgorange'),p_cafe,'room','tile')
    box('black',2.95,-.32,2.35,.95,.03,.3); text('Coming soon',2.95,-.345,2.3,.13,'sgsoft','in',ext=.002) if 'sgsoft' in M else None
    # upper walkway with glass rail
    box('stone',0,-.95,U-.2,8.7,2.1,.4); box('marble',0,-.95,U+.0,8.7,2.1,.03,k='raw'); box('brass',0,-2.01,U-.2,8.7,.02,.05); put('glass','raw',[[-4.35,-1.95,U],[4.35,-1.95,U],[4.35,-1.95,U+.95],[-4.35,-1.95,U+.95]],[[0,1,2,3]]); tube('brass',(-4.35,-1.95,U+.98),(4.35,-1.95,U+.98),.028)
    [lamp('SPOT',-3.3+i*1.65,-1.0,U-.45,60,'ffdcae','in',.05,spot=1.8) for i in range(5)]; [box('warmtube',-3.3+i*1.65,-1.0,U-.41,.12,.12,.02,g='in') for i in range(5)]
    for x in(-4.2,0,4.2): tube('stone',(x,-1.75,0),(x,-1.75,U-.4),.17,32); lathe('brass',x,-1.75,0,[(.24,0),(.24,.1),(.18,.14)],32)
    # stairs on the right, feature wall on the left
    for i in range(20): z=(i+1)*U/20; y=-8.1+i*.33; box('marble',6.1,y,z-.09,2.5,.36,.05); box('stone',6.1,y+.1,z/2-.06,2.4,.33,z-.1,k='raw')
    for s in(-1,1): P=[(6.1+s*1.27,-8.1+i*.33,(i+1)*U/20) for i in(0,19)]; put('glass','raw',[P[0],P[1],(P[1][0],P[1][1],P[1][2]+.95),(P[0][0],P[0][1],P[0][2]+.95)],[[0,1,2,3]]); tube('brass',(P[0][0],P[0][1],P[0][2]+.98),(P[1][0],P[1][1],P[1][2]+.98),.028)
    box('stone',6.1,-1.0,U-.2,2.7,2.1,.4); box('marble',6.1,-1.0,U+.0,2.7,2.1,.03,k='raw')
    [box('oak',-11.6+i*.22,.95,H/2,.1,.14,H,k='raw') for i in range(33)]; box('dnavy',-8.5,1.2,H/2,9,.1,H,k='raw')
    [box('oak',4.7+i*.22,.3,U+2.2,.1,.14,4.2,k='raw') for i in range(20)]; box('dnavy',6.8,.5,U+2.2,4.6,.1,4.4,k='raw')
    for x,y,s in((-8.6,-.4,2.6),(-5.0,-.5,2.2),(-4.75,-2.6,1.7),(4.75,-2.4,1.6),(-9.2,-4,2.4)): pot(x,y,0,s,0,'cl4')
    box('cl2',-6.9,-.6,.42,2.6,.95,.42); box('cl2',-6.9,-.2,.82,2.6,.25,.6); box('darkwood',-6.9,-2.1,.36,1.3,.7,.06); [box('iron',-6.9+s*.5,-2.1,.18,.05,.6,.33) for s in(-1,1)]; box('rug',-6.9,-1.7,.008,3.6,2.8,.016)
    [leaves([[R.uniform(-4.3,4.3),-2.02+R.gauss(0,.05),U-.1-R.random()**2*.8] for _ in range(900)],.13,GR)]
    # ceiling with skylight strips and hanging lamps
    box('white',0,-6,H+.1,22,20,.2,k='raw'); [box('oak',0,-13+i*1.2,H-.12,22,.14,.24,k='raw') for i in range(12)]
    for x,y,z in((-6.9,-1.8,4.6),(-7.9,-2.2,5.3),(-6,-2.2,5.6)): tube('black',(x,y,z+.2),(x,y,H),.008,6); ball('globe' if 'globe' in M else 'warmtube',x,y,z,.24,'in'); lamp('POINT',x,y,z-.32,70,'ffd3a0','in',.2)
    lamp('AREA',0,-7,H-.3,1000,'fff6ea','in',8,14); lamp('AREA',0,-14,6,350,'dfe9ff','base',6,12,rx=1.2)
    cam(13,17,3.75,2.9)
else:
    X,H,Dp=5.2,3.5,8.0; wm={'dorm':'mint','pg':'clay','shop':'cream','cafe':'rustw'}[view]; ac={'dorm':'tealw','pg':'brick','shop':'navyw','cafe':'brick'}[view]
    fl={'dorm':'oak','pg':'wood','shop':'marble','cafe':'tile'}[view]
    if fl in('marble','tile'): tiles(-6,6,-9,0,.75,fl)
    else: [box(fl,-6+i*.24+.12,-7.6+j*3.8+(i%3)*1.2-1,-.05,.236,3.79,.1,k='raw') for i in range(50) for j in range(4)]
    box(ac,0,.1,H/2,2*X,.2,H,k='raw'); [box(wm,s*(X+.1),-4,H/2,.2,8.4,H,k='raw') for s in(-1,1)]; box('white',0,-4,H+.05,2*X+.4,8.6,.1,k='raw'); box('white',0,-.03,.09,2*X,.05,.18); [box('white',s*(X-.02),-4,.09,.05,8,.18) for s in(-1,1)]
    [box('warmtube',s*(X-.5),-4,H-.02,.06,7,.03,g='in',k='raw') for s in(-1,1)]
    # screen with the real app
    if view!='cafe':
        tw,th=3.3,3.3*800/1280; tz=2.22; box('black',0,-.06,tz,tw+.1,.07,th+.1); imgmat('tv',HERE+'../../website/assets/shots/'+dict(dorm='dormbook-today',pg='apka-pg-beds',shop='retail-billing')[view]+'-1280.webp',1.35); quad(M['tv'],[[-tw/2,-.1,tz-th/2],[tw/2,-.1,tz-th/2],[tw/2,-.1,tz+th/2],[-tw/2,-.1,tz+th/2]],'in'); lamp('AREA',0,-.25,tz,22,'e9f1ff','in',th,tw,rx=pi/2)
        box('oak',0,-.32,.72,3.3,.5,.08); [box('oak',s*1.6,-.32,.36,.06,.46,.72) for s in(-1,1)]
    for x in(-2.7,0,2.7): lamp('AREA',x,-3.2,H-.15,120,'fff1de','in',1.2,1.2); lathe('white',x,-3.2,H-.08,[(.001,0),(.16,0),(.16,.07)],24); box('warmtube',x,-3.2,H-.085,.2,.2,.01,g='in',k='raw')
    for x in(-1.2,1.2): lamp('SPOT',x,-1.4,H-.1,46,'fff0dc','in',.05,rx=.75,spot=1.2)
    if view=='dorm':
        [bunk(s*4.35,y,0,int(y*2+s+9)) for s in(-1,1) for y in(-1.25,-3.7)]; [bunk(s*2.75,-1.25,0,2+s) for s in(-1,1)]
        for s in(-1,1): [box('teal',s*(4.95),-5.6-i*.5,1.0,.45,.48,2.0) for i in range(3)]
        box('rug',0,-3,.01,2.6,3.4,.02); pot(-1.9,-.5,0,1.1,0,'cl4'); pot(1.9,-.5,0,1.1,0,'cl4'); [box('brass',-.9+i*.36,-.36,1.0,.03,.03,.1) for i in range(0)]; [lathe('cl4',-1.2+i*.18,-.35,.76,[(.001,0),(.05,0),(.05,.13),(.001,.13)],16) for i in range(3)]; box('cl2',1.1,-.34,.82,.4,.28,.12)
    if view=='pg':
        for s in(-1,1): bed(s*4.0,-1.35,0,[0,6][s>0]); box('darkwood',s*4.75,-3.3,1.05,.85,1.2,2.1); [ball('brass',s*4.3,-3.3+q,1.1,.03) for q in(-.06,.06)]; box('darkwood',s*2.65,-.55,.3,.6,.5,.6); lathe('brass',s*2.65,-.5,.6,[(.12,0),(.02,.04),(.02,.3)]); lathe('cl4',s*2.65,-.5,.86,[(.2,0),(.13,.26)],28); lamp('POINT',s*2.65,-.5,.98,16,'ffbf7a','in',.06); box('darkwood',s*4.0,-.03,2.1,.9,.04,.65); box(f'cl{3 if s>0 else 1}',s*4.0,-.06,2.1,.8,.02,.55)
        box('rug',0,-2.9,.01,3.4,2.6,.02); [pot(s*2.05,-.45,0,1.2,0) for s in(-1,1)]; box('cl8',0,-3.0,.24,.9,.9,.4); [box(f'cl{c}',-1.2+i*.09,-.34,.93,.07,.24,.32) for i,c in enumerate((0,2,3,1,6,8,2))]
    if view=='shop':
        for s in(-1,1): folded(s*4.0,-.35,.05,2.3,6,3,s+2); rack(s*3.6-.95,-2.3,0,1.9,4+s); dress(s*2.35,-1.0,0,[0,2][s>0]); dress(s*4.6,-4.3,0,[1,7][s>0]); folded(s*4.95,-4.0,.05,.4,5,1,3) if 0 else None
        box('navy',0,-1.9,.5,2.2,.7,1.0); box('oak',0,-1.95,1.03,2.4,.85,.06); box('black',-.85,-1.9,1.17,.32,.04,.2); box('white',.5,-1.95,1.1,.26,.22,.12); [box(f'cl{c}',.95,-1.95,1.09+i*.05,.32,.26,.05) for i,c in enumerate((0,4,2))]
    if view=='cafe':
        bar(0,-1.6,0,5.6); [stool(-2.4+i*.8,-2.35,0) for i in range(7)]; [bottles(s*3.3,-.2,1.5,2.4,3) for s in(-1,1)]; [pend(x_,-1.75,2.15,H,40,c='ffb468') for x_ in(-3.3,-2.2,2.2,3.3)]
        box('darkwood',0,-.06,2.0,3.2,.08,1.5); box('black',0,-.12,2.0,3.0,.03,1.32); text('FBOS',0,-.16,2.06,.52,'sgorange','in',ext=.02); text('Coming soon',0,-.15,1.62,.24,'sgwarm','in',ext=.004)
        lathe('steel',-1.6,-1.6,1.08,[(.001,0),(.26,0),(.26,.42),(.2,.5),(.001,.52)],32); [lathe('cl4',-.9+i*.16,-1.6,1.08,[(.001,0),(.05,0),(.06,.09),(.001,.09)],18) for i in range(5)]; [pot(s*4.7,-.6,0,1.6,0) for s in(-1,1)]
        for s in(-1,1): lathe('oak',s*4.0,-4.2,.0,[(.24,0),(.03,.05),(.03,.7),(.42,.72),(.42,.76),(.001,.76)],40); [stool(s*4.0+q,-4.2,0) for q in(-.7,.7)]
    lamp('AREA',0,-8.5,2.6,110,'fff1df','base',3,8,rx=1.35)
    cam(7.2,8.6,1.35,1.6)
exec(open(HERE+'build2.py').read())
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.lightgroup='base'; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=hexc('cfdcee'); bg.inputs[1].default_value=.35
shot(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
