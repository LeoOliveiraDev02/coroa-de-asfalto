# monta o APK sem Android Studio: python3 android/monta.py <pasta das ferramentas> <saida.apk>
# o APK leva só a tela de download e a lista assinada (pacotes/lista.txt). Os arquivos do jogo ficam em <ferramentas>/obra/www e vão para o GitHub com tools/pacotes/pacotes.py
# ordem de uma versão: monta.py ... --www (só junta os arquivos), pacotes.py, monta.py de novo se o aplicativo mudou
# ferramentas livres: aapt2, r8 e apksig (Google Maven), android-all (Maven Central, código aberto do Android), fontes Saira (npm, OFL)
import sys,os,re,shutil,subprocess,zipfile,secrets,glob
A=os.path.dirname(os.path.abspath(__file__));J=os.path.dirname(A);K=os.path.abspath(sys.argv[1]);S=os.path.abspath(sys.argv[2]);T=K+'/obra';VC,VN='11','0.10'
def roda(*c):
  r=subprocess.run(c,capture_output=True,text=True)
  if r.returncode: sys.exit(r.stdout+r.stderr)
  return r.stdout
g=lambda p:glob.glob(K+'/'+p)[0]
shutil.rmtree(T,ignore_errors=True);W=T+'/www';os.makedirs(W);os.makedirs(T+'/cls')
# 1. jogo com biblioteca e fontes locais
for d in('src','recursos'): shutil.copytree(f'{J}/{d}',f'{W}/{d}',copy_function=os.link)
three=f'{J}/node_modules/three';os.makedirs(W+'/three/build')
for f in('three.module.min.js','three.core.min.js'): shutil.copy(f'{three}/build/{f}',W+'/three/build/')
for f in set(re.findall(r"three/addons/([\w/.]+)",' '.join(open(p).read() for p in glob.glob(J+'/src/**/*.js',recursive=True)))):
  os.makedirs(os.path.dirname(f'{W}/three/jsm/{f}'),exist_ok=True);shutil.copy(f'{three}/examples/jsm/{f}',f'{W}/three/jsm/{f}')
if os.path.isdir(os.environ.get('HD','')): shutil.copytree(os.environ['HD'],W+'/hd',ignore=shutil.ignore_patterns('t'),copy_function=os.link);open(W+'/hd/embutido.json','w').write('{}')
shutil.copy(three+'/LICENSE',W+'/three/');os.makedirs(W+'/fontes');css=''
for fam,pas,ps in(('Saira','f1',(400,500,600,700)),('Saira Extra Condensed','f2',(500,600,700,800,900))):
  n=fam.lower().replace(' ','-');shutil.copy(f'{K}/{pas}/package/LICENSE',f'{W}/fontes/{n}-OFL.txt')
  for p in ps:
    f=f'{n}-latin-{p}-normal.woff2';shutil.copy(f'{K}/{pas}/package/files/{f}',W+'/fontes/');css+=f"@font-face{{font-family:'{fam}';font-weight:{p};src:url(fontes/{f}) format('woff2')}}\n"
open(W+'/estilo.css','w').write(css+open(J+'/estilo.css').read())
h=open(J+'/index.html').read();h=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n?','',h);h=re.sub(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/build/three\.module\.js','./three/build/three.module.min.js',h);h=re.sub(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/examples/jsm/','./three/jsm/',h)
assert 'https://' not in h;open(W+'/index.html','w').write(h)
if '--leve' in sys.argv: sys.exit(print('arquivos do jogo, sem o pacote HD, em',W)) # versão de Windows
if '--www' in sys.argv: assert os.path.isdir(W+'/hd'),'faltou HD=<pasta do pacote HD>';sys.exit(print('arquivos do jogo em',W))
# 2. aplicativo: tela de download, lista, recursos e código
P=T+'/assets/app';shutil.copytree(A+'/app',P);os.makedirs(P+'/fontes')
for f in set(re.findall(r'fontes/([\w.-]+)',open(P+'/baixar.html').read())): shutil.copy(f'{W}/fontes/{f}',P+'/fontes/')
shutil.copy(J+'/pacotes/lista.txt',P)
jar=g('android-all*.jar');aapt=K+'/aapt2/aapt2'
roda(aapt,'compile','--dir',A+'/res','-o',T+'/res.zip')
roda(aapt,'link','-I',jar,'--manifest',A+'/AndroidManifest.xml','-A',T+'/assets','--min-sdk-version','26','--target-sdk-version','34','--version-code',VC,'--version-name',VN,'-0','webp','-0','woff2','-0','png','-0','jpg','-0','bin','-0','astc','-o',T+'/base.apk',T+'/res.zip')
roda('javac','-Xlint:-options','-encoding','utf-8','--release','8','-cp',jar,'-d',T+'/cls',*glob.glob(A+'/java/**/*.java',recursive=True))
roda('java','-cp',g('r8-*.jar'),'com.android.tools.r8.D8','--release','--min-api','26','--lib',jar,'--output',T,*glob.glob(T+'/cls/**/*.class',recursive=True))
with zipfile.ZipFile(T+'/base.apk') as e,zipfile.ZipFile(T+'/junto.apk','w') as s:
  for i in[*e.infolist(),None]:
    n=i.filename if i else 'classes.dex';d=e.read(i) if i else open(T+'/classes.dex','rb').read();z=zipfile.ZipInfo(n,(2026,1,1,0,0,0));z.compress_type=i.compress_type if i else zipfile.ZIP_DEFLATED
    if z.compress_type==0: z.extra=b'\0'*((4-(s.fp.tell()+30+len(n.encode()))%4)%4)
    s.writestr(z,d)
# 3. assinatura: a mesma chave permite atualizar sem perder a carreira
ch=A+'/chave.p12';se=A+'/chave-senha.txt'
if not os.path.exists(ch):
  open(se,'w').write(secrets.token_urlsafe(18));roda('keytool','-genkeypair','-storetype','PKCS12','-keystore',ch,'-storepass',open(se).read(),'-alias','coroa','-keyalg','RSA','-keysize','3072','-validity','12000','-dname','CN=Coroa de Asfalto')
print(roda('java','-cp',g('apksig*.jar'),A+'/Assina.java',T+'/junto.apk',S,ch,open(se).read()).strip())
print(roda(aapt,'dump','badging',S).split('\n')[0],os.path.getsize(S)//1024,'KB')
