#ifndef PSV_TRANSLATION_CAPTURE_PROTOCOL_H
#define PSV_TRANSLATION_CAPTURE_PROTOCOL_H
#include <stdint.h>
#include <stddef.h>

/* VTC1, 64 lowercase hex ASCII token, ten big-endian u32s, then w*h grey bytes.
 * No struct packing or platform endianness assumptions. */
#define VTC_HEADER_BYTES 108u
#define VTC_MAX_W 960u
#define VTC_MAX_H 544u
#define VTC_RESERVE (2u * 1024u * 1024u)
#define VTC_NET_POOL (128u * 1024u)
typedef struct { uint32_t fw,fh,x,y,w,h,capture_us,free_before,free_after,sequence; } VtcInfo;

static inline unsigned vtc_bpp(uint32_t format) {
    return (format==0u || format==0x60800000u) ? 4u : format==0x50000000u ? 2u : 0u;
}
static inline int vtc_valid(const VtcInfo *r, uint32_t pitch, uint32_t format) {
    return r->fw && r->fh && r->fw<=VTC_MAX_W && r->fh<=VTC_MAX_H &&
           pitch>=r->fw && pitch<=2048u && vtc_bpp(format) && r->w && r->h &&
           r->x<r->fw && r->y<r->fh && r->w<=r->fw-r->x && r->h<=r->fh-r->y;
}
static inline uint32_t vtc_page_round(uint32_t n) { return (n+4095u)&~4095u; }
static inline int vtc_fits(int32_t free_bytes, uint32_t requested) {
    return free_bytes>0 && (uint32_t)free_bytes>=VTC_RESERVE &&
           requested<=(uint32_t)free_bytes-VTC_RESERVE;
}
static inline uint8_t vtc_gray(const uint8_t *p, uint32_t fmt) {
    uint32_t r,g,b;
    if (fmt==0u) { r=p[0];g=p[1];b=p[2]; }
    else if (fmt==0x50000000u) {
        uint32_t v=(uint32_t)p[0]|((uint32_t)p[1]<<8);
        r=(v&31u)<<3;g=((v>>5)&31u)<<3;b=((v>>10)&31u)<<3;
    } else {
        uint32_t v=(uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);
        r=(v>>2)&255u;g=(v>>12)&255u;b=(v>>22)&255u;
    }
    return (uint8_t)((77u*r+150u*g+29u*b)>>8);
}
static inline int vtc_copy(uint8_t *dst, size_t dst_len, const uint8_t *src, size_t src_len,
                           uint32_t pitch, uint32_t fmt, const VtcInfo *r) {
    if (!dst || !src || !vtc_valid(r,pitch,fmt)) return -1;
    unsigned bpp=vtc_bpp(fmt);
    size_t end=((size_t)(r->y+r->h-1u)*pitch+r->x+r->w)*bpp;
    if (dst_len<(size_t)r->w*r->h || src_len<end) return -1;
    for (uint32_t y=0;y<r->h;y++) {
        const uint8_t *row=src+((size_t)(r->y+y)*pitch+r->x)*bpp;
        for(uint32_t x=0;x<r->w;x++) dst[(size_t)y*r->w+x]=vtc_gray(row+(size_t)x*bpp,fmt);
    }
    return 0;
}
static inline void vtc_header(uint8_t *out,const char *token,const VtcInfo *r) {
    const uint32_t v[10]={r->fw,r->fh,r->x,r->y,r->w,r->h,r->capture_us,r->free_before,r->free_after,r->sequence};
    out[0]='V';out[1]='T';out[2]='C';out[3]='1';
    for(unsigned i=0;i<64;i++)out[4+i]=(uint8_t)token[i];
    for(unsigned i=0;i<10;i++)for(unsigned j=0;j<4;j++)out[68+i*4+j]=(uint8_t)(v[i]>>(24-j*8));
}
#endif
