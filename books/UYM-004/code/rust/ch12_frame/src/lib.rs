#![no_std]
#![forbid(unsafe_code)]

//! Ownership model of a simulated DMA slot. No device registers are accessed.
//!
//! An in-flight slot exposes no sample:
//! ```compile_fail,E0599
//! use uym_frame::Slot;
//! let busy = Slot::new([0; 8]).submit();
//! busy.decode(0, 0);
//! ```
//!
//! Submitting consumes the handle:
//! ```compile_fail,E0382
//! use uym_frame::Slot;
//! let idle = Slot::new([0; 8]);
//! let busy = idle.submit();
//! let duplicate = idle.submit();
//! ```

pub struct Idle;
pub struct InFlight;
pub struct Ready {
    sequence: u32,
    sampled_us: u32,
}

pub struct Slot<State> {
    bytes: [u8; 8],
    state: State,
}

impl Slot<Idle> {
    pub fn new(bytes: [u8; 8]) -> Self {
        Self { bytes, state: Idle }
    }

    pub fn submit(self) -> Slot<InFlight> {
        Slot {
            bytes: self.bytes,
            state: InFlight,
        }
    }
}

impl Slot<InFlight> {
    /// Supply the complete payload and its metadata in a host simulation.
    pub fn simulate_completion(
        self,
        bytes: [u8; 8],
        sequence: u32,
        sampled_us: u32,
    ) -> Slot<Ready> {
        Slot {
            bytes,
            state: Ready {
                sequence,
                sampled_us,
            },
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub enum FrameError {
    Sequence,
    Age,
    Adc { channel: usize },
}

#[derive(Debug, PartialEq, Eq)]
pub struct Sample {
    pub current_ma: i32,
    pub sampled_us: u32,
    pub sequence: u32,
}

impl Slot<Ready> {
    pub fn decode(&self, expected: u32, now_us: u32) -> Result<Sample, FrameError> {
        if self.state.sequence != expected {
            return Err(FrameError::Sequence);
        }
        if now_us.wrapping_sub(self.state.sampled_us) > 29 {
            return Err(FrameError::Age);
        }

        let mut codes = [0u16; 4];
        for (channel, code) in codes.iter_mut().enumerate() {
            let offset = 2 * channel;
            let pair = [self.bytes[offset], self.bytes[offset + 1]];
            *code = u16::from_le_bytes(pair);
            if *code > 4095 {
                return Err(FrameError::Adc { channel });
            }
        }
        let numerator = (i32::from(codes[0]) - 2048) * 16_500;
        let rounded = numerator + if numerator < 0 { -2048 } else { 2048 };
        Ok(Sample {
            current_ma: rounded / 4096,
            sampled_us: self.state.sampled_us,
            sequence: self.state.sequence,
        })
    }

    pub fn recycle(self) -> Slot<Idle> {
        Slot::new(self.bytes)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ready(bytes: [u8; 8], time: u32) -> Slot<Ready> {
        let flight = Slot::new([0; 8]).submit();
        flight.simulate_completion(bytes, 7, time)
    }

    #[test]
    fn every_code_rounds_to_nearest_with_ties_away() {
        for code in 0..=4095u16 {
            let mut bytes = [0; 8];
            bytes[..2].copy_from_slice(&code.to_le_bytes());
            let sample = ready(bytes, 100).decode(7, 129).unwrap();
            let exact = (i64::from(code) - 2048) * 16_500;
            let residual = i64::from(sample.current_ma) * 4096 - exact;
            assert!(residual.abs() <= 2048);
            if residual.abs() == 2048 {
                assert_eq!(residual.signum(), exact.signum());
            }
            assert_eq!((sample.sequence, sample.sampled_us), (7, 100));
        }
    }

    #[test]
    fn stale_future_wrap_and_sequence() {
        let frame = ready([0; 8], 100);
        assert_eq!(frame.decode(7, 130), Err(FrameError::Age));
        assert_eq!(frame.decode(7, 99), Err(FrameError::Age));
        assert_eq!(frame.decode(6, 110), Err(FrameError::Sequence));
        assert_eq!(frame.decode(8, 110), Err(FrameError::Sequence));
        assert!(ready([0; 8], u32::MAX - 4).decode(7, 5).is_ok());
    }

    #[test]
    fn each_bad_channel_is_rejected() {
        for channel in 0..4 {
            let mut bytes = [0; 8];
            bytes[channel * 2 + 1] = 16;
            let result = ready(bytes, 0).decode(7, 0);
            assert_eq!(result, Err(FrameError::Adc { channel }));
        }
    }

    #[test]
    fn recycled_slot_carries_the_next_sample() {
        let first = ready([0; 8], 10);
        let old = first.decode(7, 10).unwrap();
        let mut bytes = [0; 8];
        bytes[1] = 10;
        let next = first.recycle().submit().simulate_completion(bytes, 8, 60);
        assert_eq!(next.decode(8, 60).unwrap().current_ma, 2063);
        assert_eq!((old.current_ma, old.sequence), (-8250, 7));
    }
}
