# estudio.py saida.jpg colunas 'id|angulo|altura|distancia|opcoes' ...   (id pode ser só um pedaço do nome)
import subprocess,time,base64,io,sys,json
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8142'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5);v=set()
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(120000)
    def lg(m):
      if m.type=='error' and m.text[:120] not in v: v.add(m.text[:120]);print('LOG',m.text[:900])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:600],(e.stack or '')[:500]));g.goto('http://localhost:8142/tools/carros/estudio.html');g.wait_for_function('window.pronto');ids=g.evaluate('ids');F=[]
    for a in sys.argv[3:]:
      q=a.split('|');i=q[0] if q[0] in ids else next(x for x in ids if q[0] in x);n=[float(x) for x in q[1:4]] or [.75];op=json.loads(q[4]) if len(q)>4 else {};n+=[.95,6.6][len(n)-1:] if len(n)<3 else []
      F.append(Image.open(io.BytesIO(base64.b64decode(g.evaluate('([i,n,o])=>foto(i,...n,o)',[i,n,op]).split(',')[1]))));ImageDraw.Draw(F[-1]).text((8,6),i+' '+str(g.evaluate('tri()')),fill='white')
finally: s.kill()
c=int(sys.argv[2]);w,h=F[0].size;o=Image.new('RGB',(w*c,h*-(-len(F)//c)))
for i,m in enumerate(F):o.paste(m,(i%c*w,i//c*h))
if o.width>2000:o=o.resize((2000,o.height*2000//o.width),Image.LANCZOS)
o.save(sys.argv[1],quality=90)
