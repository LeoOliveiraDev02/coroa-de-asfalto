# galhos.py: monta galhos inteiros de pinheiro a partir dos raminhos escaneados do fir_tree_01 (Poly Haven, CC0), com e sem neve.
# uso: galhos.py <pasta com twig_*.png> <saida>   → galho_neve.png: 4 galhos de 1024x512 (A e B com neve; A e B por baixo, sem neve)
import sys,cv2,numpy as np
P,O=sys.argv[1:3];f=np.float32;R=np.random.default_rng(9);D=cv2.imread(P+'/twig_diff.png').astype(f)/255;A=cv2.imread(P+'/twig_alpha.png',0).astype(f)/255;e=2048/600
def corta(x0,y0,x1,y1): x0,y0,x1,y1=[int(v*e) for v in(x0,y0,x1,y1)];return np.dstack([D[y0:y1,x0:x1],A[y0:y1,x0:x1]])
T=[corta(185,240,388,466),corta(382,268,574,498),corta(112,25,258,188),corta(388,22,566,222)];T[1][int(150*e):,int(140*e):,3]=0;T[1][int(195*e):,int(118*e):,3]=0;B=[(287-185,466-240),(474-382,498-268),(184-112,188-25),(486-388,222-22)] # ponto da base
S=2;W,H=1024*S,512*S
def poe(im,k,x,y,ang,comp,esp=1,luz=1.): # cola um raminho: base em x,y, ângulo 0 = para a direita
  t=T[k];bx,by=B[k][0]*e,B[k][1]*e;s=comp/by;c,q=np.cos(ang),np.sin(ang);m=np.array([[-0.,0,0],[0,0,0]],f)
  # raminho aponta para cima (-y): eixo u = lateral, v = comprimento
  dx,dy=c,q;lx,ly=-q*esp,c*esp;M=np.array([[lx*s,-dx*s,x-lx*s*bx+dx*s*by],[ly*s,-dy*s,y-ly*s*bx+dy*s*by]],f)
  pr=t.copy();pr[...,:3]*=pr[...,3:];w=cv2.warpAffine(pr,M,(W,H),flags=cv2.INTER_AREA);a=w[...,3:];im[...,:3]=im[...,:3]*(1-a)+w[...,:3]*luz;im[...,3:]=im[...,3:]*(1-a)+a
def galho(sd):
  global R;R=np.random.default_rng(sd);im=np.zeros((H,W,4),f);n=11
  esp=[]
  for i in range(n): # de trás para a ponta; cada par é menor perto da ponta
    u=.06+.80*i/(n-1);x=u*W;L=W*(.255*np.sin(np.pi*min(1,.30+.62*u))**.8*(1.12-u*.55))
    for l in(1,-1):
      a=l*(1.02-.48*u+R.normal(0,.09));poe(im,int(R.integers(0,4)),x+R.normal(0,8),H/2+l*3,a,L*(.86+.3*R.random()),1 if R.random()<.5 else -1,.72+.35*R.random());esp.append((x,H/2,a,L))
  for x,a in((.70,.10),(.80,-.05)): poe(im,0,W*x,H/2,a,W*.20,1,1.)
  cv2.line(im,(0,H//2),(int(W*.86),H//2),(.10,.15,.21,1.),9);return im,esp
def ruido(w,h,cx,cy,s): r=np.random.default_rng(s).random((cy,cx)).astype(f);return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
cel=[];nr=[]
for sd in(4,17):
  im,esp=galho(sd);a=im[...,3];g=im.copy();cel.append(g)
  # neve pousada: montes ao longo de cada raminho, com buracos onde o verde aparece
  h=cv2.GaussianBlur(a,(0,0),15)*1.15;ln=np.zeros((H,W),f)
  for x,y,an,L in esp: cv2.line(ln,(int(x),int(y)),(int(x+np.cos(an)*L*.80),int(y+np.sin(an)*L*.80)),1.,int(15+13*np.random.default_rng(int(x)).random()))
  cv2.line(ln,(0,H//2),(int(W*.93),H//2),1.,30);h=cv2.GaussianBlur(a,(0,0),26)*.55+cv2.GaussianBlur(a,(0,0),9)*.30+cv2.GaussianBlur(ln,(0,0),11)*.42;h*=.30+1.05*ruido(W,H,26,13,sd)+.55*(ruido(W,H,74,37,sd+1)-.5)+.30*(ruido(W,H,190,95,sd+2)-.5);m=np.clip((h-.375)/.07,0,1);al=np.maximum(a,m)
  z=cv2.GaussianBlur(h,(0,0),3)*34+cv2.GaussianBlur(np.random.default_rng(sd).random((H,W)).astype(f),(0,0),1.6)*9;gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8
  luz=np.clip(.93-.10*gx-.13*gy,.62,1.03);cn=np.dstack([luz*.985,luz*.965,luz*.945]);b=im[...,:3]/np.maximum(im[...,3:],1e-3);po=np.clip(cv2.GaussianBlur(m,(0,0),7)*.35,0,.4)*(ruido(W,H,300,150,sd+5)>.45);b=b*(1-po[...,None])+.88*po[...,None];c=b*(1-m[...,None])+cn*m[...,None];cel.append(np.dstack([c*al[...,None],al]))
def fecha(q): # reduz e espalha a cor para fora do recorte (sem borda escura)
  q=cv2.resize(q,(1024,512),interpolation=cv2.INTER_AREA);c,a=q[...,:3],q[...,3:];o=c/np.maximum(a,1e-3);k=a.copy();s=c.copy()
  for r in(4,12,40): b=cv2.GaussianBlur(c,(0,0),r);w=cv2.GaussianBlur(a,(0,0),r)[...,None];o=np.where(a>.25,o,o*0+b/np.maximum(w,1e-4)) if r==4 else np.where((a<=.25)&(cv2.GaussianBlur(a,(0,0),4)[...,None]<.02),b/np.maximum(w,1e-4),o)
  return np.dstack([o,a])
g1,n1,g2,n2=[fecha(q) for q in cel];at=np.vstack([np.hstack([n1,n2]),np.hstack([g1,g2])]);cv2.imwrite(O+'/galho_neve.png',(at.clip(0,1)*255).astype(np.uint8))
fd=np.array([.55,.42,.30]);cv2.imwrite('/tmp/galho.jpg',((at[...,:3]*at[...,3:]+fd*(1-at[...,3:])).clip(0,1)*255).astype(np.uint8))
