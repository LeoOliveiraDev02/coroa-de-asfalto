# porta.py: o cupê fd8d342b veio com a porta do carona aberta. Tira a porta aberta, espelha a do outro lado e põe o carro de novo no centro (rodar uma vez, depois do auto.py)
import sys,json,os,numpy as np; from PIL import Image
D_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D_); id='fd8d342b'
src=open(D_+'/tira.py').read(); exec(src[:src.index('for id,q in Q.items()')])
d=R+id+'/'; J=json.load(open(d+'malha.json'))
if J.get('porta'): sys.exit('já está fechada')
xs=[r[0] for r in J['rodas']]; X0=(max(xs)+min(xs))/2; W=1.96
for nv in range(3):
    B=np.fromfile(d+f'n{nv}.bin','u1'); novo=bytearray(); dados=[]; saem=[]
    def poe(b): novo.extend(b'\0'*(-len(novo)%4)); o=len(novo); novo.extend(b); return o
    for p in J['partes']:
        n=p['n'][nv]
        if not n: dados.append(None); continue
        nn,ni,oV,lV,oI,lI,oX,lX,cx,cy,cz,s=n[:12]; v=dec(B,oV,lV,nn,20).view('<i2').reshape(-1,10).copy(); I=np.empty(ni,'u4'); b=np.ascontiguousarray(B[oI:oI+lI]); assert di(mo.p(I),ni,4,mo.p(b),lI)==0; X=dec(B,oX,lX,nn,8).reshape(-1,8).copy() if oX>=0 else None; P=v[:,:3]/32767*s+[cx,cy,cz]; T=I.reshape(-1,3)
        if p['no']=='corpo':
            t=P[T]; il=pecas(t); ab=np.array([np.r_[t[il==g].reshape(-1,3).min(0),t[il==g].reshape(-1,3).max(0),(il==g).sum()] for g in range(il.max()+1)]); ce=(ab[:,0]+ab[:,3])/2
            ret=(ab[:,2]<-.9)&(ab[:,5]>.6); fora=(ab[:,0]<X0-1.0)&~ret; esp=(ab[:,1]>.88)&(ab[:,2]>.2)&(ab[:,0]>X0-1.12)&(ab[:,3]-ab[:,0]<.3)&(ab[:,4]<1.06); fora&=~esp
            # o par de cada peça da porta: mesma altura do outro lado
            par=[]
            for g in np.where(fora)[0]:
                k=[h for h in range(len(ab)) if ce[h]>X0+.45 and h not in par and abs(ab[h,1]-ab[g,1])<.02 and abs(ab[h,4]-ab[g,4])<.02 and .6<ab[h,6]/ab[g,6]<1.7]
                if k: par.append(min(k,key=lambda h:abs(ab[h,6]-ab[g,6])))
                print('  ',nv,p['mat'],'aberta',ab[g].round(2).tolist(),'par',ab[par[-1]].round(2).tolist() if k else None)
            f=fora[il]; m=np.isin(il,par); Tm=T[m]; us=np.unique(Tm); rm=np.zeros(nn,'u4'); rm[us]=np.arange(len(us))+nn; Pm=P[us]*[-1,1,1]+[2*X0,0,0]; vm=v[us].copy(); vm[:,4]*=-1; P=np.r_[P,Pm]; v=np.r_[v,vm]; X=None if X is None else np.r_[X,X[us]]; T=np.r_[T[~f],rm[Tm][:,::-1]].astype('u4'); us=np.unique(T); rm=np.zeros(len(P),'u4'); rm[us]=np.arange(len(us)); T=rm[T].astype('u4'); P=P[us]-[X0,0,0]; v=np.ascontiguousarray(v[us]); X=None if X is None else np.ascontiguousarray(X[us]); a,b=P.min(0),P.max(0); c=(a+b)/2; s=float((b-a).max()/2); v[:,:3]=np.clip(np.round((P-c)/s*32767),-32767,32767); cx,cy,cz=c; nn=len(us)
        I=np.ascontiguousarray(T.reshape(-1).astype('u4')); bv=mo.encV(np.ascontiguousarray(v),nn,20); bi=mo.encI(I,nn); n[0],n[1]=nn,len(I); n[2]=poe(bv); n[3]=len(bv); n[4]=poe(bi); n[5]=len(bi); n[8:12]=[round(float(k),6) for k in(cx,cy,cz,s)]
        if X is not None: bx=mo.encV(X,nn,8); n[6]=poe(bx); n[7]=len(bx)
    open(d+f'n{nv}.bin','wb').write(bytes(novo))
for r in J['rodas']: r[0]=round(r[0]-X0,4)
J['p']['W']=W; J['porta']=1; json.dump(J,open(d+'malha.json','w'),separators=(',',':'))
a=np.asarray(Image.open(d+'chao.webp')).copy(); k=int(round(X0/(2*J['chao'][0])*a.shape[1])); a=np.concatenate([a[:,k:],np.repeat(a[:,-1:],k,1)],1); m=a.shape[1]//2; a[:,:m]=a[:,m:2*m][:,::-1]; Image.fromarray(a).save(d+'chao.webp',quality=90,method=5) # sombra: centraliza e espelha o lado bom
