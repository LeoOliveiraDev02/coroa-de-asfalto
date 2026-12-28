# gente.py: avatares livres (Microsoft Rocketbox, MIT) -> malha leve em 2 níveis, 2 quadros de textura por pessoa e ossos de cada quadro da animação
import json,base64,sys,os,math,re,glob,numpy as np,cv2; from PIL import Image
sys.path.insert(0,'/home/claude/real/auto'); import mo
SA='/home/claude/coroa/recursos/gente/'; os.makedirs(SA,exist_ok=True); d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
OS=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L_Clavicle','L_UpperArm','L_Forearm','L_Hand','R_Clavicle','R_UpperArm','R_Forearm','R_Hand','L_Thigh','L_Calf','L_Foot','R_Thigh','R_Calf','R_Foot']
def pai(n,no,pa):
    i=no.index(n)
    while no[i][6:] not in OS: i=pa[i]
    return OS.index(no[i][6:])
def pessoa(a):
    R=json.load(open(f'js/{a}.json')); m=max(R['m'],key=lambda q:len(q['P'])); no=m['ossos']; mp=np.array([pai(n,no,m['pais']) for n in no]); ix=[no.index('Bip01_'+o) for o in OS]
    P=d(m['P'],'<f4').reshape(-1,3).astype('f8'); N=d(m['Nn'],'<f4').reshape(-1,3); U=d(m['U'],'<f4').reshape(-1,2).copy(); SI=mp[d(m['SI'],'<u2').reshape(-1,4)]; SW=d(m['SW'],'<f4').reshape(-1,4).astype('f8'); L=np.zeros(len(P),'i4'); nm=m['mats']; tm=[0 if 'body' in n else 1 if 'head' in n else 2 for n in nm]
    for g in m['grupos']: L[g['start']:g['start']+g['count']]=tm[g['materialIndex']]
    W=np.zeros((len(P),len(OS))); 
    for k in range(4): np.add.at(W,(np.arange(len(P)),SI[:,k]),SW[:,k])
    W/=W.sum(1,keepdims=True); M=lambda s,n:d(s,'<f4').reshape(n,-1,4,4).transpose(0,1,3,2)[:,ix].astype('f8')
    rep=M(R['rep'][R['m'].index(m)],1)[0]; H=np.c_[P,np.ones(len(P))]; B=np.einsum('nb,bij,nj->ni',W,rep,H)[:,:3]; Nb=np.einsum('nb,bij,nj->ni',W,rep[:,:3,:3],N); Nb/=np.linalg.norm(Nb,axis=1,keepdims=True)+1e-9; irep=np.linalg.inv(rep) # vértices já em pé, em cm
    y0=B[:,1].min(); S=np.diag([.01,.01,.01,1.]); S[1,3]=-y0*.01; Si=np.linalg.inv(S); B=B*.01; B[:,1]-=y0*.01; an={}
    pe=no.index('Bip01_Pelvis')
    for f,l in R['an'].items():
        n=len(base64.b64decode(l[0]))//(64*len(no)); A=M(l[R['m'].index(m)],n); A=np.einsum('ij,fbjk,bkl,lm->fbim',S,A,irep,Si); c=np.einsum('fij,j->fi',A[:,0],np.r_[0,1.,0,1])[:,:3]; t=np.arange(n); an_=os.path.basename(f)[2:-4]; vel=0
        if 'walk' in an_ or 'run' in an_:
            k=np.polyfit(t,c[:,2],1)[0]; vel=k*n; A[:,:,2,3]-=(k*t)[:,None]; kx=np.polyfit(t,c[:,0],1)[0]; A[:,:,0,3]-=(kx*t)[:,None]
        c=np.einsum('fij,j->fi',A[:,0],np.r_[0,1.,0,1])[:,:3].mean(0); A[:,:,0,3]-=c[0]; A[:,:,2,3]-=c[2]; an[an_]=(A[:,:,:3].astype('f4'),round(float(vel),3),dict((q[0],q[1]) for q in R['nomes'])[f])
    U[:,1]=1-U[:,1]; U%=1.0001; k=L==1; U[k,1]=U[k,1]*.744+.003; k=L==2; U[k,1]=.753+U[k,1]*.244; la=(L>0).astype('i4')
    # solda
    o=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,o,1); w4/=w4.sum(1,keepdims=True); h=np.concatenate([np.round(B*20000),np.round(Nb*40),np.round(U*4096),L[:,None]],1).astype('i8'); _,i1,inv=np.unique(h,axis=0,return_index=True,return_inverse=True); I=inv.reshape(-1,3).astype('u4'); V=dict(P=B[i1].astype('f4'),N=Nb[i1].astype('f4'),U=U[i1].astype('f4'),L=la[i1],o=o[i1],w=w4[i1].astype('f4')); ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); I=I[ok]
    jn=np.array(m['jun'])[ix]*.01; jn[:,1]-=y0*.01; return V,I,an,jn
def reduz(V,I,cap,e0,wn=.004,wu=.05):
    at=np.ascontiguousarray(np.concatenate([V['N'],V['U'],V['L'][:,None]],1).astype('f4')); w=np.array([wn]*3+[wu]*2+[.1],'f4'); e=e0
    for _ in range(30):
        r=mo.simp(np.ascontiguousarray(I.reshape(-1)),np.ascontiguousarray(V['P']),at,w,e).reshape(-1,3)
        if len(r)<=cap: break
        e*=1.25
    if len(r)>cap*1.2:
        e=e0
        for _ in range(30):
            r=mo.simp(np.ascontiguousarray(I.reshape(-1)),np.ascontiguousarray(V['P']),at,w*.1,e,mo.ABS|mo.PERM|mo.PRUNE).reshape(-1,3)
            if len(r)<=cap: break
            e*=1.25
    return r
def empac(V,I):
    I=mo.cache(np.ascontiguousarray(I.reshape(-1).astype('u4')),len(V['P'])); rm,n=mo.fetch(I,len(V['P'])); k=rm!=0xffffffff; q=np.zeros(len(rm),np.dtype([('p','<i2',3),('l','<i2'),('u','<u2',2),('n','i1',4),('o','u1',4),('w','u1',4)])); q['p']=np.round(V['P']/2.2*32767); q['l']=V['L']; q['u']=np.round(np.clip(V['U'],0,1)*65535); q['n'][:,:3]=np.round(V['N']*127); q['o']=V['o']; w=np.floor(V['w']*255); w[:,0]+=255-w.sum(1); q['w']=w; o=np.empty(n,q.dtype); o[rm[k]]=q[k]; I=np.ascontiguousarray(rm[I].astype('u4')); o=np.ascontiguousarray(o); return mo.encV(o,n,24),mo.encI(I,n),n,len(I)
def textura(a,T=1024):
    f=lambda t:sorted(glob.glob(f'av/{a}/*{t}_color.tga')); ab=lambda t:np.asarray(Image.open(f(t)[0]).convert('RGBA')) if f(t) else None; b,h,o=ab('body'),ab('head'),(ab('opacity') if f('opacity') else ab('helmet')); rz=lambda x,w,y:cv2.resize(x,(w,y),interpolation=cv2.INTER_AREA); c0=np.dstack([rz(b[...,:3],T,T),np.full((T,T),255,'u1')]); c1=np.zeros((T,T,4),'u1'); y=round(T*.75); c1[:y]=np.dstack([rz(h[...,:3],T,y),np.full((y,T),255,'u1')])
    if o is not None: # cor espalhada para fora do recorte, para a borda não ficar escura
        q=rz(o,T,T-y).astype('f4'); al=q[...,3:]/255; co=cv2.GaussianBlur(q[...,:3]*al,(0,0),6)/np.maximum(cv2.GaussianBlur(al,(0,0),6)[...,None],1e-2); c1[y:]=np.dstack([np.where(al>.25,q[...,:3],co).clip(0,255),q[...,3]]).astype('u1')
    return c0,c1
if __name__=='__main__':
    so=sys.argv[1:]; L=[]; bl=[]; o=0; OSS=[]; lin=0
    import astc_encoder as A
    for i,a in enumerate(so):
        V,I,an,jn=pessoa(a); r0=reduz(V,I,int(os.environ.get('T0',3200)),.0006); r1=reduz(V,r0,420,.004)
        if len(r1)<200: r1=np.concatenate([mo.solto(np.ascontiguousarray(r0[V['L'][r0[:,0]]==q_].reshape(-1)),np.ascontiguousarray(V['P']),al_).reshape(-1,3) for q_,al_ in((0,380),(1,110))])
        nn=[];  nn=[]
        for r in(r0,r1): va,ib,nv,ni=empac(V,r); nn.append([nv,ni,o,len(va),o+len(va),len(ib)]); bl+=[va,ib]; o+=len(va)+len(ib)
        q={}
        for k,(M,vel,du) in an.items(): q[k]=[lin,len(M),vel,round(du,3)]; OSS.append(M.reshape(len(M),-1,4)); lin+=len(M)
        c0,c1=textura(a); 
        for j,c in enumerate((c0,c1)): Image.fromarray(cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA)).save(f'{SA}g{2*i+j:03d}.webp',quality=84)
        np.save(f'js/{a}_t.npy',np.stack([c0,c1])); L.append(dict(id=a,f=int('Female' in a),h=round(float(V['P'][:,1].max()),3),n=nn,an=q,j=[[round(float(x),4) for x in v] for v in jn])); print(i,a,len(I),len(r0),len(r1),{k:v[2:] for k,v in q.items()},V['P'].min(0).round(2),V['P'].max(0).round(2))
    X=np.concatenate(OSS).astype('f2'); X=np.concatenate([X,np.zeros((-len(X)%4,*X.shape[1:]),'f2')]); print('ossos',X.shape); X.tofile(SA+'ossos.bin'); open(SA+'malhas.bin','wb').write(b''.join(bytes(x) for x in bl)); json.dump(dict(ossos=len(OS),linhas=lin,l=L),open(SA+'lista.json','w'),separators=(',',':')); print('malhas %.2f MB'%(o/1e6),'ossos %.2f MB'%(X.nbytes/1e6))
    if os.environ.get('ASTC','1')=='1':
        cx=A.ASTCContext(A.ASTCConfig(A.ASTCProfile.LDR_SRGB,8,8,quality=60)); sw=A.ASTCSwizzle.from_str('RGBA')
        for i,a in enumerate(so):
            for j,g in enumerate(np.load(f'js/{a}_t.npy')):
                cod=[]
                while 1:
                    g=np.ascontiguousarray(g); H_,W_=g.shape[:2]; cod.append(cx.compress(A.ASTCImage(A.ASTCType.U8,W_,H_,1,g.tobytes()),sw))
                    if W_==1: break
                    g=cv2.resize(g,(W_//2,H_//2),interpolation=cv2.INTER_AREA)
                open(f'{SA}g{2*i+j:03d}.astc','wb').write(b''.join(cod))
