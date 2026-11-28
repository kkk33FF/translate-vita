#include <assert.h>
#include <stdio.h>
#include "panel_protocol.h"
int main(void){
    assert(vtc_touch_owner(0,900,40,1,0)==2);
    assert(vtc_touch_owner(2,100,100,1,0)==2);
    assert(vtc_touch_owner(1,900,40,1,0)==1);
    assert(vtc_touch_owner(0,900,40,0,0)==1);
    assert(vtc_touch_owner(0,100,420,1,1)==3);
    assert(vtc_touch_owner(0,100,420,1,0)==1);
    assert(vtc_touch_owner(3,0,0,0,0)==3);
    assert(vtc_touch_owner(0,944,80,1,0)==1);
    uint8_t p[VTC_PANEL_BYTES]={0};p[0]=0x80;p[VTC_PANEL_BYTES-1]=1;
    assert(vtc_panel_pixel(p,0,0)==1);
    assert(vtc_panel_pixel(p,1,0)==0);
    assert(vtc_panel_pixel(p,VTC_PANEL_W-1,VTC_PANEL_H-1)==1);
    puts("touch ownership and packed panel pixel tests PASS");
    return 0;
}
