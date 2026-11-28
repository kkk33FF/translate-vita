#ifndef VTC_PREFS_H
#define VTC_PREFS_H
#include "layout.h"
#define PREF_W_MAX 896u
#define PREF_H_MAX 256u
#define PREF_PAGE_BYTES (PREF_W_MAX*PREF_H_MAX/8u)
#define PREF_FIELDS 15u
#define PREF_CLOSE_W 40u
#define PREF_CLOSE_H 32u
typedef struct {unsigned px,py,pw,ph,font,opacity,light,input,effort;} VtcPrefs;
#define PREF_DEFAULT {48,380,864,144,26,100,0,1,1}
static inline int prefs_valid(VtcPrefs p){
    return p.pw>=256 && p.pw<=PREF_W_MAX && !(p.pw%8) && p.ph>=96 && p.ph<=PREF_H_MAX &&
        p.px<=960-p.pw && p.py<=544-p.ph && p.font>=16 && p.font<=36 &&
        p.opacity>=40 && p.opacity<=100 && p.light<=1 && p.input<=1 && p.effort<=3;
}
static inline VtcPrefs prefs_move(VtcPrefs p,int x,int y){
    p.px=vtc_clamp(x,960-p.pw);p.py=vtc_clamp(y,544-p.ph);return p;
}
static inline VtcPrefs prefs_resize(VtcPrefs p,int w,int h){
    int maxw=960-p.px;if(maxw>(int)PREF_W_MAX)maxw=PREF_W_MAX;
    int maxh=544-p.py;if(maxh>(int)PREF_H_MAX)maxh=PREF_H_MAX;
    p.pw=(unsigned)(w<256?256:w>maxw?maxw:w)&~7u;
    p.ph=(unsigned)(h<96?96:h>maxh?maxh:h);
    return p;
}
/* Hit order matches draw order. In settings and selection only plugin touches
   are accepted. Existing game-owned touches are never reassigned. */
static inline unsigned prefs_owner(VtcLayout v,VtcPrefs p,int x,int y,int visible,int result,int selecting,int menu){
    if(!visible)return 1;
    if(menu)return 9;
    if(vtc_inside(x,y,v.bx,v.by,64,64))return 2;
    if(vtc_inside(x,y,v.bx+11,v.by+70,42,42))return 4;
    if(selecting)return 5;
    if(result&&vtc_inside(x,y,p.px,p.py,p.pw,p.ph)){
        if(vtc_inside(x,y,p.px+p.pw-PREF_CLOSE_W,p.py,PREF_CLOSE_W,PREF_CLOSE_H))return 8;
        if(vtc_inside(x,y,p.px+p.pw-36,p.py+p.ph-36,36,36))return 7;
        if(y<(int)p.py+32)return 6;
        return 3;
    }
    return 1;
}
#endif
