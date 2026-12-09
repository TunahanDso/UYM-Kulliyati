#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

typedef struct {
    uint32_t origin, sample, ready, start, finish, apply;
    uint32_t expected_id, applied_id;
} Trace;

/* Ideal trace, externally associated with one physical cycle. */
static bool accepted(Trace t) {
    uint32_t sample = t.sample - t.origin;
    uint32_t ready = t.ready - t.origin;
    uint32_t start = t.start - t.origin;
    uint32_t finish = t.finish - t.origin;
    uint32_t apply = t.apply - t.origin;
    return sample == 13u && ready >= 17u && ready <= start &&
        start <= 42u && start <= finish && finish <= 48u &&
        finish - start <= 6u && apply == 50u &&
        t.expected_id == t.applied_id;
}

static Trace trace(uint32_t origin, uint32_t ready,
                   uint32_t start, uint32_t finish) {
    return (Trace){origin, origin + 13u, origin + ready,
                   origin + start, origin + finish, origin + 50u,
                   123u, 123u};
}

int main(void) {
    unsigned tested = 0;
    const uint32_t origins[] = {0u, UINT32_MAX - 20u};
    for (unsigned i = 0; i < 2u; ++i)
        for (uint32_t r = 17u; r <= 50u; ++r)
            for (uint32_t s = 17u; s <= 50u; ++s)
                for (uint32_t f = 17u; f <= 50u; ++f) {
                    /* Independent enumerated legal finish window. */
                    bool expected = false;
                    if (r <= s && s <= 42u)
                        for (uint32_t d = 0; d <= 6u; ++d)
                            if (s + d == f && f <= 48u) expected = true;
                    assert(accepted(trace(origins[i], r, s, f)) == expected);
                    ++tested;
                }
    assert(tested == 78608u);
    Trace t = trace(UINT32_MAX - 20u, 17u, 42u, 48u);
    assert(accepted(t));
    t.applied_id++;
    assert(!accepted(t));
    t = trace(0u, 17u, 42u, 48u);
    t.apply = 100u;
    assert(!accepted(t));
    t = trace(0u, 17u, 27u, 33u);
    t.sample = 12u;
    assert(!accepted(t));
    t = trace(0u, 17u, 27u, 33u);
    t.ready = UINT32_MAX;
    assert(!accepted(t));
    assert(!accepted(trace(0u, 16u, 27u, 33u)));
    printf("ch16 trace PASS: %u combinations + invalid events\n", tested);
}
