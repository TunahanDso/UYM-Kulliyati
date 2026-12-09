#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef enum { OFF, QUALIFY, READY, ARMED } Mode;
typedef struct { Mode mode; uint32_t since; } Power;
static void reset(Power *p) { *p=(Power){OFF,0u}; }
static void observe(Power *p,uint32_t now,bool pg,bool tested,bool fresh) {
    if(!pg) {reset(p);return;}
    if(p->mode==OFF) {*p=(Power){QUALIFY,now};return;}
    if((p->mode==READY||p->mode==ARMED)&&(!tested||!fresh)) {
        reset(p);return;
    }
    if(p->mode==QUALIFY&&now-p->since>=5000u&&tested&&fresh) p->mode=READY;
}
static bool arm(Power *p,bool authorized) {
    if(p->mode!=READY||!authorized) return false;
    p->mode=ARMED;return true;
}
static bool permitted(Power p) {return p.mode==ARMED;}
int main(void) {
    const uint32_t origins[]={0u,999u,100000u,UINT32_MAX-100u};
    unsigned count=0,ready=0;
    for(unsigned i=0;i<4u;++i)
        for(uint32_t dt=0;dt<=6000u;++dt)
            for(unsigned test=0;test<2u;++test)
                for(unsigned fresh=0;fresh<2u;++fresh) {
                    Power p={OFF,0u};
                    observe(&p,origins[i],true,test!=0u,fresh!=0u);
                    assert(p.mode==QUALIFY&&!permitted(p));
                    observe(&p,origins[i]+dt,true,test!=0u,fresh!=0u);
                    bool want=dt>=5000u&&test!=0u&&fresh!=0u;
                    assert((p.mode==READY)==want&&!permitted(p));
                    assert(!arm(&p,false));
                    assert(arm(&p,true)==want);
                    assert(permitted(p)==want);
                    observe(&p,origins[i]+dt,false,true,true);
                    assert(p.mode==OFF&&!permitted(p));
                    ++count;if(want) ++ready;
                }
    assert(count==96016u&&ready==4004u);
    Power p={OFF,0u};
    observe(&p,0u,true,true,true);
    observe(&p,4999u,false,true,true);
    observe(&p,5000u,true,true,true);
    observe(&p,9999u,true,true,true);assert(p.mode==QUALIFY);
    observe(&p,10000u,true,true,true);assert(p.mode==READY);
    assert(arm(&p,true));observe(&p,10001u,true,false,true);
    assert(p.mode==OFF);
    observe(&p,10002u,true,true,true);
    observe(&p,15002u,true,true,true);assert(arm(&p,true));
    reset(&p);assert(!permitted(p)&&p.mode==OFF);
    printf("ch23 C PASS: %u cases, %u ready; brownout/reset transitions\n",count,ready);
}
