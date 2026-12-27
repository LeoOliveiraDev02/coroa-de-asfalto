# ceu.py: céu do lago no inverno (winter_lake_01, Poly Haven, CC0). Fica só a metade de cima, sem os prédios e as árvores do horizonte.
# uso: ceu.py <winter_lake_01.hdr> <saida.png>
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1],-1).astype(np.float32);a=a[:a.shape[0]//2];med=float(np.median(a[::4,::4].mean(2)));e=np.clip(a/(med*14),0,1)**(1/2.6)*255;H,W=e.shape[:2];y=int(H*(1-7.6/90))
f=cv2.resize(e[y-420:y][::-1],(W,H-y),interpolation=cv2.INTER_AREA);f=cv2.GaussianBlur(np.hstack([f[:,-200:],f,f[:,:200]]),(0,0),14)[:,200:-200];o=e.copy();o[y:]=f;k=np.clip(1-abs(np.arange(200)-100)/100,0,1)[:,None,None];m=cv2.GaussianBlur(o[y-100:y+100],(0,0),16);o[y-100:y+100]=o[y-100:y+100]*(1-k)+m*k
cv2.imwrite(sys.argv[2],(o+np.random.default_rng(2).random(o.shape)-.5).clip(0,255).astype(np.uint8))
