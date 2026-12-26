import subprocess,time,json,struct,base64,sys
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8140'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('console',lambda m:print('LOG',m.text[:300]));g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.goto('http://localhost:8140/gera.html');g.wait_for_function('window.pronto',timeout=60000)
    d=g.evaluate('()=>window.dados');json.dump(d,open('arvores.json','w'));print([x['info'] for x in d])
finally: s.kill()
