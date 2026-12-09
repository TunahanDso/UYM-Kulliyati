#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <limits.h>
static int32_t round_q15(int64_t n) {
    return (int32_t)((n+(n<0?-16384:16384))/32768);
}
static int16_t sat16(int32_t n) {
    if(n>INT16_MAX) return INT16_MAX;
    if(n<INT16_MIN) return INT16_MIN;
    return (int16_t)n;
}
static int16_t mul(int16_t a,int16_t b) {
    return sat16(round_q15((int64_t)a*b));
}
static int16_t filter(int16_t x,int16_t y) {
    int32_t d=(int32_t)x-y;
    return sat16((int32_t)y+round_q15((int64_t)d*8192));
}
int main(void) {
    const int16_t probes[]={INT16_MIN,-16384,0,16384,INT16_MAX};
    unsigned count=0;
    for(int32_t x=INT16_MIN;x<=INT16_MAX;++x)
        for(unsigned j=0;j<5u;++j) {
            int16_t a=(int16_t)x,b=probes[j],r=mul(a,b);
            int64_t exact=(int64_t)a*b;
            int64_t e=(int64_t)r*32768-exact;
            if(a==INT16_MIN && b==INT16_MIN) assert(r==INT16_MAX);
            else {
                assert(e>=-16384 && e<=16384);
                if(e==16384) assert(exact>0);
                if(e==-16384) assert(exact<0);
            }
            int16_t y=filter(a,b);
            assert(y>=(a<b?a:b) && y<=(a>b?a:b));
            int64_t fe=(int64_t)(y-b)*32768-((int64_t)a-b)*8192;
            assert(fe>=-16384 && fe<=16384);
            ++count;
        }
    assert(count==327680u);
    assert(mul(24576,-16384)==-12288);
    assert(filter(1,0)==0);
    printf("ch19 C PASS: %u multiplication and %u filter cases\n",count,count);
}
