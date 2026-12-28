# pred.py id: prédio de verdade -> malha leve (perto e longe) + um quadro 2048 com cor, sombra e máscara de janela
import sys,json,re,os,math,ctypes as C,subprocess,numpy as np,time
sys.path.insert(0,'/home/claude/real/auto'); import glb,mo,xatlas; from PIL import Image; import cv2; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
A='/home/claude/pred/'; u=sys.argv[1]; R=json.load(open(A+'pred.json'))[u]; T0=time.time(); pr,MS,img=glb.abre(A+f'glb/{u}.glb'); fora=re.compile(R.get('fora','(?!)'),re.I); pr=[p for p in pr if len(p['I']) and not fora.search(p['no']+' '+MS[p['m']]['n'])]
g=R.get('f',0)*math.pi/2; c,s=math.cos(-g),math.sin(-g); G=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f4')
for p in pr: p['P']=p['P']@G.T; p['N']=None if p['N'] is None else p['N']@G.T
o=np.cumsum([0]+[len(p['P']) for p in pr]); P=np.concatenate([p['P'] for p in pr]); U=np.concatenate([p['U'] for p in pr]); I=np.concatenate([p['I']+o[i] for i,p in enumerate(pr)]); M=np.concatenate([np.full(len(p['I']),p['m'] if p['m']>=0 else len(MS)-1) for p in pr])
def ilhas(P,I):
    _,w=np.unique(np.round((P-P.min(0))/(P.max(0)-P.min(0)).max()*200000).astype('i8')@np.array([1,1<<20,1<<40]),return_inverse=True); W=w.reshape(-1)[I]; n=W.max()+1; l=connected_components(coo_matrix((np.ones(len(W)*2,'i1'),(np.r_[W[:,0],W[:,1]],np.r_[W[:,1],W[:,2]])),(n,n)),directed=False)[1][W[:,0]]; return np.unique(l,return_inverse=True)[1].reshape(-1)
# tira calçada, chão e objetos soltos em volta
for _ in range(3):
    il=ilhas(P,I); n=il.max()+1; q=P[I]; mn=np.full((n,3),9e9); mx=-mn; np.minimum.at(mn,il,q.min(1)); np.maximum.at(mx,il,q.max(1)); a,b=mn.min(0),mx.max(0); H=b[1]-a[1]; e=mx-mn
    ch=(e[:,1]<.03*H)&(e[:,0]*e[:,2]>.45*(b[0]-a[0])*(b[2]-a[2]))&(mn[:,1]<a[1]+.08*H)
    if R.get('solto',1): mai=np.argsort(-(e.prod(1)))[0]; vol=e[:,1]>.35*H; ca,cb=mn[vol].min(0) if vol.any() else a,mx[vol].max(0) if vol.any() else b; me=(cb-ca)*.04; ch|=((mn[:,0]>cb[0]+me[0])|(mx[:,0]<ca[0]-me[0])|(mn[:,2]>cb[2]+me[2])|(mx[:,2]<ca[2]-me[2]))
    if not ch.any(): break
    k=~ch[il]; I,M=I[k],M[k]
# rampa de calçada: corta o que passa do corpo na base
q=P[I]; a,b=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0); H=R['H']; E=H/(b[1]-a[1]); up=q.reshape(-1,3) if R.get('todo') else q[(q[:,:,1].max(1)>a[1]+.25*(b[1]-a[1]))].reshape(-1,3); lo,hi=np.quantile(up,.004,0),np.quantile(up,.996,0); mg=(hi-lo)*R.get('mg',.05); k=(q[:,:,0].mean(1)>lo[0]-mg[0])&(q[:,:,0].mean(1)<hi[0]+mg[0])&(q[:,:,2].mean(1)>lo[2]-mg[2])&(q[:,:,2].mean(1)<hi[2]+mg[2]); I,M=I[k],M[k]
P=((P-[(lo[0]+hi[0])/2,a[1],(lo[2]+hi[2])/2])*E).astype('f4'); lar=float((hi-lo)[0]*E); pro=float((hi-lo)[2]*E); mt=sorted(set(M.tolist())); n0=len(I)
def reduz(cap,e0,trava=1):
    e=e0
    for _ in range(12):
        r=[]
        for m in mt:
            t=I[M==m]; v,inv=np.unique(t.reshape(-1),return_inverse=True); at=np.ascontiguousarray(U[v]); uv=MS[m]['tc'] is not None; ix=mo.simp(inv.reshape(-1).astype('u4'),np.ascontiguousarray(P[v]),at,np.array([.25*uv,.25*uv],'f4'),e,4 if R.get('semp') else 12); r.append((m,v[ix.reshape(-1,3)]))
        n=sum(len(x[1]) for x in r)
        if n<=cap or e*1.6>R.get('emax',.3): break # erro com teto: acima disso a redução abre buraco na parede
        e*=1.6
    return r,e
r,e=reduz(R.get('n',5200),.01); I2=np.concatenate([x[1] for x in r]); M2=np.concatenate([np.full(len(x[1]),x[0]) for x in r])
q=P[I2]; nf=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); ar=np.linalg.norm(nf,axis=1); k=ar>1e-7; I2,M2,q,nf=I2[k],M2[k],q[k],(nf[k]/ar[k][:,None]).astype('f4')
# atlas novo: solda por posição para as cartas ficarem grandes
_,i1,w=np.unique(np.round(q.reshape(-1,3)*500).astype('i8')@np.array([1,1<<20,1<<40]),return_index=True,return_inverse=True); at=xatlas.Atlas(); at.add_mesh(q.reshape(-1,3)[i1],w.reshape(-1,3).astype('u4')); co=xatlas.ChartOptions(); co.max_cost=3.; po=xatlas.PackOptions(); S=2048; po.resolution=S; po.padding=3; po.bilinear=True; po.create_image=False; at.generate(co,po); vm,ix,uvn=at[0]; esc=1.
if at.atlas_count>1 or max(at.width,at.height)>S:   # não coube numa folha: diminui a densidade até caber
    tpu=at.texels_per_unit
    for _ in range(60):
        tpu*=.93; at=xatlas.Atlas(); at.add_mesh(q.reshape(-1,3)[i1],w.reshape(-1,3).astype('u4')); po.texels_per_unit=tpu; at.generate(co,po); 
        if at.atlas_count==1 and max(at.width,at.height)<=S: break
    vm,ix,uvn=at[0]
uvn=uvn*[at.width/S,at.height/S]; pv=q.reshape(-1,3)[i1][vm]; f3=ix.astype('i8'); q3=pv[f3]; nn=np.cross(q3[:,1]-q3[:,0],q3[:,2]-q3[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; uo=U[I2].reshape(-1,6)
# xatlas mantém a ordem dos triângulos
L=C.CDLL(A+'ras.so'); im={}; nm=len(mt); tx=(C.c_void_p*nm)(); tw=np.zeros(nm,'i4'); th=tw.copy(); fat=np.zeros((nm,5),'f4'); JN=re.compile(r'glass|window|vidro|vitre|janela|fenster|verre',re.I); seg=[]
for i,m in enumerate(mt):
    k=MS[m]; fat[i,:3]=np.clip(k['c'][:3],0,1); fat[i,:3]=np.where(fat[i,:3]<=.0031308,fat[i,:3]*12.92,1.055*fat[i,:3]**(1/2.4)-.055); fat[i,4]=1 if JN.search(k['n']) or k['tr']>.2 or (k['am']=='BLEND' and k['c'][3]<.9) else 0
    if k['tc']:
        z=im.setdefault(k['tc'][0],None); z=np.ascontiguousarray(np.asarray(img(k['tc'][0]).convert('RGBA'))) if z is None else z; im[k['tc'][0]]=z; tx[i]=z.ctypes.data; th[i],tw[i]=z.shape[:2]
        if k['tc'][1]!=(1,1) or k['tc'][2]!=(0,0): uo[M2==m]=(uo[M2==m].reshape(-1,2)*np.array(k['tc'][1])+np.array(k['tc'][2])).reshape(-1,6)
    else: tx[i]=None
    if fat[i,4] and not k['tc']: fat[i,:3]=[.13,.17,.21]
p_=lambda a:a.ctypes.data_as(C.c_void_p); cor=np.zeros((S,S,3),'u1'); ok=np.zeros((S,S),'u1'); PP=np.zeros((S,S,3),'f4'); NN=PP.copy(); msk=ok.copy(); un=np.ascontiguousarray(uvn[f3].reshape(-1,6).astype('f4')); uo=np.ascontiguousarray(uo.astype('f4')); q3=np.ascontiguousarray(q3.astype('f4')); n3=np.ascontiguousarray(np.repeat(nn[:,None],3,1).astype('f4')); mi=np.array([mt.index(m) for m in M2],'i4'); L.pinta(len(f3),p_(un),p_(uo),p_(q3),p_(n3),p_(mi),nm,p_(fat),tx,p_(tw),p_(th),S,p_(cor),p_(ok),p_(PP),p_(NN),p_(msk))
# sombra: um ponto a cada 4 pixels
B=4; sel=np.zeros((S//B,S//B),bool); oy,ox=np.where(ok[1::B,1::B]>0); pts=np.concatenate([PP[1::B,1::B][oy,ox],NN[1::B,1::B][oy,ox]],1).astype('f4'); tr=np.concatenate([q3.reshape(-1,9),np.array([[-400,0,-400,400,0,-400,400,0,400],[-400,0,-400,400,0,400,-400,0,400]],'f4')]).astype('f4'); tr.tofile('/tmp/pt'); pts.tofile('/tmp/pp'); subprocess.run(['/home/claude/real/ao','/tmp/pt','/tmp/pp','/tmp/po','40','9','.03'],check=True,capture_output=True); ao=np.fromfile('/tmp/po','f4'); ia=np.zeros((S//B,S//B),'f4'); wa=ia.copy(); ia[oy,ox]=ao; wa[oy,ox]=1; ia=cv2.GaussianBlur(ia,(0,0),1.1)/np.maximum(cv2.GaussianBlur(wa,(0,0),1.1),1e-3); ia=cv2.resize(ia,(S,S),interpolation=cv2.INTER_LINEAR); sm=np.clip(.32+.68*ia**.8,0,1)
c_=cor.astype('f4')/255; gan=R.get('gan',1.); med=float((c_[ok>0]@[.3,.6,.1]).mean()); 
if med<.52: gan*=min(2.3,.54/max(.05,med))**.85
c_=np.clip(c_*gan,0,1); lu=c_@np.array([.3,.6,.1],'f4')
# janela: material de vidro, ou mancha escura e lisa numa parede em pé
par=(np.abs(NN[...,1])<.3)&(ok>0); lm=cv2.blur(lu,(61,61)); esc=(lu<np.minimum(R.get('lim',.23),np.maximum(lm,.30)*R.get('fat',.72)))&par; jz=np.where(msk>0,1.,cv2.morphologyEx(esc.astype('u1'),cv2.MORPH_OPEN,np.ones((5,5),'u1')).astype('f4')) if not R.get('semj') else (msk>0).astype('f4'); jz=cv2.morphologyEx(jz.astype('f4'),cv2.MORPH_CLOSE,np.ones((5,5),'u1'))
if R.get('borra'): # letreiro de marca real: vira faixa lisa
    y0,y1=R['borra']; k=(PP[...,1]>y0)&(PP[...,1]<y1)&(ok>0); c_[k]=np.median(c_[k],0)
out=np.dstack([(c_*sm[...,None]*255).astype('u1'),(cv2.GaussianBlur(jz,(0,0),.8)*255).clip(0,255).astype('u1')])
fz=(ok==0).astype('u1'); idx=cv2.distanceTransformWithLabels(fz,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1] if fz.any() else None
if idx is not None: y,x=np.where(fz==0); mapa=np.zeros(idx.max()+1,'i8'); mapa[idx[y,x]]=y*S+x; out=out.reshape(-1,4)[mapa[idx]].reshape(S,S,4)
os.makedirs(A+'saida',exist_ok=True); cv2.imwrite(A+f'saida/{u}.png',cv2.cvtColor(out,cv2.COLOR_RGBA2BGRA))
# longe: outra redução, no mesmo atlas
V=np.concatenate([pv,np.zeros_like(pv),uvn],1).astype('f4'); fn=f3.reshape(-1); vk=np.concatenate([fn[:,None].astype('f8'),np.round(np.repeat(nn,3,0)*20)],1); _,i1,inv=np.unique(vk,axis=0,return_index=True,return_inverse=True); V=np.concatenate([pv[fn[i1]],np.repeat(nn,3,0)[i1],uvn[fn[i1]]],1).astype('f4'); I3=inv.reshape(-1).astype('u4'); far=I3; e=.05
for _ in range(14):
    t_=mo.simp(I3,np.ascontiguousarray(V[:,:3]),np.ascontiguousarray(V[:,3:8]),np.array([.02,.02,.02,.5,.5],'f4'),e,4)
    if len(t_)//3<120: break
    far=t_
    if len(far)//3<=R.get('n2',900): break
    e*=1.5
def pac(I_): I_=mo.cache(np.ascontiguousarray(I_),len(V)); rm,n=mo.fetch(I_,len(V)); v=np.empty((n,8),'f4'); k=rm!=0xffffffff; v[rm[k]]=V[k]; return v,rm[I_].astype('u4')
np.savez(A+f'saida/{u}.npz',pV=pac(I3)[0],pI=pac(I3)[1],lV=pac(far)[0],lI=pac(far)[1]); json.dump(dict(w=round(lar,2),d=round(pro,2),h=H,t=R.get('t','c')),open(A+f'saida/{u}.json','w')); print(u,n0,'->',len(I3)//3,len(far)//3,'w %.1f d %.1f h %.1f'%(lar,pro,H),'folhas',at.atlas_count,at.width,at.height,'janela %.2f'%float(jz[par].mean() if par.any() else 0),'luz %.2f'%med,'%.0fs'%(time.time()-T0))
