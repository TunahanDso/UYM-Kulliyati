#[derive(Debug,PartialEq,Eq)]
enum Choice { Recovery, Confirmed, Candidate }
struct Gate { ca:bool,na:bool,compatible:bool,trial:bool,spent:bool }
fn boot(floor:u32,c:u32,n:u32,g:Gate)->Choice {
    if !g.ca||c<floor{return Choice::Recovery;}
    if g.na&&g.compatible&&n>=floor&&g.trial&&g.spent{return Choice::Candidate;}
    Choice::Confirmed
}
fn advance(floor:&mut u32,next:u32,authenticated:bool,healthy:bool,committed:bool)->bool{
    if !authenticated||!healthy||!committed||next<*floor{return false;}
    *floor=next;true
}
#[test]
fn sweep(){
    let mut count=0;
    for f in 0..5{for c in 0..5{for n in 0..5{for mask in 0..32{
        let x=boot(f,c,n,Gate{ca:mask&1!=0,na:mask&2!=0,compatible:mask&4!=0,trial:mask&8!=0,spent:mask&16!=0});
        let want=if mask&1==0||c<f{Choice::Recovery}else if mask==31&&n>=f{Choice::Candidate}else{Choice::Confirmed};
        assert_eq!(x,want);count+=1;
    }}}}
    assert_eq!(count,4000);
}
#[test]
fn monotonic(){
    let mut count=0;let mut accepted=0;
    for f in 0..5{for n in 0..5{for mask in 0..8{
        let mut value=f;
        let ok=advance(&mut value,n,mask&1!=0,mask&2!=0,mask&4!=0);
        let want=mask==7&&n>=f;assert_eq!(ok,want);
        assert_eq!(value,if want{n}else{f});count+=1;if ok{accepted+=1;}
    }}}
    assert_eq!((count,accepted),(200,15));
    let mut f=u32::MAX;assert!(!advance(&mut f,0,true,true,true));
}
