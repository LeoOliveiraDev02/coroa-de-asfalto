# abre o jogo lendo SOMENTE os arquivos que o aplicativo baixou (pasta feita por tools/pacotes/teste) ou os de dentro de um APK antigo: joga_apk.py <pasta|jogo.apk> saida.jpg colunas roteiro.js [largura altura]
import sys,os,io,time,zipfile
from PIL import Image
from playwright.sync_api import sync_playwright
class Dados: # mesma conta do Jogo.java: nome na lista, arquivo guardado pelo resumo
  def __init__(s,d): s.d=d;s.l={q[4]:q[0] for q in(l[2:-1].split(' ',4) for l in open(d+'/lista.txt',encoding='utf-8') if l.startswith('f '))}
  def namelist(s): return['assets/www/'+n for n in s.l]
  def read(s,n): h=s.l[n[11:]];return open(f'{s.d}/{h[:2]}/{h}','rb').read()
Z=Dados(sys.argv[1]) if os.path.isdir(sys.argv[1]) else zipfile.ZipFile(sys.argv[1]);N=set(Z.namelist());W=int(sys.argv[5]) if len(sys.argv)>5 else 412;H=int(sys.argv[6]) if len(sys.argv)>6 else 880;C='https://appassets.androidplatform.net/'
TP={'html':'text/html','js':'text/javascript','css':'text/css','json':'application/json','webp':'image/webp','png':'image/png','jpg':'image/jpeg','svg':'image/svg+xml','woff2':'font/woff2','glb':'model/gltf-binary'};fora=set();falta=set()
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);x=b.new_context(viewport={'width':W,'height':H},has_touch=True,is_mobile=True,device_scale_factor=1);g=x.new_page();g.set_default_timeout(290000)
  g.on('console',lambda m:print('LOG',m.text[:400]) if m.type=='error' else None);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
  def rota(r):
    u=r.request.url.split('?')[0].split('#')[0]
    if not u.startswith(C):
      if not u.startswith(('blob:','data:')): fora.add(u)
      return r.fulfill(status=404,body='')
    n='assets/www/'+u[len(C):]
    if n not in N: falta.add(n);return r.fulfill(status=404,body='')
    r.fulfill(body=Z.read(n),content_type=TP.get(n.rsplit('.',1)[-1],'application/octet-stream'))
  g.route('**/*',rota);g.add_init_script("window.App={copiar(t){window.copiado=t},tela(k){window.telaPedida=k},dados(){return JSON.stringify(window.dadosTeste||{fase:'pronto',ocupado:false,erro:'',tem:true,atual:'0.10',versao:'0.10',nova:false,falta:0,total:1892164107})},procurar(){return window.dadosTeste?1:0},telaDados(){window.foi='dados'},conferir(){window.foi='conferir '+(window.foi||'')},jogar(){}}");g.goto(C+'index.html');g.wait_for_function('window.j&&window.j.ok');F=[]
  g.evaluate('()=>{ j.manual=true; window.esp=ms=>new Promise(r=>setTimeout(r,ms)); window.cli=s=>{const b=document.querySelector(s); if(!b) throw new Error("sem "+s); b.click();}; window.anda=async(s,f)=>{ if(f!==undefined) j.auto=f; for(let i=0;i<s*30;i++){ j.passo(1/30,false); if(i%15===0) await esp(0);} }; window.espera=async(f,ms=60000)=>{const t=Date.now(); while(!f()){ if(Date.now()-t>ms) throw new Error("demorou "+f); await esp(50);} }; }')
  for bloco in open(sys.argv[4]).read().split('//FOTO'):
    d=g.evaluate('async()=>{'+bloco+'}')
    if d is not None: print('>',str(d)[:900])
    g.evaluate('()=>{ j.passo(.001,true); }');F.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=88))))
  c=int(sys.argv[3]);h=F[0].height;w=F[0].width;o=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
  for i,m in enumerate(F):o.paste(m,(i%c*w,i//c*h))
  o.save(sys.argv[2],quality=88);print('pedidos para fora:',sorted(fora),'| faltando no APK:',sorted(falta))
