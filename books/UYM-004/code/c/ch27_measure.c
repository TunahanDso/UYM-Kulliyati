#include <assert.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
typedef enum { PASS, INCONCLUSIVE, FAIL, INVALID } Verdict;
typedef struct { uint32_t stamp,seq,frame; uint16_t event,flags; } Event;
static Verdict max_gate(int32_t m,int32_t limit){
    if(m-2>limit)return FAIL;
    if(m+2<=limit)return PASS;
    return INCONCLUSIVE;
}
static Verdict min_gate(int32_t m,int32_t limit){
    if(m+2<limit)return FAIL;
    if(m-2>=limit)return PASS;
    return INCONCLUSIVE;
}
static Verdict classify(const Event *e,size_t n){
    if(n!=6u||e==NULL)return INVALID;
    int32_t t[6];
    for(unsigned i=0;i<6u;++i){
        uint32_t dt=e[i].stamp-e[0].stamp;
        if(dt>60u||e[i].seq!=e[0].seq+i||e[i].frame!=e[0].frame||e[i].event!=i||e[i].flags!=0u)return INVALID;
        t[i]=(int32_t)dt;
        if(i>0u&&t[i]<t[i-1u])return INVALID;
    }
    Verdict gates[]={max_gate(t[4]-t[3],6),max_gate(t[3]-t[1],29),max_gate(t[4],48),min_gate(t[5]-t[4],2)};
    Verdict result=PASS;
    for(unsigned i=0;i<4u;++i)if(gates[i]>result)result=gates[i];
    return result;
}
static void build(Event e[6],uint32_t s,uint32_t b,uint32_t d,uint32_t u){
    const uint32_t times[]={0u,s,17u,b,b+d,u};
    for(unsigned i=0;i<6u;++i)e[i]=(Event){UINT32_MAX-20u+times[i],UINT32_MAX-2u+i,9u,(uint16_t)i,0u};
}
int main(void){
    unsigned counts[4]={0};Event e[6];
    for(uint32_t s=12;s<=14u;++s)for(uint32_t b=17;b<=44u;++b)for(uint32_t d=0;d<=10u;++d)for(uint32_t u=49;u<=51u;++u){
        build(e,s,b,d,u);
        Verdict v=classify(e,6);++counts[v];
    }
    assert(counts[0]==1080u&&counts[1]==1132u&&counts[2]==467u&&counts[3]==93u);
    build(e,13,38,4,50);assert(classify(e,6)==PASS);
    assert(classify(e,5)==INVALID);
    e[3].seq++;assert(classify(e,6)==INVALID);
    build(e,13,38,4,50);e[3].frame++;assert(classify(e,6)==INVALID);
    build(e,13,38,4,50);e[3].event=2;assert(classify(e,6)==INVALID);
    build(e,13,38,4,50);e[3].flags=1;assert(classify(e,6)==INVALID);
    build(e,13,38,4,61);assert(classify(e,6)==INVALID);
    build(e,13,38,6,50);assert(classify(e,6)==INCONCLUSIVE);
    build(e,13,38,9,50);assert(classify(e,6)==FAIL);
    printf("ch27 C PASS: %u/%u/%u/%u\n",counts[0],counts[1],counts[2],counts[3]);
}
