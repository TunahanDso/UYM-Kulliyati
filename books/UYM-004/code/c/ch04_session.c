#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define AGE UINT32_C(20000)
#define HALF UINT32_C(0x80000000)
#define LIMIT INT32_C(6000)
typedef enum { DISARMED, RUN, FAULT } Mode;
typedef struct {
    uint32_t session, seq, stamp_us;
    int32_t force_mN;
} Command;
typedef struct {
    Mode mode;
    uint32_t session, armed_at;
    bool seen;
    Command held;
} Core;

static bool age_ok(uint32_t now, uint32_t stamp)
{
    uint32_t d = now - stamp;
    return d < HALF && d <= AGE;
}
static bool newer(uint32_t seq, uint32_t last)
{
    uint32_t d = seq - last;
    return d != 0u && d < HALF;
}
static bool fail(Core *c)
{
    c->mode = FAULT;
    c->seen = false;
    c->held = (Command){0};
    return false;
}
static bool arm(Core *c, uint32_t session, uint32_t now,
                bool authorized, bool ready)
{
    if (c->mode != DISARMED || !authorized || !ready || !session)
        return false;
    c->mode = RUN;
    c->session = session;
    c->armed_at = now;
    c->seen = false;
    c->held = (Command){0};
    return true;
}
static bool alive(Core *c, uint32_t now, bool ready)
{
    if (c->mode != RUN)
        return false;
    uint32_t stamp = c->seen ? c->held.stamp_us : c->armed_at;
    if (!ready || !age_ok(now, stamp))
        return fail(c);
    return true;
}
static bool accept(Core *c, uint32_t now, const Command *cmd,
                   bool ready)
{
    if (!alive(c, now, ready))
        return false;
    if (!cmd || cmd->session != c->session ||
        !age_ok(now, cmd->stamp_us) ||
        (c->seen && !newer(cmd->seq, c->held.seq)) ||
        cmd->force_mN < -LIMIT || cmd->force_mN > LIMIT)
        return fail(c);
    c->held = *cmd;
    c->seen = true;
    return true;
}
static int32_t tick(Core *c, uint32_t now, bool ready)
{
    if (!alive(c, now, ready) || !c->seen)
        return 0;
    return c->held.force_mN;
}
static Core running(uint32_t now)
{
    Core c = {0};
    assert(arm(&c, 7, now, true, true));
    return c;
}
int main(void)
{
    Core c = {0};
    Command m = {7, 1, 0, 1234};
    assert(tick(&c, 0, true) == 0);
    assert(!arm(&c, 7, 0, false, true));
    assert(!arm(&c, 0, 0, true, true));
    assert(!arm(&c, 7, 0, true, false));
    c = running(0);
    assert(tick(&c, AGE, true) == 0 && c.mode == RUN);
    assert(tick(&c, AGE+1, true) == 0 && c.mode == FAULT);

    c = running(0);
    assert(accept(&c, 0, &m, true));
    for (uint32_t t=0; t<10000; t+=1000)
        assert(tick(&c, t, true) == 1234);
    m = (Command){7, 2, 10000, -6000};
    assert(accept(&c, 10000, &m, true));
    assert(tick(&c, 30000, true) == -6000);
    assert(tick(&c, 30001, true) == 0 && c.mode == FAULT);
    assert(!accept(&c, 30001, &m, true));
    assert(!arm(&c, 7, 30001, true, true));

    c = running(UINT32_MAX-5u);
    m = (Command){7, UINT32_MAX, UINT32_MAX-5u, 6000};
    assert(accept(&c, 4, &m, true));
    m = (Command){7, 0, 5, -6000};
    assert(accept(&c, 5, &m, true));
    assert(tick(&c, 6, true) == -6000);
    assert(!accept(&c, 6, &m, true) && c.mode == FAULT);

    c = running(0);
    m = (Command){8, 1, 0, 0};
    assert(!accept(&c, 0, &m, true) && c.mode == FAULT);
    c = running(0);
    m = (Command){7, 1, 1, 0};
    assert(!accept(&c, 0, &m, true) && c.mode == FAULT);
    c = running(AGE);
    m = (Command){7, 1, 0, 0};
    assert(!accept(&c, AGE+1, &m, true) && c.mode == FAULT);
    c = running(0);
    m = (Command){7, 1, HALF, 0};
    assert(!accept(&c, 0, &m, true) && c.mode == FAULT);

    c = running(0);
    m = (Command){7, 1, 0, INT32_MIN};
    assert(!accept(&c, 0, &m, true) && c.mode == FAULT);
    c = running(0);
    m.force_mN = LIMIT+1;
    assert(!accept(&c, 0, &m, true) && c.mode == FAULT);
    c = running(0);
    m.force_mN = LIMIT;
    assert(accept(&c, 0, &m, true));
    assert(tick(&c, 1, false) == 0 && c.mode == FAULT);

    c = running(0);
    assert(accept(&c, 0, &m, true));
    m.seq += HALF;
    assert(!accept(&c, 1, &m, true) && c.mode == FAULT);
    c = running(0);
    m = (Command){7, 1, 0, 100};
    assert(accept(&c, 0, &m, true));
    m = (Command){7, 2, AGE+1, 100};
    assert(!accept(&c, AGE+1, &m, true) && c.mode == FAULT);
    c = running(0);
    assert(!accept(&c, 0, NULL, true) && c.mode == FAULT);
    puts("ch04: session, asynchronous accept, hold, expiry and latch PASS");
    return 0;
}
