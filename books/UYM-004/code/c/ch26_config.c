#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { N=32 };
static uint32_t crc(const uint8_t *b,size_t n){
    uint32_t c=UINT32_MAX;
    for(size_t i=0;i<n;++i){c^=b[i];for(unsigned j=0;j<8u;++j)c=(c>>1)^((c&1u)?0xedb88320u:0u);}
    return c^UINT32_MAX;
}
static uint32_t le16(const uint8_t *b){return (uint32_t)b[0]|((uint32_t)b[1]<<8);}
static uint32_t le32(const uint8_t *b){return le16(b)|(le16(b+2)<<16);}
static void w16(uint8_t *b,uint32_t v){b[0]=(uint8_t)v;b[1]=(uint8_t)(v>>8);}
static void w32(uint8_t *b,uint32_t v){w16(b,v);w16(b+2,v>>16);}
static void seal(uint8_t b[N]){w32(b+24,crc(b,24));memcpy(b+28,"COMT",4);}
static void encode(uint8_t b[N],uint32_t gen,uint8_t schema,uint32_t zero,uint32_t gain,uint32_t lim,int32_t temp,uint32_t id){
    memset(b,0,N);memcpy(b,"UYC4",4);w32(b+4,gen);b[8]=schema;b[9]=schema==1u?8u:12u;
    w16(b+12,zero);w16(b+14,gain);w16(b+16,lim);
    if(schema!=1u){w16(b+18,(uint32_t)temp);w32(b+20,id);}
    seal(b);
}
static bool envelope(const uint8_t b[N]){
    if(memcmp(b,"UYC4",4)!=0||memcmp(b+28,"COMT",4)!=0||b[9]==0u||b[9]>12u||le16(b+10)!=0u||le32(b+24)!=crc(b,24))return false;
    for(unsigned i=12u+b[9];i<24u;++i)if(b[i]!=0u)return false;
    return true;
}
static bool semantic(const uint8_t b[N]){
    if(!envelope(b)||b[8]!=2u||b[9]!=12u)return false;
    uint32_t z=le16(b+12),g=le16(b+14),l=le16(b+16),t=le16(b+18);
    int32_t ts=(int32_t)t-(t>=32768u?65536:0);
    return z>=1u&&z<=4094u&&g>=1000u&&g<=10000u&&l>=1u&&l<=6000u&&ts>=-5000&&ts<=5000&&le32(b+20)!=0u;
}
static int select_record(const uint8_t a[N],const uint8_t b[N]){
    bool va=envelope(a),vb=envelope(b);if(!va)return vb?1:-1;if(!vb)return 0;
    uint32_t d=le32(a+4)-le32(b+4);
    if(d==0u)return memcmp(a,b,N)==0?0:-1;
    if(d==0x80000000u)return -1;
    return d<0x80000000u?0:1;
}
int main(void){
    assert(crc((const uint8_t *)"123456789",9)==0xcbf43926u);
    uint8_t a[N],b[N],next[N];encode(a,UINT32_MAX,2,2056,4000,6000,800,1);
    encode(next,0,2,2056,4000,4000,800,2);
    for(size_t n=0;n<=N;++n){memset(b,255,N);memcpy(b,next,n);assert(select_record(a,b)==(n==N?1:0));}
    for(unsigned bit=0;bit<256u;++bit){memcpy(b,a,N);b[bit/8u]^=(uint8_t)(1u<<(bit%8u));assert(!envelope(b));}
    encode(b,0,3,2056,4000,6000,800,2);assert(select_record(a,b)==1&&!semantic(b));
    encode(b,0,1,2056,4000,6000,0,0);assert(envelope(b)&&!semantic(b)&&select_record(a,b)==1);
    encode(b,0,2,0,4000,6000,800,2);assert(envelope(b)&&!semantic(b)&&select_record(a,b)==1);
    encode(b,UINT32_MAX,2,2056,4000,4000,800,2);assert(select_record(a,b)==-1);
    encode(b,0x7fffffffu,2,2056,4000,6000,800,1);assert(select_record(a,b)==-1);
    assert(select_record(a,a)==0);
    const uint32_t zs[]={0,1,2056,4094,4095},gs[]={999,1000,4000,10000,10001},ls[]={0,1,6000,6001};
    const int32_t ts[]={-5001,-5000,0,800,5000,5001};
    unsigned count=0,pass=0;
    for(unsigned z=0;z<5u;++z)for(unsigned g=0;g<5u;++g)for(unsigned l=0;l<4u;++l)for(unsigned t=0;t<6u;++t)for(uint32_t id=0;id<2u;++id){
        encode(b,1,2,zs[z],gs[g],ls[l],ts[t],id);
        bool want=z>=1u&&z<=3u&&g>=1u&&g<=3u&&l>=1u&&l<=2u&&t>=1u&&t<=4u&&id!=0u;
        assert(semantic(b)==want);++count;if(want)++pass;
    }
    assert(count==1200u&&pass==72u);
    puts("ch26 C PASS: 1200 boundary cases, 256 bit flips, 33 cuts, schema/sequence tests");
}
