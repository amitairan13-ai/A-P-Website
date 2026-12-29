def bunk(x,y,z,c=0,rz=0,m='teal'):  # two-tier bed, long side along y
    for px in(-.45,.45):
        for py in(-1,1): tube(m,(x+px,y+py,z),(x+px,y+py,z+1.95),.03,10)
    for k,bz in enumerate((.42,1.36)):
        box('steel',x,y,z+bz,.92,2.0,.05); box('white',x,y,z+bz+.1,.86,1.94,.16); box(f'cl{(c+k*3)%10}',x,y-.25,z+bz+.2,.9,1.4,.07); box('white',x,y+.74,z+bz+.24,.6,.34,.12); box('cl4',x,y-.42,z+bz+.245,.9,.22,.03)
        for px in(-.45,.45): tube(m,(x+px,y-1,z+bz+.3),(x+px,y+1,z+bz+.3),.018,8) if k else None
    for i in range(5): tube(m,(x-.2,y-1.02,z+.3+i*.3),(x+.2,y-1.02,z+.3+i*.3),.016,8)
    [tube(m,(x+q,y-1.02,z),(x+q,y-1.02,z+1.75),.02,8) for q in(-.2,.2)]
def bed(x,y,z,c=6):
    box('darkwood',x,y,z+.2,1.5,2.05,.3); box('white',x,y,z+.43,1.45,2.0,.2); box(f'cl{c}',x,y-.3,z+.55,1.52,1.45,.08); [box('white',x+q,y+.72,z+.6,.6,.38,.15) for q in(-.36,.36)]; box('darkwood',x,y+1.05,z+.6,1.6,.08,.9); box('cl1',x,y-.75,z+.6,1.54,.4,.04)
def dress(x,y,z,c):
    lathe('white',x,y,z,[(.18,0),(.18,.03),(.02,.05),(.02,.65)]); lathe(f'cl{c}',x,y,z+.55,[(.34,-.3),(.28,.05),(.18,.36),(.14,.5)],60,fold=.12); lathe(f'cl{c}',x,y,z+1.0,[(.14,.03),(.17,.2),(.19,.32),(.2,.42),(.13,.5),(.06,.54)],32); lathe('wood',x,y,z+1.53,[(.055,0),(.05,.1),(.001,.13)])
def rack(x,y,z,w=1.8,off=0,n=16,rz=1.15):
    tube('brass',(x,y,z+1.6),(x+w,y,z+1.6),.02); [tube('brass',(x+q,y,z),(x+q,y,z+1.6),.02) for q in(0,w)]
    for i in range(n): cloth(f'cl{(i//2*3+off)%10}',x+.1+i*(w-.2)/(n-1),y,z+1.54,.5,.95+.1*(i%3),.02,1.5,rz=rz)
def folded(x,y,z,w,rows,cols,off=0,d=.42):
    box('wood',x,y+d/2,z+rows*.225,w+.08,.04,rows*.45+.05)
    for j in range(rows+1): box('wood',x,y,z+j*.45,w+.08,d,.035)
    for i in range(cols+1): box('wood',x-w/2+i*w/cols,y,z+rows*.225,.035,d,rows*.45)
    for i in range(cols):
        for j in range(rows): [box(f'cl{(i*2+j*3+q+off)%10}',x-w/2+(i+.5)*w/cols,y-.03,z+j*.45+.05+q*.075,w/cols*.74,.32,.068) for q in range(4)]
def stool(x,y,z):
    lathe('darkwood',x,y,z+.7,[(.001,0),(.18,0),(.19,.03),(.18,.06),(.001,.06)]); [tube('iron',(x+a*.09,y+b*.09,z+.7),(x+a*.18,y+b*.18,z),.013,8) for a in(-1,1) for b in(-1,1)]; torus('iron',x,y,z+.28,.16,.01) if 0 else None
def bar(x,y,z,w):
    box('wood',x,y,z+.5,w,.6,1.0); box('darkwood',x,y-.06,z+1.05,w+.2,.78,.07); [box('cl8',x-w/2+.15+i*.3,y-.32,z+.5,.26,.03,.88) for i in range(int(w/.3))]
def bottles(x,y,z,w,rows=3):
    for j in range(rows): box('wood',x,y,z+j*.5,w,.26,.04); [lathe(['brass','cl4','cl0','cl3','clear2'][(i*2+j)%5],x-w/2+.14+i*.23,y,z+.02+j*.5,[(.001,0),(.06,0),(.06,.18),(.025,.24),(.025,.3),(.001,.3)],14) for i in range(int(w/.23))]
def pend(x,y,z,top,e,g='in',c='ffb468'):
    tube('black',(x,y,top),(x,y,z+.2),.008,6); ball('bulb',x,y,z-.02,.055,g); lathe('brass',x,y,z,[(.2,0),(.12,.13),(.03,.2)]); lamp('POINT',x,y-.03,z-.1,e,c,g,.06)
glow('sgsoft','fff0d8',1.05); mat('clear2','3f6b52',.08,coat=1)
