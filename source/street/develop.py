# python3 develop.py wide-night pg-day ...   Reads those .exr files here, removes grain, mixes the lamps and writes the web pictures.
# needs: pip install OpenEXR pyoidn opencv-python pillow
import os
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
DAY={'street':0,'dorm':.35,'pg':.3,'shop':.55,'cafe':.3}
def day(L): return mix(L,DAY,1.0,.02)
def night(L): return mix(L,{},1.45,.045)
def dark(L): return mix(L,{'dorm':0,'pg':0,'shop':0,'cafe':0,'street':.35},1.45,.045)
from PIL import Image
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','website','assets'); O=ROOT+'/street/'; os.makedirs(O,exist_ok=True)
P={'dorm':(26.67,6.2,6.3),'pg':(20.7,5.0,4.65),'shop':(14,3.4,2.75),'cafe':(14,3.4,2.75)}  # metres tall, centre height, centre of the wide crop
def save(im,name,size):
    i=Image.fromarray(im).resize(size,Image.LANCZOS); i.save(O+name+'.avif',quality=62,speed=4); i.save(O+name+'.webp',quality=80,method=6); print(name,size,os.path.getsize(O+name+'.avif')//1024,os.path.getsize(O+name+'.webp')//1024,'KB')
for a in sys.argv[1:]:
    v,t=a.split('-'); L,*_=layers(f'{a}.exr'); outs=[('day',day)] if t=='day' else [('night',night)]+([('dark',dark)] if v=='wide' else [])
    for n,f in outs:
        im=f(L); H,W=im.shape[:2]
        if v=='wide':
            save(im[70:1570],f'{v}-{n}-l',(1920,1200)); x=int(W*.27); save(im[:,x-450:x+450],f'{v}-{n}-p',(900,1600))
            if n=='night': Image.fromarray(im[200:1460]).resize((1200,630),Image.LANCZOS).save(ROOT+'/share.jpg',quality=86,optimize=True)
        else:
            m,c,z=P[v]; y=int((c+m/2-z)/m*H-550); y=max(0,min(H-1100,y)); save(im[y:y+1100],f'{v}-{n}-l',(1680,1100)); x=int(W*.6); save(im[:,x-380:x+380],f'{v}-{n}-p',(760,1400))
