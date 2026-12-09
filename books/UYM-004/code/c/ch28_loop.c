#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef enum {OFF,ACTIVE,FAULT} Mode;
typedef struct {Mode mode;bool seen;uint32_t last;} State;
typedef struct {bool pg,sensor,deadline,arm,valid;} Input;
static int32_t step(State *s,uint32_t t,Input x){
    if(!x.pg){s->mode=OFF;s->seen=false;}
    else if(s->mode!=FAULT){
        if(!x.sensor||!x.deadline||(s->mode==ACTIVE&&t-s->last>19u)){s->mode=FAULT;s->seen=false;}
        else{
            if(s->mode==OFF&&x.arm){s->mode=ACTIVE;s->last=t;s->seen=false;}
            if(s->mode==ACTIVE&&x.valid){s->last=t;s->seen=true;}
        }
    }
    return s->mode==ACTIVE&&s->seen?1000:0;
}
static void test(void){
    unsigned count=0;
    for(unsigned mode=0;mode<3u;++mode)for(unsigned seen=0;seen<2u;++seen)
      for(uint32_t age=19u;age<=21u;++age)for(unsigned bits=0;bits<32u;++bits){
        State s={(Mode)mode,seen!=0u,0u};
        Input x={(bits&1u)!=0u,(bits&2u)!=0u,(bits&4u)!=0u,(bits&8u)!=0u,(bits&16u)!=0u};
        int32_t target=step(&s,age,x);
        assert(target==0||target==1000);
        if(!x.pg)assert(s.mode==OFF&&target==0&&!s.seen);
        else if(mode==FAULT||!x.sensor||!x.deadline||(mode==ACTIVE&&age>19u))assert(s.mode==FAULT&&target==0);
        else if(mode==OFF&&!x.arm)assert(s.mode==OFF&&target==0);
        else assert(s.mode==ACTIVE&&target==((mode==ACTIVE&&seen!=0u)||x.valid?1000:0));
        ++count;
      }
    assert(count==576u);
}
int main(void){
    test();puts("scenario,t,mode,target,current");
    for(unsigned s=0;s<6u;++s){
        State st={OFF,false,0u};int32_t i=0;
        for(uint32_t t=0;t<=80u;++t){
            Input x={!(s==3u&&t>=20u&&t<30u),!(s==2u&&t==20u),!(s==5u&&t==20u),t==0u||t==40u,t%10u==0u&&!((s==1u||s==4u)&&t>=20u)};
            int32_t r=step(&st,t,x);i+=(r-i)/4;
            printf("%u,%u,%u,%d,%d\n",s,t,(unsigned)st.mode,r,i);
        }
    }
}
