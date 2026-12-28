# auto.py nome [ver]: transforma um modelo livre num carro do jogo. Acha rodas, vidro, pintura e luzes; reduz em 3 níveis; traça a sombra; comprime.
# receita em carros.json: {nome:{u,L,f(frente em graus),...}}. Tudo em metros, y para cima, frente em +z, esquerda em +x
import resource; resource.setrlimit(resource.RLIMIT_AS,(5200<<20,5200<<20))
import sys,json,re,os,math,time,subprocess,ctypes,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import glb, mo
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from PIL import Image
AQ=os.path.dirname(os.path.abspath(__file__)); nome=sys.argv[1]; R=json.load(open(AQ+'/carros.json'))[nome]; T0=time.time(); TMP=f'/tmp/au_{nome}_'
SAI=os.environ.get('SAIDA','/home/claude/coroa/recursos/real/')+nome; lum=lambda c:.2126*c[0]+.7152*c[1]+.0722*c[2]; lg=[]
def diz(*a): lg.append(' '.join(map(str,a))); print(*a)
pr,MS,img=glb.abre(f"/home/claude/modelos/glb/{R['u']}.glb")
# ---------- limpeza e eixo ----------
rx=lambda k,p=None: re.compile(R.get(k) or p or r'(?!)',re.I)
fora=rx('fora'); pr=[p for p in pr if len(p['I']) and not fora.search(p['no']+' '+MS[p['m']]['n'])]
if R.get('cima')=='z':
    for p in pr:
        for k in('P','N'): 
            if p[k] is not None: p[k]=np.stack([p[k][:,0],p[k][:,2],-p[k][:,1]],1)
bb=lambda ps:(np.min([p['P'][p['I'].reshape(-1)].min(0) for p in ps],0),np.max([p['P'][p['I'].reshape(-1)].max(0) for p in ps],0))
for _ in range(4):   # chão, estúdio e cenário: placas que cobrem tudo
    a,b=bb(pr); s=b-a; r=[]
    for p in pr:
        q=p['P'][p['I'].reshape(-1)]; e=q.max(0)-q.min(0); gr=max(e[0]/s[0],e[2]/s[2]); 
        if len(p['I'])<R.get('chaoT',6000) and min(e[0]/s[0],e[2]/s[2])>.97 and (e[1]<.03*max(e[0],e[2]) or max(s[0],s[2])/max(1e-9,min(s[0],s[2]))<1.6) and not R.get('semchao'): r.append(id(p)); diz('chao fora',p['no'][-40:],len(p['I']))
    if not r: break
    pr=[p for p in pr if id(p) not in r]
if R.get('piso'): # moto escaneada junto com o chão: tira a faixa de baixo e o que sobrar longe do meio
    a,b=bb(pr); y_=a[1]+R['piso']*(b[1]-a[1])
    for p in pr: p['I']=p['I'][p['P'][p['I']][:,:,1].max(1)>y_]
    al=np.concatenate([p['P'][p['I'].reshape(-1)] for p in pr if len(p['I'])]); hi_=al[al[:,1]>a[1]+.45*(b[1]-a[1])]; c_=np.median(hi_,0); ra_=np.quantile(np.hypot(hi_[:,0]-c_[0],hi_[:,2]-c_[2]),.98)*1.35
    for p in pr: q=p['P'][p['I']].mean(1); p['I']=p['I'][np.hypot(q[:,0]-c_[0],q[:,2]-c_[2])<ra_]
    pr=[p for p in pr if len(p['I'])]; diz('piso cortado',[round(float(x),2) for x in ra_*np.ones(1)])
if not R.get('torto'): # carro modelado de lado (girado no chão): endireita pelo menor retângulo
    import cv2; q=np.concatenate([p['P'][p['I'][::max(1,len(p['I'])//3000)].reshape(-1)] for p in pr])[:,[0,2]].astype('f4'); a,b=bb(pr); (cc,(wa_,ha_),an)=cv2.minAreaRect(q); an=(an+45)%90-45
    if 2.<abs(an) and wa_*ha_<.93*(b[0]-a[0])*(b[2]-a[2]):
        g=math.radians(an); c,s=math.cos(g),math.sin(g); G=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f4'); diz('endireita %.1f graus'%an)
        for p in pr: p['P']=p['P']@G.T; p['N']=None if p['N'] is None else p['N']@G.T
if 'GIRO' in os.environ:
    g=math.radians(-float(os.environ['GIRO'])); c,s=math.cos(g),math.sin(g); G=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f4'); GF=G
if 'f' not in R: # frente automática: comprimento no eixo maior; vidro e peças vermelhas marcam a traseira, faróis marcam a frente
    a,b=bb(pr); e=b-a; gi=90 if e[0]>e[2] else 0; ei=0 if gi else 2; me_=(a[ei]+b[ei])/2; sc=0.; 
    for p in pr:
        m=MS[p['m']]; q=p['P'][p['I'][::max(1,len(p['I'])//4000)].reshape(-1)][:,ei]; pos=(np.median(q)-me_)/e[ei]*2; n=p['no'].split('|')[-1]+' '+p['no'].split('/')[-1]+' '+m['n']; c=m['c']; ve=c[0]>.15 and c[0]>3*max(c[1],c[2]); esp=(q.max()-q.min())/e[ei]
        if re.search(r'tail|rear.?l|brake.?l|stop.?l|back.?l|trunk|boot|exhaust|muffler|задн',n,re.I) and esp<.6: sc-=pos*3
        if re.search(r'head.?l|front.?l|\bhood|bonnet|grill|fog|radiator|перед|фар',n,re.I) and esp<.6: sc+=pos*3
        if ve and esp<.35 and abs(pos)>.6 and len(p['I'])>20: sc-=pos*2
        if re.search(r'steer|dash|volante|руль',n,re.I) and esp<.4: sc+=pos*2
    R['f']=int((0 if sc>=0 else 180)+(0 if not gi else -90))%360; diz('frente',R['f'],'certeza %.1f'%sc)
g=math.radians(R['f']); c,s=math.cos(g),math.sin(g); G=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f4')
for p in pr: p['P']=p['P']@G.T; p['N']=None if p['N'] is None else p['N']@G.T
if 'GIRO' in os.environ:
    for p in pr: p['P']=p['P']@GF.T; p['N']=None if p['N'] is None else p['N']@GF.T
if 'caixa' in R: # deixa só os triângulos dentro da caixa (fração do todo)
    a,b=bb(pr); x0,x1,z0,z1=R['caixa']
    for p in pr: q=(p['P'][p['I']].mean(1)-a)/(b-a); p['I']=p['I'][(q[:,0]>x0)&(q[:,0]<x1)&(q[:,2]>z0)&(q[:,2]<z1)]
    pr=[p for p in pr if len(p['I'])]
a,b=bb(pr); E=R['L']/(b[2]-a[2]); o=np.array([(a[0]+b[0])/2,a[1],(a[2]+b[2])/2])
for p in pr: p['P']=((p['P']-o)*E).astype('f4')
if R.get('tomba'): # moto escaneada parada no descanso: põe em pé (graus de tombo e de giro) e centraliza pelas rodas no chão
    t,y=[math.radians(v) for v in R['tomba']]; c,s=math.cos(t),math.sin(t); A=np.array([[c,-s,0],[s,c,0],[0,0,1]],'f4'); c,s=math.cos(y),math.sin(y); A=np.array([[c,0,-s],[0,1,0],[s,0,c]],'f4')@A
    for p in pr: p['P']=p['P']@A.T; p['N']=None if p['N'] is None else p['N']@A.T
    a,b=bb(pr); E=R['L']/(b[2]-a[2]); al=np.concatenate([p['P'][p['I'].reshape(-1)] for p in pr]); q=al[al[:,1]<a[1]+.05]; o=np.array([np.median(q[:,0]),a[1],(a[2]+b[2])/2]); diz('em pé',R['tomba'],o)
    for p in pr: p['P']=((p['P']-o)*E).astype('f4')
# ---------- junta tudo, acha ilhas ----------
nP=np.cumsum([0]+[len(p['P']) for p in pr]); P=np.concatenate([p['P'] for p in pr]); U=np.concatenate([p['U'] for p in pr]); I=np.concatenate([p['I']+nP[i] for i,p in enumerate(pr)]); pp=np.concatenate([np.full(len(p['I']),i,'i4') for i,p in enumerate(pr)]); mt=np.array([p['m'] if p['m']>=0 else len(MS)-1 for p in pr])[pp]
_,w=np.unique(np.round(P*20000).astype('i8')@np.array([1,1<<21,1<<42]),return_inverse=True); w=w.reshape(-1); W=w[I]; bom=(W[:,0]!=W[:,1])&(W[:,1]!=W[:,2])&(W[:,0]!=W[:,2]); I,pp,mt,W=I[bom],pp[bom],mt[bom],W[bom]
# tira triângulos repetidos (modelos com lataria dobrada)
_,u1=np.unique(np.sort(W,1)@np.array([1,1<<21,1<<42],'i8') if W.max()<1<<21 else np.unique(np.sort(W,1),axis=0,return_inverse=True)[1].reshape(-1),return_index=True); u1.sort(); I,pp,mt,W=I[u1],pp[u1],mt[u1],W[u1]
nw=W.max()+1; il=connected_components(coo_matrix((np.ones(len(W)*2,'i1'),(np.r_[W[:,0],W[:,1]],np.r_[W[:,1],W[:,2]])),(nw,nw)),directed=False)[1][W[:,0]]
_,il=np.unique(il.astype('i8')*len(pr)+pp,return_inverse=True); il=il.reshape(-1); ni=il.max()+1
Tq=P[I]; tmn,tmx=Tq.min(1),Tq.max(1); mn=np.full((ni,3),9e9,'f4'); mx=-mn; np.minimum.at(mn,il,tmn); np.maximum.at(mx,il,tmx); ip=np.zeros(ni,'i4'); ip[il]=pp; ic=(mn+mx)/2; ie=mx-mn; nt=np.bincount(il,minlength=ni)
gn=np.cross(Tq[:,1]-Tq[:,0],Tq[:,2]-Tq[:,0]); ar=np.linalg.norm(gn,axis=1); gn/=ar[:,None]+1e-20; ar/=2
# ---------- rodas ----------
MO=bool(R.get('moto'))
nomeI=[pr[i]['no'].lower()+' '+MS[mt_]['n'].lower() for i,mt_ in((i,p['m']) for i,p in enumerate(pr))]
RP=re.compile(r'tire|tyre|pneu|wheel.*rubber|gomm|шин|резин|goodyear|michelin|pirelli',re.I); RL=R.get('raio',[.235 if R['L']<3.75 else .27,.44])
if not MO and not R.get('roda'): # rodas viradas: gira de volta para a frente, senão bambeiam ao rodar
    can=np.where((ie[:,1]>RL[0]*2)&(ie[:,1]<RL[1]*2)&(np.maximum(ie[:,0],ie[:,2])<ie[:,1]*1.12)&(ie[:,2]>ie[:,1]*.72)&(ie[:,0]<ie[:,1]*1.02)&(np.abs(ic[:,0])>.35)&(mn[:,1]<.2)&(np.abs(ic[:,1]-ie[:,1]/2)<.2))[0]; pN=np.concatenate([p['N'] if p['N'] is not None else np.zeros_like(p['P']) for p in pr]); mex=False
    for sz in(1,-1):
        for sx in(1,-1):
            k=can[(ic[can,0]*sx>0)&(ic[can,2]*sz>0)]
            if not len(k): continue
            pn=[i for i in k if RP.search(nomeI[ip[i]])]; q=max(pn or k,key=lambda i:ie[i,1]); v=Tq[il==q].reshape(-1,3); ce=ic[q].copy(); v=v[:,[0,2]]-ce[[0,2]]
            if len(v)>20000: v=v[::len(v)//20000]
            G_=np.radians(np.arange(-44,44.1,.5)); lar=[np.ptp(v[:,0]*math.cos(g)+v[:,1]*math.sin(g)) for g in G_]; j=int(np.argmin(lar)); g=G_[j]
            if abs(g)<math.radians(1.4) or lar[88]-lar[j]<.012: continue
            Rr=ie[q,1]/2; me_=(np.abs(ic[:,1]-ce[1])+ie[:,1]/2<Rr*1.05)&(np.hypot(ic[:,0]-ce[0],ic[:,2]-ce[2])+np.minimum(ie[:,0],ie[:,2])/2<Rr*1.05)&(np.maximum(ie[:,0],ie[:,2])<Rr*2.2); t_=np.isin(il,np.where(me_)[0]); iv=np.unique(I[t_]); c,s_=math.cos(g),math.sin(g); M_=np.array([[c,0,s_],[0,1,0],[-s_,0,c]],'f4'); o_=np.array([ce[0],0,ce[2]],'f4'); P[iv]=(P[iv]-o_)@M_.T+o_; pN[iv]=pN[iv]@M_.T; mex=True; diz('roda virada %.1f graus'%math.degrees(g),'tri',int(t_.sum()))
    if mex:
        for i,p in enumerate(pr):
            p['P']=P[nP[i]:nP[i+1]]
            if p['N'] is not None: p['N']=pN[nP[i]:nP[i+1]]
        Tq=P[I]; tmn,tmx=Tq.min(1),Tq.max(1); mn=np.full((ni,3),9e9,'f4'); mx=-mn; np.minimum.at(mn,il,tmn); np.maximum.at(mx,il,tmx); ic=(mn+mx)/2; ie=mx-mn; gn=np.cross(Tq[:,1]-Tq[:,0],Tq[:,2]-Tq[:,0]); ar=np.linalg.norm(gn,axis=1); gn/=ar[:,None]+1e-20; ar/=2
red=(np.abs(ie[:,1]/np.maximum(ie[:,2],1e-6)-1)<.09)&(ie[:,1]>RL[0]*2)&(ie[:,1]<RL[1]*2)&(ie[:,0]<.5)&(ie[:,0]>.02)&(np.abs(ic[:,0])>.4)&(mn[:,1]<.2)
rodas=[]
if MO:
    red=(np.abs(ie[:,1]/np.maximum(ie[:,2],1e-6)-1)<.09)&(ie[:,1]>.36)&(ie[:,1]<.78)&(ie[:,0]<.3)&(ie[:,0]>.015)&(np.abs(ic[:,0])<.14)&(mn[:,1]<.16)
    for sz in(1,-1):
        k=np.where(red&(ic[:,2]*sz>R['L']*.12))[0]
        if not len(k): rodas.append(None); continue
        dm=ie[k,1].max(); k=k[ie[k,1]>dm*.93]; rodas.append(dict(c=np.array([np.median(ic[k,0]),np.median(ic[k,1]),np.median(ic[k,2])]),R=dm/2,x0=mn[k,0].min(),x1=mx[k,0].max()))
    if R.get('roda'): rodas=[dict(c=np.array([0,y,z]),R=ra,x0=-lx,x1=lx) for z,y,ra,lx in R['roda']]
    if any(r is None for r in rodas) and R.get('scan',1): # moto escaneada numa peça só: acha as rodas pelo contorno e recorta
        q=Tq.mean(1); cz=ar.copy(); pt=Tq.reshape(-1,3); pt=pt[np.abs(pt[:,0])<.10]; novo=[]
        for sz in(1,-1):
            p2=pt[(pt[:,2]*sz>0)&(pt[:,1]<.75)][:,1:]
            if len(p2)<200: novo.append(None); continue
            if len(p2)>150000: p2=p2[np.random.default_rng(2).choice(len(p2),150000,False)]
            me=(0,0,0,0)
            for ra in np.arange(.24,.385,.005):
                for z0 in np.arange(R["L"]*.20,R["L"]*.5-ra*.45,.01):
                    for y0 in(ra-.01,ra,ra+.012):
                        r_=np.hypot(p2[:,0]-y0,p2[:,1]*sz-z0); on=np.abs(r_-ra)<.007; fora_=((r_>ra+.012)&(r_<ra+.035)); n=on.sum()-1.2*fora_.sum(); 
                        if n>me[0]: 
                            g_=np.histogram(np.arctan2(p2[on,0]-y0,p2[on,1]*sz-z0),24,(-math.pi,math.pi))[0]>3
                            if g_.sum()>=11: me=(n,ra,z0*sz,y0)
            diz('contorno',me); novo.append(dict(c=np.array([0,me[3],me[2]]),R=me[1],x0=-.07,x1=.07) if me[0]>0 else None)
        if all(r is not None for r in novo):
            rodas=novo; lx=R.get('lx',.068); 
            cha=(Tq[:,:,1].max(1)<.05)&(np.abs(gn[:,1])>.6)&~((np.abs(q[:,0])<.09)&((np.abs(q[:,2]-novo[0]['c'][2])<.12)|(np.abs(q[:,2]-novo[1]['c'][2])<.12))); base_=il.max()+1
            for i,r in enumerate(novo): d_=np.hypot(Tq[:,:,1]-r['c'][1],Tq[:,:,2]-r['c'][2]).max(1); k=(d_<r['R']*1.03)&(np.abs(Tq[:,:,0]).max(1)<lx); il[k]=base_+i; r['x0'],r['x1']=-lx,lx
            f_=~cha; I,pp,mt,W,il,Tq,gn,ar=I[f_],pp[f_],mt[f_],W[f_],il[f_],Tq[f_],gn[f_],ar[f_]; _,il=np.unique(il,return_inverse=True); il=il.reshape(-1); ni=il.max()+1; tmn,tmx=Tq.min(1),Tq.max(1); mn=np.full((ni,3),9e9,'f4'); mx=-mn; np.minimum.at(mn,il,tmn); np.maximum.at(mx,il,tmx); ip=np.zeros(ni,'i4'); ip[il]=pp; ic=(mn+mx)/2; ie=mx-mn; nt=np.bincount(il,minlength=ni); diz('escaneada: chão fora',int(cha.sum()),'rodas',[int(((np.hypot(Tq[:,:,1]-r['c'][1],Tq[:,:,2]-r['c'][2]).max(1)<r['R']*1.03)&(np.abs(Tq[:,:,0]).max(1)<lx)).sum()) for r in novo])
else:
  for sz in(1,-1):
    for sx in(1,-1):
        k=np.where(red&(ic[:,0]*sx>0)&(ic[:,2]*sz>0))[0]
        if not len(k): rodas.append(None); continue
        dm=ie[k,1].max(); k=k[ie[k,1]>dm*.93]; pn=[i for i in k if RP.search(nomeI[ip[i]])]; k2=np.array(pn) if pn else k; q=k2[np.argmax(ie[k2,1])]
        z=np.median(ic[k,2]); y=np.median(ic[k,1]); rodas.append(dict(c=np.array([ic[k,0].mean(),y,z]),R=dm/2,x0=mn[k,0].min(),x1=mx[k,0].max()))
if R.get('roda') and not MO: # à mão: [z frente, z trás, y, raio, x dentro, x fora]
    zf,zt,y,ra,xi,xo=R['roda']; rodas=[dict(c=np.array([sx*(xi+xo)/2,y,z]),R=ra,x0=min(sx*xi,sx*xo),x1=max(sx*xi,sx*xo)) for z in(zf,zt) for sx in(1,-1)]
if any(r is None for r in rodas) and not MO: 
    for i in(0,2):  # espelha a que faltar
        for a_,b_ in((i,i+1),(i+1,i)):
            if rodas[a_] is None and rodas[b_] is not None: q=rodas[b_]; rodas[a_]=dict(c=q['c']*[-1,1,1],R=q['R'],x0=-q['x1'],x1=-q['x0'])
if any(r is None for r in rodas): diz('SEM RODAS',[r is not None for r in rodas]); k=np.argsort(-ie[:,1]*(np.abs(ic[:,0])>.3)*(mn[:,1]<.25)*(ie[:,1]<1.1)); [diz('  ilha',np.round(ic[i],2),np.round(ie[i],2),nt[i],nomeI[ip[i]][-50:]) for i in k[:14]]; sys.exit(3)
if not MO and not R.get('roda') and 'GIRO' not in os.environ:
    yw=math.degrees(math.atan2((rodas[0]['c'][0]+rodas[1]['c'][0]-rodas[2]['c'][0]-rodas[3]['c'][0])/2,rodas[0]['c'][2]-rodas[2]['c'][2]))
    if abs(yw)>.5 and any('endireita' in l for l in lg): os.environ['GIRO']='%.3f'%yw; print('giro fino',yw); sys.stdout.flush(); os.execv(sys.executable,[sys.executable]+sys.argv)
for r in rodas: diz('roda',np.round(r['c'],3),'R %.3f x %.2f..%.2f'%(r['R'],r['x0'],r['x1']))
RC=re.compile(r'calip|brake.?pad|pinça|pinca|суппорт',re.I); em=np.full(ni,-1,'i4'); pin=np.full(ni,-1,'i4')
for i,r in enumerate(rodas):
    0;d=np.hypot(np.maximum(np.abs(mn[:,1]-r['c'][1]),np.abs(mx[:,1]-r['c'][1])),np.maximum(np.abs(mn[:,2]-r['c'][2]),np.abs(mx[:,2]-r['c'][2])))
    ce=np.hypot(ic[:,1]-r['c'][1],ic[:,2]-r['c'][2])+np.maximum(ie[:,1],ie[:,2])/2
    k=np.where((ce<r['R']*1.06)&(mn[:,0]>r['x0']-(.05 if not MO else .06))&(mx[:,0]<r['x1']+(.07 if not MO else .06)))[0]
    for pt in np.unique(ip[k]):
        q=k[ip[k]==pt]; tq=np.isin(il,q); v=Tq[tq].reshape(-1,3)[:,1:]-r['c'][1:]; ang=np.histogram(np.arctan2(v[:,1],v[:,0]),24,(-math.pi,math.pi))[0]>0; rr=np.hypot(v[:,0],v[:,1]).max()
        if RC.search(nomeI[pt]) or (ang.sum()<15 and rr>.35*r['R'] and rr<.9*r['R'] and not re.search('rim|wheel|spoke|bolt|nut|rotor|dis[ck]|tire|tyre|aro',nomeI[pt])): pin[q]=i
        else: em[q]=i
NR=len(rodas); gar=np.zeros(ni,bool)
if MO:
    f=rodas[0]; ang=R.get('ang',.44); zx=lambda y:f['c'][2]-.02-(y-f['c'][1])*math.tan(ang); py=f['c'][1]+.45; pg=np.array([0,py,zx(py)])
    dz=ic[:,2]-zx(ic[:,1]); gar=(em<0)&(dz>-.11)&(ie[:,2]<.62)&(ic[:,1]>f['c'][1]-.12)&~np.array([bool(re.search(R.get('fixo') or r'fairing|carena|tank|frame|engine|radiator|body',q)) for q in nomeI])[ip]&(mn[:,2]>zx(np.maximum(mx[:,1],.4))-.22); gar|=(pin==0); gar|=(em<0)&(ic[:,1]>.80)&(mn[:,2]>zx(1.)-.38)&(ie[:,2]<.40)&(np.abs(ic[:,0])>.12); pin[:]=-1; diz('garfo',int(nt[gar].sum()),'tri em',int(gar.sum()),'peças')
tr=[int(nt[em==i].sum()) for i in range(NR)]; diz('triângulos nas rodas',tr,'pinças',[int(nt[pin==i].sum()) for i in range(4)])
um=False if MO else abs(rodas[0]['R']-rodas[2]['R'])<.012 and abs((rodas[0]['x1']-rodas[0]['x0'])-(rodas[2]['x1']-rodas[2]['x0']))<.04 and not R.get('quatro')
fon=[0,1] if MO else [int(np.argmax(tr))]*4 if um else [int(np.argmax(tr[:2]))]*2+[2+int(np.argmax(tr[2:]))]*2; diz('roda única' if um else 'eixos diferentes',fon)
# ---------- quanto cada triângulo aparece por fora ----------
def ao(tri,pts,S,D,eps):
    tri.astype('f4').tofile(TMP+'t'); pts.astype('f4').tofile(TMP+'p'); subprocess.run(['/home/claude/real/ao',TMP+'t',TMP+'p',TMP+'o',str(S),str(D),str(eps)],check=True); return np.fromfile(TMP+'o','f4')
rg=np.random.default_rng(1); pb=ar/ar.sum(); am=rg.choice(len(I),min(60000,len(I)*2),p=pb); sub=rg.permutation(len(I))[:900000] if len(I)>900000 else slice(None); ct=Tq[am].mean(1)
a1=ao(Tq[sub].reshape(-1,9),np.concatenate([np.r_[ct,ct],np.r_[gn[am],-gn[am]]],1),20,4,.003); k=len(am); ab=np.maximum(a1[:k],a1[k:]); vi=np.bincount(mt[am],weights=(ab>.25),minlength=len(MS))/k*ar.sum(); vo=np.bincount(il[am],weights=a1[:k]-a1[k:],minlength=ni)
# ---------- materiais ----------
N1=dict(vidro=r'glass|vidro|vetro|verre|crystal|window|windsh|windscr|стекл|vitre|vidrio|\bglas\b|transparen',pneu=r'tire|tyre|pneu|gomma|шин|резин',tinta=r'paint|carros|kuzov|кузов|carpaint|\bbody\b|car.?body|exterior.*col|pintura|\black\b|lackier|coque|primary|main.?col|bodycol|краск',cromo=r'chrom|хром|cromo|mirror',luzF=r'head.?l|headlight|front.?light|farol|phare|фар|\bdrl\b|projector|xenon',luzT=r'tail.?l|rear.?l|brake.?l|stop.?l|back.?light|задн|red.?(glass|light)|light.?red|lanterna',seta=r'turn.?sig|indicator|blinker|orange|amber|yellow.?(glass|light)',disco=r'dis[ck]|rotor',borracha=r'rubber|seal|gasket|trim.?black',placa=r'licen[sc]e|number.?plate|\bplate\b|nummer|matr[ií]cula|номер')
N1={k:re.compile(v,re.I) for k,v in N1.items()}; cls={}; tst=np.bincount(mt,minlength=len(MS)); arM=np.bincount(mt,weights=ar,minlength=len(MS)); medt={}
def media(m):
    if m['tc'] is None: return None
    i=m['tc'][0]
    if i not in medt:
        q=np.asarray(img(i).convert('RGBA').resize((64,64)),'f4')/255; medt[i]=((q[...,:3]**2.2).mean((0,1)),q[...,:3].std((0,1)).max(),q[...,3].mean(),q[...,3].min())
    return medt[i]
for i,m in enumerate(MS):
    if not tst[i]: continue
    n=m['n']; q=media(m); cor=np.array(m['c'][:3])*(q[0] if q else 1); al=m['c'][3]*(q[2] if q and m['am']!='OPAQUE' else 1); m['cor']=cor; m['liso']=q is None or q[1]<.035; tra=(m['am']=='BLEND' and al<.93) or m['tr']>.25; verm=cor[0]>.12 and cor[0]>2.6*max(cor[1],cor[2]); lar=cor[0]>.3 and cor[1]>.08 and cor[2]<.3*cor[0] and cor[1]<.62*cor[0]
    ov=next((c for c,r in R.get('mat',{}).items() if re.search(r,n)),None)
    if ov: t=ov
    elif N1['placa'].search(n) and tst[i]<9000: t='fora'
    elif N1['pneu'].search(n): t='pneu'
    elif tra or (N1['vidro'].search(n) and not N1['tinta'].search(n)): t='vidroV' if verm or re.search(r'(^|[^a-z])red|vermel|tail|stop|brake',n,re.I) else 'vidroS' if lar else 'vidro'
    elif N1['luzT'].search(n) and (verm or m['e']>0): t='luzT'
    elif N1['luzF'].search(n) and (m['e']>0 or lum(cor)>.4) and m['liso']: t='luzF'
    else: t='liso' if m['liso'] else 'tex'
    cls[i]=t; m['al']=al
if not any(v=='tinta' for v in cls.values()):
    f={i:vi[i]*(6 if N1['tinta'].search(MS[i]['n']) else 1)*(.25 if lum(MS[i]['cor'])<.01 else 1)*(.35 if cls[i]=='tex' else 1) for i in cls if cls[i] in('liso','tex')}; b=max(f,key=f.get); tudo=cls[b]=='tex' and (bool((em[il[mt==b]]>=0).any()) or (medt.get(MS[b]['tc'][0]) or [0,0])[1]>.14) and 'tinta' not in R; PT=b
    if tudo: diz('textura inteira:',MS[b]['n'])
    else: cls[b]='tinta'; diz('pintura:',MS[b]['n'])
    for i in cls:
        if i!=b and not tudo and cls[i]=='liso' and N1['tinta'].search(MS[i]['n']) and np.abs(MS[i]['cor']-MS[b]['cor']).max()<.02 and vi[i]>.02*vi[b]: cls[i]='tinta'
cor0=next((MS[i]['cor'] for i in cls if cls[i]=='tinta'),MS[PT]['cor'] if 'PT' in dir() else np.array([.5,.5,.5])); PT=globals().get('PT',-1)
for i in sorted(cls,key=lambda i:-vi[i])[:R.get('lista',12)]: m=MS[i]; diz('  %-26s %-7s ve %.2f area %.1f tri %d cor %s r %.2f m %.2f a %.2f e %.1f %s'%(m['n'][:26],cls[i],vi[i],arM[i],tst[i],np.round(m['cor'],3),m['r'],m['me'],m['al'],m['e'],''.join(k for k,t in(('c',m['tc']),('o',m['to']),('n',m['tn'])) if t)))
if len(sys.argv)>2 and sys.argv[2]=='ver': sys.exit()
# ---------- cada triângulo ganha grupo e material final ----------
LI={}; VI={}; TX={}
def liso(k,*v): LI[k]=v; return k
def vid(k,*v): VI[k]=v; return k
opaco=R.get('opaco',False); jan=np.zeros(ni,bool)
def final(i):  # material i -> (nome fino, cor por vértice)
    m=MS[i]; c=np.clip(m['cor'],.002,.92); r=float(np.clip(m['r'],.04,1)); me=float(m['me']); n=m['n']
    if me>.5 and lum(c)<.02: c=np.maximum(c,.02)
    gr=.35 if me<.3 and r>.35 and lum(c)<.12 else 0
    return liso('l%d'%i,*c,r,me,gr,0,0)
fin=np.full(len(I),'',object); opacos=[]
for i,t in cls.items():
    k=np.where(mt==i)[0]; m=MS[i]
    if t=='fora': fin[k]='x'; continue
    if t=='tinta': fin[k]='tinta'; continue
    if t=='pneu': fin[k]=liso('pneu',.018,.018,.0185,.86,0,.75,0,0); continue
    if t=='tex':
        TX.setdefault(i,'t%d'%i); fin[k]='t%d'%i
        if m['am']=='BLEND' and img(m['tc'][0]).mode in('RGBA','LA','P'): # vidro pintado na mesma textura
            al_=np.asarray(img(m['tc'][0]).convert('RGBA').resize((1024,1024),Image.NEAREST))[...,3]; u_=U[I[k]].mean(1)*np.array(m['tc'][1])+np.array(m['tc'][2]); a_=al_[(u_[:,1]%1*1023).astype(int),(u_[:,0]%1*1023).astype(int)]; g_=(a_<200)&(a_>8)
            if g_.any(): vid('jan',*(R.get('fume') or (.42,.45,.44))); fin[k[g_]]='jan'; diz('vidro na textura',int(g_.sum()))
        continue
    if t=='lente': fin[k]=vid('len',.93,.94,.95); continue
    if t=='lenteV': fin[k]=vid('vV',.8,.08,.07,0,0,0,2); continue
    if t=='luzT' and 'luzT' not in R.get('mat',{}) and (ic[il[k],2]>R['L']*.12).all(): t='luzF'
    if t=='luzT': fin[k]=liso('luzT%d'%i,*np.clip(m['cor']*[1,.35,.35],.01,.7),.15,0,0,2,1); continue
    if t=='luzF': fin[k]=liso('luzF%d'%i,.8,.82,.84,.18,.3,0,1,0); continue
    if t=='cromo': fin[k]=liso('cromo',.88,.89,.9,.07,1,0,0,0); continue
    if t=='preto': fin[k]=liso('pretoB',.006,.006,.0065,.07,0,0,0,0); continue
    if t=='plastico': fin[k]=liso('plastico',.016,.016,.0165,.62,0,.6,0,0); continue
    if t.startswith('vidro'):
        q=np.unique(il[k]); gd=(np.sort(ie[q],1)[:,1:].sum(1)>.42)&(mx[q,1]>.72)&(np.linalg.norm(ie[q],axis=1)>.38); J=np.isin(il[k],q[gd]); 
        fr=ic[il[k],2]>R['L']*.12
        if t=='vidroV': vid('vV',.8,.08,.07,0,0,0,2); vid('len',.93,.94,.95); fin[k]=np.where(fr,'len','vV')
        if t in('vidroV','vidroS') and J.any():
            vid('jan',*(R.get('fume') or (.42,.45,.44)))
            if t=='vidroS': vid('vS',.95,.6,.25); fin[k]='vS'
        elif t=='vidroS': vid('vS',.95,.6,.25); fin[k]='vS'
        else:
            esc=lum(m['cor'])<.03 and m['al']>.55; vid('jan',*((.13,.14,.14) if esc else R.get('fume') or (.42,.45,.44))); vid('len',.93,.94,.95); fin[k]=np.where(J,'jan','len')
        if t in('vidroV','vidroS'): fin[k]=np.where(J&((ie[il[k],1]>.2)|(ie[il[k],0]>.9))&(mx[il[k],1]>.95),'jan',fin[k])
        opacos.append((i,m['al'],m['tr'],m['am'])); continue
    fin[k]=final(i)
zf=np.abs(ic[:,2])>R['L']*.36; bri=np.isin(ip,[i for i,p in enumerate(pr) if MS[p['m']]['me']>.4 or lum(MS[p['m']]['cor'] if 'cor' in MS[p['m']] else [0,0,0])>.45 or re.search('chrom|metal|logo|badge|emblem|letter|text',MS[p['m']]['n'],re.I)])
mar=zf&(ic[:,1]>.45)&(ic[:,1]<1.25)&(em<0)&(((np.abs(ic[:,0])<.03)&(ie[:,0]<.36)&(ie[:,1]<.26)&(ie[:,2]<.13)&(ie[:,0]>.02))|((np.abs(ic[:,0])<.62)&(ie.max(1)<.105)&(ie[:,1]<.085)&(ie[:,1]>.012)&(ie[:,2]<.05)&(ie.min(1)<(.022+bri*.01))&(np.abs(ic[:,2])>R['L']*.42))|(bri&(np.abs(ic[:,0])<.26)&(ie[:,0]<.17)&(ie[:,1]<.15)&(ie[:,1]>.04)&(ie[:,2]<.06)&(np.abs(ie[:,0]-ie[:,1])<.06))); nm=re.compile(r'logo|badge|emblem|lettering|\btext\b|marca|brand',re.I); mar|=np.array([bool(nm.search(pr[i]['no']+MS[pr[i]['m']]['n'])) for i in range(len(pr))])[ip]&(ie.max(1)<.6)
if R.get('marca',1) and not MO: k=mar[il]&~np.isin(fin,['jan','len','vV','vS'])&((fin!='tinta')|(np.abs(ic[il,0])<.03)); fin[k]='x'; diz('marcas fora: %d peças'%len(np.unique(il[k])))
# emblema grande e redondo no meio da grade ou da tampa
if R.get('marca',1) and not MO: k=((np.abs(ic[:,2])>R['L']*.38)&(np.abs(ic[:,0])<.07)&(ie[:,0]>.09)&(ie[:,0]<.36)&(np.abs(ie[:,0]-ie[:,1])<.05)&(ie[:,2]<.12)&(ic[:,1]>.38)&(ic[:,1]<1.35)&(em<0))[il]&(fin!='tinta')&(fin!='tex'); k|=(((ie.max(1)<.2)&(ie[:,1]<.11)&(ie[:,2]<.09)&(np.abs(ic[:,0])<.5)&(np.abs(ic[:,2])>R['L']*.36)&(ic[:,1]>.6)&(em<0))[il] if R.get('letras') else False); fin[k]='x'; diz('emblema: %d peças'%len(np.unique(il[k])))
if R.get('caixaX'): # tira só os triângulos dentro de uma caixa (emblema soldado na grade)
    x0,x1,y0,y1,z0,z1=R['caixaX']; q=P[I]; k=((q>=[x0,y0,z0])&(q<=[x1,y1,z1])).all((1,2)); fin[k]='x'; diz('caixa tirada: %d triângulos'%k.sum())
if os.environ.get('DBF'):
    for j in np.where((np.abs(ic[:,0])>.25)&(np.abs(ic[:,2])>R['L']*.28)&(ic[:,1]>.35)&(ic[:,1]<1.25)&(ie.max(1)>.09)&(ie.max(1)<1.1)&(em<0))[0]: print('ILH',j,nt[j],np.round(ic[j],2),np.round(ie[j],2),set(fin[il==j].tolist()),MS[int(mt[il==j][0])]['n'][:24],'vo %.2f'%(vo[j]))
    sys.exit()
if os.environ.get('DBE')=='2':
    for j in np.where((np.abs(ic[:,0])<.4)&(ic[:,2]>R['L']*.3)&(ie[:,1]<.4)&(ie[:,0]<.6)&(ie[:,0]>.03)&(ic[:,1]>.6)&(ic[:,1]<1.4))[0]: print('ISL',j,nt[j],np.round(ic[j],2),np.round(ie[j],2),set(fin[il==j].tolist()),em[j])
    cc_=P[I].mean(1); k=(np.abs(cc_[:,0])<.16)&(cc_[:,1]>.95)&(cc_[:,1]<1.5)&(cc_[:,2]>R['L']*.38); print('ISL z',np.unique(np.round(cc_[k][:,2],2),return_counts=True)); np.save('/tmp/st.npy',P[I][k]); sys.exit()
if os.environ.get('DBE'):
    for j in np.where((np.abs(ic[:,0])<.08)&(ic[:,2]>R['L']*.36)&(ie[:,0]<.5)&(ie[:,0]>.03)&(ie[:,1]>.02)&(ic[:,1]>.35)&(ic[:,1]<1.4))[0]: print('ISL',j,nt[j],np.round(ic[j],2),np.round(ie[j],2),set(fin[il==j].tolist()),em[j]);
    sys.exit()
if R.get('letrasL') and not MO: k=((np.abs(ic[:,0])>R.get('W',1.8)*.36)&(ie[:,0]<.05)&(ie[:,1]>.012)&(ie[:,1]<.13)&(ie[:,2]<.13)&(ic[:,1]>.3)&(ic[:,1]<1.0)&(np.abs(ic[:,2])<R['L']*.42)&(em<0))[il]&(fin!='tex'); fin[k]='x'; diz('letras do lado: %d peças'%len(np.unique(il[k])))
if R.get('some'): k=np.isin(il,np.where(np.any([(np.abs(ic[:,0])<.08)&(ic[:,2]>R['L']*.36)&(np.abs(ie[:,0]-q[0])<.015)&(np.abs(ie[:,1]-q[1])<.015) for q in R['some']],0))[0]); fin[k]='x'; diz('some: %d peças'%len(np.unique(il[k])))
def classe(c):
    return {'x':lambda:'x','tinta':lambda:'tinta','vesc':lambda:liso('vesc',.005,.0055,.006,.03,0,0,0,0),'cromo':lambda:liso('cromo',.88,.89,.9,.07,1,0,0,0),'plastico':lambda:liso('plastico',.016,.016,.0165,.62,0,.6,0,0),'len':lambda:vid('len',.93,.94,.95),'luzT':lambda:liso('luzTc',.55,.012,.01,.12,0,0,2,1),'luzF':lambda:liso('luzFc',.62,.64,.66,.12,.75,0,1,0)}[c]()
nomT=np.array([m['n'] for m in MS],object)
for c,rg,x0,x1,y0,y1,z0,z1 in R.get('caixaM',[]): # troca o material (ou tira) só dentro de uma caixa: [classe, material, x0,x1,y0,y1,z0,z1]
    q=P[I]; k=((q>=[x0,y0,z0])&(q<=[x1,y1,z1])).all((1,2))&np.array([bool(re.search(rg,x)) for x in nomT])[mt]; fin[k]=classe(c); diz('caixa',c,int(k.sum()),'triângulos')
if R.get('fundoF'): # lataria que aparece por trás da lente do farol: vira o refletor
    from scipy.spatial import cKDTree
    a_=np.where((fin=='tinta')&(P[I][:,:,2].min(1)>R['L']*.22))[0]; b_=np.where((fin=='len')&(P[I][:,:,2].min(1)>R['L']*.22))[0]; r_=np.random.default_rng(4); am_=r_.choice(b_,60000,p=ar[b_]/ar[b_].sum()); w_=r_.dirichlet([1,1,1],len(am_)); pt_=(P[I[am_]]*w_[:,:,None]).sum(1); ca_=P[I[a_]].mean(1); D_,j_=cKDTree(pt_[:,:2]).query(ca_[:,:2],distance_upper_bound=.004); ok_=np.isfinite(D_); dz_=np.zeros(len(a_)); dz_[ok_]=pt_[j_[ok_],2]-ca_[ok_,2]; ok_&=(dz_>-.012)&(dz_<R['fundoF']); fin[a_[ok_]]=classe('luzF'); diz('fundo do farol:',int(ok_.sum()),'triângulos')
for rs,rk,d_ in R.get('duplo',[]): # duas chapas no mesmo lugar brigam na tela (faixas pretas): tira a de baixo
    from scipy.spatial import cKDTree
    a_=np.array([bool(re.search(rs,x)) for x in nomT])[mt]&(em[il]<0); b_=np.array([bool(re.search(rk,x)) for x in nomT])[mt]&(em[il]<0); r_=np.random.default_rng(3); kb=np.where(b_)[0]; am_=r_.choice(kb,400000,p=ar[kb]/ar[kb].sum()); w_=r_.dirichlet([1,1,1],len(am_)); pt_=(P[I[am_]]*w_[:,:,None]).sum(1); D_,j_=cKDTree(pt_).query(P[I[a_]].mean(1),distance_upper_bound=d_); ok_=np.isfinite(D_); ok_[ok_]=np.abs((gn[np.where(a_)[0][ok_]]*gn[am_[j_[ok_]]]).sum(1))>.7; fin[np.where(a_)[0][ok_]]='x'; diz('duplo:',int(ok_.sum()),'triângulos')
# pneu claro ou sem material próprio vira borracha
if not MO:
    for i,r in enumerate(rodas):
        k=np.where(em[il]==i)[0]
        if not len(k): continue
        q=Tq[k].mean(1)-r['c']; rr=np.hypot(q[:,1],q[:,2])/r['R']; fo=rr>.82; lu=np.array([lum(MS[j]['cor']) for j in mt[k]]); a_=ar[k]
        cl=(a_*lu*fo).sum()/max(1e-9,(a_*fo).sum()); pn=(a_*fo*(fin[k]=='pneu')).sum()/max(1e-9,(a_*fo).sum())
        if 'pneuR' in R or (pn<.35 and cl>.03): lim=R.get('pneuR',.70); fin[k[rr>lim]]=liso('pneu',.018,.018,.0185,.86,0,.75,0,0); diz('borracha à força',i,'clara %.2f'%cl)
kv=np.where(fin=='')[0]
if len(kv): diz('sem material:',[(MS[j]['n'],cls.get(j),int((mt[kv]==j).sum())) for j in np.unique(mt[kv])]); fin[kv]=liso('plastico',.016,.016,.0165,.62,0,.6,0,0)
# aro claro sem metal vira liga leve
ro=(em[il]>=0)
for f in np.unique(fin[ro].astype(str)):
    if f and f[0]=='l' and f in LI and f[1:].isdigit():
        c=LI[f]; 
        if c[4]<.5 and .10<lum(c)<.95 and max(c[:3])-min(c[:3])<.12: LI['r'+f]=(*[min(.62,x*.8+.1) for x in c[:3]],.26,.95,0,0,.5); fin[ro&(fin==f)]='r'+f
# vidro sem interior vira vidro escuro
dent=ar[(ab.mean()>=0)&(np.isin(np.arange(len(I)),[]))].sum() if 0 else 0
jn=np.where(fin=='jan')[0]
if len(jn):
    cx=np.median(Tq[jn].reshape(-1,3),0); lo,hi=np.quantile(Tq[jn].reshape(-1,3),.1,0),np.quantile(Tq[jn].reshape(-1,3),.9,0); qd=Tq.mean(1); de=((np.abs(qd[:,0])<hi[0]*.8)&(qd[:,1]>.42)&(qd[:,1]<hi[1])&(qd[:,2]>lo[2]+.25)&(qd[:,2]<hi[2]-.35)&(fin!='jan')&(fin!='tinta')); tin=int(de.sum()); arI=float(ar[de].sum()); diz('interior: %d tri, %.1f m2'%(tin,arI))
    if R.get('opaco') or (arI<R.get('minI',2.2) and 'opaco' not in R): opaco=True
if opaco: fin[fin=='jan']=liso('vesc',.005,.0055,.006,.03,0,0,0,0); diz('vidro escuro')
# ---------- normais: orienta para fora e suaviza quando o modelo é facetado ----------
fl=(vo<0)[il]; hasN=all(p['N'] is not None for p in pr); N=np.concatenate([p['N'] if p['N'] is not None else np.zeros_like(p['P']) for p in pr]); cn=N[I]; I[fl]=I[fl][:,::-1]; gn[fl]*=-1; cn=cn.copy(); cn[fl]=cn[fl][:,::-1]; W[fl]=W[fl][:,::-1]
s=np.sign((cn*gn[:,None]).sum(2)); neg=(s.sum(1)<0); cn[neg]*=-1
fac=((cn*gn[:,None]).sum(2)>.9995).all(1); diz('facetado %.2f'%(ar[fac&(fin=='tinta')].sum()/max(1e-9,ar[fin=='tinta'].sum())), 'virados %.2f'%(ar[fl].sum()/ar.sum()))
suave=R.get('suave'); ruim=np.linalg.norm(cn,axis=2).min(1)<.5
if suave is None: # facetado de verdade: vizinhos quase no mesmo plano com normais separadas
    e=np.sort(np.concatenate([W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]),1); ek=e[:,0].astype('i8')*nw+e[:,1]; od=np.argsort(ek,kind='stable'); ig=ek[od][1:]==ek[od][:-1]; ta=od[:-1][ig]%len(I); tb=od[1:][ig]%len(I); cs=(gn[ta]*gn[tb]).sum(1); lev=(cs<.9998)&(cs>.94); suave=lev.sum()>500 and (fac[ta]&fac[tb]&lev).sum()/lev.sum()>.6
if suave or ruim.mean()>.01:
    diz('suavizando'); lim=math.cos(math.radians(R.get('ang',32))); vt=W.reshape(-1); od=np.argsort(vt,kind='stable'); an=np.repeat(gn*ar[:,None],3,0); gg=np.repeat(gn,3,0); st=np.r_[0,np.where(np.diff(vt[od]))[0]+1,len(vt)]; res=np.empty((len(vt),3),'f4'); ta=np.diff(st)
    for q in np.unique(ta):
        s_=st[:-1][ta==q]
        for c0 in range(0,len(s_),200000): 
            ix=od[s_[c0:c0+200000][:,None]+np.arange(q)]
            if q>64: ix=ix[:,:64]
            g_=gg[ix]; m_=np.einsum('aik,ajk->aij',g_,g_)>lim; res[ix.reshape(-1)]=np.einsum('aij,ajk->aik',m_.astype('f4'),an[ix]).reshape(-1,3)
            if q>64: 
                ix2=od[s_[c0:c0+200000][:,None]+np.arange(q)][:,64:]; res[ix2.reshape(-1)]=gg[ix2.reshape(-1)]
    res/=np.linalg.norm(res,axis=1,keepdims=True)+1e-12; cn=res.reshape(-1,3,3)
# ---------- partes: grupo x material, com vértices próprios ----------
gru=np.zeros(len(I),'i4'); ei,pi=em[il],pin[il]  # 0 corpo, 1..4 roda, 5..8 pinça
gru[ei>=0]=1+ei[ei>=0]; gru[pi>=0]=5+pi[pi>=0]; gru[gar[il]&(gru==0)]=9; usa=fin!='x'
for i in range(NR):
    if i not in fon: usa&=gru!=1+i
nmf,fi=np.unique(fin.astype(str),return_inverse=True); fi=fi.reshape(-1); par=[]
for k in np.unique((gru*4096+fi)[usa]):
    g_,f_=divmod(int(k),4096); t=np.where(usa&(gru==g_)&(fi==f_))[0]; f=nmf[f_]; v=I[t].reshape(-1); n=cn[t].reshape(-1,3); uvv=U[v] if f[0]=='t' and f!='tinta' else np.zeros((len(v),2),'f4'); ch=np.concatenate([W[t].reshape(-1)[:,None].astype('f8'),np.round(n*400),np.round(uvv*8192)],1); hv=ch@np.array([1.,7919.7,104729.3,1299709.1,15485863.7,32452843.9]); _,i1,inv=np.unique(hv,return_index=True,return_inverse=True); p_=P[v][i1].copy()
    if 1<=g_<=4: p_-=rodas[g_-1]['c'].astype('f4')
    if g_==9: p_-=pg.astype('f4')
    par.append(dict(g=g_,f=f,P=np.ascontiguousarray(p_),N=np.ascontiguousarray(n[i1]),U=np.ascontiguousarray(uvv[i1]),I=inv.reshape(-1).astype('u4')))
E0={'tinta':.00014,'jan':.00016,'vesc':.00016,'pneu':.0006,'len':.0003,'vV':.0003}; ext=set('tinta jan vesc'.split()); vis={}
def red_(p,e,tgt,wn,wa,op,A=None):
    at=np.concatenate([p['N']*1.0,(A if A is not None else np.zeros(len(p['P']),'f4'))[:,None],p['U']],1).astype('f4'); tx=p['f'][0]=='t' and p['f']!='tinta'; ws=np.array([wn,wn,wn,wa,.02 if tx else 0,.02 if tx else 0],'f4'); return mo.simp(p['I'],p['P'],np.ascontiguousarray(at),ws,float(e),op)
def corta(p,ix,extra=()):
    u,inv=np.unique(ix,return_inverse=True); q=dict(p); q['I']=inv.reshape(-1).astype('u4')
    for k in('P','N','U',*extra): q[k]=np.ascontiguousarray(p[k][u])
    return q
teto=R.get('teto',400000); fa=1.0; AB=mo.ABS; PR=mo.PRUNE; mult=lambda p:(1 if um else 1) if p['g'] in range(1,5) else 1
n0=sum(len(p['I'])//3 for p in par); L0=par
if n0>teto*.6:
    for _ in range(9):
        L0=[corta(p,red_(p,E0.get(p['f'],.00045)*fa,None,.012 if p['f'] not in ext else .03,0,AB|PR)) for p in par]; L0=[p for p in L0 if len(p['I'])]; n1=sum(len(p['I'])//3 for p in L0)
        if n1<=teto: break
        fa*=1.55
diz('nivel 0: %d -> %d (x%.2f) %.0fs'%(n0,sum(len(p['I'])//3 for p in L0),fa,time.time()-T0))
# ---------- placa do Reino ----------
VD=set(VI)|{'jan'}; mundo=lambda p:p['P']+(rodas[p['g']-1]['c'].astype('f4') if 1<=p['g']<=4 else pg.astype('f4') if p['g']==9 else 0)
alt=np.concatenate([mundo(p)[p['I']].reshape(-1,9) for p in L0 if p['g']==0 or p['g']>4]) 
def placa(s,yy):
    k=alt.reshape(-1,3,3); k=k[(k[:,:,2]*s).max(1)>R['L']*.5-.75]; k=k[(k[:,:,0].min(1)<.3)&(k[:,:,0].max(1)>-.3)]; a_,e1,e2=k[:,0],k[:,1]-k[:,0],k[:,2]-k[:,0]
    def raio(x,y):
        d=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; ok=np.abs(d)>1e-12; dx,dy=x-a_[:,0],y-a_[:,1]; u=(dx*e2[:,1]-dy*e2[:,0])/np.where(ok,d,1); v=(e1[:,0]*dy-e1[:,1]*dx)/np.where(ok,d,1); h=ok&(u>=0)&(v>=0)&(u+v<=1); z=(a_[:,2]+u*e1[:,2]+v*e2[:,2])*s; return z[h].max() if h.any() else -9
    w_,h_=(.40,.13); mel=None
    for y in np.arange(yy[0],yy[1]+.001,.02):
        z=np.array([[raio(x,y+dy) for x in(-w_*.45,-w_*.2,0,w_*.2,w_*.45)] for dy in(-h_*.4,0,h_*.4)])
        if z.min()<-5: continue
        inc=(z[2]-z[0]).mean()/(h_*.8); pl=z-inc*np.array([-h_*.4,0,h_*.4])[:,None]; nota=pl.std()+max(0,abs(inc)-.25)*.05+abs(y-(yy[0]+yy[1])/2)*.012
        if mel is None or nota<mel[0]: mel=(nota,y,pl.max(),np.clip(inc,-.3,.3))
    if mel is None: return None
    _,y,z0,inc=mel; V=[];r=.012; n=24
    for i in range(4):
        cx,cz=[(1,1),(-1,1),(-1,-1),(1,-1)][i]
        for k_ in range(6): a=math.pi/2*(i+k_/5); V.append(((w_/2-r)*cx+math.cos(a)*r,(h_/2-r)*cz+math.sin(a)*r))
    V=np.array(V); fz=lambda c:np.stack([V[:,0]*s,V[:,1]+y,(z0+.008+c*.004+V[:,1]*inc)*s],1); nf=np.array([0,-inc*0,s],'f4'); P_=np.concatenate([fz(1),fz(0),fz(1)]).astype('f4'); lat=np.stack([V[:,0]*s,V[:,1],V[:,0]*0],1); lat/=np.linalg.norm(lat,axis=1,keepdims=True); N_=np.concatenate([np.repeat(nf[None],n,0),lat,lat]).astype('f4'); U_=np.concatenate([np.stack([V[:,0]/w_+.5,V[:,1]/h_+.5],1)]*3).astype('f4'); U_[:,1]=1-U_[:,1]; f=[[0,i,i+1] for i in range(1,n-1)]; 
    for i in range(n): j=(i+1)%n; f+=[[n+i,n+j,2*n+j],[n+i,2*n+j,2*n+i]]
    diz('placa','frente' if s>0 else 'trás','y %.2f nota %.4f inc %.2f'%(y,mel[0],inc)); return dict(g=0,f='placa',P=P_,N=N_,U=U_,I=np.array(f,'u4').reshape(-1))
for s,k,pad in(() if MO else ((1,'pf',[.30,.52]),(-1,'pt',[.42,.95]))):
    y=R.get(k,pad); q=placa(s,y if isinstance(y,list) else [y,y]) if y else None
    if q: L0.append(q)
# ---------- sombra traçada ----------
tri=[]
for p in L0:
    if p['f'] in VD: continue
    if 1<=p['g']<=4:
        for i in range(NR):
            if fon[i]==p['g']-1: q=p['P'][p['I']]*([-1,1,-1] if (rodas[i]['c'][0]>0)!=(rodas[fon[i]]['c'][0]>0) else [1,1,1])+rodas[i]['c']; tri.append(q.reshape(-1,9))
    else: tri.append(mundo(p)[p['I']].reshape(-1,9))
tri=np.concatenate(tri); Q=np.concatenate([np.concatenate([mundo(p),p['N']],1) for p in L0]); h=(np.round(Q*np.array([4000]*3+[24]*3)).astype('i8')@np.array([1,1<<16,1<<32,1<<8,1<<24,1<<44])); _,i1,inv=np.unique(h,return_index=True,return_inverse=True); A=ao(tri,Q[i1],R.get('am',72),2.5,.0014)[inv.reshape(-1)]; o=0
for p in L0: p['A']=A[o:o+len(p['P'])]; o+=len(p['P']); p['A']=np.ascontiguousarray(np.maximum(p['A'],.6) if p['f'] in VD else p['A']).astype('f4')
W_=max(abs(tri.reshape(-1,3)[:,0]).max(),.8); CX=(round(W_+1.55,2),round(R['L']/2+1.6,2)); NX=256; NZ=int(256*CX[1]/CX[0]); gx,gz=np.meshgrid((np.arange(NX)+.5)/NX*2*CX[0]-CX[0],(np.arange(NZ)+.5)/NZ*2*CX[1]-CX[1]); q=np.zeros((NX*NZ,6),'f4'); q[:,0]=gx.ravel(); q[:,1]=.002; q[:,2]=gz.ravel(); q[:,4]=1; ch=ao(tri,q,260,30,.001).reshape(NZ,NX)
for x in 'tpo': os.remove(TMP+x)
# ---------- níveis e pacote ----------
os.makedirs(SAI,exist_ok=True); [os.remove(f'{SAI}/{f}') for f in os.listdir(SAI)]
def alvo(p): return 'vidros' if p['f'] in VI else 'lisos' if p['f'] in LI else p['f']
NV=[]; base=[]
for p in L0:
    if p['f'] not in VI and p['f']!='placa': k=p['A'][p['I'].reshape(-1,3)].max(1)>R.get('corte',.004); p=corta(p,p['I'].reshape(-1,3)[k].reshape(-1),('A',))
    if len(p['I']): base.append(p)
NV.append(base); 0
for cap,e1,e2,op in((R.get('t1',170000),.00035,.0011,AB|PR),(R.get('t2',42000),.0017,.0045,AB|PR)):
    f=1.0
    for _ in range(8):
        l=[]
        for p in base:
            if p['f']=='placa': l.append(p); continue
            ex_=p['f'] in ext; vm=float(np.quantile(p['A'],.7)); e=(e1 if ex_ else e2 if vm>.12 else e2*2.6)*f; q=corta(p,red_(p,e,None,.05 if ex_ else .02,.004,op,p['A']),('A',))
            if len(q['I']): l.append(q)
        n=sum(len(p['I'])//3 for p in l)
        if n<=cap: break
        f*=1.45
    NV.append(l); base=l if cap==R.get('t1',170000) else base
partes={}; tot=[]; by=lambda v:np.clip(np.round(np.asarray(v,'f8')*255),0,255).astype('u1'); q16=lambda v:np.clip(np.round(v*32767),-32767,32767).astype('<i2')
nomeG=lambda g:'corpo' if g==0 else 'garfo' if g==9 else ('rodaF','rodaT')[g-1] if MO else ('roda%d'%(g-1) if g<5 else 'pinca'+['FL','FR','RL','RR'][g-5])
for li,l in enumerate(NV):
    gs={}; bl=[]; o=0
    for p in l: gs.setdefault((nomeG(p['g']),alvo(p)),[]).append(p)
    for k,ps in gs.items():
        P_=np.concatenate([p['P'] for p in ps]); N_=np.concatenate([p['N'] for p in ps]); U_=np.concatenate([p['U'] for p in ps]); A_=np.concatenate([p['A'] for p in ps]); b=np.cumsum([0]+[len(p['P']) for p in ps]); I_=np.concatenate([p['I']+b[i] for i,p in enumerate(ps)]).astype('u4'); mn_,mx_=P_.min(0),P_.max(0); c_=(mn_+mx_)/2; s_=float((mx_-mn_).max()/2) or 1.; un,ux=U_.min(0),U_.max(0); uc=(un+ux)/2; us=float((ux-un).max()/2) or 1.
        V=np.concatenate([q16((P_-c_)/s_),q16(A_)[:,None],q16(N_),np.zeros((len(P_),1),'<i2'),q16((U_-uc)/us)],1).astype('<i2'); X=None
        if k[1] in('lisos','vidros'):
            X=np.zeros((len(P_),8),'u1')
            for i,p in enumerate(ps): v=list((VI if k[1]=='vidros' else LI)[p['f']])+[0]*8; X[b[i]:b[i+1]]=np.array([*by(np.sqrt(v[:3])),*by(v[3:6]),int(v[6]),*by([v[7]])],'u1')
        d=mo.cache(np.ascontiguousarray(I_),len(P_)); rm,nn=mo.fetch(d,len(P_)); d=np.ascontiguousarray(rm[d].astype('u4')); v2=np.empty((nn,10),'<i2'); ok=rm!=0xffffffff; v2[rm[ok]]=V[ok]; pc=[]
        cod=[mo.encV(np.ascontiguousarray(v2),nn,20),mo.encI(d,nn)]
        if X is not None: x2=np.empty((nn,8),'u1'); x2[rm[ok]]=X[ok]; cod.append(mo.encV(np.ascontiguousarray(x2),nn,8))
        for c in cod: pc+=[o,len(c)]; bl.append(c); o+=len(c)
        partes.setdefault(k,[None]*3)[li]=[nn,len(d),*pc[:4],*(pc[4:] or [-1,0]),*[round(float(x),6) for x in(*c_,s_,*uc,us)]]
    open(f'{SAI}/n{li}.bin','wb').write(b''.join(bytes(x) for x in bl)); tot.append((sum(len(p['I'])//3 for p in l),o))
# texturas: no máximo 1024, com os fatores já multiplicados
mats={}; imc={}
usadas={alvo(p) for l in NV for p in l}
for i,t in TX.items():
    if t not in usadas: continue
    m=MS[i]; tam=1024 if arM[i]>.35 else 512; mp=''; ca=lambda i_:imc.setdefault(i_,img(i_))
    rz=lambda im:im.resize((min(tam,im.width),min(tam,im.height)),Image.LANCZOS)
    im=ca(m['tc'][0]); alfa=m['am']=='MASK' or (m['am']=='BLEND' and im.mode in('RGBA','LA','P') and np.asarray(im.convert('RGBA'))[::7,::7,3].min()<100); q=np.asarray(rz(im.convert('RGBA' if alfa else 'RGB'))).astype('f4'); f_=np.array(m['c'][:3])
    if f_.max()<.999 or f_.min()<.999: q[...,:3]=255*np.clip((q[...,:3]/255)**2.2*f_,0,1)**(1/2.2)
    for re_ in R.get('apaga',{}).get(m['n'],[]): # marca escrita na textura: cobre com a cor em volta
        h_,w_=q.shape[:2]; u0,v0,u1,v1=re_; k_=(slice(int(v0*h_),int(v1*h_)),slice(int(u0*w_),int(u1*w_))); q[k_]=np.median(q[k_].reshape(-1,q.shape[2]),0)
    Image.fromarray(q.astype('u1')).save(f'{SAI}/{t}_cor.webp',quality=88); mp+='c'
    if m['to']: q=np.asarray(rz(ca(m['to'][0]).convert('RGB'))).astype('f4'); q[...,1]*=m['r']; q[...,2]*=m['me']; q[...,0]=255; Image.fromarray(q.astype('u1')).resize((min(512,q.shape[1]),min(512,q.shape[0]))).save(f'{SAI}/{t}_orm.webp',quality=86); mp+='o'
    if m['tn']: rz(ca(m['tn'][0]).convert('RGB')).save(f'{SAI}/{t}_nor.webp',quality=90); mp+='n'
    mats[t]=dict(m=mp,r=round(m['r'],3),me=round(m['me'],3),**({'at':.45} if alfa else {}),**({'cc':.8} if i==PT and not MO else {'cc':1} if vi[i]>1.2 and (N1['tinta'].search(m['n']) or m['cc']) else {}))
    s_,o_=m['tc'][1:3]
    if s_!=(1,1) or o_!=(0,0): mats[t]['uv']=[*s_,*o_]
Image.fromarray((np.clip(ch,0,1)*255).astype('u1')).save(SAI+'/chao.webp',quality=92)
rr=[] if MO else [[round(float(x),4) for x in(abs(r['c'][0])*(1 if i%2==0 else -1),r['c'][1],r['c'][2],r['R'],fon[i],int((r['c'][0]>0)!=(rodas[fon[i]]['c'][0]>0)))] for i,r in enumerate(rodas)]
al=np.concatenate([mundo(p) for p in L0]); ficha=dict(L=R['L'],W=round(float(np.quantile(np.abs(al[:,0]),.995)*2),3),H=round(float(al[:,1].max()),3),wb=round(float(rodas[0]['c'][2]-rodas[-1]['c'][2]),3),R=round(float(rodas[0]['R']),4)); mot={}
if MO:
    ga=np.concatenate([mundo(p) for p in L0 if p['g']==9] or [al]); k=ga[(ga[:,1]>.7)&(ga[:,1]<1.18)&(np.abs(ga[:,0])>.24)]; xg=float(np.quantile(np.abs(k[:,0]),.93)) if len(k)>30 else .36; xg=min(.42,max(.27,xg)); k=k[np.abs(np.abs(k[:,0])-xg)<.06] if len(k)>30 else k; yg,zg=(float(np.median(k[:,1])),float(np.median(k[:,2]))) if len(k)>30 else (.98,.35)
    c_=al[(np.abs(al[:,0])<.07)&(al[:,2]<-.02)&(al[:,2]>-.42)]; h_=[c_[(c_[:,2]>z)&(c_[:,2]<z+.08),1].max() for z in np.arange(-.42,-.03,.08) if ((c_[:,2]>z)&(c_[:,2]<z+.08)).any()]; mot=dict(moto=1,ang=R.get('ang',.44),pivos=dict(garfo=[float(x) for x in pg],rodaF=[float(x) for x in rodas[0]['c']],rodaT=[float(x) for x in rodas[1]['c']]),guia=dict(yg=round(yg,3),zg=round(zg,3),xg=round(xg-.05,3),banco=round(float(np.median(h_)) if h_ else .8,3),**R.get('guia',{}))); ficha['RT']=round(float(rodas[1]['R']),4); diz('guia',mot['guia'])
json.dump(dict(v=2,**mot,chao=CX,rodas=rr,p=ficha,mats=mats,partes=[dict(no=k[0],mat=k[1],n=v) for k,v in partes.items()]),open(SAI+'/malha.json','w'),separators=(',',':'))
kb=sum(os.path.getsize(f'{SAI}/{f}') for f in os.listdir(SAI))/1e6; hexa='#%02x%02x%02x'%tuple(int(round(255*max(0,min(1,x))**(1/2.2))) for x in cor0)
diz('FEITO',nome,'tri',[t[0] for t in tot],'MB',['%.1f'%(t[1]/1e6) for t in tot],'pasta %.1f'%kb,'cor',hexa,ficha,'%.0fs'%(time.time()-T0)); json.dump(dict(f=R['f'],log=lg,cor=hexa,tri=[t[0] for t in tot],mb=round(kb,2)),open(f'{AQ}/log/{nome}.json','w'))
