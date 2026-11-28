#include <assert.h>
#include <stdio.h>
#include "render_guard.h"
int main(void){
    const size_t bytes=960u*544u*4u;
    assert(vtc_frame_bounds(0x1000,0x1000,bytes,960));
    assert(!vtc_frame_bounds(0x1001,0x1000,bytes,960));
    assert(!vtc_frame_bounds(0x1000,0x1000,bytes-1,960));
    assert(!vtc_frame_bounds(0x1000,0x2000,bytes,960));
    assert(!vtc_frame_bounds(0x1000,0x1000,bytes,2049));
    VtcFrameGate g={0};VtcFrameKey a={0x1000,0x1000,bytes},b={0x300000,0x300000,bytes},c={0x600000,0x600000,bytes};
    assert(!vtc_frame_observe(&g,a,960,1,10000));
    assert(!vtc_frame_observe(&g,b,960,1,20000));
    assert(!vtc_frame_observe(&g,a,960,1,30000));
    assert(vtc_frame_observe(&g,b,960,1,40000));
    assert(!vtc_frame_observe(&g,c,960,1,50000));
    assert(!vtc_frame_observe(&g,b,960,1,60000));
    assert(vtc_frame_observe(&g,a,960,1,70000));
    assert(!vtc_frame_observe(&g,a,960,1,400000));
    assert(!vtc_frame_observe(&g,a,1024,1,410000));
    vtc_frame_reset(&g);assert(!vtc_frame_observe(&g,a,960,1,420000));
    assert(!vtc_reflow_due(499999,500000,0,0));
    assert(vtc_reflow_due(500000,500000,0,0));
    assert(!vtc_reflow_due(900000,500000,1,0));
    assert(!vtc_reflow_due(900000,500000,0,1));
    assert(!vtc_reflow_due(900000,0,0,0));
    VtcPrefs p=PREF_DEFAULT;
    assert(vtc_panel_safe(p,896,256,3,4));
    assert(!vtc_panel_safe(p,897,256,3,4));
    assert(!vtc_panel_safe(p,896,257,3,4));
    assert(!vtc_panel_safe(p,896,256,4,4));
    p.py=500;assert(!vtc_panel_safe(p,896,256,0,1));
    puts("frame bounds, transition guard, debounce and panel bounds PASS");
}
