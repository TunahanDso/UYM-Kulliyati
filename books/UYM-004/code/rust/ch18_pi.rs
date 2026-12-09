#[derive(Debug, PartialEq, Eq)]
struct Output { integral:i32, duty:i32, compare:i32 }
#[derive(Debug, PartialEq, Eq)]
struct Invalid;
fn step(reference:i32, measured:i32, mut z:i32, limit:i32)->Result<Output,Invalid> {
    if !(-6000..=6000).contains(&reference) || !(-6000..=6000).contains(&measured)
       || !(-90000..=90000).contains(&z) || !(0..=900).contains(&limit) { return Err(Invalid); }
    let e=reference-measured;
    let s=100*limit;
    let candidate=(z+e).clamp(-90000,90000);
    let p=20*e;
    let v=p+candidate;
    if !((v>s && e>0)||(v< -s && e<0)) { z=candidate; }
    let w=(p+z).clamp(-s,s);
    let duty=(w+if w<0 {-50} else {50})/100;
    Ok(Output{integral:z,duty,compare:(duty.abs()*4200+500)/1000})
}
#[test]
fn sweep() {
    let mut count=0;
    for e in -12000i32..=12000 {
        let reference=e.clamp(-6000,6000);
        let measured=reference-e;
        for z in [-90000,-45000,0,45000,90000] {
            for lim in [0,80,900] {
                let r=step(reference,measured,z,lim).unwrap();
                let m=step(-reference,-measured,-z,lim).unwrap();
                assert!((-lim..=lim).contains(&r.duty));
                assert!((-90000..=90000).contains(&r.integral));
                assert_eq!((r.integral,r.duty,r.compare),(-m.integral,-m.duty,m.compare));
                let candidate=(z+e).clamp(-90000,90000);
                let raw=20*e+candidate;
                let hold=(raw>100*lim && e>0)||(raw< -100*lim && e<0);
                assert_eq!(r.integral,if hold {z} else {candidate});
                let w=(20*e+r.integral).clamp(-100*lim,100*lim);
                assert!((100*r.duty-w).abs()<=50);
                assert!((1000*r.compare-4200*r.duty.abs()).abs()<=500);
                assert!((0..=3780).contains(&r.compare));
                count+=1;
            }
        }
    }
    assert_eq!(count,360015);
}
#[test]
fn examples_and_errors() {
    assert_eq!(step(6000,0,0,80).unwrap(),Output{integral:0,duty:80,compare:336});
    assert_eq!(step(0,1000,90000,80).unwrap().integral,89000);
    for (a,b,z,l) in [(6001,0,0,80),(0,-6001,0,80),(0,0,90001,80),(0,0,0,-1),(0,0,0,901)] {
        assert_eq!(step(a,b,z,l),Err(Invalid));
    }
}
