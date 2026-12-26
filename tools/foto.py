# fotografa fichas de carro/moto: foto.py arquivo.js saida.jpg  (o arquivo devolve [lista, opcoes])
import sys,base64,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8131'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(280000);v=set()
    def lg(m):
      if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text and 'KHR' not in m.text and m.text[:160] not in v: v.add(m.text[:160]);print('LOG',m.text[:1800])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.goto('http://localhost:8131/carros.html');g.wait_for_function('window.pronto');t=time.time()
    d=g.evaluate('async()=>{'+open(sys.argv[1]).read()+'}');open(sys.argv[2],'wb').write(base64.b64decode(d[0].split(',')[1]));print('tri',d[1][:12],round(time.time()-t,1),'s')
finally: srv.kill()
