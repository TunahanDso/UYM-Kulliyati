// Educational PDU and CRC core, not a complete Modbus client.
pub fn crc16(data: &[u8]) -> u16 {
    let mut r=0xffffu16;
    for &b in data {
        r ^= b as u16;
        for _ in 0..8 { r=(r>>1) ^ if r&1!=0 {0xa001} else {0}; }
    }
    r
}
pub fn read03(address:u16,count:u16)->Option<[u8;5]> {
    if !(1..=125).contains(&count) || address as u32+count as u32>65536 {return None;}
    let a=address.to_be_bytes(); let q=count.to_be_bytes();
    Some([3,a[0],a[1],q[0],q[1]])
}
#[test] fn check() {
    assert_eq!(crc16(b"123456789"),0x4b37);
    assert_eq!(read03(0,2),Some([3,0,0,0,2]));
    assert_eq!(read03(65535,2),None);
}
