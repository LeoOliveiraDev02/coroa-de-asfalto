# dentro.py pasta_saida [ids...]: olha por dentro de cada carro, do lugar do motorista, e mede quanto da frente está tapado (e por qual material)
import subprocess,time,base64,sys,json,io,os
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
S=sys.argv[1];A=sys.argv[2:];W,H=480,216;PORTA=os.environ.get('PORTA','8172');NV=int(os.environ.get('NV','1'));os.makedirs(S,exist_ok=True)
B='/home/claude/coroa/recursos/real/';R=sorted(n for n in os.listdir(B) if os.path.exists(f'{B}{n}/malha.json'));J={n:json.load(open(f'{B}{n}/malha.json')) for n in R}
if not A:A=[n for n in R if not J[n].get('moto') and J[n].get('v')==2]
COD='''async ([n,p,W,H,NV])=>{ const m3=await import('/src/jogo/real3d.js'),{LUGARES}=await import('/src/dados/lugares.js'),{OLHO}=await import('/src/dados/olhos.js').catch(()=>({})); m3.REAIS[n]={pasta:n,p,tex:{},volante:.4}; await foto({id:n,lugar:'rua',n:1,w:W,h:H,nivel:NV,cor:'#b8281c',acab:'solida',dir:0});
 const m=pega(),o=m.objeto; o.position.set(0,0,0); o.rotation.set(0,0,0); o.updateMatrixWorld(true); const L=[]; o.traverse(x=>{ if(x.isMesh&&x.userData.real&&x!==m.piloto) L.push(x); }); const T=THREE,rc=new T.Raycaster(); rc.camera=cam; const raio=(a,d,f,g)=>{ rc.set(a,d.clone().normalize()); rc.near=0; rc.far=f; return rc.intersectObjects(g||L,false); };
 const l=LUGARES[n]; let e; if(OLHO?.[n]) e=new T.Vector3(...OLHO[n]); else { const x=l?l[0]:p.W*.20,z=(l?l[2]:-p.L*.02)-.02; let y=p.H*.82; const t=raio(new T.Vector3(x,p.H*.62,z),new T.Vector3(0,1,0),2).filter(q=>q.object.material!==m.vidroM); y=t.length?t[t.length-1].point.y-.19:Math.min((l?l[1]:p.H*.3)+.66,p.H+.12); if(l) y=Math.min(y,l[1]+.70); e=new T.Vector3(x,y,z); }
 const nome=x=>x.material===m.vidroM||x.material===m.vidroT?'vidro':x.material===m.mT?'tinta':x.material===m.lisoM?'liso':'tex'; let N=0,liv=0; const por={}; const S=[]; for(let a=-30;a<=24;a+=6) for(let b=-7;b<=8;b+=3){ const d=new T.Vector3(Math.sin(a*.01745)*-1,Math.tan(b*.01745),Math.cos(a*.01745)); const h=raio(e,d,1.9).filter(q=>nome(q.object)!=='vidro'); N++; if(!h.length) liv++; else { const k=nome(h[0].object); por[k]=(por[k]||0)+1; if(S.length<4) S.push([k,+h[0].distance.toFixed(2)]); } }
 cam.fov=64; cam.aspect=W/H; cam.near=.04; cam.position.copy(e); cam.lookAt(e.x,e.y-.8,e.z+10); cam.updateProjectionMatrix(); const {CameraFoto:_}={}; r.setRenderTarget(null); r.toneMapping=T.ACESFilmicToneMapping; r.render(cena,cam); return [document.querySelector('canvas').toDataURL('image/jpeg',.85),+(liv/N).toFixed(2),por,e.toArray().map(x=>+x.toFixed(3)),S,!!l]; }'''
s=subprocess.Popen(['python3','-m','http.server',PORTA],cwd='/home/claude/coroa',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5);D={}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for k in range(0,len(A),24):
      g=b.new_page();g.set_default_timeout(120000);g.goto(f'http://localhost:{PORTA}/tools/real/foto.html');g.wait_for_function('window.pronto');F=[]
      for n in A[k:k+24]:
        try:
          d,l,por,e,am,tem=g.evaluate(COD,[n,J[n]['p'],W,H,NV]);D[n]=dict(livre=l,por=por,olho=e,am=am,lugar=tem);i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')
        except Exception as x: print(n,'ERRO',str(x)[:300]);i=Image.new('RGB',(W,H));l=-1;por='';tem=0
        ImageDraw.Draw(i).text((6,4),f'{n} livre {l} {por} {"L" if tem else "-"}',fill='yellow');F.append(i)
      g.close();o=Image.new('RGB',(W*4,H*-(-len(F)//4)));[o.paste(i,(z%4*W,z//4*H)) for z,i in enumerate(F)];o.save(f'{S}/d{k//24:02d}.jpg',quality=86);json.dump(D,open(S+'/dentro.json','w'));print(k,flush=True)
finally: s.kill()
