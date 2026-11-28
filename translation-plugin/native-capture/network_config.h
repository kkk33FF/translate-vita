#ifndef VTC_NETWORK_CONFIG_H
#define VTC_NETWORK_CONFIG_H
/* Fixed-size desktop pairing format; generic release assets contain no credentials. */
#include <psp2/io/fcntl.h>
#include <stdint.h>
typedef struct {
    unsigned char magic[4];
    char host[256];
    unsigned char port[2];
    char token[64];
    unsigned char point[65];
} VtcNetworkConfig;
static inline int vtc_network_valid(const VtcNetworkConfig *c) {
    if(c->magic[0]!='V'||c->magic[1]!='T'||c->magic[2]!='N'||c->magic[3]!='1'||c->point[0]!=4||(!c->port[0]&&!c->port[1]))return -1;
    unsigned i=0;
    for(;i<sizeof(c->host)&&c->host[i];i++){
        unsigned ch=(unsigned char)c->host[i];
        if(!((ch>='a'&&ch<='z')||(ch>='0'&&ch<='9')||ch=='.'||ch=='-'))return -1;
    }
    if(!i||i==sizeof(c->host))return -1;
    for(i=0;i<64;i++){
        unsigned ch=(unsigned char)c->token[i];
        if(!((ch>='a'&&ch<='f')||(ch>='0'&&ch<='9')))return -1;
    }
    return 0;
}
static inline int vtc_network_load(const char *path,VtcNetworkConfig *c) {
    SceUID fd=sceIoOpen(path,SCE_O_RDONLY,0);
    if(fd<0)return -1;
    unsigned char *p=(unsigned char*)c,extra;
    unsigned off=0;
    while(off<sizeof(*c)){
        int n=sceIoRead(fd,p+off,sizeof(*c)-off);
        if(n<=0){sceIoClose(fd);return -1;}off+=(unsigned)n;
    }
    int more=sceIoRead(fd,&extra,1);sceIoClose(fd);
    return more==0?vtc_network_valid(c):-1;
}
static inline int vtc_ipv4(const char *host,unsigned char *out){
    for(unsigned i=0;i<4;i++){
        unsigned n=0,digits=0;
        while(*host>='0'&&*host<='9'){
            n=n*10+(unsigned)(*host++-'0');if(++digits>3||n>255)return -1;
        }
        if(!digits)return -1;
        out[i]=(unsigned char)n;
        if(i<3){if(*host++!='.')return -1;}else if(*host)return -1;
    }
    return 0;
}
#endif
