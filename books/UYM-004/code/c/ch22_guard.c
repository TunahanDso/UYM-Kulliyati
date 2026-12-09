#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
enum { EPOCH=1u, PROGRESS=2u, WINDOW=4u, DEADLINE=8u, LOCAL=16u };
typedef struct { uint32_t expected,last,mask,first; } Guard;
typedef struct { uint32_t epoch,inner,outer,health; bool deadline,local; } Report;
static void latch(Guard *g,uint32_t bits) {
    if(g->first==0u && bits!=0u) g->first=bits&(~bits+1u);
    g->mask|=bits;
}
static bool service(Guard *g,Report r,uint32_t now) {
    uint32_t bits=0u,dt=now-g->last;
    if(r.epoch!=g->expected) bits|=EPOCH;
    if(r.inner!=100u||r.outer!=5u||r.health!=1u) bits|=PROGRESS;
    if(dt<2500u||dt>7000u) bits|=WINDOW;
    if(!r.deadline) bits|=DEADLINE;
    if(!r.local) bits|=LOCAL;
    latch(g,bits);
    if(g->mask!=0u) return false;
    ++g->expected;g->last=now;
    return true;
}
static bool reset(Guard *g,bool clear,bool authorized,uint32_t epoch,uint32_t now) {
    if(g->mask==0u||!clear||!authorized) return false;
    *g=(Guard){epoch,now,0u,0u};
    return true;
}
int main(void) {
    unsigned count=0,pass=0;
    const uint32_t times[]={2499u,2500u,5000u,7000u,7001u,8000u};
    for(uint32_t i=0;i<=101u;++i)
      for(uint32_t o=0;o<=6u;++o)
        for(uint32_t h=0;h<=2u;++h)
          for(unsigned t=0;t<6u;++t)
            for(unsigned d=0;d<2u;++d) {
                Guard g={7u,UINT32_MAX-100u,0u,0u};
                Report r={7u,i,o,h,d!=0u,true};
                bool ok=service(&g,r,g.last+times[t]);
                bool want=i==100u&&o==5u&&h==1u&&t>=1u&&t<=3u&&d!=0u;
                assert(ok==want);
                assert((g.mask==0u)==want);
                if(ok) {assert(g.expected==8u);++pass;}
                else assert(g.expected==7u&&g.first!=0u);
                ++count;
            }
    assert(count==25704u&&pass==3u);
    Guard g={UINT32_MAX,1000u,0u,0u};
    Report r={UINT32_MAX,100u,5u,1u,true,true};
    assert(service(&g,r,6000u)&&g.expected==0u);
    assert(!service(&g,r,6001u)&&g.first==EPOCH&&g.mask==(EPOCH|WINDOW));
    r.epoch=0u;r.deadline=false;r.local=false;
    assert(!service(&g,r,11000u)&&g.first==EPOCH);
    assert(g.mask==(EPOCH|WINDOW|DEADLINE|LOCAL));
    assert(!reset(&g,true,false,1u,12000u));
    assert(!reset(&g,false,true,1u,12000u));
    assert(reset(&g,true,true,1u,12000u)&&g.mask==0u);
    r=(Report){1u,100u,5u,1u,true,true};
    assert(service(&g,r,17000u));
    printf("ch22 C PASS: %u cases, %u permitted; latch/reset tests\n",count,pass);
}
