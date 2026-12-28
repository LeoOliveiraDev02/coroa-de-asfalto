import cv2,numpy as np
def vidro(m,e=1): # vitrine com manchas (reflexo da foto confundido com parede) vira um vidro inteiro: envoltória de cada pedaço
    b=cv2.morphologyEx((m>128).astype('u1'),cv2.MORPH_CLOSE,np.ones((13//e|1,13//e|1),'u1')); n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=4); o=m.copy()
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<900//e**2 or min(w,h)<18//e: continue
        q=(l[y:y+h,x:x+w]==i).astype('u1'); c=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]; f=cv2.convexHull(np.concatenate(c)); H=cv2.fillConvexPoly(np.zeros_like(q),f,1)
        if q.sum()>.60*H.sum(): r=o[y:y+h,x:x+w]; r[H>0]=255
    return cv2.GaussianBlur(o,(0,0),.8/e)
