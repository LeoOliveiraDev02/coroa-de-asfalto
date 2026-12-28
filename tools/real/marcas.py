# marcas.py: cobre logotipos e placas de verdade que vieram nas texturas (rodar depois do auto.py). Retângulos em fração da imagem; cor vazia = cor em volta
import numpy as np,os,sys; from PIL import Image
R='/home/claude/coroa/recursos/real/'; T=(0,0,1,1); P='#d6d7d2'
M={'26ef15ad':{'t21':[(T,'')],'t22':[(T,'')],'t6':[((.08,.40,.62,.56),'')]},'d2e060f0':{'t21':[(T,'#e8e8e6')]},'394feedd':{'t1':[((.42,.58,.56,.76),'')]},'b713f2e7':{'t13':[((.33,.28,.74,.64),'')]},'384931e3':{'t34':[((.12,.33,.68,.64),'')]},'98ac6a4f':{'t36':[(T,'#c9cac6')]},'1a950b81':{'t15':[(T,P)],'t0':[((.55,0,.88,.32),'')],'t8':[((.48,.52,.88,.92),'')]},'fa6c6113':{k:[((.42,.40,.83,.72),'')] for k in('t11','t12','t24')},'1cc15628':{k:[((.33,.26,.67,.44),'')] for k in('t17','t5')},'6cf7f742':{'t10':[(T,'#3a3b3d')]},'2b509d1b':{'t5':[(T,'')]},'1fca5198':{'t6':[(T,'#5c0c10')]},'790c40cc':{'t41':[((.60,0,1,.46),''),((0,0,.30,.30),'')]},'96c16ea6':{'t6':[(T,'#151517')],'t7':[(T,'#151517')]},
'f59fafa2':{'t12':[((0,.64,.42,1),'')],'t13':[((0,.64,.42,1),'')],'t34':[((0,0,.32,.36),'')],'t9':[((0,0,.22,.76),'')]},'fec3fec2':{'t0':[((0,.72,.30,1),'')],**{k:[((.50,.60,.80,.97),'')] for k in('t15','t16','t6')},**{k:[((.66,.70,1,1),'')] for k in('t20','t38')},'t21':[((.18,.28,.82,.95),'')]},'2f88b85e':{**{k:[((.76,.0,.99,.24),'')] for k in('t11','t18','t32','t34','t44','t55','t60','t62','t64')},'t19':[((.38,0,1,1),'#8d8e90')]},'32964087':{'t1':[((.75,.68,1,1),'')]},'d233380e':{'t10':[((.70,.70,1,1),'')],'t27':[((0,0,.34,.36),'')],'t28':[((0,0,.34,.36),'')],'t8':[((.08,0,.92,.20),'')]},'0f46c24f':{'t17':[(T,'#8b8e92')]},'e4087350':{'t0':[((.03,.76,.62,1),'')]},'192ee303':{'t14':[((0,.76,1,1),'')]},'7ec4815d':{'t19':[(T,'#26282c')],'t21':[(T,'#8f1d1b')]},'4b8ca4f0':{'t4':[((.28,0,1,1),'#c9cac6')],'t3':[((.4425,.843,.451,.8655),''),((.4445,.6895,.4524,.7118),'')]},'a5737bf3':{'t5':[((.49,.026,.59,.074),'')]},'02232792':{'t5':[((.03,.08,.97,.32),'')],'t9':[((.32,.12,.78,.36),'')]},'ac20678e':{'t7':[(T,'#1c2026')]},'ae025c38':{'t1':[((.44,.42,.56,.55),'')]},'c5f0c7c1':{'t25':[((.38,.34,.62,.46),'')]},'bbcbdc69':{'t5':[((.72,0,1,.22),'')]},'5c0007c0':{'t2':[((0,.52,.95,.82),P)]},'f809616e':{'t9':[(T,P)]},'6f5f115c':{'t14':[(T,P)]},'a0feb719':{'t0':[(T,P)]},'b4e5ecc0':{'t5':[(T,P)]},'c530d12c':{'t21':[(T,P)]},'a4610817':{k:[((0,.16,.86,.56),'')] for k in('t26','t35')},'79dc0029':{'t6':[(T,'#101113')]},'8c98810c':{'t1':[((.462,.058,.54,.092),''),((.445,.352,.556,.397),''),((.445,.938,.556,.982),''),((.476,.703,.520,.738),'')],'t3':[((.465,.218,.532,.242),''),((.106,.376,.128,.462),''),((.866,.384,.888,.460),''),((.845,.012,.885,.133),''),((.34,.75,.372,.782),''),((.622,.75,.660,.782),''),((.34,.87,.39,.908),'')]},'4e19f98e':{'t1':[((.372,.652,.438,.722),'')],'t2':[((.885,.75,.935,.85),P)]},'83276f21':{'t1':[((.80,.40,1,.60),'')],'t5':[((x-.035,y-.035,x+.035,y+.035),'') for x in(.325,.50) for y in(.165,.36)],'t10':[((.76,.48,.88,.74),P)]}}
so=sys.argv[1:]; n=0
for i,q in M.items():
  if so and i not in so: continue
  for t,L in q.items():
    f=f'{R}{i}/{t}_cor.webp'
    if not os.path.exists(f): print('falta',i,t); continue
    im=Image.open(f); a=np.asarray(im.convert('RGBA')).copy(); h,w=a.shape[:2]
    for (x0,y0,x1,y1),c in L:
      X0,X1,Y0,Y1=[int(round(v)) for v in(x0*w,x1*w,y0*h,y1*h)]
      if c: cor=np.array([int(c[k:k+2],16) for k in(1,3,5)])
      else:
        b=max(2,w//40); m=np.zeros((h,w),bool); m[max(0,Y0-b):Y1+b,max(0,X0-b):X1+b]=1; m[Y0:Y1,X0:X1]=0; q_=a[m][:,:3] if m.any() else a.reshape(-1,4)[:,:3]; cor=np.median(q_,0)
      a[Y0:Y1,X0:X1,:3]=cor
    Image.fromarray(a if im.mode=='RGBA' else a[...,:3]).save(f,quality=88,method=5); n+=1
# relevo do emblema da perua e coroa do jogo no lugar dos emblemas tirados: centro (x, altura, z) e raio em metros
f=R+'4e19f98e/t1_nor.webp'
if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).copy(); h,w=a.shape[:2]; a[int(.645*h):int(.73*h),int(.365*w):int(.445*w)]=(128,128,255); Image.fromarray(a).save(f,quality=92,method=5)
f=R+'4e19f98e/t1_orm.webp'
if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).copy(); h,w=a.shape[:2]; a[int(.645*h):int(.73*h),int(.365*w):int(.445*w)]=np.median(a[int(.60*h):int(.64*h),int(.34*w):int(.47*w)].reshape(-1,3),0); Image.fromarray(a).save(f,quality=92,method=5)
if not so or '8c98810c' in so: # letreiro dourado por cima do desenho: preenche com o desenho em volta
  import cv2; f=R+'8c98810c/t3_cor.webp'; a=cv2.imread(f); h,w=a.shape[:2]; y0,y1,x0,x1=int(.505*h),int(.785*h),int(.462*w),int(.535*w); q=a[y0:y1,x0:x1].astype(int); m=((q[...,2]-q[...,0]>38)|((q.min(2)>120)&(np.arange(y1-y0)[:,None]>.93*(y1-y0)))).astype('u1'); g=np.zeros((h,w),'u1'); g[y0:y1,x0:x1]=cv2.dilate(m,np.ones((7,7),'u1')); cv2.imwrite(f,cv2.inpaint(a,g,5,cv2.INPAINT_TELEA),[cv2.IMWRITE_WEBP_QUALITY,90])
# letreiro que também está no relevo e no brilho
for i,t,(x0,y0,x1,y1) in(('4b8ca4f0','t4',(.28,0,1,1)),('a5737bf3','t5',(.49,.026,.59,.074)),*(('8c98810c',t_,r_) for t_ in('t1','t3') for r_,_ in M['8c98810c'][t_])):
  if so and i not in so: continue
  for k in('nor','orm'):
    f=f'{R}{i}/{t}_{k}.webp'
    if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).copy(); h,w=a.shape[:2]; q=a[int(y0*h):max(int(y0*h)+1,int(y1*h)),int(x0*w):int(x1*w)]; q[:]=(128,128,255) if k=='nor' else np.median(q.reshape(-1,3),0); Image.fromarray(a).save(f,quality=92,method=5)
import json
for i,e in {'1827be72':(0,.84,2.545,.098),'119c5e10':(0,.63,2.395,.10),'661dcab9':(.02,.47,2.24,.088),'378c7f32':(0,.59,2.155,.108),'060387fa':(0,.53,2.235,.084),'a100d545':(-.07,.49,2.255,.10),'5a387c25':(0,.57,2.035,.105),'31ac73f5':(-.006,1.0,2.165,.108),'4e19f98e':(0,0,0,0)}.items():
  f=f'{R}{i}/malha.json'; J=json.load(open(f))
  if e[3]: J['emb']=e; json.dump(J,open(f,'w'),separators=(',',':'))
print(n,'texturas limpas')
