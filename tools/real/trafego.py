# trafego.py: tira de cada carro pronto uma versão leve para a rua (perto e longe), com cor, brilho e sombra em cada ponto, tudo num arquivo só
import sys,json,os,math,subprocess,ctypes as C,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mo; from PIL import Image
RE='/home/claude/coroa/recursos/real/'; SA=os.environ.get('SA','/home/claude/coroa/recursos/trafego/')
dv=mo.f('meshopt_decodeVertexBuffer',C.c_int,mo.V,mo.S,mo.S,mo.V,mo.S); di=mo.f('meshopt_decodeIndexBuffer',C.c_int,mo.V,mo.S,mo.S,mo.V,mo.S)
def ao(tri,pts,S,D,eps):
    tri.astype('f4').tofile('/tmp/tf_t'); pts.astype('f4').tofile('/tmp/tf_p'); subprocess.run(['/home/claude/real/ao','/tmp/tf_t','/tmp/tf_p','/tmp/tf_o',str(S),str(D),str(eps)],check=True,capture_output=True); return np.fromfile('/tmp/tf_o','f4')
def abre(id,nv=1):
    J=json.load(open(RE+id+'/malha.json')); B=np.fromfile(f'{RE}{id}/n{nv}.bin','u1'); im={}; G={}
    for q in J['partes']:
        n=q['n'][nv]
        if not n: continue
        nn,ni,oV,lV,oI,lI,oX,lX,cx,cy,cz,s,uc,vc,us=n; v=np.empty((nn,10),'<i2'); b=np.ascontiguousarray(B[oV:oV+lV]); assert dv(mo.p(v),nn,20,mo.p(b),lV)==0; i=np.empty(ni,'u4'); b=np.ascontiguousarray(B[oI:oI+lI]); assert di(mo.p(i),ni,4,mo.p(b),lI)==0
        P=v[:,:3]/32767*s+[cx,cy,cz]; N=v[:,4:7]/32767; U=v[:,8:10]/32767*us+[uc,vc]; A=v[:,3]/32767; K=np.zeros((nn,6),'f4') # cor3, tipo, rug, metal
        if oX>=0: x=np.empty((nn,8),'u1'); b=np.ascontiguousarray(B[oX:oX+lX]); assert dv(mo.p(x),nn,8,mo.p(b),lX)==0; x=x.astype('f4'); K[:,:3]=(x[:,:3]/255)**2; K[:,4]=x[:,3]/255; K[:,5]=x[:,4]/255; K[:,3]=np.where(x[:,6]==1,3,np.where(x[:,6]==2,4,0))
        m=q['mat']
        if m=='tinta': K[:]=[1,1,1,1,.24,0]
        elif m=='vidros':
            c=K[:,:3].copy(); PL=J['p']; cl=(c.min(1)>.8)&((np.abs(P[:,2])>.30*PL['L'])&(P[:,1]<.66*PL['H']) if q['no']=='corpo' and 'H' in PL else True); ve=(c[:,0]>.5)&(c[:,1]<.25); la=(c[:,0]>.7)&(c[:,2]<.4)&~ve; K[:]=[.012,.015,.017,2,.05,0]; K[cl]=[.42,.44,.46,3,.10,.4]; K[ve]=[.35,.012,.008,4,.10,0]; K[la]=[.75,.25,.02,0,.12,0]
        elif m=='placa': K[:]=[.62,.63,.64,0,.45,0]
        elif m[0]=='t':
            M=J['mats'][m]; a=im.setdefault(m,np.asarray(Image.open(f'{RE}{id}/{m}_cor.webp').convert('RGB').resize((256,256),Image.BOX))).astype('f4')/255; uv=U.copy(); 
            if 'uv' in M: uv=uv*M['uv'][:2]+M['uv'][2:]
            K[:,:3]=a[(uv[:,1]%1*255).astype(int),(uv[:,0]%1*255).astype(int)]**2.2; r,me=M['r'],M['me']
            if 'o' in M['m']: o=np.asarray(Image.open(f'{RE}{id}/{m}_orm.webp').convert('RGB').resize((128,128),Image.BOX)).astype('f4')/255; o=o[(uv[:,1]%1*127).astype(int),(uv[:,0]%1*127).astype(int)]; K[:,4]=o[:,1]; K[:,5]=o[:,2]
            else: K[:,4]=r; K[:,5]=me
        ro=(K[:,3]!=1)&(K[:,0]>.4)&(K[:,2]>.35)&(K[:,1]<.25); K[ro]=[.35,.012,.008,4,.12,0] # rosa de lanterna
        G.setdefault(q['no'],[]).append((P,N,A,K,i.reshape(-1,3),m))
    def junta(l):
        o=np.cumsum([0]+[len(x[0]) for x in l]); return [np.concatenate([x[j] for x in l]) for j in range(4)]+[np.concatenate([x[4]+o[k] for k,x in enumerate(l)]).astype('u4')]
    return J,{k:junta(l) for k,l in G.items()}
def fecha(P,N,A,K,I):  # junta pontos iguais, para reduzir sem rasgar
    h=np.concatenate([np.round(P*2500),np.round(N*3),np.round(K[:,3:4]),np.round(K[:,:3]*6)],1).astype('i8'); _,i1,inv=np.unique(h,axis=0,return_index=True,return_inverse=True); I=inv.reshape(-1)[I]; ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); I=I[ok]; _,u=np.unique(np.sort(I,1),axis=0,return_index=True); return P[i1],N[i1],A[i1],K[i1],I[np.sort(u)].astype('u4')
def reduz(d,cap,e0,wn=.012,wc=.02):
    P,N,A,K,I=d; at=np.ascontiguousarray(np.concatenate([N,K[:,:3],(K[:,3:4]==1),(K[:,3:4]==2),(K[:,3:4]>=3)],1).astype('f4')); w=np.array([wn]*3+[wc]*3+[wc*3]*3,'f4'); e=e0; r=I
    for _ in range(16):
        r=mo.simp(np.ascontiguousarray(I.reshape(-1)),np.ascontiguousarray(P.astype('f4')),at,w,e).reshape(-1,3)
        if len(r)<=cap: break
        e*=1.35
    if len(r)>cap*1.25 or len(r)<cap*.2: # não reduziu, ou apagou tudo de uma vez: solta as normais e a cor, vale a forma
        me=None
        for op in(mo.ABS|mo.PERM,mo.ABS|mo.PRUNE|mo.PERM):
            e=e0
            for _ in range(24):
                q=mo.simp(np.ascontiguousarray(I.reshape(-1)),np.ascontiguousarray(P.astype('f4')),at,w*.08,e,op).reshape(-1,3)
                if len(q)<=cap: break
                e*=1.35
            if len(q)>cap*.25 and (me is None or abs(math.log(len(q)/cap))<abs(math.log(len(me)/cap))): me=q
        if me is None or len(me)>cap*1.6: # peça solta demais: malha grossa por grupo de cor
            PP=np.ascontiguousarray(P.astype('f4')); lu=K[I[:,0]][:,:3]@[.3,.6,.1]; gr=np.where(lu<.05,0,1)+2*np.minimum(K[I[:,0]][:,3],2).astype(int); l=[]
            for g_ in np.unique(gr): t_=np.ascontiguousarray(I[gr==g_].reshape(-1).astype('u4')); l.append(mo.solto(t_,PP,max(24,int(cap*len(t_)/3/len(I)))).reshape(-1,3))
            q=np.concatenate(l)
            if len(q)>cap*.25: me=q
        if me is not None and abs(math.log(len(me)/cap))<abs(math.log(max(1,len(r))/cap)): r=me
    return (P,N,A,K,r),e
def visivel(I,P,outros,lim=.035):
    q=P[I]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; c=q.mean(1); a=ao(np.concatenate([q.reshape(-1,9),outros]),np.concatenate([np.concatenate([c,n],1),np.concatenate([c,-n],1)]),24,3.,.004); a=np.maximum(a[:len(I)],a[len(I):]); return a>lim
def empac(d,wi):
    P,N,A,K,I=d; I=mo.cache(np.ascontiguousarray(I.reshape(-1).astype('u4')),len(P)); rm,n=mo.fetch(I,len(P)); k=rm!=0xffffffff; c=np.array([P[k].min(0),P[k].max(0)]); ce=c.mean(0); s=float((c[1]-c[0]).max()/2); q=np.clip(np.round((P-ce)/s*32767),-32767,32767).astype('<i2'); b8=lambda v:np.clip(np.round(v*255),0,255).astype('u1')
    v=np.zeros(len(P),np.dtype([('p','<i2',3),('a','<i2'),('n','i1',3),('w','i1'),('c','u1',3),('k','u1'),('r','u1',4)])); v['p']=q; v['a']=np.round(np.clip(A,0,1)*32767); v['n']=np.round(np.clip(N,-1,1)*127); v['w']=wi; v['c']=b8(np.sqrt(np.clip(K[:,:3],0,1))); v['k']=np.round(K[:,3]); v['r'][:,0]=b8(K[:,4]); v['r'][:,1]=b8(K[:,5]); o=np.empty(n,v.dtype); o[rm[k]]=v[k]; I=np.ascontiguousarray(rm[I].astype('u4')); o=np.ascontiguousarray(o); return mo.encV(o,n,20),mo.encI(I,n),n,len(I),[round(float(x),5) for x in(*ce,s)]
def amostra(P,N,A,K,I,e): # pontos espalhados por igual na superfície, com normal, sombra e cor
    q=P[I]; ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; n=np.maximum(1,np.ceil(ar/(e*e))).astype(int); f=np.repeat(np.arange(len(I)),n); g=np.random.default_rng(3); u,v=g.random(len(f)),g.random(len(f)); m=u+v>1; u[m],v[m]=1-u[m],1-v[m]; w=np.stack([1-u-v,u,v],1); j=I[f]; mi=lambda X:(X[j]*w.reshape(len(f),3,*([1]*(X.ndim-1)))).sum(1)
    kk=K[j[np.arange(len(f)),w.argmax(1)]]; k2=mi(K); ig=(K[j][:,:,3]==kk[:,None,3]).all(1); kk[ig,:3]=k2[ig,:3]; return mi(P),mi(N),mi(A),kk
def casca(d,cap,h=.02,fecho=2.6,chao=None): # casco fechado por volume: nunca abre buraco, por menor que fique
    from scipy import ndimage as nd; from scipy.spatial import cKDTree; from skimage.measure import marching_cubes
    P,N,A,K,I=d; SP,SN,SAo,SK=amostra(P,N,A,K,I,h*.45); r=fecho*h; lo=SP.min(0)-r-4*h; sh=np.ceil((SP.max(0)+r+4*h-lo)/h).astype(int)+1; O=np.zeros(sh,bool); O[tuple(((SP-lo)/h+.5).astype(int).T)]=True
    def caixa(x0,x1,y0,y1,z0,z1): c=((np.array([[x0,y0,z0],[x1,y1,z1]])-lo)/h).astype(int); O[c[0,0]:c[1,0],c[0,1]:c[1,1]+1,c[0,2]:c[1,2]]=True
    if chao: # miolo cheio: o raio que entra pela caixa de roda ou por um vidro para nele
        W,H,L,R_=chao; caixa(-.29*W,.29*W,R_*.62,.44*H,-.40*L,.40*L); caixa(-.40*W,.40*W,R_*.62,R_*.62+h,-.44*L,.44*L); caixa(-.24*W,.24*W,.44*H,.74*H,-.16*L,.08*L)
    D=nd.distance_transform_edt(~O)*h<=r; ac=np.logical_or.accumulate; fora=~D&(~ac(D,0)|~ac(D[::-1],0)[::-1]|~ac(D,2)|~ac(D[:,:,::-1],2)[:,:,::-1]|~ac(D[:,::-1],1)[:,::-1]); l,nl=nd.label(~fora)
    if nl>1: t_=np.bincount(l.reshape(-1)); fora|=(t_[l]<t_[1:].max()*.004)
    sd=nd.distance_transform_edt(~fora)*h-r-h*.5; sd=nd.gaussian_filter(sd.astype('f4'),.7); V,F,NN,_=marching_cubes(sd,0.); V=V*h+lo; F=F[:,::-1].astype('u4'); q=V[F]; nf=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n=np.zeros_like(V); [np.add.at(n,F[:,k],nf) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    if ((V-V.mean(0))*n).sum()<0: n=-n; F=F[:,::-1].copy()
    T=cKDTree(SP); dd,j=T.query(V,k=12); w=dd<dd[:,:1]+h*.9; e=((SP[j]-V[:,None])*n[:,None]).sum(2); e=(e*w).sum(1)/w.sum(1); perto=dd[:,0]<2.2*h; V=V+n*np.where(perto,np.clip(e,-1.5*h,1.5*h),0)[:,None]
    kd=SK[j]; kd3=kd[:,:,3].astype(int); vt=np.stack([((kd3==c)&w).sum(1) for c in range(5)],1); vt[:,3:]*=2; c=vt.argmax(1); w2=w&(kd3==c[:,None]); K2=(kd*w2[...,None]).sum(1)/w2.sum(1)[:,None]; K2[:,3]=c; K2[~perto]=[.012,.012,.012,0,.9,0]
    sn=SN[j]; sg=np.sign((sn*n[:,None]).sum(2)); nn=(sn*(sg*w)[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; b=(nn*n).sum(1)>.5; n=np.where((b&perto)[:,None],nn,n); A2=np.where(perto,(SAo[j]*w).sum(1)/w.sum(1),.15)
    at=np.ascontiguousarray(np.concatenate([n,K2[:,:3],(K2[:,3:4]==1),(K2[:,3:4]==2),(K2[:,3:4]>=3)],1).astype('f4')); wt=np.array([.004]*3+[.03]*3+[.05,.05,.08],'f4'); PP=np.ascontiguousarray(V.astype('f4')); R=np.ascontiguousarray(F.reshape(-1).astype('u4')); e=.004
    for _ in range(22):
        q=mo.simp(R,PP,at,wt,e).reshape(-1,3)
        if len(q)<=cap: break
        e*=1.22
    return pinta_faces((V,n,A2,K2,q),T,SK)
def firme(d,cap): # reduz a malha da garagem sem soltar as emendas
    P,N,A,K,I=d; at=np.ascontiguousarray(np.concatenate([N,K[:,:3],(K[:,3:4]==1),(K[:,3:4]==2),(K[:,3:4]>=3)],1).astype('f4')); w=np.array([.01]*3+[.03]*3+[.05]*3,'f4'); e=.0008; PP=np.ascontiguousarray(P.astype('f4')); R=np.ascontiguousarray(I.reshape(-1).astype('u4'))
    for _ in range(20):
        q=mo.simp(R,PP,at,w,e).reshape(-1,3)
        if len(q)<=cap or e>.008: break
        e*=1.25
    return P,N,A,K,q
def pinta_faces(d,T,SK): # cada triângulo fica com a cor da maioria dele; na divisa o ponto é repetido, para a cor não escorrer
    V,n,A,K,I=d; g=np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.45,.45,.1],[.1,.45,.45],[.45,.1,.45]]); C_=np.einsum('gk,fkx->fgx',g,V[I]); _,j=T.query(C_.reshape(-1,3),k=3); S=SK[j].reshape(len(I),-1,6); t=S[:,:,3].astype(int); vt=np.stack([(t==c).sum(1) for c in range(5)],1).astype(float); vt[:,3:]*=1.6; c=vt.argmax(1); m=t==c[:,None]; med=np.array([np.median(S[f][m[f]],0) for f in range(len(I))]); med[:,3]=c
    ck=K[I]; ok=(ck[:,:,3]==c[:,None])&(np.abs(np.sqrt(np.clip(ck[:,:,:3],0,1))-np.sqrt(np.clip(med[:,None,:3],0,1))).max(2)<.22); ck=np.where(ok[...,None],ck,med[:,None]); ix=I.reshape(-1); k6=ck.reshape(-1,6); h=np.concatenate([ix[:,None],np.round(k6*24)],1).astype('i8'); _,i1,inv=np.unique(h,axis=0,return_index=True,return_inverse=True); return V[ix[i1]],n[ix[i1]],A[ix[i1]],k6[i1].astype('f4'),inv.reshape(-1,3).astype('u4')
def carro(id,capP=18000,capL=2200,rP=900,rL=90,miolo=None):
    J,G=abre(id,2); R=J['rodas']; t=np.pi
    T=[]; W=[]; WI=[]; gira=lambda P:P*[-1,1,-1]
    corpo=[G[k] for k in G if not k.startswith('roda')]; o=np.cumsum([0]+[len(x[0]) for x in corpo]); C_=[np.concatenate([x[j] for x in corpo]) for j in range(4)]+[np.concatenate([x[4]+o[k] for k,x in enumerate(corpo)])]
    # pinças têm origem no centro da roda
    ini=0
    for k,x in zip([k for k in G if not k.startswith('roda')],corpo):
        ini+=len(x[0])
    rod=[]
    for i,r in enumerate(R):
        P,N,A,K,I=G[f'roda{int(r[4])}']; f=[-1,1,-1] if r[5] else [1,1,1]; rod.append((P*f+r[:3],N*f,A,K,I))
    ra=np.concatenate([x[0][x[4]].reshape(-1,9) for x in rod]); ba=C_[0][C_[4]].reshape(-1,9); k=visivel(C_[4],C_[0],ra); C_[4]=C_[4][k]; p_=J['p']; y_=C_[0]; m_=(y_[:,1]>.5*p_['H'])&(y_[:,1]<.92*p_['H'])&(np.abs(y_[:,0])<.35*p_['W'])&(np.abs(y_[:,2])<.30*p_['L'])&(C_[3][:,3]==0)&(C_[3][:,:3].max(1)>.05); C_[3][m_,:3]=.03; C_[3][m_,4:]=[.7,0]; la_=(C_[3][:,3]==2)&(np.abs(y_[:,2])>.36*p_['L'])&(y_[:,1]<.60*p_['H'])&(np.abs(y_[:,0])>.2*p_['W']); C_[3][la_&(y_[:,2]>0)]=[.42,.44,.46,3,.10,.4]; C_[3][la_&(y_[:,2]<0)]=[.30,.012,.008,4,.12,0]; Bp=(*C_[:4],C_[4]) # farol escuro volta a acender; banco e forro claros apagados: atrás do vidro da rua tudo é escuro
    for e_ in[*([J['emb']] if 'emb' in J else []),*J.get('embs',[])]: # coroa do jogo no lugar do emblema: disco escuro com aro dourado
        x,y,z,r=e_[:4]; inc=e_[4] if len(e_)>4 else 0; sg=1 if z>0 else -1; t_=np.arange(14)/14*2*np.pi; pt=[[0,0,.008]]+[[math.cos(a_)*q_*r,math.sin(a_)*q_*r,.008] for q_ in(.78,.80,1.) for a_ in t_]; pt=np.array(pt)*[1,1,sg]; ci,si=math.cos(inc),math.sin(inc); Rx=np.array([[1,0,0],[0,ci,-si],[0,si,ci]]); V=pt@Rx.T+[x,y,z]; nn_=Rx@np.array([0,0,sg]); II=[[0,1+k_,1+(k_+1)%14] for k_ in range(14)]; o_=len(Bp[0])
        for a0 in(15,): II+=[q_ for k_ in range(14) for q_ in([a0+k_,a0+14+k_,a0+14+(k_+1)%14],[a0+k_,a0+14+(k_+1)%14,a0+(k_+1)%14])]
        K_=np.tile(np.array([.012,.012,.014,0,.3,0]),(43,1)); K_[15:]=[.70,.46,.20,0,.25,.9]; Bp=(np.r_[Bp[0],V],np.r_[Bp[1],np.tile(nn_,(43,1))],np.r_[Bp[2],np.full(43,1.)],np.r_[Bp[3],K_],np.r_[Bp[4],np.array(II)+o_].astype('u4'))
    if miolo: # carro sem vidro de fábrica: caixa escura dentro da cabine
        x,y0,y1,z0,z1=miolo; V=[];NN=[];II=[]; c=np.array([0,(y0+y1)/2,(z0+z1)/2]); e_=np.array([x,(y1-y0)/2,(z1-z0)/2])
        for ax in range(3):
            for sg in(1,-1):
                n_=np.zeros(3); n_[ax]=sg; u_=np.zeros(3); u_[(ax+1)%3]=1; w_=np.cross(n_,u_); o_=len(V); V+=[c+e_*(n_+a_*u_+b_*w_) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]; NN+=[n_]*4; II+=[[o_,o_+1,o_+2],[o_,o_+2,o_+3]]
        o_=len(Bp[0]); Bp=(np.r_[Bp[0],np.array(V)],np.r_[Bp[1],np.array(NN)],np.r_[Bp[2],np.full(24,.6)],np.r_[Bp[3],np.tile(np.array([.012,.015,.017,2,.07,0]),(24,1))],np.r_[Bp[4],np.array(II)+o_].astype('u4'))
    if k.sum()>capP: Bp=firme(Bp,capP)
    if len(Bp[4])>capP*1.6: Bp=casca((*C_[:4],C_[4]),capP,h=.016,chao=(J['p']['W'],J['p']['H'],J['p']['L'],J['p']['R']))
    print('  ',id,len(Bp[4]))
    p_=J['p']; Bl=casca(Bp,capL,chao=(p_['W'],p_['H'],p_['L'],p_['R'])); wp=[]; wl=[]
    feito={}
    for i,x in enumerate(rod):
        s=(int(R[i][4]),R[i][5])
        if s not in feito: k=visivel(x[4],x[0],ba); y=fecha(*x[:4],x[4][k]); a=(*x[:4],x[4][k]) if k.sum()<=rP*1.4 else reduz(y,rP,.002,.006,.02)[0]; b,_=reduz(a,rL,.02,.002,.02); feito[s]=(a,b,R[i][:3])
        a,b,c0=feito[s]
        if len(b[4])<24: # roda de longe: pneu e aro simples
                P_=a[0][np.unique(a[4])]; x0,x1=P_[:,0].min(),P_[:,0].max(); so_=1 if R[i][0]>0 else -1; xf=x1 if so_>0 else x0; xd=x0 if so_>0 else x1; ra_=R[i][3]; cc=a[3][a[3][:,0]>.05][:,:3]; cor=np.median(cc,0) if len(cc) else np.array([.3,.3,.3]); n=10; t_=np.arange(n)/n*2*math.pi; V=[];Nn=[];Kk=[];Ii=[]
                for (xa,r_a,na),(xb,r_b,nb),col in(((xd,ra_,0),(xf,ra_,0),None),((xf,ra_,1),(xf,ra_*.66,1),None),((xf-.012*so_,ra_*.66,1),(xf-.03*so_,0.01,1),cor)):
                    o_=len(V)
                    for x_,r_,ax in((xa,r_a,na),(xb,r_b,nb)):
                        for tt in t_: V.append([x_,R[i][1]+math.sin(tt)*r_,R[i][2]+math.cos(tt)*r_]); Nn.append([so_,0,0] if ax else [0,math.sin(tt),math.cos(tt)]); Kk.append([.018,.018,.0185,0,.86,0] if col is None else [*col,0,.35,.7])
                    for q_ in range(n): w_=(q_+1)%n; Ii+=[[o_+q_,o_+w_,o_+n+w_],[o_+q_,o_+n+w_,o_+n+q_]]
                b=(np.array(V),np.array(Nn,'f4'),np.full(len(V),.7,'f4'),np.array(Kk,'f4'),np.array(Ii,'u4')); feito[s]=(a,b,R[i][:3])
        a,b,c0=feito[s]; d=np.array(R[i][:3])-c0; wp.append((a[0]+d,*a[1:])); wl.append((b[0]+d,*b[1:]))
    def tudo(b,ws):
        l=[b,*ws]; o=np.cumsum([0]+[len(x[0]) for x in l]); return [np.concatenate([x[j] for x in l]) for j in range(4)]+[np.concatenate([x[4]+o[k] for k,x in enumerate(l)])],np.concatenate([np.full(len(x[0]),k,'i1') for k,x in enumerate(l)])
    # peças iguais somem: média das cores só onde cada ponto é usado
    return J,[tudo(Bp,wp),tudo(Bl,wl)],[len(Bp[4]),sum(len(x[4]) for x in wp),len(Bl[4]),sum(len(x[4]) for x in wl)]
PIL={}
def pilotos(L): # pede ao próprio jogo a pessoa já sentada na moto (posição, normal e onde fica a cor)
    import time,base64; from playwright.sync_api import sync_playwright
    R='/home/claude/coroa'; s=subprocess.Popen(['python3','-m','http.server','8187'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5)
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(200000); g.goto('http://localhost:8187/tools/real/foto.html'); g.wait_for_function('window.pronto')
            for q in L:
                gu=json.load(open(RE+q['id']+'/malha.json'))['guia']; r=g.evaluate('''async([q,id])=>{ const G=await import('/src/jogo/gente3d.js'),P=await import('/src/jogo/piloto3d.js'); if(!G.GENTE.on){ await P.abreCapacete(); await G.abreGente(r,0); } const o=P.motoqueiro(q,id),f=a=>{ const b=new Uint8Array(new Float32Array(a).buffer); let s=''; for(let i=0;i<b.length;i+=30000) s+=String.fromCharCode(...b.subarray(i,i+30000)); return btoa(s); }; return [f(o.attributes.position.array),f(o.attributes.normal.array),f(o.attributes.uvg.array),f(o.index.array)]; }''',[gu,q['pil']]); P,N,U,I=[np.frombuffer(base64.b64decode(x),'f4') for x in r]
                P,N,U,I=P.reshape(-1,3).copy(),N.reshape(-1,3).copy(),U.reshape(-1,3),I.astype('i4').reshape(-1,3); K=np.zeros((len(P),6),'f4'); K[:,4]=.8; h=lambda c:(np.array([int(c[i:i+2],16) for i in(1,3,5)])/255)**2.2
                for z in np.unique(np.round(U[:,2])):
                    m=np.round(U[:,2])==z
                    if z<0: K[m]=[*(h(q.get('cap','#101012')) if z>-1.5 else [.01]*3),0,.18 if z>-1.5 else .06 if z>-2.5 else .6,0]
                    else: a=np.asarray(Image.open(f'/home/claude/coroa/recursos/gente/g{int(z):03d}.webp').convert('RGB').resize((256,256),Image.BOX)).astype('f4')/255; K[m,:3]=a[(U[m,1]%1*255).astype(int),(U[m,0]%1*255).astype(int)]**2.2
                if q.get('bau'): # caixa de entrega nas costas do banco
                    x0,z0,y0=gu.get('x0',0),gu['zb']-.44,gu['banco']+.06; o_=len(P); V=[];NN=[];II=[]; e=np.array([.22,.21,.21]); c=np.array([x0,y0+.23,z0])
                    for ax in range(3):
                        for sg in(1,-1):
                            n=np.zeros(3); n[ax]=sg; u=np.zeros(3); u[(ax+1)%3]=1; w=np.cross(n,u); k=len(V); V+=[c+e*(n+a*u+b_*w) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]; NN+=[n]*4; II+=[[k,k+1,k+2],[k,k+2,k+3]]
                    P=np.r_[P,np.array(V,'f4')]; N=np.r_[N,np.array(NN,'f4')]; I=np.r_[I,np.array(II)+o_]; K=np.r_[K,np.tile(np.array([*h(q['bau']),0,.6,0],'f4'),(len(V),1))]
                A=ao(P[I].reshape(-1,9),np.concatenate([P+N*.004,N],1),32,.8,.004); PIL[q['k']]=(P,N,A,K,I.astype('u4'))
    finally: s.kill()
def junto(d,cap): # piloto de longe: cada pedaço (cabeça, corpo, caixa) perde na mesma proporção, sem sumir
    P,N,A,K,I=d; f=fecha(P,N,A,K,I); P,N,A,K,I=f; at=np.ascontiguousarray(np.concatenate([N,K[:,:3]],1).astype('f4')); e=.006; w=np.array([.004]*3+[.03]*3,'f4'); PP=np.ascontiguousarray(P.astype('f4')); R=np.ascontiguousarray(I.reshape(-1))
    for _ in range(18):
        q=mo.simp(R,PP,at,w,e,mo.ABS|mo.PERM).reshape(-1,3)
        if len(q)<=cap: break
        e*=1.2
    return P,N,A,K,q
def moto(q,capP=7000,capL=2400):
    J,G=abre(q['id']); pv=J['pivos']; F=G.get('rodaF'); T=G.get('rodaT'); R=[[*pv['rodaF'],J['p']['R'],0,0],[*pv['rodaT'],J['p'].get('RT',J['p']['R']),1,0]]; g0=np.array(pv['garfo']); l=[G['corpo']]
    if 'garfo' in G: x=G['garfo']; l.append((x[0]+g0,*x[1:]))
    def une(l): o=np.cumsum([0]+[len(x[0]) for x in l]); return [np.concatenate([x[j] for x in l]) for j in range(4)]+[np.concatenate([x[4]+o[k] for k,x in enumerate(l)])]
    C_=une(l); pi=PIL[q['k']]; ra=[(x[0]+np.array(r[:3]),*x[1:]) for x,r in((F,R[0]),(T,R[1]))]; ob=np.concatenate([x[0][x[4]].reshape(-1,9) for x in ra]+[pi[0][pi[4]].reshape(-1,9)]); C_[4]=C_[4][visivel(C_[4],C_[0],ob)]; B=fecha(*C_); Bp,_=reduz(B,capP,.002); Bl=casca(Bp,int(capL*.6),h=.017,fecho=1.4); pl=junto(pi,int(capL*.45)); wp=[];wl=[]
    for x in ra: y=fecha(*x); a,_=reduz(y,900,.002,.006,.02); b,_=reduz(a,130,.02,.002,.02); wp.append(a); wl.append(b)
    def tudo(b,p_,ws):
        l=[une([b,p_]),*ws]; return une(l),np.concatenate([np.full(len(x[0]),k,'i1') for k,x in enumerate(l)])
    J['rodas']=R; return J,[tudo(Bp,pi,wp),tudo(Bl,pl,wl)],[len(Bp[4]),len(pi[4]),len(Bl[4]),len(pl[4])]
if __name__=='__main__':
    L=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/trafego.json')); so=sys.argv[1:]; os.makedirs(SA,exist_ok=True); bl=[]; o=0; S=[]; L=[q for q in L if not so or q['id'] in so]; pilotos([q for q in L if q['t']=='moto'])
    for q in L:
        if so and q['id'] not in so: continue
        J,D,n=moto(q) if q['t']=='moto' else carro(q['id'],q.get('p',18000),q.get('l',2200),miolo=q.get('miolo')); nn=[]
        for d,w in D:
            a,b,nv,ni,c=empac(d,w); nn.append([nv,ni,o,len(a),o+len(a),len(b),c]); bl+=[a,b]; o+=len(a)+len(b)
        S.append(dict(id=q['id'],k=q['k'],t=q['t'],w=q.get('w',1),L=J['p']['L'],W=J['p']['W'],H=J['p']['H'],wb=J['p']['wb'],R=J['p']['R'],rodas=[[round(y,4) for y in x[:4]] for x in J['rodas']],n=nn,**({'cor':q['cor']} if 'cor' in q else {}))); print(q['k'],n,o)
    open(SA+'malhas.bin','wb').write(b''.join(bytes(x) for x in bl)); json.dump(S,open(SA+'lista.json','w'),separators=(',',':')); print('total %.2f MB'%(o/1e6))
