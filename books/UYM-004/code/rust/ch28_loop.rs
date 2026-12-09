#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Mode {Off,Active,Fault}
struct State {mode:Mode,seen:bool,last:u32}
struct Input {pg:bool,sensor:bool,deadline:bool,arm:bool,valid:bool}
fn step(s:&mut State,t:u32,x:&Input)->i32{
    if !x.pg{s.mode=Mode::Off;s.seen=false;}
    else if s.mode!=Mode::Fault{
        if !x.sensor||!x.deadline||(s.mode==Mode::Active&&t.wrapping_sub(s.last)>19){s.mode=Mode::Fault;s.seen=false;}
        else{
            if s.mode==Mode::Off&&x.arm{s.mode=Mode::Active;s.last=t;s.seen=false;}
            if s.mode==Mode::Active&&x.valid{s.last=t;s.seen=true;}
        }
    }
    if s.mode==Mode::Active&&s.seen{1000}else{0}
}
fn test(){
    let mut count=0;
    for mode in [Mode::Off,Mode::Active,Mode::Fault]{for seen in [false,true]{for age in 19..=21{for bits in 0..32{
        let mut s=State{mode,seen,last:0};
        let x=Input{pg:bits&1!=0,sensor:bits&2!=0,deadline:bits&4!=0,arm:bits&8!=0,valid:bits&16!=0};
        let r=step(&mut s,age,&x);
        if !x.pg{assert_eq!((s.mode,r,s.seen),(Mode::Off,0,false));}
        else if mode==Mode::Fault||!x.sensor||!x.deadline||(mode==Mode::Active&&age>19){assert_eq!((s.mode,r),(Mode::Fault,0));}
        else if mode==Mode::Off&&!x.arm{assert_eq!((s.mode,r),(Mode::Off,0));}
        else{assert_eq!((s.mode,r),(Mode::Active,if (mode==Mode::Active&&seen)||x.valid{1000}else{0}));}
        count+=1;
    }}}}
    assert_eq!(count,576);
}
fn main(){
    test();println!("scenario,t,mode,target,current");
    for scenario in 0..6{
        let mut s=State{mode:Mode::Off,seen:false,last:0};let mut i=0;
        for t in 0..=80{
            let x=Input{pg:!(scenario==3&&(20..30).contains(&t)),sensor:!(scenario==2&&t==20),deadline:!(scenario==5&&t==20),arm:t==0||t==40,valid:t%10==0&&!((scenario==1||scenario==4)&&t>=20)};
            let r=step(&mut s,t,&x);i+=(r-i)/4;
            println!("{scenario},{t},{},{r},{i}",s.mode as u8);
        }
    }
}
