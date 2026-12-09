#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef enum { PASS, INCONCLUSIVE, FAIL, INVALID } Verdict;
static Verdict decide(int32_t m,int32_t u,bool valid){
    if(!valid||u<0||m< -1000000||m>1000000||u>1000000)return INVALID;
    int64_t a=m<0?-(int64_t)m:(int64_t)m;
    if(a+u<=5000)return PASS;
    if(a-u>5000)return FAIL;
    return INCONCLUSIVE;
}
static unsigned advance(unsigned stage,unsigned report,Verdict v,bool identity,bool fixture,bool authorized){
    if(!identity)return 0u;
    if(stage<6u&&report==stage&&v==PASS&&fixture&&authorized)return stage+1u;
    return stage;
}
int main(void){
    unsigned counts[3]={0};
    for(int32_t u=0;u<=2000;u+=250)for(int32_t m=-7000;m<=7000;m+=100){
        Verdict v=decide(m,u,true);assert(v!=INVALID);++counts[v];
    }
    assert(counts[0]==725u&&counts[1]==360u&&counts[2]==184u);
    assert(decide(4000,1000,true)==PASS);
    assert(decide(4500,1000,true)==INCONCLUSIVE);
    assert(decide(-6500,1000,true)==FAIL);
    assert(decide(0,-1,true)==INVALID&&decide(0,0,false)==INVALID);
    assert(decide(INT32_MIN,0,true)==INVALID&&decide(0,INT32_MAX,true)==INVALID);
    unsigned n=0,progress=0;
    for(unsigned s=0;s<=6u;++s)for(unsigned r=0;r<=6u;++r)
      for(unsigned v=0;v<4u;++v)for(unsigned bits=0;bits<8u;++bits){
        bool id=(bits&1u)!=0u,fixture=(bits&2u)!=0u,auth=(bits&4u)!=0u;
        unsigned next=advance(s,r,(Verdict)v,id,fixture,auth);
        unsigned want=!id?0u:(s<6u&&r==s&&v==0u&&bits==7u?s+1u:s);
        assert(next==want);++n;if(next>s)++progress;
      }
    assert(n==1568u&&progress==6u);
    unsigned s=0;for(unsigned i=0;i<6u;++i)s=advance(s,i,PASS,true,true,true);
    assert(s==6u&&advance(s,6u,PASS,true,true,true)==6u);
    assert(advance(s,6u,PASS,false,true,true)==0u);
    printf("ch29 C PASS: %u/%u/%u decisions; %u gate cases\n",counts[0],counts[1],counts[2],n);
}
