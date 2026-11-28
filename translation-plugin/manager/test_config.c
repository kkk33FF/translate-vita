#include <assert.h>
#include <stdio.h>
#include "config_edit.h"
int main(void){
    assert(vita_game_id("PCSG99991")&&vita_game_id("PCSA00001"));
    assert(!vita_game_id("PKGJ00002")&&!vita_game_id("ADRBUBMAN")&&!vita_game_id("PCSGABCDE"));
    const char orig[]="# test\r\n*KERNEL\r\nur0:tai/gamesd.skprx\r\n*main\nur0:tai/henkaku.suprx\n*PCSG99991\nux0:data/psv_translate_capture_v06.suprx\nother.suprx\n*PCSA00001\nfoo.suprx\n";
    VtcGame games[]={{"PCSG99991",0},{"PCSA00001",0},{"PCSB00002",0}};
    char out[VTC_CONFIG_MAX+1];size_t used;
    assert(config_scan(orig,strlen(orig),games,3)==0&&games[0].enabled&&!games[1].enabled);
    games[0].enabled=0;games[1].enabled=games[2].enabled=1;
    assert(config_render(orig,strlen(orig),games,3,out,sizeof(out)-1,&used)==0);out[used]=0;
    assert(!strstr(out,"v06.suprx")&&strstr(out,"other.suprx\n*PCSA00001\nfoo.suprx\n" VTC_PLUGIN "\n*PCSB00002\n" VTC_PLUGIN "\n"));
    assert(strstr(out,"# test\r\n*KERNEL\r\nur0:tai/gamesd.skprx\r\n*main\nur0:tai/henkaku.suprx\n"));
    assert(config_scan(out,used,games,3)==0&&!games[0].enabled&&games[1].enabled&&games[2].enabled);
    const char bad[]="*ALL\n" VTC_PLUGIN "\n";
    assert(config_scan(bad,strlen(bad),games,3)<0);
    const char dup[]="*PCSA00001\nfoo\n*PCSA00001\nbar\n";
    assert(config_scan(dup,strlen(dup),games,3)<0);
    puts("config edits, preservation, global rejection, duplicate rejection PASS");
}
