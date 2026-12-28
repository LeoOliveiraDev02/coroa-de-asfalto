# tira.py: tira emblemas e letreiros de marca que são relevo na malha, nos três níveis, e marca onde entra a coroa do jogo. Lista em tira.json (rodar depois do auto.py e do marcas.py)
# só sai peça solta que cabe inteira na caixa; com corta:1 sai qualquer triângulo dela (usar onde a coroa cobre)
# caixas: [lado, x0, x1, y0, y1, fundo]; lado F frente, T traseira; fundo = quanto a caixa entra a partir da ponta do carro. coroa: [lado, x, y, raio]. teto: corta tudo acima. rosa: lanterna magenta vira vermelha. tampa: [lado, x0, x1, y0, y1] põe um remendo da cor da lataria
import sys,os,json,math,ctypes as C,numpy as np
D_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D_); import mo
R=D_+'/../../recursos/real/'; Q=json.load(open(D_+'/tira.json')); so=sys.argv[1:]
dv=mo.f('meshopt_decodeVertexBuffer',C.c_int,mo.V,mo.S,mo.S,mo.V,mo.S); di=mo.f('meshopt_decodeIndexBuffer',C.c_int,mo.V,mo.S,mo.S,mo.V,mo.S)
def dec(B,o,l,n,s): v=np.empty(n*s,'u1'); b=np.ascontiguousarray(B[o:o+l]); assert dv(mo.p(v),n,s,mo.p(b),l)==0; return v
def pecas(t): # número da peça solta de cada triângulo
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,w=np.unique(np.round(t.reshape(-1,3)*4000).astype('i8')@np.array([1,1<<20,1<<40]),return_inverse=True); w=w.reshape(-1,3); n=w.max()+1; return connected_components(coo_matrix((np.ones(len(w)*2,'i1'),(np.r_[w[:,0],w[:,1]],np.r_[w[:,1],w[:,2]])),(n,n)),directed=False)[1][w[:,0]]
def topo(t,la,x,y): # z da superfície mais de fora nesse ponto
    a,b,c=t[:,0,:2],t[:,1,:2],t[:,2,:2]; w=lambda u,v_:(v_[:,0]-u[:,0])*(y-u[:,1])-(v_[:,1]-u[:,1])*(x-u[:,0]); e=np.stack([w(b,c),w(c,a),w(a,b)],1); k=((e>=0).all(1)|(e<=0).all(1))&(np.abs(e.sum(1))>1e-10); z=(e[k]*t[k][:,:,2]).sum(1)/e[k].sum(1); z=z[z>0] if la=='F' else z[z<0]; return None if not len(z) else z.max() if la=='F' else z.min()
for id,q in Q.items():
    if so and id not in so: continue
    d=R+id+'/'; J=json.load(open(d+'malha.json')); L=J['p']['L']; sup=[]; tir=[0,0,0]
    for nv in range(3):
        f=d+f'n{nv}.bin'
        if not os.path.exists(f): continue
        B=np.fromfile(f,'u1'); novo=bytearray()
        def poe(b):
            novo.extend(b'\0'*(-len(novo)%4)); o=len(novo); novo.extend(b); return o
        for p in J['partes']:
            n=p['n'][nv]
            if not n: continue
            nn,ni,oV,lV,oI,lI,oX,lX,cx,cy,cz,s=n[:12]; v=dec(B,oV,lV,nn,20).view('<i2').reshape(-1,10); I=np.empty(ni,'u4'); b=np.ascontiguousarray(B[oI:oI+lI]); assert di(mo.p(I),ni,4,mo.p(b),lI)==0; P=v[:,:3]/32767*s+[cx,cy,cz]; T=I.reshape(-1,3); fica=np.ones(len(T),bool)
            if p['no'] in('corpo',) or p['no'].startswith('porta'):
                t=P[T]
                for c in q.get('caixas',[]):
                    la,x0,x1,y0,y1=c[:5]; fu=c[5] if len(c)>5 else .45; z=t[:,:,2]; ok=(z>L/2-fu) if la=='F' else (z<-L/2+fu); dc=(ok&(t[:,:,0]>=x0)&(t[:,:,0]<=x1)&(t[:,:,1]>=y0)&(t[:,:,1]<=y1)).all(1)
                    if dc.any() and not q.get('corta'): il=pecas(t); gx,gy=(x1-x0)*.35,(y1-y0)*.35; gr=((t[:,:,0]>=x0-gx)&(t[:,:,0]<=x1+gx)&(t[:,:,1]>=y0-gy)&(t[:,:,1]<=y1+gy)).all(1); fo=np.bincount(il,~gr)>0; de=np.bincount(il,dc)/np.bincount(il); dc=(~fo[il]&(de[il]>.3))|(fo[il]&(de[il]>.45)&dc)
                    fica&=~dc
                if 'teto' in q: fica&=~(t[:,:,1]>q['teto']).any(1)
                if nv==0: sup.append(t[fica])
            X=None
            if oX>=0:
                X=dec(B,oX,lX,nn,8).reshape(-1,8)
                if q.get('rosa'): m=(X[:,0]>150)&(X[:,1]<130)&(X[:,2]>110); X[m,:3]=(118,8,6); X[m,6]=2; tir[nv]+=int(m.sum()) if nv==0 else 0
            tir[nv]+=int((~fica).sum()); I=np.ascontiguousarray(T[fica].reshape(-1)); us=np.unique(I)
            if not fica.all() and len(us): # reaperta a caixa do que sobrou, para não perder precisão
                rm=np.zeros(nn,'u4'); rm[us]=np.arange(len(us)); I=rm[I].astype('u4'); v=np.ascontiguousarray(v[us].copy()); P=P[us]; a,b_=P.min(0),P.max(0); c=(a+b_)/2; s2=float((b_-a).max()/2)
                if s2<s*.8: v[:,:3]=np.clip(np.round((P-c)/s2*32767),-32767,32767); cx,cy,cz,s=[round(float(k),6) for k in(*c,s2)]
                nn=len(us); X=None if X is None else np.ascontiguousarray(X[us])
            if q.get('tampa') and p['mat']=='tinta' and p['no']=='corpo':
                tt=P[I.reshape(-1,3)]
                for la,x0,x1,y0,y1 in q['tampa']:
                    zz=[[topo(tt,la,x_,y_) for x_ in(x0,x1)] for y_ in(y0,y1)]; sg=1 if la=='F' else -1; pp=np.array([[x0,y0,zz[0][0]],[x1,y0,zz[0][1]],[x1,y1,zz[1][1]],[x0,y1,zz[1][0]]],float); nr=np.cross(pp[1]-pp[0],pp[3]-pp[0]); nr/=np.linalg.norm(nr); nr*=1 if nr[2]*sg>0 or nr[1]>.5 else -1; pp+=nr*q.get('alto',.004); w4=np.repeat(v[I[:1]],4,0); w4[:,:3]=np.clip(np.round((pp-[cx,cy,cz])/s*32767),-32767,32767); w4[:,3]=32767; w4[:,4:7]=np.round(nr*32767); I=np.r_[I,np.array([0,1,2,0,2,3] if sg>0 else [0,2,1,0,3,2],'u4')+nn].astype('u4'); v=np.r_[v,w4]; nn+=4; X=None if X is None else np.r_[X,np.repeat(X[:1],4,0)]
            bv=mo.encV(np.ascontiguousarray(v),nn,20); bi=mo.encI(np.ascontiguousarray(I),nn); n[0],n[1]=nn,len(I); n[2]=poe(bv); n[3]=len(bv); n[4]=poe(bi); n[5]=len(bi); n[8:12]=[cx,cy,cz,s]
            if X is not None: bx=mo.encV(np.ascontiguousarray(X),nn,8); n[6]=poe(bx); n[7]=len(bx)
        open(f,'wb').write(bytes(novo))
    if 'teto' in q: J['p']['H']=round(float(max(t[:,:,1].max() for t in sup if len(t))),3)
    if q.get('coroa'):
        t=np.concatenate(sup); J['embs']=[]
        for la,x,y,r in q['coroa']:
            pt=[(math.cos(a_)*r*1.12,math.sin(a_)*r*1.12) for a_ in np.arange(12)/12*2*math.pi]; g=[(dx,dy,topo(t,la,x+dx,y+dy)) for dx,dy in pt]; g=np.array([k for k in g if k[2] is not None])
            if len(g)<6: print('  sem superfície',id,la,x,y); continue
            m=np.abs(g[:,2]-np.median(g[:,2]))<r*1.6; g=g[m]; A_=np.c_[np.ones(len(g)),g[:,1]]; (z0,bz),*_=np.linalg.lstsq(A_,g[:,2],rcond=None); sg=1 if la=='F' else -1; z0+=max(0,(sg*(g[:,2]-A_@[z0,bz])).max())*sg*.8; J['embs'].append([x,y,round(float(z0+sg*.004),4),r,round(float(math.atan(bz)),3)])
    json.dump(J,open(d+'malha.json','w'),separators=(',',':')); print(id,'triângulos tirados',tir,'coroas',J.get('embs'),'H',J['p']['H'],flush=True)
