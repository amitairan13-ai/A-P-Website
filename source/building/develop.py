# python3 develop.py hq-night lobby pg ...   Turns those .exr files into the web pictures. needs: pip install OpenEXR pyoidn opencv-python pillow
import os,sys; HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
ROOT=HERE+'../../website/assets/'
import OpenEXR,pyoidn,numpy as np,cv2,sys
G=['base','dorm','pg','shop','cafe','street']
def load(p):
    f=OpenEXR.File(p); d={}
    for q in f.parts:
        for k,c in q.channels.items(): d[k.replace('ViewLayer.','')]=c.pixels.astype(np.float32)
    return d
def layers(p,q='high'):
    d=load(p); al=np.clip(d['Denoising Albedo'][...,:3],0,1).copy(); n=np.dstack([d[f'Denoising Normal.{a}'] for a in 'XYZ']); al=pyoidn.denoise(al,quality=q); n=np.clip(pyoidn.denoise(np.ascontiguousarray(n*.5+.5),quality=q)*2-1,-1,1)
    return {g:pyoidn.denoise(np.ascontiguousarray(np.maximum(d['Combined_'+g][...,:3],0)),albedo=al,normal=n,hdr=True,clean_aux=True,quality=q) for g in G},al,n,d
def tone(x):  # filmic curve with soft highlights
    x=np.maximum(x,0)*1.0; a,b,c,dd,e=2.51,.03,2.43,.59,.14; x=x*.72; y=np.clip(x*(a*x+b)/(x*(c*x+dd)+e),0,1); return y
def srgb(y): return (np.where(y<.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-8),1/2.4)-.055)*255).clip(0,255).astype(np.uint8)
def mix(L,w,exp=1.0,bloom=.10):
    s=sum(L[g]*w.get(g,1) for g in G)*exp; h=np.minimum(s,12); b=sum(cv2.GaussianBlur(cv2.resize(h,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),k) for k in (2,6,18,45))/4; b=cv2.resize(b,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_LINEAR); return srgb(tone(s*(1-bloom)+b*bloom*1.6))
from PIL import Image
O=ROOT+'building/'; os.makedirs(O,exist_ok=True); TV={'dorm':'dormbook-today','pg':'apka-pg-beds','shop':'retail-billing'}
P={'hq-night':(60,13.2,12.6),'hq-day':(60,13.2,12.6),'lobby':(17,3.75,3.55),**{k:(8.6,1.35,1.75) for k in('dorm','pg','shop','cafe')}}
for a in sys.argv[1:]:
    G=['base','in','street'] if a[:2]=='hq' else ['base','in']; L=layers(f'{a}.exr')[0]
    im=mix(L,{},1.35,.04) if a=='hq-night' else mix(L,{'street':0,'in':.35},1.0,.02) if a=='hq-day' else mix(L,{},1.0,.03)
    if a in TV:  # the sharp app screen, placed on the display
        x0,y0,w_,h_=681,324,654,409; t=np.asarray(Image.open(ROOT+f'shots/{TV[a]}-1280.webp').convert('RGB').resize((w_,h_),Image.LANCZOS)); im[y0:y0+h_,x0:x0+w_]=(t*.95).astype(np.uint8)
    m,c,z=P[a]; m=m*1400/1680; y=max(0,min(300,int((c+m/2-z)/m*1400-550))); print(a,'y',y)
    for n,i in(('l',im[y:y+1100]),('p',im[:,628:1388])): Image.fromarray(i).save(O+f'{a}-{n}.webp',quality=82,method=6); Image.fromarray(i).save(O+f'{a}-{n}.avif',quality=62,speed=4); print(' ',n,os.path.getsize(O+f'{a}-{n}.webp')//1024,'KB')
    if a=='hq-night': Image.fromarray(im[95:977]).resize((1200,630),Image.LANCZOS).save(ROOT+'share.jpg',quality=86,optimize=True)
