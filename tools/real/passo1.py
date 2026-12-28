# passo1.py: abre o modelo original, limpa, separa rodas e peças móveis, assa a oclusão nos vértices e grava os dados crus.
# uso: python3 passo1.py -- receita.py   (a receita define GLB, SAIDA, ESCALA, regras)
import bpy,sys,json,os,re,math
import numpy as np
R={}; exec(open(sys.argv[sys.argv.index('--')+1]).read(),R)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R['GLB']); S=bpy.context.scene
obs=[o for o in S.objects if o.type=='MESH']
if 'ANTES' in R: R['ANTES'](bpy,obs); obs=[o for o in S.objects if o.type=='MESH']
grupos={}
for o in obs:
    mt=o.data.materials[0].name if o.data.materials else '-'; r=R['regra'](o.name,mt)
    if r is None: bpy.data.objects.remove(o,do_unlink=True); continue
    o['no'],o['mt']=r[0],r[1]; o['vidro']=1 if r[1] in R['VIDROS'] else 0; grupos.setdefault(r,[]).append(o)
todos=[o for g in grupos.values() for o in g]
for o in todos:
    if not o.data.materials: o.data.materials.append(bpy.data.materials.new('x'))
B=bytearray(); P=[]; E=R.get('ESCALA',1.0); D=np.array(R.get('DESLOCA',(0,0,0)),'f')
def poe(a): 
    while len(B)%4: B.append(0)
    o=len(B); B.extend(a.tobytes()); return o
for (no,mt),l in grupos.items():
    Ps,Ns,Us,Is=[],[],[],[]; b=0
    for o in l:
        me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); M3=M[:3,:3]; nm=np.linalg.inv(M3).T
        nv=len(me.vertices); co=np.empty(nv*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@M3.T+M[:3,3]
        nt=len(me.loop_triangles); tl=np.empty(nt*3,'i'); me.loop_triangles.foreach_get('loops',tl); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); ln=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',ln); ln=ln.reshape(-1,3)@nm.T; ln/=np.linalg.norm(ln,axis=1,keepdims=True)+1e-9
        uv=np.zeros((len(me.loops),2),'f')
        if me.uv_layers: u=np.empty(len(me.loops)*2,'f'); me.uv_layers[0].data.foreach_get('uv',u); uv=u.reshape(-1,2)
        # junta cantos iguais
        k=np.concatenate([lv[tl][:,None].astype('f8'),np.round(ln[tl]*2000),np.round(uv[tl]*8192)],1); _,i1,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); q=tl[i1]
        if np.linalg.det(M3)<0: inv=inv.reshape(-1,3)[:,::-1].reshape(-1)
        Ps.append(co[lv[q]]); Ns.append(ln[q]); Us.append(uv[q]); Is.append(inv+b); b+=len(q)
    p=np.concatenate(Ps); n=np.concatenate(Ns); piv=np.array(R['PIVOS'].get(no,(0,0,0)),'f'); p=(p-piv+(D if no not in R['PIVOS'] else 0))*E
    # blender -> jogo: y para cima, frente em +z
    G=1 if R.get('FRENTE')!='Y+' else -1; p=np.stack([G*p[:,0],p[:,2],-G*p[:,1]],1).astype('f4'); n=np.stack([G*n[:,0],n[:,2],-G*n[:,1]],1).astype('f4'); u=np.concatenate(Us).astype('f4'); u[:,1]=1-u[:,1]; I=np.concatenate(Is).astype('u4')
    P.append(dict(no=no,mat=mt,n=len(p),t=len(I)//3,P=poe(p),N=poe(n),U=poe(u),I=poe(I),min=p.min(0).tolist(),max=p.max(0).tolist()))
# oclusão traçada por fora: rodas voltam para o lugar (e valem para os dois eixos), vidro não faz sombra
import subprocess
def pv(no): v=R['PIVOS'].get(no); return np.array([0,0,0],'f') if v is None else np.array([G*(v[0]+D[0])*E,(v[2]+D[2])*E,-G*(v[1]+D[1])*E],'f')
rd=lambda p,k,n,t='f4': np.frombuffer(B,t,n,p[k])
Tt=[]; Q=[]
for p in P:
    if p['mat'] in R['VIDROS']: continue
    c=rd(p,'P',p['n']*3).reshape(-1,3)+pv(p['no']); Tt.append(c[rd(p,'I',p['t']*3,'u4')].reshape(-1,9))
    for z in R.get('REPETE',{}).get(p['no'],[]): Tt.append((c+np.array([0,0,z],'f'))[rd(p,'I',p['t']*3,'u4')].reshape(-1,9))
for p in P: Q.append(np.concatenate([rd(p,'P',p['n']*3).reshape(-1,3)+pv(p['no']),rd(p,'N',p['n']*3).reshape(-1,3)],1))
np.concatenate(Tt).astype('f4').tofile('/tmp/tris.bin'); Qa=np.concatenate(Q).astype('f4'); u,inv=np.unique(np.round(Qa*np.array([5000]*3+[50]*3)).astype('i4'),axis=0,return_index=False,return_inverse=True)[0:2]; inv=inv.reshape(-1); first=np.empty(len(u),'i8'); first[inv]=np.arange(len(inv)); Qa[first].tofile('/tmp/pts.bin'); print(len(Qa),'->',len(u))
subprocess.run(['/home/claude/real/ao','/tmp/tris.bin','/tmp/pts.bin','/tmp/ao.bin',str(R.get('AMOSTRAS',96)),str(R.get('ALCANCE',3)),str(R.get('EPS',.0012))],check=True); ao=np.fromfile('/tmp/ao.bin','f4')[inv]; i=0
for p in P: a=ao[i:i+p['n']]; i+=p['n']; p['A']=poe(np.ascontiguousarray(a if p['mat'] not in R['VIDROS'] else np.maximum(a,.6)).astype('f4')); print(p['no'],p['mat'],p['n'],p['t'],'%.2f'%a.mean())
# sombra do céu no chão, em volta do veículo
from PIL import Image
CX=R.get('CHAO',(2.6,4.2)); NX,NZ=256,int(256*CX[1]/CX[0]); gx,gz=np.meshgrid((np.arange(NX)+.5)/NX*2*CX[0]-CX[0],(np.arange(NZ)+.5)/NZ*2*CX[1]-CX[1]); q=np.zeros((NX*NZ,6),'f4'); q[:,0]=gx.ravel(); q[:,1]=.002; q[:,2]=gz.ravel(); q[:,4]=1; q.tofile('/tmp/pts.bin')
subprocess.run(['/home/claude/real/ao','/tmp/tris.bin','/tmp/pts.bin','/tmp/ao.bin','400','30','.001'],check=True); a=np.fromfile('/tmp/ao.bin','f4').reshape(NZ,NX); os.makedirs(R['SAIDA'],exist_ok=True); Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(R['SAIDA']+'/chao.png'); print('chao',a.min(),a.mean())
piv={k:[float(G*(v[0]+D[0])*E),float((v[2]+D[2])*E),float(-G*(v[1]+D[1])*E)] for k,v in R['PIVOS'].items()}
os.makedirs(R['SAIDA'],exist_ok=True); open(R['SAIDA']+'/cru.bin','wb').write(B); json.dump(dict(chao=list(CX),pivos=piv,partes=P),open(R['SAIDA']+'/cru.json','w'))
if R.get('TEXTURAS'):
    for m,arqs in R['TEXTURAS'].items():
        for tipo,img in arqs.items():
            im=bpy.data.images.get(img)
            if im: im.filepath_raw=f"{R['SAIDA']}/{m}_{tipo}.png"; im.file_format='PNG'; im.save()
            else: print('sem',img)
print('ok',len(B)/1e6,'MB',sum(x['t'] for x in P))
