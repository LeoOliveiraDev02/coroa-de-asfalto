# capacete.py: capacete livre (BasedOptimal, CC BY) reduzido: posição, normal e tipo (0 casco, 1 viseira, 2 preto)
import sys,json,numpy as np; sys.path.insert(0,'/home/claude/real/auto'); import glb,mo
pr,MS,_=glb.abre('/home/claude/modelos/glb/02cc6c3b.glb'); P=[];N=[];K=[];I=[];o=0
for p in pr:
    n=MS[p['m']]['n']; P.append(p['P']); N.append(p['N']); K.append(np.full(len(p['P']),0 if n=='blinn1' else 1 if n=='blinn2' else 2)); I.append(p['I']+o); o+=len(p['P'])
P=np.concatenate(P); N=np.concatenate(N); K=np.concatenate(K); I=np.concatenate(I); a,b=P[I].reshape(-1,3).min(0),P[I].reshape(-1,3).max(0); e=.265/(b[0]-a[0]); P=(P-(a+b)/2)*e; print('medida',(b-a)*e)
h=np.concatenate([np.round(P*4000),np.round(N*4),K[:,None]],1).astype('i8'); _,i1,inv=np.unique(h,axis=0,return_index=True,return_inverse=True); I=inv.reshape(-1)[I]; P,N,K=P[i1].astype('f4'),N[i1].astype('f4'),K[i1]; at=np.ascontiguousarray(np.c_[N,K].astype('f4')); l=[]
for k,c in((0,1300),(1,160),(2,240)):
    t=np.ascontiguousarray(I[K[I[:,0]]==k].reshape(-1).astype('u4')); e=.001
    for _ in range(24):
        r=mo.simp(t,P,at,np.array([.002]*3+[.1],'f4'),e)
        if len(r)//3<=c: break
        e*=1.3
    l.append(r)
I=np.concatenate(l); u,inv=np.unique(I,return_inverse=True); print(len(u),len(I)//3); json.dump(dict(P=[round(float(x),4) for x in P[u].reshape(-1)],N=[round(float(x),2) for x in N[u].reshape(-1)],K=K[u].tolist(),I=inv.reshape(-1).tolist()),open('/home/claude/coroa/recursos/gente/capacete.json','w'),separators=(',',':'))
