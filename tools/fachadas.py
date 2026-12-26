# fachadas.py: monta as fachadas e lojas da cidade a partir de fotos CC0 (Poly Haven) + peças desenhadas com relevo.
# uso: python3 fachadas.py <pasta com ph/> <pasta de saida>.  Cada imagem _c = cor; _r = relevo (x,y da normal) + tipo (0 parede pintável, .5 peça fixa, 1 vidro/interior)
import sys,cv2,numpy as np
S,O=sys.argv[1],sys.argv[2];cv2.setNumThreads(2)
_f={}
def foto(n,m,W,H,ppm,neutro=True,dx=0,dy=0):
  # foto n cobrindo m metros, repetida para preencher WxH
  k=(n,m,ppm)
  if k not in _f:
    a=cv2.imread(f'{S}/ph/{n}__Diffuse.jpg').astype(np.float32)[...,::-1]/255;t=max(8,int(round(m*ppm)));_f[k]=cv2.resize(a,(t,t),interpolation=cv2.INTER_AREA)
  a=_f[k];t=a.shape[0];r=np.tile(np.roll(a,(dy,dx),(0,1)),(H//t+2,W//t+2,1))[:H,:W]
  if neutro:
    g=r.mean(2,keepdims=True);r=.80*(.12*r/r.mean((0,1))+.38*g/g.mean()+.50)
  return r.copy()
def ruido(W,H,cx,cy,rng):
  a=rng.random((cy,cx)).astype(np.float32);a=np.tile(a,(3,3));a=cv2.resize(a,(W*3,H*3),interpolation=cv2.INTER_CUBIC);return a[H:2*H,W:2*W]
class Tela:
  def __init__(s,W,H,ppm,parede,sem=1):
    s.W,s.H,s.p=W,H,ppm;s.c=parede.copy();s.h=np.zeros((H,W),np.float32);s.k=np.zeros((H,W),np.float32);s.r=np.random.default_rng(sem)
  def R(s,x0,y0,x1,y1,cor=None,h=None,k=None,som=False):
    x0,x1=int(round(x0)),int(round(x1));y0,y1=int(round(y0)),int(round(y1));x0,y0=max(0,x0),max(0,y0);x1,y1=min(s.W,x1),min(s.H,y1)
    if x1<=x0 or y1<=y0:return
    q=np.s_[y0:y1,x0:x1]
    if cor is not None:
      if isinstance(cor,np.ndarray) and cor.ndim==3: s.c[q]=cor[:y1-y0,:x1-x0]
      elif som: s.c[q]*=np.float32(cor)
      else: s.c[q]=np.float32(cor)
    if h is not None: s.h[q]=h if not som else s.h[q]+h
    if k is not None: s.k[q]=k
  def grade(s,x0,y0,x1,y1,passo,esp,cor,h,hor=()):
    x=x0
    while x<=x1: s.R(x,y0,x+esp,y1,cor,h,.5);x+=passo
    for y in hor: s.R(x0,y,x1+esp,y+esp,cor,h,.5)
  def quarto(s,w,h,tipo=None):
    r=s.r;w,h=int(w),int(h);Y,X=np.mgrid[0:h,0:w].astype(np.float32);u,v=X/w,Y/h
    base=np.float32([[.92,.78,.56],[.88,.84,.74],[.70,.80,.86],[.95,.70,.45],[.80,.82,.62]][r.integers(5)]);g=(.62-.25*v+.35*np.exp(-((u-r.uniform(.3,.7))**2*7+(v-.12)**2*9)))[...,None];o=base*g
    # móveis e gente ao fundo
    for _ in range(r.integers(1,4)):
      a,b=r.uniform(0,.8),r.uniform(.15,.4);t=r.uniform(.45,.75);o[int(t*h):,int(a*w):int((a+b)*w)]*=np.float32([.42,.34,.28])*r.uniform(.6,1.4)
    if r.random()<.10:
      x,y=int(r.uniform(.2,.8)*w),int(r.uniform(.36,.46)*h);q=max(3,h//17);cv2.circle(o,(x,y),q,(.14,.10,.08),-1,cv2.LINE_AA);cv2.rectangle(o,(x-int(q*1.5),y+q),(x+int(q*1.5),h),(.16,.13,.14),-1)
    if r.random()<.4:
      a=r.uniform(.05,.6);cv2.rectangle(o,(int(a*w),int(.18*h)),(int((a+.22)*w),int(.38*h)),tuple(map(float,r.uniform(.2,.8,3))),-1)
    t=tipo if tipo is not None else r.choice(['cort','cort','pers','rolo','nada','nada','meia'])
    if t in('cort','meia'):
      c=np.float32([[.93,.89,.80],[.72,.62,.50],[.82,.86,.86],[.80,.55,.42],[.60,.66,.58]][r.integers(5)]);f=.78+.22*np.sin(X*2*np.pi/(w/r.uniform(9,15))+np.sin(v*3)*.8);ab=r.uniform(.0,.34) if t=='cort' else r.uniform(.30,.5);m=(np.abs(u-.5)>ab*.9).astype(np.float32)[...,None];o=o*(1-m)+c*f[...,None]*(.86-.18*v[...,None])*m
    if t=='pers':
      a=r.uniform(.35,1);m=(v<a)[...,None];o=np.where(m,np.float32([.86,.84,.78])*(.62+.38*(np.mod(Y,max(3,h/26))/max(3,h/26))[...,None]),o)
    if t=='rolo':
      a=r.uniform(.3,.9);m=(v<a)[...,None];o=np.where(m,np.float32([.84,.80,.70])*(.95-.12*v[...,None]),o)
    return np.clip(o,0,1)
  def janela(s,x0,y0,x1,y1,folhas=2,mold=(.72,.71,.68),fundo=-.16,esp=4,alto=0,tipo=None,peit=True,hm=.0):
    e=esp;s.R(x0-e,y0-e,x1+e,y1+e,mold,hm+.02,.5);x0,x1,y0,y1=map(int,(x0,x1,y0,y1));w=(x1-x0)
    im=s.quarto(w,y1-y0,tipo);s.R(x0,y0,x1,y1,im,fundo-.06,1)
    s.R(x0,y0,x1,y0+3,mold,fundo+.02,.5);s.R(x0,y1-3,x1,y1,mold,fundo+.02,.5)
    for i in range(folhas+1):
      x=x0+w*i/folhas;s.R(x-2 if i else x,y0,x+2 if i<folhas else x,y1,mold,fundo+.03,.5)
    if alto: s.R(x0,y0+(y1-y0)*alto-2,x1,y0+(y1-y0)*alto+2,mold,fundo+.03,.5)
    if peit: s.R(x0-e-4,y1+e-1,x1+e+4,y1+e+6,(.70,.68,.63),hm+.10,.5)
  def ar(s,x,y,w=60,h=42):
    r=s.r;t=r.uniform(.72,.92);s.R(x,y,x+w,y+h,(t,t*.985,t*.93),.42,.5);x,y,w,h=map(int,(x,y,w,h));c=(x+int(w*.36),y+h//2);R=int(h*.40);cv2.circle(s.c,c,R,(.16,.16,.16),-1,cv2.LINE_AA);cv2.circle(s.h,c,R,.36,-1)
    for a in range(4,R,4): cv2.circle(s.c,c,a,(.46,.46,.44),1,cv2.LINE_AA)
    for i in range(5): s.R(x+w*.68,y+6+i*h*.16,x+w*.93,y+8+i*h*.16,(.35,.35,.34),.40,.5)
    s.R(x+3,y+h,x+8,y+h+7,(.25,.25,.25),.2,.5);s.R(x+w-8,y+h,x+w-3,y+h+7,(.25,.25,.25),.2,.5);s.escorre(x+w*.5,y+h+6,9,r.integers(60,150),.35)
  def escorre(s,x,y,w,n,f):
    x,y,n=int(x),int(y),int(n);W=int(w*3)
    for j in range(n):
      yy=(y+j)%s.H;a=f*(1-j/n);xs=(np.arange(x-W,x+W))%s.W;g=np.exp(-((np.arange(-W,W)+2*np.sin(j*.05))/w)**2)*a;m=(s.k[yy,xs]<.9);s.c[yy,xs]*=(1-g*m)[:,None]
  def fim(s,nome,escR=1,forca=1.0,suja=.25,ch=95):
    W,H=s.W,s.H;r=s.r;p=s.p
    # manchas de chuva compridas
    m=ruido(W,H,max(4,W//9),max(2,H//256),r);m=np.clip((m-.45)*1.5,0,1)*ruido(W,H,max(4,W//150),2,r);m2=ruido(W,H,W//120+2,H//120+2,r);par=(s.k<.9)
    s.c*=(1-suja*m*(.35+.9*m2)*par)[...,None]*np.where(par,.90+.2*m2,1)[...,None]
    h=s.h
    # oclusão em três tamanhos e sombra do sol alto, só pelo relevo
    ao=np.ones((H,W),np.float32)
    for R,f in((3,.9),(10,.9),(30,.75)):
      b=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),R)[H:2*H,W:2*W] if False else cv2.GaussianBlur(cv2.copyMakeBorder(h,R*3,R*3,R*3,R*3,cv2.BORDER_WRAP),(0,0),R)[R*3:-R*3,R*3:-R*3]
      ao*=1/(1+np.clip(b-h,0,1)*f*p/R*.55)
    som=np.zeros((H,W),np.float32)
    for t in range(2,ch,3):
      d=np.roll(h,(t,int(t*.35)),(0,1))-h-t/p*.62;som=np.maximum(som,np.clip(d*14,0,1))
    som=cv2.GaussianBlur(som,(0,0),1.6);s.c*=((.35+.65*ao)*(1-.48*som))[...,None]
    hh=cv2.GaussianBlur(h,(0,0),.7);gx=(np.roll(hh,-1,1)-np.roll(hh,1,1))*.5*p;gy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*.5*p
    g=s.c.mean(2);g=np.where(par,g,0);gx+=(np.roll(g,-1,1)-np.roll(g,1,1))*.55;gy+=(np.roll(g,-1,0)-np.roll(g,1,0))*.55
    nx,ny=-gx*.30*forca,gy*.30*forca;n=np.sqrt(nx*nx+ny*ny+1);B=np.dstack([nx/n*.5+.5,ny/n*.5+.5,s.k])
    A=np.clip(s.c,0,1);cv2.imwrite(f'{O}/{nome}_c.png',(A[...,::-1]*255+.5).astype(np.uint8));B=cv2.resize(B,(W//2,H//2),interpolation=cv2.INTER_AREA) if escR==2 else B;cv2.imwrite(f'{O}/{nome}_r.png',(np.clip(B,0,1)[...,::-1]*255+.5).astype(np.uint8))
