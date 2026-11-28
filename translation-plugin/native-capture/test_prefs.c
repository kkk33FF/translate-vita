#include <assert.h>
#include <stdio.h>
#include "prefs.h"
int main(void){
    VtcPrefs p=PREF_DEFAULT;
    VtcLayout l={880,16,0,0,0,0};
    assert(prefs_valid(p));
    assert(p.input==1&&p.effort==1);
    VtcPrefs invalid=p;invalid.effort=4;assert(!prefs_valid(invalid));
    invalid=p;invalid.input=2;assert(!prefs_valid(invalid));
    assert(prefs_owner(l,p,80,390,1,1,0,0)==6);
    assert(prefs_owner(l,p,900,390,1,1,0,0)==8);
    assert(prefs_owner(l,p,900,390,1,0,0,0)==1);
    assert(prefs_owner(l,p,900,390,1,1,1,0)==5);
    assert(prefs_owner(l,p,900,390,1,1,0,1)==9);
    assert(prefs_owner(l,p,909,521,1,1,0,0)==7);
    assert(prefs_owner(l,p,100,430,1,1,0,0)==3);
    assert(prefs_owner(l,p,10,10,1,0,0,1)==9);
    assert(prefs_owner(l,p,800,200,1,0,1,0)==5);
    for(int x=-100;x<1200;x+=37)for(int y=-100;y<800;y+=29){
        VtcPrefs moved=prefs_move(p,x,y);
        assert(prefs_valid(moved));
        for(int w=-20;w<1200;w+=73)for(int h=-10;h<500;h+=33)
            assert(prefs_valid(prefs_resize(moved,w,h)));
    }
    puts("Panel bounds, resize and touch hit tests PASS");
}
