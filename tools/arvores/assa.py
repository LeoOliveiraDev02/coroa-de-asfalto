# assa.py: folhas, casca e pacote compacto das árvores (geometria do EZ-Tree, MIT; casca Poly Haven, CC0; palmeira própria)
import json,cv2,numpy as np,base64,sys
O='/home/claude/coroa/';L='node_modules/@dgreenheck/ez-tree/src/lib/assets/leaves/';S=512
def folha(n,cor=None,k=1):
  a=cv2.resize(cv2.imread(L+n+'_color.png',-1),(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
  if cor is not None:
    h=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV);m=(h[...,1]>.35)
    if cor=='rosa': h[...,0]=np.where(m,318+(h[...,0]-42)*.5,h[...,0]);h[...,1]*=np.where(m,.62,1)
    if cor=='amarelo': h[...,0]=np.where(m,48+(h[...,0]-42)*.3,h[...,0])
    if cor=='mata': h[...,0]+=6;h[...,1]*=.86;h[...,2]*=.86
    h[...,2]=np.clip(h[...,2]*k,0,1);a[...,:3]=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
  return a
def fronde():
  a=np.zeros((S,S,4),np.float32);r=np.random.default_rng(3);cv2.line(a,(256,S-1),(256,6),(.16,.34,.36,1),9,cv2.LINE_AA)
  for i in range(64):
    y=S-18-i*7.4
    for s in(1,-1):
      l=236*np.sin(np.pi*min(1,(i/64)*.85+.16))**.6*r.uniform(.86,1);c=np.array([.10,.34,.20])*r.uniform(.7,1.35);p=np.int32([[256,y+4],[256+s*l*.5,y-l*.16-3],[256+s*l,y-l*.24+10],[256+s*l*.5,y-l*.10+7]]);cv2.fillPoly(a,[p],(*c.tolist(),1),cv2.LINE_AA);cv2.line(a,(256,int(y)),(int(256+s*l*.9),int(y-l*.18+4)),(*(c*1.35).tolist(),1),1,cv2.LINE_AA)
  return a
F=[folha('ash'),folha('oak',cor='mata'),folha('aspen',cor='amarelo',k=1.05),folha('aspen',cor='rosa',k=1.0),fronde()]
A=np.hstack(F);al=A[...,3]
# espalha a cor para fora do recorte, senão a borda fica escura de longe
c=A[...,:3].copy();m=(al>.5).astype(np.float32)
for R in(3,9,27,81): b=cv2.GaussianBlur(c*m[...,None],(0,0),R)/np.maximum(cv2.GaussianBlur(m,(0,0),R),1e-3)[...,None];g=(cv2.GaussianBlur(m,(0,0),R)>.02)&(m<.5);c[g]=b[g];m=np.where(g,1,m)
out=np.dstack([c,al]);cv2.imwrite('folhas.png',(np.clip(out,0,1)*255).astype(np.uint8));cv2.imwrite(O+'recursos/veg/folhas.webp',(np.clip(out,0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
b=cv2.resize(cv2.imread('casca_bark_brown_02.jpg'),(512,512),interpolation=cv2.INTER_AREA);p=cv2.imread('casca_palm_tree_bark.jpg');p=cv2.resize(p,(512,512),interpolation=cv2.INTER_AREA) if p is not None else b;cv2.imwrite(O+'recursos/veg/casca.webp',np.hstack([b,p]),[cv2.IMWRITE_WEBP_QUALITY,84])
D=json.load(open('arvores.json'));cab=[];blob=b''
def add(a):
  global blob
  o=len(blob);blob+=a.tobytes();blob+=b'\0'*((4-len(blob)%4)%4);return [o,int(a.size)]
E=14.0
for d in D:
  q={'alt':d['alt']}
  if d['f']<4: # copa sempre acima de 2,9 m
    fy=np.array(d['F']['P'],np.float32)[1::3];y0=float(np.percentile(fy,2));ta=float(fy.max());b0=2.9
    if y0<b0:
      for nm in('tr','F'):
        a=np.array(d[nm]['P'],np.float32);y=a[1::3];lo=y*b0/max(y0,.3);r=np.hypot(a[0::3],a[2::3]);solto=(r>.7) if nm=='tr' else np.ones(len(y),bool);baixo=float(fy.min());pend=2.35+(b0-2.35)*np.clip((y-baixo)/max(y0-baixo,.1),0,1);a[1::3]=np.where(y>y0,b0+(y-y0)*(ta-b0)/(ta-y0),np.where(solto,np.maximum(pend,lo),lo));d[nm]['P']=a.tolist()
  for nome in('tr','F'):
    g=d[nome];P=np.array(g['P'],np.float32).reshape(-1,3);N=np.array(g['N'],np.float32).reshape(-1,3);U=np.array(g['uv'],np.float32).reshape(-1,2);I=np.array(g['I'],np.uint32);pf=np.array(d['F']['P'],np.float32).reshape(-1,3);cc=(pf.min(0)+pf.max(0))/2;ext=(pf.max(0)-pf.min(0))/2
    rr=(P-cc)/ext;R=np.linalg.norm(rr,axis=1)
    if nome=='F':
      if d['f']<4:
        n=rr/np.maximum(np.linalg.norm(rr,axis=1,keepdims=True),1e-4);N=n*.8+N*.35;N[:,1]+=.15;N/=np.linalg.norm(N,axis=1,keepdims=True)
      U=np.clip(U,0,1);U[:,0]=(U[:,0]*.97+.015+d['f'])/5;ao=np.clip(.30+.70*np.clip(R,0,1.05)**1.6,0,1)*np.clip(.72+.28*(rr[:,1]*.5+.5)*1.3,0,1)
    else:
      if d['f']<4: U[:,1]*=1
      ao=np.where(P[:,1]>cc[1]-ext[1]*.7,.55,1.)
    k=1 if d['f']==4 else 0
    if nome=='tr':
      U=np.stack([(np.clip(U[:,0],0,1)*.96+.02+k)*.5,P[:,1]*(.42 if k==0 else .30)],1)
    q[nome]={'p':add((P/E*32767).round().astype(np.int16)),'n':add(np.concatenate([(N*127).round(),(ao*127).round()[:,None]],1).astype(np.int8)),'u':add(U.astype(np.float32) if nome=='tr' else (U*65535).round().astype(np.uint16)),'i':add(I.astype(np.uint16))};assert P.shape[0]<65536 and abs(P).max()<E
  cab.append(q)
open(O+'src/jogo/arvores.js','w').write('// arvores.js: geometria pronta das cinco árvores (gerada por tools/arvores). Sibipiruna, figueira, ipê-amarelo, ipê-rosa e palmeira.\nexport const ESCALA = %s;\nexport const CAB = %s;\nexport const B64 = "%s";\n'%(E,json.dumps(cab),base64.b64encode(blob).decode()));print(len(blob)//1024,'KB',[ (c['tr']['i'][1]//3,c['F']['i'][1]//3) for c in cab])
