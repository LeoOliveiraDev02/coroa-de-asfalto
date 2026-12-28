#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
using namespace std; extern "C" void orto(int nt,const float*V,const uint32_t*I,const uint8_t*tex,int S,int lado,float w,float d,float h,int R,uint8_t*out){ // R já é o tamanho com sobreamostragem
 vector<float> z(R*R,-1e9f); for(int t=0;t<nt;t++){ float X[3],Y[3],Z[3],U[3],W[3]; for(int k=0;k<3;k++){ const float*v=V+I[t*3+k]*8; float x=v[0],y=v[1],q=v[2]; float a,b; switch(lado){case 0:a=x/w;b=q;break;case 1:a=-q/d;b=x;break;case 2:a=-x/w;b=-q;break;default:a=q/d;b=-x;} X[k]=(a+.5f)*R;Y[k]=(1-y/h)*R;Z[k]=b;U[k]=v[6];W[k]=v[7]; }
  float D=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if(fabsf(D)<1e-9f) continue; int x0=max(0,(int)floorf(min({X[0],X[1],X[2]}))),x1=min(R-1,(int)ceilf(max({X[0],X[1],X[2]}))),y0=max(0,(int)floorf(min({Y[0],Y[1],Y[2]}))),y1=min(R-1,(int)ceilf(max({Y[0],Y[1],Y[2]})));
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f,a=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/D,b=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/D,c=1-a-b; if(a<-.001f||b<-.001f||c<-.001f) continue; float q=c*Z[0]+a*Z[1]+b*Z[2]; int i=y*R+x; if(q<=z[i]) continue; z[i]=q; int u=min(S-1,max(0,(int)((c*U[0]+a*U[1]+b*U[2])*S))),v=min(S-1,max(0,(int)((c*W[0]+a*W[1]+b*W[2])*S))); const uint8_t*T=tex+(v*S+u)*4; out[i*5]=T[0];out[i*5+1]=T[1];out[i*5+2]=T[2];out[i*5+3]=T[3];out[i*5+4]=255; } } }
