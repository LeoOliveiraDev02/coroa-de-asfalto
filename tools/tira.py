# fotografa a cidade: tira.py saida.jpg largura colunas 'js que devolve lista de dataURL'
import sys,base64,subprocess,time,io
from PIL import Image
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8132'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(280000);v=set()
    def lg(m):
      if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text and 'KHR' not in m.text and m.text[:160] not in v: v.add(m.text[:160]);print('LOG',m.text[:2600])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:900],(e.stack or '')[:500]));g.goto('http://localhost:8132/'+(sys.argv[5] if len(sys.argv)>5 else 'cidade.html'));g.wait_for_function('window.pronto');t=time.time()
    d=g.evaluate('async()=>{'+open(sys.argv[4]).read()+'}');L=[]
    for q in d:
      q=q if isinstance(q,list) else [q];print(q[1:]);L.append(Image.open(io.BytesIO(base64.b64decode(q[0].split(',')[1]))))
    c=int(sys.argv[3]);w=int(sys.argv[2])//c;L=[i.resize((w,i.height*w//i.width),Image.LANCZOS) for i in L];h=L[0].height;o=Image.new('RGB',(w*c,h*((len(L)+c-1)//c)))
    for i,m in enumerate(L):o.paste(m,(i%c*w,i//c*h))
    o.save(sys.argv[1],quality=88);print(round(time.time()-t,1),'s')
finally: srv.kill()
