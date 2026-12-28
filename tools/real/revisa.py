# revisa.py pasta_saida [ids...]: fotografa todos os carros como aparecem no jogo (nível 1), claros, de frente e de trás, em folhas de 8, para achar defeito
import subprocess,time,base64,sys,json,io,os,re
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
S=sys.argv[1]; A=sys.argv[2:]; W,H=int(os.environ.get('W','490')),int(os.environ.get('H','300')); NV=int(os.environ.get('NV','1')); COR=os.environ.get('COR','#e2e3e1'); PORTA=os.environ.get('PORTA','8171'); PRE=os.environ.get('PRE','f')
V=[tuple(map(float,v.split(','))) for v in os.environ.get('V','32,0,14;36,180,14').split(';')]; POR=int(os.environ.get('N','16'))//len(V); COLS=int(os.environ.get('COLS','4'))
R=sorted(n for n in os.listdir('/home/claude/coroa/recursos/real') if os.path.exists(f'/home/claude/coroa/recursos/real/{n}/malha.json')); J={n:json.load(open(f'/home/claude/coroa/recursos/real/{n}/malha.json')) for n in R}
if not A: A=[n for n in R if not J[n].get('moto') and J[n].get('v')==2]
print(len(A)); s=subprocess.Popen(['python3','-m','http.server',PORTA],cwd='/home/claude/coroa',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for k in range(0,len(A),POR):
      arq=f'{S}/{PRE}{k//POR:02d}.jpg'
      if os.path.exists(arq): continue
      t=time.time(); g=b.new_page(); g.set_default_timeout(120000); g.goto(f'http://localhost:{PORTA}/tools/real/foto.html'); g.wait_for_function('window.pronto'); F=[]
      for n in A[k:k+POR]:
        q=J[n]['p']; MT=J[n].get('moto',0); g.evaluate('([n,p,t])=>import("/src/jogo/real3d.js").then(m=>{m.REAIS[n]={pasta:n,p,tex:{},volante:.4,moto:t,saida:[-.17,.33,-.45]}})',[n,q,MT])
        for az,gi,el in V:
          try:
            d,tr,c=g.evaluate('o=>foto(o)',dict(id=n,lugar='rua',cor=COR,acab='solida',az=az,el=el,dist=(3.3*q['L']/2.1 if MT else 6.0*(q['L']/4.6)**.8),fov=26.5,alvo=[0,.55 if MT or q['H']<1.6 else .75,0],giro=gi,n=1,w=W,h=H,dir=0,incl=0,nivel=NV,abertura=0)); i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); ImageDraw.Draw(i).text((6,4),f'{n} {tr}',fill='yellow')
          except Exception as e: print(n,'ERRO',str(e)[:200]); i=Image.new('RGB',(W,H))
          F.append(i)
      g.close(); o=Image.new('RGB',(W*COLS,H*-(-len(F)//COLS)))
      for z,i in enumerate(F): o.paste(i,(z%COLS*W,z//COLS*H))
      o.save(arq,quality=88); print(arq,round(time.time()-t),flush=True)
finally: s.kill()
