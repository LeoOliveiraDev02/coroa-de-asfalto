# v14.py <tx-fonte> <hd> [dentro calc tx longe letreiros]: texturas da versão 0.14. Salas em 4096, calçadas em 4096, chão e rocha dos portais e do rali de volta a 4096,
# fotos de longe dos prédios novos (tools/kit) e letreiros em alta. Tira do pacote o que os prédios antigos usavam
import sys,os;O_=os.path.dirname(os.path.abspath(__file__));Q=sys.argv[3:];sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],'nada'];_f=open(O_+'/hd.py').read();exec(_f.split("if 'tx' in G")[0]);DEN=None
import re as _r;exec('\n'.join(l for l in _f.split('\n') if l.startswith('DEN=')) or 'DEN=[]');T0=lambda k,c=None:L.get(k,{}).get('v')==14 and (c is None or c in L[k].get('ok',[]))
def marca(k,c=None): L[k]['v']=14;(L[k].setdefault('ok',[]).append(c) if c is not None else None);json.dump(L,open(O+'/lista.json','w'))
def solta(k): # o arquivo pode ser um atalho para o pacote antigo: apaga antes de gravar
    for p in glob.glob(f'{O}/{re.sub(r"[/.]","_",k)}*.bin'): os.path.exists(p) and os.stat(p).st_nlink>1 and os.remove(p)
if 'longe' in Q:
    R=O_+'/../../recursos/kit/';n=len(glob.glob(R+'l*.webp'))
    for i in range(n):
        for c,k in(('c','l'),('w','w')): a=cv2.imread(f'{R}{k}{i:02d}.webp',-1);a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA) if a.shape[2]==4 else a[...,::-1];salva('longe_'+c,np.ascontiguousarray(a),4,True,False,i,n)
if 'letreiros' in Q: a=cv2.imread('/tmp/w/letreiros4.png');salva('pred/letreiros.webp',cv2.resize(a,(4096,3840),interpolation=cv2.INTER_AREA)[...,::-1],4,True,False)
if 'dentro' in Q:
    if not T0('dentro'): solta('dentro')
    for i,n in enumerate(DEN):
        if T0('dentro',i): continue
        a=cv2.imread(f'{S}/hd/int/{n}.jpg');H=a.shape[0];a=a[int(H*.18):int(H*.82)];a=cv2.resize(a,(4096,1280),interpolation=cv2.INTER_AREA).astype(np.float32);a+=(a-cv2.GaussianBlur(a,(0,0),1.2))*.45;g=a.mean();a*=min(1.5,max(.7,(118/g)**.6));salva('dentro',a.clip(0,255).astype(np.uint8)[...,::-1],5,True,False,i,len(DEN));marca('dentro',i)
if 'calc' in Q:
    c=open(O_+'/v11.py').read();c=c[c.index('K=S+'):c.index("if 'parede' in Q")];c=c.replace('Q=sys.argv[4:]',"Q=['calc']").replace("salva('calc_d',cv2.resize(c8,(3072,3072),interpolation=cv2.INTER_AREA),6","salva('calc_d',c8,5").replace("salva('calc_n',cv2.resize(n8,(2048,2048),interpolation=cv2.INTER_AREA),5","salva('calc_n',n8,5");solta('calc_d');solta('calc_n');exec(c)
if 'tx' in Q:
    for n in TX:
        if not os.path.exists(ph(n,'d')): print('sem fonte',n);continue
        k=f'tx/{n}_d.webp'
        if T0(k) or k in L and L[k]['w']>=4096 and L[k]['b']==4: continue
        for z in(k,f'tx/{n}_n.webp'): solta(z)
        salva(k,cor_altura(n),4,True);salva(f'tx/{n}_n.webp',relevo(n),5,False);marca(k)
if 'limpa' in Q:
    for k in('predio5','parede_d','parede_n'):
        for f in L.pop(k,{}).get('f',[]): os.path.exists(f'{O}/{f}') and os.remove(f'{O}/{f}')
    json.dump(L,open(O+'/lista.json','w'));print('arquivos',len(glob.glob(O+'/*.bin')),round(sum(os.path.getsize(p) for p in glob.glob(O+'/*.bin'))/1e6),'MB')
