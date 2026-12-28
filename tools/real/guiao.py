# guiao.py: acha na malha da moto onde ficam as manoplas e a altura do banco; escreve em malha.json (guia)
import subprocess,time,base64,sys,json,os,numpy as np
from playwright.sync_api import sync_playwright
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
R='/home/claude/coroa'; ids=sys.argv[1:] or [l.split('|')[0] for l in open(R+'/tools/real/motos.txt') if l.strip() and l[0]!='#']; ids=[i for i in ids if i!='tri9']
def nuvem():
  s=subprocess.Popen(['python3','-m','http.server','8177'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5)
  try:
    with sync_playwright() as p:
      b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(200000); g.goto('http://localhost:8177/tools/real/foto.html'); g.wait_for_function('window.pronto')
      for n in ids:
        J=json.load(open(f'{R}/recursos/real/{n}/malha.json'))
        d=g.evaluate('''async([n,p])=>{ const m=await import("/src/jogo/real3d.js"); m.REAIS[n]={pasta:n,p,tex:{},moto:1,saida:[0,.3,-.4]}; const o=new m.Real3D(m.REAIS[n],{tipo:'naked',tr:.1},{}, {piloto:false,nivel:0}); await o.espera; o.descanso?.(0); o.objeto.updateMatrixWorld(true); const L=[],v=new THREE.Vector3(); o.casca.traverse(c=>{ if(!c.isMesh||!c.userData.real) return; const a=c.geometry.attributes.position; let q=c,f=0; while(q){ if(q===o.dir) f=1; q=q.parent; } const ix=c.geometry.index; for(let t=0;t<ix.count;t+=3){ const T=[0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(a,ix.getX(t+k)).applyMatrix4(c.matrixWorld)); const n=Math.max(1,Math.min(24,Math.ceil(Math.max(T[0].distanceTo(T[1]),T[1].distanceTo(T[2]),T[2].distanceTo(T[0]))/.012))); for(let i=0;i<n;i++) for(let j=0;i+j<n;j++){ const u=(i+.33)/n,w=(j+.33)/n; L.push(T[0].x+(T[1].x-T[0].x)*u+(T[2].x-T[0].x)*w,T[0].y+(T[1].y-T[0].y)*u+(T[2].y-T[0].y)*w,T[0].z+(T[1].z-T[0].z)*u+(T[2].z-T[0].z)*w); } } }); const F=new Float32Array(L),b=new Uint8Array(F.buffer); let s=''; for(let i=0;i<b.length;i+=30000) s+=String.fromCharCode(...b.subarray(i,i+30000)); return btoa(s); }''',[n,J['p']]); np.save(f'/tmp/mt/{n}.npy',np.frombuffer(base64.b64decode(d),'f4').reshape(-1,3)); print(n,len(d))
  finally: s.kill()
if '-' not in os.environ.get('SO',''): nuvem()
def mano(P,lado,H):
  Q=P[(P[:,0]*lado>.14)&(P[:,1]>.55)&(P[:,2]>-.35)&(P[:,2]<.75)]; best=[]; ch=[]
  xs=np.arange(.16,.56,.01)
  for x in xs:
    S=Q[np.abs(Q[:,0]*lado-x)<.006][:,1:]; C=[]
    if len(S)>3:
      S=np.unique(np.round(S/.003),axis=0)*.003; k=cKDTree(S); pr=k.sparse_distance_matrix(k,.014); nc,l=connected_components(pr,directed=False)
      for i in range(nc):
        q=S[l==i]
        if len(q)<6: continue
        a,b=q.min(0),q.max(0); e=b-a
        if e.max()<.062 and e.min()>.016: C.append(((a+b)/2,e.mean()))
    novo=[]; usado=set()
    for c,e in C:
      m=None
      for h in ch:
        if h[-1][0]>x-.025 and h[-1][0]<x and np.abs(h[-1][1]-c).max()<.020 and (m is None or len(h)>len(m)): m=h
      if m is not None: usado.add(id(m)); novo.append(m+[(x,c,e)])
      else: novo.append([(x,c,e)])
    ch=novo+[h for h in ch if id(h) not in usado]
  best+=ch; r=[]
  for h in best:
    n=len(h)
    if n<7: continue
    f=h[-min(n,11):]; c=np.mean([q[1] for q in f],0); e=np.mean([q[2] for q in f]); r.append((min(n,12)*min(e,.036)*(1+1.2*(h[-1][0]>.27))-max(0,c[1]-.45)*.4,h[-1][0],c,e,n))
  r.sort(key=lambda t:-t[0]); return r[:3]
for n in ids:
  P=np.load(f'/tmp/mt/{n}.npy'); H=P[:,1].max(); J=json.load(open(f'{R}/recursos/real/{n}/malha.json')); g=J.get('guia'); print(n,'H %.2f'%H,'antes',g)
  o=[]
  for l in(1,-1):
    m=mano(P,l,H); print('   ',l,[(round(float(a),3),round(float(x),2),[round(float(v),2) for v in c],round(float(e),3),k) for a,x,c,e,k in m]); o.append(m)
  Z=[]
  for z in np.arange(-.6,.1,.05):
    q=P[(np.abs(P[:,0])<.05)&(np.abs(P[:,2]-z)<.02)]; Z.append(round(float(q[:,1].max()),2) if len(q) else 0)
  print('    topo z -.6..: ',Z)
