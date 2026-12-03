#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

typedef enum { DISARMED, RUN, FAULT } Mode;
typedef struct {
    Mode mode;
    bool seen;
    uint32_t last_seq;
} Core;
typedef struct {
    uint32_t stamp_us;
    uint32_t seq;
    int32_t force_mN;
} Command;

#define MAX_AGE UINT32_C(20000)
#define HALF UINT32_C(0x80000000)
#define FORCE_LIMIT INT32_C(6000)

static bool arm(Core *c, bool authorized, bool ready)
{
    if (c->mode != DISARMED || !authorized || !ready)
        return false;
    c->mode = RUN;
    return true;
}
static bool newer(uint32_t seq, uint32_t last)
{
    uint32_t d = seq - last;
    return d != 0u && d < HALF;
}
static int32_t step(Core *c, uint32_t now,
                    const Command *cmd, bool ready)
{
    if (c->mode != RUN)
        return 0;
    if (!ready || cmd == NULL) {
        c->mode = FAULT;
        return 0;
    }
    uint32_t age = now - cmd->stamp_us;
    if (age >= HALF || age > MAX_AGE ||
        (c->seen && !newer(cmd->seq, c->last_seq)) ||
        cmd->force_mN < -FORCE_LIMIT ||
        cmd->force_mN > FORCE_LIMIT) {
        c->mode = FAULT;
        return 0;
    }
    c->seen = true;
    c->last_seq = cmd->seq;
    return cmd->force_mN;
}
static Core running(void)
{
    Core c = {0};
    assert(arm(&c, true, true));
    return c;
}
int main(void)
{
    Command cmd = {100, 1, 1000};
    Core c = {0};
    assert(step(&c, 100, &cmd, true) == 0);
    assert(!arm(&c, false, true));
    assert(!arm(&c, true, false));
    assert(arm(&c, true, true));
    assert(step(&c, 20100, &cmd, true) == 1000);
    c = running();
    assert(step(&c, 20101, &cmd, true) == 0 && c.mode == FAULT);
    cmd.stamp_us = 20102; cmd.seq = 2;
    assert(step(&c, 20102, &cmd, true) == 0 && c.mode == FAULT);
    assert(!arm(&c, true, true));
    c = running();
    cmd = (Command){UINT32_MAX - 5u, UINT32_MAX, -6000};
    assert(step(&c, 4, &cmd, true) == -6000);
    cmd = (Command){5, 0, 6000};
    assert(step(&c, 5, &cmd, true) == 6000);
    assert(step(&c, 6, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd = (Command){11, 1, 100};
    assert(step(&c, 10, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd = (Command){HALF, 1, 100};
    assert(step(&c, 0, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd = (Command){10, 10, 100};
    assert(step(&c, 10, &cmd, true) == 100);
    cmd.seq = 9;
    assert(step(&c, 11, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd.seq = 0;
    assert(step(&c, 10, &cmd, true) == 100);
    cmd.seq = HALF;
    assert(step(&c, 11, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd = (Command){10, 1, 6001};
    assert(step(&c, 10, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    cmd.force_mN = INT32_MIN;
    assert(step(&c, 10, &cmd, true) == 0 && c.mode == FAULT);
    c = running();
    assert(step(&c, 10, NULL, true) == 0 && c.mode == FAULT);
    c = running();
    cmd.force_mN = 1;
    assert(step(&c, 10, &cmd, false) == 0 && c.mode == FAULT);
    puts("ch01: authorization, age, wrap, sequence, limits and latch PASS");
    return 0;
}
