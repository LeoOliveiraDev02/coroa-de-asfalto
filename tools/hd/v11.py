# v11.py <tx-fonte> <hd> [calc parede predios]: texturas da versão 0.11. calc: calçadas e pátios em 3072; parede: grão de reboco, concreto e pedra;
# predios: os prédios pintados em 4096 (tools/predios/pred4.py) e gravados em 3072, múltiplo do bloco de 6, carregados só quando estão perto. Também grava as versões leves em recursos/pred
import sys,os; sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],'nada']+sys.argv[3:]; O_=os.path.dirname(os.path.abspath(__file__)); exec(open(O_+'/hd.py').read().split("if 'tx' in G")[0]); K=S+'/k4/'; R=O_+'/../../recursos/pred/'; Q=sys.argv[4:]
f1=lambda a,t='d',T=4096:rd(f'{K}{a}_{t}.jpg',T).astype('f4')/255
bl=lambda a,s:cv2.GaussianBlur(np.pad(a,((256,256),(256,256))+((0,0),)*(a.ndim-2),'wrap'),(0,0),s)[256:-256,256:-256]
def guarda(i,c,a,n): # cor em RGBA (a = altura/aspereza), relevo com a aspereza no azul
    c=np.clip(c,0,1); c=np.clip(c+(c-bl(c,1.4))*.35,0,1); r=f1(a,'r')[...,0]; r=np.tile(cv2.resize(r,(2048,2048),interpolation=cv2.INTER_AREA),(2,2)) if i==0 else r; n=np.dstack([n[...,2],n[...,1],r]); n8=(n*255+.5).clip(0,255).astype(np.uint8); c8=(c[...,::-1]*255+.5).clip(0,255).astype(np.uint8)
    salva('calc_d',cv2.resize(c8,(3072,3072),interpolation=cv2.INTER_AREA),6,True,vira=False,camada=i,n=8); salva('calc_n',cv2.resize(n8,(2048,2048),interpolation=cv2.INTER_AREA),5,False,vira=False,camada=i,n=8)
    if i>3: w=lambda x,k,q:cv2.imwrite(f'{R}calc{i}_{k}.webp',cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); w(c8,'d',86); w(n8,'n',84)
if 'calc' in Q:
    # mosaico português: cada pedrinha recebe uma cor inteira conforme a onda
    a='cobblestone_03'; r_=np.random.default_rng(4); T=2048; c=cv2.resize(f1(a),(T,T),interpolation=cv2.INTER_AREA).mean(2); L_=np.tile(c,(2,2)); lo=np.tile(bl(c,48),(2,2)); pe=(L_>lo*.93).astype('u1'); pe=cv2.morphologyEx(pe,cv2.MORPH_OPEN,np.ones((9,9),'u1')); pe=cv2.morphologyEx(pe,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); k,lb,st,ce=cv2.connectedComponentsWithStats(cv2.erode(pe,np.ones((9,9),'u1'))); print('pedras',k,flush=True)
    ix=cv2.distanceTransformWithLabels((lb==0).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; w=lb>0; mp=np.zeros(ix.max()+1,'i4'); mp[ix[w]]=lb[w]; full=mp[ix]; del ix,lb,w; u=ce/4096; f=(u[:,1]*2+.24*np.sin(2*np.pi*u[:,0]))%1; pr=f<.46; tom=r_.uniform(.86,1.12,k); cor=np.where(pr[:,None],np.array([[.055,.053,.050]]),np.array([[.50,.545,.565]]))*tom[:,None]; cor[~pr]*=1+r_.uniform(-.05,.05,(int((~pr).sum()),3)); cor=cor.astype('f4'); tx=np.clip(L_/np.maximum(lo,1e-3),.55,1.5).astype('f4'); del lo,L_; g=np.clip(cv2.GaussianBlur(pe.astype('f4'),(0,0),2.),0,1); li=np.zeros((4096,4096,3),'f4')
    for q,b in enumerate((.075,.088,.095)): li[...,q]=np.clip((cor[:,q][full]*g+(1-g)*b)*tx,0,1)**(1/2.2)
    del full,g,tx,pe; n=np.tile(cv2.resize(f1(a,'n'),(T,T),interpolation=cv2.INTER_AREA),(2,2,1)); guarda(0,li,a,n); del li,n
    for i,(a,ga,sat) in enumerate((('concrete_pavement',1.12,.45),('hexagonal_concrete_paving',.86,.35),('concrete_pavers_02',1.05,.55),('granite_tile_02',1.25,.12),('large_grey_tiles',.92,.6),('concrete_floor_damaged_01',1.7,.35),('precast_stone_paving',1.1,.4)),1):
        c=f1(a); m=c.mean(2,keepdims=True); c=(m+(c-m)*sat)*ga*(.5+.5*f1(a,'a')[...,:1]); guarda(i,c,a,f1(a,'n'))
if 'parede' in Q: # grão: cor dividida pela média em volta (0,5 = neutro) no RGB, altura no alfa; relevo e aspereza à parte
    for i,a in enumerate('beige_wall_001 grey_plaster_02 concrete_wall_006 concrete_wall_008'.split()):
        d=rd(ph(a,'d'),4096).astype('f4')/255; q=np.clip(d/np.maximum(bl(d,170),.02)*.5,0,1); q=cv2.resize(q,(2048,2048),interpolation=cv2.INTER_AREA); h=cv2.resize(cv2.imread(ph(a,'h'),0),(2048,2048)); n=rd(ph(a,'n'),2048); r=rd(ph(a,'a'),2048)[...,1]; print(a,'contraste %.3f'%q.std())
        c8=np.dstack([(q[...,::-1]*255+.5).astype('u1'),h]); n8=np.dstack([n[...,2],n[...,1],r]); salva('parede_d',c8,5,False,vira=False,camada=i,n=4); salva('parede_n',n8,5,False,vira=False,camada=i,n=4)
        cv2.imwrite(f'{R}par{i}_d.webp',cv2.cvtColor(cv2.resize(c8,(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(f'{R}par{i}_n.webp',cv2.resize(n8,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,84])
sys.path.insert(0,O_+'/../predios'); from vidro import vidro
if 'predios' in Q:
    P=list(json.load(open('/home/claude/pred/pred.json')))
    for i,u in enumerate(P):
        f=f'/home/claude/pred/saida4/{u}.png'
        if not os.path.exists(f) or feito('predio5',i) and '-f' not in Q: continue
        im=cv2.cvtColor(cv2.imread(f,-1),cv2.COLOR_BGRA2RGBA); im[...,3]=128+vidro(im[...,3])//2; im=np.dstack([cv2.resize(im[...,:3],(3072,3072),interpolation=cv2.INTER_AREA),cv2.resize(im[...,3],(3072,3072),interpolation=cv2.INTER_AREA)]); salva('predio5',im,6,True,vira=False,camada=i,n=38)
