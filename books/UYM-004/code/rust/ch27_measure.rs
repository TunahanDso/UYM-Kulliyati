#[derive(Clone,Copy,Debug,PartialEq,Eq,PartialOrd,Ord)]
enum Verdict { Pass, Inconclusive, Fail, Invalid }
#[derive(Clone,Copy)]
struct Event { stamp:u32,seq:u32,frame:u32,event:u16,flags:u16 }
fn max_gate(m:i32,l:i32)->Verdict{if m-2>l{Verdict::Fail}else if m+2<=l{Verdict::Pass}else{Verdict::Inconclusive}}
fn min_gate(m:i32,l:i32)->Verdict{if m+2<l{Verdict::Fail}else if m-2>=l{Verdict::Pass}else{Verdict::Inconclusive}}
fn classify(e:&[Event])->Verdict{
    if e.len()!=6{return Verdict::Invalid;}
    let mut t=[0i32;6];
    for i in 0..6{
        let dt=e[i].stamp.wrapping_sub(e[0].stamp);
        if dt>60||e[i].seq!=e[0].seq.wrapping_add(i as u32)||e[i].frame!=e[0].frame||usize::from(e[i].event)!=i||e[i].flags!=0{return Verdict::Invalid;}
        t[i]=dt as i32;if i>0&&t[i]<t[i-1]{return Verdict::Invalid;}
    }
    [max_gate(t[4]-t[3],6),max_gate(t[3]-t[1],29),max_gate(t[4],48),min_gate(t[5]-t[4],2)].into_iter().max().unwrap()
}
fn build(s:u32,b:u32,d:u32,u:u32)->[Event;6]{
    let times=[0,s,17,b,b+d,u];
    std::array::from_fn(|i|Event{stamp:(u32::MAX-20).wrapping_add(times[i]),seq:(u32::MAX-2).wrapping_add(i as u32),frame:9,event:i as u16,flags:0})
}
#[test]
fn sweep(){
    let mut counts=[0;4];
    for s in 12..=14{for b in 17..=44{for d in 0..=10{for u in 49..=51{
        let v=classify(&build(s,b,d,u));counts[v as usize]+=1;
    }}}}
    assert_eq!(counts,[1080,1132,467,93]);
}
#[test]
fn invalid_and_limits(){
    let good=build(13,38,4,50);assert_eq!(classify(&good),Verdict::Pass);
    assert_eq!(classify(&good[..5]),Verdict::Invalid);
    let mut e=good;e[3].seq=e[3].seq.wrapping_add(1);assert_eq!(classify(&e),Verdict::Invalid);
    e=good;e[3].frame+=1;assert_eq!(classify(&e),Verdict::Invalid);
    e=good;e[3].event=2;assert_eq!(classify(&e),Verdict::Invalid);
    e=good;e[3].flags=1;assert_eq!(classify(&e),Verdict::Invalid);
    assert_eq!(classify(&build(13,38,4,61)),Verdict::Invalid);
    assert_eq!(classify(&build(13,38,6,50)),Verdict::Inconclusive);
    assert_eq!(classify(&build(13,38,9,50)),Verdict::Fail);
}
