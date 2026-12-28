# ve.py saida.jpg nomes... [--v az,giro;...]: fotografa os carros prontos com o motor do jogo (frente e traseira)
import subprocess,time,base64,sys,json,io,os
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
a=sys.argv[2:]; V=[(37,0),(37,-115)]; N=int(os.environ.get('N','5')); W,H=int(os.environ.get('W','760')),int(os.environ.get('H','428')); D=float(os.environ.get('D','6.1')); PORTA=os.environ.get('PORTA','8161')
if '--v' in a: i=a.index('--v'); V=[tuple(float(y) for y in x.split(',')) for x in a[i+1].split(';')]; a=a[:i]
s=subprocess.Popen(['python3','-m','http.server',PORTA],cwd='/home/claude/coroa',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5); F=[]
R=json.load(open('/home/claude/real/auto/carros.json'))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.set_default_timeout(200000)
    g.on('console',lambda m:print('LOG',m.text[:400]) if m.type=='error' and '404' not in m.text else None); g.on('pageerror',lambda e:print('ERR',str(e)[:400])); g.goto(f'http://localhost:{PORTA}/tools/real/foto.html'); g.wait_for_function('window.pronto')
    for n in a:
      if not os.path.exists(f'/home/claude/coroa/recursos/real/{n}/malha.json'): print('falta',n); continue
      J=json.load(open(f'/home/claude/coroa/recursos/real/{n}/malha.json')); q=J['p']; MT=J.get('moto',0); cor=json.load(open(f'/home/claude/real/auto/log/{n}.json'))['cor']; cor=R[n].get('cor',cor)
      g.evaluate('([n,p,t])=>import("/src/jogo/real3d.js").then(m=>{m.REAIS[n]={pasta:n,p,tex:{},volante:.4,moto:t,saida:[-.17,.33,-.45]}})',[n,q,MT])
      for az,gi in V:
        try:
          d,t,c=g.evaluate('o=>foto(o)',dict(id=n,lugar='parque' if MT else 'rua',cor=cor,acab='solida',az=az+(6 if MT else 0),el=6,dist=float(os.environ.get('MD','3.15'))*(q['L']/2.1) if MT else D*(q['L']/4.6)**.8,fov=26.5,alvo=[0,float(os.environ.get('MA','.58')) if MT else .6 if q['H']<1.6 else .75,0],giro=gi,n=N,w=W,h=H,dir=.25 if MT else .2,incl=0,nivel=int(os.environ.get('NV','0')),abertura=0,piloto=bool(os.environ.get('PIL')),quem=os.environ.get('QUEM') or None,tipo=os.environ.get('TIPO','naked'))); i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); ImageDraw.Draw(i).text((8,6),f'{n} {t} tri',fill='white'); F.append(i)
        except Exception as e: print(n,'ERRO',str(e)[:300]); F.append(Image.new('RGB',(W,H)))
finally: s.kill()
c=int(os.environ.get('C',str(len(V)*(2 if len(a)>2 else 1)))); o=Image.new('RGB',(W*c,H*-(-len(F)//c)))
for k,i in enumerate(F): o.paste(i,(k%c*W,k//c*H))
if o.width>1960: o=o.resize((1960,o.height*1960//o.width),Image.LANCZOS)
o.save(sys.argv[1],quality=90); print(o.size)
