# glb.py: lê um GLB direto em numpy (posições já no mundo), materiais e imagens
import json,struct,numpy as np,io
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def abre(arq):
    d=open(arq,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=memoryview(d)[20+n+8:]
    ex=J.get('extensionsRequired',[]); 
    if any('draco' in e or 'meshopt' in e for e in ex): raise SystemExit('comprimido: '+str(ex))
    def ac(i,cru=False):
        a=J['accessors'][i]; c=NC[a['type']]; t=np.dtype(CT[a['componentType']]); q=a['count']
        if 'bufferView' not in a: return np.zeros((q,c),'f4')
        v=J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or t.itemsize*c
        if st==t.itemsize*c: x=np.frombuffer(B,t,q*c,o).reshape(q,c)
        else: x=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',(q-1)*st+t.itemsize*c,o),(q,t.itemsize*c),(st,1)).copy().view(t).reshape(q,c)
        if a.get('normalized') and t.kind in 'iu': x=x.astype('f4')/np.iinfo(t).max
        return x
    def mat4(nd):
        if 'matrix' in nd: return np.array(nd['matrix'],'f8').reshape(4,4).T
        M=np.eye(4); 
        if 'rotation' in nd:
            x,y,z,w=nd['rotation']; M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
        if 'scale' in nd: M[:3,:3]=M[:3,:3]*np.array(nd['scale'])
        if 'translation' in nd: M[:3,3]=nd['translation']
        return M
    pr=[]; pilha=[(i,np.eye(4),'') for i in J['scenes'][J.get('scene',0)]['nodes']]
    while pilha:
        i,M,no=pilha.pop(); nd=J['nodes'][i]; W=M@mat4(nd); nm=nd.get('name',''); cam=(no+'/'+nm)[-120:]
        for f in nd.get('children',[]): pilha.append((f,W,cam))
        if 'mesh' not in nd: continue
        me=J['meshes'][nd['mesh']]
        for p in me['primitives']:
            if p.get('mode',4)!=4 or 'POSITION' not in p['attributes']: continue
            A=p['attributes']; P=ac(A['POSITION']).astype('f8')@W[:3,:3].T+W[:3,3]; I=ac(p['indices']).reshape(-1).astype('i8') if 'indices' in p else np.arange(len(P)); I=I[:len(I)//3*3].reshape(-1,3)
            N=None
            if 'NORMAL' in A: N=ac(A['NORMAL']).astype('f8')@np.linalg.pinv(W[:3,:3]); l=np.linalg.norm(N,axis=1,keepdims=True); N=(N/np.maximum(l,1e-12)).astype('f4')
            if np.linalg.det(W[:3,:3])<0: I=I[:,::-1]
            U=ac(A['TEXCOORD_0']).astype('f4') if 'TEXCOORD_0' in A else np.zeros((len(P),2),'f4')
            pr.append(dict(no=cam+'|'+me.get('name',''),m=p.get('material',-1),P=P.astype('f4'),N=N,U=U,I=I))
    def tex(t):
        if not t: return None
        x=J['textures'][t['index']]; s=x.get('source'); 
        if s is None: s=next(iter(x.get('extensions',{}).values()),{}).get('source')
        k=t.get('extensions',{}).get('KHR_texture_transform',{}); return (s,tuple(k.get('scale',(1,1))),tuple(k.get('offset',(0,0))),t.get('scale',1)) if s is not None else None
    ms=[]
    for m in J.get('materials',[]):
        p=m.get('pbrMetallicRoughness',{}); e=m.get('extensions',{}); sg=e.get('KHR_materials_pbrSpecularGlossiness'); c=list(p.get('baseColorFactor',(1,1,1,1))); r=p.get('roughnessFactor',1); me=p.get('metallicFactor',1); tc=tex(p.get('baseColorTexture')); to=tex(p.get('metallicRoughnessTexture'))
        if sg: c=list(sg.get('diffuseFactor',(1,1,1,1))); r=1-sg.get('glossinessFactor',1); sp=max(sg.get('specularFactor',(1,1,1))); me=0 if sp<.35 else min(1,(sp-.2)/.6); tc=tex(sg.get('diffuseTexture')); to=None; c[:3]=[max(a,b) if me>.4 else a for a,b in zip(c[:3],sg.get('specularFactor',(1,1,1)))]
        ms.append(dict(n=m.get('name','?'),c=c,r=r,me=me,tc=tc,to=to,tn=tex(m.get('normalTexture')),te=tex(m.get('emissiveTexture')),e=max(m.get('emissiveFactor',(0,0,0)))*(e.get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1)),am=m.get('alphaMode','OPAQUE'),ac=m.get('alphaCutoff',.5),tr=e.get('KHR_materials_transmission',{}).get('transmissionFactor',0),cc=e.get('KHR_materials_clearcoat',{}).get('clearcoatFactor',0)))
    ms.append(dict(n='sem',c=[.5,.5,.5,1],r=.5,me=0,tc=None,to=None,tn=None,te=None,e=0,am='OPAQUE',ac=.5,tr=0,cc=0))
    def img(i):
        from PIL import Image; Image.MAX_IMAGE_PIXELS=None
        v=J['images'][i]; b=J['bufferViews'][v['bufferView']]; o=b.get('byteOffset',0); return Image.open(io.BytesIO(bytes(B[o:o+b['byteLength']])))
    return pr,ms,img
