# foto.py saida.jpg '{"ks":[0,1],...}' ... | foto.py longe (grava recursos/kit/lXX.webp)
import subprocess,time,base64,sys,json,io,cv2,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
R='/home/claude/coroa/recursos/kit/'
s=subprocess.Popen(['python3','-m','http.server','8161'],cwd='/home/claude/coroa',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5);v=set();dec=lambda d:Image.open(io.BytesIO(base64.b64decode(d.split(',')[1])))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000)
    def lg(m):
      if m.type in('error','warning') and m.text[:140] not in v and 'GPU stall' not in m.text and '404' not in m.text: v.add(m.text[:140]);print('LOG',m.text[:2500])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:600],(e.stack or '')[:500]));g.goto('http://localhost:8161/tools/kit/foto.html');g.wait_for_function('window.pronto')
    if sys.argv[1]=='longe':
      for k in range(g.evaluate('L.length')):
        F=[np.asarray(dec(d).convert('RGBA')).astype('f4') for d in g.evaluate('k=>longe(k)',k)];o=np.zeros((512,512,4),'u1');pz=np.zeros((512,512,3),'u1')
        for l in range(4):
          a=F[l][...,3:]/255;al=cv2.resize(a[...,0],(256,256),interpolation=cv2.INTER_AREA);cc=cv2.resize(F[l][...,:3]*a,(256,256),interpolation=cv2.INTER_AREA)/np.maximum(al[...,None],1e-3);j=cv2.resize(F[l+4][...,0]*a[...,0],(256,256),interpolation=cv2.INTER_AREA);o[l//2*256:l//2*256+256,l%2*256:l%2*256+256]=np.dstack([cc,np.where(al>.5,128+j/2,0)]).clip(0,255);z8=F[l+8][...,3:]/255;pz[l//2*256:l//2*256+256,l%2*256:l%2*256+256]=(cv2.resize(F[l+8][...,:3]*z8,(256,256),interpolation=cv2.INTER_AREA)/np.maximum(al[...,None],1e-3)).clip(0,255)
        cv2.imwrite(f'{R}l{k:02d}.webp',cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(f'{R}w{k:02d}.webp',pz[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
      print('longe',k+1)
    else:
      for i,a in enumerate(sys.argv[2:]): t=time.time();dec(g.evaluate('o=>vista(o)',json.loads(a))).convert('RGB').save(sys.argv[1].replace('.jpg',f'{i}.jpg') if len(sys.argv)>3 else sys.argv[1],quality=90);print(i,'%.0fs'%(time.time()-t))
finally: s.kill()
