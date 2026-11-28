#include <assert.h>
#include <stdio.h>
#include "layout.h"
int main(void){
    VtcLayout v={880,16,0,0,0,0};
    assert(layout_valid(v));
    v=layout_move(v,-80,999);
    assert(v.bx==0&&v.by==432&&layout_valid(v));
    assert(layout_owner(v,0,10,440,1,0,0)==2);
    assert(layout_owner(v,0,20,505,1,0,0)==4);
    assert(layout_owner(v,1,20,505,1,0,1)==1);
    assert(layout_owner(v,0,850,100,1,0,1)==5);
    assert(layout_owner(v,2,850,100,1,0,0)==2);
    v=layout_box(v,930,460,820,20);
    assert(v.x==820&&v.y==20&&v.w==110&&v.h==440&&layout_valid(v));
    assert(!layout_valid(layout_box(v,10,10,12,12)));
    assert(layout_valid(layout_box(v,-10,-20,999,999)));
    puts("layout bounds, selection, drag, touch ownership PASS");
    return 0;
}
