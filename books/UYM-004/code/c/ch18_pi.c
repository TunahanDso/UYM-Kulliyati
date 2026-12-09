#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef struct { int32_t integral, duty, compare; } Result;
static int32_t clip(int32_t x,int32_t lo,int32_t hi) {
    return x<lo?lo:x>hi?hi:x;
}
static bool step(int32_t ref,int32_t measured,int32_t z,int32_t limit,Result *out) {
    if(ref < -6000 || ref > 6000 || measured < -6000 || measured > 6000 ||
       z < -90000 || z > 90000 || limit < 0 || limit > 900) return false;
    int32_t e=ref-measured, s=100*limit;
    int32_t candidate=clip(z+e,-90000,90000);
    int32_t p=20*e, v=p+candidate;
    if(!((v>s && e>0)||(v< -s && e<0))) z=candidate;
    int32_t w=clip(p+z,-s,s);
    int32_t duty=(w+(w<0?-50:50))/100;
    int32_t mag=duty<0?-duty:duty;
    *out=(Result){z,duty,(mag*4200+500)/1000};
    return true;
}
int main(void) {
    unsigned cases=0;
    const int32_t zs[]={-90000,-45000,0,45000,90000};
    const int32_t limits[]={0,80,900};
    for(int32_t e=-12000;e<=12000;++e) {
        int32_t ref=clip(e,-6000,6000), measured=ref-e;
        for(unsigned j=0;j<5u;++j) for(unsigned k=0;k<3u;++k) {
            Result r={0}, mirror={0};
            int32_t z=zs[j], lim=limits[k];
            assert(step(ref,measured,z,lim,&r));
            assert(step(-ref,-measured,-z,lim,&mirror));
            assert(r.duty>=-lim && r.duty<=lim);
            assert(r.integral>=-90000 && r.integral<=90000);
            assert(r.integral==-mirror.integral && r.duty==-mirror.duty);
            assert(r.compare==mirror.compare && r.compare>=0 && r.compare<=3780);
            int32_t candidate=clip(z+e,-90000,90000);
            int32_t raw=20*e+candidate;
            bool hold=(raw>100*lim && e>0)||(raw< -100*lim && e<0);
            assert(r.integral==(hold?z:candidate));
            int32_t w=clip(20*e+r.integral,-100*lim,100*lim);
            int32_t qerr=100*r.duty-w;
            assert(qerr>=-50 && qerr<=50);
            int32_t mag=r.duty<0?-r.duty:r.duty;
            int32_t cerr=1000*r.compare-4200*mag;
            assert(cerr>=-500 && cerr<=500);
            ++cases;
        }
    }
    assert(cases==360015u);
    Result r={0};
    assert(step(6000,0,0,80,&r)&&r.integral==0&&r.duty==80&&r.compare==336);
    assert(step(0,1000,90000,80,&r)&&r.integral==89000&&r.duty==80);
    r=(Result){123,456,789};
    assert(!step(6001,0,0,80,&r));
    assert(!step(0,-6001,0,80,&r));
    assert(!step(0,0,90001,80,&r));
    assert(!step(0,0,0,-1,&r));
    assert(!step(0,0,0,901,&r));
    assert(r.integral==123&&r.duty==456&&r.compare==789);
    printf("ch18 C PASS: %u PI cases and mirrored checks\n",cases);
}
