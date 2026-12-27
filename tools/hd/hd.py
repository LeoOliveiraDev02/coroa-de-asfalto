# hd.py: monta o pacote HD do aplicativo. Texturas em ASTC, o formato que a placa do celular lê direto, sem descompactar na memória.
# uso: python3 hd.py <pasta tx-fonte> <saida> [grupo...]   grupos: tx cidade vidro facha lojas dentro ceu rali
# cada .bin guarda todos os tamanhos da imagem, do maior ao menor; lista.json diz como ler
import sys,os,json,cv2,glob,re,numpy as np,time,astc_encoder as A
S,O=sys.argv[1],sys.argv[2];G=sys.argv[3:] or 'tx cidade vidro facha lojas dentro ceu rali'.split();os.makedirs(O,exist_ok=True);cv2.setNumThreads(2)
SW=A.ASTCSwizzle.from_str('RGBA');_c={}
def ctx(bx,srgb):
  k=(bx,srgb)
  if k not in _c: _c[k]=A.ASTCContext(A.ASTCConfig(A.ASTCProfile.LDR_SRGB if srgb else A.ASTCProfile.LDR,bx,bx,1,40 if bx==4 else 48),threads=2)
  return _c[k]
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def reduz(a,srgb,normal):
  h,w=max(1,a.shape[0]//2),max(1,a.shape[1]//2)
  if srgb: # média em luz linear, para a textura não escurecer de longe
    t=(lin(np.arange(256,dtype=np.float32)/255)*65535).astype(np.uint16);q=np.dstack([cv2.LUT(a[...,:3],np.dstack([t]*3).reshape(1,256,3)) if False else t[a[...,:3]],a[...,3:].astype(np.uint16)*257]);q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,4).astype(np.float32)/65535;c=q[...,:3];c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);return (np.dstack([c,q[...,3:]])*255+.5).clip(0,255).astype(np.uint8)
  return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,-1)
def codifica(a,bx,srgb): # a: RGBA uint8 → bytes de todos os níveis
  o=[]
  while True:
    a=np.ascontiguousarray(a);h,w=a.shape[:2];im=A.ASTCImage(A.ASTCType.U8,w,h,1,a.tobytes());b=ctx(bx,srgb).compress(im,SW);n=((w+bx-1)//bx)*((h+bx-1)//bx)*16;assert len(b)==n,(len(b),n);o.append(b)
    if w==1 and h==1:break
    a=reduz(a,srgb,False)
  return b''.join(o),len(o)
L=json.load(open(O+'/lista.json')) if os.path.exists(O+'/lista.json') else {}
feito=lambda chave,camada=None:os.path.exists(f'{O}/'+re.sub(r'[/.]','_',chave)+(f'_{camada:02d}' if camada is not None else '')+'.bin') and chave in L
def salva(chave,a,bx,srgb,vira=True,camada=None,n=1):
  t=time.time();a=a if a.shape[2]==4 else np.dstack([a,np.full(a.shape[:2],255,np.uint8)]);a=a[::-1] if vira else a;b,m=codifica(a,bx,srgb);f=re.sub(r'[/.]','_',chave)+(f'_{camada:02d}' if camada is not None else '')+'.bin';open(f'{O}/{f}','wb').write(b)
  q=L.setdefault(chave,{'w':a.shape[1],'h':a.shape[0],'b':bx,'m':m,'s':int(srgb),'f':[]});q.update(w=a.shape[1],h=a.shape[0],b=bx,m=m,s=int(srgb))
  if camada is None:q['f']=[f]
  else:
    q['f']=sorted(set(q['f'])|{f});q['n']=n
  json.dump(L,open(O+'/lista.json','w'));print(chave,camada if camada is not None else '',a.shape[:2],round(len(b)/1e6,1),'MB',round(time.time()-t,1),'s',flush=True)
rd=lambda p,t=None,f=1:(lambda a:a if t is None or a.shape[0]==t else cv2.resize(a,(t,t),interpolation=cv2.INTER_AREA))(cv2.imread(p,f))
ph=lambda n,k:f'{S}/hd/ph/{n}_{k}.jpg'
def cor_altura(n,T=4096):
  d=rd(ph(n,'d'),T).astype(np.float32);ao=rd(ph(n,'a'),T)[...,2:3].astype(np.float32)/255;h=cv2.resize(cv2.imread(ph(n,'h'),0).astype(np.float32),(T,T),interpolation=cv2.INTER_CUBIC);lo,hi=np.percentile(h[::8,::8],[1,99]);h=np.clip((h-lo)/(hi-lo+1e-6),0,1);d*=.45+.55*ao;d+=(d-cv2.GaussianBlur(d,(0,0),1.6))*.30
  return np.dstack([d[...,::-1],h*150+105]).clip(0,255).astype(np.uint8)
def relevo(n,T=4096): a=rd(ph(n,'n'),T);g=rd(ph(n,'a'),T);return np.dstack([a[...,2],a[...,1],g[...,1]])
TX=sorted({os.path.basename(p)[:-7] for p in glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../../recursos/tx/*_d.webp') if 'rali' not in p})
if 'tx' in G:
  for n in TX:
   if not feito(f'tx/{n}_n.webp'): salva(f'tx/{n}_d.webp',cor_altura(n),4,True);salva(f'tx/{n}_n.webp',relevo(n),5,False)
if 'cidade' in G:
  for n in('asphalt_04','leafy_grass','aerial_grass_rock','forest_leaves_02','clay_roof_tiles_02'):
   if not feito(f'tx/{n}_n.webp'): salva(f'tx/{n}_d.webp',cor_altura(n),5,True);salva(f'tx/{n}_n.webp',relevo(n),6,False)
  import subprocess;T='/tmp/calc4k';os.makedirs(T,exist_ok=True);c=open(os.path.dirname(os.path.abspath(__file__))+'/../calcada.py').read().replace('N=1024','N=4096').replace('i*52','i*208').replace('j*52','j*208').replace('n*52','n*208').replace('(52,52,3)','(208,208,3)').replace('0:52','0:208').replace('X+Y<51','X+Y<207').replace('y+52','y+208').replace('x+52','x+208').replace('y+2:y+50','y+7:y+201').replace('x+2:x+50','x+7:x+201').replace('y:y+2,','y:y+7,').replace('x:x+2]','x:x+7]').replace('r.integers(4,9)','r.integers(16,36)').replace("ph/{a}__Diffuse.jpg","hd/ph/{a}_d.jpg").replace('(0,0),1.2)','(0,0),4)').replace('*60','*240').replace('.webp','.png').replace(",[cv2.IMWRITE_WEBP_QUALITY,86]",'');open(T+'/c.py','w').write(c);subprocess.run([sys.executable,T+'/c.py',S,T],check=True)
  for n,b,s_ in(('mosaico_d',4,True),('mosaico_n',5,False),('piso_d',4,True)): salva(f'pred/{n}.webp',cv2.imread(f'{T}/{n}.png')[...,::-1],b,s_)
if 'rali' in G: # precisa das imagens de tools/rali em <tx-fonte>/rali
  c=lambda n:cv2.imread(f'{S}/rali/{n}.png',-1)
  if not feito('tx/rali_pista_d.webp'): a=c('rali_pista_d');salva('tx/rali_pista_d.webp',np.dstack([a[...,2::-1],a[...,3]]),4,True)
  if not feito('tx/rali_pista_n.webp'): salva('tx/rali_pista_n.webp',c('rali_pista_n')[...,::-1],4,False)
  if not feito('ceu/neve.webp'): salva('ceu/neve.webp',c('ceu_neve')[...,::-1],4,False)
if 'ceu' in G:
  for n,h in {'tarde':'belfast_sunset_puresky','rosa':'the_sky_is_on_fire','chuva':'kloofendal_overcast_puresky','noite':'kloppenheim_02_puresky'}.items():
    a=cv2.imread(f'{S}/hd/ceu/{h}.hdr',-1).astype(np.float32);a=a[:a.shape[0]//2]
    if n=='rosa': a=cv2.resize(a[:int(a.shape[0]*.90)],(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
    med=float(np.median(a[::4,::4].mean(2)));e=(np.clip(a/(med*14),0,1)**(1/2.6)*255+np.random.default_rng(1).random(a.shape,np.float32)-.5).clip(0,255).astype(np.uint8);salva(f'ceu/{n}.webp',e[...,::-1],4,False)
VID='001 006 017 018B 019B 020B 021B 022B 023B 025B'.split()
if 'vidro' in G:
  for i,v in enumerate(VID):
    if feito('vidro_e',i): continue
    f=lambda k:(glob.glob(f'{S}/hd/fac/Facade{v}/*_{k}.jpg') or [None])[0];c=cv2.imread(f('Color'))[...,::-1];nn=cv2.imread(f('NormalGL'));ru=cv2.imread(f('Roughness'),0);me=f('Metalness');me=cv2.imread(me,0) if me else np.zeros(ru.shape,np.uint8);ao=f('AmbientOcclusion');c=c if not ao else (c*(.4+.6*(cv2.imread(ao,0)[...,None].astype(np.float32)/255))).astype(np.uint8)
    salva('vidro_c',c,5,True,False,i,len(VID));salva('vidro_r',np.dstack([nn[...,2],nn[...,1],ru]),6,False,False,i,len(VID));e=f('Emission');e=rd(e,2048)[...,::-1] if e else np.zeros((2048,2048,3),np.uint8);salva('vidro_e',e,6,True,False,i,len(VID))
DEN='phone_shop comfy_cafe auto_service autoshop_01 decor_shop gear_store witsand_woolshop gym_01 crossfit_gym warm_restaurant bush_restaurant warm_bar cowboy_town_saloon carpentry_shop_01 carpentry_shop_02 machine_shop_01 machine_shop_03 aft_lounge anniversary_lounge billiard_hall newman_cafeteria newman_lobby cinema_lobby kart_club storeroom small_workshop reading_room art_studio artist_workshop school_hall hotel_room lythwood_room lythwood_lounge hospital_room hospital_room_2 old_room childrens_hospital lebombo kiara_interior yoga_room cayley_interior en_suite wooden_lounge combination_room relax_inn_seaview_suite country_club unfinished_office cabin'.split()
if 'dentro' in G:
  for i,n in enumerate(DEN):
    if feito('dentro',i): continue
    a=cv2.imread(f'{S}/hd/int/{n}.jpg');H=a.shape[0];a=a[int(H*.18):int(H*.82)];a=cv2.resize(a,(4096,1280),interpolation=cv2.INTER_AREA).astype(np.float32);g=a.mean();a*=min(1.5,max(.7,(118/g)**.6));salva('dentro',a.clip(0,255).astype(np.uint8)[...,::-1],5,True,False,i,len(DEN))
if 'facha' in G or 'lojas' in G:
  MOSTRA={}
  def dobra(c,n,m,ppm,h): # dobra o tamanho e devolve a textura fina da parede, tirada da foto original em 4K
    H,W=h,c.shape[1];b=cv2.resize(c,(W*2,H*2),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);b+=(b-cv2.GaussianBlur(b,(0,0),1.5))*.6;t=int(m*ppm*2);f=cv2.resize(cv2.imread(ph(n,'d'),0),(t,t),interpolation=cv2.INTER_AREA).astype(np.float32);f=f/np.maximum(cv2.GaussianBlur(f,(0,0),6),8);return b,np.tile(f,(H*2//t+2,W*2//t+2))[:H*2,:W*2]
  PAR={**{f'f{i:02d}':('grey_plaster_02',2.4,80,1024) for i in range(12)},**{f'l{i:02d}':('beige_wall_001',2.4,170,512) for i in range(16)}}
  for n,(p,m,q,h) in PAR.items():
    if (n[0]=='f') and 'facha' not in G or (n[0]=='l') and 'lojas' not in G: continue
    c=cv2.imread(f'{S}/saida/{n}_c.png');r=cv2.imread(f'{S}/saida/{n}_r.png');b,f=dobra(c,p,m,q,h);k=cv2.resize(r[...,0],(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255;par=np.clip(1-k*4,0,1)[...,None];b=b*(1+(f[...,None]-1)*.9*par);r2=cv2.resize(r,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32);gx=cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3)*26;gy=cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3)*26;r2[...,2]-=gx*par[...,0];r2[...,1]+=gy*par[...,0]
    i=int(n[1:]);g='fachada' if n[0]=='f' else 'loja';N=12 if n[0]=='f' else 16;salva(g+'_c',b.clip(0,255).astype(np.uint8)[...,::-1],4,True,False,i,N);salva(g+'_r',r2.clip(0,255).astype(np.uint8)[...,::-1],5,False,False,i,N)
print('total',round(sum(os.path.getsize(p) for p in glob.glob(O+'/*.bin'))/1e6),'MB')
