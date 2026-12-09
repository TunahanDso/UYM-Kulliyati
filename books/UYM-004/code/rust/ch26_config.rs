fn crc(b:&[u8])->u32{
    let mut c=u32::MAX;
    for &v in b{c^=u32::from(v);for _ in 0..8{c=(c>>1)^if c&1!=0{0xedb88320}else{0};}}
    c^u32::MAX
}
fn u16at(b:&[u8],i:usize)->u16{u16::from_le_bytes([b[i],b[i+1]])}
fn u32at(b:&[u8],i:usize)->u32{u32::from_le_bytes(b[i..i+4].try_into().unwrap())}
fn encode(gen:u32,schema:u8,z:u16,g:u16,l:u16,t:i16,id:u32)->[u8;32]{
    let mut b=[0;32];b[..4].copy_from_slice(b"UYC4");b[4..8].copy_from_slice(&gen.to_le_bytes());
    b[8]=schema;b[9]=if schema==1{8}else{12};
    b[12..14].copy_from_slice(&z.to_le_bytes());b[14..16].copy_from_slice(&g.to_le_bytes());b[16..18].copy_from_slice(&l.to_le_bytes());
    if schema!=1{b[18..20].copy_from_slice(&t.to_le_bytes());b[20..24].copy_from_slice(&id.to_le_bytes());}
    let c=crc(&b[..24]);b[24..28].copy_from_slice(&c.to_le_bytes());b[28..].copy_from_slice(b"COMT");b
}
fn envelope(b:&[u8;32])->bool{
    &b[..4]==b"UYC4"&&&b[28..]==b"COMT"&&(1..=12).contains(&b[9])&&u16at(b,10)==0&&u32at(b,24)==crc(&b[..24])&&b[12+usize::from(b[9])..24].iter().all(|&v|v==0)
}
fn semantic(b:&[u8;32])->bool{
    envelope(b)&&b[8]==2&&b[9]==12&&(1..=4094).contains(&u16at(b,12))&&(1000..=10000).contains(&u16at(b,14))&&(1..=6000).contains(&u16at(b,16))&&(-5000..=5000).contains(&i16::from_le_bytes([b[18],b[19]]))&&u32at(b,20)!=0
}
fn select(a:&[u8;32],b:&[u8;32])->Option<usize>{
    match(envelope(a),envelope(b)){
        (false,false)=>None,(true,false)=>Some(0),(false,true)=>Some(1),(true,true)=>match u32at(a,4).wrapping_sub(u32at(b,4)){
            0=>if a==b{Some(0)}else{None},0x80000000=>None,d=>Some(if d<0x80000000{0}else{1})
        }
    }
}
#[test]
fn cuts(){
    assert_eq!(crc(b"123456789"),0xcbf43926);
    let a=encode(u32::MAX,2,2056,4000,6000,800,1);let next=encode(0,2,2056,4000,4000,800,2);
    for n in 0..=32{let mut b=[255;32];b[..n].copy_from_slice(&next[..n]);assert_eq!(select(&a,&b),Some(if n==32{1}else{0}));}
    for bit in 0..256{let mut b=a;b[bit/8]^=1u8<<(bit%8);assert!(!envelope(&b));}
    for b in [encode(0,3,2056,4000,6000,800,2),encode(0,1,2056,4000,6000,0,0),encode(0,2,0,4000,6000,800,2)]{assert_eq!(select(&a,&b),Some(1));assert!(!semantic(&b));}
    assert_eq!(select(&a,&encode(u32::MAX,2,2056,4000,4000,800,2)),None);
    assert_eq!(select(&a,&encode(0x7fffffff,2,2056,4000,6000,800,1)),None);
    assert_eq!(select(&a,&a),Some(0));
}
#[test]
fn boundaries(){
    let mut count=0;let mut pass=0;
    for (zi,z) in [0,1,2056,4094,4095].into_iter().enumerate(){for (gi,g) in [999,1000,4000,10000,10001].into_iter().enumerate(){for (li,l) in [0,1,6000,6001].into_iter().enumerate(){for (ti,t) in [-5001,-5000,0,800,5000,5001].into_iter().enumerate(){for id in 0..2{
        let want=(1..=3).contains(&zi)&&(1..=3).contains(&gi)&&(1..=2).contains(&li)&&(1..=4).contains(&ti)&&id!=0;
        assert_eq!(semantic(&encode(1,2,z,g,l,t,id)),want);count+=1;if want{pass+=1;}
    }}}}}
    assert_eq!((count,pass),(1200,72));
}
