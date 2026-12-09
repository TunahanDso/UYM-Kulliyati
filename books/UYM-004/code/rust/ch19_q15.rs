fn round_q15(n:i64)->i32 { ((n+if n<0 {-16384} else {16384})/32768) as i32 }
fn sat16(n:i32)->i16 { n.clamp(i16::MIN as i32,i16::MAX as i32) as i16 }
fn mul(a:i16,b:i16)->i16 { sat16(round_q15(i64::from(a)*i64::from(b))) }
fn filter(x:i16,y:i16)->i16 {
    let d=i32::from(x)-i32::from(y);
    sat16(i32::from(y)+round_q15(i64::from(d)*8192))
}
#[test]
fn sweep() {
    let mut count=0;
    for x in i16::MIN..=i16::MAX {
        for b in [i16::MIN,-16384,0,16384,i16::MAX] {
            let r=mul(x,b);
            let exact=i64::from(x)*i64::from(b);
            let e=i64::from(r)*32768-exact;
            if x==i16::MIN && b==i16::MIN { assert_eq!(r,i16::MAX); }
            else {
                assert!((-16384..=16384).contains(&e));
                if e==16384 { assert!(exact>0); }
                if e== -16384 { assert!(exact<0); }
            }
            let y=filter(x,b);
            assert!((x.min(b)..=x.max(b)).contains(&y));
            let fe=(i64::from(y)-i64::from(b))*32768-(i64::from(x)-i64::from(b))*8192;
            assert!((-16384..=16384).contains(&fe));
            count+=1;
        }
    }
    assert_eq!(count,327680);
}
#[test]
fn examples() {
    assert_eq!(mul(24576,-16384),-12288);
    assert_eq!(filter(1,0),0);
}
