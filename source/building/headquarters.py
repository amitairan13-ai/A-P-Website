# The headquarters. python3 headquarters.py hq-night.exr 1680 1400 40 night   (or day)   needs: pip install bpy
import os,sys; HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
import sys; exec(open(HERE+'lib2.py').read().replace("GROUPS=['base','dorm','pg','shop','cafe','street']","GROUPS=['base','in','street']")); exec(open(HERE+'common.py').read()); exec(open(HERE+'props.py').read()); exec(open(HERE+'tmats.py').read())
mat('marble','d9d3c7',.10,vary=.10,coat=.4); mat('dnavy','16244f',.42,bump=.05,scale=30,vary=.1); mat('oak2','a9774a',.45,vary=.25)
day=len(sys.argv)>5 and sys.argv[5]=='day'
W=25.0; hw=W/2; G0=6.0; FH=3.9; NF=5; D=13; y0=0; TOP=G0+FH*NF
FL=[(0,G0,hw-1.6,1.8)]+[(G0+FH*k,FH,hw,0) for k in range(NF)]
for k,(z,h,a,yf) in enumerate(FL):
    T=z+h-.4; o=.75 if k else 0
    box('slab',0,D/2,z+h-.2,W+1.5,D+1.5,.4) if k else box('slab',0,D/2,h-.25,W+1.5,D+1.5,.5)
    box('ceil',0,D/2+yf/2,z+h-.43,2*a-.2,D-yf-.2,.05,k='raw'); box('marble' if k==0 else 'carpet',0,D/2,z+.04,2*a-.1,D-.1,.08,k='raw')
    n=round(2*a/1.56); st=2*a/n
    skip=(lambda x: k==0 and abs(x)<2.9)
    for i in range(n):
        p,q=-a+i*st,-a+(i+1)*st
        if k==0 and abs((p+q)/2)<3.0: continue
        put('glass','raw',[[p,yf,z],[q,yf,z],[q,yf,T],[p,yf,T]],[[0,1,2,3]])
    for i in range(n+1):
        x=-a+i*st
        if skip(x): continue
        box('frame',x,yf,(z+T)/2,.06,.18,T-z,k='raw')
    k and box('frame',0,yf,z+.95,2*a,.06,.05,k='raw'); box('frame',0,yf,z+.1,2*a,.14,.16,k='raw') if k else None
    for s in(-1,1): put('glass','raw',[[s*a,yf,z],[s*a,D,z],[s*a,D,T],[s*a,yf,T]],[[0,1,2,3]]); [box('frame',s*a,yf+i*1.6,(z+T)/2,.16,.06,T-z,k='raw') for i in range(8)]
    if k in(1,2): [box('bronze',-hw+W*i/50,-.5,z+h/2-.2,.06,.4,h-.4,k='raw') for i in range(51)]
    if k:
        box('oak2',0,8.2,(z+T)/2,W*.5,.3,T-z,k='raw'); box('room',0,10.5,(z+T)/2,W,.2,T-z,k='raw'); [tube('slab',(x,2.4,z),(x,2.4,T),.25,20) for x in(-9.4,-4.7,0,4.7,9.4)]
        for y in(1.5,3.6,5.7): [box('strip',x,y,T-.05,1.8,.08,.03,g='in',k='raw') for x in np.linspace(-hw+1.6,hw-1.6,8)]
        for i in range(4): lamp('AREA',-hw+W*(i+.5)/4,3.6,T-.12,760,['ffe3bd','ffe8cc'][(i+k)%2],'in',4,5.4)
        for i,x in enumerate(np.arange(-hw+1.5,hw-1,2.55)):
            if (i*2+k)%5==0: pot(x,1.1,z+.08,1.9); continue
            box('desk',x,2.0,z+.78,1.8,.8,.05); [box('frame',x+q*.8,2.0,z+.4,.05,.6,.74,k='raw') for q in(-1,1)]; [box('black',x+q*.42,2.1,z+1.1,.6,.04,.36) for q in(-1,1)]; [box('chair',x+q*.42,1.25,z+.72,.46,.09,.6) for q in(-1,1)]
# crown and roof garden
box('slab',0,D/2,TOP+.45,W+1.5,D+1.5,.9); put('glass','raw',[[-hw,-.5,TOP+.9],[hw,-.5,TOP+.9],[hw,-.5,TOP+1.9],[-hw,-.5,TOP+1.9]],[[0,1,2,3]]); box('oak2',0,8,TOP+1.9,14,5,2,k='raw'); box('slab',0,7.6,TOP+3.0,16,7,.3)
P=[[R.uniform(-hw+.4,hw-.4),R.uniform(.6,1.8),TOP+.9+R.random()*.5] for _ in range(2600)]; leaves(P,.24,['3c5a2e','4d6b38','2f4a26'])
text('A&P Infotech Solutions',0,-1.0,TOP+1.12,1.85,'sgwarm','in',ext=.08); box('iron',0,-.95,TOP+1.02,21,.08,.08); [tube('iron',(x,-.95,TOP+.8),(x,-.95,TOP+1.1),.04) for x in np.linspace(-10,10,9)]
# entrance: portal, canopy with the name, tall doors
box('dnavy',0,.2,5.15,9.6,3.8,.5); box('brass',0,-1.72,5.15,9.62,.04,.52); [box('dnavy',s*4.55,.2,2.5,.5,3.6,5.0) for s in(-1,1)];
for i in range(6): lamp('SPOT',-3.4+i*1.36,-.6,4.85,170,'ffdcae','in',.06,spot=1.7); box('warmtube',-3.4+i*1.36,-.6,4.89,.16,.16,.02,g='in')
window(-2.9,3.5,5.8,1.4,1.8,'frame',4,1,.08); [window(x,.1,1.45,3.4,1.8,'frame',1,1,.08) for x in(-2.9,1.45)]
for s in(-1,1): a=s*1.45; put('glass','raw',[[a,1.8,.1],[a-s*.35,3.1,.1],[a-s*.35,3.1,3.4],[a,1.8,3.4]],[[0,1,2,3]]); [tube('frame',p,q,.04,8) for p,q in(((a,1.8,.1),(a-s*.35,3.1,.1)),((a,1.8,3.4),(a-s*.35,3.1,3.4)),((a-s*.35,3.1,.1),(a-s*.35,3.1,3.4)))]; tube('brass',(a-s*.28,2.9,.8),(a-s*.28,2.9,2.4),.035)
# lobby inside
box('oak2',0,10.8,2.8,22,.2,5.4,k='raw'); [box('oak',-10.6+i*.3,10.6,2.8,.13,.16,5.4,k='raw') for i in range(72)]; box('dnavy',0,10.4,2.7,6.4,.16,4.2); text('A&P',0,10.28,2.55,1.5,'sgwarm','in'); box('marble',0,8.6,.75,5,1.0,1.35)
[pot(x,3.2,.08,2.7) for x in(-9.6,-5.2,5.2,9.6)]; [(box('cl2',x,5.2,.45,2.6,1.0,.45),box('cl2',x,5.65,.9,2.6,.25,.6),box('darkwood',x,3.8,.36,1.2,.7,.07)) for x in(-7.4,7.4)]; [tube('slab',(x,4.6,0),(x,4.6,5.5),.3,24) for x in(-9.8,-4,4,9.8)]
for x in(-8,-2.7,2.7,8): lamp('AREA',x,6,G0-.55,900,'ffe0b6','in',6,4.6)
for x,z in((-7.6,3.9),(-6.8,4.4),(7.6,3.9),(6.8,4.4),(-1.2,4.3),(1.2,4.3)): tube('black',(x,4.4,z),(x,4.4,5.5),.012,6); ball('warmtube',x,4.4,z,.26,'in')
# grounds: walkway across the pool
box('stonepave',0,-60,-.35,240,140,.2,k='raw'); box('lawn',0,300,-.37,1600,560,.2,k='raw')
for i in range(-20,20): [box('stonepave',i*1.5+.75,-.4-j*1.5,-.04,1.485,1.485,.1) for j in range(3)]
for j in range(36): [box('marble' if 0 else 'slab',-1.75+i*1.17+.0,-5.0-j*1.2,.0,1.15,1.18,.14) for i in range(4)]
for s in(-1,1):
    x0,x1=sorted((s*2.75,s*30)); put('water','raw',[[x0,-48,-.06],[x1,-48,-.06],[x1,-4.6,-.06],[x0,-4.6,-.06]],[[0,1,2,3]]); box('slab',(x0+x1)/2,-4.5,-.0,x1-x0,.4,.16); box('slab',s*2.65,-26,.0,.22,43,.18)
    for j in range(8): y=-6.2-j*3.3; box('frame',s*2.65,y,.45,.12,.12,.8); box('spot',s*2.65,y,.86,.13,.13,.06,g='street',k='raw'); lamp('POINT',s*2.65,y,1.02,60,'ffd6a0','street',.07)
    P=[[s*R.uniform(8,20),R.uniform(-3.6,-2.4),.05+R.random()*1.0] for _ in range(3600)]; leaves(P,.22,['3c5a2e','2f4a26','4d6b38'])
    for x,y,h_,r_,n in((s*17,-1.5,9.5,2.9,8500),(s*23.5,1,10.5,3.2,7000)): tree(x,y,h_,r_,n); lamp('SPOT',x+.8,y-1.6,.3,600,'ffdcae','street',.1,rx=pi-.3,spot=1.3)
    lathe('cl4',s*5.6,-1.6,0,[(.001,0),(.6,0),(.75,1.0),(.68,1.0),(.6,.85),(.001,.85)],40); leaves([[s*5.6+R.gauss(0,.33),-1.6+R.gauss(0,.33),1.5+R.gauss(0,.38)] for _ in range(700)],.2,['3f6b2a','567f2f','2f5526'])
P=[]
for i in range(260):
    x=-170+i*1.32+R.uniform(-1,1); y=R.uniform(48,66); h=R.uniform(2.6,6); P+=[[x+R.gauss(0,1.2),y+R.gauss(0,1),max(.1,h*.6+R.gauss(0,h*.28))] for _ in range(60)]
leaves(P,.8,['26361f','1f2d1b','2e4025'])
exec(open(HERE+'build2.py').read()); exec(open(HERE+'sky3.py').read())
if day:
    exec(open(HERE+'day.py').read())
Dc=46; Wm=60; look((0,-Dc,4.2),(0,0,4.2),36*Dc/Wm,shx=-.10,shy=(13.2-4.2)/Wm)
shot(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
