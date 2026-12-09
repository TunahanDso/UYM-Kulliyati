#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <inttypes.h>
typedef enum {BOOT,READY,ACTIVE,FAULT} Mode;
typedef struct {uint32_t scenario,event,t,kind,local,ok,session,seq,stamp;int32_t target;} Event;
typedef struct {Mode mode;uint32_t session,entry,cs,hs,lc,lh;bool seen_c,seen_h;int32_t target;} State;
static void fault(State *s){s->mode=FAULT;s->seen_c=false;s->seen_h=false;s->target=0;}
static void step(State *s,Event e){
    if(e.local==0u||e.kind==5u){fault(s);return;}
    if(s->mode==FAULT){if(e.kind==6u&&e.ok!=0u)*s=(State){0};return;}
    if(s->mode==ACTIVE&&(e.t-(s->seen_c?s->lc:s->entry)>19900u||e.t-(s->seen_h?s->lh:s->entry)>30000u)){fault(s);return;}
    if(s->mode==BOOT&&e.kind==1u&&e.ok!=0u&&e.session!=0u){s->mode=READY;s->session=e.session;s->cs=0;s->hs=0;return;}
    if(s->mode==READY&&e.kind==2u&&e.ok!=0u){s->mode=ACTIVE;s->entry=e.t;s->seen_c=false;s->seen_h=false;s->target=0;return;}
    if(s->mode!=ACTIVE||e.ok==0u||(e.kind!=3u&&e.kind!=4u))return;
    if(e.session!=s->session||e.seq!=(e.kind==3u?s->cs:s->hs)||e.seq==UINT32_MAX||(e.kind==3u&&(e.t-e.stamp>19900u||e.target< -6000||e.target>6000))){fault(s);return;}
    if(e.kind==3u){++s->cs;s->lc=e.stamp;s->seen_c=true;s->target=e.target;}
    else{++s->hs;s->lh=e.t;s->seen_h=true;}
}
static const Event events[]={
    {0u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {0u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {0u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {0u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {0u,4u,10000u,3u,1u,1u,7u,1u,10000u,-1000},
    {0u,5u,10000u,4u,1u,1u,7u,1u,0u,0},
    {0u,6u,19900u,0u,1u,1u,0u,0u,0u,0},
    {0u,7u,20000u,3u,1u,1u,7u,2u,20000u,2000},
    {0u,8u,20000u,4u,1u,1u,7u,2u,0u,0},
    {1u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {1u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {1u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {1u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {1u,4u,10000u,4u,1u,1u,7u,1u,0u,0},
    {1u,5u,19900u,0u,1u,1u,0u,0u,0u,0},
    {1u,6u,19901u,3u,1u,1u,7u,1u,19901u,2000},
    {1u,7u,20000u,2u,1u,1u,0u,0u,0u,0},
    {2u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {2u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {2u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {2u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {2u,4u,10000u,3u,1u,1u,7u,1u,10000u,1000},
    {2u,5u,20000u,3u,1u,1u,7u,2u,20000u,1000},
    {2u,6u,30000u,3u,1u,1u,7u,3u,30000u,1000},
    {2u,7u,30001u,4u,1u,1u,7u,1u,0u,0},
    {3u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {3u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {3u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {3u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {3u,4u,10000u,3u,1u,1u,7u,2u,10000u,1000},
    {3u,5u,10001u,3u,1u,1u,7u,1u,10001u,1000},
    {4u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {4u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {4u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {4u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {4u,4u,5000u,0u,0u,1u,0u,0u,0u,0},
    {4u,5u,5001u,2u,1u,1u,0u,0u,0u,0},
    {4u,6u,6000u,6u,1u,0u,0u,0u,0u,0},
    {4u,7u,7000u,6u,1u,1u,0u,0u,0u,0},
    {4u,8u,7001u,1u,1u,1u,8u,0u,0u,0},
    {4u,9u,7002u,2u,1u,1u,0u,0u,0u,0},
    {4u,10u,7003u,3u,1u,1u,8u,0u,7003u,-6000},
    {4u,11u,7003u,4u,1u,1u,8u,0u,0u,0},
    {5u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {5u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {5u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {5u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {5u,4u,5000u,5u,1u,1u,0u,0u,0u,0},
    {5u,5u,6000u,6u,1u,1u,0u,0u,0u,0},
    {5u,6u,6001u,1u,1u,1u,8u,0u,0u,0},
    {5u,7u,6002u,2u,1u,1u,0u,0u,0u,0},
    {5u,8u,6003u,3u,1u,1u,7u,1u,6003u,1000},
    {6u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {6u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {6u,2u,0u,4u,1u,1u,7u,0u,0u,0},
    {6u,3u,19900u,0u,1u,1u,0u,0u,0u,0},
    {6u,4u,19901u,0u,1u,1u,0u,0u,0u,0},
    {7u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {7u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {7u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {7u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {7u,4u,5000u,3u,1u,0u,7u,1u,5000u,6000},
    {7u,5u,10000u,3u,1u,1u,7u,1u,10000u,1000},
    {7u,6u,10000u,4u,1u,1u,7u,1u,0u,0},
    {8u,0u,20000u,1u,1u,1u,7u,0u,0u,0},
    {8u,1u,20000u,2u,1u,1u,0u,0u,0u,0},
    {8u,2u,20000u,3u,1u,1u,7u,0u,100u,6000},
    {8u,3u,20000u,4u,1u,1u,7u,0u,0u,0},
    {8u,4u,20001u,0u,1u,1u,0u,0u,0u,0},
    {9u,0u,4294967290u,1u,1u,1u,7u,0u,0u,0},
    {9u,1u,4294967290u,2u,1u,1u,0u,0u,0u,0},
    {9u,2u,4294967290u,3u,1u,1u,7u,0u,4294967290u,1000},
    {9u,3u,4294967290u,4u,1u,1u,7u,0u,0u,0},
    {9u,4u,4u,3u,1u,1u,7u,1u,4u,-1000},
    {9u,5u,4u,4u,1u,1u,7u,1u,0u,0},
    {9u,6u,19904u,0u,1u,1u,0u,0u,0u,0},
    {9u,7u,19905u,0u,1u,1u,0u,0u,0u,0},
    {10u,0u,0u,1u,1u,0u,7u,0u,0u,0},
    {10u,1u,1u,2u,1u,1u,0u,0u,0u,0},
    {10u,2u,2u,1u,1u,1u,0u,0u,0u,0},
    {10u,3u,3u,0u,0u,1u,0u,0u,0u,0},
    {10u,4u,4u,6u,1u,1u,0u,0u,0u,0},
    {10u,5u,5u,1u,1u,1u,8u,0u,0u,0},
    {10u,6u,6u,2u,1u,1u,0u,0u,0u,0},
    {11u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {11u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {11u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {11u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {11u,4u,1000u,3u,1u,1u,7u,1u,1001u,1000},
    {12u,0u,0u,1u,1u,1u,7u,0u,0u,0},
    {12u,1u,0u,2u,1u,1u,0u,0u,0u,0},
    {12u,2u,0u,3u,1u,1u,7u,0u,0u,1000},
    {12u,3u,0u,4u,1u,1u,7u,0u,0u,0},
    {12u,4u,1000u,3u,1u,1u,7u,1u,1000u,6001},
};
int main(void){
    State s={0};
    puts("scenario,event,t_us,mode,permit,target_ma");
    for(size_t i=0;i<sizeof(events)/sizeof(events[0]);++i){
        Event e=events[i];if(e.event==0u)s=(State){0};
        step(&s,e);bool permit=s.mode==ACTIVE&&s.seen_c&&s.seen_h;
        printf("%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%u,%u,%" PRId32 "\n",e.scenario,e.event,e.t,(unsigned)s.mode,permit?1u:0u,permit?s.target:0);
    }
}
