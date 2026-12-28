# enxuga.py <hd original> <saida>: tira as texturas que o jogo não usa mais e o maior tamanho das que não ganham nada na tela do celular
import sys,os,json
A,B=sys.argv[1:3]; L=json.load(open(A+'/lista.json')); N={}; tot=0; os.makedirs(B,exist_ok=True)
FORA=('pred/mosaico','pred/piso'); CORTA=lambda k:k=='dentro' or (k.startswith('tx/') and not k.startswith(('tx/asphalt_02','tx/rali_','tx/leafy_grass')))
for k,q in L.items():
  if k.startswith(FORA): continue
  c=CORTA(k); n=-(-q['w']//q['b'])*-(-q['h']//q['b'])*16
  for f in q['f']:
    s,d=f'{A}/{f}',f'{B}/{f}'
    if os.path.exists(d): os.remove(d)
    if c:
      with open(s,'rb') as h: h.seek(n); b=h.read()
      open(d,'wb').write(b); tot+=len(b)
    else: os.link(s,d); tot+=os.path.getsize(s)
  N[k]={**q,**(dict(w=q['w']//2,h=q['h']//2,m=q['m']-1) if c else {})}
json.dump(N,open(B+'/lista.json','w')); print(len(N),'texturas, %.0f MB'%(tot/1e6))
