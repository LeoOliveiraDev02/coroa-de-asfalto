import subprocess,time,base64,io,cv2,numpy as np
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8141'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('console',lambda m:print('LOG',m.text[:400]) if m.type=='error' else 0);g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.goto('http://localhost:8141/tools/arvores/foto.html');g.wait_for_function('window.pronto',timeout=60000)
    I=[cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate(f'()=>foto({m})').split(',')[1]),np.uint8),-1).astype(np.float32)/255 for m in(0,1)]
finally: s.kill()
al=I[0][...,3];
def sangra(a):
  c=a[...,:3].copy();m=(al>.6).astype(np.float32);
  for R in(2,6,18,54):
    w=cv2.GaussianBlur(m,(0,0),R);q=cv2.GaussianBlur(c*m[...,None],(0,0),R)/np.maximum(w,1e-3)[...,None];g=(w>.01)&(m<.5);c[g]=q[g];m=np.where(g,1,m)
  return c
cv2.imwrite('recursos/veg/arvores_d.webp',(np.clip(np.dstack([sangra(I[0]),al]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('recursos/veg/arvores_n.webp',(np.clip(sangra(I[1]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
v=I[0];cv2.imwrite('/tmp/arv.png',((v[...,:3]*v[...,3:]+np.float32([.8,.7,.6])*(1-v[...,3:]))*255).astype(np.uint8)[::1,::1])
