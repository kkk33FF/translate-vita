#ifndef VTC_RENDER_GUARD_H
#define VTC_RENDER_GUARD_H
#include <stdint.h>
#include <stddef.h>
#include "prefs.h"
#define VTC_REFLOW_DELAY_US UINT64_C(500000)
#define VTC_OUTLINE_INTERVAL_US UINT64_C(33333)
#define VTC_FRAME_GAP_US UINT64_C(250000)
#define VTC_STABLE_FRAMES 3u
#define VTC_KNOWN_FRAMES 4u

typedef struct {uintptr_t base,mapped;size_t bytes;} VtcFrameKey;
typedef struct {
    VtcFrameKey seen[VTC_KNOWN_FRAMES];
    unsigned count,next,stable,pitch,sync;
    uint64_t last;
} VtcFrameGate;
static inline int vtc_frame_key_equal(VtcFrameKey a,VtcFrameKey b){
    return a.base==b.base && a.mapped==b.mapped && a.bytes==b.bytes;
}
static inline int vtc_frame_bounds(uintptr_t base,uintptr_t mapped,size_t bytes,unsigned pitch){
    if(!base||!mapped||(base&3u)||pitch<960||pitch>2048||base<mapped)return 0;
    size_t need=((size_t)543*pitch+960)*4u;
    return base-mapped<=bytes && need<=bytes-(base-mapped);
}
static inline void vtc_frame_reset(VtcFrameGate *g){*g=(VtcFrameGate){0};}
/* Normal double/triple-buffer rotation is accepted. Unknown buffers, pauses,
 * invalid submissions and pitch/sync changes require a fresh stable window. */
static inline int vtc_frame_observe(VtcFrameGate *g,VtcFrameKey key,unsigned pitch,unsigned sync,uint64_t now){
    if(!g->count||now<g->last||now-g->last>VTC_FRAME_GAP_US||g->pitch!=pitch||g->sync!=sync){
        vtc_frame_reset(g);g->pitch=pitch;g->sync=sync;
    }
    g->last=now;
    unsigned known=0;
    for(unsigned i=0;i<g->count;i++)if(vtc_frame_key_equal(g->seen[i],key)){known=1;break;}
    if(!known){g->seen[g->next]=key;g->next=(g->next+1)%VTC_KNOWN_FRAMES;if(g->count<VTC_KNOWN_FRAMES)g->count++;g->stable=0;}
    if(g->stable<VTC_STABLE_FRAMES)g->stable++;
    return g->stable>=VTC_STABLE_FRAMES;
}
static inline int vtc_reflow_due(uint64_t now,uint64_t deadline,int active,int menu){
    return deadline && now>=deadline && !active && !menu;
}
static inline int vtc_panel_safe(VtcPrefs p,unsigned w,unsigned h,unsigned page,unsigned pages){
    return prefs_valid(p)&&w>=256&&w<=PREF_W_MAX&&!(w%8)&&h>=96&&h<=PREF_H_MAX&&
        pages&&pages<=VTC_PANEL_PAGES&&page<pages&&(size_t)(w/8)*h*pages<=PREF_PAGE_BYTES*VTC_PANEL_PAGES;
}
#endif
