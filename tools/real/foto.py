# foto.py saida.png '{json}' ...  (cada json é uma foto; saídas numeradas se houver mais de uma)
import subprocess,time,base64,sys,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8151'],cwd='/home/claude/coroa',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5);v=set()
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(500000)
    def lg(m):
      if m.type in('error','warning') and m.text[:140] not in v and 'GPU stall' not in m.text: v.add(m.text[:140]);print('LOG',m.text[:1500])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:600],(e.stack or '')[:500]));g.goto('http://localhost:8151/tools/real/foto.html');g.wait_for_function('window.pronto')
    for i,a in enumerate(sys.argv[2:]):
      t=time.time();d,n,c=g.evaluate('o=>foto(o)',json.loads(a));o=sys.argv[1] if len(sys.argv)==3 else sys.argv[1].replace('.png',f'{i}.png');open(o,'wb').write(base64.b64decode(d.split(',')[1]));print(o,n,'tri',c,'desenhos','%.0fs'%(time.time()-t))
finally: s.kill()
