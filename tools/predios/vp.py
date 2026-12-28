# vp.py saida ids...: 4 lados de cada prédio, desenho simples com o three
import subprocess,time,base64,io,sys
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
H='''<!doctype html><script type="importmap">{"imports":{"three":"/coroa/node_modules/three/build/three.module.js","three/addons/":"/coroa/node_modules/three/examples/jsm/"}}</script><canvas id=c></canvas><script type=module>
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'; const r=new T.WebGLRenderer({canvas:c,preserveDrawingBuffer:true,antialias:true}); r.setSize(1200,300,false); r.setScissorTest(true);
window.v=async u=>{ const g=(await new GLTFLoader().loadAsync('/pred/glb/'+u+'.glb')).scene, s=new T.Scene(); s.background=new T.Color('#cfd6dc'); s.add(new T.HemisphereLight('#fff','#888',2.6)); const d=new T.DirectionalLight('#fff',1.6); s.add(d); s.add(g); let m=[]; g.traverse(o=>{ if(o.isMesh){ for(const q of [].concat(o.material)){ q.metalness=0; q.roughness=1; q.side=2; } const b=new T.Box3().setFromObject(o); m.push(b); } }); const b=new T.Box3().setFromObject(g), z=b.getSize(new T.Vector3()), k=b.getCenter(new T.Vector3()), R=Math.max(z.x,z.y,z.z); for(let i=0;i<4;i++){ const a=i*Math.PI/2+.35, cam=new T.OrthographicCamera(-R*.72,R*.72,R*.72,-R*.72,.01,R*9); cam.position.set(k.x+Math.sin(a)*R*3,k.y+R*.7,k.z+Math.cos(a)*R*3); cam.lookAt(k); d.position.copy(cam.position); r.setViewport(i*300,0,300,300); r.setScissor(i*300,0,300,300); r.render(s,cam); } let t=0; g.traverse(o=>{ if(o.isMesh) t+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3; }); const x=c.toDataURL('image/jpeg',.85); return [x,t|0,z.toArray().map(q=>+q.toFixed(2)),m.length]; }; window.pronto=1;</script>'''
open('/home/claude/pred/vp.html','w').write(H); s=subprocess.Popen(['python3','-m','http.server','8171'],cwd='/home/claude',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5); F=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(60000); g.goto('http://localhost:8171/pred/vp.html'); g.wait_for_function('window.pronto')
    for u in sys.argv[2:]:
      try: d,t,z,m=g.evaluate('u=>v(u)',u); i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).resize((640,160)); ImageDraw.Draw(i).text((3,2),f'{u} {t} {z} m{m}',fill='#c00'); F.append(i)
      except Exception as e: print(u,'ERRO',str(e)[:150])
finally: s.kill()
c=3; o=Image.new('RGB',(640*c,160*-(-len(F)//c)))
for k,i in enumerate(F): o.paste(i,(k%c*640,k//c*160))
o.save(sys.argv[1],quality=86)
