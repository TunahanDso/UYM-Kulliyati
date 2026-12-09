#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef enum { OK, BAD_CAL, BAD_SEQ, BAD_AGE, BAD_CODE, BAD_TEMP, BAD_RANGE } Status;
typedef struct { uint32_t code, sampled, sequence, cal; int32_t temp; } Raw;
typedef struct { int32_t ma; uint32_t sampled, sequence, cal; } Sample;
static Status convert(Raw r, uint32_t expected, uint32_t now, Sample *out) {
    if (r.cal != 1u) return BAD_CAL;
    if (r.sequence != expected) return BAD_SEQ;
    if (now - r.sampled > 27u) return BAD_AGE;
    if (r.code == 0u || r.code >= 4095u) return BAD_CODE;
    if (r.temp < -100 || r.temp > 850) return BAD_TEMP;
    int32_t n = 100 * ((int32_t)r.code - 2056) - 2 * (r.temp - 250);
    if (n < -150000 || n > 150000) return BAD_RANGE;
    int32_t ma = (n + (n < 0 ? -12 : 12)) / 25;
    *out = (Sample){ma, r.sampled, r.sequence, r.cal};
    return OK;
}
int main(void) {
    const int32_t temps[] = {-100,0,250,750,850};
    unsigned accepted = 0;
    for (unsigned j=0; j<5u; ++j)
        for (uint32_t c=0; c<4096u; ++c) {
            Sample s = {-99999, 9u, 9u, 9u};
            Raw r = {c,100u,4u,1u,temps[j]};
            int32_t n = 100*((int32_t)c-2056)-2*(temps[j]-250);
            Status st = convert(r,4u,127u,&s);
            if (c==0u || c==4095u) assert(st==BAD_CODE);
            else if (n < -150000 || n > 150000) assert(st==BAD_RANGE);
            else {
                assert(st==OK);
                int32_t e = 25*s.ma-n;
                assert(e>=-12 && e<=12);
                assert(s.sampled==100u && s.sequence==4u && s.cal==1u);
                ++accepted;
            }
            if(st!=OK) assert(s.ma==-99999 && s.sampled==9u && s.sequence==9u && s.cal==9u);
        }
    for(uint32_t age=0;age<34u;++age) {
        Sample s={0};
        Raw r={2066u,UINT32_MAX-10u,4u,1u,750};
        assert(convert(r,4u,r.sampled+age,&s)==(age<=27u?OK:BAD_AGE));
        if(age<=27u) assert(s.ma==0);
    }
    Sample s={0}; Raw r={2306u,100u,4u,1u,750};
    assert(convert(r,4u,127u,&s)==OK && s.ma==960);
    assert(convert(r,4u,99u,&s)==BAD_AGE);
    assert(convert(r,5u,127u,&s)==BAD_SEQ);
    r.cal=2u; assert(convert(r,4u,127u,&s)==BAD_CAL);
    r.cal=1u; r.temp=851; assert(convert(r,4u,127u,&s)==BAD_TEMP);
    r.temp=-101; assert(convert(r,4u,127u,&s)==BAD_TEMP);
    printf("ch17 C PASS: 20480 calibration cases, %u accepted; 34 ages\n",accepted);
}
