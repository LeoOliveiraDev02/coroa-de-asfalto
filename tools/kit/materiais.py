# materiais.py <tx-fonte> <hd>: as 25 paredes dos prédios montados, a partir de fotos livres em 4K (Poly Haven CC0 e ambientCG CC0)
# cor em ASTC 6x6 (4096) e relevo + aspereza em 5x5 (2048). Camada "neutra" fica cinza-média para o jogo pintar de qualquer cor
import sys,os;O_=os.path.dirname(os.path.abspath(__file__));Q=sys.argv[3:];sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],'nada'];exec(open(O_+'/../hd/hd.py').read().split("if 'tx' in G")[0]);K='/home/claude/kit/src/';R=O_+'/../../recursos/kit/';os.makedirs(R,exist_ok=True)
# nome, neutra (0 a 1), saturação, brilho médio alvo (linear; 0 = deixa), força do relevo
M=[('painted_plaster_wall',1,.25,.5),('white_plaster_02',1,.45,.5),('white_rough_plaster',1,.6,.5),('blue_plaster_weathered',1,.12,.5),('concrete_wall_008',0,.45,.30),('concrete_layers_02',0,.8,.25),('concrete_wall_009',0,.7,.36),('concrete_slab_wall',0,.7,.42),('red_brick',0,.92,.17),('brick_wall_11',0,.9,.13),('whitewashed_brick',1,.7,.5),('exterior_wall_cladding_02',0,.85,.10),('rounded_square_tiled_wall',0,.8,.24),('Tiles133A',1,.10,.5),('stone_tile_wall',0,.7,.40),('Tiles142',0,.45,.42),('rectangular_facade_tiles',0,.8,.085),('large_sandstone_blocks_01',0,.42,.30),('Granite005A',0,.55,.26),('Tiles140',0,.6,.07),('painted_metal_shutter',1,.15,.5),('box_profile_metal_sheet',1,.05,.5),('wood_plank_wall',0,1.,.075),('clay_roof_tiles_02',0,.85,.17),('bitumen',0,.6,.06)]
bl=lambda a,s:cv2.resize(cv2.GaussianBlur(np.pad(cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA),((64,64),(64,64))+((0,0),)*(a.ndim-2),'wrap'),(0,0),s/8)[64:-64,64:-64],a.shape[1::-1],interpolation=cv2.INTER_LINEAR)
so=[int(x) for x in Q if x.isdigit()]
for i,(t,neu,sat,alvo) in enumerate(M):
    if so and i not in so: continue
    if feito('kit_n',i) and feito('kit_d',i) and not so: continue
    d=lin(rd(K+t+'_d.jpg',4096)[...,::-1].astype('f4')/255); ex=lambda k:os.path.exists(f'{K}{t}_{k}.jpg'); m=rd(K+t+'_m.jpg',4096) if ex('m') else None; ao=(m[...,2] if m is not None else rd(K+t+'_a.jpg',4096)[...,0] if ex('a') else np.full(d.shape[:2],255,'u1')).astype('f4')/255; ru=m[...,1] if m is not None else rd(K+t+'_r.jpg',4096)[...,0]
    if t=='rectangular_facade_tiles': pass
    L_=d@np.array([.25,.65,.10],'f4'); me=float(L_.mean()); lo=bl(L_,360)/me; d=d/np.maximum(lo,.3)[...,None]**.55 # tira parte da mancha grande que denuncia a repetição
    L_=d@np.array([.25,.65,.10],'f4'); me=float(L_.mean()); cr=d.reshape(-1,3).mean(0)/me; c=d/cr**(1 if neu else 0); c=L_[...,None]+(c-L_[...,None])*sat; c=c*(alvo*(.92 if neu else 1)/me)*(.35+.65*ao)[...,None]; c=c*(alvo*(.92 if neu else 1)/float((c@np.array([.25,.65,.10],'f4')).mean()))
    c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); s=np.clip(s+(s-cv2.GaussianBlur(s,(0,0),1.5))*.35,0,1); c8=(s*255+.5).astype('u1'); n=rd(K+t+'_n.jpg',4096); n8=np.dstack([n[...,2],n[...,1],ru])
    salva('kit_d',c8,6,True,vira=False,camada=i,n=25); salva('kit_n',cv2.resize(n8,(2048,2048),interpolation=cv2.INTER_AREA),5,False,vira=False,camada=i,n=25)
    w=lambda x,k,q:cv2.imwrite(f'{R}{k}{i:02d}.webp',cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); w(c8,'d',86); w(n8,'n',82); print(i,t,'média',c8.reshape(-1,3).mean(0).round(),flush=True)
