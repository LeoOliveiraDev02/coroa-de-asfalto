# mini.py saida.jpg ids... : folha com as miniaturas
import json,urllib.request,cv2,numpy as np,sys,ast,os
from concurrent.futures import ThreadPoolExecutor
A='/home/claude/modelos/'; V={}
for f in('cidade.json','veic.json'):
    for v in json.load(open(A+f)): V.setdefault(v['u'][:8],v)
os.makedirs('/tmp/mini',exist_ok=True)
def f(u):
    v=V[u[:8]]; p=f'/tmp/mini/{u[:8]}.jpg'; im=cv2.imread(p) if os.path.exists(p) else None
    if im is None:
        l=v.get('img'); l=ast.literal_eval(l) if isinstance(l,str) and l.startswith('[') else l; l=l if isinstance(l,list) else [l]
        try: im=cv2.imdecode(np.frombuffer(urllib.request.urlopen(urllib.request.Request(l[-1] if len(l)<3 else l[0],headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read(),'u1'),1); im=cv2.resize(im,(320,200),interpolation=cv2.INTER_AREA); cv2.imwrite(p,im)
        except Exception as e: im=np.zeros((200,320,3),'u1'); cv2.putText(im,str(e)[:40],(4,100),0,.4,(255,255,255),1)
    im=im.copy(); cv2.rectangle(im,(0,0),(320,17),(0,0,0),-1); cv2.putText(im,f"{u[:8]} {str(v.get('f',''))} {v['n'][:24]}".encode('ascii','ignore').decode(),(3,12),0,.38,(0,255,255),1); return im
G=list(ThreadPoolExecutor(8).map(f,sys.argv[2:])); K=int(os.environ.get('K',5))
while len(G)%K: G.append(np.zeros((200,320,3),'u1'))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(G[i:i+K]) for i in range(0,len(G),K)]),[1,82])
