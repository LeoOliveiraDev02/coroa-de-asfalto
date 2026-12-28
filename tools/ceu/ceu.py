# ceu.py <pasta com os .hdr do Poly Haven> <saida hd ou -> : céus fotografados (CC0) da cidade. Guarda só a metade de cima e mede onde está o sol
import sys,os,cv2,json,numpy as np; from PIL import Image
PH,H=sys.argv[1:3]; R=os.path.dirname(os.path.abspath(__file__))+'/../../recursos/ceu/'; cv2.setNumThreads(2)
C={'dia':'kloofendal_38d_partly_cloudy','sol':'table_mountain_1','cirros':'rocky_ridge','nevoa':'kloofendal_28d_misty','pesado':'overcast_soil','garoa':'kloppenheim_07','ouro':'drackenstein_quarry'}
if H!='-': sys.argv=['hd.py','/x',H,'nada']; exec(open(os.path.dirname(os.path.abspath(__file__))+'/../hd/hd.py').read().split("TX=sorted(")[0])
for n,h in C.items():
  a=cv2.imread(f'{PH}/{h}.hdr',-1); a=a[:a.shape[0]//2]; p=cv2.resize(a,(1024,256),interpolation=cv2.INTER_AREA).mean(2); b=cv2.GaussianBlur(p,(0,0),4,borderType=cv2.BORDER_REPLICATE); y,x=np.unravel_index(b.argmax(),b.shape); al=90-(y+.5)/256*90; med=float(np.median(p))
  m=[float(v) for v in a[::8,::8][::-1][:40].reshape(-1,3).mean(0)[::-1]/med]; t=[float(v) for v in np.median(a[::8,::8].reshape(-1,3),0)[::-1]/med]; print(n,h,dict(u=round((x+.5)/1024,4),alt=round(al,1)),'pico/med %.0f'%(p.max()/med),'horizonte',np.round(m,2),'cor',np.round(t,2),flush=True)
  e=np.clip(a/(med*14),0,1)**(1/2.6)*255; g=cv2.resize(e,(4096,1024),interpolation=cv2.INTER_AREA); g=(g+np.random.default_rng(1).random(g.shape,np.float32)-.5).clip(0,255).astype(np.uint8); Image.fromarray(g[...,::-1]).save(R+n+'.webp',quality=90,method=5)
  if H!='-': e=(e+np.random.default_rng(1).random(e.shape,np.float32)-.5).clip(0,255).astype(np.uint8); salva(f'ceu/{n}.webp',e[...,::-1],4,False)
