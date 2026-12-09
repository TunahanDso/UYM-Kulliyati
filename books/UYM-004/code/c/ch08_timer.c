#include <assert.h>
#include <stdint.h>
#include <stdio.h>

#define HALF UINT32_C(0x80000000)
typedef enum { WAIT, DUE, INVALID } Status;
typedef struct {
    Status status;
    uint32_t next;
    uint32_t missed;
    uint32_t late;
} Release;

static Release poll(uint32_t now, uint32_t deadline,
                    uint32_t period)
{
    uint32_t delta = now - deadline;
    if (period == 0 || period >= HALF || delta == HALF)
        return (Release){INVALID,deadline,0,0};
    if (delta > HALF)
        return (Release){WAIT,deadline,0,0};
    uint32_t n = delta / period + 1;
    uint32_t next = (uint32_t)((uint64_t)deadline +
                              (uint64_t)n * period);
    return (Release){DUE,next,n-1,delta};
}
static void expect(uint32_t now, uint32_t deadline,
                   uint32_t period, Status status,
                   uint32_t next, uint32_t missed)
{
    Release r=poll(now,deadline,period);
    assert(r.status==status);
    assert(r.next==next && r.missed==missed);
    if (status==DUE) {
        uint32_t ahead=r.next-now;
        assert(ahead>0 && ahead<=period);
        assert(r.late==now-deadline);
    }
}
int main(void)
{
    expect(999,1000,1000,WAIT,1000,0);
    expect(1000,1000,1000,DUE,2000,0);
    expect(3500,1000,1000,DUE,4000,2);
    expect(3999,1000,1000,DUE,4000,2);
    expect(0,HALF,1000,INVALID,HALF,0);
    expect(0,0,0,INVALID,0,0);
    expect(0,0,HALF,INVALID,0,0);
    expect(4,UINT32_MAX-5u,10,DUE,14,1);
    expect(UINT32_MAX-1u,4,10,WAIT,4,0);
    expect(HALF-1,0,1,DUE,HALF,HALF-1);
    /* Independent small integer oracle, including wrap. */
    for (uint32_t p=1;p<=17;p++) {
        for (uint32_t late=0;late<=100;late++) {
            uint32_t d=UINT32_MAX-31u;
            uint32_t next=d, missed=0;
            while ((uint32_t)(d+late-next)<HALF) {
                next+=p;
                if ((uint32_t)(d+late-next)<HALF) ++missed;
            }
            expect(d+late,d,p,DUE,next,missed);
        }
    }
    puts("ch08: wrap, invalid boundaries, 1717 release oracle cases PASS");
    return 0;
}
