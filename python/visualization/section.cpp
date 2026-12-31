// Orthographic, depth-ordered section renderer for the two-dimensional CFD mesh.
// Fill convex quads at pixel centers. Each projected cell retains its own color.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>
using namespace std;

extern "C" void paint(int w,int h,unsigned char* out,const double* quad,
                      const unsigned char* colors,int count){
    for(int i=0;i<count;i++,quad+=8){
        double low=quad[1],high=low;
        for(int k=3;k<8;k+=2){low=min(low,quad[k]);high=max(high,quad[k]);}
        for(int j=max(0,int(ceil(low-.5))); j<min(h,int(ceil(high-.5)));j++){
            double left=w,right=0,y=j+.5;
            for(int k=0;k<8;k+=2){
                int l=(k+2)%8;
                double a=quad[k+1],b=quad[l+1];
                if((a<=y)==(b<=y))continue;
                double x=quad[k]+(y-a)*(quad[l]-quad[k])/(b-a);
                left=min(left,x);right=max(right,x);
            }
            int first=max(0,int(ceil(left-.5))),last=min(w,int(ceil(right-.5)));
            for(int x=first;x<last;x++)memcpy(out+3*(j*w+x),colors+3*i,3);
        }
    }
}
