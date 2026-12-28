# abre o jogo de verdade e roda um roteiro: joga.py saida.jpg colunas roteiro.js [largura altura toque]
import sys,base64,subprocess,time,io,os,json
HDP=os.environ.get('HD') # HD=/pasta testa o pacote em alta, decodificando o ASTC aqui porque o Chrome do servidor não lê esse formato
def hdrota(r):
  import astc_encoder as A
  u=r.request.url.split('/hd/')[1]
  if u=='lista.json': return r.fulfill(path=HDP+'/lista.json',content_type='application/json')
  f,q=u.split('?');s=int(q[2:]);L=json.load(open(HDP+'/lista.json'));m=next(v for v in L.values() if f in v['f']);b=open(HDP+'/'+f,'rb').read();c=hdrota.c.setdefault((m['b'],m['s']),A.ASTCContext(A.ASTCConfig(A.ASTCProfile.LDR_SRGB if m['s'] else A.ASTCProfile.LDR,m['b'],m['b'],1,10),threads=2));o=0;R=[]
  for i in range(m['m']):
    w,h=max(1,m['w']>>i),max(1,m['h']>>i);n=-(-w//m['b'])*-(-h//m['b'])*16
    if i>=s: R.append(bytes(c.decompress(b[o:o+n],A.ASTCImage(A.ASTCType.U8,w,h,1),A.ASTCSwizzle.from_str('RGBA')).data))
    o+=n
  r.fulfill(body=b''.join(R),content_type='application/octet-stream')
hdrota.c={}
from PIL import Image
from playwright.sync_api import sync_playwright
W=int(sys.argv[4]) if len(sys.argv)>4 else 412;H=int(sys.argv[5]) if len(sys.argv)>5 else 880;to=len(sys.argv)<=6
srv=subprocess.Popen(['python3','-m','http.server','8133'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);x=b.new_context(viewport={'width':W,'height':H},has_touch=to,is_mobile=to,device_scale_factor=float(os.environ.get('DSF','1')));g=x.new_page();g.set_default_timeout(290000);v=set()
    def lg(m):
      if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text and 'KHR' not in m.text and m.text[:160] not in v: v.add(m.text[:160]);print('LOG',m.text[:1500])
    g.on('console',lg);g.on('pageerror',lambda e:print('ERR',str(e)[:900],(e.stack or '')[:900]))
    def rota(r):
      u=r.request.url
      if 'three@0.180.0/build/' in u or 'three@0.180.0/examples/' in u: r.fulfill(path='/home/claude/coroa/node_modules/three/'+u.split('three@0.180.0/')[1],content_type='text/javascript')
      else: r.continue_()
    g.route('**/*cdn.jsdelivr.net/**',rota)
    if HDP: g.route('**/hd/*',hdrota);g.add_init_script("window.hdTeste=async(f,q,s)=>{ const b=new Uint8Array(await (await fetch('hd/'+f+'?s='+s)).arrayBuffer()),L=[]; let o=0; for(let i=s;i<q.m;i++){ const w=Math.max(1,q.w>>i),h=Math.max(1,q.h>>i); L.push({data:b.subarray(o,o+w*h*4),width:w,height:h}); o+=w*h*4; } return L; }")
    if os.environ.get('OP'): g.add_init_script("localStorage.setItem('coroa-op',"+json.dumps(os.environ['OP'])+")") # OP='{"nivel":3}' abre com outra opção
    g.goto('http://localhost:8133/index.html');g.wait_for_function('window.j&&window.j.ok',timeout=90000);t=time.time();F=[]
    g.evaluate('()=>{ j.manual=true; window.esp=ms=>new Promise(r=>setTimeout(r,ms)); window.cli=s=>{const b=typeof s==="string"?document.querySelector(s):s; if(!b) throw new Error("sem "+s); b.click();}; window.anda=async(s,f)=>{ if(f!==undefined) j.auto=f; for(let i=0;i<s*30;i++){ j.passo(1/30,false); if(i%15===0) await esp(0);} }; window.espera=async(f,ms=60000)=>{const t=Date.now(); while(!f()){ if(Date.now()-t>ms) throw new Error("demorou "+f); await esp(50);} }; }')
    def foto(n=None):
      g.evaluate('n=>{ for(let i=0;i<n;i++) j.passo(1/60,true); }',int(os.environ.get('Q','10')));F.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=88))))
    g.expose_function('foto',lambda:None)
    for bloco in open(sys.argv[3]).read().split('//FOTO'):
      if bloco.strip():
        d=g.evaluate('async()=>{'+bloco+'}')
        if isinstance(d,dict) and 'b64' in d: open(d['arq'],'wb').write(base64.b64decode(d['b64'])); d=d.get('txt')
        if d is not None: print('>',str(d)[:4000])
      foto()
    c=int(sys.argv[2]);h=F[0].height;w=F[0].width;o=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
    for i,m in enumerate(F):o.paste(m,(i%c*w,i//c*h))
    if o.width>1900: o=o.resize((1900,o.height*1900//o.width),Image.LANCZOS)
    o.save(sys.argv[1],quality=88);print(round(time.time()-t,1),'s')
finally: srv.kill()
