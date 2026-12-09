// Standalone educational BRG search; not PIC/STM32 firmware.
pub fn brg(fosc:f64, target:f64, divisor:u32, width:u32)->Option<(u32,f64)> {
    if !fosc.is_finite() || !target.is_finite() || fosc<=0.0 || target<=0.0
        || divisor==0 || !(1..=16).contains(&width) {return None;}
    let max=(1u32<<width)-1;
    let x=fosc/(target*divisor as f64)-1.0;
    let lo=x.floor().clamp(0.0,max as f64) as u32;
    let hi=x.ceil().clamp(0.0,max as f64) as u32;
    let baud=|n:u32|fosc/(divisor as f64*(n as f64+1.0));
    let n=if (baud(lo)-target).abs()<=(baud(hi)-target).abs(){lo}else{hi};
    Some((n,baud(n)))
}
#[test]
fn pic_example(){
    let (n,b)=brg(8e6,9600.0,4,16).unwrap();
    assert_eq!(n,207);
    assert!((b-9615.384615).abs()<0.001);
}
