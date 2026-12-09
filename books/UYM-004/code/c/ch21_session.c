#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef enum { BOOT, READY, ACTIVE, FAULT } Mode;
typedef struct { Mode mode; uint32_t session, entered, cmd, hb, cs, hs; bool seen_c,seen_h; } State;
static uint32_t age(uint32_t now,uint32_t stamp) { return now-stamp; }
static void fault(State *s) { s->mode=FAULT; s->seen_c=false; s->seen_h=false; }
static bool tick(State *s,uint32_t now,bool local) {
    if(s->mode!=ACTIVE) return false;
    if(!local||age(now,s->seen_c?s->cmd:s->entered)>19900u||
       age(now,s->seen_h?s->hb:s->entered)>30000u) { fault(s); return false; }
    return s->seen_c&&s->seen_h;
}
static void ready(State *s,uint32_t session,bool compatible) {
    if(s->mode==BOOT && compatible && session!=0u) {
        *s=(State){.mode=READY,.session=session};
    }
}
static void arm(State *s,uint32_t now,bool authorized,bool local) {
    if(s->mode==READY && authorized && local) { s->mode=ACTIVE; s->entered=now; }
}
static bool receive(State *s,uint32_t session,uint32_t seq,uint32_t stamp,uint32_t now,int32_t ma,bool heartbeat,bool local) {
    (void)tick(s,now,local);
    if(s->mode!=ACTIVE) return false;
    if(session!=s->session || seq!=(heartbeat?s->hs:s->cs) ||
       (!heartbeat&&(ma< -6000||ma>6000||age(now,stamp)>19900u))) {
        fault(s);return false;
    }
    if(heartbeat) { s->hb=now;s->seen_h=true;++s->hs; }
    else { s->cmd=stamp;s->seen_c=true;++s->cs; }
    return true;
}
static void reset(State *s,bool clear,bool authorized) {
    if(s->mode==FAULT&&clear&&authorized) *s=(State){.mode=BOOT};
}
static State active(uint32_t origin) {
    State s={.mode=BOOT};
    ready(&s,7u,true);arm(&s,origin,true,true);
    assert(receive(&s,7u,0u,origin,origin,1000,false,true));
    assert(receive(&s,7u,0u,origin,origin,0,true,true));
    return s;
}
int main(void) {
    const uint32_t origins[]={0u,1u,999u,100000u,UINT32_MAX-200u};
    unsigned count=0;
    for(unsigned i=0;i<5u;++i)
        for(uint32_t a=18900u;a<=20900u;++a)
            for(unsigned l=0;l<2u;++l) {
                State s=active(origins[i]);
                bool ok=tick(&s,origins[i]+a,l!=0u);
                assert(ok==(l!=0u&&a<=19900u));
                assert(s.mode==(ok?ACTIVE:FAULT));
                ++count;
            }
    assert(count==20010u);
    State s={.mode=BOOT};
    ready(&s,7u,false);assert(s.mode==BOOT);
    ready(&s,7u,true);arm(&s,0u,false,true);assert(s.mode==READY);
    arm(&s,0u,true,true);assert(!tick(&s,0u,true)&&s.mode==ACTIVE);
    assert(receive(&s,7u,0u,0u,0u,1000,false,true));
    assert(!tick(&s,0u,true));
    assert(receive(&s,7u,0u,0u,0u,0,true,true));
    assert(tick(&s,0u,true));
    assert(receive(&s,7u,1u,19000u,19000u,0,true,true));
    assert(!tick(&s,20000u,true)&&s.mode==FAULT);
    assert(!receive(&s,7u,1u,20001u,20001u,0,false,true));
    reset(&s,true,false);assert(s.mode==FAULT);
    reset(&s,true,true);assert(s.mode==BOOT);
    ready(&s,8u,true);arm(&s,21000u,true,true);
    assert(!receive(&s,7u,0u,21000u,21000u,0,false,true)&&s.mode==FAULT);
    s=active(0u);assert(!receive(&s,7u,0u,1u,1u,0,false,true)&&s.mode==FAULT);
    s=active(0u);assert(!receive(&s,7u,1u,1u,1u,6001,false,true)&&s.mode==FAULT);
    s=active(0u);assert(!receive(&s,7u,1u,19901u,19901u,0,false,true)&&s.mode==FAULT);
    s=active(0u);
    assert(receive(&s,7u,1u,10000u,10000u,0,false,true));
    assert(receive(&s,7u,2u,20000u,20000u,0,false,true));
    assert(receive(&s,7u,3u,30000u,30000u,0,false,true));
    assert(!tick(&s,30001u,true)&&s.mode==FAULT);
    printf("ch21 C PASS: %u age/local cases and session transitions\n",count);
}
