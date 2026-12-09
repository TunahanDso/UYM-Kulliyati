#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { N=24 };
typedef struct { int32_t ma; uint32_t session,sequence,stamp; } Message;
static uint16_t crc(const uint8_t *b,size_t n) {
    uint32_t c=65535u;
    for(size_t i=0;i<n;++i) {
        c^=(uint32_t)b[i]<<8;
        for(unsigned j=0;j<8u;++j)
            c=((c<<1)^((c&32768u)?4129u:0u))&65535u;
    }
    return (uint16_t)c;
}
static uint32_t le16(const uint8_t *b) {
    return (uint32_t)b[0]|((uint32_t)b[1]<<8);
}
static uint32_t le32(const uint8_t *b) {
    return le16(b)|(le16(b+2)<<16);
}
static void seal(uint8_t *b) {
    uint16_t c=crc(b,22u);
    b[22]=(uint8_t)c; b[23]=(uint8_t)(c>>8);
}
static void target(uint8_t *b,int32_t ma) {
    uint32_t u=(uint32_t)ma&65535u;
    b[20]=(uint8_t)u; b[21]=(uint8_t)(u>>8); seal(b);
}
static bool decode(const uint8_t *b,size_t n,uint32_t session,uint32_t seq,uint32_t now,Message *out) {
    if(b==NULL||out==NULL||n!=N) return false;
    if(b[0]!=165u||b[1]!=90u||b[2]!=1u||b[3]!=1u||le16(b+4)!=2u||le16(b+6)!=0u) return false;
    if(crc(b,22u)!=le16(b+22)) return false;
    uint32_t s=le32(b+8),q=le32(b+12),t=le32(b+16);
    if(s!=session||q!=seq||now-t>19900u) return false;
    uint32_t u=le16(b+20);
    int32_t ma=(int32_t)u-(u>=32768u?65536:0);
    if(ma< -6000||ma>6000) return false;
    *out=(Message){ma,s,q,t};
    return true;
}
int main(void) {
    const uint8_t golden[N]={165u,90u,1u,1u,2u,0u,0u,0u,7u,0u,0u,0u,255u,255u,255u,255u,240u,255u,255u,255u,46u,251u,181u,235u};
    assert(crc((const uint8_t *)"123456789",9u)==0x29b1u);
    uint8_t b[N]; Message out={0}; uint32_t t=UINT32_MAX-15u;
    assert(decode(golden,N,7u,UINT32_MAX,t+19900u,&out)&&out.ma==-1234);
    for(int32_t ma=-6000;ma<=6000;++ma) {
        memcpy(b,golden,N); target(b,ma);
        assert(decode(b,N,7u,UINT32_MAX,t,&out)&&out.ma==ma);
    }
    for(unsigned bit=0;bit<192u;++bit) {
        memcpy(b,golden,N); b[bit/8u]^=(uint8_t)(1u<<(bit%8u));
        out=(Message){123,4u,5u,6u};
        assert(!decode(b,N,7u,UINT32_MAX,t,&out));
        assert(out.ma==123&&out.session==4u&&out.sequence==5u&&out.stamp==6u);
    }
    for(size_t n=0;n<N;++n) assert(!decode(golden,n,7u,UINT32_MAX,t,&out));
    assert(!decode(golden,N+1u,7u,UINT32_MAX,t,&out));
    assert(!decode(golden,N,8u,UINT32_MAX,t,&out));
    assert(!decode(golden,N,7u,0u,t,&out));
    assert(!decode(golden,N,7u,UINT32_MAX,t-1u,&out));
    assert(!decode(golden,N,7u,UINT32_MAX,t+19901u,&out));
    for(unsigned j=0;j<8u;++j) {
        memcpy(b,golden,N); b[j]^=1u; seal(b);
        assert(!decode(b,N,7u,UINT32_MAX,t,&out));
    }
    memcpy(b,golden,N);target(b,6001);
    assert(!decode(b,N,7u,UINT32_MAX,t,&out));
    target(b,-6001);assert(!decode(b,N,7u,UINT32_MAX,t,&out));
    puts("ch20 C PASS: 12001 targets, 192 bit flips, length and semantic errors");
}
