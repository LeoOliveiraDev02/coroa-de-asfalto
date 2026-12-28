# hdr.py nome saida: tira o sol do céu, grava luz (4096) e fundo (8192) em webp com raiz quadrada, e os números do sol e do chão
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,sys,json,math,numpy as np
n,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); a=cv2.imread(f'hdri/{n}_4k.hdr',-1)[:,:,::-1].astype('f4'); H,W=a.shape[:2]; L=a@np.array([.2126,.7152,.0722],'f4')
th=(np.arange(H)+.5)/H*math.pi; ph=(np.arange(W)+.5)/W*2*math.pi; dw=(math.pi/H)*(2*math.pi/W)*np.sin(th)[:,None]
b=cv2.GaussianBlur(L,(0,0),3); b[H//2:]=0; y,x=np.unravel_index(b.argmax(),b.shape); med=np.median(L[:H//2]); 
# direção no espaço do three (equirect: u=atan2(z,x)/2pi+.5, v)
def dire(x,y): u=(x+.5)/W; t=(y+.5)/H*math.pi; p=(u-.5)*2*math.pi; return np.array([math.cos(p)*math.sin(t),math.cos(t),math.sin(p)*math.sin(t)])
d=dire(x,y); P=np.stack([np.cos((ph-math.pi))[None,:]*np.sin(th)[:,None],np.repeat(np.cos(th)[:,None],W,1),np.sin(ph-math.pi)[None,:]*np.sin(th)[:,None]],-1).astype('f4'); ang=np.degrees(np.arccos(np.clip(P@d.astype('f4'),-1,1)))
sol=None; pico=float(L[y,x]); print(n,'pico',pico,'mediana',med,'elev',math.degrees(math.asin(d[1])))
if pico>200:
    r=2.2; an=(ang>r)&(ang<r+1.5); v=a[an].mean(0); m=ang<=r; E=((np.maximum(a-v,0))*m[...,None]*dw[...,None]).sum((0,1)); a=np.where(m[...,None],np.minimum(a,v),a); sol=dict(dir=d.tolist(),E=E.tolist()); print('sol',E,'viz',v)
cima=np.clip(P[...,1],0,1); Es=(a*(cima*dw)[...,None]).sum((0,1)); bx=np.clip(-P[...,1],0,1); Eb=(a*(bx*dw)[...,None]).sum((0,1))
# cor média do chão perto do veículo (abaixo de -35 graus)
g=(P[...,1]<-.55); ch=(a*dw[...,None])[g].sum(0)/dw.repeat(W,1)[g].sum(); print('ceu',Es,'chao E',Eb,'cor chao',ch)
def grava(im,arq,w,q,mx):
    if im.shape[1]!=w: im=cv2.resize(im,(w,w//2),interpolation=cv2.INTER_AREA)
    c=np.sqrt(np.clip(im/mx,0,1)); r=np.random.default_rng(1).random(c.shape,dtype='f4')-.5; cv2.imwrite(arq,np.clip(c*255+r*.9+.5,0,255).astype('u1')[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
mx=float(max(4,min(64,np.percentile(a,99.99)))); grava(a,f'{out}/luz.webp',4096,95,mx)
f=cv2.imread(f'hdri/{n}_8k.hdr',-1)[:,:,::-1].astype('f4'); mf=float(np.percentile(L,99))*1.6; grava(f,f'{out}/fundo.webp',8192,92,mf)
json.dump(dict(max=mx,maxF=mf,sol=sol,ceu=Es.tolist(),chao=ch.tolist()),open(f'{out}/dados.json','w')); print(open(f'{out}/dados.json').read())
t=np.clip(a/np.percentile(L,90)*.8,0,1)**(1/2.2); t=cv2.resize(t,(1600,800)); cv2.circle(t,(int(x*1600/W),int(y*800/H)),8,(1,0,0),2); cv2.imwrite(f'/tmp/pv_{n}.jpg',(t[:,:,::-1]*255).astype('u1'))
