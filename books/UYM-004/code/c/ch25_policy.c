#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef enum { RECOVERY, CONFIRMED, CANDIDATE } Choice;
static Choice boot(uint32_t floor,uint32_t c,uint32_t n,bool ca,bool na,bool compatible,bool trial,bool spent) {
    if(!ca||c<floor)return RECOVERY;
    if(na&&compatible&&n>=floor&&trial&&spent)return CANDIDATE;
    return CONFIRMED;
}
static bool advance(uint32_t *floor,uint32_t next,bool authenticated,bool healthy,bool committed) {
    if(!authenticated||!healthy||!committed||next<*floor)return false;
    *floor=next;return true;
}
int main(void) {
    unsigned count=0,rec=0,conf=0,cand=0,updates=0;
    for(uint32_t f=0;f<5u;++f)for(uint32_t c=0;c<5u;++c)for(uint32_t n=0;n<5u;++n)
        for(unsigned mask=0;mask<32u;++mask){
            bool ca=(mask&1u)!=0u,na=(mask&2u)!=0u,compat=(mask&4u)!=0u;
            bool trial=(mask&8u)!=0u,spent=(mask&16u)!=0u;
            Choice x=boot(f,c,n,ca,na,compat,trial,spent);
            if(!ca||c<f){assert(x==RECOVERY);++rec;}
            else if(mask==31u&&n>=f){assert(x==CANDIDATE);++cand;}
            else {assert(x==CONFIRMED);++conf;}
            ++count;
        }
    assert(count==4000u&&rec+conf+cand==count);
    unsigned ncases=0;
    for(uint32_t f=0;f<5u;++f)for(uint32_t n=0;n<5u;++n)for(unsigned mask=0;mask<8u;++mask){
        uint32_t value=f;
        bool ok=advance(&value,n,(mask&1u)!=0u,(mask&2u)!=0u,(mask&4u)!=0u);
        bool want=mask==7u&&n>=f;assert(ok==want);
        assert(value==(want?n:f));++ncases;if(ok)++updates;
    }
    assert(ncases==200u&&updates==15u);
    uint32_t f=UINT32_MAX;assert(!advance(&f,0u,true,true,true));
    printf("ch25 C PASS: %u boot cases (%u/%u/%u), %u floor cases\n",count,rec,conf,cand,ncases);
}
