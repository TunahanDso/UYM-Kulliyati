#[derive(Clone, Copy)]
struct Raw { code:u32, sampled:u32, sequence:u32, cal:u32, temp:i32 }
#[derive(Debug, PartialEq, Eq)]
enum Error { Calibration, Sequence, Age, Code, Temperature, Range }
#[derive(Debug, PartialEq, Eq)]
struct Sample { ma:i32, sampled:u32, sequence:u32, cal:u32 }
fn convert(r:Raw, expected:u32, now:u32)->Result<Sample,Error> {
    if r.cal != 1 { return Err(Error::Calibration); }
    if r.sequence != expected { return Err(Error::Sequence); }
    if now.wrapping_sub(r.sampled)>27 { return Err(Error::Age); }
    if r.code==0 || r.code>=4095 { return Err(Error::Code); }
    if !(-100..=850).contains(&r.temp) { return Err(Error::Temperature); }
    let n=100*(r.code as i32-2056)-2*(r.temp-250);
    if !(-150000..=150000).contains(&n) { return Err(Error::Range); }
    let ma=(n+if n<0 {-12} else {12})/25;
    Ok(Sample{ma,sampled:r.sampled,sequence:r.sequence,cal:r.cal})
}
#[test]
fn all_codes_and_temperatures() {
    for temp in [-100,0,250,750,850] {
        for code in 0..4096 {
            let r=Raw{code,sampled:100,sequence:4,cal:1,temp};
            let n=100*(code as i32-2056)-2*(temp-250);
            let result=convert(r,4,127);
            if code==0 || code==4095 { assert_eq!(result,Err(Error::Code)); }
            else if !(-150000..=150000).contains(&n) { assert_eq!(result,Err(Error::Range)); }
            else {
                let s=result.unwrap();
                assert!((25*s.ma-n).abs()<=12);
                assert_eq!((s.sampled,s.sequence,s.cal),(100,4,1));
            }
        }
    }
}
#[test]
fn timestamp_and_errors() {
    let mut r=Raw{code:2066,sampled:u32::MAX-10,sequence:4,cal:1,temp:750};
    for age in 0..34 {
        let result=convert(r,4,r.sampled.wrapping_add(age));
        if age<=27 { assert_eq!(result.unwrap().ma,0); }
        else { assert_eq!(result,Err(Error::Age)); }
    }
    r.sampled=100; r.code=2306;
    assert_eq!(convert(r,4,127).unwrap().ma,960);
    assert_eq!(convert(r,4,99),Err(Error::Age));
    assert_eq!(convert(r,5,127),Err(Error::Sequence));
    r.cal=2; assert_eq!(convert(r,4,127),Err(Error::Calibration));
    r.cal=1; r.temp=851; assert_eq!(convert(r,4,127),Err(Error::Temperature));
    r.temp=-101; assert_eq!(convert(r,4,127),Err(Error::Temperature));
}
