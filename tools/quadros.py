# desenha os quadrinhos da história: quadros.py [filtro]  → recursos/hq/*.webp e uma folha de prova em /tmp/hq.jpg
import sys,base64,subprocess,time,io,os
from PIL import Image
from playwright.sync_api import sync_playwright
os.makedirs('recursos/hq',exist_ok=True);srv=subprocess.Popen(['python3','-m','http.server','8134'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(280000);g.on('pageerror',lambda e:print('ERR',str(e)[:700]));g.goto('http://localhost:8134/quadros.html');g.wait_for_function('window.pronto');L=[]
    for k in g.evaluate('lista'):
      if len(sys.argv)>1 and not k.startswith(tuple(sys.argv[1].split(','))): continue
      try: d=base64.b64decode(g.evaluate('k=>faz(k)',k).split(',')[1])
      except Exception as e: print(k,str(e)[:300]);continue
      open(f'recursos/hq/{k}.webp','wb').write(d);L.append((k,Image.open(io.BytesIO(d))))
    n=7;o=Image.new('RGB',(n*270,((len(L)+n-1)//n)*203))
    for i,(k,m) in enumerate(L):o.paste(m.convert('RGB').resize((268,201)),(i%n*270,i//n*203))
    o.save('/tmp/hq.jpg',quality=88);print(len(L),sum(len(open(f'recursos/hq/{k}.webp','rb').read()) for k,_ in L)//1024,'KB')
finally: srv.kill()
