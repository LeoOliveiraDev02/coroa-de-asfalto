# rua.py: objetos de calçada de modelos livres (CC BY): medida certa, frente para +z, sombra própria e uma textura por material
import sys,json,os,subprocess,math,numpy as np; from PIL import Image
sys.path.insert(0,'/home/claude/real/auto'); import glb,mo; from trafego import ao
SA='/home/claude/coroa/recursos/rua/'; N=512
# id, nome, altura em metros, giro em graus, teto de triângulos, partes fora, corte de transparência
O=[('576e6bca','lixo',1.05,0,1000,None),('33dbd28d','cacamba',1.35,0,1100,None),('cd134204','sacos',.80,0,1700,'Shadow'),('2ee2bc87','banco',.82,0,900,None),('1d74e6c3','hidrante',.78,0,650,None),('367bdb5c','ponto',2.75,270,2500,None),('383a234d','quadro',1.35,0,520,None),('8cdac192','cone',.70,0,300,None),('597656d3','paraciclo',.75,0,700,None),('9d2902a4','bicicleta',1.0,0,1300,None),('a04e69a8','banca',3.0,0,1700,None),('07fb4d36','bancov',.86,0,1400,'lambert3SG')]
L=[]; B=b''; cam=0
for id,k,H,gi,cap,fora in O:
    pr,MS,img=glb.abre(f'/home/claude/modelos/glb/{id}.glb'); pr=[p for p in pr if not(fora and MS[p['m']]['n']==fora)]; al=np.concatenate([p['P'][p['I'].reshape(-1)] for p in pr]); a,b=al.min(0),al.max(0); e=H/(b[1]-a[1]); g=math.radians(gi); R=np.array([[math.cos(g),0,math.sin(g)],[0,1,0],[-math.sin(g),0,math.cos(g)]]); c0=np.array([(a[0]+b[0])/2,a[1],(a[2]+b[2])/2]); nt=sum(len(p['I']) for p in pr); mats={}; V=[]; I=[]; o=0
    for p in pr:
        P=((p['P']-c0)*e)@R.T; Nn=p['N']@R.T if p['N'] is not None else None
        if Nn is None: q=P[p['I']]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); P=q.reshape(-1,3); p['U']=p['U'][p['I']].reshape(-1,2); p['I']=np.arange(len(P)).reshape(-1,3); Nn=np.repeat(f/(np.linalg.norm(f,axis=1,keepdims=True)+1e-9),3,0)
        m=MS[p['m']]; U=p['U'].copy()
        if m['tc']: U=U*m['tc'][1]+m['tc'][2]
        if p['m'] not in mats:
            mats[p['m']]=cam; cor=np.array(m['c'][:3]); im=Image.new('RGBA',(N,N),(128,128,128,255)) if not m['tc'] else img(m['tc'][0]).convert('RGBA').resize((N,N),Image.LANCZOS); x=np.asarray(im).astype('f4')/255; x[...,:3]=np.clip((x[...,:3]**2.2 if m['tc'] else 1)*cor,0,1)**(1/2.2)
            if m['am']=='OPAQUE': x[...,3]=1
            Image.fromarray((x*255+.5).astype('u1'),'RGBA').save(f'{SA}r{cam:02d}.webp',quality=86,method=5); cam+=1
        alvo=max(60,int(cap*len(p['I'])/nt)); I_=p['I'].astype('u4')
        if len(I_)>alvo*1.1:
            at=np.ascontiguousarray(np.concatenate([Nn,U],1).astype('f4')); ee=.002
            for _ in range(18):
                r=mo.simp(np.ascontiguousarray(I_.reshape(-1)),np.ascontiguousarray(P.astype('f4')),at,np.array([.02]*3+[.08]*2,'f4'),ee).reshape(-1,3)
                if len(r)<=alvo: break
                ee*=1.35
            I_=r
        V.append(np.concatenate([P,Nn,U,np.full((len(P),1),mats[p['m']]),np.full((len(P),1),m['r'] if not m['to'] else .7)],1).astype('f4')); I.append(I_+o); o+=len(P)
    V=np.concatenate(V); I=np.concatenate(I); u,inv=np.unique(I,return_inverse=True); V=V[u]; I=inv.reshape(-1,3).astype('u4'); ch=np.array([[-9,0,-9,9,0,-9,9,0,9],[-9,0,-9,9,0,9,-9,0,9]],'f4'); A=ao(np.concatenate([V[I][:,:,:3].reshape(-1,9),ch]),np.concatenate([V[:,:3]+V[:,3:6]*.006+[0,.004,0],V[:,3:6]],1),48,1.2,.004); V=np.concatenate([V,A[:,None]],1).astype('<f4'); d=(V[:,:3].max(0)-V[:,:3].min(0)); L.append(dict(k=k,id=id,o=len(B),nv=len(V),ni=I.size,d=[round(float(x),2) for x in d])); B+=V.tobytes()+I.astype('<u4').tobytes(); print(k,id,len(V),len(I),d.round(2),'camadas',cam)
open(SA+'malhas.bin','wb').write(B); json.dump(dict(n=cam,l=L),open(SA+'lista.json','w'),separators=(',',':')); print(len(B)/1e6,'MB')
