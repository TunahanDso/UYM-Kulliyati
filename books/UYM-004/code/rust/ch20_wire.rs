#[derive(Debug,PartialEq,Eq)]
struct Message { ma:i32, session:u32, sequence:u32, stamp:u32 }
#[derive(Debug,PartialEq,Eq)]
struct Invalid;
fn crc(b:&[u8])->u16 {
    let mut c=65535u32;
    for &v in b {
        c^=u32::from(v)<<8;
        for _ in 0..8 { c=((c<<1)^if c&32768!=0 {4129} else {0})&65535; }
    }
    c as u16
}
fn decode(b:&[u8],session:u32,seq:u32,now:u32)->Result<Message,Invalid> {
    if b.len()!=24 || b[..8]!=[165,90,1,1,2,0,0,0] { return Err(Invalid); }
    if crc(&b[..22])!=u16::from_le_bytes([b[22],b[23]]) { return Err(Invalid); }
    let s=u32::from_le_bytes(b[8..12].try_into().map_err(|_|Invalid)?);
    let q=u32::from_le_bytes(b[12..16].try_into().map_err(|_|Invalid)?);
    let t=u32::from_le_bytes(b[16..20].try_into().map_err(|_|Invalid)?);
    let ma=i32::from(i16::from_le_bytes([b[20],b[21]]));
    if s!=session || q!=seq || now.wrapping_sub(t)>19900 || !(-6000..=6000).contains(&ma) { return Err(Invalid); }
    Ok(Message{ma,session:s,sequence:q,stamp:t})
}
const GOLDEN:[u8;24]=[165,90,1,1,2,0,0,0,7,0,0,0,255,255,255,255,240,255,255,255,46,251,181,235];
fn seal(b:&mut [u8;24]) {
    let c=crc(&b[..22]).to_le_bytes(); b[22..24].copy_from_slice(&c);
}
#[test]
fn sweep() {
    let t=u32::MAX-15;
    assert_eq!(crc(b"123456789"),0x29b1);
    assert_eq!(decode(&GOLDEN,7,u32::MAX,t.wrapping_add(19900)).unwrap().ma,-1234);
    for ma in -6000i16..=6000 {
        let mut b=GOLDEN;b[20..22].copy_from_slice(&ma.to_le_bytes());seal(&mut b);
        assert_eq!(decode(&b,7,u32::MAX,t).unwrap().ma,i32::from(ma));
    }
    for bit in 0..192 {
        let mut b=GOLDEN;b[bit/8]^=1u8<<(bit%8);
        assert_eq!(decode(&b,7,u32::MAX,t),Err(Invalid));
    }
    for n in 0..24 { assert_eq!(decode(&GOLDEN[..n],7,u32::MAX,t),Err(Invalid)); }
    assert_eq!(decode(&[0;25],7,u32::MAX,t),Err(Invalid));
    for (s,q,now) in [(8,u32::MAX,t),(7,0,t),(7,u32::MAX,t-1),(7,u32::MAX,t.wrapping_add(19901))] {
        assert_eq!(decode(&GOLDEN,s,q,now),Err(Invalid));
    }
    for j in 0..8 {
        let mut b=GOLDEN;b[j]^=1;seal(&mut b);
        assert_eq!(decode(&b,7,u32::MAX,t),Err(Invalid));
    }
    for ma in [-6001i16,6001] {
        let mut b=GOLDEN;b[20..22].copy_from_slice(&ma.to_le_bytes());seal(&mut b);
        assert_eq!(decode(&b,7,u32::MAX,t),Err(Invalid));
    }
}
