"""Physical sample ages and double-buffer reuse in microseconds (UYM-004)."""

PERIOD_US = 50
SAMPLE_PHASE_US = 13
PUBLISH_US = 4
COMPUTE_US = 6


def sample_ages(frame_count):
    if frame_count < 1:
        raise ValueError("A block needs at least one frame")
    samples = [SAMPLE_PHASE_US + i * PERIOD_US for i in range(frame_count)]
    write_time = samples[-1] + PUBLISH_US + COMPUTE_US
    return [write_time - timestamp for timestamp in samples]


def reuse_margin(frames, notification, service, guard):
    return frames * PERIOD_US - notification - service - guard


def main():
    print("frames,notifications_per_second,first_age_us,last_age_us,setup_margin_us")
    for frames, expected_age in [(1, 10), (2, 60), (8, 360), (32, 1560)]:
        ages = sample_ages(frames)
        assert ages == list(range(expected_age, 9, -PERIOD_US))
        margin = PERIOD_US - SAMPLE_PHASE_US - 2 - ages[0]
        assert (margin >= 0) == (frames == 1)
        print(frames, 1_000_000 // (frames * PERIOD_US), ages[0], ages[-1], margin, sep=",")
    for service, expected in [(330, 20), (350, 0), (360, -10)]:
        margin = reuse_margin(8, 35, service, 15)
        assert margin == expected
        assert (margin > 0) == (service == 330)


if __name__ == "__main__":
    main()
