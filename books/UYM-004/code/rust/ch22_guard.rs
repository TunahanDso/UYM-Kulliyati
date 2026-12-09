const EPOCH:u32=1;const PROGRESS:u32=2;const WINDOW:u32=4;const DEADLINE:u32=8;const LOCAL:u32=16;
#[derive(Clone,Copy)]
struct Report { epoch:u32,inner:u32,outer:u32,health:u32,deadline:bool,local:bool }
struct Guard { expected:u32,last:u32,mask:u32,first:u32 }
impl Guard {
    fn new(expected:u32,last:u32)->Self {Self{expected,last,mask:0,first:0}}
    fn service(&mut self,r:Report,now:u32)->bool {
        let mut bits=0;
        let dt=now.wrapping_sub(self.last);
        if r.epoch!=self.expected {bits|=EPOCH;}
        if (r.inner,r.outer,r.health)!=(100,5,1) {bits|=PROGRESS;}
        if !(2500..=7000).contains(&dt) {bits|=WINDOW;}
        if !r.deadline {bits|=DEADLINE;}
        if !r.local {bits|=LOCAL;}
        if self.first==0 && bits!=0 {self.first=bits&bits.wrapping_neg();}
        self.mask|=bits;
        if self.mask!=0 {return false;}
        self.expected=self.expected.wrapping_add(1);self.last=now;true
    }
    fn reset(&mut self,clear:bool,authorized:bool,epoch:u32,now:u32)->bool {
        if self.mask==0 || !clear || !authorized {return false;}
        *self=Self::new(epoch,now);true
    }
}
#[test]
fn sweep() {
    let mut count=0;let mut pass=0;
    for i in 0..=101 {for o in 0..=6 {for h in 0..=2 {
        for (t,dt) in [2499,2500,5000,7000,7001,8000].into_iter().enumerate() {
            for d in [false,true] {
                let mut g=Guard::new(7,u32::MAX-100);
                let r=Report{epoch:7,inner:i,outer:o,health:h,deadline:d,local:true};
                let ok=g.service(r,g.last.wrapping_add(dt));
                let want=i==100&&o==5&&h==1&&(1..=3).contains(&t)&&d;
                assert_eq!(ok,want);assert_eq!(g.mask==0,want);
                if ok {assert_eq!(g.expected,8);pass+=1;}
                else {assert_eq!(g.expected,7);assert_ne!(g.first,0);}
                count+=1;
            }
        }
    }}}
    assert_eq!((count,pass),(25704,3));
}
#[test]
fn latch_and_reset() {
    let mut g=Guard::new(u32::MAX,1000);
    let mut r=Report{epoch:u32::MAX,inner:100,outer:5,health:1,deadline:true,local:true};
    assert!(g.service(r,6000));assert_eq!(g.expected,0);
    assert!(!g.service(r,6001));assert_eq!((g.first,g.mask),(EPOCH,EPOCH|WINDOW));
    r.epoch=0;r.deadline=false;r.local=false;
    assert!(!g.service(r,11000));assert_eq!(g.first,EPOCH);
    assert_eq!(g.mask,EPOCH|WINDOW|DEADLINE|LOCAL);
    assert!(!g.reset(true,false,1,12000));assert!(!g.reset(false,true,1,12000));
    assert!(g.reset(true,true,1,12000));assert_eq!(g.mask,0);
    r.epoch=1;r.deadline=true;r.local=true;assert!(g.service(r,17000));
}
