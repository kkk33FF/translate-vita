#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "capture_protocol.h"
int main(void){
    uint8_t data[32]={255,0,0,255,0,255,0,255,0,0,255,255,0,0,0,255,
                      0,0,0,255,255,255,255,255,0,0,0,255,0,0,0,255};
    uint8_t out[4]={0};VtcInfo r={.fw=3,.fh=2,.x=1,.y=0,.w=2,.h=2};
    assert(vtc_copy(out,sizeof(out),data,sizeof(data),4,0,&r)==0);
    assert(out[0]==149 && out[1]==28 && out[2]==255 && out[3]==0);
    assert(vtc_copy(out,3,data,sizeof(data),4,0,&r)<0);
    assert(vtc_copy(out,sizeof(out),data,24,4,0,&r)<0);
    r.x=3;assert(!vtc_valid(&r,4,0));r.x=1;assert(!vtc_valid(&r,4,123));
    assert(vtc_page_round(90000)==90112);assert(!vtc_fits(-1,1));assert(!vtc_fits(VTC_RESERVE,1));assert(vtc_fits(VTC_RESERVE+4096,4096));
    uint8_t h[VTC_HEADER_BYTES];char token[65];memset(token,'a',64);token[64]=0;vtc_header(h,token,&r);
    assert(memcmp(h,"VTC1",4)==0 && h[68]==0 && h[71]==3 && h[75]==2);
    puts("capture geometry, pixel conversion, bounds, reserve, protocol: PASS");return 0;
}
