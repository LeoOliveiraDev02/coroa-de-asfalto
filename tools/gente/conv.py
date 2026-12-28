import subprocess,time,json,sys,os
from playwright.sync_api import sync_playwright
os.makedirs('js',exist_ok=True); s=subprocess.Popen(['python3','-m','http.server','8171'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.6); N=json.loads(os.environ.get('NF','{}'))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.set_default_timeout(120000); g.on('pageerror',lambda e:print('ERR',str(e)[:300])); g.goto('http://localhost:8171/conv.html'); g.wait_for_function('window.pronto')
    for a in sys.argv[2:]:
      sx='f' if 'Female' in a else 'm'; r=g.evaluate('([f,a,n])=>av(f,a,n)',[f'av/{a}/{a}.fbx',[f'an/{sx}_{x}.fbx' for x in sys.argv[1].split(',')],N]); json.dump(r,open(f'js/{a}.json','w')); print(a,[(m['no'],m['mats'],len(m['ossos'])) for m in r['m']],r['nomes'])
finally: s.kill()
