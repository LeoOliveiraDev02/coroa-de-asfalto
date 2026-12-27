# estrada.py: textura da estrada de rali na neve (16 m de largura por 32 m de comprimento, repete no comprimento).
# Junta marcas de pneu fotografadas (snow_05), neve solta (snow_03) e neve lisa (snow_02), todas CC0 do Poly Haven.
# uso: estrada.py <tx-fonte/hd/ph> <saida>   → rali_pista_d.png (cor + altura) e rali_pista_n.png (relevo xy + aspereza)
import sys,cv2,numpy as np
P,O=sys.argv[1:3];W,H,PX=2048,4096,128;R=np.random.default_rng(56);f32=np.float32
def alt(n,m): # altura em metros relativos, ladrilhada para m metros por repetição
  a=cv2.imread(f'{P}/{n}_h.jpg',0).astype(f32);s=int(m*PX);a=cv2.resize(a,(s,s),interpolation=cv2.INTER_AREA);a=(a-a.mean())/(a.std()+1e-6);return a
def lad(a): r=np.tile(a,(-(-H//a.shape[0]),-(-W//a.shape[1])));return r[:H,:W]
yy=np.arange(H,dtype=f32)/PX;xx=(np.arange(W,dtype=f32)+.5)/PX-8.;tau=2*np.pi/32
def ruido(cx,cy,s): # ruído macio que repete nos dois sentidos
  r=np.random.default_rng(s).random((cy,cx)).astype(f32);r=np.pad(r,3,mode='wrap');e=H//cy;q=cv2.resize(r,((cx+6)*W//cx,(cy+6)*e),interpolation=cv2.INTER_CUBIC);a=3*e;b=3*W//cx;return q[a:a+H,b:b+W]
fina=lad(alt('snow_02',4.));solta=lad(alt('snow_03',2.))
base=.030*(ruido(5,10,1)-.5)+.018*(ruido(13,26,2)-.5)
h=base+.0030*fina*(.25+.9*ruido(11,22,3))
trilha=np.zeros((H,W),f32);prof=np.zeros((H,W),f32)
# banda do pneu: tira da foto, com 0.73 m de largura na origem, reduzida para 0.27 m
f=cv2.imread(f'{P}/snow_05_h.jpg',0).astype(f32);n=f.shape[0];t=f[:,int(n*.005):int(n*.245)];t=t-cv2.GaussianBlur(t,(0,0),n*.05);t/=t.std()+1e-6;TL,TW=PX,64;t=cv2.resize(t,(TW,TL),interpolation=cv2.INTER_AREA)
Y,X=np.mgrid[0:H,0:W].astype(f32)
def passa(c0,amp,k,fase,larg,fundo,forca,vira=1): # um carro que passou: duas rodas
  global h
  cen=c0+sum(a*np.sin(tau*kk*yy+p) for a,kk,p in zip(amp,k,fase))
  for lado in(-.78,.78):
    d=X/PX+.5/PX-8.-(cen+lado)[:,None];u=d/larg+.5;den=1/(1+np.exp(np.clip((np.abs(d)-larg*.5)/.012,-60,60)));borda=np.exp(-((np.abs(d)-larg*.5-.05)/.045)**2)
    b=cv2.remap(np.vstack([t,t[:1]]),np.clip(u*(TW-1),0,TW-1).astype(f32),((Y*vira)%TL).astype(f32),cv2.INTER_LINEAR)
    m=forca*(.55+.45*ruido(3,8,int(abs(c0*97+lado*31))+7));alvo=h-fundo*m+.0075*b*m
    h=h*(1-den*m)+(np.minimum(h,h.mean(1,keepdims=True))*.6+h*.4-fundo*m+.0075*b*m)*den*m;h+=borda*fundo*.55*m
    trilha[:]=np.maximum(trilha,den*m);prof[:]=np.maximum(prof,den*m*fundo)
F=lambda:R.random(3)*6.28
for c,am,fu,fo in((-.15,(.35,.18,.07),.045,.95),(.25,(.28,.15,.05),.05,1.),(1.5,(.5,.2,.1),.028,.8),(-1.7,(.45,.25,.08),.028,.8),(.0,(.9,.3,.1),.03,.75),(2.6,(.6,.3,.1),.016,.6),(-2.8,(.7,.25,.12),.016,.6),(.05,(.22,.12,.05),.035,.95)):
  passa(c,am,(1,2,5),F(),.25+.05*R.random(),fu,fo,1 if R.random()<.5 else -1)
# neve solta acumulada entre os sulcos e nas beiradas
ent=np.clip(1-cv2.GaussianBlur(trilha,(0,0),14)*1.7,0,1);beir=1/(1+np.exp(-(np.abs(xx)-4.6)/.35))[None,:];mas=np.clip(ent*(.35+.8*ruido(9,18,5))+beir*.9,0,1)
h+=mas*np.clip(solta+.2,-.6,2.2)*.010+beir*.06*(ruido(16,32,8)-.2)
# neve mais funda perto das beiradas: a estrada é uma calha rasa
h+=.05*np.clip((np.abs(xx)-3.2)/4,0,1)[None,:]**2
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*PX/2;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*PX/2;gx[:,0]=gx[:,-1]=0;k=1/np.sqrt(gx*gx+gy*gy+1);nx,ny=-gx*k,-gy*k # y da imagem = sentido da pista
s1=cv2.GaussianBlur(h,(0,0),6)-h;s2=cv2.GaussianBlur(h,(0,0),26)-h;cav=np.clip(s1*22+s2*9,-1,1) # positivo no fundo
gelo=np.clip(cv2.GaussianBlur(trilha*np.clip(prof/.045,0,1),(0,0),5)*(.35+.9*ruido(7,14,11)),0,1)
suj=np.clip(gelo*1.5-.62,0,1)*np.clip(.2+1.2*ruido(24,64,12),0,1)
c=np.array([236,240,245],f32)*np.ones((H,W,1),f32);c*=(1-.16*np.clip(cav,0,1)+.03*np.clip(-cav,0,1))[...,None]
c=c*(1-gelo[...,None]*.42)+np.array([150,176,198],f32)*gelo[...,None]*.42;c=c*(1-suj[...,None]*.55)+np.array([112,98,84],f32)*suj[...,None]*.55
c*=(1+.012*fina+.018*np.clip(solta,-2,2)*mas)[...,None];lo,hi=np.percentile(h[::8,::8],[.5,99.5]);a=np.clip((h-lo)/(hi-lo),0,1)*150+105
rug=np.clip(.80-.50*gelo+.05*fina-.05*suj,.12,.98)
cv2.imwrite(f'{O}/rali_pista_d.png',np.dstack([c[...,::-1],a]).clip(0,255).astype(np.uint8));cv2.imwrite(f'{O}/rali_pista_n.png',np.dstack([rug*255,(ny*.5+.5)*255,(nx*.5+.5)*255]).clip(0,255).astype(np.uint8))
# prévia iluminada de lado
L=np.array([.75,.35,.45]);L/=np.linalg.norm(L);z=k;s=np.clip(nx*L[0]+ny*L[1]+z*L[2],0,None);v=c/255*(np.array([1.3,1.15,1.])*1.5*s[...,None]+np.array([.18,.24,.36]));cv2.imwrite('/tmp/estrada.jpg',cv2.resize((np.clip(v,0,1)**(1/1.4)*255).astype(np.uint8)[...,::-1][:2048],(1200,1200),interpolation=cv2.INTER_AREA));print('altura',lo,hi)
