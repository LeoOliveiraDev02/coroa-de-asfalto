# sr.py entrada.png saida.png : amplia 4x com Real-ESRGAN geral v3 (BSD-3), em pedaços, com borda que se repete para textura ladrilhada
import sys,torch,numpy as np,cv2,time; import torch.nn as nn, torch.nn.functional as F
class N(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode='nearest')
_n=None
def rede(dn=.5):
    global _n
    if _n is None:
        a=torch.load('/home/claude/sr/realesr-general-x4v3.pth',map_location='cpu',weights_only=True)['params']; b=torch.load('/home/claude/sr/realesr-general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']; _n=N(); _n.load_state_dict({k:a[k]*dn+b[k]*(1-dn) for k in a}); _n.eval(); torch.set_num_threads(2)
    return _n
def amplia(im,T=256,m=12):
    n=rede(); h,w=im.shape[:2]; p=np.pad(im,((m,m),(m,m),(0,0)),'wrap'); o=np.zeros((h*4,w*4,3),'u1')
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                hh,ww=min(T,h-y),min(T,w-x); q=p[y:y+hh+2*m,x:x+ww+2*m]; t=torch.from_numpy(q.astype('f4')/255).permute(2,0,1)[None]; r=n(t)[0].clamp(0,1).permute(1,2,0).numpy(); o[y*4:(y+hh)*4,x*4:(x+ww)*4]=(r[m*4:(m+hh)*4,m*4:(m+ww)*4]*255+.5).astype('u1')
    return o
if __name__=='__main__': t=time.time(); im=cv2.cvtColor(cv2.imread(sys.argv[1]),cv2.COLOR_BGR2RGB); o=amplia(im); cv2.imwrite(sys.argv[2],cv2.cvtColor(o,cv2.COLOR_RGB2BGR)); print(im.shape,'%.1fs'%(time.time()-t))
