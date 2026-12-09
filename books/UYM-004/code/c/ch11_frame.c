#include <assert.h>
#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

_Static_assert(CHAR_BIT == 8, "Frame layout requires octets");
enum { CHANNELS = 4, FRAME_BYTES = CHANNELS * 2, MAX_AGE_US = 29 };
typedef enum {
    FRAME_OK, BAD_ARGUMENT, BAD_LENGTH, WRONG_SEQUENCE, STALE_SAMPLE, BAD_ADC
} FrameStatus;

typedef struct {
    int32_t current_ma;
    uint32_t sampled_us;
    uint32_t sequence;
} CurrentSample;

/* The caller owns a stable frame throughout the call; output is separate. */
static FrameStatus decode_frame(const uint8_t *data, size_t length,
                                uint32_t sequence, uint32_t expected,
                                uint32_t sampled_us, uint32_t now_us,
                                CurrentSample *out)
{
    if (data == NULL || out == NULL) return BAD_ARGUMENT;
    if (length != FRAME_BYTES) return BAD_LENGTH;
    if (sequence != expected) return WRONG_SEQUENCE;
    uint32_t age_us = (uint32_t)(now_us - sampled_us);
    if (age_us > MAX_AGE_US) return STALE_SAMPLE;

    int32_t current_code = 0;
    for (size_t i = 0; i < CHANNELS; ++i) {
        size_t offset = i * 2u;
        uint32_t code = (uint32_t)data[offset]
                      | ((uint32_t)data[offset + 1u] << 8);
        if (code > 4095u) return BAD_ADC;
        if (i == 0u) current_code = (int32_t)code;
    }
    int32_t numerator = (current_code - 2048) * INT32_C(16500);
    int32_t rounded = numerator + (numerator < 0 ? -2048 : 2048);
    *out = (CurrentSample){ rounded / 4096, sampled_us, sequence };
    return FRAME_OK;
}

static void expect_rejection(const uint8_t *data, size_t length,
                             uint32_t sequence, uint32_t sampled, uint32_t now,
                             FrameStatus expected_error)
{
    CurrentSample out = { -777, 8u, 9u };
    assert(decode_frame(data, length, sequence, 12u, sampled, now, &out)
           == expected_error);
    assert(out.current_ma == -777 && out.sampled_us == 8u && out.sequence == 9u);
}

int main(void)
{
    uint8_t data[FRAME_BYTES] = {0};
    CurrentSample out = {0};
    for (uint32_t code = 0; code <= 4095u; ++code) {
        data[0] = (uint8_t)(code & 255u);
        data[1] = (uint8_t)(code >> 8);
        assert(decode_frame(data, sizeof data, 12u, 12u, 100u, 129u, &out) == FRAME_OK);
        long long exact_numerator = ((long long)code - 2048) * 16500;
        long long error = (long long)out.current_ma * 4096 - exact_numerator;
        assert(error >= -2048 && error <= 2048);
        if (error == 2048) assert(exact_numerator > 0);
        if (error == -2048) assert(exact_numerator < 0);
        assert(out.sampled_us == 100u && out.sequence == 12u);
    }
    expect_rejection(NULL, 8u, 12u, 100u, 110u, BAD_ARGUMENT);
    assert(decode_frame(data, 8u, 12u, 12u, 100u, 110u, NULL) == BAD_ARGUMENT);
    expect_rejection(data, 7u, 12u, 100u, 110u, BAD_LENGTH);
    expect_rejection(data, 9u, 12u, 100u, 110u, BAD_LENGTH);
    expect_rejection(data, 8u, 11u, 100u, 110u, WRONG_SEQUENCE);
    expect_rejection(data, 8u, 13u, 100u, 110u, WRONG_SEQUENCE);
    expect_rejection(data, 8u, 12u, 100u, 130u, STALE_SAMPLE);
    expect_rejection(data, 8u, 12u, 111u, 110u, STALE_SAMPLE);
    assert(decode_frame(data, 8u, 12u, 12u, UINT32_MAX - 4u, 5u, &out) == FRAME_OK);
    for (size_t i = 0; i < CHANNELS; ++i) {
        uint8_t saved = data[2u * i + 1u];
        data[2u * i + 1u] = 16u;
        expect_rejection(data, 8u, 12u, 100u, 110u, BAD_ADC);
        data[2u * i + 1u] = saved;
    }
    puts("UYM-004 ch11: all ADC codes and frame contract checks passed");
    return 0;
}
