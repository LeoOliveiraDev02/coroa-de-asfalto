# pacote.py: junta os prédios num pacote do jogo (malha perto, quadro de longe, ASTC e webp)
import json,os,sys,ctypes as C,numpy as np,cv2; sys.path.insert(0,'/home/claude/real/auto'); import mo, astc_encoder as A; from vidro import vidro
D='/home/claude/pred/'; O='/home/claude/coroa/recursos/predios/'; os.makedirs(O,exist_ok=True); P=json.load(open(D+'pred.json')); L=C.CDLL(D+'orto.so'); p_=lambda a:a.ctypes.data_as(C.c_void_p); cx=A.ASTCContext(A.ASTCConfig(A.ASTCProfile.LDR_SRGB,8,8,1,60),threads=2); sw=A.ASTCSwizzle.from_str('RGBA')
lin=(np.arange(256)/255.)**2.2
def metade(a):
    h,w=a.shape[0]//2,a.shape[1]//2; q=lin[a[...,:3]].astype('f4'); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); return np.dstack([(np.clip(q,0,1)**(1/2.2)*255+.5).astype('u1'),cv2.resize(a[...,3],(w,h),interpolation=cv2.INTER_AREA)]) if w>0 and h>0 else None
bl=[]; o=0; li=[]; so=[int(a) for a in sys.argv[1:] if a.isdigit()] # números: refaz só as fotos desses prédios
for i,(u,r) in enumerate(P.items()):
    if so and i not in so: continue
    q=json.load(open(D+f'saida/{u}.json')); z=np.load(D+f'saida/{u}.npz'); V,I=np.ascontiguousarray(z['pV']),z['pI']; im=cv2.cvtColor(cv2.imread(D+f'saida/{u}.png',-1),cv2.COLOR_BGRA2RGBA); im[...,3]=128+vidro(im[...,3],2)//2; im=np.ascontiguousarray(im); w,d,h=q['w'],q['d'],q['h']
    mn,mx=V[:,:3].min(0),V[:,:3].max(0); c=(mn+mx)/2; s=float((mx-mn).max()/2); W=np.zeros((len(V),8),'<i2'); W[:,:3]=np.round((V[:,:3]-c)/s*32767); W[:,3:6]=np.round(V[:,3:6]*32767); W[:,6:8]=np.round((V[:,6:8]*2-1)*32767); a=mo.encV(np.ascontiguousarray(W),len(W),16); b=mo.encI(np.ascontiguousarray(I),len(V)); li.append(dict(u=u,w=w,d=d,h=h,t=q['t'],n=[len(V),len(I),o,len(a),o+len(a),len(b)],c=[round(float(x),4) for x in(*c,s)])); bl+=[a,b]; o+=len(a)+len(b)
    # longe: quatro lados num quadro 512
    R=1024; lon=np.zeros((512,512,4),'u1')
    for l in range(4):
        out=np.zeros((R,R,5),'u1'); L.orto(len(I)//3,p_(V),p_(np.ascontiguousarray(I)),p_(im),2048,l,C.c_float(w),C.c_float(d),C.c_float(h),R,p_(out)); f=out.astype('f4'); al=cv2.resize(f[...,4],(256,256),interpolation=cv2.INTER_AREA); cc=cv2.resize(f[...,:4]*(f[...,4:]/255),(256,256),interpolation=cv2.INTER_AREA)/np.maximum(al[...,None]/255,1e-3); k=np.dstack([cc[...,:3],np.where(al>127,cc[...,3],0)]).clip(0,255).astype('u1')
        # cor nas bordas vazias para o mip não escurecer
        vz=(al<8).astype('u1'); 
        if vz.any() and not vz.all(): k3=cv2.inpaint(k[...,:3].copy(),cv2.dilate(vz,np.ones((3,3),'u1')),3,cv2.INPAINT_TELEA) if vz.mean()<.5 else k[...,:3]; k=np.dstack([k3,k[...,3]])
        lon[l//2*256:l//2*256+256,l%2*256:l%2*256+256]=k
    cv2.imwrite(O+f'l{i:02d}.webp',cv2.cvtColor(lon,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,88])
    m1=metade(im); cv2.imwrite(O+f'p{i:02d}.webp',cv2.cvtColor(m1,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,84])
    if 'semastc' not in sys.argv:
        g=im; cod=[]
        while g is not None: 
            g=np.ascontiguousarray(g); H_,W_=g.shape[:2]; cod.append(cx.compress(A.ASTCImage(A.ASTCType.U8,W_,H_,1,g.tobytes()),sw)); g=metade(g) if W_>1 else None
        open(O+f'p{i:02d}.astc','wb').write(b''.join(cod))
    print(i,u,len(V),len(I)//3,q)
if so: sys.exit()
open(O+'malhas.bin','wb').write(b''.join(bl)); json.dump(li,open(O+'lista.json','w'),separators=(',',':')); print(o/1e6)
