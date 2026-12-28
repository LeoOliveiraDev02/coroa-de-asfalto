# buracos.py [ids]: compara a silhueta da malha reduzida com a original, pelos quatro lados. Mostra quanto da parede sumiu na redução
import sys,json,re,numpy as np; sys.path.insert(0,'/home/claude/real/auto'); import glb,cv2,math
D='/home/claude/pred/'; J=json.load(open(D+'pred.json'))
def cob(T,W,H,s):
    im=np.zeros((H,W),'u1'); p=np.round(np.stack([(T[...,0]*s+W/2),H-T[...,1]*s],-1)*8).astype('i4')
    for t in p: cv2.fillConvexPoly(im,t,1,shift=3)
    return im
for i,(u,R) in enumerate(J.items()):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    fora=re.compile(R.get('fora','(?!)'),re.I); pr,MS,_=glb.abre(D+f'glb/{u}.glb'); T=np.concatenate([p['P'][p['I']].reshape(-1,3,3) for p in pr if len(p['I']) and not fora.search(p['no']+' '+MS[p['m']]['n'])]); g=R.get('f',0)*math.pi/2; c,s=math.cos(-g),math.sin(-g); T=T@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T
    z=np.load(D+f'saida/{u}.npz'); Q=z['pV'][:,:3][z['pI'].reshape(-1,3)]; q=json.load(open(D+f'saida/{u}.json')); H=R['H']; mn,mx=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); e=H/(mx[1]-mn[1]); a=T.reshape(-1,3); up=a[a[:,1]>mn[1]+.25*(mx[1]-mn[1])]; lo,hi=np.quantile(up,.004,0),np.quantile(up,.996,0); T=(T-[(lo[0]+hi[0])/2,mn[1],(lo[2]+hi[2])/2])*e; r=[]
    for ax in (0,2):
        f=lambda X:X[...,[0,1,2]] if ax==0 else X[...,[2,1,0]]; L=q['w'] if ax==0 else q['d']; sc=min(20,900/max(L,H)); W,Hh=int(L*sc),int(H*sc)
        for lado in (1,-1):
            nz=lambda X:np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])[:,2 if ax==0 else 0]
            A,B=f(T),f(Q); meia=lambda X:X[(X[...,2].mean(1)*lado)>.0]; ca,cb=cob(meia(A),W,Hh,sc),cob(meia(B),W,Hh,sc); bu=cv2.erode(((ca>0)&(cb==0)).astype('u1'),np.ones((5,5),'u1')); r.append(100*bu.sum()/max(1,ca.sum()))
    print(i,u,len(T),'->',len(Q),'buraco % frente/trás/lados',[round(float(x),2) for x in r],'<<<' if max(r)>.4 else '',flush=True)
