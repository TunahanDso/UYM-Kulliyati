const NONE:u8=255;
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
struct Meta {generation:u32,confirmed:u8,candidate:u8,attempts:u8}
fn crc(b:&[u8])->u16 {
    let mut c=65535u32;
    for &v in b {c^=u32::from(v)<<8;for _ in 0..8{c=((c<<1)^if c&32768!=0{4129}else{0})&65535;}}
    c as u16
}
fn encode(m:Meta)->[u8;16] {
    let mut b=[0u8;16];b[..4].copy_from_slice(b"UYM4");
    b[4..8].copy_from_slice(&m.generation.to_le_bytes());
    b[8]=m.confirmed;b[9]=m.candidate;b[10]=m.attempts;b[11]=1;
    let c=crc(&b[..12]).to_le_bytes();b[12..14].copy_from_slice(&c);b[14..].copy_from_slice(&[0x5a,0xa5]);b
}
fn decode(b:&[u8;16])->Option<Meta> {
    if &b[..4]!=b"UYM4"||b[11]!=1||b[14..]!=[0x5a,0xa5]||crc(&b[..12])!=u16::from_le_bytes([b[12],b[13]]){return None;}
    if b[8]>1||b[10]>1||(b[9]==NONE&&b[10]!=0)||(b[9]!=NONE&&(b[9]>1||b[9]==b[8])){return None;}
    Some(Meta{generation:u32::from_le_bytes(b[4..8].try_into().ok()?),confirmed:b[8],candidate:b[9],attempts:b[10]})
}
fn select(a:&[u8;16],b:&[u8;16])->Option<usize> {
    match (decode(a),decode(b)){
        (None,None)=>None,(Some(_),None)=>Some(0),(None,Some(_))=>Some(1),
        (Some(x),Some(y))=>match x.generation.wrapping_sub(y.generation){
            0=>if a==b{Some(0)}else{None},0x80000000=>None,d=>Some(if d<0x80000000{0}else{1})
        }
    }
}
fn boot(m:Meta,valid:[bool;2],spent:bool)->Option<u8>{
    if !valid[usize::from(m.confirmed)]{return None;}
    if m.candidate!=NONE&&m.attempts==1&&valid[usize::from(m.candidate)]&&spent{Some(m.candidate)}else{Some(m.confirmed)}
}
#[test]
fn cuts_and_crc(){
    let m=Meta{generation:u32::MAX,confirmed:0,candidate:1,attempts:1};
    let a=encode(m);let next=encode(Meta{generation:0,attempts:0,..m});
    for i in 0..=16{let mut b=[255;16];b[..i].copy_from_slice(&next[..i]);assert_eq!(select(&a,&b),Some(if i==16{1}else{0}));}
    for bit in 0..128{let mut b=a;b[bit/8]^=1u8<<(bit%8);assert_eq!(decode(&b),None);}
    assert_eq!(select(&a,&a),Some(0));
    assert_eq!(select(&a,&encode(Meta{candidate:NONE,attempts:0,..m})),None);
    assert_eq!(select(&a,&encode(Meta{generation:0x7fffffff,..m})),None);
    assert_eq!(decode(&encode(Meta{candidate:0,..m})),None);
    assert_eq!(decode(&encode(Meta{candidate:NONE,..m})),None);
}
#[test]
fn boot_matrix(){
    let mut count=0;
    for c in 0..2u8{for state in 0..3{for a in [false,true]{for b in [false,true]{for commit in [false,true]{
        let x=Meta{generation:7,confirmed:c,candidate:if state==0{NONE}else{1-c},attempts:if state==2{1}else{0}};
        let m=decode(&encode(x)).unwrap();
        let confirmed=if c==0{a}else{b};let candidate=if c==0{b}else{a};
        let expected=if !confirmed{None}else if state==2&&candidate&&commit{Some(1-c)}else{Some(c)};
        assert_eq!(boot(m,[a,b],commit),expected);count+=1;
    }}}}}
    assert_eq!(count,48);
}
