# calcada.py: calçada de pedra em mosaico (desenho próprio) e concreto, a partir de fotos CC0
import sys,cv2,numpy as np
S,O=sys.argv[1],sys.argv[2];r=np.random.default_rng(4);N=1024;n=20;p=N//n
def foto(a,t): return cv2.resize(cv2.imread(f'{S}/ph/{a}__Diffuse.jpg').astype(np.float32)/255,(t,t),interpolation=cv2.INTER_AREA)
W=n*52;c=np.zeros((W,W,3),np.float32);h=np.zeros((W,W),np.float32);g=np.tile(foto('concrete_wall_006',W//2),(2,2,1))[:W,:W];g=g.mean(2,keepdims=True)/g.mean()
for i in range(n):
  for j in range(n):
    a,b=i%10,j%10;x,y=i*52,j*52
    # degraus em ziguezague: faixa escura que sobe e desce a cada cinco pedras
    s=a if a<5 else 9-a;d=(b-s)%10;k=2 if d in(0,1,2) else 0
    if d==3 and a<5 or d==9 and a>=5: k=1
    claro=np.float32([.60,.63,.65])*r.uniform(.88,1.06);esc=np.float32([.16,.165,.17])*r.uniform(.8,1.3);t=np.empty((52,52,3),np.float32);t[:]=claro if k==0 else esc
    if k==1: Y,X=np.mgrid[0:52,0:52];m=(X>Y) if a<5 else (X+Y<51);t[m]=claro
    c[y:y+52,x:x+52]=t;q=r.uniform(-.004,.006);h[y+2:y+50,x+2:x+50]=.02+q;c[y:y+2,x:x+52]*=.45;c[y:y+52,x:x+2]*=.45
c*=.55+.45*g
for _ in range(26): cv2.circle(c,(int(r.integers(W)),int(r.integers(W))),int(r.integers(4,9)),(.13,.13,.14),-1,cv2.LINE_AA)
m=cv2.resize(r.random((9,9)).astype(np.float32),(W,W),interpolation=cv2.INTER_CUBIC);m=(m+m[::-1]+m[:,::-1]+m[::-1,::-1])/4;c*=(.80+.4*m)[...,None]
h=cv2.GaussianBlur(h+g[...,0]*.006,(0,0),1.2);nx=-(np.roll(h,-1,1)-np.roll(h,1,1))*60;ny=(np.roll(h,-1,0)-np.roll(h,1,0))*60;l=np.sqrt(nx*nx+ny*ny+1);B=np.dstack([1/l*.5+.5,ny/l*.5+.5,nx/l*.5+.5])
wr=lambda n,a:cv2.imwrite(f'{O}/{n}.webp',(np.clip(cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
wr('mosaico_d',c);wr('mosaico_n',B);wr('piso_d',foto('concrete_pavement_02',N))
