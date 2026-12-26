# abre o jogo de verdade e roda um roteiro: joga.py saida.jpg colunas roteiro.js [largura altura toque]
import sys,base64,subprocess,time,io
from PIL import Image
from playwright.sync_api import sync_playwright
W=int(sys.argv[4]) if len(sys.argv)>4 else 412;H=int(sys.argv[5]) if len(sys.argv)>5 else 880;to=len(sys.argv)<=6
srv=subprocess.Popen(['python3','-m','http.server','8133'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);x=b.new_context(viewport={'width':W,'height':H},has_touch=to,is_mobile=to,device_scale_factor=1);g=x.new_page();g.set_default_timeout(290000);v=set()
    def lg(m):
      if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text and 'KHR' not in m.text and m.text[:160] not in v: v.add(m.text[:160]);print('LOG',m.text[:1500])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:900],(e.stack or '')[:900]))
    def rota(r):
      u=r.request.url
      if 'three@0.180.0/build/' in u or 'three@0.180.0/examples/' in u: r.fulfill(path='/home/claude/coroa/node_modules/three/'+u.split('three@0.180.0/')[1],content_type='text/javascript')
      else: r.continue_()
    g.route('**/*cdn.jsdelivr.net/**',rota);g.goto('http://localhost:8133/index.html');g.wait_for_function('window.j&&window.j.ok');t=time.time();F=[]
    g.evaluate('()=>{ j.manual=true; window.esp=ms=>new Promise(r=>setTimeout(r,ms)); window.cli=s=>{const b=typeof s==="string"?document.querySelector(s):s; if(!b) throw new Error("sem "+s); b.click();}; window.anda=async(s,f)=>{ if(f!==undefined) j.auto=f; for(let i=0;i<s*30;i++){ j.passo(1/30,false); if(i%15===0) await esp(0);} }; window.espera=async(f,ms=60000)=>{const t=Date.now(); while(!f()){ if(Date.now()-t>ms) throw new Error("demorou "+f); await esp(50);} }; }')
    def foto(n=None):
      g.evaluate('()=>{ j.passo(.001,true); }');F.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=88))))
    g.expose_function('foto',lambda:None)
    for bloco in open(sys.argv[3]).read().split('//FOTO'):
      if bloco.strip():
        d=g.evaluate('async()=>{'+bloco+'}')
        if d is not None: print('>',str(d)[:4000])
      foto()
    c=int(sys.argv[2]);h=F[0].height;w=F[0].width;o=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
    for i,m in enumerate(F):o.paste(m,(i%c*w,i//c*h))
    if o.width>1900: o=o.resize((1900,o.height*1900//o.width),Image.LANCZOS)
    o.save(sys.argv[1],quality=88);print(round(time.time()-t,1),'s')
finally: srv.kill()
