#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

typedef struct {
    void *ctx;
    uint32_t (*read)(void *);
    void (*write)(void *, uint32_t);
} Reg;

static bool field_write(Reg r, unsigned shift,
                        unsigned width, uint32_t value)
{
    if (!width || width > 32 || shift >= 32 ||
        width > 32 - shift)
        return false;
    uint64_t max = (UINT64_C(1) << width) - 1;
    if (value > max)
        return false;
    uint32_t mask = (uint32_t)(max << shift);
    uint32_t old = r.read(r.ctx);
    r.write(r.ctx, (old & ~mask) | (value << shift));
    return true;
}
static bool ack(Reg r, uint32_t mask)
{
    if (mask & ~UINT32_C(3))
        return false;
    r.write(r.ctx, mask);
    return true;
}
typedef struct {
    uint32_t value;
    unsigned reads, writes;
    bool w1c;
} Mock;
static uint32_t read_mock(void *p)
{
    Mock *m=p;
    ++m->reads;
    return m->value;
}
static void write_mock(void *p, uint32_t v)
{
    Mock *m=p;
    ++m->writes;
    m->value=m->w1c ? m->value & ~v : v;
}
static Reg reg(Mock *m)
{
    return (Reg){m,read_mock,write_mock};
}
int main(void)
{
    Mock m={UINT32_C(0xa5a500f3),0,0,false};
    assert(field_write(reg(&m),4,3,5));
    assert(m.value==UINT32_C(0xa5a500d3));
    assert(m.reads==1 && m.writes==1);
    assert(field_write(reg(&m),0,32,UINT32_MAX));
    assert(m.value==UINT32_MAX);
    assert(field_write(reg(&m),31,1,0));
    assert(m.value==UINT32_C(0x7fffffff));
    unsigned writes=m.writes, reads=m.reads;
    assert(!field_write(reg(&m),0,0,0));
    assert(!field_write(reg(&m),31,2,0));
    assert(!field_write(reg(&m),32,1,0));
    assert(!field_write(reg(&m),0,33,0));
    assert(!field_write(reg(&m),4,3,8));
    assert(m.writes==writes && m.reads==reads);
    for (uint32_t initial=0; initial<4; ++initial) {
        for (uint32_t mask=0; mask<4; ++mask) {
            m=(Mock){initial,0,0,true};
            assert(ack(reg(&m),mask));
            assert(m.value==(initial & ~mask));
            assert(m.reads==0 && m.writes==1);
            assert(!ack(reg(&m),4));
            assert(m.writes==1);
        }
    }
    m=(Mock){3,0,0,true};
    uint32_t snapshot=read_mock(&m);
    write_mock(&m,snapshot & ~UINT32_C(1));
    assert(m.value==1); /* wrong: B lost, A remains */
    m=(Mock){1,0,0,true};
    snapshot=read_mock(&m);
    m.value |= 2; /* asynchronous B event */
    assert(snapshot==1 && ack(reg(&m),1) && m.value==2);
    m=(Mock){0,0,0,false};
    snapshot=read_mock(&m);
    write_mock(&m,2); /* ISR */
    write_mock(&m,snapshot | 1);
    assert(m.value==1); /* lost ISR update */
    puts("ch07: field bounds, 16 W1C cases, side effects and lost update PASS");
    return 0;
}
