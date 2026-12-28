# divide os arquivos do jogo em pacotes para o GitHub e escreve a lista assinada:
#   python3 tools/pacotes/pacotes.py <pasta www> <saida> <versao> <versão mínima do aplicativo> "<nota curta para o jogador>" [apk antigo]
# arquivo que já estava na lista anterior continua no pacote antigo; só o que mudou vai para pacotes novos, e o jogador só baixa isso
# com um APK antigo, o que for igual ao de dentro dele é montado lá no GitHub, sem subir daqui (plano.json)
import sys,os,re,json,hashlib,subprocess,zipfile
J=os.path.abspath(os.path.dirname(__file__)+'/../..');W,S,VER,APP,NOTA=sys.argv[1:6];APK=next((a for a in sys.argv[6:] if a.endswith('.apk')),None);LIM=95_000_000
BASE='https://github.com/LeoOliveiraDev02/coroa-de-asfalto/releases/download/dados/';L=J+'/pacotes/lista.txt'
sha=lambda b:hashlib.sha256(b).hexdigest()
num,urls,velho=0,[],{}
if os.path.exists(L):
  for l in open(L,encoding='utf-8'):
    k,_,v=l.rstrip('\n').partition(' ')
    if k=='num':num=int(v)
    if k=='pacote':urls.append(v)
    if k=='f':h,t,p,o,n=v.split(' ',4);velho[h]=(int(t),int(p),int(o))
num+=1;arqs=[]
for d,_,fs in os.walk(W):
  for f in fs:
    p=os.path.join(d,f);n=os.path.relpath(p,W);h=hashlib.sha256()
    with open(p,'rb') as e:
      while b:=e.read(1<<22):h.update(b)
    assert '\n' not in n;arqs.append((n,h.hexdigest(),os.path.getsize(p),p))
arqs.sort();noapk={}
somem=[h for h in velho if h not in{a[1] for a in arqs}]
if sum(velho[h][0] for h in somem)>3e8 and '--encolhe' not in sys.argv:sys.exit(f'PAROU: {len(somem)} arquivos grandes sumiriam do jogo. Se for de propósito, some --encolhe no fim')
if APK:
  Z=zipfile.ZipFile(APK)
  for i in Z.infolist():
    if i.filename.startswith('assets/www/'):noapk[sha(Z.read(i))]=i.filename
# código primeiro, depois a cidade, os veículos e as texturas em alta
grupo=lambda n:0 if n.startswith(('src/','three/','fontes/')) or '/' not in n else 3 if n.startswith('hd/') else 2 if n.startswith('recursos/real/') else 1
novos={}
for n,h,t,p in arqs:
  if h not in velho and h not in novos:novos[h]=(h not in noapk,grupo(n),n,t,p)
os.makedirs(S,exist_ok=True)
for f in os.listdir(S):os.remove(S+'/'+f)
plano=[];lugar=dict(velho);at=None
def fecha():
  if at:
    at['f'].close();h=at['h'].hexdigest();q=S+'/'+at['nome']
    if at['daqui']:print(at['nome'],os.path.getsize(q),'sobe daqui')
    else:plano.append({'nome':at['nome'],'sha256':h,'itens':at['itens']});os.remove(q)
for h,(daqui,g,n,t,p) in sorted(novos.items(),key=lambda x:x[1][:3]):
  if at is None or at['daqui']!=daqui or at['pos']+t>LIM:
    fecha();nome=f'd{num:03}-{sum(u.startswith(BASE+f"d{num:03}-") for u in urls):02}.bin';urls.append(BASE+nome);at=dict(nome=nome,f=open(S+'/'+nome,'wb'),h=hashlib.sha256(),pos=0,daqui=daqui,itens=[],i=len(urls)-1)
  b=open(p,'rb').read();assert sha(b)==h;at['f'].write(b);at['h'].update(b);at['itens'].append(noapk.get(h));lugar[h]=(t,at['i'],at['pos']);at['pos']+=t
fecha()
# pacotes que ninguém usa mais saem da lista (o arquivo continua no GitHub para quem está na versão anterior)
usa=sorted({lugar[h][1] for _,h,_,_ in arqs});vira={p:i for i,p in enumerate(usa)}
T=f'coroa-pacotes 1\nnum {num}\napp {APP}\nversao {VER}\nnota {NOTA}\n'+''.join(f'pacote {urls[p]}\n' for p in usa)+''.join(f'f {h} {t} {vira[lugar[h][1]]} {lugar[h][2]} {n}\n' for n,h,t,_ in arqs)
b=T.encode();C=J+'/android/chave.p12';senha=open(J+'/android/chave-senha.txt').read()
ch=subprocess.run(['openssl','pkcs12','-in',C,'-nocerts','-nodes','-passin','env:SENHA'],env={**os.environ,'SENHA':senha},capture_output=True,check=True).stdout
r,w=os.pipe();os.write(w,ch);os.close(w)
a=subprocess.run(['openssl','dgst','-sha256','-sign',f'/dev/fd/{r}'],input=b,pass_fds=[r],capture_output=True,check=True).stdout
open(L,'wb').write(b+f'assina {a.hex()}\n'.encode())
if plano:json.dump(plano,open(S+'/plano.json','w'))
print(f'lista {num}: versão {VER}, {len(arqs)} arquivos, {sum(t for *_,t,_ in arqs)/1e9:.2f} GB; novos: {len(novos)} ({sum(v[3] for v in novos.values())/1e6:.0f} MB), sobem daqui {sum(v[3] for v in novos.values() if v[0])/1e6:.1f} MB')
