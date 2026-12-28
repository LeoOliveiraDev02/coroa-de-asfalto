# niveis.py [ids...]: refaz o nível 2 (rivais e polícia) a partir do nível 0 já pronto, com teto de erro na lataria e nas rodas. NV=1 refaz o nível 1
import sys,json,os,numpy as np,ctypes as C
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mo
R0='/home/claude/coroa/recursos/real/'; ALVO=int(os.environ.get('NV','2')); L=mo.L; V=C.c_void_p; S=C.c_size_t
def f(n,*a): g=getattr(L,n); g.restype=C.c_int; g.argtypes=a; return g
dv=f('meshopt_decodeVertexBuffer',V,S,S,V,S); di=f('meshopt_decodeIndexBuffer',V,S,S,V,S); p=lambda a:a.ctypes.data_as(V)
CAP={1:230000,2:64000}[ALVO]; E={1:(.0004,.0010,.0006,.0015,.0012,.004),2:(.0016,.0034,.0022,.0040,.0042,.013)}[ALVO]
def le(pasta,J,nv):
    B=np.frombuffer(open(f'{R0}{pasta}/n{nv}.bin','rb').read(),'u1'); out=[]
    for q in J['partes']:
        n=q['n'][nv]
        if not n: continue
        nve,ni,a,b,c,e,x,g,*r=n; v=np.empty((nve,20),'u1'); i=np.empty(ni,'u4'); sb=lambda o,t:np.ascontiguousarray(B[o:o+t]); q1,q2=sb(a,b),sb(c,e); assert dv(p(v),nve,20,p(q1),b)==0 and di(p(i),ni,4,p(q2),e)==0
        X=None
        if x>=0: X=np.empty((nve,8),'u1'); q3=sb(x,g); assert dv(p(X),nve,8,p(q3),g)==0
        w=v.view('<i2').reshape(nve,10); cx,cy,cz,s,uc,vc,us=r; P=(w[:,:3]/32767*s+[cx,cy,cz]).astype('f4'); out.append(dict(q=q,V=w,X=X,I=i,P=np.ascontiguousarray(P),A=np.clip(w[:,3]/32767,0,1).astype('f4'),N=(w[:,4:7]/32767).astype('f4'),U=((w[:,8:10]/32767)*us+[uc,vc]).astype('f4')))
    return out
def pedacos(o): # lisos e vidros: um pedaço por cor, para não misturar material
    if o['X'] is None: return [o['I']]
    k=np.unique(o['X'].astype('u8')@(256**np.arange(8,dtype='u8')),return_inverse=True)[1].reshape(-1)[o['I'][::3]]; T=o['I'].reshape(-1,3); return [np.ascontiguousarray(T[k==j].reshape(-1)) for j in np.unique(k)]
def reduz(o,I,e,wn):
    u,inv=np.unique(I,return_inverse=True); P=np.ascontiguousarray(o['P'][u]); tx=o['q']['mat'] not in('tinta','lisos','vidros','paralama'); A=np.ascontiguousarray(np.concatenate([o['N'][u],o['A'][u][:,None],o['U'][u]],1).astype('f4')); w=np.array([wn,wn,wn,.004,.02*tx,.02*tx],'f4'); return u[mo.simp(np.ascontiguousarray(inv.reshape(-1).astype('u4')),P,A,w,float(e))].astype('u4')
def faz(pasta):
    J=json.load(open(f'{R0}{pasta}/malha.json'))
    if J.get('v')!=2 or J.get('moto'): return
    O=le(pasta,J,0); mult=lambda no:(sum(1 for r in J['rodas'] if r[4]==int(no[4])) if no.startswith('roda') else 1); ant=sum(len(o['I'])//3*mult(o['q']['no']) for o in le(pasta,J,ALVO)); pc=[]
    for o in O:
        for I in pedacos(o):
            if o['q']['mat']=='placa': pc.append((o,I,3)); continue
            roda=o['q']['no'].startswith('roda') or o['q']['no'].startswith('pinca'); vm=float(np.quantile(o['A'][I],.7)); pc.append((o,I,0 if o['q']['mat'] in('tinta','paralama') and not roda else 0 if not roda and vm>.45 and len(I)>1500 else 1 if roda else 2 if vm>.12 else 4))
    # peça que não reduz porque cada triângulo tem vértices próprios: solda pela posição (só rodas e miúdos)
    for z,(o,I,t) in enumerate(pc):
        if t in(0,3) or len(I)<3000 or o['q']['mat'] not in('tinta','lisos','vidros','paralama'): continue
        if len(reduz(o,I,E[2]*2,.02))<len(I)*.45: continue
        u,inv=np.unique(I,return_inverse=True); _,pr,iv=np.unique(np.round(o['P'][u]*20000).astype('i8')@np.array([1,1<<21,1<<42]),return_index=True,return_inverse=True); J2=u[pr[iv.reshape(-1)]][inv.reshape(-1)].reshape(-1,3); J2=J2[(J2[:,0]!=J2[:,1])&(J2[:,1]!=J2[:,2])&(J2[:,0]!=J2[:,2])]; pc[z]=(o,np.ascontiguousarray(J2.reshape(-1).astype('u4')),t)
    k=1.; G=1.
    for _ in range(9):
        R=[]
        for o,I,t in pc:
            if t==3: R.append(I); continue
            e=min(E[0]*k,E[1]*G**.4) if t==0 else min(E[2]*k,E[3]*G) if t==1 else min(E[4]*k,E[5]) if t==2 else E[4]*2.6*k; R.append(reduz(o,I,e,.05 if t==0 else .02))
        n=sum(len(d)//3*mult(o['q']['no']) for d,(o,_,_) in zip(R,pc))
        if n<=CAP: break
        k*=1.45
    B=b''
    for q in J['partes']: 
        ds=[d for d,(o,_,_) in zip(R,pc) if o['q'] is q]; o=next((o for o in O if o['q'] is q),None)
        if o is None or not sum(map(len,ds)): q['n'][ALVO]=None; continue
        d=np.concatenate(ds).astype('u4'); d=mo.cache(np.ascontiguousarray(d),len(o['P'])); rm,nn=mo.fetch(d,len(o['P'])); d=np.ascontiguousarray(rm[d].astype('u4')); ok=rm!=0xffffffff; v=np.empty((nn,10),'<i2'); v[rm[ok]]=o['V'][ok]; c=[mo.encV(np.ascontiguousarray(v),nn,20),mo.encI(d,nn)]
        if o['X'] is not None: x=np.empty((nn,8),'u1'); x[rm[ok]]=o['X'][ok]; c.append(mo.encV(np.ascontiguousarray(x),nn,8))
        l=[]
        for z in c: l+=[len(B),len(z)]; B+=z
        q['n'][ALVO]=[nn,len(d),*l[:4],*(l[4:] or [-1,0]),*q['n'][0][8:]]
    open(f'{R0}{pasta}/n{ALVO}.bin','wb').write(B); json.dump(J,open(f'{R0}{pasta}/malha.json','w'),separators=(',',':')); print(pasta,'antes',ant,'agora',n,'x%.2f'%k,'%.2f MB'%(len(B)/1e6),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:] or sorted(os.listdir(R0)): 
        if os.path.exists(f'{R0}{n}/malha.json'): faz(n)
