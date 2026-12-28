# janelas.py: refaz a máscara de janela dos prédios em que a detecção pelo escuro pegou sombra e moldura (rodar depois de pred.py e antes de pacote.py)
import json,cv2,numpy as np,sys; D='/home/claude/pred/'; P=list(json.load(open(D+'pred.json')))
# índice: regra. azul = vidro mais azul que a parede; limpa = só tira o que é fino demais para ser janela
R={2:'azul',5:'azul',14:'azul',16:'azul',17:'azul',19:'fina',20:'azul',21:'azul',26:'azul',31:'azul',34:'nada',36:'azul',3:'limpa',7:'limpa',22:'limpa',30:'limpa'}
k=lambda n:np.ones((n,n),'u1')
def mascara(im,r):
    b,g,v=[im[...,i].astype('f4')/255 for i in range(3)]; lu=.3*v+.6*g+.1*b; a=(im[...,3]>128).astype('u1')
    if r=='azul': m=((np.maximum(b,g*.97)-v>.022+.05*lu)&(lu<.62)).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k(7)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k(9))
    elif r=='nada': return a*0
    else: m=cv2.morphologyEx(cv2.morphologyEx(a,cv2.MORPH_CLOSE,k(5)),cv2.MORPH_OPEN,k(9 if r=='fina' else 17))
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4); bom=np.zeros(n,'u1')
    for i in range(1,n):
        x,y,w,h,ar=s[i]; ch=ar/(w*h); bom[i]=ar>=160 and min(w,h)>=9 and (ch>.62 or ar>6000 and ch>.4)
        if bom[i] and ch>.62 and ar<20000: m[y:y+h,x:x+w]=2 # janela cheia, de canto reto
    return ((m==2)|((bom[l]==1)&(m>0))).astype('u1')*255
if __name__=='__main__':
    for i,r in R.items():
        f=D+f'saida/{P[i]}.png'; im=cv2.imread(f,-1); g=D+f'saida/{P[i]}.antes.png'
        import os
        if not os.path.exists(g): cv2.imwrite(g,im)
        else: im=cv2.imread(g,-1)
        q=mascara(im,r); print(i,r,'%.1f%% -> %.1f%%'%((im[...,3]>128).mean()*100,(q>0).mean()*100)); im[...,3]=q; cv2.imwrite(f,im)
