# pacote.py <saida do kit.py>: sombra de contato por raios em cada vértice e pacote do jogo (recursos/kit/malhas.bin e kit.json)
import sys,json,numpy as np,subprocess,os;sys.path.insert(0,'/home/claude/real/auto');import mo
D=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__))+'/../../recursos/kit/';os.makedirs(O,exist_ok=True);L=json.load(open(D+'/kit.json'));bl=[];o=0;li=[]
for m in L:
    z=np.load(f"{D}/{m['u']}.npz");a0=np.concatenate([z['V0'][:,:3],z['V1'][:,:3]]);mn,mx=a0.min(0),a0.max(0);c=(mn+mx)/2;s=float((mx-mn).max()/2);q=dict(u=m['u'],t=m['t'],w=m['w'],d=m['d'],h=m['h'],c=[round(float(x),4) for x in(*c,s)],n=[])
    for l in(0,1):
        V=z[f'V{l}'].astype('f4');I=z[f'I{l}'].astype('u4');P,N=V[:,:3],V[:,3:6]
        tr=np.concatenate([P[I].reshape(-1,9),np.array([[-400,0,-400,400,0,-400,400,0,400],[-400,0,-400,400,0,400,-400,0,400]],'f4')]).astype('f4');np.ascontiguousarray(tr).tofile('/tmp/kt');cen=np.zeros_like(P);np.add.at(cen,I.reshape(-1),np.repeat(P[I].mean(1),3,0));ct=np.zeros(len(P));np.add.at(ct,I.reshape(-1),1);cen/=np.maximum(ct,1)[:,None]
        pt=P+(cen-P)*np.minimum(.4,.16/np.maximum(np.linalg.norm(cen-P,axis=1),1e-3))[:,None];np.concatenate([pt,N],1).astype('f4').tofile('/tmp/kp');subprocess.run(['/home/claude/real/ao','/tmp/kt','/tmp/kp','/tmp/ko','48','5','.02'],check=True,capture_output=True);ao=np.clip(np.fromfile('/tmp/ko','f4'),0,1)
        W=np.zeros(len(V),dtype=[('p','<i2',3),('m','u1'),('s','u1'),('n','i1',3),('a','u1'),('u','<u2',2)]);W['p']=np.round((P-c)/s*32767);W['m']=V[:,8];W['s']=V[:,9].astype(int)%256;W['n']=np.round(N*127);W['a']=np.round(ao*255);W['u']=np.round(np.clip(V[:,6:8],0,63.9)/64*65535)
        B=np.frombuffer(W.tobytes(),'<i2').reshape(-1,8).copy();u,inv=np.unique(B,axis=0,return_inverse=True);inv=inv.reshape(-1);I=inv[I.reshape(-1)].astype('u4')
        # ordem dos vértices pela ordem de uso
        _,pr=np.unique(I,return_index=True);od=I[np.sort(pr)];nv=np.empty(len(u),'u4');nv[od]=np.arange(len(od));B=np.ascontiguousarray(u[od]);I=np.ascontiguousarray(nv[I]);a=mo.encV(B,len(B),16);b=mo.encI(I,len(B));q['n'].append([len(B),len(I),o,len(a),o+len(a),len(b)]);bl+=[a,b];o+=len(a)+len(b)
    li.append(q);print(q['u'],[n[:2] for n in q['n']],'ao %.2f'%ao.mean(),flush=True)
open(O+'malhas.bin','wb').write(b''.join(bl));json.dump(li,open(O+'kit.json','w'),separators=(',',':'));print(o/1e6,'MB')
