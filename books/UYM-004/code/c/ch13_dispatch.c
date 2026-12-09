/* Deterministic host model. One caller owns the machine; no MMIO. */
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

enum { PERIOD_US = 50, SAMPLE_PHASE = 13, LAST_START = 42 };
typedef enum { DISABLED, WAIT_FRAME, LATCHED } State;
typedef enum { NONE, REQUEST_PRELOAD, INHIBIT } Action;
typedef enum { NO_ERROR, INPUT_FAULT, MISSED, INVALID_FRAME } Reason;
typedef struct {
    State state;
    uint32_t release_us, expected;
    Reason reason;
} Machine;
typedef struct {
    bool fault, clear, enable, ready;
    uint32_t sequence, sampled_us;
} Inputs;

static Action trip(Machine *m, Reason why)
{
    m->state = LATCHED;
    m->reason = why;
    return INHIBIT;
}

static Action step(Machine *m, uint32_t now, Inputs in)
{
    if (in.fault) return trip(m, m->state == LATCHED ? m->reason : INPUT_FAULT);
    if (m->state == LATCHED) {
        if (in.clear && !in.enable) {
            m->state = DISABLED;
            m->reason = NO_ERROR;
        }
        return INHIBIT;
    }
    if (m->state == DISABLED) {
        if (in.enable) {
            m->release_us = now;
            m->expected = in.sequence;
            m->state = WAIT_FRAME;
        }
        return INHIBIT;
    }

    /* The next release can still be in the future after an early success. */
    uint32_t phase = (uint32_t)(now - m->release_us);
    if (phase >= UINT32_C(0x80000000)) return NONE;
    if (phase > LAST_START) return trip(m, MISSED);
    if (!in.ready) return NONE;

    uint32_t target_sample = (uint32_t)(m->release_us + SAMPLE_PHASE);
    if (phase < SAMPLE_PHASE || in.sequence != m->expected ||
        in.sampled_us != target_sample)
        return trip(m, INVALID_FRAME);

    m->release_us = (uint32_t)(m->release_us + PERIOD_US);
    m->expected = (uint32_t)(m->expected + 1u);
    return REQUEST_PRELOAD;
}

static Machine start(uint32_t release, uint32_t first)
{
    Machine m = {0};
    Inputs arm = {.enable = true, .sequence = first};
    assert(step(&m, release, arm) == INHIBIT && m.state == WAIT_FRAME);
    return m;
}

static Inputs frame(uint32_t release, uint32_t sequence)
{
    return (Inputs){.ready = true, .sequence = sequence,
                    .sampled_us = (uint32_t)(release + SAMPLE_PHASE)};
}

int main(void)
{
    for (unsigned phase = 0; phase <= PERIOD_US; ++phase) {
        for (unsigned mask = 0; mask < 4; ++mask) {
            Machine m = start(1000u, 7u);
            Inputs in = frame(1000u, 7u);
            in.ready = (mask & 1u) != 0u;
            in.fault = (mask & 2u) != 0u;
            Action a = step(&m, 1000u + phase, in);
            bool permit = in.ready && !in.fault && phase >= 13 && phase <= 42;
            assert((a == REQUEST_PRELOAD) == permit);
            if (in.fault) assert(m.reason == INPUT_FAULT && a == INHIBIT);
            else if (phase > 42) assert(m.reason == MISSED && a == INHIBIT);
            else if (in.ready && phase < 13) assert(m.reason == INVALID_FRAME);
        }
    }

    uint32_t origin = UINT32_MAX - 20u;
    Machine m = start(origin, UINT32_MAX);
    Inputs first = frame(origin, UINT32_MAX);
    assert(step(&m, 21u, first) == REQUEST_PRELOAD); /* phase 42 */
    assert(m.expected == 0u && m.release_us == 29u);
    assert(step(&m, 22u, (Inputs){0}) == NONE);
    assert(step(&m, 42u, frame(29u, 0u)) == REQUEST_PRELOAD);
    assert(step(&m, 92u, frame(79u, 0u)) == INHIBIT);
    assert(m.reason == INVALID_FRAME);
    assert(step(&m, 93u, (Inputs){.fault=true,.clear=true}) == INHIBIT);
    assert(m.reason == INVALID_FRAME);
    assert(step(&m, 94u, (Inputs){.clear=true,.enable=true}) == INHIBIT);
    assert(m.state == LATCHED);
    assert(step(&m, 95u, (Inputs){.clear=true}) == INHIBIT);
    assert(m.state == DISABLED);
    assert(step(&m, 96u, (Inputs){0}) == INHIBIT && m.state == DISABLED);
    assert(step(&m, 97u, (Inputs){.enable=true,.sequence=55u}) == INHIBIT);
    Inputs wrong_time = frame(97u,55u);
    wrong_time.sampled_us++;
    assert(step(&m, 120u, wrong_time) == INHIBIT && m.reason == INVALID_FRAME);
    puts("204 phase/flag cases and wrap, identity, fault and recovery traces passed");
    return 0;
}
