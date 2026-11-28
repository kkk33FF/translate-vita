#ifndef VTC_PANEL_PROTOCOL_H
#define VTC_PANEL_PROTOCOL_H
#include <stdint.h>
#define VTC_PANEL_X 48
#define VTC_PANEL_Y 380
#define VTC_PANEL_W 864
#define VTC_PANEL_H 144
#define VTC_PANEL_STRIDE (VTC_PANEL_W/8)
#define VTC_PANEL_BYTES (VTC_PANEL_STRIDE*VTC_PANEL_H)
#define VTC_PANEL_PAGES 4
#define VTC_BUTTON_X 880
#define VTC_BUTTON_Y 16
#define VTC_BUTTON_W 64
#define VTC_BUTTON_H 64
static inline int vtc_inside(int x,int y,int l,int t,int w,int h){
    return x>=l && y>=t && x<l+w && y<t+h;
}
/* 0 unknown, 1 game-owned, 2 button-owned, 3 panel-owned. Ownership is
   established on touch-down and never changes when a finger drags. */
static inline unsigned vtc_touch_owner(unsigned old,int x,int y,int visible,int panel){
    if(old)return old;
    if(visible && vtc_inside(x,y,VTC_BUTTON_X,VTC_BUTTON_Y,VTC_BUTTON_W,VTC_BUTTON_H))return 2;
    if(visible && panel && vtc_inside(x,y,VTC_PANEL_X,VTC_PANEL_Y,VTC_PANEL_W,VTC_PANEL_H))return 3;
    return 1;
}
static inline int vtc_panel_pixel(const uint8_t *p,unsigned x,unsigned y){
    return (p[y*VTC_PANEL_STRIDE+x/8]>>(7-x%8))&1;
}
#endif
