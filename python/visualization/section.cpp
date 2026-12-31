// Orthographic extrusion rasterizer. In screen coordinates aligned with span,
// intersect each profile strip once, then shade the exposed cap and skin.
#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
struct RGB{
 double r,g,b;
 RGB operator*(double a)const{return {r*a,g*a,b*a};}
 RGB operator+(RGB q)const{return {r+q.r,g+q.g,b+q.b};}
};
struct Slice{double lo=5,hi=-5,x=0,n=0,cp=0;};
inline double sat(double x){return clamp(x,0.,1.);}
inline double bell(double x){return 1./(1+x*x);}
extern "C" void paint(int w,int h,unsigned char* out,unsigned char* flow,double* pts,int m,double sa,double ca,double sb,double cb,double scale,double t,double pressure,double light){
 double length=hypot(sa,ca*sb),nx=ca*sb/length,ny=-sa/length,span=.59*length;
 int N=w*4;
 vector<Slice> cuts(2*N+1);
 for(int j=0;j<2;j++){
  double u0=0,v0=0;
  for(int i=0;i<m;i++){
   double *p=pts+5*(j*m+i);
   double X=ca*p[0],Y=-sa*sb*p[0]+cb*p[1];
   double u=(X*nx+Y*ny+1)*N,v=-X*ny+Y*nx;
   if(i && u!=u0)for(int k=ceil(min(u,u0));k<=max(u,u0);k++){
    auto &s=cuts[k];double a=(k-u0)/(u-u0),z=v0+a*(v-v0);
    s.lo=min(z,s.lo);
    if(z>s.hi){
     s.hi=z;s.x=p[-5]+a*(p[0]-p[-5]);s.n=p[-3]+a*(p[2]-p[-3]);s.cp=p[-2]+a*(p[3]-p[-2]);
    }
   }
   u0=u;v0=v;
  }
 }
 double inv=1./scale,px=1./w;
 #pragma omp parallel for num_threads(4)
 for(int row=0;row<h;row++){
  double y=(h*.5-row)*inv;
  for(int col=0;col<w;col++){
   int index=row*w+col;
   double x=(col-w*.5)*inv,u=nx*x+ny*y,v=-ny*x+nx*y;
   auto &s=cuts[clamp(int((u+1)*N+.5),0,2*N)];
   double l=bell((x+.19)*2.6)*bell((y-.045)*5);
   RGB c={4+10*l,11+26*l,22+39*l};
   if(flow[index])c=c+RGB{.22,.78,.91}*(flow[index]*sat(1.8-fabs(x)*2.6));
   double d=v-s.hi+span*.5;
   if(v>=s.lo-span*.5&&d<=span){
    double e=min(v-s.lo+span*.5,abs(d));
    if(d<0){
     double a=(x+.5*span*(-ny))/ca+.5;
     double g=.25+.48*bell((a-.14-.32*t)*3.8)+.15*bell((a-.78)*8)+.06*sin(y*3400+x*115);
     c=RGB{106,143,177}*g+RGB{13,25,40};
     c=c+RGB{90,112,126}*bell(e*600);
     if(e<.0015)c={183,226,241};
     if(e>.003&&e<.0041)c=c*.45;
    }else{
     double z=d/span,f=s.x+.5;
     double a=s.n+.14*z+.10*sa-.12*sb;
     double spec=.68*bell((a-.32-.12*t)*8)+.94*bell((a-.1-.05*t)*26)+.55*bell((a+.053)*17)+.9*bell((a-1.12)*6);
     double b=.11+.43*bell((f-.24)*4)+.28*z+spec*.75;
     c=RGB{156,190,216}*b+RGB{32,22,19}*spec;
     double q=sat((s.cp+1.38)/2.39);
     RGB p=q<.53?RGB{14,63,140}*(1-q/.53)+RGB{31,212,222}*(q/.53):RGB{31,212,222}*((1-q)/.47)+RGB{250,164,56}*((q-.53)/.47);
     c=c*(1-pressure)+ (p*(.72+.25*b)+RGB{70,75,80}*spec)*pressure;
     if(abs(z-.045)<.002||abs(z-.954)<.002)c=c*.51;
     if(abs(z-.05)<.0018||abs(z-.96)<.0018)c=c+RGB{49,82,107};
     if(abs(f-.72)<.0007)c=c*.55;
     if(d<.0015||span-d<.0012)c={160,233,251};
    }
    c=c*light;
   }
   out[3*index]=min(255.,c.r);out[3*index+1]=min(255.,c.g);out[3*index+2]=min(255.,c.b);
  }
 }
}
