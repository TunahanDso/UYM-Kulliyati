#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { N=16, NONE=255 };
typedef struct { uint32_t generation; uint8_t confirmed,candidate,attempts; } Meta;
static uint16_t crc(const uint8_t *b) {
    uint32_t c=65535u;
    for(unsigned i=0;i<12u;++i) {
        c^=(uint32_t)b[i]<<8;
        for(unsigned j=0;j<8u;++j)c=((c<<1)^((c&32768u)?4129u:0u))&65535u;
    }
    return (uint16_t)c;
}
static void encode(Meta m,uint8_t b[N]) {
    memcpy(b,"UYM4",4);
    for(unsigned i=0;i<4u;++i)b[4u+i]=(uint8_t)(m.generation>>(8u*i));
    b[8]=m.confirmed;b[9]=m.candidate;b[10]=m.attempts;b[11]=1;
    uint16_t c=crc(b);
    b[12]=(uint8_t)c;b[13]=(uint8_t)(c>>8);b[14]=0x5a;b[15]=0xa5;
}
static bool decode(const uint8_t b[N],Meta *m) {
    if(memcmp(b,"UYM4",4)!=0||b[11]!=1u||b[14]!=0x5au||b[15]!=0xa5u)return false;
    if(crc(b)!=((uint32_t)b[12]|((uint32_t)b[13]<<8)))return false;
    if(b[8]>1u||b[10]>1u)return false;
    if(b[9]==NONE){if(b[10]!=0u)return false;}
    else if(b[9]>1u||b[9]==b[8])return false;
    uint32_t g=0;
    for(unsigned i=0;i<4u;++i)g|=(uint32_t)b[4u+i]<<(8u*i);
    *m=(Meta){g,b[8],b[9],b[10]};return true;
}
static int select_record(const uint8_t a[N],const uint8_t b[N]) {
    Meta x={0},y={0};bool va=decode(a,&x),vb=decode(b,&y);
    if(!va)return vb?1:-1;
    if(!vb)return 0;
    uint32_t d=x.generation-y.generation;
    if(d==0u)return memcmp(a,b,N)==0?0:-1;
    if(d==0x80000000u)return -1;
    return d<0x80000000u?0:1;
}
static int boot(Meta m,bool a,bool b,bool spent) {
    bool ok[2]={a,b};
    if(!ok[m.confirmed])return -1;
    if(m.candidate!=NONE&&m.attempts==1u&&ok[m.candidate]&&spent)return (int)m.candidate;
    return (int)m.confirmed;
}
int main(void) {
    uint8_t a[N],b[N],next[N];Meta m={0};
    encode((Meta){UINT32_MAX,0,1,1},a);
    encode((Meta){0,0,1,0},next);
    for(unsigned i=0;i<=N;++i){
        memset(b,255,N);memcpy(b,next,i);
        assert(select_record(a,b)==(i==N?1:0));
    }
    for(unsigned bit=0;bit<128u;++bit){
        memcpy(b,a,N);b[bit/8u]^=(uint8_t)(1u<<(bit%8u));
        assert(!decode(b,&m));
    }
    encode((Meta){UINT32_MAX,0,1,1},b);assert(select_record(a,b)==0);
    encode((Meta){UINT32_MAX,0,NONE,0},b);assert(select_record(a,b)==-1);
    encode((Meta){0x7fffffffu,0,NONE,0},b);assert(select_record(a,b)==-1);
    encode((Meta){0,0,0,0},b);assert(!decode(b,&m));
    encode((Meta){0,0,NONE,1},b);assert(!decode(b,&m));
    unsigned cases=0;
    for(uint8_t c=0;c<2u;++c)for(unsigned state=0;state<3u;++state)
        for(unsigned va=0;va<2u;++va)for(unsigned vb=0;vb<2u;++vb)for(unsigned commit=0;commit<2u;++commit){
            Meta x={7u,c,state==0u?NONE:(uint8_t)(1u-c),state==2u?1u:0u};
            encode(x,b);assert(decode(b,&m));
            bool confirmed=c==0u?va!=0u:vb!=0u;
            bool candidate=c==0u?vb!=0u:va!=0u;
            int want=!confirmed?-1:(state==2u&&candidate&&commit!=0u?1-(int)c:(int)c);
            assert(boot(m,va!=0u,vb!=0u,commit!=0u)==want);++cases;
        }
    assert(cases==48u);
    puts("ch24 C PASS: 128 bit flips, 17 cuts, 48 boot decisions, ambiguity checks");
}
