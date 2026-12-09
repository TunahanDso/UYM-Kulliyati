#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Verdict {Pass,Inconclusive,Fail,Invalid}
fn decide(m:i32,u:i32,valid:bool)->Verdict{
    if !valid||!(-1000000..=1000000).contains(&m)||!(0..=1000000).contains(&u){return Verdict::Invalid;}
    let a=i64::from(m).abs();let u=i64::from(u);
    if a+u<=5000{Verdict::Pass}else if a-u>5000{Verdict::Fail}else{Verdict::Inconclusive}
}
fn advance(stage:u8,report:u8,v:Verdict,identity:bool,fixture:bool,authorized:bool)->u8{
    if !identity{0}else if stage<6&&report==stage&&v==Verdict::Pass&&fixture&&authorized{stage+1}else{stage}
}
#[test]
fn measurement(){
    let mut counts=[0;3];
    for u in (0..=2000).step_by(250){for m in (-7000..=7000).step_by(100){
        let v=decide(m,u,true);assert_ne!(v,Verdict::Invalid);counts[v as usize]+=1;
    }}
    assert_eq!(counts,[725,360,184]);
    assert_eq!(decide(4000,1000,true),Verdict::Pass);
    assert_eq!(decide(4500,1000,true),Verdict::Inconclusive);
    assert_eq!(decide(-6500,1000,true),Verdict::Fail);
    for (m,u,valid) in [(0,-1,true),(0,0,false),(i32::MIN,0,true),(0,i32::MAX,true)]{assert_eq!(decide(m,u,valid),Verdict::Invalid);}
}
#[test]
fn gate(){
    let mut n=0;let mut progress=0;
    for s in 0..=6{for r in 0..=6{for v in [Verdict::Pass,Verdict::Inconclusive,Verdict::Fail,Verdict::Invalid]{for b in 0..8{
        let next=advance(s,r,v,b&1!=0,b&2!=0,b&4!=0);
        let want=if b&1==0{0}else if s<6&&r==s&&v==Verdict::Pass&&b==7{s+1}else{s};
        assert_eq!(next,want);n+=1;if next>s{progress+=1;}
    }}}}
    assert_eq!((n,progress),(1568,6));
    let mut s=0;for i in 0..6{s=advance(s,i,Verdict::Pass,true,true,true);}
    assert_eq!(s,6);assert_eq!(advance(s,6,Verdict::Pass,true,true,true),6);assert_eq!(advance(s,6,Verdict::Pass,false,true,true),0);
}
