#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Mode {Off,Qualify,Ready,Armed}
struct Power {mode:Mode,since:u32}
impl Power {
    fn off()->Self {Self{mode:Mode::Off,since:0}}
    fn reset(&mut self) {*self=Self::off();}
    fn observe(&mut self,now:u32,pg:bool,tested:bool,fresh:bool) {
        if !pg {self.reset();return;}
        if self.mode==Mode::Off {*self=Self{mode:Mode::Qualify,since:now};return;}
        if matches!(self.mode,Mode::Ready|Mode::Armed)&&(!tested||!fresh) {self.reset();return;}
        if self.mode==Mode::Qualify&&now.wrapping_sub(self.since)>=5000&&tested&&fresh {self.mode=Mode::Ready;}
    }
    fn arm(&mut self,authorized:bool)->bool {
        if self.mode!=Mode::Ready||!authorized {return false;}
        self.mode=Mode::Armed;true
    }
    fn permitted(&self)->bool {self.mode==Mode::Armed}
}
#[test]
fn sweep() {
    let mut count=0;let mut ready=0;
    for origin in [0u32,999,100000,u32::MAX-100] {
        for dt in 0..=6000 {
            for tested in [false,true] {for fresh in [false,true] {
                let mut p=Power::off();
                p.observe(origin,true,tested,fresh);
                assert_eq!(p.mode,Mode::Qualify);
                assert!(!p.permitted());
                p.observe(origin.wrapping_add(dt),true,tested,fresh);
                let want=dt>=5000&&tested&&fresh;
                assert_eq!(p.mode==Mode::Ready,want);assert!(!p.permitted());
                assert!(!p.arm(false));assert_eq!(p.arm(true),want);
                assert_eq!(p.permitted(),want);
                p.observe(origin.wrapping_add(dt),false,true,true);
                assert_eq!(p.mode,Mode::Off);assert!(!p.permitted());
                count+=1;if want {ready+=1;}
            }}
        }
    }
    assert_eq!((count,ready),(96016,4004));
}
#[test]
fn interruptions() {
    let mut p=Power::off();p.observe(0,true,true,true);
    p.observe(4999,false,true,true);p.observe(5000,true,true,true);
    p.observe(9999,true,true,true);assert_eq!(p.mode,Mode::Qualify);
    p.observe(10000,true,true,true);assert_eq!(p.mode,Mode::Ready);
    assert!(p.arm(true));p.observe(10001,true,false,true);assert_eq!(p.mode,Mode::Off);
    p.observe(10002,true,true,true);p.observe(15002,true,true,true);
    assert!(p.arm(true));p.reset();assert!(!p.permitted());assert_eq!(p.mode,Mode::Off);
}
