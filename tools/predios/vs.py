# vs.py saida ids: vê os prédios convertidos (perto e longe) de frente e de quina
import subprocess,time,base64,io,sys,json,numpy as np
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
for u in sys.argv[2:]:
    z=np.load(f'saida/{u}.npz'); json.dump({k:z[k].reshape(-1).tolist() for k in('pV','pI','lV','lI')},open(f'/tmp/vs_{u}.json','w')); Image.open(f'saida/{u}.png').convert('RGB').resize((1024,1024)).save(f'/tmp/vs_{u}.jpg')
H='''<!doctype html><script type="importmap">{"imports":{"three":"/home/claude/coroa/node_modules/three/build/three.module.js"}}</script><canvas id=c></canvas><script type=module>
import * as T from 'three'; const r=new T.WebGLRenderer({canvas:c,preserveDrawingBuffer:true,antialias:true}); r.setSize(960,320,false); r.setScissorTest(true);
window.v=async u=>{ const J=await (await fetch('/tmp/vs_'+u+'.json')).json(), t=await new T.TextureLoader().loadAsync('/tmp/vs_'+u+'.jpg'); t.flipY=false; t.colorSpace='srgb'; const s=new T.Scene(); s.background=new T.Color('#b9c6d2'); s.add(new T.HemisphereLight('#fff','#998',2.2)); const d=new T.DirectionalLight('#fff',2.0); s.add(d); const M=k=>{ const g=new T.BufferGeometry(), I=new T.InterleavedBuffer(new Float32Array(J[k+'V']),8); g.setAttribute('position',new T.InterleavedBufferAttribute(I,3,0)); g.setAttribute('normal',new T.InterleavedBufferAttribute(I,3,3)); g.setAttribute('uv',new T.InterleavedBufferAttribute(I,2,6)); g.setIndex(J[k+'I']); return new T.Mesh(g,new T.MeshLambertMaterial({map:t,side:2})); }; const a=M('p'),b=M('l'); s.add(a,b); const B=new T.Box3().setFromObject(a), z=B.getSize(new T.Vector3()), k=B.getCenter(new T.Vector3()), R=Math.max(z.x,z.y,z.z*.8); [[0,a],[.75,a],[.75,b]].forEach(([q,m],i)=>{ a.visible=m===a; b.visible=m===b; const cam=new T.PerspectiveCamera(24,1,.1,R*20); cam.position.set(k.x+Math.sin(q)*R*2.9,k.y*.7,k.z+Math.cos(q)*R*2.9); cam.lookAt(k); d.position.set(cam.position.x-R,R*2,cam.position.z); r.setViewport(i*320,0,320,320); r.setScissor(i*320,0,320,320); r.render(s,cam); }); return c.toDataURL('image/jpeg',.88); }; window.pronto=1;</script>'''
open('/home/claude/pred/vs.html','w').write(H); s=subprocess.Popen(['python3','-m','http.server','8172'],cwd='/',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5); F=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.on('pageerror',lambda e:print(e)); g.goto('http://localhost:8172/home/claude/pred/vs.html'); g.wait_for_function('window.pronto')
    for u in sys.argv[2:]: i=Image.open(io.BytesIO(base64.b64decode(g.evaluate('u=>v(u)',u).split(',')[1]))).resize((640,213)); ImageDraw.Draw(i).text((3,2),u,fill='#c00'); F.append(i)
finally: s.kill()
o=Image.new('RGB',(1920,213*-(-len(F)//3)))
for k,i in enumerate(F): o.paste(i,(k%3*640,k//3*213))
o.save(sys.argv[1],quality=86)
