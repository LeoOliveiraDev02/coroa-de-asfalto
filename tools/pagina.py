# pagina.py <saida>: cópia do jogo para a página: cada veículo num arquivo só, só com o nível leve, sem as texturas que só o aplicativo usa (a página aceita 256 MB)
import sys,os,shutil,json,struct,glob
J=os.path.dirname(os.path.abspath(__file__))+'/..'; S=sys.argv[1]; shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
shutil.copytree(J+'/src',S+'/src'); shutil.copy(J+'/estilo.css',S)
h=open(J+'/index.html').read(); h=h.replace('<script type="importmap">','<script>window.PAK=1;window.semAstc=1</script>\n<script type="importmap">',1); assert 'PAK' in h; open(S+'/index.html','w').write(h)
shutil.copytree(J+'/recursos',S+'/recursos',ignore=lambda d,n:[x for x in n if x.endswith('.astc') or (x=='real' and d.endswith('recursos'))])
os.makedirs(S+'/recursos/real'); T=0; M=0
def junta(d,nomes,saida):
  I={}; B=[]; o=0
  for f in nomes: b=open(d+f,'rb').read(); I[f]=[o,len(b)]; B.append(b); o+=len(b)
  j=json.dumps(I,separators=(',',':')).encode(); c=struct.pack('<I',len(j))+j+b''.join(B); open(saida,'wb').write(c); return len(c)
for p in('gente','predios','rua','hq'): # as fotos de cada pasta num arquivo só
  l=sorted(f for f in os.listdir(f'{S}/recursos/{p}') if f.endswith('.webp')); print(p,junta(f'{S}/recursos/{p}/',l,f'{S}/recursos/{p}/fotos.bin')/1e6,'MB'); [os.remove(f'{S}/recursos/{p}/{f}') for f in l]
def leve(d,saida): # Volvar e Yamara, formato antigo: refaz a malha só com o nível leve
  J_=json.load(open(d+'malha.json')); A=open(d+'malha.bin','rb').read(); B=b''
  for p in J_['partes']:
    q=[n for n in p['n'] if n]; n=list(q[-1]); 
    for k,z in((0,n[1]*20),(2,n[3]*n[4]),(5,n[1]*8)):
      if n[k]<0: continue
      B+=b'\0'*(-len(B)%4); o=n[k]; n[k]=len(B); B+=A[o:o+z]
    p['n']=[n,n,n]
  t=saida+'.tmp/'; shutil.rmtree(t,ignore_errors=True); shutil.copytree(d,t); json.dump(J_,open(t+'malha.json','w'),separators=(',',':')); open(t+'malha.bin','wb').write(B); c=junta(t,sorted(os.listdir(t)),saida); shutil.rmtree(t); return c
for d in sorted(glob.glob(J+'/recursos/real/*/')):
  n=os.path.basename(d[:-1])
  if n in('4ef31792','e36f7c64'): continue # só servem para gerar o trânsito
  s=f'{S}/recursos/real/{n}.bin'; c=leve(d,s) if n in('sedan90','tri9') else junta(d,[f for f in sorted(os.listdir(d)) if f not in('n0.bin','n1.bin')],s); T+=c; M=max(M,c)
print('veículos %.0f MB, maior %.1f MB'%(T/1e6,M/1e6)); t=sum(os.path.getsize(os.path.join(r,f)) for r,_,q in os.walk(S) for f in q); n=sum(len(q) for _,_,q in os.walk(S)); print('total %.1f MB de 268, %d arquivos de 512'%(t/1e6,n)); assert t<268e6 and n<=512
