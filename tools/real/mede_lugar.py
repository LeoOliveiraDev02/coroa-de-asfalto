import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
R='/home/claude/coroa'; ids=sys.argv[1:]
s=subprocess.Popen(['python3','-m','http.server','8179'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(200000); g.on('console',lambda m:print('LOG',m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU' not in m.text else None); g.goto('http://localhost:8179/tools/real/foto.html'); g.wait_for_function('window.pronto')
    for n in ids:
      J=json.load(open(f'{R}/recursos/real/{n}/malha.json'))
      print(n,g.evaluate('''async([n,p])=>{ const m=await import("/src/jogo/real3d.js"),L=await import("/src/jogo/piloto3d.js"),G=await import("/src/jogo/gente3d.js");  m.REAIS[n]={pasta:n,p,tex:{}}; const o=new m.Real3D(m.REAIS[n],{},{}, {piloto:false,nivel:2}); await o.espera; const vv=o.d.J.partes.filter(q=>q.mat==='vidros').map(q=>q.no+(q.n[2]?q.n[2][0]:'-')); const lg=L.lugar(o.d.J,{get:q=>{const g=o.d.g.get(q.no+q.mat+2); return g&&[g.attributes.position.data.array,g.index.array];}},2); o.descartar(); return JSON.stringify([lg,vv,p.L,p.W,p.H]); }''',[n,J['p']]))
finally: s.kill()
