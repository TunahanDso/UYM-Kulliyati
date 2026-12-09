#![no_std]

pub trait WriteFlags {
    fn write_flags(&mut self, value: u32);
}

pub fn acknowledge<B: WriteFlags>(backend: &mut B, mask: u32)
    -> Result<(), &'static str>
{
    if mask & !3 != 0 {
        return Err("unsupported flag");
    }
    backend.write_flags(mask);
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    struct Mock { pending: u32, writes: u32 }
    impl WriteFlags for Mock {
        fn write_flags(&mut self, value: u32) {
            self.pending &= !value;
            self.writes += 1;
        }
    }
    #[test]
    fn all_two_flag_cases() {
        for initial in 0..4 {
            for mask in 0..4 {
                let mut m = Mock { pending: initial, writes: 0 };
                assert_eq!(acknowledge(&mut m, mask), Ok(()));
                assert_eq!(m.pending, initial & !mask);
                assert_eq!(m.writes, 1);
                assert!(acknowledge(&mut m, 4).is_err());
                assert_eq!(m.writes, 1);
            }
        }
    }
}
