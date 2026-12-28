# calcada.py: quatro calçadas a partir de fotos livres (Poly Haven, CC0): mosaico português em ondas, placa de concreto, sextavado e bloquete
import cv2,numpy as np
A='/tmp/ph/t/'; S='/home/claude/coroa/recursos/pred/'; r=np.random.default_rng(4)
le=lambda k,t:cv2.imread(f'{A}{k}_{t}.jpg').astype('f4')/255
def grava(i,c,n): cv2.imwrite(f'{S}calc{i}_d.webp',np.clip(c*255,0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(f'{S}calc{i}_n.webp',np.clip(n*255,0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,84])
# 0: mosaico português: cada pedrinha recebe uma cor inteira conforme a onda
c=le('cobblestone_03','Diffuse'); n=le('cobblestone_03','nor_gl'); ao=le('cobblestone_03','AO')[...,0]; c=np.tile(cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA),(2,2,1)); n=np.tile(cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA),(2,2,1)); L=c.mean(2); lo=cv2.GaussianBlur(np.tile(L,(3,3)),(0,0),24)[2048:4096,2048:4096]
pe=(L>lo*.93).astype('u1'); pe=cv2.morphologyEx(pe,cv2.MORPH_OPEN,np.ones((5,5),'u1')); pe=cv2.morphologyEx(pe,cv2.MORPH_CLOSE,np.ones((3,3),'u1')); k,lb,st,ce=cv2.connectedComponentsWithStats(cv2.erode(pe,np.ones((5,5),'u1'))); print('pedras',k)
# espalha o rótulo até a borda da pedra
d,ix=cv2.distanceTransformWithLabels((lb==0).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); y,x=np.where(lb>0); mp=np.zeros(ix.max()+1,'i4'); mp[ix[y,x]]=lb[y,x]; full=mp[ix]
u=ce/2048; f=(u[:,1]*2+.24*np.sin(2*np.pi*u[:,0]))%1; pr=f<.46; tom=r.uniform(.86,1.12,k); cor=np.where(pr[:,None],np.array([[.055,.053,.050]]),np.array([[.50,.545,.565]]))*tom[:,None]; cor[~pr]*=1+r.uniform(-.05,.05,(int((~pr).sum()),3)); C=cor[full]; tex=np.clip(L/np.maximum(lo,1e-3),.55,1.5)[...,None]; lin=C*tex; g=np.clip(cv2.GaussianBlur(pe.astype('f4'),(0,0),1.2),0,1)[...,None]; lin=lin*g+(1-g)*np.array([.075,.088,.095])*tex
grava(0,cv2.resize(np.clip(lin,0,1)**(1/2.2),(1024,1024),interpolation=cv2.INTER_AREA),cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA))
for i,(k_,ga,sat) in enumerate((('concrete_pavement',1.12,.45),('hexagonal_concrete_paving',.86,.35),('concrete_pavers_02',1.05,.55)),1):
    c=cv2.resize(le(k_,'Diffuse'),(1024,1024),interpolation=cv2.INTER_AREA); a=cv2.resize(le(k_,'AO'),(1024,1024),interpolation=cv2.INTER_AREA); m=c.mean(2,keepdims=True); c=(m+(c-m)*sat)*ga*(.55+.45*a); grava(i,c,cv2.resize(le(k_,'nor_gl'),(1024,1024),interpolation=cv2.INTER_AREA))
