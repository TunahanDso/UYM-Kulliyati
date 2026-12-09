// UYM-F1 decoded body validation; no stream parser.
pub fn crc16(data: &[u8]) -> u16 {
    let mut crc=0xffffu16;
    for &b in data {
        crc ^= (b as u16)<<8;
        for _ in 0..8 { crc=if crc&0x8000!=0 {(crc<<1)^0x1021} else {crc<<1}; }
    }
    crc
}
pub fn validate(body: &[u8]) -> bool {
    if body.len()<8 || body.len()>72 || body[0]!=1 { return false; }
    let len=u16::from_le_bytes([body[4],body[5]]) as usize;
    let n=body.len();
    len==n-8 && crc16(&body[..n-2])==u16::from_be_bytes([body[n-2],body[n-1]])
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn check() { assert_eq!(crc16(b"123456789"),0x29b1); assert!(!validate(&[])); }
}
