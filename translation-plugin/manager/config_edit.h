#ifndef VTC_CONFIG_EDIT_H
#define VTC_CONFIG_EDIT_H
#include <stddef.h>
#include <string.h>
#include <stdint.h>
#define VTC_CONFIG_MAX 65536u
#define VTC_PLUGIN "ux0:data/psv_translate_capture_v08.suprx"
#define VTC_TITLE_MAX 512
typedef struct {char id[10];int enabled;} VtcGame;
static inline int title_valid(const char *s){
    if(strlen(s)!=9)return 0;
    for(unsigned i=0;i<9;i++)if(!((s[i]>='A'&&s[i]<='Z')||(s[i]>='0'&&s[i]<='9')))return 0;
    return 1;
}
/* Official Vita title IDs; homebrew frequently also uses CATEGORY=gd. */
static inline int vita_game_id(const char *s){
    if(!title_valid(s)||memcmp(s,"PCS",3)||s[3]<'A'||s[3]>'Z')return 0;
    for(unsigned i=4;i<9;i++)if(s[i]<'0'||s[i]>'9')return 0;
    return 1;
}
static inline void trim_span(const char **s,size_t *n){
    while(*n&&(**s==' '||**s=='\t')){(*s)++;(*n)--;}
    while(*n&&((*s)[*n-1]=='\r'||(*s)[*n-1]=='\n'||(*s)[*n-1]==' '||(*s)[*n-1]=='\t'))(*n)--;
}
static inline int own_plugin(const char *s,size_t n){
    const char prefix[]="ux0:data/psv_translate_capture_v";
    const char suffix[]=".suprx";
    if(n!=sizeof(prefix)-1+2+sizeof(suffix)-1||memcmp(s,prefix,sizeof(prefix)-1)||memcmp(s+n-(sizeof(suffix)-1),suffix,sizeof(suffix)-1))return 0;
    unsigned k=sizeof(prefix)-1;
    return s[k]=='0'&&s[k+1]>='1'&&s[k+1]<='8';
}
static inline int find_game(const VtcGame *g,unsigned count,const char *s,size_t n){
    if(n!=9)return -1;
    for(unsigned i=0;i<count;i++)if(!memcmp(g[i].id,s,9))return (int)i;
    return -1;
}
static inline int append_bytes(char *out,size_t cap,size_t *used,const char *s,size_t n){
    if(n>cap-*used)return -1;
    memcpy(out+*used,s,n);*used+=n;return 0;
}
/* Reject NULs and a translator in any global/system section. Preserve all
 * other bytes, including comments, CRLF, and plugins under unknown titles.
 * Duplicate title sections are refused rather than guessing parser behavior. */
static inline int config_scan(const char *in,size_t len,VtcGame *games,unsigned count){
    if(!len||len>VTC_CONFIG_MAX||count>VTC_TITLE_MAX||memchr(in,0,len))return -1;
    unsigned char headers[VTC_TITLE_MAX]={0};
    int section=-1,system_section=1;
    for(unsigned i=0;i<count;i++){if(!title_valid(games[i].id))return -1;games[i].enabled=0;}
    for(size_t pos=0;pos<len;){
        size_t end=pos;while(end<len&&in[end]!='\n')end++;if(end<len)end++;
        const char *s=in+pos;size_t n=end-pos;trim_span(&s,&n);
        if(n&&s[0]=='*'){
            section=find_game(games,count,s+1,n-1);
            system_section=n!=10||!memcmp(s+1,"NPXS",4);
            if(section>=0&&headers[section]++)return -2;
        }else if(own_plugin(s,n)){
            if(system_section)return -3;
            if(section>=0){if(games[section].enabled)return -2;games[section].enabled=1;}
        }
        pos=end;
    }
    return 0;
}
static inline int config_render(const char *in,size_t len,const VtcGame *games,unsigned count,char *out,size_t cap,size_t *used){
    if(!len||count>VTC_TITLE_MAX||len>VTC_CONFIG_MAX||memchr(in,0,len))return -1;
    unsigned char emitted[VTC_TITLE_MAX]={0},headers[VTC_TITLE_MAX]={0};int section=-1,system_section=1;
    *used=0;
    for(size_t pos=0;pos<len;){
        size_t end=pos;while(end<len&&in[end]!='\n')end++;if(end<len)end++;
        const char *s=in+pos;size_t n=end-pos;trim_span(&s,&n);
        if(n&&s[0]=='*'){
            if(section>=0&&games[section].enabled&&!emitted[section]){
                if(*used&&out[*used-1]!='\n'&&append_bytes(out,cap,used,"\n",1)<0)return -1;
                if(append_bytes(out,cap,used,VTC_PLUGIN "\n",sizeof(VTC_PLUGIN))<0)return -1;
                emitted[section]=1;
            }
            section=find_game(games,count,s+1,n-1);system_section=n!=10||!memcmp(s+1,"NPXS",4);
            if(section>=0&&headers[section]++)return -2;
        }
        if(own_plugin(s,n)){
            if(system_section)return -3;
            if(section>=0){
                if(games[section].enabled&&!emitted[section]){
                    if(append_bytes(out,cap,used,VTC_PLUGIN "\n",sizeof(VTC_PLUGIN))<0)return -1;
                    emitted[section]=1;
                }
                pos=end;continue;
            }
        }
        if(append_bytes(out,cap,used,in+pos,end-pos)<0)return -1;
        pos=end;
    }
    for(unsigned i=0;i<count;i++)if(games[i].enabled&&!emitted[i]){
        if(!title_valid(games[i].id))return -1;
        if(*used&&out[*used-1]!='\n'&&append_bytes(out,cap,used,"\n",1)<0)return -1;
        if(!headers[i]){
            if(append_bytes(out,cap,used,"*",1)<0||append_bytes(out,cap,used,games[i].id,9)<0||append_bytes(out,cap,used,"\n",1)<0)return -1;
        }else if(section!=(int)i)return -1;
        if(append_bytes(out,cap,used,VTC_PLUGIN "\n",sizeof(VTC_PLUGIN))<0)return -1;
    }
    return 0;
}
#endif
